import sys
import os
from pathlib import Path
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify, request, current_app
import asyncio
from hypercorn.config import Config as HypercornConfig
from hypercorn.asyncio import serve
from hypercorn.middleware import AsyncioWSGIMiddleware

# 添加項目根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# 設置日誌
log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

# 創建控制台處理器
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(console_formatter)

# 創建文件處理器
file_handler = RotatingFileHandler(
    os.path.join(log_dir, 'app.log'),
    maxBytes=10*1024*1024,
    backupCount=5
)
file_handler.setLevel(logging.INFO)
file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(file_formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

# 設置 SQLAlchemy 的日誌
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
logging.getLogger('sqlalchemy.pool').setLevel(logging.INFO)

logger = logging.getLogger(__name__)

def create_app():
    """創建 Flask 應用"""
    from flask import Flask, jsonify, request, current_app
    from flask_cors import CORS
    from extensions import db, init_extensions
    from config import Config
    
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 配置 CORS
    CORS(app, 
        resources={
            r"/*": {
                "origins": Config.CORS_ORIGINS,
                "methods": Config.CORS_METHODS,
                "allow_headers": Config.CORS_ALLOW_HEADERS,
                "supports_credentials": Config.CORS_SUPPORTS_CREDENTIALS,
                "expose_headers": Config.CORS_EXPOSE_HEADERS,
                "max_age": Config.CORS_MAX_AGE,
                "send_wildcard": False,
                "vary_header": True,
                "automatic_options": True
            }
        }
    )
    
    # 初始化所有擴展（包括數據庫）
    with app.app_context():
        try:
            # 初始化擴展
            init_extensions(app)
            # 註冊藍圖
            register_blueprints(app)
    
            # 檢查數據庫連接
            db.session.query(db.text("1")).first()
            logger.info("Database connection test successful")
            
            # 檢查 async_tasks 表是否存在
            table_exists = db.engine.dialect.has_table(db.engine.connect(), 'async_tasks')
            if not table_exists:
                logger.info("Creating database tables...")
                # 導入所有模型
                from models.async_task import AsyncTask
                # 創建所有表
                db.create_all()
                logger.info("Database tables created successfully")
            else:
                logger.info("Database tables already exist")
        except Exception as e:
            logger.error(f"Error initializing application: {e}")
            raise
    
    return app

def register_blueprints(app):
    """註冊所有藍圖"""
    from routes.function_routes import function_bp
    from routes.users_routes import users_bp
    from routes.role_routes import role_bp
    from routes.task_routes import task_bp
    from map.map_blueprint import map_bp
    from ai.stk_routes import stk_bp
    from routes.geo_routes import geocoding_bp
    from routes.so_routes import so_bp
    from ai.fin_routes import fin_bp
    from routes.bu_routes import bu_bp
    from ai.feature_routes import feature_bp
    from ai.ai_routes import ai_bp
    from finrl.dataRoutes import rl_data_bp
    from routes.RL_config_routes import rl_config_bp
    from ai.RL_training_route import rl_training_bp
    from stkSeeks.seeksRoutes import stk_seeks_bp
    from vector.vectorRoute import vector_bp
    from rag.routes import rag_blueprint
    
    logger.info("Registering blueprints...")
    
    # 註冊所有藍圖
    blueprints = [
        (function_bp, '/api/system'),
        (users_bp, '/api/users'),
        (map_bp, '/api/map'),
        (role_bp, '/api/roles'),
        (stk_bp, '/api/stock'),
        (fin_bp, '/api/financial'),
        (geocoding_bp, '/api/geocoding'),
        (so_bp, '/api/sales'),
        (bu_bp, '/api/bu'),
        (feature_bp, '/api/feature'),
        (rl_config_bp, '/api/rl'),
        (rl_data_bp, '/api/rl_data'),
        (rl_training_bp, '/api/rl_training'),
        (stk_seeks_bp, '/api/stk_seeks'),
        (vector_bp, '/api/vector'),
        (task_bp, '/api/tasks'),
        (ai_bp, '/api/ai'),
        (rag_blueprint, '/api/rag')
    ]
    
    for blueprint, url_prefix in blueprints:
        app.register_blueprint(blueprint, url_prefix=url_prefix)
        logger.info(f"Registered blueprint: {blueprint.name} at {url_prefix}")
        
    return app

async def create_asgi_app():
    """創建 ASGI 應用，支持 WebSocket"""
    from config import Config
    import socketio
    from aiohttp import web
    
    # 創建 Flask 應用
    flask_app = create_app()
    
    # 將 Flask 應用包裝為 ASGI 兼容
    asgi_flask_app = AsyncioWSGIMiddleware(flask_app)
    
    # 創建 SocketIO 服務器（ASGI 兼容）
    sio = socketio.AsyncServer(
        cors_allowed_origins=Config.CORS_ORIGINS,
        async_mode='asgi',
        ping_timeout=Config.SOCKETIO_PING_TIMEOUT,
        ping_interval=Config.SOCKETIO_PING_INTERVAL
    )
    
    # 創建 SocketIO 應用，使用包裝後的 Flask 應用
    socket_app = socketio.ASGIApp(sio, asgi_flask_app)
    
    # 設置全局 SocketIO 實例
    from routes.task_routes import set_socketio_instance
    set_socketio_instance(sio)
    
    # 註冊 SocketIO 事件處理器
    @sio.event
    async def connect(sid, environ):
        logger.info(f'Client connected: {sid}')
        await sio.emit('connect', {'data': 'Connected'}, room=sid)
    
    @sio.event
    async def disconnect(sid):
        logger.info(f'Client disconnected: {sid}')
    
    @sio.event
    async def stream_conversation(sid, data):
        """WebSocket 端點用於流式對話"""
        try:
            from ai.chat.chat_manager import ChatManager
            
            room_id = data.get('room_id')
            user_id = data.get('user_id')
            user_role = data.get('user_role', 'default')
            message = data.get('message')
            deep_think = data.get('deep_think', False)
            web_search = data.get('web_search', False)
            provider = data.get('provider')
            model_id = data.get('model_id')
            
            # 創建聊天管理器實例
            chat_manager = ChatManager()
            
            # 使用新的流式聊天接口
            async for token in chat_manager.stream_chat_completion(
                room_id=room_id,
                user_id=user_id,
                user_role=user_role,
                message=message,
                deep_think=deep_think,
                web_search=web_search,
                provider_name=provider,
                model_id=model_id
            ):
                await sio.emit('stream_response', {
                    "token": token,
                    "room_id": room_id
                }, room=sid)
            
            await sio.emit('stream_complete', {"status": "complete", "room_id": room_id}, room=sid)
            
            # 關閉聊天管理器
            await chat_manager.close()
            
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")
            await sio.emit('error', {"error": str(e)}, room=sid)
    
    # 註冊任務相關的 WebSocket 事件處理器
    @sio.event
    async def subscribe_task(sid, data):
        """處理訂閱任務事件"""
        from routes.task_routes import handle_subscribe_task
        await handle_subscribe_task(sid, data)
    
    @sio.event
    async def create_task(sid, data):
        """處理創建任務事件"""
        from routes.task_routes import handle_create_task
        await handle_create_task(sid, data)
    
    @sio.event
    async def stop_task(sid, data):
        """處理停止任務事件"""
        from routes.task_routes import handle_stop_task
        await handle_stop_task(sid, data)
    
    return socket_app

if __name__ == '__main__':
    try:
        # 導入配置
        from config import Config
        
        # 創建 ASGI 應用
        asgi_app = asyncio.run(create_asgi_app())
        
        # 配置 Hypercorn
        config = HypercornConfig()
        config.bind = Config.HYPERCORN_BIND
        config.worker_class = Config.HYPERCORN_WORKER_CLASS
        config.workers = Config.HYPERCORN_WORKERS
        config.keep_alive_timeout = Config.HYPERCORN_KEEP_ALIVE
        config.timeout = Config.HYPERCORN_TIMEOUT
        config.max_requests = Config.HYPERCORN_MAX_REQUESTS
        config.max_requests_jitter = Config.HYPERCORN_MAX_REQUESTS_JITTER
        
        # 使用 Hypercorn 運行服務器
        logger.info("Starting server with Hypercorn (ASGI)...")
        asyncio.run(serve(asgi_app, config))
        
    except Exception as e:
        logger.error(f"啟動服務器時發生錯誤: {str(e)}")
        raise
    finally:
        logger.info("服務器已關閉") 