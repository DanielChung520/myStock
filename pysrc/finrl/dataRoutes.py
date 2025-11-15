import os
from flask import Blueprint, jsonify, current_app, request
from finrl.dataSerice import CsvReader
from finrl.aiFinRLmodel import RLModelTrainer
from ai.RL_EnvHandler import RLConfigHandler
import time
import traceback
import threading
from threading import Lock
from finrl.rl_task import rl_task
from finrl.showModel import get_model_summary, get_model_full_info
from finrl.featureNormalStateDesign import FeatureNormalStateDesign
from finrl.dataSerice import JsonConfigService
from flask import Flask
import flask
from finrl.dataNormalState import DataNormalState
from ai.models.ai_analysis import StockAnalysis, StockAnalysisNorm
from datetime import datetime, timedelta
from extensions import db
import logging

# 取得全域 app 實例
app = flask.current_app._get_current_object() if flask.has_app_context() else None

# 創建藍圖
rl_data_bp = Blueprint('rl_data', __name__)

# 初始化 CSV 讀取器
csv_reader = CsvReader()

class TrainingMonitor:
    def __init__(self):
        self.status = {
            'is_training': False,
            'progress': 0,
            'episode': 0,
            'total_episodes': 0,
            'current_reward': 0,
            'message': '無訓練任務執行中',
            'exploration_rate': 0
        }
        self.lock = Lock()
        self._monitor_thread = None
        self._should_stop = False

    def start_monitoring(self, trainer):
        """啟動監控線程"""
        if self._monitor_thread is None or not self._monitor_thread.is_alive():
            self._should_stop = False
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop,
                args=(trainer,),
                daemon=True
            )
            self._monitor_thread.start()

    def stop_monitoring(self):
        """停止監控線程"""
        self._should_stop = True
        if self._monitor_thread:
            self._monitor_thread.join(timeout=1.0)

    def _monitor_loop(self, trainer):
        """監控循環"""
        while not self._should_stop:
            try:
                with self.lock:
                    if trainer and trainer._training_status == 'running':
                        self.status = {
                            'is_training': True,
                            'progress': trainer.current_progress,
                            'episode': trainer.env.day if trainer.env else 0,
                            'total_episodes': trainer.config['training_parameters'].get('episodes', 100) if trainer.config else 0,
                            'current_reward': trainer.best_total_reward if hasattr(trainer, 'best_total_reward') else 0,
                            'message': '訓練進行中',
                            'exploration_rate': trainer.agent.epsilon if trainer.agent else 0
                        }
                    else:
                        self.status = {
                            'is_training': False,
                            'progress': 0,
                            'episode': 0,
                            'total_episodes': 0,
                            'current_reward': 0,
                            'message': '無訓練任務執行中',
                            'exploration_rate': 0
                        }
            except Exception as e:
                current_app.logger.error(f"監控過程中發生錯誤: {str(e)}")
            time.sleep(1)  # 每秒更新一次狀態

    def get_status(self):
        """獲取當前狀態"""
        with self.lock:
            return self.status.copy()

# 創建全局監控器實例
training_monitor = TrainingMonitor()

@rl_data_bp.route('/start_training', methods=['POST'])
def start_training():
    try:
        # 獲取配置
        config_handler = RLConfigHandler()
        active_config = config_handler.get_active_config()
        if not active_config:
            return jsonify({
                "status": "error",
                "message": "無法獲取有效的配置"
            }), 400
        # 取得 portfolio_name 參數
        req_data = request.get_json() or {}
        portfolio_name = req_data.get('portfolio_name')
        # 創建任務記錄
        task = rl_task.create_task(
            task_type='rl_training',
            message='初始化 RL 訓練環境...',
            parameters=active_config['parameters'],
            metadata={'description': 'RL 模型訓練任務'}
        )
        # 創建訓練器實例
        trainer = RLModelTrainer(
            task_id=task['id'],
            config=active_config['parameters'],
            portfolio_name=portfolio_name
        )
        # 保存訓練器實例到 app 配置
        current_app.config['rl_trainer'] = trainer
        # 啟動監控
        training_monitor.start_monitoring(trainer)

        # 取得 app 實例
        app = current_app._get_current_object()

        def run_training_with_context(trainer, app):
            with app.app_context():
                trainer.train()

        training_thread = threading.Thread(
            target=run_training_with_context,
            args=(trainer, app),
            daemon=True
        )
        training_thread.start()
        return jsonify({
            "status": "success",
            "message": "訓練任務已啟動",
            "task_id": task['id']
        })
    except Exception as e:
        current_app.logger.error(f"啟動訓練時發生錯誤: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"啟動訓練失敗: {str(e)}"
        }), 500

@rl_data_bp.route('/training_status', methods=['GET'])
def get_training_status():
    """獲取當前訓練狀態"""
    try:
        # 從 app 上下文獲取訓練器實例
        trainer = current_app.config.get('rl_trainer')
        if trainer:
            task = rl_task.get_task(trainer.task_id)
            if task:
                return jsonify({
                    "status": "success",
                    "data": {
                        "is_training": task['status'] == 'running',
                        "progress": task['progress'],
                        "message": task['message'],
                        "metadata": task['metadata']
                    }
                })
        
        return jsonify({
            "status": "success",
            "data": {
                "is_training": False,
                "progress": 0,
                "message": "無進行中的訓練",
                "metadata": {}
            }
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"獲取訓練狀態失敗: {str(e)}"
        }), 500

@rl_data_bp.route('/check_training', methods=['GET'])
def check_training():
    """檢查是否有訓練正在執行"""
    try:
        # 獲取所有正在運行的訓練任務
        running_tasks = rl_task.list_tasks(task_type='rl_training', status='running')
        if running_tasks:
            task = running_tasks[0]  # 獲取最新的運行任務
            return jsonify({
                "status": "success",
                "data": {
                    "is_training": True,
                    "progress": task['progress'],
                    "message": task['message'],
                    "metadata": task['metadata']
                }
            })
        
        return jsonify({
            "status": "success",
            "data": {
                "is_training": False,
                "progress": 0,
                "message": "無訓練任務執行中",
                "metadata": {}
            }
        })
    except Exception as e:
        current_app.logger.error(f"檢查訓練狀態時發生錯誤: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": f"檢查訓練狀態失敗: {str(e)}"
        }), 500

@rl_data_bp.route('/evaluation/<model_id>', methods=['GET'])
def read_evaluation(model_id):
    try:
        current_app.logger.info(f"Received evaluation request for model_id: {model_id}")
        evaluations = csv_reader.read_evaluation(model_id)
        current_app.logger.info(f"Evaluation result: {evaluations}")
        return jsonify({"evaluations": evaluations})
    except FileNotFoundError as e:
        current_app.logger.error(f"File not found error: {str(e)}")
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        current_app.logger.error(f"Unexpected error in read_evaluation: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@rl_data_bp.route('/trades/<model_id>', methods=['GET'])
def read_trades(model_id):
    try:
        trades = csv_reader.read_trades(model_id)
        return jsonify({"trades": trades})
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 404

@rl_data_bp.route('/evaluation_list', methods=['GET'])
def get_evalue_list():
    try:
        model_ids = csv_reader.get_evalue_list()
        return jsonify({"model_ids": model_ids})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rl_data_bp.route('/trade_list', methods=['GET'])
def get_trade_list():
    try:
        model_ids = csv_reader.get_trade_list()
        return jsonify({"model_ids": model_ids})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rl_data_bp.route('/stop_training', methods=['POST'])
def stop_training():
    """停止訓練"""
    try:
        # 從 app 上下文獲取訓練器實例
        trainer = current_app.config.get('rl_trainer')
        if trainer:
            task = rl_task.get_task(trainer.task_id)
            if task and task['status'] == 'running':
                # 更新任務狀態
                rl_task.update_task_status(
                    task_id=trainer.task_id,
                    status='stopping',
                    message='正在停止訓練...'
                )
                
                # 停止訓練器
                trainer._training_status = 'stopping'
                
                return jsonify({
                    "status": "success",
                    "message": "訓練正在停止"
                })
        
        return jsonify({
            "status": "success",
            "message": "沒有正在進行的訓練"
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"停止訓練失敗: {str(e)}"
        }), 500

@rl_data_bp.route('/show_model/<model_id>', methods=['GET'])
def show_model(model_id):
    """
    回傳模型 summary、權重資訊、配置、結構圖
    """
    csv_reader = CsvReader()
    vmodel_id = csv_reader.get_model_id_from_eval_filename(model_id)
    if not vmodel_id:
        return jsonify({"status": "error", "message": f"找不到 evaluation 檔案或 model_id 欄位: {model_id}"}), 404

    model_dir = os.path.join(os.path.dirname(__file__), 'data', 'models', vmodel_id)
    model_path = os.path.join(model_dir, 'model.h5')
    config_path = os.path.join(model_dir, 'config.json')
    structure_img_path = os.path.join(model_dir, 'model_structure.png')

    if not os.path.exists(model_path):
        return jsonify({"status": "error", "message": f"找不到模型檔案: {model_path}"}), 404

    info = get_model_full_info(model_path, config_path, structure_img_path)
    if 'error' in info:
        return jsonify({"status": "error", "message": info['error']}), 500

    return jsonify({"status": "success", **info})

@rl_data_bp.route('/process_stock_features', methods=['POST'])
def process_stock_features():
    """處理股票特徵標準化與狀態設計"""
    try:
        # 從請求體中獲取參數
        data = request.get_json()
        portfolio_path = data.get('portfolio_path')
        days = int(data.get('days', 100))  # 默認抓取 100 天的數據

        # 創建 FeatureNormalStateDesign 實例
        processor = FeatureNormalStateDesign(portfolio_path=portfolio_path, days=days)

        # 執行處理流程
        processed_data = processor.process()

        if processed_data.empty:
            return jsonify({
                "status": "error",
                "message": "未找到任何股票的數據"
            }), 404

        return jsonify({
            "status": "success",
            "message": "數據處理完成",
            "data": processed_data.to_dict(orient='records')  # 將 DataFrame 轉換為字典列表
        })

    except Exception as e:
        current_app.logger.error(f"處理股票特徵時發生錯誤: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": f"處理股票特徵時發生錯誤: {str(e)}"
        }), 500

@rl_data_bp.route('/portfolio_list', methods=['GET'])
def get_portfolio_list():
    """取得 portfolio.json 產業清單"""
    try:
        industry_list = JsonConfigService.get_portfolio_list()
        return jsonify({
            "status": "success",
            "data": industry_list
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"取得產業清單失敗: {str(e)}"
        }), 500

@rl_data_bp.route('/process_stock_norm', methods=['POST'])
def process_stock_norm():
    """處理股票技術分析標準化數據"""
    try:
        # 從請求體中獲取參數
        data = request.get_json()
        portfolio_name = data.get('portfolio_name')
        days = int(data.get('days', 100))  # 默認處理 100 天的數據
        
        if not portfolio_name:
            return jsonify({
                "status": "error",
                "message": "缺少必要參數 portfolio_name"
            }), 400

        # 創建 DataNormalState 實例
        processor = DataNormalState(
            portfolio_name=portfolio_name,
            days=days
        )

        # 執行處理流程
        processed_data = processor.process()

        if processed_data.empty:
            return jsonify({
                "status": "error",
                "message": "未找到任何股票的數據"
            }), 404

        return jsonify({
            "status": "success",
            "message": "數據標準化處理完成",
            "data": {
                "rows_processed": len(processed_data),
                "tickers": processed_data['ticker'].unique().tolist()
            }
        })

    except Exception as e:
        current_app.logger.error(f"處理股票標準化數據時發生錯誤: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": f"處理股票標準化數據時發生錯誤: {str(e)}"
        }), 500

@rl_data_bp.route('/get_stock_norm/<ticker>', methods=['GET'])
def get_stock_norm_route(ticker):
    """獲取指定股票的標準化數據"""
    try:
        # 調用 dataNormalState 中的 get_stock_norm 函數
        return get_stock_norm(ticker)
    except Exception as e:
        current_app.logger.error(f"獲取股票標準化數據時發生錯誤: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": f"獲取股票標準化數據時發生錯誤: {str(e)}"
        }), 500

@rl_data_bp.route('/get_stock_norm_list', methods=['GET'])
def get_stock_norm_list():
    """獲取所有已標準化的股票清單"""
    try:
        # 查詢所有不重複的股票代碼
        tickers = db.session.query(StockAnalysisNorm.ticker).distinct().all()
        ticker_list = [ticker[0] for ticker in tickers]

        # 對於每個股票，獲取最新的更新時間
        result = []
        for ticker in ticker_list:
            latest_record = StockAnalysisNorm.query.filter_by(
                ticker=ticker
            ).order_by(StockAnalysisNorm.date.desc()).first()
            
            if latest_record:
                result.append({
                    "ticker": ticker,
                    "last_update": str(latest_record.date),
                    "records_count": StockAnalysisNorm.query.filter_by(ticker=ticker).count()
                })

        return jsonify({
            "status": "success",
            "data": {
                "total_stocks": len(result),
                "stocks": result
            }
        })

    except Exception as e:
        current_app.logger.error(f"獲取標準化股票清單時發生錯誤: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": f"獲取標準化股票清單時發生錯誤: {str(e)}"
        }), 500

@rl_data_bp.route('/process_all_stock_norm', methods=['POST'])
def process_all_stock_norm():
    """處理所有股票技術分析標準化數據（全表處理）"""
    from flask import current_app
    
    try:
        with current_app.app_context():
            # 設置 SQLAlchemy 日誌
            logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
            logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)
            
            # 添加詳細的 SQL 日誌處理器
            sql_handler = logging.FileHandler('logs/sql.log')
            sql_handler.setLevel(logging.DEBUG)
            sql_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            sql_handler.setFormatter(sql_formatter)
            logging.getLogger('sqlalchemy.engine').addHandler(sql_handler)
            
            # 設置 SQLAlchemy 詳細日誌
            logging.basicConfig()
            logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
            logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)
            
            print("開始處理所有股票標準化數據")
            
            # 檢查資料庫連接
            try:
                result = db.session.execute(db.text("SELECT @@sql_mode")).scalar()
                print(f"當前 SQL Mode: {result}")
                print("資料庫連接正常")
            except Exception as e:
                print(f"資料庫連接異常: {str(e)}")
                raise
            
            # 先清空 stock_analysis_norm 表
            try:
                print("正在清空 stock_analysis_norm 表...")
                db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 0"))
                db.session.execute(db.text("TRUNCATE TABLE stock_analysis_norm"))
                db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 1"))
                db.session.commit()
                print("stock_analysis_norm 表已清空")
                
                # 驗證表是否真的被清空
                count = db.session.execute(db.text("SELECT COUNT(*) FROM stock_analysis_norm")).scalar()
                print(f"清空後的記錄數: {count}")
            except Exception as e:
                print(f"清空表時發生錯誤: {str(e)}")
                db.session.rollback()
                raise
            
            # 獲取所有不重複的股票代碼
            tickers = db.session.query(StockAnalysis.ticker).distinct().all()
            tickers = [ticker[0] for ticker in tickers]
            
            logging.getLogger(f"找到 {len(tickers)} 支股票需要處理")
            
            if not tickers:
                return jsonify({
                    "status": "error",
                    "message": "未找到任何股票數據"
                }), 404

            # 創建 DataNormalState 實例
            processor = DataNormalState(portfolio_name="all_stocks")
            total_stocks = len(tickers)
            processed_stocks = 0
            processed_records = 0
            failed_stocks = []

            # 在處理每個股票之前確保有新的 session
            for ticker in tickers:
                try:
                    db.session.remove()  # 清除之前的 session
                    db.session.begin()  # 開始新的事務
                    
                    print(f"正在處理股票==》 {ticker} ({processed_stocks + 1}/{total_stocks})")
                    raw_data = processor.fetch_raw_data(ticker)
                    if raw_data.empty:
                        print(f"未找到 {ticker} 的數據，跳過處理")
                        failed_stocks.append({"ticker": ticker, "reason": "無數據"})
                        continue
                    
                    normalized_data = processor.group_and_normalize(raw_data)
                    if not normalized_data.empty:
                        processed_records += len(normalized_data)
                        processed_stocks += 1
                        print(f"股票 {ticker} 處理完成，共 {len(normalized_data)} 筆記錄")
                    
                    db.session.commit()  # 提交這個股票的所有更改
                    
                except Exception as e:
                    error_msg = str(e)
                    print(f"處理股票 {ticker} 時發生錯誤: {error_msg}")
                    failed_stocks.append({"ticker": ticker, "reason": error_msg})
                    db.session.rollback()
                    continue
                finally:
                    db.session.remove()  # 確保清理 session
            
            return jsonify({
                "status": "success",
                "message": "所有股票數據標準化處理完成",
                "data": {
                    "total_stocks": total_stocks,
                    "processed_stocks": processed_stocks,
                    "processed_records": processed_records,
                    "failed_stocks": failed_stocks
                }
            })

    except Exception as e:
        print(f"處理股票標準化數據時發生錯誤: {str(e)}")
        if 'db' in locals() and hasattr(db, 'session'):
            db.session.rollback()
            db.session.remove()
        return jsonify({
            "status": "error",
            "message": f"處理股票標準化數據時發生錯誤: {str(e)}"
        }), 500
