import os
import pandas as pd
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
from ai.aiAnalysis_service import AiAnalysysService
from ai.models.ai_analysis import StockAnalysis, StockAnalysisNorm
from stkSeeks.dataHandle import JsonHandle
from ai.stk_service import StockListService
import numpy as np
from finrl.dataSerice import JsonConfigService
from flask_sqlalchemy import SQLAlchemy
from extensions import db

class DataNormalState:
    def __init__(self, portfolio_name: str, portfolio_path: str = None, days: int = 100):
        """初始化類
        
        Args:
            portfolio_name: 投資組合名稱
            portfolio_path: 投資組合配置文件的路徑，默認為 "pysrc/data/portfolio.json"
            days: 抓取數據的天數，默認為 100
        """
        self.portfolio_name = portfolio_name
        
        # 設置默認路徑
        if portfolio_path is None:
            # 獲取當前文件的目錄
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # 構建默認的 portfolio.json 路徑
            self.portfolio_path = os.path.join(current_dir, "..", "data", "portfolio.json")
        else:
            self.portfolio_path = portfolio_path

        # 修改：設置基礎數據目錄
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.base_dir = os.path.join(current_dir, "data", "base")
        
        # 確保基礎數據目錄存在
        os.makedirs(self.base_dir, exist_ok=True)

        self.days = JsonHandle.get_training_days()
        self.scaler = StandardScaler()

    def load_portfolio(self) -> list[str]:
        """加載投資組合中的股票代碼
        
        Returns:
            List[str]: 股票代碼列表
        """
        try:
            # 直接從 JsonConfigService 取得股票清單
            stock_list = JsonConfigService.get_portfolio(self.portfolio_name)
            # 只返回 symbol 列表
            return [stock['symbol'] for stock in stock_list]
        except Exception as e:
            raise ValueError(f"加載投資組合文件失敗: {str(e)}")

    def fetch_raw_data(self, ticker: str) -> pd.DataFrame:
        """從 aiAnalysis_service 中抓取原始數據，並動態提取所有技術指標"""
        ticker_str = str(ticker)
        analysis_data = AiAnalysysService.get_stock_analysis(ticker=ticker_str, days=self.days)
        if not analysis_data:
            return pd.DataFrame()
        data = []
        for analysis in analysis_data:
            row = {
                'date': analysis.date,
                'ticker': ticker_str,
                'open': float(analysis.open),
                'high': float(analysis.high),
                'low': float(analysis.low),
                'close': float(analysis.close),
                'volume': float(analysis.volume),
            }
            for column in StockAnalysis.__table__.columns:
                if column.name not in ['id', 'ticker', 'date', 'created_at', 'updated_at']:
                    value = getattr(analysis, column.name)
                    if value is not None:
                        row[column.name] = float(value) if isinstance(value, (int, float)) else value
            data.append(row)
        df = pd.DataFrame(data)
        # 依日期升冪排序
        if not df.empty:
            df = df.sort_values('date').reset_index(drop=True)
        return df

    def normalize_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """對技術指標和 OHLCV 進行標準化，同時保留原始 OHLCV 數據"""
        # 1. 先處理 OHLCV 數據的標準化
        ohlcv_cols = ['open', 'high', 'low', 'close', 'volume']
        
        # 創建 OHLCV 標準化數據
        ohlcv_data = df[ohlcv_cols].copy()
        ohlcv_data = ohlcv_data.replace([np.inf, -np.inf], np.nan).fillna(0)
        
        # 對 OHLCV 進行標準化
        ohlcv_scaled = self.scaler.fit_transform(ohlcv_data)
        ohlcv_scaled_df = pd.DataFrame(
            ohlcv_scaled, 
            columns=[f"{col}_norm" for col in ohlcv_cols],
            index=df.index
        )
        
        # 2. 處理其他技術指標
        feature_cols = [col for col in df.columns if col not in ohlcv_cols + ['date', 'ticker']]
        feature_cols = [col for col in feature_cols if col in df.columns]
        
        if feature_cols:
            feature_data = df[feature_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
            scaled_features = self.scaler.fit_transform(feature_data)
            tech_scaled_df = pd.DataFrame(
                scaled_features, 
                columns=[f"{col}_norm" for col in feature_cols],
                index=df.index
            )
        else:
            tech_scaled_df = pd.DataFrame(index=df.index)
        
        # 3. 合併所有數據
        # 原始數據 + OHLCV標準化 + 技術指標標準化
        result = pd.concat([
            df[['date', 'ticker'] + ohlcv_cols],  # 原始數據
            ohlcv_scaled_df,                      # OHLCV標準化
            tech_scaled_df                        # 技術指標標準化
        ], axis=1)
        
        # 確保按日期排序
        if not result.empty:
            result = result.sort_values('date').reset_index(drop=True)
        
        return result

    def design_state(self, df: pd.DataFrame) -> pd.DataFrame:
        """設計狀態向量，包含 ohlcv 原始數據與標準化特徵"""
        ohlcv_cols = ['open', 'high', 'low', 'close', 'volume']
        # 狀態欄位 = ohlcv + 所有 _norm 結尾的欄位
        norm_cols = [col for col in df.columns if col.endswith('_norm')]
        state_columns = ohlcv_cols + norm_cols
        result = df[['date', 'ticker'] + state_columns]
        
        # 依日期升冪排序
        if not result.empty:
            result = result.sort_values('date').reset_index(drop=True)
        return result

    def save_data(self, df: pd.DataFrame):
        """保存處理後的數據
        
        Args:
            df: 處理後的數據
        """
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        file_name = f"{self.portfolio_name}_{timestamp}.csv"
        file_path = os.path.join(self.base_dir, file_name)
        
        # 保存數據
        df.to_csv(file_path, index=False)
        print(f"基礎數據已保存到: {file_path}")
        
        # 返回保存的文件路徑，方便其他地方使用
        return file_path

    def load_base_data(self, file_name: str = None) -> pd.DataFrame:
        """讀取基礎數據文件
        
        Args:
            file_name: 指定的文件名，如果為 None，則讀取最新的文件
            
        Returns:
            pd.DataFrame: 讀取的數據
        """
        try:
            if file_name is None:
                # 獲取目錄中最新的文件
                files = [f for f in os.listdir(self.base_dir) 
                        if f.startswith(f"{self.portfolio_name}_") and f.endswith('.csv')]
                if not files:
                    raise FileNotFoundError(f"未找到 {self.portfolio_name} 的基礎數據文件")
                
                # 按文件名排序（因為包含時間戳）
                files.sort(reverse=True)
                file_name = files[0]
            
            file_path = os.path.join(self.base_dir, file_name)
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
                
            # 讀取數據
            df = pd.read_csv(file_path)
            print(f"已讀取基礎數據文件: {file_path}")
            return df
            
        except Exception as e:
            print(f"讀取基礎數據文件時發生錯誤: {str(e)}")
            return pd.DataFrame()

    def process(self):
        """執行標準化與狀態設計流程"""
        try:
            tickers = self.load_portfolio()
            all_data = []
            for ticker in tickers:
                raw_data = self.fetch_raw_data(ticker)
                if raw_data.empty:
                    print(f"未找到 {ticker} 的數據，跳過處理")
                    continue
                normalized_data = self.group_and_normalize(raw_data)  # 使用新的分組標準化方法
                state_data = self.design_state(normalized_data)
                all_data.append(state_data)
            if all_data:
                final_data = pd.concat(all_data, ignore_index=True)
                # 依日期升冪排序
                final_data = final_data.sort_values('date').reset_index(drop=True)
                self.save_data(final_data)
                return final_data
            else:
                print("未找到任何股票的數據")
                return pd.DataFrame()
        except Exception as e:
            print(f"處理過程中發生錯誤: {str(e)}")
            raise

    def group_and_normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        """根據不同指標分組進行標準化並寫入資料庫"""
        try:
            # 基本 OHLCV 欄位
            ohlcv_cols = ['open', 'high', 'low', 'close', 'volume']
            
            # 價格標準化欄位（包含 OHLC）
            price_cols = ['open', 'high', 'low', 'close', 
                         'ma1', 'ma2', 'ma3', 'ma4', 'ma5', 'ma6', 'ma7', 'ma8', 'ma9', 'ma10',
                         'rsi', 'j', 'd', 'k', 'di_plus', 'di_minus', 'bb_lower', 'bb_upper', 'bb_middle',
                         'cci', 'last_high1', 'last_high2', 'last_low1', 'last_low2']
            
            volume_cols = ['volume', 'mv1', 'mv2', 'mv3', 'mv4', 'mv5', 'volume_force', 'volume_force_ma', 'obv']
            
            category_cols = ['kd_cross', 'd3_pattern', 'td_pattern', 'vp_pattern', 'macd_cross']
            
            ratio_cols = ['ma1_slope', 'ma2_slope', 'ma3_slope', 'ma4_slope', 'ma5_slope', 'ma6_slope', 'ma7_slope', 'ma8_slope', 'ma9_slope', 'ma10_slope',
                          'mv1_slope', 'mv2_slope', 'mv3_slope', 'mv4_slope', 'mv5_slope', 'atr', 'atr_change', 'bb_width', 'hl_ratio', 'gap_percent', 'trend_strength', 'ma_divergence']
            
            tech_cols = ['volume_concentration', 'momentum', 'gap', 'roc', 'ppo', 'williams_r', 'adx', 'rsi_5', 'rsi_14', 'k', 'd', 'j', 'macd', 'macd_signal', 'macd_hist']
            
            # 確保所有列都存在於 DataFrame 中
            price_cols = [col for col in price_cols if col in df.columns]
            volume_cols = [col for col in volume_cols if col in df.columns]
            category_cols = [col for col in category_cols if col in df.columns]
            ratio_cols = [col for col in ratio_cols if col in df.columns]
            tech_cols = [col for col in tech_cols if col in df.columns]
            
            # 標準化價格指標（包含 OHLC）
            if price_cols:
                price_data = df[price_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
                price_scaled = self.scaler.fit_transform(price_data)
                price_scaled_df = pd.DataFrame(price_scaled, columns=[f"{col}_norm" for col in price_cols], index=df.index)
            else:
                price_scaled_df = pd.DataFrame(index=df.index)
            
            # 標準化成交量指標
            if volume_cols:
                volume_data = df[volume_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
                volume_scaled = self.scaler.fit_transform(volume_data)
                volume_scaled_df = pd.DataFrame(volume_scaled, columns=[f"{col}_norm" for col in volume_cols], index=df.index)
            else:
                volume_scaled_df = pd.DataFrame(index=df.index)
            
            # 標準化比例指標
            if ratio_cols:
                ratio_data = df[ratio_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
                ratio_scaled = self.scaler.fit_transform(ratio_data)
                ratio_scaled_df = pd.DataFrame(ratio_scaled, columns=[f"{col}_norm" for col in ratio_cols], index=df.index)
            else:
                ratio_scaled_df = pd.DataFrame(index=df.index)
            
            # 標準化技術指標
            if tech_cols:
                tech_data = df[tech_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
                tech_scaled = self.scaler.fit_transform(tech_data)
                tech_scaled_df = pd.DataFrame(tech_scaled, columns=[f"{col}_norm" for col in tech_cols], index=df.index)
            else:
                tech_scaled_df = pd.DataFrame(index=df.index)
            
            # 類別數據不進行標準化，保留原始值
            if category_cols:
                category_data = df[category_cols].copy()
            else:
                category_data = pd.DataFrame(index=df.index)
            
            # 合併所有數據
            result = pd.concat([
                df[['date', 'ticker'] + ohlcv_cols],  # 原始 OHLCV 數據
                price_scaled_df,         # 價格標準化（包含 OHLC 標準化）
                volume_scaled_df,        # 成交量標準化
                ratio_scaled_df,         # 比例標準化
                tech_scaled_df,          # 技術指標標準化
                category_data            # 類別數據
            ], axis=1)
            
            # 確保按日期排序
            if not result.empty:
                result = result.sort_values('date').reset_index(drop=True)
            
            # 修改批量提交邏輯
            norm_records = []
            total_rows = len(result)
            
            for idx, row in result.iterrows():
                try:
                    print(f"=====正在處理第 {idx+1}/{total_rows} 筆數據==: {row['ticker']}, {row['date']}")
                    
                    # 將 Series 轉換為 dict，這樣可以安全地訪問值
                    row_dict = row.to_dict()
                    
                    norm_record = StockAnalysisNorm(
                        ticker=str(row_dict['ticker']),  # 確保是字符串
                        date=row_dict['date'],
                        # 原始 OHLCV 數據
                        open=float(row_dict['open']) if pd.notna(row_dict['open']) else None,
                        high=float(row_dict['high']) if pd.notna(row_dict['high']) else None,
                        low=float(row_dict['low']) if pd.notna(row_dict['low']) else None,
                        close=float(row_dict['close']) if pd.notna(row_dict['close']) else None,
                        volume=int(row_dict['volume']) if pd.notna(row_dict['volume']) else None,
                        # OHLC 標準化數據
                        open_norm=float(row_dict['open_norm']) if pd.notna(row_dict['open_norm']) else None,
                        high_norm=float(row_dict['high_norm']) if pd.notna(row_dict['high_norm']) else None,
                        low_norm=float(row_dict['low_norm']) if pd.notna(row_dict['low_norm']) else None,
                        close_norm=float(row_dict['close_norm']) if pd.notna(row_dict['close_norm']) else None
                    )
                    
                    # 設置其他標準化值
                    for col in result.columns:
                        if col.endswith('_norm') and col not in ['open_norm', 'high_norm', 'low_norm', 'close_norm']:
                            if col in row_dict and pd.notna(row_dict[col]):
                                setattr(norm_record, col, float(row_dict[col]))
                    
                    # 設置類別數據
                    for cat_col in ['kd_cross', 'd3_pattern', 'td_pattern', 'vp_pattern', 'macd_cross']:
                        if cat_col in row_dict and pd.notna(row_dict[cat_col]):
                            setattr(norm_record, cat_col, int(row_dict[cat_col]))
                    
                    norm_records.append(norm_record)
                    
                    # 每 100 條記錄提交一次（減少批量大小以降低內存使用）
                    if len(norm_records) >= 100:
                        try:
                            db.session.bulk_save_objects(norm_records)
                            db.session.commit()
                            print(f"已提交 100 條記錄")
                        except Exception as commit_error:
                            print(f"提交記錄時發生錯誤: {str(commit_error)}")
                            db.session.rollback()
                        finally:
                            norm_records = []  # 清空記錄列表
                
                except Exception as e:
                    print(f"處理第 {idx+1}/{total_rows} 筆數據時發生錯誤: {str(e)}")
                    continue
            
            # 提交剩餘記錄
            if norm_records:
                try:
                    db.session.bulk_save_objects(norm_records)
                    db.session.commit()
                    print(f"已提交剩餘 {len(norm_records)} 條記錄")
                except Exception as commit_error:
                    print(f"提交剩餘記錄時發生錯誤: {str(commit_error)}")
                    db.session.rollback()
            
            return result

        except Exception as e:
            print(f"標準化處理過程中發生錯誤: {str(e)}")
            if 'db' in locals() and hasattr(db, 'session'):
                db.session.rollback()
            raise

    def get_stock_norm(self, ticker, days=2000):
        """獲取指定股票的標準化數據（非 Flask 版本）"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)

            # 查詢數據
            norm_data = StockAnalysisNorm.query.filter(
                StockAnalysisNorm.ticker == ticker,
                StockAnalysisNorm.date >= start_date,
                StockAnalysisNorm.date <= end_date
            ).order_by(StockAnalysisNorm.date.desc()).all()
        
            if not norm_data:
                return {
                    "status": "error",
                    "message": f"未找到股票 {ticker} 的標準化數據"
                }

            # 轉換數據為字典格式
            result = [record.to_dict() for record in norm_data]

            return {
                "status": "success",
                "data": {
                    "ticker": ticker,
                    "count": len(result),
                    "records": result
                }
            }

        except Exception as e:
            # 使用普通日誌記錄錯誤
            import logging
            logging.error(f"獲取股票標準化數據時發生錯誤: {str(e)}")
            logging.error(traceback.format_exc())
            return {
                "status": "error",
                "message": f"獲取股票標準化數據時發生錯誤: {str(e)}"
            }



