import os
from flask import Blueprint, jsonify, current_app, request
from .task_mgt import task_manager
from .dataPrepare import prepare_data
from .dataPrepareClasify import prepare_data as prepare_data_classify
from .dataHandle import JsonHandle
from .seeksPridic import predict_stock
from .stockSeekTrainClassify import train_and_backtest

# 創建藍圖
stk_seeks_bp = Blueprint('stk_seeks', __name__, url_prefix='/api/stk_seeks')

class StockSeeks:
    def __init__(self):
        pass

@stk_seeks_bp.route('/prepare_data', methods=['POST'])
def prepare_data_route():
    """準備資料的路由"""
    try:
        # 從請求中獲取參數
        data = request.get_json()
        portfolio_name = data.get('portfolio_name')
        target_day = data.get('target_day', 3)
        top_percent = data.get('top_percent', 0.1)

        if not portfolio_name:
            return jsonify({"error": "portfolio_name 是必填參數"}), 400

        # 調用 prepare_data 函數
        X_train, X_test, y_train, y_test = prepare_data(
            portfolio_name=portfolio_name,
            target_day=target_day,
            top_percent=top_percent
        )

        # 返回結果
        return jsonify({
            "message": "資料準備成功",
            "X_train_shape": X_train.shape,
            "X_test_shape": X_test.shape,
            "y_train_shape": y_train.shape,
            "y_test_shape": y_test.shape
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stk_seeks_bp.route('/train/<portfolio>', methods=['POST'])
def train_model(portfolio: str):
    """開始模型訓練的路由"""
    try:
        # 從請求中獲取參數
        data = request.get_json()
        portfolio_name = portfolio
        target_day = data.get('target_day', 3)
        top_percent = data.get('top_percent', 0.1)

        if not portfolio_name:
            return jsonify({"error": "portfolio_name 是必填參數"}), 400

        # 開始訓練任務
        success = task_manager.start_training(
            portfolio_name=portfolio_name,
            target_day=target_day,
            top_percent=top_percent,
            app_context=current_app.app_context()
        )

        if not success:
            return jsonify({
                "error": "已有模型正在訓練中",
                "current_portfolio": task_manager.get_status()['current_portfolio']
            }), 409

        return jsonify({
            "message": "模型訓練已開始",
            "portfolio_name": portfolio_name,
            "target_day": target_day,
            "top_percent": top_percent
        }), 202

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stk_seeks_bp.route('/training_status', methods=['GET'])
def get_training_status():
    """獲取訓練狀態的路由"""
    try:
        status = task_manager.get_status()
        return jsonify(status), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@stk_seeks_bp.route('/model_data/<model_timestamp_id>', methods=['GET'])
def get_model_data_route(model_timestamp_id: str):
    """獲取指定stkSeeks模型數據的路由"""
    try:
        if not model_timestamp_id:
            return jsonify({"error": "model_timestamp_id 是必填參數"}), 400

        model_data = JsonHandle.get_stk_model_data(model_timestamp_id)

        if model_data is None:
            return jsonify({"error": f"模型 ID '{model_timestamp_id}' 未找到"}), 404
        
        return jsonify(model_data), 200

    except Exception as e:
        current_app.logger.error(f"獲取模型數據時發生錯誤 ({model_timestamp_id}): {str(e)}")
        return jsonify({"error": "獲取模型數據時發生內部錯誤"}), 500

@stk_seeks_bp.route('/predict_stock', methods=['POST'])
def predict_stock_route():
    print("接收到預測請求")  # 追蹤打印
    try:
        data = request.get_json()
        print(f"請求數據: {data}")  # 追蹤打印

        tickers = data.get('tickers')
        model_id = data.get('model_id')
        date = data.get('date')

        if not tickers or not model_id:
            return jsonify({"error": "tickers 和 model_id 是必填參數"}), 400

        # 調用預測函數
        predictions = predict_stock(tickers, model_id, date)
        
        return jsonify(predictions), 200

    except Exception as e:
        print(f"處理請求時發生錯誤: {str(e)}")  # 追蹤打印
        return jsonify({"error": "處理請求時發生內部錯誤"}), 500

@stk_seeks_bp.route('/train_classify/<portfolio>', methods=['POST'])
def train_model_classify(portfolio: str):
    """開始分類模型訓練的路由"""
    try:
        # 從請求中獲取參數
        data = request.get_json()
        portfolio_name = portfolio
        target_day = data.get('target_day', 1)  # 分類模型默認預測1天
        top_percent = data.get('top_percent', 0.1)

        if not portfolio_name:
            return jsonify({"error": "portfolio_name 是必填參數"}), 400

        # 開始訓練任務
        success = task_manager.start_training(
            portfolio_name=portfolio_name,
            target_day=target_day,
            top_percent=top_percent,
            app_context=current_app.app_context(),
            is_classify=True  # 標記為分類任務
        )

        if not success:
            return jsonify({
                "error": "已有模型正在訓練中",
                "current_portfolio": task_manager.get_status()['current_portfolio']
            }), 409

        return jsonify({
            "message": "分類模型訓練已開始",
            "portfolio_name": portfolio_name,
            "target_day": target_day,
            "top_percent": top_percent,
            "model_type": "classify"
        }), 202

    except Exception as e:
        return jsonify({"error": str(e)}), 500
