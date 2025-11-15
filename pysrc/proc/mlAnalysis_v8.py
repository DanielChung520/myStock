import pandas as pd
import numpy as np
import talib
import logging
from logging.handlers import RotatingFileHandler
import os

# 確保 logs 目錄存在
os.makedirs('logs', exist_ok=True)

# 設置 Logger
logger = logging.getLogger('pivot_points')
logger.setLevel(logging.INFO)

# 創建 RotatingFileHandler，限制日誌文件大小為 10MB，保留最多 5 個備份文件
handler = RotatingFileHandler(
    'logs/pivot_points.log', 
    maxBytes=5*1024*1024,  # 10MB
    backupCount=5
)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)

pd.set_option('display.max_rows', 1000)
pd.set_option('display.max_columns', 1000)
pd.set_option('display.expand_frame_repr', False)
pd.set_option('future.no_silent_downcasting', True)
pd.options.mode.chained_assignment = None


def Analysis(df1, ma=(2,12,26,9,8,16,21,34,55,89), mv=(5,10,13,34,55), _matype=1, period=14, type='model', pridictPeriod=5):
    """
    股票技術分析函數
    
    Parameters:
    -----------
    df1 : DataFrame
        原始股票數據
    ma : tuple
        移動平均線週期
    mv : tuple
        成交量移動平均線週期
    _matype : int
        MA類型
    period : int
        技術指標週期
    type : str
        分析類型
    pridictPeriod : int
        預測週期
    """
    try:
        df = df1.copy()
        
        # 確保 ma 和 mv 是有序的元組
        ma = tuple(sorted(ma)) if ma else ()
        mv = tuple(sorted(mv)) if mv else ()
        
        # 數據預處理
        df = preprocess_data(df, pridictPeriod)
        
        # 計算基礎指標
        df = calculate_basic_indicators(df, ma, mv, _matype)
        
        # 計算價格形態指標
        df = calculate_price_patterns(df)
        
        # 計算技術指標
        df = calculate_technical_indicators(df, period, ma)
                # 計算MACD相關指標
        df = calculate_macd_indicators(df)
        
        # 計算關鍵價位
        df = calculate_pivot_points(df)
        
        # 數據清理
        df = clean_data(df)
        
        return df
        
    except Exception as e:
        print(f'資料處理錯誤: {str(e)}')
        raise e

def preprocess_data(df, pridictPeriod=5):
    """數據預處理"""
    try:
        # 轉換數據類型
        numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
        df[numeric_cols] = df[numeric_cols].astype('float64')
        
        # 計算時間相關特徵
        df['quarter'] = pd.to_datetime(df['Date']).dt.quarter
        df['month'] = pd.to_datetime(df['Date']).dt.month
        
        # 計算價格變化
        df['nClose'] = df['Close'].shift(-1).fillna(0)
        df['nRange'] = df['Close'].shift(-1).pct_change(fill_method=None).fillna(0)
        
        # 計算漲跌計數
        df['rCount'] = 0
        df.loc[df['nRange'].lt(-0.0001), 'rCount'] = -1
        df.loc[df['nRange'].gt(0.0001), 'rCount'] = 1
        
        # 計算累計變化
        df['nRangeSum'] = df['nRange'].shift(-pridictPeriod).rolling(window=pridictPeriod).sum().fillna(0)
        df['rCountSum'] = df['rCount'].shift(-pridictPeriod).rolling(window=pridictPeriod).sum().fillna(0)
        
        return df
    except Exception as e:
        print(f'數據預處理錯誤: {str(e)}')
        raise e

def calculate_basic_indicators(df, ma, mv, _matype):
    """計算基礎指標
    
    Args:
        df: DataFrame
        ma: tuple, MA週期列表
        mv: tuple, MV週期列表
        _matype: int, MA類型
    """
    try:
        # 計算MA - 動態生成
        for period in ma:
            df[f'MA{period}'] = talib.MA(df['Close'], timeperiod=period, matype=_matype)
            # 修改 pct_change，明確指定 fill_method=None
            df[f'MA{period}s'] = cInf(df[f'MA{period}'].pct_change(periods=1, fill_method=None))
        
        # 計算成交量MA - 動態生成
        for period in mv:
            df[f'MV{period}'] = df['Volume'].rolling(window=period, min_periods=1).mean()
            # 修改 pct_change，明確指定 fill_method=None
            df[f'MV{period}s'] = cInf(df[f'MV{period}'].pct_change(periods=1, fill_method=None))
        
        return df
    except Exception as e:
        print(f'計算基礎指標錯誤: {str(e)}')
        raise e

def calculate_additional_indicators(df, period=14, ma_periods=None):
    """計算額外的技術指標"""
    try:
        # 波動率相關指標
        df['ATR'] = talib.ATR(df['High'], df['Low'], df['Close'], timeperiod=period)
        df['ATR_Change'] = cInf(df['ATR'].pct_change(periods=1, fill_method=None))
        
        # 布林帶 - 使用最接近20的MA週期
        if ma_periods:
            bb_period = min(ma_periods, key=lambda x: abs(x - 20))
        else:
            bb_period = 20

        #     
        upper, middle, lower = talib.BBANDS(df['Close'], timeperiod=bb_period, nbdevup=2, nbdevdn=2)
        df['BB_Upper'] = upper
        df['BB_Middle'] = middle
        df['BB_Lower'] = lower
        df['BB_Width'] = (upper - lower) / middle
        
        # 市場情緒指標
        df['Williams_R'] = talib.WILLR(df['High'], df['Low'], df['Close'], timeperiod=period)
        df['CCI'] = talib.CCI(df['High'], df['Low'], df['Close'], timeperiod=period)
        
        # 動量指標
        df['ROC'] = talib.ROC(df['Close'], timeperiod=10)
        df['PPO'] = talib.PPO(df['Close'], fastperiod=12, slowperiod=26)
        df['Momentum'] = talib.MOM(df['Close'], timeperiod=10)
        
        # 價格結構指標
        df['HL_Ratio'] = (df['High'] - df['Low']) / df['Close']
        df['Gap'] = df['Open'] - df['Close'].shift(1)
        df['Gap_Percent'] = df['Gap'] / df['Close'].shift(1)
        
        # 成交量結構指標
        if ma_periods:
            vol_period = min(ma_periods, key=lambda x: abs(x - 20))
        else:
            vol_period = 20
            
        df['Volume_Concentration'] = df['Volume'] / df['Volume'].rolling(window=vol_period).mean()
        df['Volume_Force'] = (df['Close'] - df['Open']) * df['Volume']
        df['Volume_Force_MA'] = df['Volume_Force'].rolling(window=5).mean()
        
        # 趨勢強度指標
        df['ADX'] = talib.ADX(df['High'], df['Low'], df['Close'], timeperiod=period)
        
        # 使用最短的MA週期來計算趨勢強度
        if ma_periods:
            shortest_ma = min(ma_periods)
            ma_col = f'MA{shortest_ma}'
            if ma_col in df.columns:
                df['Trend_Strength'] = abs(df['Close'] - df[ma_col]) / df[ma_col]
                
                # 找到最接近的兩個MA週期來計算偏離度
                if len(ma_periods) >= 2:
                    ma1 = min(ma_periods)
                    ma2 = sorted(ma_periods)[1]  # 第二短的週期
                    ma1_col = f'MA{ma1}'
                    ma2_col = f'MA{ma2}'
                    if ma1_col in df.columns and ma2_col in df.columns:
                        df['MA_Divergence'] = (df[ma1_col] - df[ma2_col]) / df[ma2_col]
        
        # 多週期RSI
        df['RSI_5'] = talib.RSI(df['Close'], timeperiod=5)
        df['RSI_14'] = talib.RSI(df['Close'], timeperiod=14)
        
        # 計算RSI背离
        df['RSI_Divergence'] = 0
        for i in range(2, len(df)):
            # 價格高點背離
            if (df['High'].iloc[i] > df['High'].iloc[i-1] and 
                df['RSI_14'].iloc[i] < df['RSI_14'].iloc[i-1]):
                df['RSI_Divergence'].iloc[i] = -1
            # 價格低點背離
            elif (df['Low'].iloc[i] < df['Low'].iloc[i-1] and 
                  df['RSI_14'].iloc[i] > df['RSI_14'].iloc[i-1]):
                df['RSI_Divergence'].iloc[i] = 1
        
        # 價格型態識別
        df['CDL_ENGULFING'] = talib.CDLENGULFING(df['Open'], df['High'], df['Low'], df['Close'])
        df['CDL_HAMMER'] = talib.CDLHAMMER(df['Open'], df['High'], df['Low'], df['Close'])
        df['CDL_SHOOTING_STAR'] = talib.CDLSHOOTINGSTAR(df['Open'], df['High'], df['Low'], df['Close'])
        
        return df
    except Exception as e:
        print(f'計算額外指標錯誤: {str(e)}')
        raise e

def calculate_technical_indicators(df, period, ma_periods):
    """計算技術指標"""
    try:
        # 原有的指標計算
        slowk, slowd = talib.STOCH(df['High'], df['Low'], df['Close'], 
                                fastk_period=9, slowk_period=3, 
                                slowk_matype=0, slowd_period=3, slowd_matype=0)
        
        plus_di = talib.PLUS_DI(df['High'], df['Low'], df['Close'], timeperiod=period)
        minus_di = talib.MINUS_DI(df['High'], df['Low'], df['Close'], timeperiod=period)
        
        macd, macd_signal, macd_hist = talib.MACD(df['Close'], 
                                                fastperiod=12, 
                                                slowperiod=26, 
                                                signalperiod=9)
        
        # 計算 KD 金叉/死叉
        df['KD_Cross'] = 0
        df.loc[(slowk > slowd) & (slowk.shift(1) <= slowd.shift(1)), 'KD_Cross'] = 1  # 金叉
        df.loc[(slowk < slowd) & (slowk.shift(1) >= slowd.shift(1)), 'KD_Cross'] = -1  # 死叉
        
        # 計算 MACD 金叉/死叉
        df['MACD_Cross'] = 0
        df.loc[(macd > macd_signal) & (macd.shift(1) <= macd_signal.shift(1)), 'MACD_Cross'] = 1  # 金叉
        df.loc[(macd < macd_signal) & (macd.shift(1) >= macd_signal.shift(1)), 'MACD_Cross'] = -1  # 死叉
        
        change = cInf(df['Close'].pct_change(periods=1, fill_method=None).fillna(0))
        obv = np.sign(change).rolling(window=55).sum()
        normalObv = min_max_normalize(obv)
        
        ttlLine = df['High'] - df['Low']
        klength = cInf((df[['Open','Close']].max(axis=1) - df[['Open','Close']].min(axis=1)) / ttlLine)
        kUpper = cInf((df['High'] - df[['Open','Close']].max(axis=1)) / ttlLine)
        kLower = cInf((df[['Open','Close']].min(axis=1) - df['Low']) / ttlLine)
        
        df = calculate_volume_price_pattern(df)
        
        # 計算額外指標，傳入MA週期
        df = calculate_additional_indicators(df, period, ma_periods)
        
        # 動態計算MA差值
        ma_periods = sorted(ma_periods) if ma_periods else []
        for i in range(len(ma_periods)-1):
            ma1 = ma_periods[i]
            ma2 = ma_periods[i+1]
            ma1_col = f'MA{ma1}'
            ma2_col = f'MA{ma2}'
            if ma1_col in df.columns and ma2_col in df.columns:
                df[f'MA{ma1}_{ma2}'] = df[ma1_col] - df[ma2_col]
        
        # 添加技術指標
        new_cols = {
            'kH-L': df['High'] - df['Low'],
            'kLength': klength,
            'ttlLine': ttlLine,
            'kUpper': kUpper,
            'kLower': kLower,
            'MACD': macd,
            'MACD_Signal': macd_signal,
            'MACD_Hist': macd_hist,
            'K': slowk,
            'D': slowd,
            'J': 3 * slowk - 2 * slowd,
            'RSI': talib.RSI(df['Close'], timeperiod=period),
            'VWAP': talib.SUM(df['Close'] * df['Volume'], timeperiod=14) / talib.SUM(df['Volume'], timeperiod=14),
            'pRange1': cInf(df['Close'].pct_change(periods=1, fill_method=None)),
            'pRange2': cInf(df['Close'].pct_change(periods=2, fill_method=None)),
            'vRange1': cInf(df['Volume'].pct_change(periods=1, fill_method=None)),
            'vRange2': cInf(df['Volume'].pct_change(periods=2, fill_method=None)),
            'DI+': plus_di,
            'DI-': minus_di,
            'ADX': talib.ADX(df['High'], df['Low'], df['Close'], timeperiod=period),
            'OBV': talib.OBV(df['Close'], df['Volume']),
            'OBVn': normalObv,
            'VP_Pattern': df['VP_Pattern'],
            'KD_Cross': df['KD_Cross'],
            'MACD_Cross': df['MACD_Cross'],
        }
        
        # 合併所有指標
        df = pd.concat([df, pd.DataFrame(new_cols)], axis=1)
        
        return df
    except Exception as e:
        print(f'計算技術指標錯誤: {str(e)}')
        raise e

def calculate_volume_price_pattern(df, volume_threshold=1.5, window=20):
    """計算量價配合指標"""
    try:
        # 計算成交量的相對強度
        df['volume_ma'] = df['Volume'].rolling(window=window).mean()
        df['volume_max'] = df['Volume'].rolling(window=window).max()
        
        # 分步驟計算條件，使用向量化操作
        volume_surge = ((df['Volume'] > df['volume_ma'] * volume_threshold) | 
                       (df['Volume'] > df['volume_max']))
        
        # 計算價格條件
        price_high = df['High'] > df['High'].rolling(window=window).max().shift(1)
        price_low = df['Low'] < df['Low'].rolling(window=window).min().shift(1)
        price_flat = ~(price_high | price_low)
        
        # 計算開盤和收盤價的強度
        price_strength = (df['Close'] - df['Open']) / df['Open']
        
        # 初始化 VP_Pattern
        df['VP_Pattern'] = 0
        
        # 使用 numpy.where 進行條件賦值
        df.loc[volume_surge & price_high, 'VP_Pattern'] = 2
        df.loc[volume_surge & price_low, 'VP_Pattern'] = -2
        df.loc[volume_surge & price_flat, 'VP_Pattern'] = 1
        
        # 放量且收紅/綠
        df.loc[volume_surge & (price_strength > 0), 'VP_Pattern'] += 1
        df.loc[volume_surge & (price_strength < 0), 'VP_Pattern'] -= 1
        
        return df
    except Exception as e:
        print(f'計算量價配合指標錯誤: {str(e)}')
        raise e

def calculate_price_patterns(df):
    """計算價格形態"""
    try:
        # 初始化指標
        df['D3'] = 0
        df['TD'] = 0
        
        # D3指標計算
        high_cond1 = df['Close'] > df['High'].shift(1)
        high_cond2 = df['Close'] > df['High'].shift(2)
        low_cond1 = df['Close'] < df['Low'].shift(1)
        low_cond2 = df['Close'] < df['Low'].shift(2)
        
        df.loc[high_cond1 & high_cond2, 'D3'] = 1
        df.loc[low_cond1 & low_cond2, 'D3'] = -1
        
        # TD指標計算
        td_up1 = df['Close'] > df['High'].shift(1)
        td_up2 = df['High'].shift(1) > df['High'].shift(2)
        td_down1 = df['Close'] < df['Low'].shift(1)
        td_down2 = df['Low'].shift(1) < df['Low'].shift(2)
        
        df.loc[td_up1 & td_up2, 'TD'] = 1
        df.loc[td_down1 & td_down2, 'TD'] = -1
        
        return df
    except Exception as e:
        print(f'計算價格形態錯誤: {str(e)}')
        raise e

def calculate_macd_indicators(df):
    """計算MACD相關指標"""
    try:
        # 計算MACD斜率
        df['MACD_slop'] = cInf(df['MACD'].pct_change(periods=1, fill_method=None))
        df['MACDSignal_slop'] = cInf(df['MACD_Signal'].pct_change(periods=1, fill_method=None))
        
        # 初始化信號列
        df['MACD_sign'] = 0
        df['MACDSignal_sign'] = 0
        
        # 使用向量化操作計算信號
        macd_cross_up = (df['MACD_slop'] >= 0) & (df['MACD_slop'].shift(1) < 0)
        macd_cross_down = (df['MACD_slop'] < 0) & (df['MACD_slop'].shift(1) >= 0)
        signal_cross_up = (df['MACDSignal_slop'] >= 0) & (df['MACDSignal_slop'].shift(1) < 0)
        signal_cross_down = (df['MACDSignal_slop'] < 0) & (df['MACDSignal_slop'].shift(1) >= 0)
        
        # 使用loc進行條件賦值
        df.loc[macd_cross_up, 'MACD_sign'] = 1
        df.loc[macd_cross_down, 'MACD_sign'] = -1
        df.loc[signal_cross_up, 'MACDSignal_sign'] = 1
        df.loc[signal_cross_down, 'MACDSignal_sign'] = -1
        
        return df
    except Exception as e:
        print(f'計算MACD指標錯誤: {str(e)}')
        raise e

def calculate_pivot_points(df):
    """計算關鍵價位（基於 D3 狀態變化和價格比較）"""
    try:
        # 確保日期按升序排序
        df = df.sort_values('Date').reset_index(drop=True)
 
        # 初始化關鍵價位（使用 .copy() 避免引用問題）
        df['last_high1'] = df['Close'].copy()
        df['last_high2'] = df['Close'].copy()
        df['last_low1'] = df['Close'].copy()
        df['last_low2'] = df['Close'].copy()


        # 使用loc進行賦值以避免SettingWithCopyWarning
        for i in range(1, len(df)):
            current_d3 = df.loc[i, 'D3']
            current_close = df.loc[i, 'Close']
            current_volume = df.loc[i, 'Volume']
            current_mv1 = df.loc[i, 'MV5']  # 使用MV5作為mv1
            
            # 記錄每次迭代的值
            # logger.info(f"\n處理第 {i} 行: Date: {df.loc[i, 'Date']} D3: {current_d3} Close: {current_close} Volume: {current_volume} MV5: {current_mv1}")
  

            # 首先複製前一期的值
            df.loc[i, ['last_high1', 'last_high2', 'last_low1', 'last_low2']] = df.loc[i-1, ['last_high1', 'last_high2', 'last_low1', 'last_low2']].values

            # 三盤突破且成交量大於等於mv1
            if current_d3 == 1 and current_volume >= current_mv1:
                # logger.info("檢測到三盤突破且成交量符合條件")
                df.loc[i, 'last_high2'] = df.loc[i-1, 'last_high1']
                df.loc[i, 'last_high1'] = current_close

            # 三盤跌破且成交量大於等於mv1
            elif current_d3 == -1 and current_volume >= current_mv1:
                # logger.info("檢測到三盤跌破且成交量符合條件")
                df.loc[i, 'last_low2'] = df.loc[i-1, 'last_low1']
                df.loc[i, 'last_low1'] = current_close

        # 最後檢查是否有空值
        null_count = df[['last_high1', 'last_high2', 'last_low1', 'last_low2']].isnull().sum()
        logger.info(f"空值統計:\n{null_count}")
        
        return df

    except Exception as e:
        logger.error(f"計算關鍵價位錯誤: {str(e)}", exc_info=True)
        raise

def clean_data(df):
    """數據清理"""
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.fillna(0)
    return df

def min_max_normalize(data, new_min=-100, new_max=100):
    """最小最大標準化"""
    data_min = np.min(data)
    data_max = np.max(data)
    normalized_data = (data - data_min) / (data_max - data_min) * (new_max - new_min) + new_min
    return normalized_data

def normalize(_src, _min, _max):
    """自定義標準化"""
    _historicMin = 10e10
    _historicMax = -10e10
    _historicMin = min(nvl(_src, _historicMin), _historicMin)
    _historicMax = max(nvl(_src, _historicMax), _historicMax)
    return _min + (_max - _min) * (_src - _historicMin) / max(_historicMax - _historicMin, 10e-10)

def nvl(x, y):
    """空值處理"""
    if x is None:
        return y
    else:
        return x

def cInf(x):
    """處理無窮值"""
    x = x.replace([np.inf, -np.inf], np.nan)
    return x.fillna(0)

def sign(x):
    """符號函數"""
    return np.sign(x)

# def getTickerClose(ticker):
#     """獲取股票收盤價"""
#     df = pd.read_csv(f'{dir_path}/{ticker}.csv')
#     return df[['Date','Close']].reset_index(drop=True)

# if __name__ == '__main__':
#     ticker = '2317'
#     df = pd.read_csv(f'Data/{ticker}.csv', parse_dates=['Date'])
#     df = df[df['Date'] >= pd.to_datetime('2023-02-01')]
#     df = Analysis(df)
#     print(df)

