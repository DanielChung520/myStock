'''
 連接的路由：analysis_routes
'''
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta
from sqlalchemy import desc
from extensions import db
from ai.models.ai_analysis import MovingAvgConfig, StockAnalysis
from ai.models.stock import Ticker
from proc.mlAnalysis_v8 import Analysis
from ai.stk_service import StockListService
import pandas as pd
import logging
import numpy as np
from services.task_service import TaskService


logger = logging.getLogger(__name__)

class AiAnalysysService:
    # 存储需要停止的任务ID列表
    _stop_task_ids = set()
    _rl_trainer = None  # 添加 RL 訓練器實例存儲
    
    @classmethod
    def set_rl_trainer(cls, trainer):
        """設置 RL 訓練器實例"""
        cls._rl_trainer = trainer
    
    @classmethod
    def get_rl_trainer(cls):
        """獲取 RL 訓練器實例"""
        return cls._rl_trainer
    
    @property
    def rl_trainer(self):
        """獲取 RL 訓練器實例的屬性訪問器"""
        return self._rl_trainer
    
    @staticmethod
    def stop_task(task_id: str) -> bool:
        """标记任务需要停止
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否成功设置停止标志
        """
        logger.info(f"标记任务需要停止: {task_id}")
        # 檢查是否是 RL 訓練任務
        if AiAnalysysService._rl_trainer and AiAnalysysService._rl_trainer.task_id == task_id:
            logger.info(f"停止 RL 訓練任務: {task_id}")
            AiAnalysysService._rl_trainer.stop_training()
            return True
            
        AiAnalysysService._stop_task_ids.add(task_id)
        return True
    
    @staticmethod
    def should_stop_task(task_id: str) -> bool:
        """检查任务是否应该停止
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否应该停止任务
        """
        return task_id in AiAnalysysService._stop_task_ids
    
    @staticmethod
    def create_moving_avg_config(mav_type: str, group_idx: int, period: int, matype: int = 0, activate: int = 1) -> MovingAvgConfig:
        """創建移動平均配置
        
        Args:
            mav_type: 均線類型 (MA/MV)
            group_idx: 組別索引
            period: 週期值
            matype: 均線類型，0:Simple, 1:Exponential, 2:Weighted, 3:Volume Adjusted, 4:VWAP
            activate: 是否啟用 (1:啟用, 0:停用)
            
        Returns:
            MovingAvgConfig: 創建的配置對象
        """
        config = MovingAvgConfig(
            mav_type=mav_type,
            group_idx=group_idx,
            period=period,
            matype=matype,
            activate=activate
        )
        db.session.add(config)
        db.session.commit()
        return config

    @staticmethod
    def get_moving_avg_config(config_id: Optional[int] = None) -> Union[MovingAvgConfig, List[MovingAvgConfig]]:
        """獲取移動平均配置
        
        Args:
            config_id: 配置ID，如果為None則返回所有配置
            
        Returns:
            Union[MovingAvgConfig, List[MovingAvgConfig]]: 配置對象或配置列表
        """
        if config_id:
            return MovingAvgConfig.query.get(config_id)
        return MovingAvgConfig.query.all()

    @staticmethod
    def update_moving_avg_config(config_id: int, data: Dict[str, Any]) -> Optional[MovingAvgConfig]:
        """更新移動平均配置
        
        Args:
            config_id: 配置ID
            data: 要更新的數據
            
        Returns:
            Optional[MovingAvgConfig]: 更新後的配置對象，如果配置不存在則返回None
        """
        config = MovingAvgConfig.query.get(config_id)
        if config:
            for key, value in data.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            db.session.commit()
        return config

    @staticmethod
    def delete_moving_avg_config(config_id: Optional[int] = None) -> int:
        """刪除移動平均配置
        
        Args:
            config_id: 配置ID，如果為None則刪除所有配置
            
        Returns:
            int: 刪除的配置數量
        """
        if config_id:
            config = MovingAvgConfig.query.get(config_id)
            if config:
                db.session.delete(config)
                db.session.commit()
                return 1
            return 0
        else:
            count = MovingAvgConfig.query.count()
            MovingAvgConfig.query.delete()
            db.session.commit()
            return count

    @staticmethod
    def create_stock_analysis(data: Dict[str, Any]) -> StockAnalysis:
        """創建股票技術分析記錄"""
        analysis = StockAnalysis(**data)
        db.session.add(analysis)
        db.session.commit()
        return analysis

    @staticmethod
    def batch_create_stock_analysis(data_list: List[Dict[str, Any]]) -> List[StockAnalysis]:
        """批量創建股票技術分析記錄"""
        analyses = [StockAnalysis(**data) for data in data_list]
        db.session.bulk_save_objects(analyses)
        db.session.commit()
        return analyses

    @staticmethod
    def get_stock_analysis(
        ticker: Optional[str] = None,
        days: int = 1000,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[StockAnalysis]:
        """獲取股票技術分析記錄
        
        Args:
            ticker: 股票代碼，如果為None則查詢所有股票
            days: 查詢天數，默認為100天
            start_date: 開始日期
            end_date: 結束日期
        """
        query = StockAnalysis.query
        
        if ticker:
            query = query.filter(StockAnalysis.ticker == ticker)
            
        if not start_date and not end_date:
            # 如果沒有指定日期範圍，則使用days參數
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
        if start_date:
            query = query.filter(StockAnalysis.date >= start_date)
        if end_date:
            query = query.filter(StockAnalysis.date <= end_date)
            
        return query.order_by(desc(StockAnalysis.date)).all()

    @staticmethod
    def get_latest_stock_analysis(ticker: str) -> Optional[StockAnalysis]:
        """獲取指定股票的最新技術分析記錄"""
        return StockAnalysis.query.filter(
            StockAnalysis.ticker == ticker
        ).order_by(desc(StockAnalysis.date)).first()

    @staticmethod
    def update_stock_analysis(analysis_id: int, data: Dict[str, Any]) -> Optional[StockAnalysis]:
        """更新股票技術分析記錄"""
        analysis = StockAnalysis.query.get(analysis_id)
        if analysis:
            for key, value in data.items():
                setattr(analysis, key, value)
            db.session.commit()
        return analysis

    @staticmethod
    def delete_stock_analysis(
        ticker: Optional[str] = None,
        before_date: Optional[datetime] = None,
        delete_all: bool = False
    ) -> int:
        """刪除股票技術分析記錄
        
        Args:
            ticker: 股票代碼，如果為None則刪除所有股票
            before_date: 刪除該日期之前的所有記錄，如果為None則刪除所有記錄
            delete_all: 是否刪除所有記錄，如果為True則忽略其他參數
            
        Returns:
            int: 刪除的記錄數量
        """
        query = StockAnalysis.query
        
        if not delete_all:
            if ticker:
                query = query.filter(StockAnalysis.ticker == ticker)
            if before_date:
                query = query.filter(StockAnalysis.date <= before_date)
        
        # 獲取要刪除的記錄數量
        count = query.count()
        
        # 執行刪除
        query.delete(synchronize_session=False)
        db.session.commit()
        
        return count

    @staticmethod
    def get_stock_analysis_by_date_range(
        ticker: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[StockAnalysis]:
        """根據日期範圍獲取股票技術分析記錄"""
        return StockAnalysis.query.filter(
            StockAnalysis.ticker == ticker,
            StockAnalysis.date >= start_date,
            StockAnalysis.date <= end_date
        ).order_by(StockAnalysis.date).all()

    @staticmethod
    def get_stock_analysis_by_pattern(
        pattern_type: str,
        pattern_value: int,
        days: int = 100
    ) -> List[StockAnalysis]:
        """根據特定形態獲取股票技術分析記錄
        
        Args:
            pattern_type: 形態類型，如 'd3_pattern', 'td_pattern', 'vp_pattern'
            pattern_value: 形態值
            days: 查詢天數
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return StockAnalysis.query.filter(
            getattr(StockAnalysis, pattern_type) == pattern_value,
            StockAnalysis.date >= start_date,
            StockAnalysis.date <= end_date
        ).order_by(desc(StockAnalysis.date)).all()

    @staticmethod
    def analyze_stock_data(ticker: str, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[StockAnalysis]:
        """分析股票數據並寫入stock_analysis表
        
        Args:
            ticker: 股票代碼
            start_date: 開始日期
            end_date: 結束日期
        """
        try:
            # 檢查是否已有分析數據
            last_analysis = StockAnalysis.query.filter_by(ticker=ticker).order_by(desc(StockAnalysis.date)).first()
            
            if last_analysis and start_date:
                if last_analysis.date >= start_date:
                    # 如果已有的數據覆蓋了起始日期，則從最後分析日期後開始
                    start_date = last_analysis.date + timedelta(days=1)
                    logger.info(f"股票 {ticker} 的分析將從 {start_date} 開始")
            
            # 如果新的開始日期已經超過結束日期，則不需要分析
            if start_date and end_date and start_date > end_date:
                logger.info(f"股票 {ticker} 在指定時間範圍內的數據已經分析完成")
                return []
            
            # 獲取MA和MV配置
            ma_configs = MovingAvgConfig.query.filter_by(mav_type='MA', activate=1).all()
            mv_configs = MovingAvgConfig.query.filter_by(mav_type='MV', activate=1).all()
            
            if not ma_configs or not mv_configs:
                logger.error("未找到有效的MA或MV配置")
                return []
            
            # 生成MA和MV週期元組
            ma_periods = tuple(sorted(config.period for config in ma_configs))
            mv_periods = tuple(sorted(config.period for config in mv_configs))
            
            logger.info(f"使用的MA週期: {ma_periods}")
            logger.info(f"使用的MV週期: {mv_periods}")
            
            # 構建查詢
            query = Ticker.query.filter_by(ticker=ticker)
            
            # 根據最長的MA週期調整開始日期
            max_period = max(max(ma_periods), max(mv_periods))
            # 確保有足夠的歷史數據來計算所有指標
            if start_date:
                # 使用最大週期的3倍作為緩衝，確保有足夠的數據來計算移動平均
                buffer_days = max_period * 15
                adjusted_start = start_date - timedelta(days=buffer_days)
                query = query.filter(Ticker.date >= adjusted_start)
                logger.info(f"調整後的開始日期: {adjusted_start}，原始開始日期: {start_date}，緩衝天數: {buffer_days}")
            if end_date:
                query = query.filter(Ticker.date <= end_date)
            
            # 獲取數據
            ticker_data = query.order_by(Ticker.date).all()
            
            if not ticker_data:
                logger.info(f"未找到股票 {ticker} 的數據")
                return []
            
            # 記錄獲取到的數據範圍
            actual_start = ticker_data[0].date
            actual_end = ticker_data[-1].date
            logger.info(f"獲取到的數據範圍: {actual_start} 到 {actual_end}，共 {len(ticker_data)} 條記錄")
            
            if len(ticker_data) < max_period * 2:
                logger.warning(f"獲取到的數據量（{len(ticker_data)}）可能不足以計算所有技術指標（最大週期：{max_period}）")
            
            # 轉換為DataFrame
            df = pd.DataFrame([{
                'Date': item.date,
                'Open': float(item.open),
                'High': float(item.high),
                'Low': float(item.low),
                'Close': float(item.close),
                'Volume': float(item.volume)
            } for item in ticker_data])
            
            # 進行技術分析
            df = Analysis(df,
                ma=ma_periods,  # 使用從數據庫獲取的MA週期
                mv=mv_periods,  # 使用從數據庫獲取的MV週期
                _matype=1,
                period=14,
                pridictPeriod=5
            )
            
            # 如果有調整開始日期，只保留原始請求的日期範圍的數據
            if start_date:
                df = df[df['Date'] >= start_date]
            
            # 逐筆寫入數據庫
            analyses = []
            for _, row in df.iterrows():
                analysis = StockAnalysis(
                    ticker=ticker,
                    date=row['Date'],
                    open=row['Open'],
                    high=row['High'],
                    low=row['Low'],
                    close=row['Close'],
                    volume=row['Volume']
                )
                
                # 動態映射MA值和斜率
                for i, period in enumerate(ma_periods, 1):
                    if i > 10:  # 最多支持10組MA
                        break
                    ma_col = f'MA{period}'
                    ma_slope_col = f'MA{period}s'
                    if ma_col in df.columns:
                        ma_value = row[ma_col]
                        ma_slope_value = row[ma_slope_col]
                        setattr(analysis, f'ma{i}', float(ma_value) if pd.notna(ma_value) else None)
                        setattr(analysis, f'ma{i}_slope', float(ma_slope_value) if pd.notna(ma_slope_value) else None)
                
                # 動態映射MV值和斜率
                for i, period in enumerate(mv_periods, 1):
                    if i > 5:  # 最多支持5組MV
                        break
                    mv_col = f'MV{period}'
                    mv_slope_col = f'MV{period}s'
                    if mv_col in df.columns:
                        mv_value = row[mv_col]
                        mv_slope_value = row[mv_slope_col]
                        setattr(analysis, f'mv{i}', float(mv_value) if pd.notna(mv_value) else None)
                        setattr(analysis, f'mv{i}_slope', float(mv_slope_value) if pd.notna(mv_slope_value) else None)
                
                # 添加關鍵價位數據
                analysis.last_high1 = float(row['last_high1']) if pd.notna(row['last_high1']) else None
                analysis.last_high2 = float(row['last_high2']) if pd.notna(row['last_high2']) else None
                analysis.last_low1 = float(row['last_low1']) if pd.notna(row['last_low1']) else None
                analysis.last_low2 = float(row['last_low2']) if pd.notna(row['last_low2']) else None
                
                # 技術指標映射
                indicators_mapping = {
                    'ATR': 'atr',
                    'ATR_Change': 'atr_change',
                    'BB_Upper': 'bb_upper',
                    'BB_Middle': 'bb_middle',
                    'BB_Lower': 'bb_lower',
                    'BB_Width': 'bb_width',
                    'Williams_R': 'williams_r',
                    'CCI': 'cci',
                    'ROC': 'roc',
                    'PPO': 'ppo',
                    'Momentum': 'momentum',
                    'HL_Ratio': 'hl_ratio',
                    'Gap': 'gap',
                    'Gap_Percent': 'gap_percent',
                    'Volume_Concentration': 'volume_concentration',
                    'Volume_Force': 'volume_force',
                    'Volume_Force_MA': 'volume_force_ma',
                    'ADX': 'adx',
                    'Trend_Strength': 'trend_strength',
                    'MA_Divergence': 'ma_divergence',
                    'RSI_5': 'rsi_5',
                    'RSI_14': 'rsi_14',
                    'RSI_Divergence': 'rsi_divergence',
                    'CDL_ENGULFING': 'cdl_engulfing',
                    'CDL_HAMMER': 'cdl_hammer',
                    'CDL_SHOOTING_STAR': 'cdl_shooting_star',
                    'RSI': 'rsi',
                    'K': 'k',
                    'D': 'd',
                    'J': 'j',
                    'MACD': 'macd',
                    'MACD_Signal': 'macd_signal',
                    'MACD_Hist': 'macd_hist',
                    'MACD_slop': 'macd_slope',
                    'DI+': 'di_plus',
                    'DI-': 'di_minus',
                    'OBV': 'obv',
                    'OBVn': 'obv_norm',
                    'kLength': 'k_length',
                    'kUpper': 'k_upper',
                    'kLower': 'k_lower',
                    'D3': 'd3_pattern',
                    'TD': 'td_pattern',
                    'VP_Pattern': 'vp_pattern',
                    'barQty': 'bar_qty',
                    'KD_Cross': 'kd_cross',
                    'MACD_Cross': 'macd_cross',
                }
                
                # 處理指標數據
                for source_col, target_col in indicators_mapping.items():
                    if source_col in row.index:
                        try:
                            value = row[source_col]
                            if isinstance(value, pd.Series):
                                value = value.iloc[0]
                            
                            if pd.notna(value):
                                # 特殊處理 OBV 值
                                if source_col == 'OBV':
                                    try:
                                        # 確保 OBV 值在合理範圍內
                                        obv_value = float(value)
                                        if abs(obv_value) > 1e19:
                                            obv_value = (obv_value / abs(obv_value)) * 1e19
                                        setattr(analysis, 'obv', obv_value)
                                    except (ValueError, OverflowError) as e:
                                        logger.warning(f"OBV 值 {value} 超出範圍: {str(e)}")
                                        setattr(analysis, 'obv', 0.0)
                                    continue
                                
                                # 處理其他指標
                                if target_col in ['d3_pattern', 'td_pattern', 'vp_pattern', 'bar_qty']:
                                    setattr(analysis, target_col, int(value))
                                else:
                                    setattr(analysis, target_col, float(value))
                        except (ValueError, TypeError, IndexError) as e:
                            logger.warning(f"處理指標 {source_col} 時發生錯誤: {str(e)}")
                            continue
                
                # 創建分析記錄
                analyses.append(analysis)
                
            # 批量寫入數據庫
            try:
                # 刪除已存在的分析記錄
                if start_date and end_date:
                    StockAnalysis.query.filter(
                        StockAnalysis.ticker == ticker,
                        StockAnalysis.date >= start_date,
                        StockAnalysis.date <= end_date
                    ).delete()
                
                # 批量添加新記錄
                db.session.bulk_save_objects(analyses)
                db.session.commit()
                logger.info(f"成功寫入 {len(analyses)} 條股票 {ticker} 的分析記錄")
            except Exception as e:
                db.session.rollback()
                logger.error(f"批量寫入股票 {ticker} 的分析數據時發生錯誤: {str(e)}")
                raise
            
            return analyses
            
        except Exception as e:
            logger.error(f"分析股票 {ticker} 時發生錯誤: {str(e)}")
            raise

    @staticmethod
    def analyze_all_stocks(task_id: Optional[str] = None) -> Dict[str, List[StockAnalysis]]:
        """分析所有股票的數據(固定分析最近2500天)
        
        Args:
            task_id: 任務ID，用於更新任務狀態
            
        Returns:
            Dict[str, List[StockAnalysis]]: 股票代碼到分析結果的映射
        """
        try:
            # 1. 清空所有StockAnalysis數據
            logger.info("開始清空所有StockAnalysis數據")
            AiAnalysysService.delete_stock_analysis(delete_all=True)
            logger.info("已清空所有分析數據")
            
            # 2. 設定固定日期範圍 - 今天往前2500天
            end_date = datetime.now()
            start_date = end_date - timedelta(days=2500)
            logger.info(f"分析日期範圍: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
            
            # 3. 獲取股票清單
            stocks = StockListService.get_all_stocks()
            if not stocks:
                logger.warning("未找到任何股票")
                return {}
                
            # 4. 獲取MA和MV配置
            ma_configs = MovingAvgConfig.query.filter_by(mav_type='MA', activate=1).all()
            mv_configs = MovingAvgConfig.query.filter_by(mav_type='MV', activate=1).all()
            
            if not ma_configs or not mv_configs:
                logger.error("未找到有效的MA或MV配置")
                return {}
            
            # 生成MA和MV週期元組
            ma_periods = tuple(sorted(config.period for config in ma_configs))
            mv_periods = tuple(sorted(config.period for config in mv_configs))
            
            logger.info(f"使用的MA週期: {ma_periods}")
            logger.info(f"使用的MV週期: {mv_periods}")
            
            results = {}
            total_stocks = len(stocks)
            processed_count = 0
            error_count = 0
            
            # 5. 批量處理股票數據
            for stock in stocks:
                # 检查是否需要停止任务
                if task_id and AiAnalysysService.should_stop_task(task_id):
                    logger.warning(f"收到停止任务信号，终止处理: {task_id}")
                    # 更新任务状态
                    TaskService.update_task_status(
                        task_id=task_id,
                        status='stopped',
                        message='任務已停止',
                        progress=int((processed_count / total_stocks) * 100),
                        metadata={
                            'total_stocks': total_stocks,
                            'processed_stocks': processed_count,
                            'error_count': error_count
                        },
                        use_new_session=True
                    )
                    if task_id in AiAnalysysService._stop_task_ids:
                        AiAnalysysService._stop_task_ids.remove(task_id)
                    return {}
                    
                try:
                    processed_count += 1
                    progress = (processed_count / total_stocks) * 100
                    
                    # 更新任務狀態
                    if task_id:
                        TaskService.update_task_status(
                            task_id=task_id,
                            status='running',
                            message=f'正在分析 {stock.ticker} ({stock.name})',
                            progress=progress,
                            metadata={
                                'total_stocks': total_stocks,
                                'processed_stocks': processed_count,
                                'current_stock': f"{stock.ticker} ({stock.name})",
                                'error_count': error_count
                            },
                            use_new_session=True
                        )
                    
                    logger.info(f"正在分析股票 {stock.ticker} ({processed_count}/{total_stocks})")
                    
                    # 直接查询指定日期范围内的数据
                    ticker_data = Ticker.query.filter(
                        Ticker.ticker == stock.ticker,
                        Ticker.date >= start_date,
                        Ticker.date <= end_date
                    ).order_by(Ticker.date).all()
                    
                    if not ticker_data:
                        logger.warning(f"未找到股票 {stock.ticker} 在日期範圍內的數據")
                        continue
                    
                    # 記錄獲取到的數據範圍
                    actual_start = ticker_data[0].date
                    actual_end = ticker_data[-1].date
                    logger.info(f"獲取到的數據範圍: {actual_start} 到 {actual_end}，共 {len(ticker_data)} 條記錄")
                    
                    # 轉換為DataFrame
                    df = pd.DataFrame([{
                        'Date': item.date,
                        'Open': float(item.open),
                        'High': float(item.high),
                        'Low': float(item.low),
                        'Close': float(item.close),
                        'Volume': float(item.volume)
                    } for item in ticker_data])
                    
                    # 進行技術分析
                    try:
                        df = Analysis(df,
                            ma=ma_periods,
                            mv=mv_periods,
                            _matype=1,
                            period=14,
                            pridictPeriod=5
                        )
                    except Exception as e:
                        logger.error(f"股票 {stock.ticker} 技術分析計算錯誤: {str(e)}")
                        error_count += 1
                        continue
                    
                    # 創建分析記錄
                    analyses = []
                    for _, row in df.iterrows():
                        try:
                            analysis = StockAnalysis(
                                ticker=stock.ticker,
                                date=row['Date'],
                                open=row['Open'],
                                high=row['High'],
                                low=row['Low'],
                                close=row['Close'],
                                volume=row['Volume']
                            )
                            
                            # 動態映射MA值和斜率
                            for i, period in enumerate(ma_periods, 1):
                                if i > 10: break
                                ma_col = f'MA{period}'
                                ma_slope_col = f'MA{period}s'
                                if ma_col in df.columns:
                                    ma_value = row[ma_col]
                                    ma_slope_value = row[ma_slope_col]
                                    setattr(analysis, f'ma{i}', float(ma_value) if pd.notna(ma_value) else None)
                                    setattr(analysis, f'ma{i}_slope', float(ma_slope_value) if pd.notna(ma_slope_value) else None)
                            
                            for i, period in enumerate(mv_periods, 1):
                                if i > 5: break
                                mv_col = f'MV{period}'
                                mv_slope_col = f'MV{period}s'
                                if mv_col in df.columns:
                                    mv_value = row[mv_col]
                                    mv_slope_value = row[mv_slope_col]
                                    setattr(analysis, f'mv{i}', float(mv_value) if pd.notna(mv_value) else None)
                                    setattr(analysis, f'mv{i}_slope', float(mv_slope_value) if pd.notna(mv_slope_value) else None)
                            
                            # 技術指標映射
                            indicators_mapping = {
                                'ATR': 'atr',
                                'ATR_Change': 'atr_change',
                                'BB_Upper': 'bb_upper',
                                'BB_Middle': 'bb_middle',
                                'BB_Lower': 'bb_lower',
                                'BB_Width': 'bb_width',
                                'Williams_R': 'williams_r',
                                'CCI': 'cci',
                                'ROC': 'roc',
                                'PPO': 'ppo',
                                'Momentum': 'momentum',
                                'HL_Ratio': 'hl_ratio',
                                'Gap': 'gap',
                                'Gap_Percent': 'gap_percent',
                                'Volume_Concentration': 'volume_concentration',
                                'Volume_Force': 'volume_force',
                                'Volume_Force_MA': 'volume_force_ma',
                                'ADX': 'adx',
                                'Trend_Strength': 'trend_strength',
                                'MA_Divergence': 'ma_divergence',
                                'RSI_5': 'rsi_5',
                                'RSI_14': 'rsi_14',
                                'RSI_Divergence': 'rsi_divergence',
                                'CDL_ENGULFING': 'cdl_engulfing',
                                'CDL_HAMMER': 'cdl_hammer',
                                'CDL_SHOOTING_STAR': 'cdl_shooting_star',
                                'RSI': 'rsi',
                                'K': 'k',
                                'D': 'd',
                                'J': 'j',
                                'MACD': 'macd',
                                'MACD_Signal': 'macd_signal',
                                'MACD_Hist': 'macd_hist',
                                'MACD_slop': 'macd_slope',
                                'DI+': 'di_plus',
                                'DI-': 'di_minus',
                                'OBV': 'obv',
                                'OBVn': 'obv_norm',
                                'kLength': 'k_length',
                                'kUpper': 'k_upper',
                                'kLower': 'k_lower',
                                'D3': 'd3_pattern',
                                'TD': 'td_pattern',
                                'VP_Pattern': 'vp_pattern',
                                'lastHigh1': 'last_high1',
                                'lastHigh2': 'last_high2',
                                'lastLow1': 'last_low1',
                                'lastLow2': 'last_low2',
                                'barQty': 'bar_qty',
                                'KD_Cross': 'kd_cross',
                                'MACD_Cross': 'macd_cross',
                            }
                            
                            # 處理指標數據
                            for source_col, target_col in indicators_mapping.items():
                                if source_col in row.index:
                                    try:
                                        value = row[source_col]
                                        if isinstance(value, pd.Series):
                                            value = value.iloc[0]
                                        
                                        if pd.notna(value):
                                            # 特殊處理 OBV 值
                                            if source_col == 'OBV':
                                                try:
                                                    obv_value = float(value)
                                                    if abs(obv_value) > 1e19:
                                                        obv_value = (obv_value / abs(obv_value)) * 1e19
                                                    setattr(analysis, 'obv', obv_value)
                                                except (ValueError, OverflowError) as e:
                                                    setattr(analysis, 'obv', 0.0)
                                                continue
                                            
                                            # 處理其他指標
                                            if target_col in ['d3_pattern', 'td_pattern', 'vp_pattern', 'bar_qty']:
                                                setattr(analysis, target_col, int(value))
                                            else:
                                                setattr(analysis, target_col, float(value))
                                    except Exception as e:
                                        continue
                            
                            # 添加關鍵價位數據
                            analysis.last_high1 = float(row['last_high1']) if pd.notna(row['last_high1']) else None
                            analysis.last_high2 = float(row['last_high2']) if pd.notna(row['last_high2']) else None
                            analysis.last_low1 = float(row['last_low1']) if pd.notna(row['last_low1']) else None
                            analysis.last_low2 = float(row['last_low2']) if pd.notna(row['last_low2']) else None
                            
                            analyses.append(analysis)
                            
                        except Exception as e:
                            logger.error(f"處理行數據時發生錯誤: {str(e)}")
                            continue
                    
                    # 批量保存分析記錄
                    if analyses:
                        try:
                            db.session.bulk_save_objects(analyses)
                            db.session.commit()
                            results[stock.ticker] = analyses
                            logger.info(f"成功儲存 {len(analyses)} 條股票 {stock.ticker} 的分析記錄")
                        except Exception as e:
                            logger.error(f"批量保存失敗: {str(e)}")
                            db.session.rollback()
                            error_count += 1
                    
                except Exception as e:
                    logger.error(f"處理股票 {stock.ticker} 時發生錯誤: {str(e)}")
                    error_count += 1
                    continue
            
            # 處理完成，更新狀態
            final_message = f"分析完成: 總共處理 {total_stocks} 支股票，成功 {len(results)} 支，失敗 {error_count} 支"
            logger.info(final_message)
            
            if task_id:
                TaskService.update_task_status(
                    task_id=task_id,
                    status='completed',
                    message=final_message,
                    progress=100,
                    metadata={
                        'total_stocks': total_stocks,
                        'processed_stocks': total_stocks,
                        'success_count': len(results),
                        'error_count': error_count
                    },
                    use_new_session=True
                )
            
            return results
            
        except Exception as e:
            error_message = f"分析所有股票時發生錯誤: {str(e)}"
            logger.error(error_message)
            
            if task_id:
                TaskService.update_task_status(
                    task_id=task_id,
                    status='error',
                    message=error_message,
                    use_new_session=True
                )
            
            db.session.rollback()
            raise

    @staticmethod
    def get_stock_analysis_by_days(ticker: str, days: int) -> List[StockAnalysis]:
        """根據指定天數獲取股票技術分析記錄，從當前日期往前推算
        
        Args:
            ticker: 股票代碼
            days: 要獲取的天數
            
        Returns:
            List[StockAnalysis]: 技術分析記錄列表
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        print(f"獲取股票 {ticker} 的數據，從 {start_date} 到 {end_date}，共 {days} 天")
        
        return StockAnalysis.query.filter(
            StockAnalysis.ticker == ticker,
            StockAnalysis.date >= start_date,
            StockAnalysis.date <= end_date
        ).order_by(desc(StockAnalysis.date)).all()

    @staticmethod
    def get_inactive_ma_mv_columns():
        """獲取所有 activate=1 的 MA 和 MV 欄位及其斜率欄位"""
        # 從 aiAnalysis_service 獲取配置
        moving_avg_config = AiAnalysysService.get_moving_avg_config()
        
        # 過濾出 activate=1 的配置
        active_config = [cfg for cfg in moving_avg_config if cfg.activate == 0]
        
        # 生成欄位名稱
        active_columns = []
        for cfg in active_config:
            if cfg.mav_type == "MA":
                # MA 欄位 (ma1, ma2, ...)
                active_columns.append(f"ma{cfg.group_idx}")
                # MA 斜率欄位 (ma1_slope, ma2_slope, ...)
                active_columns.append(f"ma{cfg.group_idx}_slope")
            elif cfg.mav_type == "MV":
                # MV 欄位 (mv1, mv2, ...)
                active_columns.append(f"mv{cfg.group_idx}")
                # MV 斜率欄位 (mv1_slope, mv2_slope, ...)
                active_columns.append(f"mv{cfg.group_idx}_slope")
        
        return active_columns


if __name__ == '__main__':
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 导入数据库实例
    from extensions import db
    
    # 测试参数
    test_ticker = "2317.TW"  # 鸿海股票代码
    start_date = datetime(2024, 1, 1, 0, 0, 0)  # 开始日期，确保是 datetime 类型
    end_date = ''
    
    # 创建应用上下文
    from flask import Flask
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:daniel01@localhost/stk'  # 请根据你的实际配置修改
    db.init_app(app)
    
    with app.app_context():
        try:
            # 调用分析函数
            logger.info(f"开始分析股票 {test_ticker} 从 {start_date} 到 {end_date} 的数据")
            results = AiAnalysysService.analyze_stock_data(
                ticker=test_ticker,
                start_date=start_date,
                end_date=end_date
            )
            
            # 打印结果
            logger.info(f"分析完成，共得到 {len(results)} 条记录")
            for result in results:
                logger.info(f"日期: {result.date}, 收盘价: {result.close}, RSI: {result.rsi}")
                
        except Exception as e:
            logger.error(f"分析过程中发生错误: {str(e)}")
            raise


