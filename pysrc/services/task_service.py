from flask import current_app
from models.async_task import AsyncTask
from extensions import db
import uuid
import logging
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
import traceback

logger = logging.getLogger(__name__)

class TaskService:
    # 任務狀態常量
    STATUS_PENDING = 'pending'
    STATUS_RUNNING = 'running'
    STATUS_STOPPING = 'stopping'
    STATUS_STOPPED = 'stopped'
    STATUS_COMPLETED = 'completed'
    STATUS_ERROR = 'error'

    _tasks = {}
    _ai_service = None
    _update_callbacks = []  # 添加回调列表

    @classmethod
    def init_ai_service(cls, ai_service):
        """初始化AI服务实例"""
        cls._ai_service = ai_service

    @classmethod
    def on_task_update(cls, callback):
        """注册任务更新回调函数"""
        if callback not in cls._update_callbacks:
            cls._update_callbacks.append(callback)

    @classmethod
    def remove_task_update_callback(cls, callback):
        """移除任务更新回调函数"""
        if callback in cls._update_callbacks:
            cls._update_callbacks.remove(callback)

    @classmethod
    def _notify_task_update(cls, task):
        """通知所有注册的回调函数"""
        for callback in cls._update_callbacks:
            try:
                # 確保傳遞的是任務對象而不是字典
                if isinstance(task, dict):
                    task_obj = cls.get_task(task['id'])
                    if task_obj:
                        callback(task_obj)
                else:
                    callback(task)
            except Exception as e:
                logger.error(f"执行任务更新回调时出错: {str(e)}")
                logger.error(traceback.format_exc())

    @classmethod
    def create_task(cls, task_id: str, stock_code: str):
        """创建新任务"""
        cls._tasks[task_id] = {
            'id': task_id,
            'stock_code': stock_code,
            'status': cls.STATUS_PENDING,
            'progress': 0,
            'message': '等待开始...',
            'created_at': datetime.now().isoformat()
        }
        return cls._tasks[task_id]

    @classmethod
    def get_task(cls, task_id: str):
        """获取任务信息"""
        return cls._tasks.get(task_id)

    @classmethod
    def update_task_status(cls, task_id, status, message=None, progress=None, metadata=None, result=None, use_new_session=False):
        """更新任務狀態"""
        try:
            logger.info(f"開始更新任務狀態: {task_id}")
            logger.info(f"更新參數: status={status}, message={message}, progress={progress}, metadata={metadata}")
            
            session = cls.get_db_session() if use_new_session else db.session
            
            try:
                task = session.query(AsyncTask).get(task_id)
                if not task:
                    logger.error(f"任務不存在: {task_id}")
                    return None

                # 更新任務狀態
                task.status = status
                if message is not None:
                    task.message = message
                if progress is not None:
                    task.progress = progress
                if metadata is not None:
                    task.task_metadata = metadata
                if result is not None:
                    task.result = result
                
                if status in ['completed', 'error', 'stopped']:
                    task.end_time = datetime.now()

                session.commit()
                logger.info(f"任務狀態更新成功: {task_id}")
                
                # 通知回调函数
                cls._notify_task_update(task)
                
                return task
                
            finally:
                if use_new_session:
                    session.close()
                    
        except Exception as e:
            logger.error(f"更新任務狀態失敗: {str(e)}")
            logger.error(traceback.format_exc())
            if use_new_session:
                session.rollback()
            else:
                db.session.rollback()
            raise

    @classmethod
    def update_task_progress(cls, task_id: str, progress: float, message: str = None):
        """更新任务进度"""
        if task_id in cls._tasks:
            cls._tasks[task_id]['progress'] = progress
            if message:
                cls._tasks[task_id]['message'] = message

    @classmethod
    def stop_task(cls, task_id: str):
        """停止任務
        
        Args:
            task_id: 任務ID
            
        Returns:
            bool: 是否成功發送停止信號
        """
        try:
            logger.info(f"嘗試停止任務: {task_id}")
            
            # 使用新的會話獲取最新的任務狀態
            task = cls.get_task(task_id, use_new_session=True)
            if not task:
                logger.error(f"任務不存在: {task_id}")
                return False
            
            current_status = task.status
            logger.info(f"當前任務狀態: {current_status}")
            
            # 如果任務已經在停止狀態或已停止，則返回成功
            if current_status == cls.STATUS_STOPPING:
                logger.info(f"任務已經在停止過程中: {task_id}")
                return True
                
            if current_status == cls.STATUS_STOPPED:
                logger.info(f"任務已經停止: {task_id}")
                return True
            
            # 如果任務已完成或出錯，則不允許停止
            if current_status in [cls.STATUS_COMPLETED, cls.STATUS_ERROR]:
                logger.warning(f"停止任務失敗，當前狀態: {current_status}")
                raise ValueError(f"無法停止任務，當前狀態為: {current_status}")
            
            # 只有在 pending 或 running 狀態時才允許停止
            if current_status not in [cls.STATUS_PENDING, cls.STATUS_RUNNING]:
                logger.warning(f"任務狀態 {current_status} 不允許停止操作")
                return False
            
            # 更新状态为正在停止
            try:
                cls.update_task_status(
                    task_id=task_id,
                    status=cls.STATUS_STOPPING,
                    message='正在停止任務...',
                    use_new_session=True
                )
                logger.info(f"任務狀態已更新為stopping: {task_id}")
            except Exception as e:
                logger.error(f"更新任務狀態時出錯: {str(e)}")
                raise
            
            # 根據任務類型發送停止信號
            stop_success = False
            
            if task.task_type == 'stock_analysis':
                try:
                    from ai.aiAnalysis_service import AiAnalysysService
                    logger.info(f"向AiAnalysysService發送停止信號: {task_id}")
                    AiAnalysysService.stop_task(task_id)
                    logger.info(f"AiAnalysysService停止信號發送成功: {task_id}")
                    stop_success = True
                except Exception as e:
                    logger.error(f"向AiAnalysysService發送停止信號失敗: {str(e)}")
            
            elif task.task_type == 'rl_training':
                try:
                    from ai.aiRLmodel import RLModelTrainer
                    logger.info(f"向RLModelTrainer發送停止信號: {task_id}")
                    RLModelTrainer.stop_task(task_id)
                    logger.info(f"RLModelTrainer停止信號發送成功: {task_id}")
                    stop_success = True
                except Exception as e:
                    logger.error(f"向RLModelTrainer發送停止信號失敗: {str(e)}")
            
            elif task.task_type == 'data_download':
                try:
                    from ai.stk_service import StockListService
                    logger.info(f"向StockListService發送停止信號: {task_id}")
                    StockListService.stop_task(task_id)
                    logger.info(f"StockListService停止信號發送成功: {task_id}")
                    stop_success = True
                except Exception as e:
                    logger.error(f"向StockListService發送停止信號失敗: {str(e)}")
            
            else:
                logger.warning(f"未知的任務類型: {task.task_type}")
                # 對於未知任務類型，直接標記為已停止
                stop_success = True
            
            if stop_success:
                logger.info(f"任務停止信號發送成功: {task_id}")
                return True
            else:
                logger.error(f"任務停止信號發送失敗: {task_id}")
                return False
                
        except Exception as e:
            logger.error(f"停止任務時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            return False

    @classmethod
    def confirm_task_stopped(cls, task_id: str):
        """確認任務已停止"""
        try:
            cls.update_task_status(
                task_id=task_id,
                status=cls.STATUS_STOPPED,
                message='任務已停止',
                use_new_session=True
            )
            logger.info(f"任務已確認停止: {task_id}")
        except Exception as e:
            logger.error(f"確認任務停止時出錯: {str(e)}")

    @staticmethod
    def get_db_session():
        """獲取新的數據庫會話"""
        engine = create_engine(current_app.config['SQLALCHEMY_DATABASE_URI'])
        session_factory = sessionmaker(bind=engine)
        return scoped_session(session_factory)()

    @staticmethod
    def create_task(task_type, message, parameters=None, metadata=None, created_by=None):
        """創建新任務"""
        try:
            logger.info(f"開始創建任務，類型: {task_type}")
            
            task = AsyncTask(
                id=str(uuid.uuid4()),
                task_type=task_type,
                status=TaskService.STATUS_PENDING,
                message=message,
                parameters=parameters or {},
                task_metadata=metadata or {},
                created_by=created_by,
                created_at=datetime.now()
            )
            
            db.session.add(task)
            db.session.commit()
            
            logger.info(f"任務創建成功: {task.id}")
            
            # 發送 WebSocket 通知
            try:
                from routes.task_routes import get_socketio_instance
                sio = get_socketio_instance()
                if sio:
                    import asyncio
                    task_data = task.to_dict()
                    asyncio.create_task(sio.emit('task_created', task_data))
            except Exception as e:
                logger.warning(f"發送 WebSocket 通知失敗: {str(e)}")
            
            return task
            
        except Exception as e:
            logger.error(f"創建任務失敗: {str(e)}")
            db.session.rollback()
            raise

    @staticmethod
    def get_task(task_id, use_new_session=False):
        """獲取任務"""
        try:
            session = TaskService.get_db_session() if use_new_session else db.session
            task = session.query(AsyncTask).get(task_id)
            return task
        except Exception as e:
            logger.error(f"獲取任務失敗: {str(e)}")
            return None
        finally:
            if use_new_session:
                session.close()

    @staticmethod
    def list_tasks(task_type=None, status=None, created_by=None, use_new_session=False, page=1, per_page=20):
        """獲取任務列表"""
        try:
            session = TaskService.get_db_session() if use_new_session else db.session
            
            query = session.query(AsyncTask)
            
            if task_type:
                query = query.filter(AsyncTask.task_type == task_type)
            if status:
                query = query.filter(AsyncTask.status == status)
            if created_by:
                query = query.filter(AsyncTask.created_by == created_by)
            
            # 按創建時間倒序排列
            query = query.order_by(AsyncTask.created_at.desc())
            
            # 分頁
            total = query.count()
            tasks = query.offset((page - 1) * per_page).limit(per_page).all()
            
            return tasks, total
            
        except Exception as e:
            logger.error(f"獲取任務列表失敗: {str(e)}")
            return [], 0
        finally:
            if use_new_session:
                session.close()

    @staticmethod
    def delete_task(task_id, use_new_session=False):
        """刪除任務"""
        try:
            session = TaskService.get_db_session() if use_new_session else db.session
            
            task = session.query(AsyncTask).get(task_id)
            if not task:
                return False
            
            session.delete(task)
            session.commit()
            
            logger.info(f"任務刪除成功: {task_id}")
            return True
            
        except Exception as e:
            logger.error(f"刪除任務失敗: {str(e)}")
            if use_new_session:
                session.rollback()
            else:
                db.session.rollback()
            return False
        finally:
            if use_new_session:
                session.close()

    @staticmethod
    def is_task_stopping(task_id: str) -> bool:
        """檢查任務是否正在停止"""
        try:
            task = TaskService.get_task(task_id, use_new_session=True)
            return task and task.status == TaskService.STATUS_STOPPING
        except Exception as e:
            logger.error(f"檢查任務停止狀態失敗: {str(e)}")
            return False
