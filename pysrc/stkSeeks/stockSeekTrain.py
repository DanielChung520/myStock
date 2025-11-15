import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from datetime import datetime, timedelta
import xgboost as xgb
from sklearn.metrics import classification_report, confusion_matrix
from utils.logger_config import setup_loggers, get_training_logger
import uuid
from .dataPrepare import prepare_data
import os
import json

# 設置日誌記錄器
general_logger, _ = setup_loggers()

class StockSeekTrain:
    def __init__(self, portfolio_name):
        self.portfolio_name = portfolio_name
        self.task_id = str(uuid.uuid4())[:8]
        self.training_logger = get_training_logger(self.task_id)
        general_logger.info(f"初始化 StockSeekTrain，portfolio_name: {portfolio_name}, task_id: {self.task_id}")

    def train_model(self, X_train, X_test, y_train, y_test, feature_names, ticker_test=None):
        try:
            general_logger.info("開始訓練模型")
            self.training_logger.info("訓練隔天跌幅預測模型")
            
            # 確保X_train和X_test是DataFrame
            if not isinstance(X_train, pd.DataFrame):
                X_train = pd.DataFrame(X_train, columns=feature_names)
            if not isinstance(X_test, pd.DataFrame):
                X_test = pd.DataFrame(X_test, columns=feature_names)
            
            # 保存ticker列
            train_tickers = X_train['ticker'] if 'ticker' in X_train.columns else None
            test_tickers = X_test['ticker'] if 'ticker' in X_test.columns else None
            
            # 移除ticker列用於訓練
            X_train_features = X_train.drop('ticker', axis=1) if 'ticker' in X_train.columns else X_train
            X_test_features = X_test.drop('ticker', axis=1) if 'ticker' in X_test.columns else X_test
            
            # 設置模型參數
            params = {
                'objective': 'reg:squarederror',  # 改為回歸問題
                'max_depth': 6,
                'learning_rate': 0.001,
                'n_estimators': 10000,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42,
                'eval_metric': ['rmse', 'mae'],
                'early_stopping_rounds': 50
            }
            
            self.training_logger.info(f"模型參數: {params}")
            
            # 創建並訓練模型
            model = xgb.XGBRegressor(**params)
            eval_set = [(X_train_features, y_train), (X_test_features, y_test)]
            
            # 訓練模型並顯示進度
            model.fit(
                X_train_features, y_train,
                eval_set=eval_set,
                verbose=True  # 啟用訓練過程顯示
            )
            
            # 預測並評估
            y_pred = model.predict(X_test_features)
            
            # 計算整體評估指標
            mse = np.mean((y_test - y_pred) ** 2)
            rmse = np.sqrt(mse)
            mae = np.mean(np.abs(y_test - y_pred))
            r2 = model.score(X_test_features, y_test)
            
            # 生成整體評估報告
            final_report = (
                f"\n隔天跌幅預測模型評估報告\n" + "="*50 + "\n" +
                f"整體評估指標：\n" +
                f"均方誤差 (MSE): {mse:.6f}\n" +
                f"均方根誤差 (RMSE): {rmse:.6f}\n" +
                f"平均絕對誤差 (MAE): {mae:.6f}\n" +
                f"決定係數 (R²): {r2:.6f}\n\n" +
                "整體預測結果統計：\n" +
                f"平均預測跌幅: {np.mean(y_pred):.4f}\n" +
                f"最大預測跌幅: {np.max(y_pred):.4f}\n" +
                f"最小預測跌幅: {np.min(y_pred):.4f}\n" +
                f"預測跌幅標準差: {np.std(y_pred):.4f}\n\n" +
                "整體實際跌幅統計：\n" +
                f"平均實際跌幅: {np.mean(y_test):.4f}\n" +
                f"最大實際跌幅: {np.max(y_test):.4f}\n" +
                f"最小實際跌幅: {np.min(y_test):.4f}\n" +
                f"實際跌幅標準差: {np.std(y_test):.4f}\n\n" +
                "特徵重要性:\n" + str(pd.DataFrame({
                    'feature': feature_names,
                    'importance': model.feature_importances_
                }).sort_values('importance', ascending=False)) + "\n\n"
            )
            
            # 按股票分組進行評估
            stock_metrics = []
            
            if ticker_test is not None:
                # 獲取唯一的股票代碼
                unique_tickers = pd.Series(ticker_test).unique()
                self.training_logger.info(f"開始進行個股評估，共有 {len(unique_tickers)} 支股票")
                
                # 按股票分組計算評估指標
                for ticker in unique_tickers:
                    ticker_mask = ticker_test == ticker
                    if np.sum(ticker_mask) > 0:  # 確保有該股票的數據
                        ticker_y_test = y_test[ticker_mask]
                        ticker_y_pred = y_pred[ticker_mask]
                        
                        # 計算該股票的評估指標
                        ticker_mse = np.mean((ticker_y_test - ticker_y_pred) ** 2)
                        ticker_rmse = np.sqrt(ticker_mse)
                        ticker_mae = np.mean(np.abs(ticker_y_test - ticker_y_pred))
                        ticker_r2 = 1 - (np.sum((ticker_y_test - ticker_y_pred) ** 2) / 
                                       np.sum((ticker_y_test - np.mean(ticker_y_test)) ** 2))
                        
                        stock_metrics.append({
                            '股票代碼': ticker,
                            'MSE': ticker_mse,
                            'RMSE': ticker_rmse,
                            'MAE': ticker_mae,
                            'R²': ticker_r2,
                            '樣本數': np.sum(ticker_mask)
                        })
                
                if stock_metrics:  # 確保有評估結果
                    # 創建評估表格
                    metrics_df = pd.DataFrame(stock_metrics)
                    
                    # 按R²排序
                    metrics_df = metrics_df.sort_values('R²', ascending=False)
                    
                    # 分類優良股票
                    r2_good = metrics_df[metrics_df['R²'] > 0.7]['股票代碼'].tolist()
                    mae_good = metrics_df[metrics_df['MAE'] < 0.3]['股票代碼'].tolist()
                    rmse_good = metrics_df[metrics_df['RMSE'] < 0.5]['股票代碼'].tolist()

                    # 綜合評分：R² 50%，MAE 25%，RMSE 25%（MAE、RMSE分數越低越好，需反向標準化）
                    # 先將MAE、RMSE標準化到0~1區間，然後用(1-標準化值)作為分數
                    mae_min, mae_max = metrics_df['MAE'].min(), metrics_df['MAE'].max()
                    rmse_min, rmse_max = metrics_df['RMSE'].min(), metrics_df['RMSE'].max()
                    metrics_df['MAE_score'] = 1 - (metrics_df['MAE'] - mae_min) / (mae_max - mae_min + 1e-8)
                    metrics_df['RMSE_score'] = 1 - (metrics_df['RMSE'] - rmse_min) / (rmse_max - rmse_min + 1e-8)
                    # 綜合分數
                    metrics_df['綜合分數'] = (
                        metrics_df['R²'] * 0.5 +
                        metrics_df['MAE_score'] * 0.25 +
                        metrics_df['RMSE_score'] * 0.25
                    )
                    metrics_df['綜合分數'] = metrics_df['綜合分數'].round(6)
                    # 按綜合分數排序
                    metrics_df_sorted = metrics_df.sort_values('綜合分數', ascending=False)
                    # 格式化表格
                    formatted_metrics = metrics_df.to_string(
                        index=False,
                        float_format=lambda x: f'{x:.6f}',
                        justify='left'
                    )
                    formatted_composite = metrics_df_sorted[['股票代碼','R²','MAE','RMSE','綜合分數']].to_string(
                        index=False,
                        float_format=lambda x: f'{x:.6f}',
                        justify='left'
                    )
                    # 添加表格到報告
                    final_report += (
                        "個股評估報告\n" + "="*50 + "\n" +
                        formatted_metrics + "\n\n" +
                        "優良股票分類：\n" + "-"*30 + "\n" +
                        f"R² > 0.7 的股票：{', '.join(r2_good)}\n" +
                        f"MAE < 0.3 的股票：{', '.join(mae_good)}\n" +
                        f"RMSE < 0.5 的股票：{', '.join(rmse_good)}\n\n" +
                        "綜合評分排行（R² 50%、MAE 25%、RMSE 25%）：\n" + "-"*30 + "\n" +
                        formatted_composite + "\n\n"
                    )
                    # === 新增：輸出綜合分數大於0.8的股票到 portfolio.json ===
                    # 取得綜合分數大於0.8的股票
                    high_score_df = metrics_df_sorted[metrics_df_sorted['綜合分數'] >= 0.8]
                    if not high_score_df.empty:
                        # 產業名稱
                        industry = self.portfolio_name
                        # 輸出到 portfolio.json
                        output_dir = os.path.join(os.path.dirname(__file__), 'reports')
                        os.makedirs(output_dir, exist_ok=True)
                        portfolio_path = os.path.join(output_dir, 'portfolio.json')
                        # 若檔案已存在，則讀取並更新
                        if os.path.exists(portfolio_path):
                            with open(portfolio_path, 'r', encoding='utf-8') as f:
                                portfolio_dict = json.load(f)
                        else:
                            portfolio_dict = {}
                        # 更新或新增該產業的股票清單
                        portfolio_dict[industry] = {
                            row['股票代碼']: {
                                "R2": round(row['R²'], 6),
                                "MAE": round(row['MAE'], 6),
                                "RMSE": round(row['RMSE'], 6),
                                "score": round(row['綜合分數'], 6)
                            }
                            for _, row in high_score_df.iterrows()
                        }
                        # 寫入檔案
                        with open(portfolio_path, 'w', encoding='utf-8') as f:
                            json.dump(portfolio_dict, f, ensure_ascii=False, indent=2)
                else:
                    final_report += "警告：沒有生成任何個股評估結果\n\n"
            else:
                final_report += "警告：測試數據中沒有股票代碼信息\n\n"
            
            self.training_logger.info(final_report)
            general_logger.info("模型訓練完成")
            
            return [model], final_report
            
        except Exception as e:
            general_logger.error(f"模型訓練過程中發生錯誤: {str(e)}")
            raise

    def save_model(self, models, model_path):
        try:
            general_logger.info(f"開始保存模型到: {model_path}")
            
            # 確保目錄存在
            model_dir = os.path.dirname(model_path)
            os.makedirs(model_dir, exist_ok=True)
            
            # 保存模型
            models[0].save_model(model_path)
            general_logger.info(f"模型已保存到: {model_path}")
            
        except Exception as e:
            general_logger.error(f"保存模型時發生錯誤: {str(e)}")
            raise

def train_and_backtest(portfolio_name: str, target_day: int = 1, top_percent: float = 0.1):
    try:
        general_logger.info(f"開始訓練和回測流程 - 投資組合: {portfolio_name}")
        
        # 生成時間戳
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        
        # 創建訓練器實例
        trainer = StockSeekTrain(portfolio_name)
        
        # 準備數據
        general_logger.info("準備訓練和測試數據...")
        X_train, X_test, y_train, y_test, feature_names, timestamp, file_basename, ticker_test = prepare_data(
            portfolio_name,
            target_day=target_day,
            top_percent=top_percent,
            timestamp=timestamp
        )
        
        # 訓練模型
        general_logger.info("開始訓練模型...")
        models, report_content = trainer.train_model(X_train, X_test, y_train, y_test, feature_names, ticker_test)
        
        # 保存模型
        model_dir = os.path.join(os.path.dirname(__file__), 'models')
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, f'{file_basename}.json')
        trainer.save_model(models, model_path)
        
        # 保存評估報告
        report_dir = os.path.join(os.path.dirname(__file__), 'reports')
        os.makedirs(report_dir, exist_ok=True)
        report_path = os.path.join(report_dir, f'{file_basename}.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        general_logger.info("訓練和回測流程完成")
        return {
            'status': 'success',
            'model_path': model_path,
            'report_path': report_path,
            'training_time': timestamp
        }
        
    except Exception as e:
        general_logger.error(f"訓練和回測過程中發生錯誤: {str(e)}")
        return {
            'status': 'error',
            'error_message': str(e)
        }
