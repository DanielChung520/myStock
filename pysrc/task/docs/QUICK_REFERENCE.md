# Task 系統開發快速參考

## 快速引用

### 1. 基本引用方式

```python
# 添加路徑並引用
import sys
import os

# 從 AI 模組引用 (推薦)
task_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'task')
if task_path not in sys.path:
    sys.path.append(task_path)

from task.core.task_manager import task_manager

# 提交任務
result = task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="save_message",
    data={"content": "Hello World"}
)
```

### 2. 錯誤處理模板

```python
try:
    result = task_manager.submit_chat_task(
        user_id=user_id,
        room_id=room_id,
        action="process_completion",
        data={"message": message}
    )
    
    if result.get('status') == 'success':
        logger.info(f"任務提交成功: {result.get('task_id')}")
    else:
        logger.warning(f"任務提交失敗: {result.get('error')}")
        # 實現回退邏輯
        
except Exception as e:
    logger.error(f"Task 系統調用失敗: {str(e)}")
    # 實現回退邏輯
```

## 任務類型

### 聊天任務
```python
# 保存消息
task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="save_message",
    data={"content": "消息內容", "role": "user"}
)

# 處理聊天完成
task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="process_completion",
    data={"message": "用戶消息", "user_role": "助手"}
)
```

### 向量化任務
```python
task_manager.submit_vector_task(
    user_id="user123",
    content="需要向量化的內容",
    metadata={"source": "chat", "timestamp": "2024-01-01T00:00:00Z"}
)
```

### 分析任務
```python
task_manager.submit_analysis_task(
    user_id="user123",
    data_type="chat_history",
    analysis_type="semantic",
    parameters={"time_range": "7d", "topics": ["投資", "技術"]}
)
```

### 通用任務
```python
task_manager.submit_generic_task(
    task_type="data_cleanup",
    task_data={
        "user_id": "user123",
        "cleanup_type": "old_messages",
        "retention_days": 30
    }
)
```

## 擴展新任務

### 1. 定義任務
```python
# tasks/custom_tasks.py
from celery import shared_task
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True)
def custom_processing_task(self, user_id: str, data: dict):
    """自定義處理任務"""
    try:
        logger.info(f"開始處理自定義任務: user_id={user_id}")
        
        # 執行具體的業務邏輯
        result = process_custom_data(data)
        
        # 更新任務狀態
        self.update_state(
            state='SUCCESS',
            meta={'result': result}
        )
        
        return result
        
    except Exception as e:
        logger.error(f"自定義任務執行失敗: {str(e)}")
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

def process_custom_data(data: dict):
    """處理自定義數據"""
    return {"status": "success", "processed": True}
```

### 2. 註冊任務
```python
# core/celery_app_simple.py
from tasks.custom_tasks import custom_processing_task

CELERY_TASKS = {
    # ... 現有任務
    'custom_processing': custom_processing_task,
}
```

### 3. 擴展管理器
```python
# core/task_manager.py
def submit_custom_task(self, user_id: str, data: dict) -> dict:
    """提交自定義任務"""
    try:
        task = self.celery_app.send_task(
            'custom_processing',
            args=[user_id, data],
            queue='default'
        )
        
        return {
            'status': 'success',
            'task_id': task.id,
            'message': '自定義任務已提交'
        }
        
    except Exception as e:
        logger.error(f"提交自定義任務失敗: {str(e)}")
        return {
            'status': 'error',
            'error': str(e)
        }
```

### 4. 添加 API
```python
# core/api_server.py
@app.route('/api/tasks/custom', methods=['POST'])
def submit_custom_task():
    """提交自定義任務 API"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        task_data = data.get('data', {})
        
        if not user_id:
            return jsonify({'error': '缺少 user_id 參數'}), 400
        
        result = task_manager.submit_custom_task(user_id, task_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

## 配置管理

### 讀取配置
```python
import configparser
import os

def get_task_config():
    """獲取 Task 系統配置"""
    config = configparser.ConfigParser()
    config_path = os.path.join(os.path.dirname(__file__), '..', 'task', 'config', 'config.ini')
    config.read(config_path)
    return config

# 使用配置
config = get_task_config()
api_port = config.get('service', 'api_port', fallback='5001')
```

### 環境變量
```bash
# 啟用/禁用 Task 系統
export USE_TASK_SYSTEM=true

# 設置超時時間
export TASK_TIMEOUT=30

# 設置重試次數
export TASK_RETRY_COUNT=3
```

## 監控和調試

### 檢查任務狀態
```python
def check_task_status(task_id: str):
    """檢查任務狀態"""
    try:
        result = task_manager.get_task_status(task_id)
        
        if result.get('status') == 'SUCCESS':
            return result.get('result')
        elif result.get('status') == 'FAILURE':
            logger.error(f"任務執行失敗: {result.get('error')}")
            return None
        else:
            # 任務仍在執行中
            return None
            
    except Exception as e:
        logger.error(f"檢查任務狀態失敗: {str(e)}")
        return None
```

### 清除任務功能

#### 程式碼調用
```python
# 清除失敗的任務
result = task_manager.clear_failed_tasks(
    task_type="chat",  # 可選：只清除特定類型的失敗任務
    user_id="user123",  # 可選：只清除特定用戶的失敗任務
    days_old=7  # 可選：只清除7天前的失敗任務
)

# 清除特定任務
result = task_manager.clear_specific_task("task_id_here")

# 清除舊任務
result = task_manager.clear_old_tasks(
    days_old=7,  # 清除7天前的任務
    task_type="chat"  # 可選：只清除特定類型的舊任務
)

# 清除所有任務（危險操作）
result = task_manager.clear_all_tasks(confirm=True)
```

#### API 調用
```bash
# 清除失敗的任務
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "chat",
    "user_id": "user123", 
    "days_old": 7
  }'

# 清除特定任務
curl -X POST http://localhost:5001/api/tasks/clear/specific \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "task_id_here"
  }'

# 清除舊任務
curl -X POST http://localhost:5001/api/tasks/clear/old \
  -H "Content-Type: application/json" \
  -d '{
    "days_old": 7,
    "task_type": "chat"
  }'

# 清除所有任務（危險操作）
curl -X POST http://localhost:5001/api/tasks/clear/all \
  -H "Content-Type: application/json" \
  -d '{
    "confirm": true
  }'
```

#### 命令行腳本
```bash
# 查看失敗的任務
python scripts/clear_tasks.py list-failed

# 清除所有失敗的任務
python scripts/clear_tasks.py clear-failed

# 清除特定類型的失敗任務
python scripts/clear_tasks.py clear-failed --task-type chat

# 清除特定用戶的失敗任務
python scripts/clear_tasks.py clear-failed --user-id user123

# 清除7天前的失敗任務
python scripts/clear_tasks.py clear-failed --days-old 7

# 清除特定任務
python scripts/clear_tasks.py clear-specific --task-id task_id_here

# 清除舊任務
python scripts/clear_tasks.py clear-old --days-old 7 --task-type chat
```

#### 任務監控和統計
```python
# 獲取隊列狀態
queue_status = task_manager.get_queue_status()

# 獲取任務歷史
task_history = task_manager.get_task_history(limit=100)

# 獲取任務統計
task_stats = task_manager.get_task_statistics()

# 取消任務
result = task_manager.cancel_task("task_id_here")
```

### 調試技巧
```python
# 啟用詳細日誌
import logging
logging.basicConfig(level=logging.DEBUG)

# 檢查路徑
import sys
print("Python 路徑:", sys.path)

# 檢查服務狀態
import requests
try:
    response = requests.get("http://localhost:5001/health")
    print("API 服務狀態:", response.status_code)
except Exception as e:
    print("API 服務不可用:", str(e))
```

## 最佳實踐

### 1. 模組化設計
```python
class BusinessTaskProcessor:
    """業務任務處理器"""
    
    def __init__(self):
        self.task_manager = None
        self._init_task_manager()
    
    def _init_task_manager(self):
        """初始化任務管理器"""
        try:
            import sys
            import os
            task_path = os.path.join(os.path.dirname(__file__), '..', '..', 'task')
            if task_path not in sys.path:
                sys.path.append(task_path)
            
            from task.core.task_manager import task_manager
            self.task_manager = task_manager
            
        except Exception as e:
            logger.error(f"初始化任務管理器失敗: {str(e)}")
    
    def process_business_data(self, user_id: str, data: dict):
        """處理業務數據"""
        if not self.task_manager:
            logger.warning("任務管理器不可用，使用本地處理")
            return self._local_process(data)
        
        return self.task_manager.submit_generic_task(
            task_type="business_processing",
            task_data={"user_id": user_id, "data": data}
        )
    
    def _local_process(self, data: dict):
        """本地處理（回退方案）"""
        return {"status": "local_processed", "result": data}
```

### 2. 配置驅動
```python
def get_task_config():
    """獲取任務配置"""
    config = {
        'use_task_system': True,
        'task_timeout': 30,
        'retry_count': 3,
        'fallback_enabled': True
    }
    
    # 從環境變量讀取
    import os
    if os.getenv('USE_TASK_SYSTEM'):
        config['use_task_system'] = os.getenv('USE_TASK_SYSTEM').lower() == 'true'
    
    return config

def submit_task_with_config(user_id: str, task_data: dict):
    """根據配置提交任務"""
    config = get_task_config()
    
    if config['use_task_system']:
        return submit_to_task_system(user_id, task_data)
    else:
        return process_locally(task_data)
```

### 3. 監控裝飾器
```python
import time
from functools import wraps

def monitor_task_execution(func):
    """任務執行監控裝飾器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            logger.info(f"任務執行成功: {func.__name__}, 耗時: {execution_time:.2f}秒")
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"任務執行失敗: {func.__name__}, 耗時: {execution_time:.2f}秒, 錯誤: {str(e)}")
            raise
    
    return wrapper

@monitor_task_execution
def submit_monitored_task(user_id: str, task_data: dict):
    """帶監控的任務提交"""
    return task_manager.submit_generic_task(
        task_type="monitored_task",
        task_data={"user_id": user_id, "data": task_data}
    )
```

## 常見問題

### 模組導入失敗
```python
# 解決方案：檢查路徑
import sys
print("Python 路徑:", sys.path)

# 確保 task 模組路徑正確
task_path = os.path.join(os.path.dirname(__file__), '..', 'task')
print("Task 路徑:", task_path)
```

### 任務提交失敗
```python
# 解決方案：檢查服務狀態
import requests

try:
    response = requests.get("http://localhost:5001/health")
    print("API 服務狀態:", response.status_code)
except Exception as e:
    print("API 服務不可用:", str(e))
```

### Redis 連接失敗
```python
# 解決方案：檢查 Redis
import redis

try:
    r = redis.Redis(host='localhost', port=6379, db=0)
    r.ping()
    print("Redis 連接正常")
except Exception as e:
    print("Redis 連接失敗:", str(e))
```

## 總結

開發時引用 Task 系統需要注意：

1. **路徑引用**: 使用動態路徑，避免硬編碼
2. **錯誤處理**: 總是包含錯誤處理和回退邏輯
3. **配置管理**: 使用配置文件管理系統行為
4. **日誌記錄**: 統一的日誌記錄便於調試
5. **監控指標**: 添加執行時間和成功率監控
6. **模組化**: 將任務邏輯封裝在獨立模組中

遵循這些原則，可以確保 Task 系統的穩定性和可維護性。

## Celery 任務設計原則
- Task 系統的 Celery 任務（如 ai_tasks.py）**只負責調度，不直接執行業務邏輯**。
- Celery 任務內容應該是「呼叫應用端 HTTP API」。
- 應用端（如 Flask/AI 服務）才是實際執行者。

## Celery 任務範例
```python
# tasks/ai_tasks.py
@celery_app.task(bind=True)
def save_chat_message(self, user_id, room_id, content, role="user"):
    # 調用應用端 API
    result = requests.post("http://localhost:5505/api/ai/chat/save_message", json={
        "user_id": user_id,
        "room_id": room_id,
        "content": content,
        "role": role
    })
    return result.json()
```

## 引用 task_manager 建議
- 應用端直接 `from task.core.task_manager import task_manager`。
- 若遇到循環導入，請用「動態導入」方式。

## 錯誤處理
- Celery 任務內部 API 調用失敗時，應記錄日誌並回傳錯誤。 