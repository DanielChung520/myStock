"""
通用任務定義
提供純粹的任務調度功能，不依賴具體業務邏輯
"""

import json
import logging
import sys
import os
from datetime import datetime, timedelta
from celery import current_task

# 動態導入 celery_app
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'core'))
from celery_app_simple import celery_app

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name='task.tasks.generic_tasks.health_check')
def health_check(self):
    """健康檢查任務"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 50, 'total': 100, 'status': '執行健康檢查'}
        )
        
        # 簡單的健康檢查邏輯
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'status': 'healthy',
            'worker_id': self.request.id,
            'queue': self.request.delivery_info.get('routing_key', 'unknown')
        }
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '健康檢查完成'}
        )
        
        return health_status
        
    except Exception as e:
        logger.error(f"健康檢查失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.generic_tasks.cleanup_old_tasks')
def cleanup_old_tasks(self, days_threshold=7):
    """清理舊任務"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': '開始清理舊任務'}
        )
        
        # 這裡可以實現清理邏輯
        # 目前只是示例
        cleanup_result = {
            'timestamp': datetime.now().isoformat(),
            'days_threshold': days_threshold,
            'cleaned_tasks': 0,
            'status': 'completed'
        }
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '清理完成'}
        )
        
        return cleanup_result
        
    except Exception as e:
        logger.error(f"清理舊任務失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.generic_tasks.execute_custom_task')
def execute_custom_task(self, task_type: str, task_data: dict, **kwargs):
    """執行自定義任務的通用接口"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': f'開始執行{task_type}任務'}
        )
        
        # 記錄任務信息
        task_info = {
            'task_id': self.request.id,
            'task_type': task_type,
            'task_data': task_data,
            'started_at': datetime.now().isoformat(),
            'worker_id': self.request.id,
            'queue': self.request.delivery_info.get('routing_key', 'default')
        }
        
        logger.info(f"執行自定義任務: {task_type}, 數據: {task_data}")
        
        # 這裡可以根據task_type調用不同的處理邏輯
        # 但task模組本身不實現具體邏輯，只提供調度
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 50, 'total': 100, 'status': f'處理{task_type}任務中'}
        )
        
        # 模擬任務執行
        import time
        time.sleep(1)  # 模擬處理時間
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': f'{task_type}任務完成'}
        )
        
        result = {
            'status': 'success',
            'task_type': task_type,
            'task_id': self.request.id,
            'completed_at': datetime.now().isoformat(),
            'result': f'{task_type}任務執行完成'
        }
        
        return result
        
    except Exception as e:
        logger.error(f"執行自定義任務失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.generic_tasks.schedule_task')
def schedule_task(self, task_name: str, task_args: list = None, task_kwargs: dict = None, 
                  countdown: int = None, eta: datetime = None):
    """調度任務的通用接口"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': f'調度任務: {task_name}'}
        )
        
        # 調度指定的任務
        task_args = task_args or []
        task_kwargs = task_kwargs or {}
        
        # 這裡可以實現任務調度邏輯
        schedule_result = {
            'task_name': task_name,
            'task_args': task_args,
            'task_kwargs': task_kwargs,
            'countdown': countdown,
            'eta': eta.isoformat() if eta else None,
            'scheduled_at': datetime.now().isoformat(),
            'status': 'scheduled'
        }
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '任務調度完成'}
        )
        
        return schedule_result
        
    except Exception as e:
        logger.error(f"調度任務失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.generic_tasks.test_task')
def test_task(self, task_data: dict):
    """測試任務 - 用於調試和測試"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': '開始測試任務'}
        )
        
        # 記錄任務信息
        task_info = {
            'task_id': self.request.id,
            'task_type': 'test',
            'task_data': task_data,
            'started_at': datetime.now().isoformat(),
            'worker_id': self.request.id,
            'queue': self.request.delivery_info.get('routing_key', 'default')
        }
        
        logger.info(f"執行測試任務: {task_data}")
        
        # 模擬任務執行
        import time
        time.sleep(0.1)  # 短暫處理時間
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '測試任務完成'}
        )
        
        result = {
            'status': 'success',
            'task_type': 'test',
            'task_id': self.request.id,
            'completed_at': datetime.now().isoformat(),
            'result': f'測試任務執行完成，數據: {task_data}'
        }
        
        return result
        
    except Exception as e:
        logger.error(f"執行測試任務失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise 