from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import logging

# 配置日志
logger = logging.getLogger(__name__)

# 初始化扩展
db = SQLAlchemy()
migrate = Migrate()

def init_extensions(app):
    """初始化所有 Flask 扩展"""
    try:
        # 初始化数据库
        logger.info("正在初始化 SQLAlchemy...")
        db.init_app(app)
        
        # 初始化数据库迁移
        logger.info("正在初始化 Flask-Migrate...")
        migrate.init_app(app, db)
        
        logger.info("所有扩展初始化完成")
        
    except Exception as e:
        logger.error(f"初始化扩展时发生错误: {str(e)}")
        raise

def teardown_extensions(app):
    """清理所有扩展资源"""
    if db.session:
        db.session.remove()
    
    print("扩展资源清理完成") 