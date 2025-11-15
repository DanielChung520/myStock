import os

class Config:
    # 基礎路徑配置
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    # 數據庫配置
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:daniel01@127.0.0.1:3306/stk'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True  # 顯示 SQL 查詢
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'pool_timeout': 30,
        'pool_size': 5,
        'max_overflow': 10,
        'echo': True,
        'echo_pool': True
    }
 
    # InfluxDB 配置
    INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://localhost:8086")
    INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "your-super-secret-token")
    INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "energy-ai")
    INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "power-plant-data")
    
    # AWS 配置
    AWS_ACCESS_KEY = "your-access-key"
    AWS_SECRET_KEY = "your-secret-key"
    AWS_BUCKET = "your-bucket"
    
    # 數據保留策略
    HOT_DATA_RETENTION = "30d"  # 熱數據保留 30 天
    WARM_DATA_RETENTION = "180d"  # 溫數據保留 180 天

    SECRET_KEY = 'your-super-secret-key-here'  # 使用一個強密鑰，在生產環境中應該使用環境變量

    # 新增配置项
    API_BASE_URL = "http://your-api-domain.com/api"
    API_TOKEN = "your_api_token_here"
    MODEL_HISTORY_LIMIT = 10  # 保留的歷史模型版本數量
    SALES_PREDICT_FEATURES = [
        'order_year', 
        'order_month',
        'customer_type',
        'dept_id',
        'payment_method'
    ]

    # Flask 應用配置
    PERMANENT_SESSION_LIFETIME = 3600  # 會話超時時間（秒）
    SEND_FILE_MAX_AGE_DEFAULT = 3600
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    # CORS 配置
    CORS_ORIGINS = [
        "https://stk.ai-daniel.org",
        "https://enterprise.ai-daniel.org",
        "http://localhost:8088",
        "http://localhost:8085",
        "http://localhost:5505",
        "http://0.0.0.0:8088"
    ]
    CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    CORS_ALLOW_HEADERS = ["Content-Type", "Authorization", "X-Requested-With", "Accept", "Origin"]
    CORS_EXPOSE_HEADERS = ["Content-Type", "Authorization"]
    CORS_MAX_AGE = 3600
    CORS_SUPPORTS_CREDENTIALS = True

    # SocketIO 配置（python-socketio）
    SOCKETIO_PING_TIMEOUT = 60
    SOCKETIO_PING_INTERVAL = 25
    
    # 異步任務配置
    ASYNC_TASK_TIMEOUT = 3600  # 異步任務超時時間（秒）
    
    # Hypercorn 配置
    HYPERCORN_WORKERS = 4  # 根據 CPU 核心數調整
    HYPERCORN_KEEP_ALIVE = 120
    HYPERCORN_TIMEOUT = 120
    HYPERCORN_MAX_REQUESTS = 1000
    HYPERCORN_MAX_REQUESTS_JITTER = 50
    HYPERCORN_BIND = ["0.0.0.0:5505"]
    HYPERCORN_WORKER_CLASS = "asyncio"