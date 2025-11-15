"""
任務定義模組
"""

from .generic_tasks import health_check, cleanup_old_tasks, execute_custom_task, schedule_task
from .ai_tasks import save_chat_message, vectorize_messages, process_chat_completion, get_chat_history

__all__ = [
    # 通用任務
    'health_check', 
    'cleanup_old_tasks', 
    'execute_custom_task', 
    'schedule_task',
    # AI 任務
    'save_chat_message',
    'vectorize_messages', 
    'process_chat_completion',
    'get_chat_history'
] 