from .core.ai_roles import ai_roles_manager
from .core.ai_room import ai_room_manager
from .core.ai_model import AIModel

# 初始化 AI 模型實例
ai_model = AIModel()

def init_blueprint(app):
    """初始化所有藍圖"""
    from .api.routes import api_bp
    app.register_blueprint(api_bp)

# 導入聊天相關藍圖
try:
    from .api.chat_routes import chat_bp
except ImportError as e:
    print(f"Warning: Could not import chat_bp: {e}")
    chat_bp = None

__all__ = ['ai_roles_manager', 'ai_room_manager', 'ai_model', 'init_blueprint', 'chat_bp']
