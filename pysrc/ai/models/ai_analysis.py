from extensions import db
import uuid
from typing import Optional
from datetime import datetime, timedelta

class MovingAvgConfig(db.Model):
    """移動平均配置表"""
    __tablename__ = 'moving_avg_config'
    
    config_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    mav_type = db.Column(db.String(2), nullable=False, comment='均線類型')
    group_idx = db.Column(db.Integer, nullable=False, comment='組別索引')
    period = db.Column(db.Integer, nullable=False, comment='週期值')
    matype = db.Column(db.Integer, nullable=False, comment='均線類型，0:Simple, 1:Exponential, 2:Weighted, 3:Volume Adjusted, 4:VWAP')
    activate = db.Column(db.Integer, default=1, comment='是否啟用 (1:啟用, 0:停用)')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='創建時間')
    
    __table_args__ = (
        db.UniqueConstraint('mav_type', 'group_idx', name='idx_type_group'),
    )

class StockAnalysis(db.Model):
    """股票技術分析表"""
    __tablename__ = 'stock_analysis'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    ticker = db.Column(db.String(10), nullable=False, comment='股票代碼')
    date = db.Column(db.Date, nullable=False, comment='交易日期')
    
    # OHLCV
    open = db.Column(db.Numeric(10,2), comment='開盤價')
    high = db.Column(db.Numeric(10,2), comment='最高價')
    low = db.Column(db.Numeric(10,2), comment='最低價')
    close = db.Column(db.Numeric(10,2), comment='收盤價')
    volume = db.Column(db.BigInteger, comment='成交量')
    
    # MA值和斜率
    ma1 = db.Column(db.Numeric(10,4), comment='MA組1')
    ma1_slope = db.Column(db.Numeric(10,4), comment='MA組1斜率')
    ma2 = db.Column(db.Numeric(10,4), comment='MA組2')
    ma2_slope = db.Column(db.Numeric(10,4), comment='MA組2斜率')
    ma3 = db.Column(db.Numeric(10,4), comment='MA組3')
    ma3_slope = db.Column(db.Numeric(10,4), comment='MA組3斜率')
    ma4 = db.Column(db.Numeric(10,4), comment='MA組4')
    ma4_slope = db.Column(db.Numeric(10,4), comment='MA組4斜率')
    ma5 = db.Column(db.Numeric(10,4), comment='MA組5')
    ma5_slope = db.Column(db.Numeric(10,4), comment='MA組5斜率')
    ma6 = db.Column(db.Numeric(10,4), comment='MA組6')
    ma6_slope = db.Column(db.Numeric(10,4), comment='MA組6斜率')
    ma7 = db.Column(db.Numeric(10,4), comment='MA組7')
    ma7_slope = db.Column(db.Numeric(10,4), comment='MA組7斜率')
    ma8 = db.Column(db.Numeric(10,4), comment='MA組8')
    ma8_slope = db.Column(db.Numeric(10,4), comment='MA組8斜率')
    ma9 = db.Column(db.Numeric(10,4), comment='MA組9')
    ma9_slope = db.Column(db.Numeric(10,4), comment='MA組9斜率')
    ma10 = db.Column(db.Numeric(10,4), comment='MA組10')
    ma10_slope = db.Column(db.Numeric(10,4), comment='MA組10斜率')
    
    # MV值和斜率
    mv1 = db.Column(db.Numeric(20,4), comment='MV組1')
    mv1_slope = db.Column(db.Numeric(10,4), comment='MV組1斜率')
    mv2 = db.Column(db.Numeric(20,4), comment='MV組2')
    mv2_slope = db.Column(db.Numeric(10,4), comment='MV組2斜率')
    mv3 = db.Column(db.Numeric(20,4), comment='MV組3')
    mv3_slope = db.Column(db.Numeric(10,4), comment='MV組3斜率')
    mv4 = db.Column(db.Numeric(20,4), comment='MV組4')
    mv4_slope = db.Column(db.Numeric(10,4), comment='MV組4斜率')
    mv5 = db.Column(db.Numeric(20,4), comment='MV組5')
    mv5_slope = db.Column(db.Numeric(10,4), comment='MV組5斜率')
    
    # 波動率指標
    atr = db.Column(db.Numeric(10,4), comment='ATR指標')
    atr_change = db.Column(db.Numeric(10,4), comment='ATR變化率')
    bb_upper = db.Column(db.Numeric(10,4), comment='布林帶上軌')
    bb_middle = db.Column(db.Numeric(10,4), comment='布林帶中軌')
    bb_lower = db.Column(db.Numeric(10,4), comment='布林帶下軌')
    bb_width = db.Column(db.Numeric(10,4), comment='布林帶寬度')
    
    # 市場情緒指標
    williams_r = db.Column(db.Numeric(10,4), comment='威廉指標')
    cci = db.Column(db.Numeric(10,4), comment='順勢指標')
    
    # 動量指標
    roc = db.Column(db.Numeric(10,4), comment='變動率')
    ppo = db.Column(db.Numeric(10,4), comment='百分比價格震盪指標')
    momentum = db.Column(db.Numeric(10,4), comment='動量指標')
    
    # 價格結構指標
    hl_ratio = db.Column(db.Numeric(10,4), comment='高低點比率')
    gap = db.Column(db.Numeric(10,4), comment='跳空缺口')
    gap_percent = db.Column(db.Numeric(10,4), comment='缺口百分比')
    
    # 成交量結構指標
    volume_concentration = db.Column(db.Numeric(20,4), comment='量能集中度')
    volume_force = db.Column(db.Numeric(20,4), comment='量能力度')
    volume_force_ma = db.Column(db.Numeric(20,4), comment='量能力度均線')
    
    # 趨勢強度指標
    adx = db.Column(db.Numeric(10,4), comment='ADX指標')
    trend_strength = db.Column(db.Numeric(10,4), comment='趨勢強度')
    ma_divergence = db.Column(db.Numeric(10,4), comment='均線偏離度')
    
    # 多週期RSI
    rsi_5 = db.Column(db.Numeric(10,4), comment='5日RSI')
    rsi_14 = db.Column(db.Numeric(10,4), comment='14日RSI')
    rsi_divergence = db.Column(db.Numeric(10,4), comment='RSI背離')
    
    # 價格型態識別
    cdl_engulfing = db.Column(db.SmallInteger, comment='吞沒形態')
    cdl_hammer = db.Column(db.SmallInteger, comment='錘子線')
    cdl_shooting_star = db.Column(db.SmallInteger, comment='流星線')
    
    # 技術指標
    rsi = db.Column(db.Numeric(10,4), comment='RSI')
    k = db.Column(db.Numeric(10,4), comment='KD指標K值')
    d = db.Column(db.Numeric(10,4), comment='KD指標D值')
    j = db.Column(db.Numeric(10,4), comment='KD指標J值')
    kd_cross = db.Column(db.SmallInteger, comment='KD交叉')
    macd = db.Column(db.Numeric(10,4), comment='MACD')
    macd_signal = db.Column(db.Numeric(10,4), comment='MACD信號線')
    macd_hist = db.Column(db.Numeric(10,4), comment='MACD柱狀圖')
    macd_slope = db.Column(db.Numeric(10,4), comment='MACD斜率')
    macd_cross = db.Column(db.SmallInteger, comment='MACD交叉')

    di_plus = db.Column(db.Numeric(10,4), comment='DI+')
    di_minus = db.Column(db.Numeric(10,4), comment='DI-')
    obv = db.Column(db.Numeric(20,4), comment='OBV')
    obv_norm = db.Column(db.Numeric(20,4), comment='標準化OBV')
    
    # K線形態
    k_length = db.Column(db.Numeric(10,4), comment='K線實體長度')
    k_upper = db.Column(db.Numeric(10,4), comment='上影線比例')
    k_lower = db.Column(db.Numeric(10,4), comment='下影線比例')
    
    # 價格形態
    d3_pattern = db.Column(db.SmallInteger, comment='三日突破模式')
    td_pattern = db.Column(db.SmallInteger, comment='頭頭高/低模式')
    vp_pattern = db.Column(db.SmallInteger, comment='量價配合模式')
    
    # 關鍵價位
    last_high1 = db.Column(db.Numeric(10,2), comment='最近高點1')
    last_high2 = db.Column(db.Numeric(10,2), comment='最近高點2')
    last_low1 = db.Column(db.Numeric(10,2), comment='最近低點1')
    last_low2 = db.Column(db.Numeric(10,2), comment='最近低點2')
    bar_qty = db.Column(db.Integer, comment='距離高低點的週期數量')
    
    created_at = db.Column(db.DateTime, default=datetime.now, comment='創建時間')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新時間')
    
    __table_args__ = (
        db.UniqueConstraint('ticker', 'date', name='idx_ticker_date'),
        db.Index('idx_date', 'date'),
    )

    def to_dict(self):
        """将 StockAnalysis 对象转换为字典"""
        return {
            'id': self.id,
            'ticker': self.ticker,
            'date': str(self.date),  # 将日期转换为字符串
            'open': float(self.open) if self.open is not None else None,
            'high': float(self.high) if self.high is not None else None,
            'low': float(self.low) if self.low is not None else None,
            'close': float(self.close) if self.close is not None else None,
            'volume': self.volume,
            'ma1': float(self.ma1) if self.ma1 is not None else None,
            'ma1_slope': float(self.ma1_slope) if self.ma1_slope is not None else None,
            'ma2': float(self.ma2) if self.ma2 is not None else None,
            'ma2_slope': float(self.ma2_slope) if self.ma2_slope is not None else None,
            'ma3': float(self.ma3) if self.ma3 is not None else None,
            'ma3_slope': float(self.ma3_slope) if self.ma3_slope is not None else None,
            'ma4': float(self.ma4) if self.ma4 is not None else None,
            'ma4_slope': float(self.ma4_slope) if self.ma4_slope is not None else None,
            'ma5': float(self.ma5) if self.ma5 is not None else None,
            'ma5_slope': float(self.ma5_slope) if self.ma5_slope is not None else None,
            'ma6': float(self.ma6) if self.ma6 is not None else None,
            'ma6_slope': float(self.ma6_slope) if self.ma6_slope is not None else None,
            'ma7': float(self.ma7) if self.ma7 is not None else None,
            'ma7_slope': float(self.ma7_slope) if self.ma7_slope is not None else None,
            'ma8': float(self.ma8) if self.ma8 is not None else None,
            'ma8_slope': float(self.ma8_slope) if self.ma8_slope is not None else None,
            'ma9': float(self.ma9) if self.ma9 is not None else None,
            'ma9_slope': float(self.ma9_slope) if self.ma9_slope is not None else None,
            'ma10': float(self.ma10) if self.ma10 is not None else None,
            'ma10_slope': float(self.ma10_slope) if self.ma10_slope is not None else None,
            'mv1': float(self.mv1) if self.mv1 is not None else None,
            'mv1_slope': float(self.mv1_slope) if self.mv1_slope is not None else None,
            'mv2': float(self.mv2) if self.mv2 is not None else None,
            'mv2_slope': float(self.mv2_slope) if self.mv2_slope is not None else None,
            'mv3': float(self.mv3) if self.mv3 is not None else None,
            'mv3_slope': float(self.mv3_slope) if self.mv3_slope is not None else None,
            'mv4': float(self.mv4) if self.mv4 is not None else None,
            'mv4_slope': float(self.mv4_slope) if self.mv4_slope is not None else None,
            'mv5': float(self.mv5) if self.mv5 is not None else None,
            'mv5_slope': float(self.mv5_slope) if self.mv5_slope is not None else None,
            'atr': float(self.atr) if self.atr is not None else None,
            'atr_change': float(self.atr_change) if self.atr_change is not None else None,
            'bb_upper': float(self.bb_upper) if self.bb_upper is not None else None,
            'bb_middle': float(self.bb_middle) if self.bb_middle is not None else None,
            'bb_lower': float(self.bb_lower) if self.bb_lower is not None else None,
            'bb_width': float(self.bb_width) if self.bb_width is not None else None,
            'williams_r': float(self.williams_r) if self.williams_r is not None else None,
            'cci': float(self.cci) if self.cci is not None else None,
            'roc': float(self.roc) if self.roc is not None else None,
            'ppo': float(self.ppo) if self.ppo is not None else None,
            'momentum': float(self.momentum) if self.momentum is not None else None,
            'hl_ratio': float(self.hl_ratio) if self.hl_ratio is not None else None,
            'gap': float(self.gap) if self.gap is not None else None,
            'gap_percent': float(self.gap_percent) if self.gap_percent is not None else None,
            'volume_concentration': float(self.volume_concentration) if self.volume_concentration is not None else None,
            'volume_force': float(self.volume_force) if self.volume_force is not None else None,
            'volume_force_ma': float(self.volume_force_ma) if self.volume_force_ma is not None else None,
            'adx': float(self.adx) if self.adx is not None else None,
            'trend_strength': float(self.trend_strength) if self.trend_strength is not None else None,
            'ma_divergence': float(self.ma_divergence) if self.ma_divergence is not None else None,
            'rsi_5': float(self.rsi_5) if self.rsi_5 is not None else None,
            'rsi_14': float(self.rsi_14) if self.rsi_14 is not None else None,
            'rsi_divergence': float(self.rsi_divergence) if self.rsi_divergence is not None else None,
            'cdl_engulfing': self.cdl_engulfing,
            'cdl_hammer': self.cdl_hammer,
            'cdl_shooting_star': self.cdl_shooting_star,
            'rsi': float(self.rsi) if self.rsi is not None else None,
            'k': float(self.k) if self.k is not None else None,
            'd': float(self.d) if self.d is not None else None,
            'j': float(self.j) if self.j is not None else None,
            'kd_cross': self.kd_cross,
            'macd': float(self.macd) if self.macd is not None else None,
            'macd_signal': float(self.macd_signal) if self.macd_signal is not None else None,
            'macd_hist': float(self.macd_hist) if self.macd_hist is not None else None,
            'macd_slope': float(self.macd_slope) if self.macd_slope is not None else None,
            'macd_cross': self.macd_cross,
            'di_plus': float(self.di_plus) if self.di_plus is not None else None,
            'di_minus': float(self.di_minus) if self.di_minus is not None else None,
            'obv': float(self.obv) if self.obv is not None else None,
            'obv_norm': float(self.obv_norm) if self.obv_norm is not None else None,
            'k_length': float(self.k_length) if self.k_length is not None else None,
            'k_upper': float(self.k_upper) if self.k_upper is not None else None,
            'k_lower': float(self.k_lower) if self.k_lower is not None else None,
            'd3_pattern': self.d3_pattern,
            'td_pattern': self.td_pattern,
            'vp_pattern': self.vp_pattern,
            'last_high1': float(self.last_high1) if self.last_high1 is not None else None,
            'last_high2': float(self.last_high2) if self.last_high2 is not None else None,
            'last_low1': float(self.last_low1) if self.last_low1 is not None else None,
            'last_low2': float(self.last_low2) if self.last_low2 is not None else None,
            'bar_qty': self.bar_qty,
            'created_at': str(self.created_at),  # 将日期转换为字符串
            'updated_at': str(self.updated_at),  # 将日期转换为字符串
        }

class StockAnalysisNorm(db.Model):
    """股票技術分析標準化數據表（修正版，支持高精度小數）"""
    __tablename__ = 'stock_analysis_norm'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    ticker = db.Column(db.String(10), nullable=False, comment='股票代碼')
    date = db.Column(db.Date, nullable=False, comment='交易日期')
    
    # OHLCV 原始數據
    open = db.Column(db.Numeric(10,2), comment='開盤價')
    high = db.Column(db.Numeric(10,2), comment='最高價')
    low = db.Column(db.Numeric(10,2), comment='最低價')
    close = db.Column(db.Numeric(10,2), comment='收盤價')
    volume = db.Column(db.BigInteger, comment='成交量')
    
    # 價格指標標準化
    open_norm = db.Column(db.Numeric(20,16), comment='開盤價標準化')
    high_norm = db.Column(db.Numeric(20,16), comment='最高價標準化')
    low_norm = db.Column(db.Numeric(20,16), comment='最低價標準化')
    close_norm = db.Column(db.Numeric(20,16), comment='收盤價標準化')
    ma1_norm = db.Column(db.Numeric(20,16), comment='MA1標準化')
    ma2_norm = db.Column(db.Numeric(20,16), comment='MA2標準化')
    ma3_norm = db.Column(db.Numeric(20,16), comment='MA3標準化')
    ma4_norm = db.Column(db.Numeric(20,16), comment='MA4標準化')
    ma5_norm = db.Column(db.Numeric(20,16), comment='MA5標準化')
    ma6_norm = db.Column(db.Numeric(20,16), comment='MA6標準化')
    ma7_norm = db.Column(db.Numeric(20,16), comment='MA7標準化')
    ma8_norm = db.Column(db.Numeric(20,16), comment='MA8標準化')
    ma9_norm = db.Column(db.Numeric(20,16), comment='MA9標準化')
    ma10_norm = db.Column(db.Numeric(20,16), comment='MA10標準化')
    rsi_norm = db.Column(db.Numeric(20,16), comment='RSI標準化')
    j_norm = db.Column(db.Numeric(20,16), comment='J值標準化')
    d_norm = db.Column(db.Numeric(20,16), comment='D值標準化')
    k_norm = db.Column(db.Numeric(20,16), comment='K值標準化')
    di_plus_norm = db.Column(db.Numeric(20,16), comment='DI+標準化')
    di_minus_norm = db.Column(db.Numeric(20,16), comment='DI-標準化')
    bb_lower_norm = db.Column(db.Numeric(20,16), comment='布林下軌標準化')
    bb_upper_norm = db.Column(db.Numeric(20,16), comment='布林上軌標準化')
    bb_middle_norm = db.Column(db.Numeric(20,16), comment='布林中軌標準化')
    cci_norm = db.Column(db.Numeric(20,16), comment='CCI標準化')
    last_high1_norm = db.Column(db.Numeric(20,16), comment='最近高點1標準化')
    last_high2_norm = db.Column(db.Numeric(20,16), comment='最近高點2標準化')
    last_low1_norm = db.Column(db.Numeric(20,16), comment='最近低點1標準化')
    last_low2_norm = db.Column(db.Numeric(20,16), comment='最近低點2標準化')
    
    # 成交量指標標準化
    volume_norm = db.Column(db.Numeric(20,16), comment='成交量標準化')
    mv1_norm = db.Column(db.Numeric(20,16), comment='MV1標準化')
    mv2_norm = db.Column(db.Numeric(20,16), comment='MV2標準化')
    mv3_norm = db.Column(db.Numeric(20,16), comment='MV3標準化')
    mv4_norm = db.Column(db.Numeric(20,16), comment='MV4標準化')
    mv5_norm = db.Column(db.Numeric(20,16), comment='MV5標準化')
    volume_force_norm = db.Column(db.Numeric(20,16), comment='量能力度標準化')
    volume_force_ma_norm = db.Column(db.Numeric(20,16), comment='量能力度均線標準化')
    obv_norm = db.Column(db.Numeric(20,16), comment='OBV標準化')
    
    # 比例指標標準化
    ma1_slope_norm = db.Column(db.Numeric(20,16), comment='MA1斜率標準化')
    ma2_slope_norm = db.Column(db.Numeric(20,16), comment='MA2斜率標準化')
    ma3_slope_norm = db.Column(db.Numeric(20,16), comment='MA3斜率標準化')
    ma4_slope_norm = db.Column(db.Numeric(20,16), comment='MA4斜率標準化')
    ma5_slope_norm = db.Column(db.Numeric(20,16), comment='MA5斜率標準化')
    ma6_slope_norm = db.Column(db.Numeric(20,16), comment='MA6斜率標準化')
    ma7_slope_norm = db.Column(db.Numeric(20,16), comment='MA7斜率標準化')
    ma8_slope_norm = db.Column(db.Numeric(20,16), comment='MA8斜率標準化')
    ma9_slope_norm = db.Column(db.Numeric(20,16), comment='MA9斜率標準化')
    ma10_slope_norm = db.Column(db.Numeric(20,16), comment='MA10斜率標準化')
    mv1_slope_norm = db.Column(db.Numeric(20,16), comment='MV1斜率標準化')
    mv2_slope_norm = db.Column(db.Numeric(20,16), comment='MV2斜率標準化')
    mv3_slope_norm = db.Column(db.Numeric(20,16), comment='MV3斜率標準化')
    mv4_slope_norm = db.Column(db.Numeric(20,16), comment='MV4斜率標準化')
    mv5_slope_norm = db.Column(db.Numeric(20,16), comment='MV5斜率標準化')
    atr_norm = db.Column(db.Numeric(20,16), comment='ATR標準化')
    atr_change_norm = db.Column(db.Numeric(20,16), comment='ATR變化率標準化')
    bb_width_norm = db.Column(db.Numeric(20,16), comment='布林帶寬度標準化')
    hl_ratio_norm = db.Column(db.Numeric(20,16), comment='高低點比率標準化')
    gap_percent_norm = db.Column(db.Numeric(20,16), comment='缺口百分比標準化')
    trend_strength_norm = db.Column(db.Numeric(20,16), comment='趨勢強度標準化')
    ma_divergence_norm = db.Column(db.Numeric(20,16), comment='均線偏離度標準化')
    
    # 技術指標標準化
    volume_concentration_norm = db.Column(db.Numeric(20,16), comment='量能集中度標準化')
    momentum_norm = db.Column(db.Numeric(20,16), comment='動量標準化')
    gap_norm = db.Column(db.Numeric(20,16), comment='跳空缺口標準化')
    roc_norm = db.Column(db.Numeric(20,16), comment='變動率標準化')
    ppo_norm = db.Column(db.Numeric(20,16), comment='價格震盪指標標準化')
    williams_r_norm = db.Column(db.Numeric(20,16), comment='威廉指標標準化')
    adx_norm = db.Column(db.Numeric(20,16), comment='ADX標準化')
    rsi_5_norm = db.Column(db.Numeric(20,16), comment='RSI5標準化')
    rsi_14_norm = db.Column(db.Numeric(20,16), comment='RSI14標準化')
    macd_norm = db.Column(db.Numeric(20,16), comment='MACD標準化')
    macd_signal_norm = db.Column(db.Numeric(20,16), comment='MACD信號線標準化')
    macd_hist_norm = db.Column(db.Numeric(20,16), comment='MACD柱狀圖標準化')
    
    # 類別數據（不標準化）
    kd_cross = db.Column(db.SmallInteger, comment='KD交叉')
    d3_pattern = db.Column(db.SmallInteger, comment='三日突破模式')
    td_pattern = db.Column(db.SmallInteger, comment='頭頭高/低模式')
    vp_pattern = db.Column(db.SmallInteger, comment='量價配合模式')
    macd_cross = db.Column(db.SmallInteger, comment='MACD交叉')
    
    created_at = db.Column(db.DateTime, default=datetime.now, comment='創建時間')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新時間')
    
    __table_args__ = (
        db.UniqueConstraint('ticker', 'date', name='idx_ticker_date_norm'),
        db.Index('idx_date_norm', 'date'),
    )

    def to_dict(self):
        """將 StockAnalysisNorm 對象轉換為字典"""
        return {
            'id': self.id,
            'ticker': self.ticker,
            'date': str(self.date),
            
            # OHLCV 原始數據
            'open': float(self.open) if self.open is not None else None,
            'high': float(self.high) if self.high is not None else None,
            'low': float(self.low) if self.low is not None else None,
            'close': float(self.close) if self.close is not None else None,
            'volume': self.volume,
            
            # 價格指標標準化
            'open_norm': float(self.open_norm) if self.open_norm is not None else None,
            'high_norm': float(self.high_norm) if self.high_norm is not None else None,
            'low_norm': float(self.low_norm) if self.low_norm is not None else None,
            'close_norm': float(self.close_norm) if self.close_norm is not None else None,
            'ma1_norm': float(self.ma1_norm) if self.ma1_norm is not None else None,
            'ma2_norm': float(self.ma2_norm) if self.ma2_norm is not None else None,
            'ma3_norm': float(self.ma3_norm) if self.ma3_norm is not None else None,
            'ma4_norm': float(self.ma4_norm) if self.ma4_norm is not None else None,
            'ma5_norm': float(self.ma5_norm) if self.ma5_norm is not None else None,
            'ma6_norm': float(self.ma6_norm) if self.ma6_norm is not None else None,
            'ma7_norm': float(self.ma7_norm) if self.ma7_norm is not None else None,
            'ma8_norm': float(self.ma8_norm) if self.ma8_norm is not None else None,
            'ma9_norm': float(self.ma9_norm) if self.ma9_norm is not None else None,
            'ma10_norm': float(self.ma10_norm) if self.ma10_norm is not None else None,
            'rsi_norm': float(self.rsi_norm) if self.rsi_norm is not None else None,
            'j_norm': float(self.j_norm) if self.j_norm is not None else None,
            'd_norm': float(self.d_norm) if self.d_norm is not None else None,
            'k_norm': float(self.k_norm) if self.k_norm is not None else None,
            'di_plus_norm': float(self.di_plus_norm) if self.di_plus_norm is not None else None,
            'di_minus_norm': float(self.di_minus_norm) if self.di_minus_norm is not None else None,
            'bb_lower_norm': float(self.bb_lower_norm) if self.bb_lower_norm is not None else None,
            'bb_upper_norm': float(self.bb_upper_norm) if self.bb_upper_norm is not None else None,
            'bb_middle_norm': float(self.bb_middle_norm) if self.bb_middle_norm is not None else None,
            'cci_norm': float(self.cci_norm) if self.cci_norm is not None else None,
            'last_high1_norm': float(self.last_high1_norm) if self.last_high1_norm is not None else None,
            'last_high2_norm': float(self.last_high2_norm) if self.last_high2_norm is not None else None,
            'last_low1_norm': float(self.last_low1_norm) if self.last_low1_norm is not None else None,
            'last_low2_norm': float(self.last_low2_norm) if self.last_low2_norm is not None else None,
            
            # 成交量指標標準化
            'volume_norm': float(self.volume_norm) if self.volume_norm is not None else None,
            'mv1_norm': float(self.mv1_norm) if self.mv1_norm is not None else None,
            'mv2_norm': float(self.mv2_norm) if self.mv2_norm is not None else None,
            'mv3_norm': float(self.mv3_norm) if self.mv3_norm is not None else None,
            'mv4_norm': float(self.mv4_norm) if self.mv4_norm is not None else None,
            'mv5_norm': float(self.mv5_norm) if self.mv5_norm is not None else None,
            'volume_force_norm': float(self.volume_force_norm) if self.volume_force_norm is not None else None,
            'volume_force_ma_norm': float(self.volume_force_ma_norm) if self.volume_force_ma_norm is not None else None,
            'obv_norm': float(self.obv_norm) if self.obv_norm is not None else None,
            
            # 比例指標標準化
            'ma1_slope_norm': float(self.ma1_slope_norm) if self.ma1_slope_norm is not None else None,
            'ma2_slope_norm': float(self.ma2_slope_norm) if self.ma2_slope_norm is not None else None,
            'ma3_slope_norm': float(self.ma3_slope_norm) if self.ma3_slope_norm is not None else None,
            'ma4_slope_norm': float(self.ma4_slope_norm) if self.ma4_slope_norm is not None else None,
            'ma5_slope_norm': float(self.ma5_slope_norm) if self.ma5_slope_norm is not None else None,
            'ma6_slope_norm': float(self.ma6_slope_norm) if self.ma6_slope_norm is not None else None,
            'ma7_slope_norm': float(self.ma7_slope_norm) if self.ma7_slope_norm is not None else None,
            'ma8_slope_norm': float(self.ma8_slope_norm) if self.ma8_slope_norm is not None else None,
            'ma9_slope_norm': float(self.ma9_slope_norm) if self.ma9_slope_norm is not None else None,
            'ma10_slope_norm': float(self.ma10_slope_norm) if self.ma10_slope_norm is not None else None,
            'mv1_slope_norm': float(self.mv1_slope_norm) if self.mv1_slope_norm is not None else None,
            'mv2_slope_norm': float(self.mv2_slope_norm) if self.mv2_slope_norm is not None else None,
            'mv3_slope_norm': float(self.mv3_slope_norm) if self.mv3_slope_norm is not None else None,
            'mv4_slope_norm': float(self.mv4_slope_norm) if self.mv4_slope_norm is not None else None,
            'mv5_slope_norm': float(self.mv5_slope_norm) if self.mv5_slope_norm is not None else None,
            'atr_norm': float(self.atr_norm) if self.atr_norm is not None else None,
            'atr_change_norm': float(self.atr_change_norm) if self.atr_change_norm is not None else None,
            'bb_width_norm': float(self.bb_width_norm) if self.bb_width_norm is not None else None,
            'hl_ratio_norm': float(self.hl_ratio_norm) if self.hl_ratio_norm is not None else None,
            'gap_percent_norm': float(self.gap_percent_norm) if self.gap_percent_norm is not None else None,
            'trend_strength_norm': float(self.trend_strength_norm) if self.trend_strength_norm is not None else None,
            'ma_divergence_norm': float(self.ma_divergence_norm) if self.ma_divergence_norm is not None else None,
            
            # 技術指標標準化
            'volume_concentration_norm': float(self.volume_concentration_norm) if self.volume_concentration_norm is not None else None,
            'momentum_norm': float(self.momentum_norm) if self.momentum_norm is not None else None,
            'gap_norm': float(self.gap_norm) if self.gap_norm is not None else None,
            'roc_norm': float(self.roc_norm) if self.roc_norm is not None else None,
            'ppo_norm': float(self.ppo_norm) if self.ppo_norm is not None else None,
            'williams_r_norm': float(self.williams_r_norm) if self.williams_r_norm is not None else None,
            'adx_norm': float(self.adx_norm) if self.adx_norm is not None else None,
            'rsi_5_norm': float(self.rsi_5_norm) if self.rsi_5_norm is not None else None,
            'rsi_14_norm': float(self.rsi_14_norm) if self.rsi_14_norm is not None else None,
            'macd_norm': float(self.macd_norm) if self.macd_norm is not None else None,
            'macd_signal_norm': float(self.macd_signal_norm) if self.macd_signal_norm is not None else None,
            'macd_hist_norm': float(self.macd_hist_norm) if self.macd_hist_norm is not None else None,
            
            # 類別數據（不標準化）
            'kd_cross': self.kd_cross,
            'd3_pattern': self.d3_pattern,
            'td_pattern': self.td_pattern,
            'vp_pattern': self.vp_pattern,
            'macd_cross': self.macd_cross,
            
            # 時間戳
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at)
        }