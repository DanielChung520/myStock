import os
import pandas as pd
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from ai.aiAnalysis_service import AiAnalysysService
from ai.models.ai_analysis import StockAnalysis
from stkSeeks.dataHandle import JsonHandle
from ai.stk_service import StockListService
import numpy as np
from finrl.dataSerice import JsonConfigService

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
        
        # 2. 處理百分比數據
        percent_cols = [col for col in df.columns if 'percent' in col.lower()]
        percent_data = df[percent_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
        percent_scaled = self.scaler.fit_transform(percent_data)
        percent_scaled_df = pd.DataFrame(
            percent_scaled, 
            columns=[f"{col}_norm" for col in percent_cols],
            index=df.index
        )
        
        # 3. 處理類別數據（不進行標準化，保留原始值）
        category_cols = [col for col in df.columns if col in ['d3_pattern', 'td_pattern', 'vp_pattern', 'bar_qty']]
        category_data = df[category_cols].copy()
        
        # 4. 合併所有數據
        result = pd.concat([
            df[['date', 'ticker'] + ohlcv_cols],  # 原始數據
            ohlcv_scaled_df,                      # OHLCV標準化
            percent_scaled_df,                    # 百分比標準化
            category_data                         # 類別數據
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
                normalized_data = self.normalize_data(raw_data)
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


