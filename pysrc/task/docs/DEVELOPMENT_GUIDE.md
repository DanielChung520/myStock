# Task 系統開發指南

## 概述

本文檔說明如何在開發中引用 Task 系統，以及如何擴展新的任務類型。Task 系統採用模組化設計，支持靈活的任務定義和執行。

## 目錄結構

```
pysrc/task/
├── core/                 # 核心組件
│   ├── task_manager.py   # 任務管理器 (主要引用點)
│   ├── api_server.py     # API 服務器
│   └── celery_app_simple.py  # Celery 配置
├── tasks/                # 任務定義
│   ├── ai_tasks.py       # AI 相關任務
│   └── generic_tasks.py  # 通用任務
└── config/               # 配置文件
    └── config.ini        # 系統配置
```

## 引用方式

### 1. 直接引用 Task Manager

```python
# 在其他模組中引用
import sys
import os

# 添加 task 模組路徑
task_path = os.path.join(os.path.dirname(__file__), '..', 'task')
if task_path not in sys.path:
    sys.path.append(task_path)

from core.task_manager import task_manager

# 提交任務
result = task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="save_message",
    data={"content": "Hello World"}
)
```

### 2. 使用相對路徑引用

```python
# 從 AI 模組引用 (推薦方式)
import sys
import os

# 添加 task 模組路徑
task_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'task')
if task_path not in sys.path:
    sys.path.append(task_path)

from task.core.task_manager import task_manager

# 提交任務
result = task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="process_completion",
    data={
        "message": "用戶消息",
        "user_role": "助手"
    }
)
```

### 3. 通過 API 調用

```python
import requests

# 提交聊天任務
response = requests.post(
    "http://localhost:5001/api/tasks/chat",
    json={
        "user_id": "user123",
        "room_id": "room456",
        "action": "save_message",
        "data": {"content": "Hello World"}
    }
)

# 提交向量化任務
response = requests.post(
    "http://localhost:5001/api/tasks/vector",
    json={
        "user_id": "user123",
        "content": "需要向量化的內容",
        "metadata": {"source": "chat"}
    }
)
```

## 任務類型

### 1. 聊天任務 (Chat Tasks)

```python
# 提交聊天相關任務
result = task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="save_message",        # 保存消息
    data={
        "content": "消息內容",
        "role": "user"            # user 或 ai
    }
)

result = task_manager.submit_chat_task(
    user_id="user123",
    room_id="room456",
    action="process_completion",  # 處理聊天完成
    data={
        "message": "用戶消息",
        "user_role": "助手"
    }
)
```

### 2. 向量化任務 (Vector Tasks)

```python
# 提交向量化任務
result = task_manager.submit_vector_task(
    user_id="user123",
    content="需要向量化的內容",
    metadata={
        "source": "chat",
        "timestamp": "2024-01-01T00:00:00Z"
    }
)
```

### 3. 分析任務 (Analysis Tasks)

```python
# 提交分析任務
result = task_manager.submit_analysis_task(
    user_id="user123",
    data_type="chat_history",
    analysis_type="semantic",
    parameters={
        "time_range": "7d",
        "topics": ["投資", "技術"]
    }
)
```

### 4. 通用任務 (Generic Tasks)

```python
# 提交通用任務
result = task_manager.submit_generic_task(
    task_type="data_cleanup",
    task_data={
        "user_id": "user123",
        "cleanup_type": "old_messages",
        "retention_days": 30
    }
)
```

## 擴展新任務類型

### 1. 定義新任務

在 `tasks/` 目錄下創建新的任務文件：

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
    # 實現具體的業務邏輯
    return {"status": "success", "processed": True}
```

### 2. 註冊任務

在 `core/celery_app_simple.py` 中註冊新任務：

```python
# core/celery_app_simple.py
from tasks.custom_tasks import custom_processing_task

# 在 CELERY_TASKS 字典中添加新任務
CELERY_TASKS = {
    # ... 現有任務
    'custom_processing': custom_processing_task,
}
```

### 3. 擴展任務管理器

在 `core/task_manager.py` 中添加新的提交方法：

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

### 4. 添加 API 端點

在 `core/api_server.py` 中添加新的 API 端點：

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

## 開發注意事項

### 1. 路徑引用

```python
# 正確的路徑引用方式
import sys
import os

# 動態添加路徑，避免硬編碼
current_dir = os.path.dirname(os.path.abspath(__file__))
task_path = os.path.join(current_dir, '..', 'task')

if task_path not in sys.path:
    sys.path.append(task_path)

# 然後引用
from core.task_manager import task_manager
```

### 2. 錯誤處理

```python
# 總是包含錯誤處理
try:
    result = task_manager.submit_chat_task(
        user_id=user_id,
        room_id=room_id,
        action="save_message",
        data={"content": message}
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

### 3. 任務狀態檢查

```python
# 檢查任務執行狀態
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

### 4. 配置管理

```python
# 讀取 Task 系統配置
import configparser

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

### 5. 日誌記錄

```python
# 統一的日誌記錄
import logging

logger = logging.getLogger(__name__)

def submit_task_with_logging(user_id: str, task_data: dict):
    """帶日誌記錄的任務提交"""
    logger.info(f"準備提交任務: user_id={user_id}, task_type={task_data.get('type')}")
    
    try:
        result = task_manager.submit_generic_task(
            task_type=task_data.get('type'),
            task_data=task_data
        )
        
        if result.get('status') == 'success':
            logger.info(f"任務提交成功: {result.get('task_id')}")
        else:
            logger.warning(f"任務提交失敗: {result.get('error')}")
            
        return result
        
    except Exception as e:
        logger.error(f"任務提交異常: {str(e)}")
        raise
```

## 最佳實踐

### 1. 模組化設計

```python
# 將任務邏輯封裝在獨立的模組中
# tasks/business_tasks.py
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
            
            from core.task_manager import task_manager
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
            task_data={
                "user_id": user_id,
                "data": data
            }
        )
    
    def _local_process(self, data: dict):
        """本地處理（回退方案）"""
        # 實現本地處理邏輯
        return {"status": "local_processed", "result": data}
```

### 2. 配置驅動

```python
# 使用配置驅動任務執行
def get_task_config():
    """獲取任務配置"""
    config = {
        'use_task_system': True,
        'task_timeout': 30,
        'retry_count': 3,
        'fallback_enabled': True
    }
    
    # 可以從配置文件或環境變量讀取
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

### 3. 監控和指標

```python
# 添加任務監控
import time
from functools import wraps

def monitor_task_execution(func):
    """任務執行監控裝飾器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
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

## 故障排除

### 1. 常見問題

**問題**: 模組導入失敗
```python
# 解決方案：檢查路徑
import sys
print("Python 路徑:", sys.path)

# 確保 task 模組路徑正確
task_path = os.path.join(os.path.dirname(__file__), '..', 'task')
print("Task 路徑:", task_path)
```

**問題**: 任務提交失敗
```python
# 解決方案：檢查服務狀態
import requests

try:
    response = requests.get("http://localhost:5001/health")
    print("API 服務狀態:", response.status_code)
except Exception as e:
    print("API 服務不可用:", str(e))
```

**問題**: Redis 連接失敗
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

### 2. 調試技巧

```python
# 啟用詳細日誌
import logging
logging.basicConfig(level=logging.DEBUG)

# 檢查任務狀態
def debug_task(task_id: str):
    """調試任務狀態"""
    try:
        result = task_manager.get_task_status(task_id)
        print(f"任務狀態: {result}")
        
        if result.get('status') == 'FAILURE':
            print(f"失敗原因: {result.get('error')}")
            
    except Exception as e:
        print(f"調試失敗: {str(e)}")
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
- `tasks/` 目錄下的 Celery 任務只做「HTTP API 調度」。
- 所有業務邏輯都應在應用端（Flask/AI 服務）實現。

## 擴展新任務範例
```python
# tasks/custom_tasks.py
@celery_app.task(bind=True)
def custom_processing_task(self, user_id, data):
    # 調用應用端 API
    result = requests.post("http://localhost:5505/api/your_service/xxx", json={
        "user_id": user_id,
        "data": data
    })
    return result.json()
```

## 循環導入解法
- 所有跨模組調用都用「動態導入」。
- `core/__init__.py` 只暴露 celery_app，task_manager 用 get_task_manager() 延遲導入。

## 最佳實踐
- Task 系統只負責調度，應用端負責業務。
- 這樣可保證 Task 系統獨立、可維護、易擴展。

## 任務管理功能

### 1. 任務狀態檢查

```python
# 檢查任務執行狀態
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

### 2. 任務清除功能

#### 2.1 程式碼調用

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

#### 2.2 API 調用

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

#### 2.3 命令行腳本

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

### 3. 任務監控和統計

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

### 4. 任務清除最佳實踐

```python
# 定期清理任務的示例
def cleanup_tasks():
    """定期清理任務"""
    try:
        # 1. 清理失敗的任務
        failed_result = task_manager.clear_failed_tasks(days_old=1)
        logger.info(f"清理失敗任務: {failed_result}")
        
        # 2. 清理舊的完成任務
        old_result = task_manager.clear_old_tasks(days_old=7)
        logger.info(f"清理舊任務: {old_result}")
        
        # 3. 檢查隊列狀態
        queue_status = task_manager.get_queue_status()
        logger.info(f"隊列狀態: {queue_status}")
        
    except Exception as e:
        logger.error(f"清理任務失敗: {str(e)}")

# 安全清除所有任務
def safe_clear_all_tasks():
    """安全清除所有任務"""
    try:
        # 先檢查當前任務數量
        stats = task_manager.get_task_statistics()
        total_tasks = stats.get('total_tasks', 0)
        
        if total_tasks > 1000:  # 如果任務太多
            logger.warning(f"任務數量過多: {total_tasks}")
            # 先清理失敗和舊任務
            task_manager.clear_failed_tasks()
            task_manager.clear_old_tasks(days_old=1)
            
        # 最後清除所有任務
        result = task_manager.clear_all_tasks(confirm=True)
        logger.info(f"清除所有任務: {result}")
        
    except Exception as e:
        logger.error(f"清除所有任務失敗: {str(e)}")
```

### 5. 任務清除配置

```python
# 任務清除配置示例
TASK_CLEANUP_CONFIG = {
    'auto_cleanup_enabled': True,
    'cleanup_interval_hours': 24,  # 每24小時清理一次
    'failed_task_retention_days': 1,  # 失敗任務保留1天
    'completed_task_retention_days': 7,  # 完成任務保留7天
    'max_tasks_before_cleanup': 1000,  # 超過1000個任務時觸發清理
    'cleanup_batch_size': 100  # 每次清理100個任務
}

def auto_cleanup_tasks():
    """自動清理任務"""
    config = TASK_CLEANUP_CONFIG
    
    if not config['auto_cleanup_enabled']:
        return
    
    try:
        # 檢查是否需要清理
        stats = task_manager.get_task_statistics()
        total_tasks = stats.get('total_tasks', 0)
        
        if total_tasks > config['max_tasks_before_cleanup']:
            logger.info(f"觸發自動清理，當前任務數: {total_tasks}")
            
            # 清理失敗任務
            task_manager.clear_failed_tasks(
                days_old=config['failed_task_retention_days']
            )
            
            # 清理舊任務
            task_manager.clear_old_tasks(
                days_old=config['completed_task_retention_days']
            )
            
    except Exception as e:
        logger.error(f"自動清理失敗: {str(e)}")
``` 