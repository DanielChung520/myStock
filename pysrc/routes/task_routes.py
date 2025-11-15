from flask import Blueprint, request, jsonify, current_app
from services.task_service import TaskService
from ai.aiAnalysis_service import AiAnalysysService
from ai.stk_service import StockListService
from ai.aiRLmodel import RLModelTrainer
import logging
import threading
import traceback
from datetime import datetime

task_bp = Blueprint('task', __name__)
logger = logging.getLogger(__name__)

# 全局 SocketIO 實例（將在 app.py 中設置）
_socketio_instance = None

def set_socketio_instance(sio):
    """設置全局 SocketIO 實例"""
    global _socketio_instance
    _socketio_instance = sio

def get_socketio_instance():
    """獲取全局 SocketIO 實例"""
    return _socketio_instance

# 任務執行器映射表
TASK_EXECUTORS = {
    'stock_analysis': AiAnalysysService.analyze_all_stocks,
    'data_download': StockListService.download_all_stocks_data,  # 添加下載歷史資料任務
    'rl_training': lambda task_id, **kwargs: RLModelTrainer(task_id).train(**kwargs),
    # 可以在這裡添加更多任務執行器
    # 'model_training': ModelService.train_model,
}

def truncate_error_message(message: str, max_length: int = 450) -> str:
    """截斷錯誤消息，確保不超過數據庫欄位長度限制"""
    if len(message) <= max_length:
        return message
    return message[:max_length] + "..."

def execute_task(task_id):
    """執行任務的通用函數"""
    try:
        logger.info(f"開始執行任務: {task_id}")
        
        # 獲取任務信息
        task = TaskService.get_task(task_id, use_new_session=True)
        if not task:
            logger.error(f"任務不存在: {task_id}")
            return
            
        # 更新任務狀態為運行中
        logger.info(f"更新任務狀態為運行中: {task_id}")
        TaskService.update_task_status(
            task_id=task_id,
            status='running',
            message='開始執行...',
            progress=0,
            use_new_session=True
        )
        
        try:
            # 獲取任務執行器
            executor = TASK_EXECUTORS.get(task.task_type)
            if not executor:
                error_msg = f"未找到任務類型 {task.task_type} 的執行器"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.info(f"開始執行 {task.task_type} 任務...")
            
            # 根據任務類型處理參數
            parameters = {'task_id': task_id}  # 确保所有任务都接收 task_id
            
            # 如果有額外參數，合併到 parameters 中
            if task.parameters:
                parameters.update(task.parameters)
                
            # 對於 RL 訓練任務，處理日期參數
            if task.task_type == 'rl_training':
                if 'start_date' in parameters:
                    parameters['start_date'] = datetime.fromisoformat(parameters['start_date'])
                if 'end_date' in parameters:
                    parameters['end_date'] = datetime.fromisoformat(parameters['end_date'])
            
            # 執行任務
            logger.info(f"開始執行任務，參數: {parameters}")
            result = executor(**parameters)
            
            # 檢查任務是否被停止
            if TaskService.is_task_stopping(task_id):
                logger.info(f"任務 {task_id} 已被停止")
                TaskService.update_task_status(
                    task_id=task_id,
                    status='stopped',
                    message='任務已停止',
                    progress=0,
                    use_new_session=True
                )
                return
            
            # 更新任務狀態為完成
            logger.info(f"任務執行完成，更新狀態: {task_id}")
            TaskService.update_task_status(
                task_id=task_id,
                status='completed',
                message='執行完成',
                progress=100,
                result=result,
                use_new_session=True
            )
            
            logger.info(f"任務 {task_id} 執行完成")
            
        except Exception as e:
            logger.error(f"任務執行出錯: {str(e)}")
            logger.error(traceback.format_exc())
            error_message = truncate_error_message(f'執行出錯: {str(e)}')
            TaskService.update_task_status(
                task_id=task_id,
                status='error',
                message=error_message,
                use_new_session=True
            )
            
    except Exception as e:
        logger.error(f"任務處理失敗: {str(e)}")
        logger.error(traceback.format_exc())

@task_bp.route('/create', methods=['POST'])
def create_task():
    """創建新任務
    
    Request Body:
        {
            "task_type": "stock_analysis",  # 必需，任務類型
            "parameters": {},               # 可選，任務參數
            "metadata": {}                  # 可選，任務元數據
        }
    """
    try:
        data = request.get_json()
        task_type = data.get('task_type')
        
        if not task_type:
            return jsonify({
                'status': 'error',
                'message': '缺少任務類型'
            }), 400
            
        if task_type not in TASK_EXECUTORS:
            return jsonify({
                'status': 'error',
                'message': f'不支持的任務類型: {task_type}'
            }), 400
        
        logger.info(f"開始創建任務，類型: {task_type}")
        
        # 創建任務記錄
        task = TaskService.create_task(
            task_type=task_type,
            message='等待開始...',
            parameters=data.get('parameters', {}),
            metadata=data.get('metadata', {})
        )
        
        if not task:
            logger.error("創建任務失敗")
            return jsonify({
                'status': 'error',
                'message': '創建任務失敗'
            }), 500
            
        logger.info(f"任務創建成功: {task.id}")
        
        # 獲取當前的應用上下文
        app = current_app._get_current_object()
        
        def run_task():
            with app.app_context():
                try:
                    execute_task(task.id)
                except Exception as e:
                    logger.error(f"執行任務時出錯: {str(e)}")
                    logger.error(traceback.format_exc())
        
        # 啟動後台執行緒
        thread = threading.Thread(target=run_task)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'success',
            'data': task.to_dict()
        })
        
    except Exception as e:
        logger.error(f"創建任務失敗: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': truncate_error_message(str(e))
        }), 500

@task_bp.route('/<task_id>', methods=['GET'])
def get_task(task_id):
    """獲取任務狀態"""
    try:
        logger.info(f"獲取任務狀態: {task_id}")
        task = TaskService.get_task(task_id)
        
        if not task:
            return jsonify({
                'status': 'error',
                'message': '任務不存在'
            }), 404
            
        return jsonify({
            'status': 'success',
            'data': task.to_dict()
        })
        
    except Exception as e:
        logger.error(f"獲取任務失敗: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': truncate_error_message(str(e))
        }), 500

@task_bp.route('/list', methods=['GET'])
def list_tasks():
    """獲取任務列表
    
    Query Parameters:
        type: 任務類型（可選）
        status: 任務狀態（可選）
        created_by: 創建者（可選）
    """
    try:
        task_type = request.args.get('type')
        status = request.args.get('status')
        created_by = request.args.get('created_by')
        
        logger.info(f"獲取任務列表: type={task_type}, status={status}, created_by={created_by}")
        
        tasks = TaskService.list_tasks(
            task_type=task_type,
            status=status,
            created_by=created_by
        )
        
        return jsonify({
            'status': 'success',
            'data': [task.to_dict() for task in tasks]
        })
        
    except Exception as e:
        logger.error(f"獲取任務列表失敗: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': truncate_error_message(str(e))
        }), 500

@task_bp.route('/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """刪除任務"""
    try:
        logger.info(f"準備刪除任務: {task_id}")
        
        if TaskService.delete_task(task_id):
            logger.info(f"任務刪除成功: {task_id}")
            return jsonify({
                'status': 'success',
                'message': '任務已刪除'
            })
        else:
            logger.warning(f"要刪除的任務不存在: {task_id}")
            return jsonify({
                'status': 'error',
                'message': '任務不存在'
            }), 404
            
    except Exception as e:
        logger.error(f"刪除任務失敗: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': truncate_error_message(str(e))
        }), 500

@task_bp.route('/stop', methods=['POST'])
def stop_task():
    """停止任務執行
    
    Request Body:
        {
            "task_id": "xxx"  # 必需，任務ID
        }
    """
    try:
        data = request.get_json()
        task_id = data.get('task_id')
        
        logger.info(f"收到停止任務請求: {task_id}")
        
        if not task_id:
            logger.warning("請求中缺少task_id")
            return jsonify({
                'status': 'error',
                'message': '缺少任務ID'
            }), 400
            
        logger.info(f"準備停止任務: {task_id}")
        
        # 直接尝试停止任务
        stop_result = TaskService.stop_task(task_id)
        
        if stop_result:
            logger.info(f"任務 {task_id} 已成功發送停止信號")
            return jsonify({
                'status': 'success',
                'message': '已發送停止信號'
            })
        else:
            logger.error(f"停止任務 {task_id} 失敗")
            # 获取最新任务状态
            task = TaskService.get_task(task_id)
            if not task:
                return jsonify({
                    'status': 'error',
                    'message': '任務不存在'
                }), 404
                
            # 提供更具体的错误信息
            status = task.status if hasattr(task, 'status') else '未知'
            return jsonify({
                'status': 'error',
                'message': f'停止任務失敗，當前狀態: {status}'
            }), 400
            
    except Exception as e:
        logger.error(f"停止任務失敗: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': f'處理停止請求時發生錯誤: {truncate_error_message(str(e))}'
        }), 500

# WebSocket 事件處理器（將在 app.py 中註冊）
async def handle_subscribe_task(sid, data):
    """處理訂閱任務事件"""
    try:
        task_id = data.get('task_id')
        if task_id:
            logger.info(f"客戶端 {sid} 訂閱任務: {task_id}")
            # 這裡可以實現任務狀態推送邏輯
    except Exception as e:
        logger.error(f"處理訂閱任務事件時出錯: {str(e)}")

async def handle_create_task(sid, data):
    """處理創建任務事件"""
    try:
        task_type = data.get('task_type')
        parameters = data.get('parameters', {})
        metadata = data.get('metadata', {})
        
        if not task_type:
            await get_socketio_instance().emit('error', {'message': '缺少任務類型'}, room=sid)
            return
            
        # 創建任務
        task = TaskService.create_task(
            task_type=task_type,
            message='等待開始...',
            parameters=parameters,
            metadata=metadata
        )
        
        if task:
            task_data = task.to_dict()
            await get_socketio_instance().emit('task_created', task_data, room=sid)
            
            # 啟動任務執行
            app = current_app._get_current_object()
            def run_task():
                with app.app_context():
                    try:
                        execute_task(task.id)
                    except Exception as e:
                        logger.error(f"執行任務時出錯: {str(e)}")
            
            thread = threading.Thread(target=run_task)
            thread.daemon = True
            thread.start()
        else:
            await get_socketio_instance().emit('error', {'message': '創建任務失敗'}, room=sid)
            
    except Exception as e:
        logger.error(f"處理創建任務事件時出錯: {str(e)}")
        await get_socketio_instance().emit('error', {'message': str(e)}, room=sid)

async def handle_stop_task(sid, data):
    """處理停止任務事件"""
    try:
        task_id = data.get('task_id')
        if task_id:
            logger.info(f"收到停止任務請求: {task_id}")
            success = TaskService.stop_task(task_id)
            if success:
                await get_socketio_instance().emit('task_stop_requested', {'task_id': task_id}, room=sid)
            else:
                await get_socketio_instance().emit('error', {'message': '停止任務失敗'}, room=sid)
        else:
            await get_socketio_instance().emit('error', {'message': '缺少任務ID'}, room=sid)
    except Exception as e:
        logger.error(f"處理停止任務事件時出錯: {str(e)}")
        await get_socketio_instance().emit('error', {'message': str(e)}, room=sid)

async def broadcast_task_update(task):
    """廣播任務更新"""
    try:
        sio = get_socketio_instance()
        if sio and task:
            task_data = task.to_dict()
            
            # 廣播通用任務更新
            await sio.emit('task_status_updated', task_data)
            
            # 廣播特定類型的任務更新
            event_name = f'{task.task_type}_status_updated'
            await sio.emit(event_name, task_data)
        else:
            logger.warning("SocketIO 實例不可用或任務為空")
    except Exception as e:
        logger.error(f"廣播任務更新時出錯: {str(e)}")

@task_bp.route('/create_rl_training', methods=['POST'])
def create_rl_training_task():
    """創建強化學習訓練任務"""
    try:
        data = request.get_json()
        
        # 驗證必要參數
        required_params = ['industry', 'start_date', 'end_date']
        for param in required_params:
            if param not in data:
                return jsonify({
                    'status': 'error',
                    'message': f'缺少必要參數: {param}'
                }), 400
        
        logger.info(f"開始創建 RL 訓練任務，產業: {data['industry']}")
        
        # 創建任務記錄
        task = TaskService.create_task(
            task_type='rl_training',
            message='等待開始 RL 訓練...',
            parameters=data,
            metadata={'industry': data['industry']}
        )
        
        if not task:
            logger.error("創建 RL 訓練任務失敗")
            return jsonify({
                'status': 'error',
                'message': '創建任務失敗'
            }), 500
            
        logger.info(f"RL 訓練任務創建成功: {task.id}")
        
        # 獲取當前的應用上下文
        app = current_app._get_current_object()
        
        def run_training():
            with app.app_context():
                try:
                    execute_task(task.id)
                except Exception as e:
                    logger.error(f"執行 RL 訓練任務時出錯: {str(e)}")
                    logger.error(traceback.format_exc())
        
        # 啟動後台執行緒
        thread = threading.Thread(target=run_training)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'success',
            'data': task.to_dict()
        })
        
    except Exception as e:
        logger.error(f"創建 RL 訓練任務失敗: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': truncate_error_message(str(e))
        }), 500
