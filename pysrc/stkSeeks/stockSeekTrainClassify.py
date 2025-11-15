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
from .dataPrepareClasify import prepare_data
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
            self.training_logger.info("訓練隔天跌幅預測模型（二元分類）")
            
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
                'objective': 'binary:logistic',  # 改為二元分類
                'max_depth': 6,
                'learning_rate': 0.001,
                'n_estimators': 10000,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42,
                'eval_metric': ['auc', 'logloss'],  # 分類評估指標
                'early_stopping_rounds': 50
            }
            
            self.training_logger.info(f"模型參數: {params}")
            
            # 創建並訓練模型
            model = xgb.XGBClassifier(**params)
            eval_set = [(X_train_features, y_train), (X_test_features, y_test)]
            
            # 訓練模型並顯示進度
            model.fit(
                X_train_features, y_train,
                eval_set=eval_set,
                verbose=True  # 啟用訓練過程顯示
            )
            
            # 預測並評估
            y_pred = model.predict(X_test_features)
            y_pred_proba = model.predict_proba(X_test_features)[:, 1]
            
            # 計算整體評估指標
            report = classification_report(y_test, y_pred, output_dict=True)
            conf_matrix = confusion_matrix(y_test, y_pred)
            
            # 計算綜合評分
            # 1. 準確率 (30%)
            accuracy_score = report['accuracy'] * 0.3
            
            # 2. F1分數 (30%)
            f1_score = report['1']['f1-score'] * 0.3
            
            # 3. 精確率 (20%)
            precision_score = report['1']['precision'] * 0.2
            
            # 4. 召回率 (20%)
            recall_score = report['1']['recall'] * 0.2
            
            # 計算總分
            total_score = accuracy_score + f1_score + precision_score + recall_score
            
            # 生成整體評估報告
            final_report = (
                f"\n隔天跌幅預測模型評估報告（二元分類）\n" + "="*50 + "\n" +
                f"分類報告：\n{classification_report(y_test, y_pred)}\n\n" +
                f"混淆矩陣：\n{conf_matrix}\n\n" +
                "預測概率統計：\n" +
                f"平均預測概率: {np.mean(y_pred_proba):.4f}\n" +
                f"最大預測概率: {np.max(y_pred_proba):.4f}\n" +
                f"最小預測概率: {np.min(y_pred_proba):.4f}\n" +
                f"預測概率標準差: {np.std(y_pred_proba):.4f}\n\n" +
                "模型綜合評分：\n" + "-"*30 + "\n" +
                f"準確率得分 (30%): {accuracy_score:.4f}\n" +
                f"F1分數得分 (30%): {f1_score:.4f}\n" +
                f"精確率得分 (20%): {precision_score:.4f}\n" +
                f"召回率得分 (20%): {recall_score:.4f}\n" +
                f"總分: {total_score:.4f}\n\n" +
                "評分說明：\n" +
                "1. 準確率 (30%): 整體預測準確程度\n" +
                "2. F1分數 (30%): 精確率和召回率的調和平均\n" +
                "3. 精確率 (20%): 預測為正例中真實正例的比例\n" +
                "4. 召回率 (20%): 真實正例中被正確預測的比例\n\n" +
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
                        ticker_y_pred_proba = y_pred_proba[ticker_mask]
                        
                        # 計算該股票的評估指標
                        ticker_report = classification_report(ticker_y_test, ticker_y_pred, output_dict=True)
                        ticker_conf_matrix = confusion_matrix(ticker_y_test, ticker_y_pred)
                        
                        stock_metrics.append({
                            '股票代碼': ticker,
                            '準確率': ticker_report['accuracy'],
                            '精確率': ticker_report['1']['precision'],
                            '召回率': ticker_report['1']['recall'],
                            'F1分數': ticker_report['1']['f1-score'],
                            '樣本數': np.sum(ticker_mask)
                        })
                
                if stock_metrics:  # 確保有評估結果
                    # 創建評估表格
                    metrics_df = pd.DataFrame(stock_metrics)
                    
                    # 計算個股綜合評分
                    metrics_df['綜合評分'] = (
                        metrics_df['準確率'] * 0.3 +
                        metrics_df['F1分數'] * 0.3 +
                        metrics_df['精確率'] * 0.2 +
                        metrics_df['召回率'] * 0.2
                    )
                    
                    # 按綜合評分排序
                    metrics_df = metrics_df.sort_values('綜合評分', ascending=False)
                    
                    # 分類優良股票
                    score_good = metrics_df[metrics_df['綜合評分'] > 0.7]['股票代碼'].tolist()
                    f1_good = metrics_df[metrics_df['F1分數'] > 0.7]['股票代碼'].tolist()
                    accuracy_good = metrics_df[metrics_df['準確率'] > 0.8]['股票代碼'].tolist()
                    precision_good = metrics_df[metrics_df['精確率'] > 0.8]['股票代碼'].tolist()

                    # 格式化表格
                    formatted_metrics = metrics_df.to_string(
                        index=False,
                        float_format=lambda x: f'{x:.6f}',
                        justify='left'
                    )
                    
                    # 添加表格到報告
                    final_report += (
                        "個股評估報告\n" + "="*50 + "\n" +
                        formatted_metrics + "\n\n" +
                        "優良股票分類：\n" + "-"*30 + "\n" +
                        f"綜合評分 > 0.7 的股票：{', '.join(score_good)}\n" +
                        f"F1分數 > 0.7 的股票：{', '.join(f1_good)}\n" +
                        f"準確率 > 0.8 的股票：{', '.join(accuracy_good)}\n" +
                        f"精確率 > 0.8 的股票：{', '.join(precision_good)}\n\n"
                    )
                    
                    # 輸出綜合評分大於0.8的股票到 portfolio-classify.json
                    high_score_df = metrics_df[metrics_df['綜合評分'] >= 0.8]
                    if not high_score_df.empty:
                        # 產業名稱
                        industry = self.portfolio_name
                        # 輸出到 portfolio-classify.json
                        output_dir = os.path.join(os.path.dirname(__file__), 'reports')
                        os.makedirs(output_dir, exist_ok=True)
                        portfolio_path = os.path.join(output_dir, 'portfolio-classify.json')
                        # 若檔案已存在，則讀取並更新
                        if os.path.exists(portfolio_path):
                            with open(portfolio_path, 'r', encoding='utf-8') as f:
                                portfolio_dict = json.load(f)
                        else:
                            portfolio_dict = {}
                        # 更新或新增該產業的股票清單
                        portfolio_dict[industry] = {
                            row['股票代碼']: {
                                "F1": round(row['F1分數'], 6),
                                "準確率": round(row['準確率'], 6),
                                "精確率": round(row['精確率'], 6),
                                "召回率": round(row['召回率'], 6),
                                "綜合評分": round(row['綜合評分'], 6)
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
        model_path = os.path.join(model_dir, f'{file_basename}_classify.json')
        trainer.save_model(models, model_path)
        
        # 保存評估報告
        report_dir = os.path.join(os.path.dirname(__file__), 'reports')
        os.makedirs(report_dir, exist_ok=True)
        report_path = os.path.join(report_dir, f'{file_basename}_classify.txt')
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
