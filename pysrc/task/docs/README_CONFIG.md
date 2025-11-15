# Task 服務配置說明

## 配置方式

### 方式一：使用 ini 配置文件（推薦）

編輯 `config/config.ini` 文件：

```ini
[service]
# 服務端口配置
api_port = 5001
flower_port = 5555

[redis]
# Redis 配置
host = localhost
port = 6379
db = 0

[celery]
# Celery 配置
concurrency = 4
queue = default
hostname = worker@%h

[logging]
# 日誌配置
level = info
api_log_file = api.log
worker_log_file = worker.log
beat_log_file = beat.log
flower_log_file = flower.log

[system]
# 系統配置
pid_file = task_pids.txt
startup_delay = 3
final_delay = 5
```

### 方式二：修改腳本變量

編輯 `scripts/restart_with_config.sh` 腳本開頭的變量設置：

```bash
# ===== 可配置變量 =====
# 服務端口配置
API_PORT=5001
FLOWER_PORT=5555

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Celery 配置
CELERY_CONCURRENCY=4
CELERY_QUEUE=default
CELERY_HOSTNAME=worker@%h

# 日誌配置
LOG_LEVEL=info
API_LOG_FILE=api.log
WORKER_LOG_FILE=worker.log
BEAT_LOG_FILE=beat.log
FLOWER_LOG_FILE=flower.log

# 進程 ID 文件
PID_FILE=task_pids.txt

# 服務啟動延遲（秒）
STARTUP_DELAY=3
FINAL_DELAY=5
```

## 常用配置修改

### 修改端口

```ini
# 在 config/config.ini 中修改
[service]
api_port = 8080        # API 服務端口
flower_port = 8081     # Flower 監控端口
```

### 修改 Redis 配置

```ini
# 在 config/config.ini 中修改
[redis]
host = 192.168.1.100   # Redis 主機
port = 6380            # Redis 端口
db = 1                 # Redis 數據庫
```

### 修改 Celery 配置

```ini
# 在 config/config.ini 中修改
[celery]
concurrency = 8        # Worker 並發數
queue = high           # 隊列名稱
hostname = prod_worker@%h  # Worker 主機名
```

### 修改日誌配置

```ini
# 在 config/config.ini 中修改
[logging]
level = debug          # 日誌級別 (debug, info, warning, error)
api_log_file = api_debug.log      # API 日誌文件
worker_log_file = worker_debug.log # Worker 日誌文件
```

## 啟動服務

### 使用配置文件啟動

```bash
# 在 pysrc/task/ 目錄下執行
./start_task      # 啟動服務
./restart_task    # 重啟服務
./stop_task       # 停止服務
./check_task      # 檢查狀態
```

### 腳本自動尋找配置

系統會自動依序尋找配置文件：
1. `../config/config.ini`
2. `./config/config.ini`
3. `./config.ini`

如果找不到配置文件，會顯示錯誤信息並提供範例。

## 環境變量覆蓋

系統支持通過環境變量覆蓋配置：

```bash
# 設置環境變量
export API_PORT=8080
export CELERY_CONCURRENCY=8
export LOG_LEVEL=debug

# 重啟服務
./restart_task
```

## 配置驗證

### 檢查配置是否生效

```bash
# 啟動時會顯示當前配置
./start_task

# 輸出範例：
# === Task 服務配置 ===
# API 端口: 5001
# Flower 端口: 5555
# Redis: localhost:6379/0
# Celery 並發數: 4
# Celery 隊列: default
# 日誌級別: info
```

### 配置文件語法檢查

```bash
# 檢查 ini 文件語法
python -c "
import configparser
config = configparser.ConfigParser()
config.read('config/config.ini')
print('配置文件語法正確')
"
```

## 高級配置

### 多環境配置

可以為不同環境創建不同的配置文件：

```bash
# 開發環境
cp config/config.ini config/config_dev.ini

# 生產環境
cp config/config.ini config/config_prod.ini

# 測試環境
cp config/config.ini config/config_test.ini
```

然後修改對應的配置值。

### 日誌輪轉配置

```ini
[logging]
# 日誌輪轉配置
max_bytes = 10485760    # 10MB
backup_count = 5        # 保留 5 個備份文件
```

### 性能調優

```ini
[celery]
# 性能調優配置
concurrency = 8         # 增加並發數
prefetch_multiplier = 4 # 預取倍數
task_acks_late = true   # 延遲確認
worker_max_tasks_per_child = 1000  # 最大任務數
```

## 故障排除

### 配置問題

1. **配置文件找不到**
   ```bash
   # 檢查文件是否存在
   ls -la config/config.ini
   
   # 創建默認配置
   cp config/config.ini.example config/config.ini
   ```

2. **配置值無效**
   ```bash
   # 檢查配置語法
   python -c "import configparser; configparser.ConfigParser().read('config/config.ini')"
   ```

3. **環境變量不生效**
   ```bash
   # 檢查環境變量
   echo $API_PORT
   echo $CELERY_CONCURRENCY
   
   # 重新設置環境變量
   export API_PORT=8080
   ./restart_task
   ```

### 常見錯誤

1. **端口被佔用**
   ```bash
   # 檢查端口使用情況
   lsof -i :5001
   lsof -i :5555
   
   # 修改配置文件中的端口
   vim config/config.ini
   ```

2. **Redis 連接失敗**
   ```bash
   # 檢查 Redis 服務
   redis-cli ping
   
   # 修改 Redis 配置
   vim config/config.ini
   ```

3. **權限問題**
   ```bash
   # 檢查文件權限
   ls -la config/config.ini
   
   # 修改權限
   chmod 644 config/config.ini
   ```

## 最佳實踐

### 配置管理

1. **版本控制**
   - 將配置文件加入版本控制
   - 使用 `.gitignore` 排除敏感信息

2. **備份配置**
   ```bash
   # 備份當前配置
   cp config/config.ini config/config.ini.backup
   
   # 恢復配置
   cp config/config.ini.backup config/config.ini
   ```

3. **配置模板**
   ```bash
   # 創建配置模板
   cp config/config.ini config/config.ini.template
   
   # 從模板創建新配置
   cp config/config.ini.template config/config.ini
   ```

### 安全考慮

1. **敏感信息**
   - 不要在配置文件中存儲密碼
   - 使用環境變量存儲敏感信息

2. **文件權限**
   ```bash
   # 設置適當的權限
   chmod 644 config/config.ini
   chmod 755 scripts/
   ```

3. **網絡安全**
   - 生產環境中限制 Redis 訪問
   - 使用防火牆保護服務端口

## 配置參考

### 完整配置範例

```ini
[service]
# 服務端口配置
api_port = 5001
flower_port = 5555

[redis]
# Redis 配置
host = localhost
port = 6379
db = 0
password = 
ssl = false

[celery]
# Celery 配置
concurrency = 4
queue = default
hostname = worker@%h
prefetch_multiplier = 4
task_acks_late = false
worker_max_tasks_per_child = 1000

[logging]
# 日誌配置
level = info
api_log_file = api.log
worker_log_file = worker.log
beat_log_file = beat.log
flower_log_file = flower.log
max_bytes = 10485760
backup_count = 5

[system]
# 系統配置
pid_file = task_pids.txt
startup_delay = 3
final_delay = 5
max_retries = 3
retry_delay = 5
```

### 配置項說明

| 配置項 | 說明 | 默認值 | 可選值 |
|--------|------|--------|--------|
| api_port | API 服務端口 | 5001 | 1024-65535 |
| flower_port | Flower 監控端口 | 5555 | 1024-65535 |
| redis_host | Redis 主機 | localhost | IP 地址或主機名 |
| redis_port | Redis 端口 | 6379 | 1-65535 |
| redis_db | Redis 數據庫 | 0 | 0-15 |
| celery_concurrency | Worker 並發數 | 4 | 1-32 |
| celery_queue | 任務隊列名稱 | default | 自定義隊列名 |
| log_level | 日誌級別 | info | debug, info, warning, error |
| startup_delay | 啟動延遲（秒） | 3 | 1-30 |
| final_delay | 最終延遲（秒） | 5 | 1-60 | 