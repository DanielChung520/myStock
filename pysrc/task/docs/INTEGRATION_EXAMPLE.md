# Task 系統集成範例

## 概述

本文檔提供實際的集成範例，展示如何在 AI 模組中正確引用和使用 Task 系統。

## 範例 1: 在 ChatManager 中集成 Task 系統

### 原始代碼 (chat_manager.py)

```python
# 在 chat_completion 方法中集成 Task 系統
async def chat_completion(self, room_id: str, user_id: str, user_role: str, message: str, **kwargs):
    try:
        # ===== 使用 Task 系統處理記錄和向量化 =====
        try:
            # 導入 task 管理器
            import sys
            import os
            # 添加 task 模組路徑
            task_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'task')
            if task_path not in sys.path:
                sys.path.append(task_path)
            
            from task.core.task_manager import task_manager
            
            # 提交聊天完成處理任務
            task_result = task_manager.submit_chat_task(
                user_id=user_id,
                room_id=room_id,
                action="process_completion",
                data={
                    "message": message,
                    "user_role": user_role
                }
            )
            
            if task_result.get('status') == 'success':
                logger.info(f"聊天完成處理任務已提交: {task_result.get('task_id')}")
            else:
                logger.warning(f"聊天完成處理任務提交失敗: {task_result.get('error')}")
                
        except Exception as e:
            logger.warning(f"Task 系統調用失敗，回退到直接處理: {str(e)}")
            # 回退到原有的直接處理方式
            if self.context_manager:
                await self.context_manager.save_message_async(user_id, room_id, "user", message)
        
        # ... 其他處理邏輯 ...
        
        # ===== 使用 Task 系統保存 AI 回應 =====
        try:
            if task_result.get('status') == 'success':
                # 提交保存 AI 回應任務
                ai_task_result = task_manager.submit_chat_task(
                    user_id=user_id,
                    room_id=room_id,
                    action="save_message",
                    data={
                        "content": response_text,
                        "role": "ai"
                    }
                )
                
                if ai_task_result.get('status') == 'success':
                    logger.info(f"AI 回應保存任務已提交: {ai_task_result.get('task_id')}")
                else:
                    logger.warning(f"AI 回應保存任務提交失敗: {ai_task_result.get('error')}")
                    
        except Exception as e:
            logger.warning(f"Task 系統調用失敗，回退到直接處理: {str(e)}")
            # 回退到原有的直接處理方式
            if self.context_manager and response_text.strip():
                await self.context_manager.save_message_async(user_id, room_id, "ai", response_text)
        
        return result
        
    except Exception as e:
        logger.error(f"處理聊天請求時出錯: {str(e)}")
        raise
```

## 範例 2: 創建 Task 集成助手類

### 創建 Task 集成助手 (task_integration_helper.py)

```python
# pysrc/ai/utils/task_integration_helper.py
import sys
import os
import logging
from typing import Dict, Any, Optional
from functools import wraps

logger = logging.getLogger(__name__)

class TaskIntegrationHelper:
    """Task 系統集成助手"""
    
    def __init__(self):
        self.task_manager = None
        self._init_task_manager()
    
    def _init_task_manager(self):
        """初始化任務管理器"""
        try:
            # 動態添加 task 模組路徑
            current_dir = os.path.dirname(os.path.abspath(__file__))
            task_path = os.path.join(current_dir, '..', '..', '..', 'task')
            
            if task_path not in sys.path:
                sys.path.append(task_path)
            
            from task.core.task_manager import task_manager
            self.task_manager = task_manager
            logger.info("Task 管理器初始化成功")
            
        except Exception as e:
            logger.warning(f"Task 管理器初始化失敗: {str(e)}")
            self.task_manager = None
    
    def submit_chat_task(self, user_id: str, room_id: str, action: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """提交聊天任務"""
        if not self.task_manager:
            return self._fallback_chat_task(user_id, room_id, action, data)
        
        try:
            result = self.task_manager.submit_chat_task(
                user_id=user_id,
                room_id=room_id,
                action=action,
                data=data
            )
            
            if result.get('status') == 'success':
                logger.info(f"聊天任務提交成功: {result.get('task_id')}")
            else:
                logger.warning(f"聊天任務提交失敗: {result.get('error')}")
            
            return result
            
        except Exception as e:
            logger.error(f"提交聊天任務異常: {str(e)}")
            return self._fallback_chat_task(user_id, room_id, action, data)
    
    def submit_vector_task(self, user_id: str, content: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """提交向量化任務"""
        if not self.task_manager:
            return self._fallback_vector_task(user_id, content, metadata)
        
        try:
            result = self.task_manager.submit_vector_task(
                user_id=user_id,
                content=content,
                metadata=metadata
            )
            
            if result.get('status') == 'success':
                logger.info(f"向量化任務提交成功: {result.get('task_id')}")
            else:
                logger.warning(f"向量化任務提交失敗: {result.get('error')}")
            
            return result
            
        except Exception as e:
            logger.error(f"提交向量化任務異常: {str(e)}")
            return self._fallback_vector_task(user_id, content, metadata)
    
    def _fallback_chat_task(self, user_id: str, room_id: str, action: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """聊天任務回退處理"""
        logger.info(f"使用回退處理聊天任務: {action}")
        
        # 這裡可以實現本地處理邏輯
        # 例如：直接調用 context_manager
        return {
            'status': 'fallback',
            'message': f'使用回退處理: {action}',
            'data': data
        }
    
    def _fallback_vector_task(self, user_id: str, content: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """向量化任務回退處理"""
        logger.info("使用回退處理向量化任務")
        
        # 這裡可以實現本地向量化邏輯
        return {
            'status': 'fallback',
            'message': '使用回退處理向量化',
            'data': {'content': content, 'metadata': metadata}
        }

# 全局實例
task_helper = TaskIntegrationHelper()

# 裝飾器：自動處理 Task 系統調用
def with_task_fallback(func):
    """帶 Task 系統回退的裝飾器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Task 系統調用失敗，使用回退: {str(e)}")
            # 實現回退邏輯
            return await func(*args, **kwargs)
    return wrapper
```

### 在 ChatManager 中使用助手

```python
# 在 chat_manager.py 中使用 Task 集成助手
from ..utils.task_integration_helper import task_helper

class ChatManager:
    def __init__(self):
        # ... 其他初始化代碼 ...
        self.task_helper = task_helper
    
    async def chat_completion(self, room_id: str, user_id: str, user_role: str, message: str, **kwargs):
        try:
            # ===== 使用 Task 系統處理記錄和向量化 =====
            task_result = self.task_helper.submit_chat_task(
                user_id=user_id,
                room_id=room_id,
                action="process_completion",
                data={
                    "message": message,
                    "user_role": user_role
                }
            )
            
            # ... 其他處理邏輯 ...
            
            # ===== 使用 Task 系統保存 AI 回應 =====
            if response_text.strip():
                ai_task_result = self.task_helper.submit_chat_task(
                    user_id=user_id,
                    room_id=room_id,
                    action="save_message",
                    data={
                        "content": response_text,
                        "role": "ai"
                    }
                )
            
            return result
            
        except Exception as e:
            logger.error(f"處理聊天請求時出錯: {str(e)}")
            raise
```

## 範例 3: 配置驅動的 Task 集成

### 創建配置驅動的集成類

```python
# pysrc/ai/utils/configurable_task_integration.py
import os
import logging
from typing import Dict, Any, Optional
from .task_integration_helper import TaskIntegrationHelper

logger = logging.getLogger(__name__)

class ConfigurableTaskIntegration:
    """配置驅動的 Task 集成"""
    
    def __init__(self):
        self.task_helper = TaskIntegrationHelper()
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """載入配置"""
        config = {
            'use_task_system': True,
            'task_timeout': 30,
            'retry_count': 3,
            'fallback_enabled': True,
            'log_task_operations': True
        }
        
        # 從環境變量讀取配置
        if os.getenv('USE_TASK_SYSTEM'):
            config['use_task_system'] = os.getenv('USE_TASK_SYSTEM').lower() == 'true'
        
        if os.getenv('TASK_TIMEOUT'):
            config['task_timeout'] = int(os.getenv('TASK_TIMEOUT'))
        
        if os.getenv('TASK_RETRY_COUNT'):
            config['retry_count'] = int(os.getenv('TASK_RETRY_COUNT'))
        
        return config
    
    def submit_task_with_config(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """根據配置提交任務"""
        if not self.config['use_task_system']:
            logger.info("Task 系統已禁用，使用本地處理")
            return self._local_process(task_type, **kwargs)
        
        try:
            if task_type == 'chat':
                return self.task_helper.submit_chat_task(**kwargs)
            elif task_type == 'vector':
                return self.task_helper.submit_vector_task(**kwargs)
            else:
                logger.warning(f"未知任務類型: {task_type}")
                return self._local_process(task_type, **kwargs)
                
        except Exception as e:
            logger.error(f"Task 系統調用失敗: {str(e)}")
            if self.config['fallback_enabled']:
                return self._local_process(task_type, **kwargs)
            else:
                raise
    
    def _local_process(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """本地處理邏輯"""
        logger.info(f"使用本地處理: {task_type}")
        
        if task_type == 'chat':
            # 實現本地聊天處理邏輯
            return {
                'status': 'local_processed',
                'task_type': task_type,
                'data': kwargs
            }
        elif task_type == 'vector':
            # 實現本地向量化邏輯
            return {
                'status': 'local_processed',
                'task_type': task_type,
                'data': kwargs
            }
        else:
            return {
                'status': 'error',
                'error': f'不支持的任務類型: {task_type}'
            }

# 全局實例
configurable_task = ConfigurableTaskIntegration()
```

### 在 ChatManager 中使用配置驅動的集成

```python
# 在 chat_manager.py 中使用配置驅動的集成
from ..utils.configurable_task_integration import configurable_task

class ChatManager:
    async def chat_completion(self, room_id: str, user_id: str, user_role: str, message: str, **kwargs):
        try:
            # ===== 使用配置驅動的 Task 系統 =====
            task_result = configurable_task.submit_task_with_config(
                task_type='chat',
                user_id=user_id,
                room_id=room_id,
                action="process_completion",
                data={
                    "message": message,
                    "user_role": user_role
                }
            )
            
            # ... 其他處理邏輯 ...
            
            # ===== 保存 AI 回應 =====
            if response_text.strip():
                ai_task_result = configurable_task.submit_task_with_config(
                    task_type='chat',
                    user_id=user_id,
                    room_id=room_id,
                    action="save_message",
                    data={
                        "content": response_text,
                        "role": "ai"
                    }
                )
            
            return result
            
        except Exception as e:
            logger.error(f"處理聊天請求時出錯: {str(e)}")
            raise
```

## 範例 4: 監控和指標收集

### 創建監控裝飾器

```python
# pysrc/ai/utils/task_monitoring.py
import time
import logging
from functools import wraps
from typing import Dict, Any

logger = logging.getLogger(__name__)

class TaskMonitoring:
    """Task 監控和指標收集"""
    
    def __init__(self):
        self.metrics = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'total_execution_time': 0.0
        }
    
    def monitor_task_execution(self, task_type: str):
        """任務執行監控裝飾器"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                start_time = time.time()
                self.metrics['total_tasks'] += 1
                
                try:
                    result = await func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    
                    self.metrics['successful_tasks'] += 1
                    self.metrics['total_execution_time'] += execution_time
                    
                    logger.info(f"Task 執行成功: {task_type}, 耗時: {execution_time:.2f}秒")
                    return result
                    
                except Exception as e:
                    execution_time = time.time() - start_time
                    self.metrics['failed_tasks'] += 1
                    
                    logger.error(f"Task 執行失敗: {task_type}, 耗時: {execution_time:.2f}秒, 錯誤: {str(e)}")
                    raise
            
            return wrapper
        return decorator
    
    def get_metrics(self) -> Dict[str, Any]:
        """獲取監控指標"""
        total_tasks = self.metrics['total_tasks']
        success_rate = 0.0
        
        if total_tasks > 0:
            success_rate = self.metrics['successful_tasks'] / total_tasks * 100
        
        avg_execution_time = 0.0
        if self.metrics['successful_tasks'] > 0:
            avg_execution_time = self.metrics['total_execution_time'] / self.metrics['successful_tasks']
        
        return {
            'total_tasks': total_tasks,
            'successful_tasks': self.metrics['successful_tasks'],
            'failed_tasks': self.metrics['failed_tasks'],
            'success_rate': success_rate,
            'average_execution_time': avg_execution_time
        }

# 全局監控實例
task_monitoring = TaskMonitoring()
```

### 在 ChatManager 中使用監控

```python
# 在 chat_manager.py 中使用監控
from ..utils.task_monitoring import task_monitoring

class ChatManager:
    @task_monitoring.monitor_task_execution('chat_completion')
    async def chat_completion(self, room_id: str, user_id: str, user_role: str, message: str, **kwargs):
        # ... 原有邏輯 ...
        pass
    
    def get_task_metrics(self) -> Dict[str, Any]:
        """獲取任務監控指標"""
        return task_monitoring.get_metrics()
```

## 範例 5: 完整的集成範例

### 完整的 ChatManager 集成範例

```python
# pysrc/ai/chat/chat_manager_with_task.py
import logging
from typing import Dict, Any, Optional
from ..utils.task_integration_helper import task_helper
from ..utils.configurable_task_integration import configurable_task
from ..utils.task_monitoring import task_monitoring

logger = logging.getLogger(__name__)

class ChatManagerWithTask:
    """集成了 Task 系統的聊天管理器"""
    
    def __init__(self):
        self.task_helper = task_helper
        self.configurable_task = configurable_task
        self.monitoring = task_monitoring
    
    @task_monitoring.monitor_task_execution('chat_completion')
    async def chat_completion(
        self,
        room_id: str,
        user_id: str,
        user_role: str,
        message: str,
        **kwargs
    ) -> Dict[str, Any]:
        """處理聊天請求並使用 Task 系統"""
        try:
            # 1. 提交聊天完成處理任務
            task_result = self.configurable_task.submit_task_with_config(
                task_type='chat',
                user_id=user_id,
                room_id=room_id,
                action="process_completion",
                data={
                    "message": message,
                    "user_role": user_role
                }
            )
            
            logger.info(f"聊天完成處理任務結果: {task_result.get('status')}")
            
            # 2. 處理 AI 回應邏輯
            # ... 這裡是原有的 AI 處理邏輯 ...
            response_text = f"這是來自 {user_role} 的回應：{message}"
            
            # 3. 提交 AI 回應保存任務
            if response_text.strip():
                ai_task_result = self.configurable_task.submit_task_with_config(
                    task_type='chat',
                    user_id=user_id,
                    room_id=room_id,
                    action="save_message",
                    data={
                        "content": response_text,
                        "role": "ai"
                    }
                )
                
                logger.info(f"AI 回應保存任務結果: {ai_task_result.get('status')}")
            
            # 4. 返回結果
            return {
                "role": user_role,
                "response": response_text,
                "model": "task_integrated",
                "usage": {
                    "prompt_tokens": len(message),
                    "completion_tokens": len(response_text),
                    "total_tokens": len(message) + len(response_text)
                },
                "task_status": {
                    "completion_task": task_result.get('status'),
                    "save_task": ai_task_result.get('status') if 'ai_task_result' in locals() else None
                }
            }
            
        except Exception as e:
            logger.error(f"處理聊天請求時出錯: {str(e)}")
            raise
    
    def get_task_metrics(self) -> Dict[str, Any]:
        """獲取任務監控指標"""
        return self.monitoring.get_metrics()
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """獲取任務狀態"""
        try:
            return self.task_helper.task_manager.get_task_status(task_id)
        except Exception as e:
            logger.error(f"獲取任務狀態失敗: {str(e)}")
            return None
```

## 使用建議

### 1. 選擇合適的集成方式

- **簡單集成**: 直接使用 `task_helper`
- **配置驅動**: 使用 `configurable_task`
- **完整監控**: 使用 `task_monitoring`

### 2. 環境變量配置

```bash
# 啟用/禁用 Task 系統
export USE_TASK_SYSTEM=true

# 設置超時時間
export TASK_TIMEOUT=30

# 設置重試次數
export TASK_RETRY_COUNT=3
```

### 3. 日誌配置

```python
# 在應用啟動時配置日誌
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 4. 錯誤處理

```python
# 總是包含錯誤處理和回退邏輯
try:
    result = configurable_task.submit_task_with_config(...)
    if result.get('status') == 'success':
        # 處理成功情況
        pass
    else:
        # 處理失敗情況
        pass
except Exception as e:
    # 處理異常情況
    logger.error(f"Task 系統調用失敗: {str(e)}")
```

這些範例展示了如何在實際開發中正確引用和使用 Task 系統，確保系統的穩定性和可維護性。 