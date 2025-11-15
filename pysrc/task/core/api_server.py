"""
純粹的任務管理API服務器
提供統一的任務調度接口，不依賴具體業務邏輯
"""

import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from .task_manager import task_manager

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 創建Flask應用
app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health_check():
    """健康檢查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'task_manager'
    })

@app.route('/api/tasks/submit', methods=['POST'])
def submit_task():
    """提交通用任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        task_type = data.get('task_type')
        task_data = data.get('task_data', {})
        queue = data.get('queue', 'default')
        countdown = data.get('countdown')
        eta_str = data.get('eta')
        
        if not task_type:
            return jsonify({'error': '缺少task_type參數'}), 400
        
        # 處理ETA時間
        eta = None
        if eta_str:
            try:
                eta = datetime.fromisoformat(eta_str)
            except ValueError:
                return jsonify({'error': '無效的ETA時間格式'}), 400
        
        result = task_manager.submit_task(
            task_type=task_type,
            task_data=task_data,
            queue=queue,
            countdown=countdown,
            eta=eta
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/chat', methods=['POST'])
def submit_chat_task():
    """提交聊天任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        room_id = data.get('room_id')
        action = data.get('action')
        task_data = data.get('data', {})
        
        if not all([user_id, room_id, action]):
            return jsonify({'error': '缺少必要參數: user_id, room_id, action'}), 400
        
        result = task_manager.submit_chat_task(
            user_id=user_id,
            room_id=room_id,
            action=action,
            data=task_data
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交聊天任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/vector', methods=['POST'])
def submit_vector_task():
    """提交向量化任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        content = data.get('content')
        metadata = data.get('metadata', {})
        
        if not all([user_id, content]):
            return jsonify({'error': '缺少必要參數: user_id, content'}), 400
        
        result = task_manager.submit_vector_task(
            user_id=user_id,
            content=content,
            metadata=metadata
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交向量化任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/analysis', methods=['POST'])
def submit_analysis_task():
    """提交分析任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        content = data.get('content')
        analysis_type = data.get('analysis_type')
        params = data.get('params', {})
        
        if not all([content, analysis_type]):
            return jsonify({'error': '缺少必要參數: content, analysis_type'}), 400
        
        result = task_manager.submit_analysis_task(
            content=content,
            analysis_type=analysis_type,
            params=params
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交分析任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/finrl', methods=['POST'])
def submit_finrl_task():
    """提交FINRL任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        task_name = data.get('task_name')
        params = data.get('params', {})
        
        if not task_name:
            return jsonify({'error': '缺少必要參數: task_name'}), 400
        
        result = task_manager.submit_finrl_task(
            task_name=task_name,
            params=params
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交FINRL任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/xgb', methods=['POST'])
def submit_xgb_task():
    """提交XGB任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        task_name = data.get('task_name')
        params = data.get('params', {})
        
        if not task_name:
            return jsonify({'error': '缺少必要參數: task_name'}), 400
        
        result = task_manager.submit_xgb_task(
            task_name=task_name,
            params=params
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"提交XGB任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<task_id>/status', methods=['GET'])
def get_task_status(task_id):
    """獲取任務狀態"""
    try:
        result = task_manager.get_task_status(task_id)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"獲取任務狀態失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<task_id>/cancel', methods=['POST'])
def cancel_task(task_id):
    """取消任務"""
    try:
        result = task_manager.cancel_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"取消任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/clear/failed', methods=['POST'])
def clear_failed_tasks():
    """清除失敗的任務"""
    try:
        data = request.get_json() or {}
        
        task_type = data.get('task_type')
        user_id = data.get('user_id')
        days_old = data.get('days_old')
        
        result = task_manager.clear_failed_tasks(
            task_type=task_type,
            user_id=user_id,
            days_old=days_old
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"清除失敗任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/clear/specific', methods=['POST'])
def clear_specific_task():
    """清除特定任務"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        task_id = data.get('task_id')
        
        if not task_id:
            return jsonify({'error': '缺少必要參數: task_id'}), 400
        
        result = task_manager.clear_specific_task(task_id)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"清除特定任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/clear/old', methods=['POST'])
def clear_old_tasks():
    """清除舊任務"""
    try:
        data = request.get_json() or {}
        
        days_old = data.get('days_old', 7)
        task_type = data.get('task_type')
        
        result = task_manager.clear_old_tasks(
            days_old=days_old,
            task_type=task_type
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"清除舊任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/clear/all', methods=['POST'])
def clear_all_tasks():
    """清除所有任務（危險操作）"""
    try:
        data = request.get_json() or {}
        confirm = data.get('confirm', False)
        
        result = task_manager.clear_all_tasks(confirm=confirm)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"清除所有任務失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/queues/status', methods=['GET'])
def get_queue_status():
    """獲取隊列狀態"""
    try:
        result = task_manager.get_queue_status()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"獲取隊列狀態失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/history', methods=['GET'])
def get_task_history():
    """獲取任務歷史"""
    try:
        limit = request.args.get('limit', 100, type=int)
        result = task_manager.get_task_history(limit=limit)
        return jsonify({
            'status': 'success',
            'data': result,
            'count': len(result)
        })
        
    except Exception as e:
        logger.error(f"獲取任務歷史失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/statistics', methods=['GET'])
def get_task_statistics():
    """獲取任務統計"""
    try:
        result = task_manager.get_task_statistics()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"獲取任務統計失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/queues', methods=['GET'])
def list_queues():
    """列出所有隊列"""
    queues = [
        {'name': 'default', 'description': '默認隊列（處理所有任務）'}
    ]
    
    return jsonify({
        'status': 'success',
        'queues': queues
    })

@app.route('/api/task-types', methods=['GET'])
def list_task_types():
    """列出支持的任務類型"""
    task_types = [
        {'type': 'chat', 'description': '聊天相關任務', 'queue': 'default'},
        {'type': 'vector', 'description': '向量化任務', 'queue': 'default'},
        {'type': 'analysis', 'description': '分析任務', 'queue': 'default'},
        {'type': 'finrl', 'description': 'FINRL任務', 'queue': 'default'},
        {'type': 'xgb', 'description': 'XGB任務', 'queue': 'default'}
    ]
    
    return jsonify({
        'status': 'success',
        'task_types': task_types
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True) 