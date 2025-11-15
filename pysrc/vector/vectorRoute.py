import os
import shutil
from flask import Blueprint, jsonify, current_app, request
from flask_cors import cross_origin
from .vectorService import MLModel
from pathlib import Path


# 創建藍圖
vector_bp = Blueprint('vector', __name__, url_prefix='/api/vector')

# 初始化 MLModel 實例
ml_model = MLModel(vector_db_name="vectorDB")

@vector_bp.route('/store_ml_models', methods=['POST', 'OPTIONS'])
@cross_origin()
def store_ml_models():
    """
    將 ML 模型資訊存入向量資料庫的路由
    """
    try:
        # 調用 store_ml_model_info 方法存儲模型資訊
        ml_model.store_ml_model_info()
        
        return jsonify({
            'status': 'success',
            'message': '模型資訊已成功存入向量資料庫'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'存儲模型資訊時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/query_ml_models', methods=['GET', 'OPTIONS'])
@cross_origin()
def query_ml_models():
    """查詢機器學習模型資訊
    
    查詢參數：
    - query: 查詢文本，例如 "金融業 XGBoost 模型" 或 "化學%"（使用 % 進行模糊查詢）
    - n_results: 返回結果數量（默認5）
    
    示例查詢：
    - 金融業相關的模型
    - 化學% （查詢所有化學相關產業的模型）
    - 2024年訓練的模型
    - 某個特定股票的模型
    """
    try:
        query = request.args.get('query', '')
        n_results = int(request.args.get('n_results', 5))
        
        # 檢查是否為模糊查詢
        use_where = "%" in query
        
        results = ml_model.query_data(
            query=query,
            collection_name="ml_models",
            n_results=n_results,
            use_where=use_where
        )
        
        return jsonify({
            'status': 'success',
            'query': query,
            'query_type': 'fuzzy' if use_where else 'semantic',
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'查詢模型資訊時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/query_xgb_reports', methods=['GET', 'OPTIONS'])
@cross_origin()
def query_xgb_reports():
    """查詢 XGBoost 模型評估報告
    
    查詢參數：
    - query: 查詢文本，例如 "準確率高的模型" 或 "化學%"（使用 % 進行模糊查詢）
    - n_results: 返回結果數量（默認5）
    
    示例查詢：
    - 某產業的評估報告
    - 化學% （查詢所有化學相關產業的報告）
    - 高準確率的模型報告
    - 特定股票的評估結果
    """
    try:
        query = request.args.get('query', '')
        n_results = int(request.args.get('n_results', 5))
        
        # 檢查是否為模糊查詢
        use_where = "%" in query
        
        results = ml_model.query_data(
            query=query,
            collection_name="xgb_reports",
            n_results=n_results,
            use_where=use_where
        )
        
        return jsonify({
            'status': 'success',
            'query': query,
            'query_type': 'fuzzy' if use_where else 'semantic',
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'查詢評估報告時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/query_trading_results', methods=['GET', 'OPTIONS'])
@cross_origin()
def query_trading_results():
    """查詢交易結果
    
    查詢參數：
    - query: 查詢文本，例如 "盈利交易" 或 "特定股票的交易"
    - n_results: 返回結果數量（默認5）
    
    示例查詢：
    - 盈利的交易記錄
    - 某股票的交易歷史
    - 某個時間段的交易
    """
    try:
        query = request.args.get('query', '')
        n_results = int(request.args.get('n_results', 5))
        
        results = ml_model.query_data(
            query=query,
            collection_name="trading_results",
            n_results=n_results
        )
        
        return jsonify({
            'status': 'success',
            'query': query,
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'查詢交易結果時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/query_stock_indicators', methods=['GET', 'OPTIONS'])
@cross_origin()
def query_stock_indicators():
    """查詢股票技術指標
    
    查詢參數：
    - query: 查詢文本，例如 "RSI 超買" 或 "MACD 死亡交叉"
    - n_results: 返回結果數量（默認5）
    
    示例查詢：
    - RSI 超買的股票
    - MACD 顯示買入信號
    - KD 指標交叉
    """
    try:
        query = request.args.get('query', '')
        n_results = int(request.args.get('n_results', 5))
        
        results = ml_model.query_data(
            query=query,
            collection_name="stock_indicators",
            n_results=n_results
        )
        
        return jsonify({
            'status': 'success',
            'query': query,
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'查詢技術指標時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/query_ohlcv_data', methods=['GET', 'OPTIONS'])
@cross_origin()
def query_ohlcv_data():
    """查詢 OHLCV 數據
    
    查詢參數：
    - query: 查詢文本，例如 "成交量暴增" 或 "價格突破新高"
    - n_results: 返回結果數量（默認5）
    
    示例查詢：
    - 成交量異常的股票
    - 價格創新高的記錄
    - 特定日期的交易數據
    """
    try:
        query = request.args.get('query', '')
        n_results = int(request.args.get('n_results', 5))
        
        results = ml_model.query_data(
            query=query,
            collection_name="ohlcv_data",
            n_results=n_results
        )
        
        return jsonify({
            'status': 'success',
            'query': query,
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'查詢OHLCV數據時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/store_xgb_reports', methods=['POST', 'OPTIONS'])
@cross_origin()
def store_xgb_reports():
    """將 XGB 回測報告存入向量資料庫的路由"""
    try:
        ml_model.store_xgb_reports()
        return jsonify({
            'status': 'success',
            'message': 'XGB 回測報告已成功存入向量資料庫'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'存儲報告時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/collections_info', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_collections_info():
    """獲取向量資料庫中所有集合的信息"""
    try:
        collections_info = {}
        
        # 獲取所有 collections
        all_collections = ml_model.client.list_collections()
        
        # 獲取每個 collection 的數據量
        for collection in all_collections:
            collection_name = collection.name
            collection_count = collection.count()
            collections_info[collection_name] = {
                "count": collection_count
            }
        
        return jsonify({
            'status': 'success',
            'collections': collections_info,
            'total_collections': len(collections_info)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'獲取資料庫信息時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/datasets_info', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_datasets_info():
    """獲取 mlModel 和 xgbReports 資料集的詳細信息"""
    try:
        datasets_info = {}
        
        # 獲取 mlModel 資料集信息
        ml_model_path = Path(ml_model.vector_db_path).parent / "mlModel"
        if ml_model_path.exists():
            ml_model_size = os.path.getsize(ml_model_path / "chroma.sqlite3")
            datasets_info["mlModel"] = {
                "path": str(ml_model_path),
                "database_size": f"{ml_model_size / (1024*1024):.2f} MB",
                "status": "available"
            }
        else:
            datasets_info["mlModel"] = {
                "status": "not found"
            }
            
        # 獲取 xgbReports 資料集信息
        xgb_reports_path = Path(ml_model.vector_db_path).parent / "xgbReports"
        if xgb_reports_path.exists():
            xgb_reports_size = os.path.getsize(xgb_reports_path / "chroma.sqlite3")
            datasets_info["xgbReports"] = {
                "path": str(xgb_reports_path),
                "database_size": f"{xgb_reports_size / (1024*1024):.2f} MB",
                "status": "available"
            }
        else:
            datasets_info["xgbReports"] = {
                "status": "not found"
            }
        
        return jsonify({
            'status': 'success',
            'datasets': datasets_info
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'獲取資料集信息時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/collections_metadata', methods=['GET', 'OPTIONS'])
@cross_origin()
def get_collections_metadata():
    """獲取所有資料集的描述信息"""
    try:
        collections_info = {}
        
        # 獲取所有 collections
        all_collections = ml_model.client.list_collections()
        
        # 獲取每個 collection 的 metadata
        for collection in all_collections:
            collection_name = collection.name
            metadata = collection.metadata or {}  # 如果 metadata 為 None，使用空字典
            
            try:
                count = collection.count()
            except Exception as e:
                print(f"獲取 {collection_name} 數量時發生錯誤: {str(e)}")
                count = 0
            
            collections_info[collection_name] = {
                "name_zh": metadata.get("name_zh", "未命名"),
                "name_en": metadata.get("name_en", "Unnamed"),
                "description": metadata.get("description", "無描述"),
                "count": count
            }
        
        if not collections_info:
            return jsonify({
                'status': 'warning',
                'message': '沒有找到任何資料集',
                'collections': {}
            }), 200
        
        return jsonify({
            'status': 'success',
            'collections': collections_info,
            'total_collections': len(collections_info)
        }), 200
        
    except Exception as e:
        print(f"獲取資料集信息時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'獲取資料集信息時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/clear_all_data', methods=['POST', 'OPTIONS'])
@cross_origin()
def clear_all_data():
    """清空向量資料庫中的所有數據"""
    try:
        # 獲取所有 collections
        all_collections = ml_model.client.list_collections()
        
        cleared_collections = []
        for collection in all_collections:
            try:
                # 清空該 collection 的所有數據
                collection.delete(where=None)
                cleared_collections.append(collection.name)
            except Exception as e:
                print(f"清空 collection {collection.name} 時發生錯誤: {str(e)}")
                # 嘗試逐個刪除
                try:
                    all_ids = [item['id'] for item in collection.get()['ids']]
                    if all_ids:
                        collection.delete(ids=all_ids)
                        cleared_collections.append(collection.name)
                except Exception as e2:
                    print(f"逐個刪除 {collection.name} 時發生錯誤: {str(e2)}")
        
        return jsonify({
            'status': 'success',
            'message': '已清空所有數據',
            'cleared_collections': cleared_collections
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'清空數據時發生錯誤: {str(e)}'
        }), 500

@vector_bp.route('/delete_database', methods=['POST', 'OPTIONS'])
@cross_origin()
def delete_database():
    """完全刪除向量資料庫（包括檔案）"""
    try:
        # 1. 先清空所有數據
        try:
            all_collections = ml_model.client.list_collections()
            for collection in all_collections:
                try:
                    collection.delete(where=None)
                except Exception as e:
                    print(f"清空 collection {collection.name} 時發生錯誤: {str(e)}")
        except Exception as e:
            print(f"清空數據時發生錯誤: {str(e)}")

        # 2. 關閉 ChromaDB 客戶端連接
        try:
            ml_model.client._client.close()
        except Exception as e:
            print(f"關閉客戶端連接時發生錯誤: {str(e)}")

        # 3. 刪除資料庫目錄
        db_path = ml_model.vector_db_path
        if os.path.exists(db_path):
            try:
                shutil.rmtree(db_path)
                message = "已完全刪除向量資料庫"
            except Exception as e:
                message = f"數據已清空，但刪除目錄失敗: {str(e)}"
        else:
            message = "資料庫目錄不存在"

        return jsonify({
            'status': 'success',
            'message': message,
            'database_path': str(db_path)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'刪除資料庫時發生錯誤: {str(e)}'
        }), 500

