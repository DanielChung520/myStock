"""
AI 相關任務處理器
通過 API 調用 AI 模組的業務邏輯
"""

import logging
import requests
import json
import sys
import os
from datetime import datetime
from celery import current_task

# 動態導入 celery_app
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'core'))
from celery_app_simple import celery_app

logger = logging.getLogger(__name__)

# AI 模組的 API 配置
AI_API_BASE_URL = "http://localhost:5505"  # AI 模組的 API 地址
AI_API_TIMEOUT = 30  # API 調用超時時間

class AITaskExecutor:
    """AI 任務執行器 - 通過 HTTP API 調用應用端"""
    
    def __init__(self):
        self.base_url = AI_API_BASE_URL
        self.timeout = AI_API_TIMEOUT
    
    def _make_api_call(self, endpoint: str, method: str = 'POST', data: dict = None) -> dict:
        """執行 HTTP API 調用"""
        try:
            url = f"{self.base_url}{endpoint}"
            headers = {'Content-Type': 'application/json'}
            
            logger.info(f"調用 AI API: {method} {url}")
            
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, timeout=self.timeout)
            else:
                response = requests.post(url, json=data, headers=headers, timeout=self.timeout)
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API 調用失敗: {str(e)}")
            raise Exception(f"API 調用失敗: {str(e)}")
        except json.JSONDecodeError as e:
            logger.error(f"API 響應解析失敗: {str(e)}")
            raise Exception(f"API 響應解析失敗: {str(e)}")
    
    def save_user_message(self, user_id: str, room_id: str, content: str, role: str = "user") -> dict:
        """保存用戶消息 - 調用應用端 API"""
        endpoint = "/api/ai/chat/save_message"
        data = {
            "user_id": user_id,
            "room_id": room_id,
            "content": content,
            "role": role
        }
        return self._make_api_call(endpoint, data=data)
    
    def save_ai_response(self, user_id: str, room_id: str, content: str) -> dict:
        """保存 AI 回應 - 調用應用端 API"""
        endpoint = "/api/ai/chat/save_message"
        data = {
            "user_id": user_id,
            "room_id": room_id,
            "content": content,
            "role": "ai"
        }
        return self._make_api_call(endpoint, data=data)
    
    def vectorize_user_messages(self, user_id: str) -> dict:
        """向量化用戶消息 - 調用應用端 API"""
        endpoint = "/api/ai/chat/vectorize_messages"
        data = {
            "user_id": user_id
        }
        return self._make_api_call(endpoint, data=data)
    
    def get_user_history(self, user_id: str, room_id: str = None) -> dict:
        """獲取用戶歷史記錄 - 調用應用端 API"""
        endpoint = "/api/ai/chat/history"
        data = {
            "user_id": user_id
        }
        if room_id:
            data["room_id"] = room_id
        return self._make_api_call(endpoint, data=data)
    
    def process_chat_completion(self, user_id: str, room_id: str, message: str) -> dict:
        """處理聊天完成 - 調用應用端 API"""
        endpoint = "/api/ai/chat/process_completion"
        data = {
            "user_id": user_id,
            "room_id": room_id,
            "message": message
        }
        return self._make_api_call(endpoint, data=data)

# 創建全局執行器實例
ai_executor = AITaskExecutor()

@celery_app.task(bind=True, name='task.tasks.ai_tasks.save_chat_message')
def save_chat_message(self, user_id: str, room_id: str, content: str, role: str = "user"):
    """保存聊天消息任務 - 調度模式"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': f'開始調度保存{role}消息任務'}
        )
        
        logger.info(f"調度保存聊天消息: user_id={user_id}, room_id={room_id}, role={role}")
        
        # 調用應用端 API 保存消息
        if role == "user":
            result = ai_executor.save_user_message(user_id, room_id, content, role)
        else:
            result = ai_executor.save_ai_response(user_id, room_id, content)
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': f'{role}消息保存任務調度完成'}
        )
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'result': result,
            'completed_at': datetime.now().isoformat(),
            'execution_mode': 'http_api'
        }
        
    except Exception as e:
        logger.error(f"保存聊天消息任務調度失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.ai_tasks.vectorize_messages')
def vectorize_messages(self, user_id: str):
    """向量化消息任務 - 調度模式"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': f'開始調度向量化用戶 {user_id} 的消息任務'}
        )
        
        logger.info(f"調度向量化用戶消息: user_id={user_id}")
        
        # 調用應用端 API 進行向量化
        result = ai_executor.vectorize_user_messages(user_id)
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '向量化任務調度完成'}
        )
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'user_id': user_id,
            'result': result,
            'completed_at': datetime.now().isoformat(),
            'execution_mode': 'http_api'
        }
        
    except Exception as e:
        logger.error(f"向量化消息任務調度失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.ai_tasks.process_chat_completion')
def process_chat_completion(self, user_id: str, room_id: str, message: str, user_role: str = "助手"):
    """處理聊天完成任務 - 調度模式"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': '開始調度聊天完成處理任務'}
        )
        
        logger.info(f"調度處理聊天完成: user_id={user_id}, room_id={room_id}")
        
        # 調用應用端 API 處理聊天完成
        result = ai_executor.process_chat_completion(user_id, room_id, message)
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '聊天完成處理任務調度完成'}
        )
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'user_id': user_id,
            'room_id': room_id,
            'result': result,
            'completed_at': datetime.now().isoformat(),
            'execution_mode': 'http_api'
        }
        
    except Exception as e:
        logger.error(f"處理聊天完成任務調度失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise

@celery_app.task(bind=True, name='task.tasks.ai_tasks.get_chat_history')
def get_chat_history(self, user_id: str, room_id: str = None):
    """獲取聊天歷史任務 - 調度模式"""
    try:
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': f'開始調度獲取用戶 {user_id} 的聊天歷史任務'}
        )
        
        logger.info(f"調度獲取聊天歷史: user_id={user_id}, room_id={room_id}")
        
        # 調用應用端 API 獲取歷史記錄
        result = ai_executor.get_user_history(user_id, room_id)
        
        current_task.update_state(
            state='PROGRESS',
            meta={'current': 100, 'total': 100, 'status': '歷史記錄獲取任務調度完成'}
        )
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'user_id': user_id,
            'room_id': room_id,
            'result': result,
            'completed_at': datetime.now().isoformat(),
            'execution_mode': 'http_api'
        }
        
    except Exception as e:
        logger.error(f"獲取聊天歷史任務調度失敗: {str(e)}")
        current_task.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise 