import os
import pandas as pd
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from ai.aiAnalysis_service import AiAnalysysService
from ai.models.ai_analysis import StockAnalysis
from stkSeeks.dataHandle import JsonHandle
from ai.stk_service import StockListService
import numpy as np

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

        # 設置輸出目錄
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.output_dir = os.path.join(current_dir, "data")

        self.days = JsonHandle.get_training_days()
        self.scaler = StandardScaler()
        
        # 確保輸出目錄存在
        os.makedirs(self.output_dir, exist_ok=True)

    def load_portfolio(self) -> list[str]:
        """加載投資組合中的股票代碼
        
        Returns:
            List[str]: 股票代碼列表
        """
        try:
            # 使用 StockListService 的 get_stocks_by_industry 方法
            stock_list = StockListService.get_stocks_by_industry(self.portfolio_name)
            # 只返回 ticker 列表
            return [stock.ticker for stock in stock_list]  # 確保只返回 ticker
        except Exception as e:
            raise ValueError(f"加載投資組合文件失敗: {str(e)}")

    def fetch_raw_data(self, ticker: str) -> pd.DataFrame:
        """從 aiAnalysis_service 中抓取原始數據，並動態提取所有技術指標
        
        Args:
            ticker: 股票代碼（確保是字符串）
            
        Returns:
            pd.DataFrame: 原始數據
        """
        # 直接使用 ticker 作為字符串
        ticker_str = str(ticker)  # 確保 ticker 是字符串
        print(f"Ticker type=========: {type(ticker_str)}, value: {ticker_str}")
        analysis_data = AiAnalysysService.get_stock_analysis(ticker=ticker_str, days=self.days)
        
        # 將分析數據轉換為 DataFrame
        data = []
        for analysis in analysis_data:
            # 動態提取所有技術指標
            row = {
                'date': analysis.date,
                'open': float(analysis.open),
                'high': float(analysis.high),
                'low': float(analysis.low),
                'close': float(analysis.close),
                'volume': float(analysis.volume),
            }
            
            # 動態添加所有技術指標
            for column in StockAnalysis.__table__.columns:
                if column.name not in ['id', 'ticker', 'date', 'created_at', 'updated_at']:
                    value = getattr(analysis, column.name)
                    if value is not None:
                        row[column.name] = float(value) if isinstance(value, (int, float)) else value
            
            data.append(row)
        
        return pd.DataFrame(data)

    def normalize_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """對數據進行標準化
        
        Args:
            df: 原始數據
            
        Returns:
            pd.DataFrame: 標準化後的數據
        """
        # 選擇需要標準化的特徵列
        features_to_scale = [
            'close','open','high','low','volume',
            'ma1', 'ma1_slope', 'ma2', 'ma2_slope', 'ma3', 'ma3_slope',
            'ma4', 'ma4_slope', 'ma5', 'ma5_slope', 'mv1', 'mv1_slope',
            'mv2', 'mv2_slope', 'mv3', 'mv3_slope', 'atr', 'atr_change',
            'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', 'williams_r',
            'trend_strength', 'adx', 'volume_force', 'rsi_14','gap', 'gap_percent',
            'k_length', 'k_upper', 'k_lower', 'd3_pattern', 'td_pattern', 'vp_pattern',
            'cci', 'macd', 'macd_hist','macd_signal', 'k', 'd', 'j', 'rsi', 'obv', 'obv_norm'
        ]
        
        # 處理無窮值和NaN值
        df = df.replace([np.inf, -np.inf], np.nan)
        df[features_to_scale] = df[features_to_scale].fillna(0)
        
        # 標準化特徵
        scaled_features = self.scaler.fit_transform(df[features_to_scale])
        scaled_df = pd.DataFrame(scaled_features, columns=features_to_scale)
        
        # 檢查是否有 'date' 列，如果沒有，嘗試從索引中提取
        if 'date' not in df.columns:
            if isinstance(df.index, pd.DatetimeIndex):
                df['date'] = df.index
            else:
                raise KeyError("數據框中沒有 'date' 列，且索引不是日期類型")
        
        # 合併標準化後的特徵與其他數據
        return pd.concat([df[['date', 'ticker']], scaled_df], axis=1)

    def design_state(self, df: pd.DataFrame) -> pd.DataFrame:
        """設計狀態向量
        
        Args:
            df: 標準化後的數據
            
        Returns:
            pd.DataFrame: 包含狀態向量的數據
        """
        # 示例：將標準化後的特徵作為狀態向量
        state_columns = [
            'close','open','high','low','volume',
            'ma1', 'ma1_slope', 'ma2', 'ma2_slope', 'ma3', 'ma3_slope',
            'ma4', 'ma4_slope', 'ma5', 'ma5_slope', 'mv1', 'mv1_slope',
            'mv2', 'mv2_slope', 'mv3', 'mv3_slope', 'atr', 'atr_change',
            'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', 'williams_r',
            'trend_strength', 'adx', 'volume_force', 'rsi_14','gap', 'gap_percent',
            'k_length', 'k_upper', 'k_lower', 'd3_pattern', 'td_pattern', 'vp_pattern',
            'cci', 'macd', 'macd_hist','macd_signal', 'k', 'd', 'j', 'rsi', 'obv', 'obv_norm'
        ]
        return df[['date', 'ticker'] + state_columns]

    def save_data(self, df: pd.DataFrame):
        """保存處理後的數據
        
        Args:
            df: 處理後的數據
        """
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        file_name = f"{self.portfolio_name}_{timestamp}.csv"
        file_path = os.path.join(self.output_dir, file_name)
        
        # 保存數據
        df.to_csv(file_path, index=False)
        print(f"數據已保存到: {file_path}")

    def process(self):
        """執行標準化與狀態設計流程"""
        try:
            # 加載股票代碼
            tickers = self.load_portfolio()
            
            # 遍歷股票代碼，抓取數據並處理
            all_data = []
            for ticker in tickers:
                # 確保 ticker 是字符串
                ticker_str = str(ticker)  # 確保 ticker 是字符串
                # 抓取原始數據
                raw_data = self.fetch_raw_data(ticker_str)
                if raw_data.empty:
                    print(f"未找到 {ticker} 的數據，跳過處理")
                    continue
                
                # 添加股票代碼列
                raw_data['ticker'] = ticker_str  # 確保 ticker 列是字符串
                
                # 標準化數據
                normalized_data = self.normalize_data(raw_data)
                
                # 設計狀態向量
                state_data = self.design_state(normalized_data)
                
                # 添加到總數據集
                all_data.append(state_data)
            
            # 合併所有股票的數據
            if all_data:
                final_data = pd.concat(all_data, ignore_index=True)
                # 保存數據
                self.save_data(final_data)
                return final_data
            else:
                print("未找到任何股票的數據")
                return pd.DataFrame()
        except Exception as e:
            print(f"處理過程中發生錯誤: {str(e)}")
            raise


