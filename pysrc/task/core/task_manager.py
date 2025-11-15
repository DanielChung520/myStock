"""
純粹的任務管理器
提供統一的任務管理API，不依賴具體業務邏輯
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from .celery_app_simple import celery_app
import hashlib
from celery import Celery
import redis

logger = logging.getLogger(__name__)

class TaskManager:
    """純粹的任務管理器 - 提供統一的任務調度接口"""
    
    def __init__(self):
        self.celery_app = None
        self.task_history = []
        self.active_tasks = {}
        self._init_celery()
        
    def _init_celery(self):
        """初始化 Celery"""
        try:
            from .celery_app_simple import celery_app
            self.celery_app = celery_app
            logger.info("Celery 初始化成功")
        except Exception as e:
            logger.error(f"Celery 初始化失敗: {str(e)}")
    
    def _generate_task_id(self, user_id: str, room_id: str, action: str, data: dict) -> str:
        """生成唯一的任務ID，防止重複提交"""
        # 創建唯一標識符
        unique_string = f"{user_id}-{room_id}-{action}-{json.dumps(data, sort_keys=True)}"
        # 使用 MD5 生成固定長度的唯一ID
        task_id = hashlib.md5(unique_string.encode('utf-8')).hexdigest()
        return task_id
    
    def _check_task_exists(self, task_id: str) -> bool:
        """檢查任務是否已存在"""
        try:
            if not self.celery_app:
                return False
            
            # 檢查本地記錄
            if task_id in self.active_tasks:
                logger.info(f"任務 {task_id} 在本地記錄中存在")
                return True
            
            # 檢查 Celery 中是否已有相同 task_id 的任務
            result = self.celery_app.AsyncResult(task_id)
            
            # 如果任務存在且狀態不是 PENDING，說明任務已完成或失敗
            if result.state in ['SUCCESS', 'FAILURE', 'REVOKED']:
                logger.info(f"任務 {task_id} 已完成，狀態: {result.state}")
                return False
            
            # 如果任務狀態是 PENDING 或其他狀態，說明任務正在執行或等待中
            if result.state in ['PENDING', 'STARTED', 'RETRY']:
                logger.info(f"任務 {task_id} 正在執行或等待中，狀態: {result.state}")
                return True
            
            # 其他情況，認為任務不存在
            return False
            
        except Exception as e:
            logger.warning(f"檢查任務存在性失敗: {str(e)}")
            return False
    
    def submit_task(self, task_type: str, task_data: dict, queue: str = 'default', 
                   countdown: int = None, eta: datetime = None) -> Dict[str, Any]:
        """提交通用任務"""
        try:
            if not self.celery_app:
                return {
                    'status': 'error',
                    'error': 'Celery 未初始化'
                }
            
            # 生成唯一任務ID
            task_id = self._generate_task_id(
                task_data.get('user_id', 'system'),
                task_data.get('room_id', 'system'),
                task_type,
                task_data
            )
            
            # 檢查任務是否已存在
            if self._check_task_exists(task_id):
                logger.warning(f"任務已存在，跳過重複提交: {task_id}")
                return {
                    'status': 'skipped',
                    'task_id': task_id,
                    'message': '任務已存在，跳過重複提交'
                }
            
            # 使用 execute_custom_task 而不是動態生成任務名稱
            task = self.celery_app.send_task(
                'task.tasks.generic_tasks.execute_custom_task',
                args=[task_type, task_data],
                task_id=task_id,
                queue=queue,
                countdown=countdown,
                eta=eta
            )
            
            task_info = {
                'task_id': task_id,
                'type': task_type,
                'queue': queue,
                'data': task_data,
                'status': 'submitted',
                'submitted_at': datetime.now().isoformat()
            }
            
            self.active_tasks[task_id] = task_info
            self.task_history.append(task_info)
            
            return {
                'status': 'success',
                'task_id': task_id,
                'message': f'{task_type} 任務已提交到 {queue} 隊列'
            }
            
        except Exception as e:
            logger.error(f"提交任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def submit_chat_task(self, user_id: str, room_id: str, action: str, data: dict) -> Dict[str, Any]:
        """提交聊天相關任務"""
        try:
            # 生成唯一任務ID
            task_id = self._generate_task_id(user_id, room_id, action, data)
            
            # 檢查任務是否已存在
            if self._check_task_exists(task_id):
                logger.warning(f"聊天任務已存在，跳過重複提交: {task_id}")
                return {
                    'status': 'skipped',
                    'task_id': task_id,
                    'message': '聊天任務已存在，跳過重複提交'
                }
            
            # 動態導入 AI 任務以避免循環導入
            import sys
            import os
            # 添加 tasks 目錄到 Python 路徑
            tasks_path = os.path.join(os.path.dirname(__file__), '..', 'tasks')
            if tasks_path not in sys.path:
                sys.path.append(tasks_path)
            
            from ai_tasks import save_chat_message, vectorize_messages, process_chat_completion, get_chat_history
            
            if action == "save_message":
                # 保存消息任務
                content = data.get('content', '')
                role = data.get('role', 'user')
                is_streaming = data.get('is_streaming', False)
                
                # 只有在串流模式下且是 AI 回應且內容為空時才跳過
                if is_streaming and role == "ai" and not content.strip():
                    logger.info(f"檢測到空的串流 AI 回應，跳過保存: {task_id}")
                    return {
                        'status': 'skipped',
                        'task_id': task_id,
                        'message': '空的串流 AI 回應，跳過保存'
                    }
                
                # 非串流模式或內容不為空，正常保存
                task = save_chat_message.apply_async(
                    args=[user_id, room_id, content, role],
                    task_id=task_id
                )
            elif action == "vectorize_messages":
                # 向量化消息任務
                task = vectorize_messages.apply_async(
                    args=[user_id],
                    task_id=task_id
                )
            elif action == "process_completion":
                # 處理聊天完成任務
                message = data.get('message', '')
                user_role = data.get('user_role', '助手')
                task = process_chat_completion.apply_async(
                    args=[user_id, room_id, message, user_role],
                    task_id=task_id
                )
            elif action == "get_history":
                # 獲取歷史記錄任務
                room_id_param = data.get('room_id')
                task = get_chat_history.apply_async(
                    args=[user_id, room_id_param],
                    task_id=task_id
                )
            else:
                # 使用通用任務
                task_data = {
                    'user_id': user_id,
                    'room_id': room_id,
                    'action': action,
                    'data': data
                }
                return self.submit_task('chat', task_data, queue='default')
            
            task_info = {
                'task_id': task_id,
                'type': f'chat_{action}',
                'queue': 'default',
                'data': {'user_id': user_id, 'room_id': room_id, 'action': action, 'data': data},
                'status': 'submitted',
                'submitted_at': datetime.now().isoformat()
            }
            
            self.active_tasks[task_id] = task_info
            self.task_history.append(task_info)
            
            return {
                'status': 'success',
                'task_id': task_id,
                'message': f'聊天任務 {action} 已提交到 default 隊列'
            }
            
        except Exception as e:
            logger.error(f"提交聊天任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def submit_vector_task(self, user_id: str, content: str, metadata: dict = None) -> Dict[str, Any]:
        """提交向量化任務"""
        try:
            # 動態導入 AI 任務以避免循環導入
            import sys
            import os
            # 添加 tasks 目錄到 Python 路徑
            tasks_path = os.path.join(os.path.dirname(__file__), '..', 'tasks')
            if tasks_path not in sys.path:
                sys.path.append(tasks_path)
            
            from ai_tasks import vectorize_messages
            
            # 直接調用向量化任務
            task = vectorize_messages.delay(user_id)
            
            task_info = {
                'task_id': task.id,
                'type': 'vector',
                'queue': 'default',
                'data': {'user_id': user_id, 'content': content, 'metadata': metadata},
                'status': 'submitted',
                'submitted_at': datetime.now().isoformat()
            }
            
            self.active_tasks[task.id] = task_info
            self.task_history.append(task_info)
            
            return {
                'status': 'success',
                'task_id': task.id,
                'message': '向量化任務已提交到 default 隊列'
            }
            
        except Exception as e:
            logger.error(f"提交向量化任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def submit_analysis_task(self, content: str, analysis_type: str, params: dict = None) -> Dict[str, Any]:
        """提交分析任務"""
        task_data = {
            'content': content,
            'analysis_type': analysis_type,
            'params': params or {}
        }
        return self.submit_task('analysis', task_data, queue='default')
    
    def submit_finrl_task(self, task_name: str, params: dict) -> Dict[str, Any]:
        """提交FINRL任務"""
        task_data = {
            'task_name': task_name,
            'params': params
        }
        return self.submit_task('finrl', task_data, queue='default')
    
    def submit_xgb_task(self, task_name: str, params: dict) -> Dict[str, Any]:
        """提交XGB任務"""
        task_data = {
            'task_name': task_name,
            'params': params
        }
        return self.submit_task('xgb', task_data, queue='default')
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """獲取任務狀態"""
        try:
            task = self.celery_app.AsyncResult(task_id)
            
            response = {
                'task_id': task_id,
                'state': task.state,
                'timestamp': datetime.now().isoformat()
            }
            
            if task.state == 'PENDING':
                response['message'] = '任務等待中'
            elif task.state == 'PROGRESS':
                response['message'] = '任務執行中'
                response['meta'] = task.info
            elif task.state == 'SUCCESS':
                response['message'] = '任務完成'
                response['result'] = task.result
                # 更新本地任務記錄
                if task_id in self.active_tasks:
                    self.active_tasks[task_id]['status'] = 'completed'
                    self.active_tasks[task_id]['completed_at'] = datetime.now().isoformat()
            elif task.state == 'FAILURE':
                response['message'] = '任務失敗'
                response['error'] = str(task.info)
                if task_id in self.active_tasks:
                    self.active_tasks[task_id]['status'] = 'failed'
                    self.active_tasks[task_id]['error'] = str(task.info)
            
            return response
            
        except Exception as e:
            logger.error(f"獲取任務狀態失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def get_queue_status(self) -> Dict[str, Any]:
        """獲取隊列狀態"""
        try:
            # 獲取Celery檢查器
            inspector = self.celery_app.control.inspect()
            
            # 獲取活躍任務
            active = inspector.active()
            reserved = inspector.reserved()
            registered = inspector.registered()
            
            queue_status = {
                'timestamp': datetime.now().isoformat(),
                'queues': {
                    'default': {'active': 0, 'reserved': 0},
                },
                'workers': len(registered) if registered else 0,
                'total_active': 0,
                'total_reserved': 0
            }
            
            # 統計 default 隊列任務數量
            if active:
                for worker, tasks in active.items():
                    for task in tasks:
                        queue_status['queues']['default']['active'] += 1
                        queue_status['total_active'] += 1
            
            if reserved:
                for worker, tasks in reserved.items():
                    for task in tasks:
                        queue_status['queues']['default']['reserved'] += 1
                        queue_status['total_reserved'] += 1
            
            return queue_status
            
        except Exception as e:
            logger.error(f"獲取隊列狀態失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def get_task_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """獲取任務歷史"""
        try:
            # 返回最近的任務歷史
            recent_tasks = self.task_history[-limit:] if self.task_history else []
            
            # 為每個任務添加當前狀態
            for task_info in recent_tasks:
                task_id = task_info.get('task_id')
                if task_id:
                    status = self.get_task_status(task_id)
                    task_info['current_state'] = status.get('state', 'unknown')
                    task_info['current_message'] = status.get('message', '')
            
            return recent_tasks
            
        except Exception as e:
            logger.error(f"獲取任務歷史失敗: {str(e)}")
            return []
    
    def cancel_task(self, task_id: str) -> Dict[str, Any]:
        """取消任務"""
        try:
            task = self.celery_app.AsyncResult(task_id)
            
            if task.state in ['PENDING', 'PROGRESS']:
                # 嘗試取消任務
                self.celery_app.control.revoke(task_id, terminate=True)
                
                # 更新本地記錄
                if task_id in self.active_tasks:
                    self.active_tasks[task_id]['status'] = 'cancelled'
                    self.active_tasks[task_id]['cancelled_at'] = datetime.now().isoformat()
                
                return {
                    'status': 'success',
                    'task_id': task_id,
                    'message': '任務已取消'
                }
            else:
                return {
                    'status': 'error',
                    'error': f'無法取消狀態為{task.state}的任務'
                }
                
        except Exception as e:
            logger.error(f"取消任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def clear_failed_tasks(self, task_type: str = None, user_id: str = None, days_old: int = None) -> Dict[str, Any]:
        """清除失敗的任務"""
        try:
            cleared_count = 0
            failed_tasks = []
            
            # 獲取失敗的任務
            for task_info in self.task_history:
                task_id = task_info.get('task_id')
                if not task_id:
                    continue
                
                # 檢查任務狀態
                status = self.get_task_status(task_id)
                if status.get('state') != 'FAILURE':
                    continue
                
                # 檢查任務類型過濾
                if task_type and task_info.get('type') != task_type:
                    continue
                
                # 檢查用戶ID過濾
                if user_id and task_info.get('data', {}).get('user_id') != user_id:
                    continue
                
                # 檢查時間過濾
                if days_old:
                    from datetime import timedelta
                    submitted_at = task_info.get('submitted_at')
                    if submitted_at:
                        try:
                            submitted_time = datetime.fromisoformat(submitted_at.replace('Z', '+00:00'))
                            if datetime.now() - submitted_time < timedelta(days=days_old):
                                continue
                        except:
                            pass
                
                failed_tasks.append(task_id)
            
            # 清除失敗的任務
            for task_id in failed_tasks:
                try:
                    # 從 Celery 結果後端清除
                    self.celery_app.AsyncResult(task_id).forget()
                    
                    # 從本地記錄中移除
                    if task_id in self.active_tasks:
                        del self.active_tasks[task_id]
                    
                    # 從歷史記錄中標記為已清除
                    for task_info in self.task_history:
                        if task_info.get('task_id') == task_id:
                            task_info['status'] = 'cleared'
                            task_info['cleared_at'] = datetime.now().isoformat()
                            break
                    
                    cleared_count += 1
                    logger.info(f"已清除失敗任務: {task_id}")
                    
                except Exception as e:
                    logger.warning(f"清除任務 {task_id} 失敗: {str(e)}")
            
            return {
                'status': 'success',
                'cleared_count': cleared_count,
                'message': f'已清除 {cleared_count} 個失敗任務'
            }
            
        except Exception as e:
            logger.error(f"清除失敗任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def clear_specific_task(self, task_id: str) -> Dict[str, Any]:
        """清除特定任務"""
        try:
            # 檢查任務是否存在
            task = self.celery_app.AsyncResult(task_id)
            
            # 從 Celery 結果後端清除
            task.forget()
            
            # 從本地記錄中移除
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
            
            # 從歷史記錄中標記為已清除
            for task_info in self.task_history:
                if task_info.get('task_id') == task_id:
                    task_info['status'] = 'cleared'
                    task_info['cleared_at'] = datetime.now().isoformat()
                    break
            
            logger.info(f"已清除特定任務: {task_id}")
            
            return {
                'status': 'success',
                'task_id': task_id,
                'message': '任務已清除'
            }
            
        except Exception as e:
            logger.error(f"清除特定任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def clear_old_tasks(self, days_old: int = 7, task_type: str = None) -> Dict[str, Any]:
        """清除舊任務"""
        try:
            cleared_count = 0
            from datetime import timedelta
            cutoff_time = datetime.now() - timedelta(days=days_old)
            
            # 獲取舊任務
            old_tasks = []
            for task_info in self.task_history:
                task_id = task_info.get('task_id')
                if not task_id:
                    continue
                
                # 檢查任務類型過濾
                if task_type and task_info.get('type') != task_type:
                    continue
                
                # 檢查時間
                submitted_at = task_info.get('submitted_at')
                if submitted_at:
                    try:
                        submitted_time = datetime.fromisoformat(submitted_at.replace('Z', '+00:00'))
                        if submitted_time < cutoff_time:
                            old_tasks.append(task_id)
                    except:
                        pass
            
            # 清除舊任務
            for task_id in old_tasks:
                try:
                    # 從 Celery 結果後端清除
                    self.celery_app.AsyncResult(task_id).forget()
                    
                    # 從本地記錄中移除
                    if task_id in self.active_tasks:
                        del self.active_tasks[task_id]
                    
                    # 從歷史記錄中標記為已清除
                    for task_info in self.task_history:
                        if task_info.get('task_id') == task_id:
                            task_info['status'] = 'cleared'
                            task_info['cleared_at'] = datetime.now().isoformat()
                            break
                    
                    cleared_count += 1
                    
                except Exception as e:
                    logger.warning(f"清除舊任務 {task_id} 失敗: {str(e)}")
            
            return {
                'status': 'success',
                'cleared_count': cleared_count,
                'message': f'已清除 {cleared_count} 個舊任務（{days_old}天前）'
            }
            
        except Exception as e:
            logger.error(f"清除舊任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def clear_all_tasks(self, confirm: bool = False) -> Dict[str, Any]:
        """清除所有任務（危險操作）"""
        if not confirm:
            return {
                'status': 'error',
                'error': '請設置 confirm=True 來確認清除所有任務'
            }
        
        try:
            cleared_count = 0
            
            # 獲取所有任務ID
            all_task_ids = []
            for task_info in self.task_history:
                task_id = task_info.get('task_id')
                if task_id:
                    all_task_ids.append(task_id)
            
            # 清除所有任務
            for task_id in all_task_ids:
                try:
                    # 從 Celery 結果後端清除
                    self.celery_app.AsyncResult(task_id).forget()
                    cleared_count += 1
                except Exception as e:
                    logger.warning(f"清除任務 {task_id} 失敗: {str(e)}")
            
            # 清空本地記錄
            self.active_tasks.clear()
            self.task_history.clear()
            
            logger.warning(f"已清除所有任務: {cleared_count} 個")
            
            return {
                'status': 'success',
                'cleared_count': cleared_count,
                'message': f'已清除所有任務（{cleared_count} 個）'
            }
            
        except Exception as e:
            logger.error(f"清除所有任務失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """獲取任務統計信息"""
        try:
            total_tasks = len(self.task_history)
            active_tasks = len([t for t in self.active_tasks.values() if t.get('status') == 'submitted'])
            completed_tasks = len([t for t in self.task_history if t.get('status') == 'completed'])
            failed_tasks = len([t for t in self.task_history if t.get('status') == 'failed'])
            
            # 按類型統計
            type_stats = {}
            for task in self.task_history:
                task_type = task.get('type', 'unknown')
                if task_type not in type_stats:
                    type_stats[task_type] = {'total': 0, 'completed': 0, 'failed': 0}
                type_stats[task_type]['total'] += 1
                if task.get('status') == 'completed':
                    type_stats[task_type]['completed'] += 1
                elif task.get('status') == 'failed':
                    type_stats[task_type]['failed'] += 1
            
            return {
                'timestamp': datetime.now().isoformat(),
                'total_tasks': total_tasks,
                'active_tasks': active_tasks,
                'completed_tasks': completed_tasks,
                'failed_tasks': failed_tasks,
                'success_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
                'type_statistics': type_stats
            }
            
        except Exception as e:
            logger.error(f"獲取任務統計失敗: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }

# 創建全局任務管理器實例
task_manager = TaskManager() 