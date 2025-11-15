from typing import Union, List, Optional, Dict, Any
from datetime import datetime
from ai.aiAnalysis_service import AiAnalysysService
from .dataHandle import JsonHandle, ModelLoader
import xgboost as xgb

# 假設模型文件位於 pysrc/stkSeeks/models/ 目錄下
model_loader = ModelLoader(model_directory='pysrc/stkSeeks/models/')

def get_model_class_from_data(model_data):
    model_mapping = {
        "20250507_222714": ModelA,
        "20250507_222715": ModelB,
    }
    model_id = model_data.get("model_id")
    return model_mapping.get(model_id, DefaultModelClass)  # 返回默認模型類

def predict_stock(tickers: Union[str, List[str]], model_id: str, date: Optional[datetime] = None) -> Dict[str, Any]:
    """
    根據預測模型對單一股票或股票清單進行預測
    
    Args:
        tickers: 股票代碼或股票代碼列表
        model_id: 模型 ID (例如 '20250507_213827')
        date: 指定日期，若為 None 則使用最新資料
        
    Returns:
        Dict[str, Any]: 包含預測結果的字典
    """
    results = {}
    
    # 確保 tickers 是列表
    if isinstance(tickers, str):
        tickers = [tickers]
    
    for ticker in tickers:
        try:
            print(f"處理股票: {ticker}")  # 追蹤打印
            
            # 獲取股票分析數據
            if date:
                print(f"獲取 {ticker} 的分析數據，日期: {date}")  # 追蹤打印
                analysis_data = AiAnalysysService.get_stock_analysis_by_date_range(ticker, date, date)
            else:
                print(f"獲取 {ticker} 的最新分析數據")  # 追蹤打印
                analysis_data = AiAnalysysService.get_latest_stock_analysis(ticker)
            
            if not analysis_data:
                results[ticker] = {"error": "未找到股票數據"}
                print(f"未找到 {ticker} 的股票數據")  # 追蹤打印
                continue
            
            # 加載模型
            # model_path = f'pysrc/stkSeeks/models/model_{model_id}.json'
            model_path = '/Users/Daniel/Documents/GitHub/VsProject/myStock/pysrc/stkSeeks/models/model_20250507_222714.json'
            model = xgb.XGBClassifier()
            model.load_model(model_path)  # 加載模型
            
            # 進行預測
            print(f"對 {ticker} 進行預測")  # 追蹤打印
            prediction = model.predict(analysis_data)  # 根據實際情況調整
            
            results[ticker] = {
                "prediction": prediction.tolist(),  # 將預測結果轉換為列表
                "analysis_data": analysis_data
            }
        
        except Exception as e:
            results[ticker] = {"error": str(e)}
            print(f"處理 {ticker} 時發生錯誤: {str(e)}")  # 追蹤打印
    
    return results
