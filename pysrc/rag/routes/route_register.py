from flask import Blueprint
from typing import List
from .knowledge_routes import knowledge_bp
from .experience_routes import experience_bp
from .source_routes import source_bp

class RAGRouteRegister:
    """RAG 路由註冊器"""
    def __init__(self):
        # 主藍圖
        self.rag_bp = Blueprint('rag', __name__, url_prefix='/api/rag')
        # 子藍圖列表
        self.sub_blueprints = [
            knowledge_bp,
            experience_bp,
            source_bp
        ]
        
    def register_all_routes(self) -> Blueprint:
        """註冊所有 RAG 相關路由"""
        # 將所有子藍圖註冊到主藍圖
        for bp in self.sub_blueprints:
            # 移除子藍圖的 url_prefix，因為會被主藍圖包含
            if bp.url_prefix:
                sub_prefix = bp.url_prefix.lstrip('/')
                self.rag_bp.register_blueprint(bp, url_prefix=f'/{sub_prefix}')
            else:
                self.rag_bp.register_blueprint(bp)
                
        return self.rag_bp

    def add_blueprint(self, blueprint: Blueprint):
        """添加新的藍圖"""
        self.sub_blueprints.append(blueprint)

# pysrc/rag/routes/__init__.py
from .route_register import RAGRouteRegister

# 創建路由註冊器實例
rag_register = RAGRouteRegister()

# 導出註冊好的主藍圖
rag_blueprint = rag_register.register_all_routes()

# 在 app.py 中只需要：
"""
from rag.routes import rag_blueprint

app.register_blueprint(rag_blueprint)
"""
