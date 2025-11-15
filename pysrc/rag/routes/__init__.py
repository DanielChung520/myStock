from .route_register import RAGRouteRegister

# 創建路由註冊器實例
rag_register = RAGRouteRegister()

# 導出註冊好的主藍圖
rag_blueprint = rag_register.register_all_routes() 