"""
純粹的任務管理系統
提供統一的任務調度和管理功能
"""

from .celery_app_simple import celery_app

# 延遲導入 task_manager 以避免循環導入
def get_task_manager():
    """獲取任務管理器實例"""
    from .task_manager import TaskManager
    return TaskManager()

# 創建全局實例
task_manager = get_task_manager()

__version__ = '1.0.0'
__all__ = ['celery_app', 'task_manager', 'get_task_manager'] 