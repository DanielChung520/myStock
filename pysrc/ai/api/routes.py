from flask import Blueprint
from flask_cors import CORS
from .v1.analysis import analysis_bp
from .v1.chat.rooms import rooms_bp
from .v1.chat.messages import messages_bp

# 創建主藍圖
api_bp = Blueprint('api', __name__, url_prefix='/api/ai')
CORS(api_bp)

# 註冊 v1 版本的所有路由
api_bp.register_blueprint(analysis_bp, url_prefix='/v1/analysis')

# 註冊 v1 版本的聊天相關路由
api_bp.register_blueprint(rooms_bp, url_prefix='/v1/chat/rooms')
api_bp.register_blueprint(messages_bp, url_prefix='/v1/chat/messages')

# 在這裡註冊其他版本的路由
# api_bp.register_blueprint(roles_bp, url_prefix='/v1/roles')
# api_bp.register_blueprint(rooms_bp, url_prefix='/v1/rooms')
# api_bp.register_blueprint(models_bp, url_prefix='/v1/models')
# api_bp.register_blueprint(rl_bp, url_prefix='/v1/rl')
# api_bp.register_blueprint(tasks_bp, url_prefix='/v1/tasks') 