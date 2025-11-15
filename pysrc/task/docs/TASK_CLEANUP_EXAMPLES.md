# Task 清除功能使用示例

## 概述

本文檔提供 Task 系統清除功能的詳細使用示例，包括 API 調用、命令行腳本和程式碼調用。

## 快速開始

### 1. 檢查當前任務狀態

```bash
# 檢查 API 服務狀態
curl -X GET http://localhost:5001/health

# 查看任務歷史
curl -X GET http://localhost:5001/api/tasks/history

# 查看隊列狀態
curl -X GET http://localhost:5001/api/queues/status
```

### 2. 查看失敗的任務

```bash
# 使用命令行腳本
python scripts/clear_tasks.py list-failed

# 使用 API
curl -X GET http://localhost:5001/api/tasks/history | jq '.data[] | select(.current_state == "FAILURE")'
```

## 清除功能示例

### 1. 清除失敗的任務

#### 清除所有失敗的任務
```bash
# 命令行腳本
python scripts/clear_tasks.py clear-failed

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{}'
```

#### 清除特定類型的失敗任務
```bash
# 清除聊天類型的失敗任務
python scripts/clear_tasks.py clear-failed --task-type chat

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{"task_type": "chat"}'
```

#### 清除特定用戶的失敗任務
```bash
# 清除特定用戶的失敗任務
python scripts/clear_tasks.py clear-failed --user-id Daniel520

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{"user_id": "Daniel520"}'
```

#### 清除指定天數前的失敗任務
```bash
# 清除7天前的失敗任務
python scripts/clear_tasks.py clear-failed --days-old 7

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{"days_old": 7}'
```

#### 組合條件清除
```bash
# 清除特定用戶7天前的聊天失敗任務
python scripts/clear_tasks.py clear-failed --task-type chat --user-id Daniel520 --days-old 7

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/failed \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "chat",
    "user_id": "Daniel520",
    "days_old": 7
  }'
```

### 2. 清除特定任務

```bash
# 清除特定任務ID
python scripts/clear_tasks.py clear-specific --task-id abc123-def456

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/specific \
  -H "Content-Type: application/json" \
  -d '{"task_id": "abc123-def456"}'
```

### 3. 清除舊任務

#### 清除所有舊任務
```bash
# 清除7天前的所有任務
python scripts/clear_tasks.py clear-old --days-old 7

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/old \
  -H "Content-Type: application/json" \
  -d '{"days_old": 7}'
```

#### 清除特定類型的舊任務
```bash
# 清除7天前的聊天任務
python scripts/clear_tasks.py clear-old --days-old 7 --task-type chat

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/old \
  -H "Content-Type: application/json" \
  -d '{
    "days_old": 7,
    "task_type": "chat"
  }'
```

### 4. 清除所有任務（危險操作）

```bash
# 清除所有任務（需要確認）
python scripts/clear_tasks.py clear-all --confirm

# API 調用
curl -X POST http://localhost:5001/api/tasks/clear/all \
  -H "Content-Type: application/json" \
  -d '{"confirm": true}'
```

## 程式碼調用示例

### Python 程式碼示例

```python
import sys
import os

# 添加 task 模組路徑
task_path = os.path.join(os.path.dirname(__file__), '..', 'task')
if task_path not in sys.path:
    sys.path.append(task_path)

from core.task_manager import task_manager

def cleanup_examples():
    """任務清除示例"""
    
    # 1. 清除失敗的任務
    print("=== 清除失敗的任務 ===")
    result = task_manager.clear_failed_tasks(
        task_type="chat",
        user_id="Daniel520",
        days_old=7
    )
    print(f"結果: {result}")
    
    # 2. 清除特定任務
    print("\n=== 清除特定任務 ===")
    result = task_manager.clear_specific_task("task_id_here")
    print(f"結果: {result}")
    
    # 3. 清除舊任務
    print("\n=== 清除舊任務 ===")
    result = task_manager.clear_old_tasks(
        days_old=7,
        task_type="chat"
    )
    print(f"結果: {result}")
    
    # 4. 獲取統計信息
    print("\n=== 獲取統計信息 ===")
    stats = task_manager.get_task_statistics()
    print(f"統計: {stats}")
    
    # 5. 獲取隊列狀態
    print("\n=== 獲取隊列狀態 ===")
    queue_status = task_manager.get_queue_status()
    print(f"隊列狀態: {queue_status}")

if __name__ == "__main__":
    cleanup_examples()
```

### 定期清理腳本

```python
#!/usr/bin/env python3
"""
定期任務清理腳本
建議設置為 cron job 定期執行
"""

import sys
import os
import logging
from datetime import datetime

# 添加 task 模組路徑
task_path = os.path.join(os.path.dirname(__file__), '..', 'task')
if task_path not in sys.path:
    sys.path.append(task_path)

from core.task_manager import task_manager

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def daily_cleanup():
    """每日清理任務"""
    logger.info("開始每日任務清理")
    
    try:
        # 1. 清理失敗的任務（保留1天）
        failed_result = task_manager.clear_failed_tasks(days_old=1)
        logger.info(f"清理失敗任務: {failed_result}")
        
        # 2. 清理舊的完成任務（保留7天）
        old_result = task_manager.clear_old_tasks(days_old=7)
        logger.info(f"清理舊任務: {old_result}")
        
        # 3. 檢查隊列狀態
        queue_status = task_manager.get_queue_status()
        logger.info(f"隊列狀態: {queue_status}")
        
        # 4. 獲取統計信息
        stats = task_manager.get_task_statistics()
        logger.info(f"任務統計: {stats}")
        
    except Exception as e:
        logger.error(f"清理任務失敗: {str(e)}")
        raise

def weekly_cleanup():
    """每週深度清理"""
    logger.info("開始每週深度清理")
    
    try:
        # 1. 清理所有失敗的任務
        failed_result = task_manager.clear_failed_tasks()
        logger.info(f"清理所有失敗任務: {failed_result}")
        
        # 2. 清理30天前的所有任務
        old_result = task_manager.clear_old_tasks(days_old=30)
        logger.info(f"清理30天前任務: {old_result}")
        
    except Exception as e:
        logger.error(f"深度清理失敗: {str(e)}")
        raise

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='任務清理腳本')
    parser.add_argument('--type', choices=['daily', 'weekly'], 
                       default='daily', help='清理類型')
    
    args = parser.parse_args()
    
    if args.type == 'daily':
        daily_cleanup()
    else:
        weekly_cleanup()
    
    logger.info("任務清理完成")
```

## 監控和調試

### 檢查清理結果

```bash
# 檢查清理後的任務數量
curl -X GET http://localhost:5001/api/tasks/statistics | jq .

# 查看最近的任務歷史
curl -X GET http://localhost:5001/api/tasks/history | jq '.data | length'

# 檢查隊列狀態
curl -X GET http://localhost:5001/api/queues/status | jq .
```

### 調試技巧

```bash
# 啟用詳細日誌
export CELERY_LOG_LEVEL=DEBUG

# 查看 Celery Worker 日誌
tail -f logs/worker.log

# 查看 API 服務日誌
tail -f logs/api.log

# 檢查 Redis 中的任務
redis-cli KEYS "celery-task-meta-*" | wc -l
```

## 最佳實踐

### 1. 定期清理策略

```bash
# 每日清理（添加到 crontab）
0 2 * * * cd /path/to/task && python scripts/clear_tasks.py clear-failed --days-old 1
0 3 * * * cd /path/to/task && python scripts/clear_tasks.py clear-old --days-old 7

# 每週深度清理
0 4 * * 0 cd /path/to/task && python scripts/clear_tasks.py clear-old --days-old 30
```

### 2. 安全清理原則

1. **先檢查後清理**：清理前先查看任務狀態
2. **分步清理**：先清理失敗任務，再清理舊任務
3. **保留重要任務**：重要任務建議手動確認後清理
4. **監控清理效果**：清理後檢查系統狀態

### 3. 錯誤處理

```python
def safe_cleanup():
    """安全清理函數"""
    try:
        # 先檢查系統狀態
        stats = task_manager.get_task_statistics()
        total_tasks = stats.get('total_tasks', 0)
        
        if total_tasks > 10000:
            logger.warning(f"任務數量過多: {total_tasks}")
            # 緊急清理
            task_manager.clear_failed_tasks()
            task_manager.clear_old_tasks(days_old=1)
        else:
            # 正常清理
            task_manager.clear_failed_tasks(days_old=1)
            task_manager.clear_old_tasks(days_old=7)
            
    except Exception as e:
        logger.error(f"清理失敗: {str(e)}")
        # 發送告警通知
        send_alert(f"任務清理失敗: {str(e)}")
```

## 常見問題

### Q: 清理後任務數量沒有減少？
A: 檢查任務是否真的被清理，可能任務正在執行中無法清理。

### Q: 清理操作失敗？
A: 檢查 Task 系統是否正常運行，API 服務是否可訪問。

### Q: 如何恢復被清理的任務？
A: 被清理的任務無法恢復，請謹慎操作。

### Q: 清理操作很慢？
A: 任務數量多時清理會較慢，建議分批清理或增加清理間隔。 