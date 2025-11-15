import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from datetime import datetime, timedelta
from ai.aiAnalysis_service import AiAnalysysService
from stkSeeks.dataHandle import JsonHandle
from stkSeeks.dataNormalState import DataNormalState
import os
import xgboost as xgb
from sklearn.metrics import classification_report, confusion_matrix
from utils.logger_config import setup_loggers, get_training_logger
import uuid

# 設置日誌記錄器
general_logger, _ = setup_loggers()

def calculate_future_returns(data, days=3, task_id=None):
    """計算未來 1 天、2 天、3 天的漲跌幅"""
    try:
        general_logger.info("開始計算未來收益率")
        training_logger = get_training_logger(task_id) if task_id else general_logger
        
        data['ticker'] = data['ticker'].astype(str)
        data = data.sort_values(['ticker', 'date'])
        
        for ticker in data['ticker'].unique():
            training_logger.info(f"處理股票 {ticker} 的未來收益率計算")
            ticker_data = data[data['ticker'] == ticker].copy()
            
            for i in range(1, days + 1):
                future_return = (ticker_data['close'].shift(-i) - ticker_data['close']) / ticker_data['close']
                data.loc[ticker_data.index, f'future_return_{i}'] = future_return
        
        # 確保所有未來收益率列都被填充
        for i in range(1, days + 1):
            data[f'future_return_{i}'] = data[f'future_return_{i}'].fillna(0)
            data[f'future_return_{i}'] = data[f'future_return_{i}'].replace([np.inf, -np.inf], 0)
        
        # 直接創建next_day_return列
        data['next_day_return'] = data['future_return_1']
        
        general_logger.info("未來收益率計算完成")
        return data
        
    except Exception as e:
        general_logger.error(f"計算未來收益率時發生錯誤: {str(e)}")
        raise

def rank_stocks(combined_data, target_day=1):
    """
    計算隔天跌幅，並轉換為二元分類目標
    
    Args:
        combined_data: 合併後的數據
        target_day: 預測天數（固定為1天）
        
    Returns:
        pd.DataFrame: 添加了目標變量的數據
    """
    try:
        # 確保next_day_return列存在
        if 'next_day_return' not in combined_data.columns:
            combined_data['next_day_return'] = combined_data['future_return_1']
        
        # 以漲跌幅為0作為分界
        combined_data['target'] = (combined_data['next_day_return'] >= 0).astype(int)
        return combined_data
        
    except Exception as e:
        general_logger.error(f"生成目標變量時發生錯誤: {str(e)}")
        raise

def check_ma_trend(df):
    """判斷均線趨勢
    返回：
    1: 多頭排列（ma1 > ma2 > ma3）
    -1: 空頭排列（ma1 < ma2 < ma3）
    0: 其他情況
    """
    # 檢查均線發散
    ma_trend = pd.Series(0, index=df.index)
    
    # 使用向量化操作
    long_condition = (df['ma1'] > df['ma2']) & (df['ma2'] > df['ma3'])
    short_condition = (df['ma1'] < df['ma2']) & (df['ma2'] < df['ma3'])
    
    ma_trend[long_condition] = 1
    ma_trend[short_condition] = -1
    
    return ma_trend

def check_price_pattern(df):
    """檢查價格形態
    返回：
    1: 多頭形態
    -1: 空頭形態
    0: 中性
    """
    pattern = pd.Series(0, index=df.index)
    
    # 使用向量化操作
    long_d3 = df['d3_pattern'] == 1
    short_d3 = df['d3_pattern'] == -1
    long_td = df['td_pattern'] == 1
    short_td = df['td_pattern'] == -1
    
    pattern[long_d3 | long_td] = 1
    pattern[short_d3 | short_td] = -1
    
    return pattern

def check_trend_strength(df):
    """判斷趨勢強度"""
    # 使用向量化操作
    strong_trend = (df['adx'] > 25) & (df['macd'] > df['macd_signal'])
    return strong_trend

def check_risk_control(df):
    """風險控制"""
    # 使用向量化操作
    volatility_ok = df['atr'] < df['atr'].rolling(20).mean()
    support_resistance_ok = (df['close'] > df['bb_lower']) & (df['close'] < df['bb_upper'])
    
    return volatility_ok & support_resistance_ok

def calculate_trading_signals(data, top_percent=0.1):
    """生成交易信號"""
    final_signals = pd.Series(0, index=data.index)
    
    # 按日期分組處理
    for date in data['date'].unique():
        date_mask = data['date'] == date
        date_data = data[date_mask]
        
        # 1. 檢查均線趨勢
        ma_trend = check_ma_trend(date_data)
        
        # 2. 檢查價格形態
        price_pattern = check_price_pattern(date_data)
        
        # 3. 檢查成交量
        volume_confirm = (date_data['volume'] > date_data['mv1']) & \
                        (date_data['volume'] > date_data['mv2'])
        
        # 4. 檢查技術指標
        tech_confirm = (date_data['rsi'] > 50) & \
                      (date_data['macd'] > 0) & \
                      (date_data['obv'] > 0)
        
        # 5. 檢查趨勢強度
        trend_strength = check_trend_strength(date_data)
        
        # 6. 檢查風險控制
        risk_control = check_risk_control(date_data)
        
        # 綜合判斷
        long_condition = (ma_trend == 1) & \
                        (price_pattern == 1) & \
                        volume_confirm & \
                        tech_confirm & \
                        trend_strength & \
                        risk_control
        
        short_condition = (ma_trend == -1) & \
                         (price_pattern == -1) & \
                         volume_confirm & \
                         (~tech_confirm) & \
                         trend_strength & \
                         risk_control
        
        # 更新信號
        final_signals.loc[date_mask & long_condition] = 1  # 多頭買入
        final_signals.loc[date_mask & short_condition] = 4  # 空頭買入
        
        # 處理持有和賣出信號
        # 多頭持有
        long_hold = (final_signals == 1) & \
                   (ma_trend == 1) & \
                   (price_pattern == 1)
        final_signals.loc[date_mask & long_hold] = 3
        
        # 多頭賣出
        long_sell = (final_signals == 3) & \
                   ((ma_trend != 1) | (price_pattern != 1))
        final_signals.loc[date_mask & long_sell] = 2
        
        # 空頭持有
        short_hold = (final_signals == 4) & \
                    (ma_trend == -1) & \
                    (price_pattern == -1)
        final_signals.loc[date_mask & short_hold] = 6
        
        # 空頭賣出
        short_sell = (final_signals == 6) & \
                    ((ma_trend != -1) | (price_pattern != -1))
        final_signals.loc[date_mask & short_sell] = 5
    
    return final_signals

class DataNormalStateClassify(DataNormalState):
    """继承自 DataNormalState，专门用于处理分类数据的保存"""
    
    def save_data(self, df: pd.DataFrame, data_type: str = None):
        """保存处理后的数据
        
        Args:
            df: 处理后的数据
            data_type: 数据类型，用于区分不同类型的数据（如 'regression' 或 'classify'）
        """
        # 确保输出目录存在
        analysis_dir = os.path.join(self.output_dir, "analysis")
        os.makedirs(analysis_dir, exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        if data_type:
            file_name = f"{self.portfolio_name}_{data_type}_{timestamp}.csv"
        else:
            file_name = f"{self.portfolio_name}_{timestamp}.csv"
        file_path = os.path.join(analysis_dir, file_name)
        
        # 保存数据
        df.to_csv(file_path, index=False)
        print(f"数据已保存到: {file_path}")

def prepare_data(portfolio_name, target_day=1, top_percent=0.1, timestamp=None):
    """準備訓練數據"""
    task_id = str(uuid.uuid4())[:8]
    training_logger = get_training_logger(task_id)
    general_logger.info(f"開始準備資料，portfolio_name: {portfolio_name}, task_id: {task_id}")
    
    try:
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        file_basename = f"{portfolio_name}_{timestamp}"
        
        # 使用新的 DataNormalStateClassify 类
        normal_data = DataNormalStateClassify(portfolio_name=portfolio_name)
        combined_data = normal_data.process()
        
        if combined_data.empty:
            general_logger.error("沒有找到任何數據")
            raise ValueError("沒有找到任何數據，請檢查數據庫中是否有足夠的歷史數據")
        
        general_logger.info(f"合併後的資料形狀: {combined_data.shape}")
        
        # 計算未來收益率
        training_logger.info("開始計算未來收益率...")
        combined_data = calculate_future_returns(combined_data, days=1, task_id=task_id)
        
        # 確保next_day_return列存在
        if 'next_day_return' not in combined_data.columns:
            combined_data['next_day_return'] = combined_data['future_return_1']
        
        # 保存原始回歸數據
        regression_data = combined_data.copy()
        regression_data['target'] = regression_data['next_day_return'].apply(lambda x: abs(x) if x < 0 else 0)
        regression_data['target'] = regression_data['target'].replace([np.inf, -np.inf], np.nan)
        regression_data['target'] = regression_data['target'].fillna(0)
        
        # 保存分類數據
        classify_data = combined_data.copy()
        classify_data = rank_stocks(classify_data, target_day=1)
        
        # 保存兩種數據
        normal_data.save_data(regression_data, data_type='regression')
        normal_data.save_data(classify_data, data_type='classify')
        
        # 檢查目標變量的分布
        training_logger.info(f"跌幅統計：")
        training_logger.info(f"平均跌幅: {regression_data['target'].mean():.4f}")
        training_logger.info(f"最大跌幅: {regression_data['target'].max():.4f}")
        training_logger.info(f"最小跌幅: {regression_data['target'].min():.4f}")
        training_logger.info(f"跌幅標準差: {regression_data['target'].std():.4f}")
        
        # 分割特徵和目標
        feature_columns = [col for col in classify_data.columns if col not in 
                          ['ticker', 'date', 'created_at', 'updated_at'] + 
                          ['future_return_1', 'next_day_return', 'target']]
        
        tickers = classify_data['ticker']
        X = classify_data[feature_columns]
        y = classify_data['target']
        
        # 特徵選擇
        training_logger.info("開始特徵選擇...")
        selector = SelectKBest(f_classif, k=20)
        X_selected = selector.fit_transform(X, y)
        selected_features = X.columns[selector.get_support()].tolist()
        training_logger.info(f"選擇的特徵: {selected_features}")
        
        # 轉回 DataFrame，保留欄位名
        X_selected_df = pd.DataFrame(X_selected, columns=selected_features, index=X.index)
        
        # 分割訓練集和測試集時，將 ticker 一起分割
        X_train, X_test, y_train, y_test, ticker_train, ticker_test = train_test_split(
            X_selected_df, y, tickers,
            test_size=0.2,
            random_state=42
        )
        
        general_logger.info("資料準備完成")
        general_logger.info(f"訓練集大小: {X_train.shape}, 測試集大小: {X_test.shape}")
        
        return X_train, X_test, y_train, y_test, selected_features, timestamp, file_basename, ticker_test
        
    except Exception as e:
        general_logger.error(f"準備資料時發生錯誤: {str(e)}")
        raise