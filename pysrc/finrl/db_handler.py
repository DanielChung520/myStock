from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pandas as pd
import logging
from datetime import datetime, timedelta
from typing import List, Dict
import traceback
from ai.models.ai_analysis import StockAnalysis
from sqlalchemy import desc

logger = logging.getLogger(__name__)

class DBHandler:
    def __init__(self):
        """初始化數據庫連接"""
        # 數據庫配置
        DB_USER = "root"
        DB_PASSWORD = "daniel01"  # 修改為正確的密碼
        DB_HOST = "localhost"
        DB_PORT = "3306"
        DB_NAME = "stk"
        
        # 創建數據庫連接
        self.engine = create_engine(
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
        
        # 創建會話工廠
        self.Session = sessionmaker(bind=self.engine)

    def get_stock_analysis(self, ticker: str, days: int = 1000) -> pd.DataFrame:
        """獲取股票分析數據
        
        Args:
            ticker: 股票代碼
            days: 獲取天數
            
        Returns:
            DataFrame: 包含分析數據的 DataFrame
        """
        try:
            # 計算起始日期
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            with self.Session() as session:
                # 使用 StockAnalysis 模型查詢
                results = session.query(StockAnalysis).filter(
                    StockAnalysis.ticker == ticker,
                    StockAnalysis.date.between(start_date, end_date)
                ).all()
                
                if not results:
                    logger.warning(f"未找到 {ticker} 的數據")
                    return pd.DataFrame()
                
                # 將結果轉換為字典列表
                data = []
                for result in results:
                    row = {
                        'date': result.date,
                        'open': float(result.open),
                        'high': float(result.high),
                        'low': float(result.low),
                        'close': float(result.close),
                        'volume': float(result.volume),
                        # MA 值和斜率
                        'ma1': float(result.ma1) if result.ma1 else None,
                        'ma1_slope': float(result.ma1_slope) if result.ma1_slope else None,
                        'ma2': float(result.ma2) if result.ma2 else None,
                        'ma2_slope': float(result.ma2_slope) if result.ma2_slope else None,
                        'ma3': float(result.ma3) if result.ma3 else None,
                        'ma3_slope': float(result.ma3_slope) if result.ma3_slope else None,
                        'ma4': float(result.ma4) if result.ma4 else None,
                        'ma4_slope': float(result.ma4_slope) if result.ma4_slope else None,
                        'ma5': float(result.ma5) if result.ma5 else None,
                        'ma5_slope': float(result.ma5_slope) if result.ma5_slope else None,
                        # MV 值和斜率
                        'mv1': float(result.mv1) if result.mv1 else None,
                        'mv1_slope': float(result.mv1_slope) if result.mv1_slope else None,
                        'mv2': float(result.mv2) if result.mv2 else None,
                        'mv2_slope': float(result.mv2_slope) if result.mv2_slope else None,
                        'mv3': float(result.mv3) if result.mv3 else None,
                        'mv3_slope': float(result.mv3_slope) if result.mv3_slope else None,
                        # 技術指標
                        'atr': float(result.atr) if result.atr else None,
                        'atr_change': float(result.atr_change) if result.atr_change else None,
                        'bb_width': float(result.bb_width) if result.bb_width else None,
                        'trend_strength': float(result.trend_strength) if result.trend_strength else None,
                        'adx': float(result.adx) if result.adx else None,
                        'volume_force': float(result.volume_force) if result.volume_force else None,
                        'rsi_14': float(result.rsi_14) if result.rsi_14 else None,
                        'cci': float(result.cci) if result.cci else None,
                        'macd': float(result.macd) if result.macd else None,
                        'macd_hist': float(result.macd_hist) if result.macd_hist else None,
                        'k': float(result.k) if result.k else None,
                        'd': float(result.d) if result.d else None,
                        'j': float(result.j) if result.j else None,
                        'rsi': float(result.rsi) if result.rsi else None,
                        'obv': float(result.obv) if result.obv else None,
                        'obv_norm': float(result.obv_norm) if result.obv_norm else None,
                        # 形態識別
                        'd3_pattern': int(result.d3_pattern) if result.d3_pattern else None,
                        'td_pattern': int(result.td_pattern) if result.td_pattern else None,
                        'vp_pattern': int(result.vp_pattern) if result.vp_pattern else None,
                        # 關鍵價位
                        'last_high1': float(result.last_high1) if result.last_high1 else None,
                        'last_high2': float(result.last_high2) if result.last_high2 else None,
                        'last_low1': float(result.last_low1) if result.last_low1 else None,
                        'last_low2': float(result.last_low2) if result.last_low2 else None,
                        'bar_qty': int(result.bar_qty) if result.bar_qty else None
                    }
                    data.append(row)
                
                # 創建 DataFrame
                df = pd.DataFrame(data)
                if not df.empty:
                    df.set_index('date', inplace=True)
                    
                    # 處理缺失值
                    df.fillna(method='ffill', inplace=True)
                    df.fillna(method='bfill', inplace=True)
                    
                    logger.info(f"成功獲取 {ticker} 的數據，共 {len(df)} 條記錄")
                
                return df
                
        except Exception as e:
            logger.error(f"獲取股票 {ticker} 分析數據時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            return pd.DataFrame()

    def get_multiple_stocks_analysis(
        self,
        tickers: List[str],
        days: int = 1000
    ) -> Dict[str, pd.DataFrame]:
        """獲取多支股票的分析數據
        
        Args:
            tickers: 股票代碼列表
            days: 獲取天數
            
        Returns:
            Dict[str, DataFrame]: 股票代碼到數據框的映射
        """
        try:
            return {
                ticker: self.get_stock_analysis(ticker, days)
                for ticker in tickers
            }
        except Exception as e:
            logger.error(f"獲取多支股票分析數據時發生錯誤: {str(e)}")
            return {} 