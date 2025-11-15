"""
簡化版任務調度系統 - Celery配置
所有任務使用單一隊列，簡化部署
"""

import os
from celery import Celery
from celery.schedules import crontab
import logging

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Celery配置
CELERY_CONFIG = {
    'broker_url': os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    'result_backend': os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    'task_serializer': 'json',
    'accept_content': ['json'],
    'result_serializer': 'json',
    'timezone': 'Asia/Taipei',
    'enable_utc': True,
    'task_track_started': True,
    'task_time_limit': 30 * 60,  # 30分鐘
    'task_soft_time_limit': 25 * 60,  # 25分鐘
    'worker_prefetch_multiplier': 1,
    'worker_max_tasks_per_child': 1000,
    'worker_disable_rate_limits': False,
    'broker_connection_retry_on_startup': True,
    'broker_connection_max_retries': 10,
    'result_expires': 3600,  # 1小時
    'task_always_eager': False,  # 生產環境設為False
    'task_eager_propagates': True,
    'worker_send_task_events': True,
    'task_send_sent_event': True,
    'include': [
        'task.tasks.generic_tasks',  # 通用任務
        'task.tasks.ai_tasks'        # AI 相關任務
    ]
}

# 創建Celery應用
celery_app = Celery('task_service_simple', **CELERY_CONFIG)

# 配置定時任務
celery_app.conf.beat_schedule = {
    'health-check': {
        'task': 'task.tasks.generic_tasks.health_check',
        'schedule': 300.0,  # 每5分鐘
    },
    'cleanup-old-tasks': {
        'task': 'task.tasks.generic_tasks.cleanup_old_tasks',
        'schedule': crontab(hour=2, minute=0),  # 每天凌晨2點
    },
}

# 簡化版任務路由配置 - 所有任務都使用default隊列
celery_app.conf.task_routes = {
    '*': {'queue': 'default'},  # 所有任務都路由到default隊列
}

# 簡化版隊列配置 - 只保留default隊列
celery_app.conf.task_default_queue = 'default'
celery_app.conf.task_queues = {
    'default': {
        'exchange': 'default',
        'routing_key': 'default',
    },
}

@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """配置定時任務"""
    logger.info("簡化版Celery定時任務配置完成")

@celery_app.task(bind=True)
def debug_task(self):
    """調試任務"""
    logger.info(f'Request: {self.request!r}')
    return "Debug task completed"

if __name__ == '__main__':
    celery_app.start() 