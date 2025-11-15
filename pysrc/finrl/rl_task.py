import os
import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Optional, List
import threading
from threading import Lock

logger = logging.getLogger(__name__)

class RLTask:
    _instance = None
    _lock = Lock()
    _tasks = {}
    _task_file = os.path.join(os.path.dirname(__file__), 'data', 'task_mgt.json')

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(RLTask, cls).__new__(cls)
                cls._instance._load_tasks()
            return cls._instance

    def _load_tasks(self):
        """从文件加载任务数据"""
        try:
            if os.path.exists(self._task_file):
                with open(self._task_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._tasks = {task['id']: task for task in data.get('tasks', [])}
            else:
                self._save_tasks()
        except Exception as e:
            logger.error(f"加载任务数据时发生错误: {str(e)}")
            self._tasks = {}

    def _save_tasks(self):
        """保存任务数据到文件"""
        try:
            os.makedirs(os.path.dirname(self._task_file), exist_ok=True)
            with open(self._task_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'tasks': list(self._tasks.values()),
                    'last_updated': datetime.now().isoformat()
                }, f, ensure_ascii=False, indent=4)
        except Exception as e:
            logger.error(f"保存任务数据时发生错误: {str(e)}")

    def create_task(self, task_type: str, message: str = None, parameters: Dict = None, metadata: Dict = None) -> Dict:
        """创建新任务"""
        try:
            task_id = str(uuid.uuid4())
            task = {
                'id': task_id,
                'type': task_type,
                'status': 'pending',
                'message': message or '等待开始...',
                'progress': 0,
                'parameters': parameters or {},
                'metadata': metadata or {},
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'start_time': None,
                'end_time': None
            }
            
            with self._lock:
                self._tasks[task_id] = task
                self._save_tasks()
            
            logger.info(f"创建任务成功: {task_id}")
            return task
            
        except Exception as e:
            logger.error(f"创建任务失败: {str(e)}")
            raise

    def update_task_status(self, task_id: str, status: str, message: str = None, 
                         progress: float = None, metadata: Dict = None) -> Optional[Dict]:
        """更新任务状态"""
        try:
            with self._lock:
                if task_id not in self._tasks:
                    logger.warning(f"任务不存在: {task_id}")
                    return None
                
                task = self._tasks[task_id]
                task['status'] = status
                task['updated_at'] = datetime.now().isoformat()
                
                if message is not None:
                    task['message'] = message
                if progress is not None:
                    task['progress'] = progress
                if metadata:
                    task['metadata'].update(metadata)
                
                # 更新开始和结束时间
                if status == 'running' and not task.get('start_time'):
                    task['start_time'] = datetime.now().isoformat()
                elif status in ['completed', 'error', 'stopped']:
                    task['end_time'] = datetime.now().isoformat()
                
                self._save_tasks()
                return task
                
        except Exception as e:
            logger.error(f"更新任务状态失败: {str(e)}")
            return None

    def get_task(self, task_id: str) -> Optional[Dict]:
        """获取任务信息"""
        return self._tasks.get(task_id)

    def list_tasks(self, task_type: str = None, status: str = None) -> List[Dict]:
        """获取任务列表"""
        tasks = list(self._tasks.values())
        
        if task_type:
            tasks = [t for t in tasks if t['type'] == task_type]
        if status:
            tasks = [t for t in tasks if t['status'] == status]
            
        return sorted(tasks, key=lambda x: x['created_at'], reverse=True)

    def delete_task(self, task_id: str) -> bool:
        """删除任务"""
        try:
            with self._lock:
                if task_id in self._tasks:
                    del self._tasks[task_id]
                    self._save_tasks()
                    return True
                return False
        except Exception as e:
            logger.error(f"删除任务失败: {str(e)}")
            return False

    def is_task_running(self, task_id: str) -> bool:
        """检查任务是否正在运行"""
        task = self.get_task(task_id)
        return task is not None and task['status'] == 'running'

    def is_task_stopping(self, task_id: str) -> bool:
        """检查任务是否正在停止"""
        task = self.get_task(task_id)
        return task is not None and task['status'] == 'stopping'

# 创建全局实例
rl_task = RLTask()
