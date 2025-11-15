import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import ta
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

class FeatureAnalyzer:
    def __init__(self, df: pd.DataFrame):
        """
        初始化特徵分析器
        
        Args:
            df: 包含 OHLCV 數據的 DataFrame
        """
        self.df = df.copy()
        self.features = {}
        self.scaler = StandardScaler()
        
    def add_technical_indicators(self, include_kdj: bool = True, include_macd: bool = True) -> None:
        """
        添加技術指標
        
        Args:
            include_kdj: 是否包含 KDJ 指標
            include_macd: 是否包含 MACD 指標
        """
        if include_kdj:
            # 計算 KDJ
            kdj = ta.momentum.StochasticOscillator(
                high=self.df['high'],
                low=self.df['low'],
                close=self.df['close'],
                window=9,
                smooth_window=3
            )
            self.df['K'] = kdj.stoch()
            self.df['D'] = kdj.stoch_signal()
            self.df['J'] = 3 * self.df['K'] - 2 * self.df['D']
            self.features.update({'K': 'KDJ-K', 'D': 'KDJ-D', 'J': 'KDJ-J'})
            
        if include_macd:
            # 計算 MACD
            macd = ta.trend.MACD(close=self.df['close'])
            self.df['MACD'] = macd.macd()
            self.df['MACD_Signal'] = macd.macd_signal()
            self.df['MACD_Hist'] = macd.macd_diff()
            self.features.update({
                'MACD': 'MACD',
                'MACD_Signal': 'MACD信號線',
                'MACD_Hist': 'MACD柱狀圖'
            })
            
    def add_moving_averages(self, 
                          ma_periods: List[int] = [8, 13, 31],
                          mv_periods: List[int] = [5, 13, 21],
                          include_slope: bool = True) -> None:
        """
        添加移動平均線
        
        Args:
            ma_periods: 價格均線週期列表
            mv_periods: 量均線週期列表
            include_slope: 是否計算斜率
        """
        # 計算價格均線
        for period in ma_periods:
            col_name = f'MA{period}'
            self.df[col_name] = self.df['close'].rolling(window=period).mean()
            self.features[col_name] = f'{period}日均線'
            
            if include_slope:
                # 計算斜率（使用簡單的差分）
                slope_col = f'{col_name}_slope'
                self.df[slope_col] = self.df[col_name].diff()
                self.features[slope_col] = f'{period}日均線斜率'
                
        # 計算量均線
        for period in mv_periods:
            col_name = f'MV{period}'
            self.df[col_name] = self.df['volume'].rolling(window=period).mean()
            self.features[col_name] = f'{period}日量均線'
            
            if include_slope:
                # 計算斜率
                slope_col = f'{col_name}_slope'
                self.df[slope_col] = self.df[col_name].diff()
                self.features[slope_col] = f'{period}日量均線斜率'
                
    def analyze_feature_importance(self, target_col: str = 'close', n_estimators: int = 100) -> pd.DataFrame:
        """
        分析特徵重要性
        
        Args:
            target_col: 目標變量列名
            n_estimators: 隨機森林的樹數量
            
        Returns:
            包含特徵重要性的 DataFrame
        """
        # 準備特徵數據
        feature_cols = list(self.features.keys())
        X = self.df[feature_cols].dropna()
        y = self.df[target_col].loc[X.index]
        
        # 標準化特徵
        X_scaled = self.scaler.fit_transform(X)
        
        # 訓練隨機森林模型
        rf = RandomForestRegressor(n_estimators=n_estimators, random_state=42)
        rf.fit(X_scaled, y)
        
        # 獲取特徵重要性
        importance = pd.DataFrame({
            'feature': [self.features[col] for col in feature_cols],
            'importance': rf.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance
        
    def calculate_correlation_matrix(self) -> pd.DataFrame:
        """
        計算相關性矩陣
        
        Returns:
            相關性矩陣 DataFrame
        """
        feature_cols = list(self.features.keys())
        corr_matrix = self.df[feature_cols].corr()
        return corr_matrix
        
    def get_analysis_results(self) -> Dict:
        """
        獲取完整的分析結果
        
        Returns:
            包含所有分析結果的字典
        """
        return {
            'feature_importance': self.analyze_feature_importance().to_dict('records'),
            'correlation_matrix': self.calculate_correlation_matrix().to_dict(),
            'features': self.features
        }

def analyze_stock_features(
    df: pd.DataFrame,
    ma_periods: List[int] = [8, 13, 31],
    mv_periods: List[int] = [5, 13, 21],
    include_kdj: bool = True,
    include_macd: bool = True,
    include_slope: bool = True
) -> Dict:
    """
    分析股票特徵的便捷函數
    
    Args:
        df: 包含 OHLCV 數據的 DataFrame
        ma_periods: 價格均線週期列表
        mv_periods: 量均線週期列表
        include_kdj: 是否包含 KDJ 指標
        include_macd: 是否包含 MACD 指標
        include_slope: 是否計算斜率
        
    Returns:
        分析結果字典
    """
    analyzer = FeatureAnalyzer(df)
    analyzer.add_technical_indicators(include_kdj=include_kdj, include_macd=include_macd)
    analyzer.add_moving_averages(
        ma_periods=ma_periods,
        mv_periods=mv_periods,
        include_slope=include_slope
    )
    return analyzer.get_analysis_results()
