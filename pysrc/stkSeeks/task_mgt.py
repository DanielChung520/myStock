import threading
from threading import Lock
import time
from datetime import datetime
import traceback
from .stockSeekTrain import train_and_backtest
from .stockSeekTrainClassify import train_and_backtest as train_and_backtest_classify
from flask import current_app
import gc
from utils.logger_config import setup_loggers, get_training_logger
import uuid
from threading import Thread

# 設置日誌記錄器
general_logger, _ = setup_loggers()

class TaskManager:
    def __init__(self):
        self.current_task = None
        self.current_portfolio = None
        self.is_running = False
        self.is_classify = False

    def start_training(self, portfolio_name, target_day=1, top_percent=0.1, app_context=None, is_classify=False):
        """開始訓練任務"""
        if self.is_running:
            return False

        self.is_running = True
        self.current_portfolio = portfolio_name
        self.is_classify = is_classify

        def run_training():
            with app_context:
                try:
                    if is_classify:
                        result = train_and_backtest_classify(
                            portfolio_name=portfolio_name,
                            target_day=target_day,
                            top_percent=top_percent
                        )
                    else:
                        result = train_and_backtest(
                            portfolio_name=portfolio_name,
                            target_day=target_day,
                            top_percent=top_percent
                        )

                    if result['status'] == 'success':
                        general_logger.info(f"模型訓練完成: {result}")
                    else:
                        general_logger.error(f"模型訓練失敗: {result['error_message']}")

                except Exception as e:
                    general_logger.error(f"訓練過程中發生錯誤: {str(e)}")
                finally:
                    self.is_running = False
                    self.current_portfolio = None
                    self.is_classify = False

        self.current_task = Thread(target=run_training)
        self.current_task.start()
        return True

    def get_status(self):
        """獲取當前任務狀態"""
        return {
            'is_running': self.is_running,
            'current_portfolio': self.current_portfolio,
            'is_classify': self.is_classify
        }

# 創建全局任務管理器實例
task_manager = TaskManager()
