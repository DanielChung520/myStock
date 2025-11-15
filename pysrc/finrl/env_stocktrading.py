import os
import gym
import numpy as np
import pandas as pd
from gym import spaces
from typing import List, Dict, Any, Tuple
import logging
from datetime import datetime
import traceback
from sklearn.metrics import mutual_info_score

logger = logging.getLogger(__name__)

class StockTradingEnv(gym.Env):
    """
    股票交易環境
    """
    metadata = {'render.modes': ['human']}

    def __init__(
        self,
        data,
        initial_cash=2000000,
        commission_rate=0.001425,
        tech_indicator_list=[],
        if_train=True,
        test_ratio=0.25,
        config=None,
        task_id=None,
        portfolio_name=None
    ):
        """
        初始化股票交易環境

        Args:
            data: 股票數據字典，key為股票代碼，value為DataFrame
            initial_cash: 初始資金
            commission_rate: 手續費率
            tech_indicator_list: 技術指標列表
            if_train: 是否為訓練模式
            test_ratio: 測試數據比例（預設20%）
            config: 配置參數字典
            task_id: 任務ID
            portfolio_name: 投資組合名稱（必須提供）
        """
        super().__init__()
        
        if not portfolio_name:
            raise ValueError("必須提供 portfolio_name")
        
        # 修改 logger 初始化
        self.training_logger = logging.getLogger('trading_env')
        # 清除所有已存在的处理器
        if self.training_logger.handlers:
            self.training_logger.handlers.clear()
        
        # 添加控制台处理器
        console_handler = logging.StreamHandler()
        # 使用简单的格式，不包含 task_id
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        self.training_logger.addHandler(console_handler)
        
        # 添加文件处理器
        log_file = os.path.join(os.path.dirname(__file__), '..', 'logs', 'trading.log')
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        self.training_logger.addHandler(file_handler)
        
        # 设置日志级别
        self.training_logger.setLevel(logging.INFO)
        # 避免日志向上层传递
        self.training_logger.propagate = False
        
        # 基本設置
        self.task_id = task_id
        self.portfolio_name = portfolio_name
        self.data = data
        self.stock_list = list(data.keys())
        self.initial_cash = initial_cash
        self.commission_rate = commission_rate
        self.tech_indicator_list = tech_indicator_list
        self.if_train = if_train
        self.test_ratio = test_ratio
        self.config = config or {}
        self.trade_type = 'T'  # 初始化交易類型，會由 RLModelTrainer 更新
        self.episode_trade_count = 0  # 已經有這個初始化
        
        # 交易相關設置
        self.min_trade_unit = 1000  # 最小交易單位
        self.max_position_ratio = 0.2  # 單只股票最大仓位比例
        self.max_total_position_ratio = 0.7  # 总仓位最大比例
        self.daily_trade_limit = 1  # 每日最大交易次數
        self.daily_traded_stocks = set()
        self.current_date = None  # 添加這行
        
        # 新增：技術指標權重
        self.macd_cross_weight = 0.5  # MACD金叉權重
        self.kd_cross_weight = 0.5    # KD金叉權重
        self.d3_pattern_weight = 0.6   # D3模式權重
        self.td_pattern_weight = 0.6   # TD模式權重
        self.trend_strength_weight = 0.3  # 趨勢強度權重
        self.volume_force_weight = 0.3    # 成交量力道權重
        
        # 初始化狀態空間和動作空間
        first_stock = next(iter(self.data.values()))
        norm_columns = [col for col in first_stock.columns if col.endswith('_norm')]
        features_per_stock = len(norm_columns) + 1  # 标准化指标 + 持仓标准化
        portfolio_features = 2  # 现金和总值标准化
        
        self.state_dim = len(self.stock_list) * features_per_stock + portfolio_features
        
        # 打印状态空间信息
        logger.info(f"\n环境初始化 - 状态空间维度:")
        logger.info(f"股票数量: {len(self.stock_list)}")
        logger.info(f"每支股票特征数量: {features_per_stock}")
        logger.info(f"投资组合特征数量: {portfolio_features}")
        logger.info(f"总状态空间维度: {self.state_dim}")
        logger.info(f"标准化指标列表: {norm_columns}")
        
        self.action_dim = len(self.stock_list)
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(self.state_dim,)
        )
        self.action_space = spaces.Box(
            low=-1, high=1, shape=(self.action_dim,)
        )
        
        # 初始化交易記錄
        self.portfolio_value_history = []
        self.portfolio_return_history = []
        self.episode = 0
        
        # 初始化數據服務
        from .dataSerice import FinRLDataService
        self.data_service = FinRLDataService.get_instance(
            model_id=task_id,
            config=config,
            portfolio_name=portfolio_name
        )
        
        # 初始化訓練和測試數據
        self.train_data = {}
        self.test_data = {}
        self._split_train_test_data(data)  # 確保這個方法被調用
        
        # 根據模式選擇使用的數據
        if self.if_train:
            self.data = self.train_data
        else:
            self.data = self.test_data
        
        # 初始化其他屬性
        self.data_length = min(len(df) for df in self.data.values())
        
        # 交易相關設置
        self.min_holding_days = 1  # 最小持有天數
        
        # 交易成本與風險控制
        self.min_profit_threshold = self.commission_rate * 3  # 最小獲利閾值（至少要大於3倍手續費）
        self.position_limit = initial_cash * self.max_position_ratio  # 單一股票持倉限制
        self.volatility_threshold = 0.02  # 波動率閾值
        self.trend_threshold = 0.01  # 趨勢確認閾值
        
        # 股票列表
        self.stock_dim = len(self.stock_list)
        
        # 動作空間：每支股票可以買入、賣出或持有
        self.action_dim = self.stock_dim
        self.action_space = spaces.Box(
            low=-1, high=1, shape=(self.action_dim,), dtype=np.float32
        )

        # 觀察空間
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(self.state_dim,), dtype=np.float32
        )

        # 初始化交易相關屬性
        self.terminal = False
        self.day = 0
        self.current_step = 0
        
        # 初始化持倉等信息
        self.shares = {stock: 0 for stock in self.stock_list}  # 只保留多頭持倉
        self.cost_basis = {stock: 0 for stock in self.stock_list}
        self.portfolio_value = self.initial_cash
        self.cash_balance = self.initial_cash
        self.trades = []
        
        # 初始化績效追蹤
        self.portfolio_value_history = [self.initial_cash]
        self.portfolio_return_history = [0.0]
        self.portfolio_dates = [self._get_date()]
        self.trade_counts = {stock: 0 for stock in self.stock_list}
        self.stock_highest_prices = {stock: 0 for stock in self.stock_list}
        
        # 初始化累計損益
        self.total_pl = {stock: 0.0 for stock in self.stock_list}
        self.episode_total_pl = 0.0  # 新增：记录当前回合的总损益
        
        # 新增：初始化 last_trade_day
        self.last_trade_day = {stock: self._get_date() for stock in self.stock_list}
        
        # 初始化狀態
        self.state = self._initiate_state()
        
        # 添加数据长度检查
        print(f"数据长度检查: {self.data_length} 天")

        # 添加奖励相关参数
        self.volume_reward_threshold = 1.5  # 成交量放大阈值
        self.volume_reward_multiplier = 1.2  # 成交量奖励倍数
        self.trend_reward_multiplier = 1.1  # 趋势奖励倍数
        self.rsi_oversold_threshold = 30  # RSI超卖阈值
        self.rsi_overbought_threshold = 70  # RSI超买阈值

        # 新增：用於追蹤每日交易歷史
        self.trade_history = {}
        
        # 添加停利停損參數
        self.stop_profit_ratio = 0.15  # 15%停利
        self.stop_loss_ratio = -0.08   # 8%停損
        self.position_holding_days = {} # 記錄持倉天數
        self.position_start_price = {} # 記錄開倉價格
        self.max_holding_days = 10     # 最大持倉天數
        
        # 資金管理參數
        self.max_single_position_ratio = 0.2  # 提高單次倉位比例
        self.max_total_position_ratio = 0.7   # 提高總倉位比例
        self.min_cash_ratio = 0.3              # 最小現金比例
        
        # 初始化持倉價值
        self.position_value = {stock: 0 for stock in self.stock_list}  # 每支股票的持倉價值
        
        # 添加特徵貢獻度追蹤
        self.feature_importance_history = []
        self.action_history = []
        self.reward_history = []
        
        # 最后调用 reset
        self.reset()

        self.force_stop = False  # 添加強制停止標誌

        # 新增：初始化回測指標
        self.backtest_metrics = {
            'total_return': 0.0,
            'portfolio_value': self.initial_cash,
            'cash_balance': self.initial_cash,
            'trades_executed': 0,
            'timestamp': None,
            'daily_returns': [],
            'trade_history': [],
            'position_history': [],
            'risk_metrics': {
                'max_drawdown': 0.0,
                'volatility': 0.0,
                'sharpe_ratio': 0.0
            }
        }

    def reset(self):
        """重置環境"""
        # 首先檢查是否需要強制停止
        try:
            from .aiFinRLmodel import RLModelTrainer
            if self.force_stop or (hasattr(self, 'task_id') and RLModelTrainer.should_stop(self.task_id)):
                logger.info(f"環境重置時檢測到停止信號，將終止執行")
                self.cleanup()
                return self.state
        except Exception as e:
            logger.warning(f"重置時檢查任務狀態發生錯誤: {str(e)}")

        self.terminal = False
        self.current_step = 0
        self.data = self.train_data if self.if_train else self.test_data
        
        # 重新检查数据长度
        self.data_length = min(len(df) for df in self.data.values())
        print(f"重置环境 - 数据长度: {self.data_length} 天")
        
        # 重置持倉等信息
        self.shares = {stock: 0 for stock in self.stock_list}
        self.cost_basis = {stock: 0 for stock in self.stock_list}
        self.portfolio_value = self.initial_cash
        self.cash_balance = self.initial_cash
        self.max_portfolio_value = self.initial_cash
        self.trades = []
        self.episode_trade_count = 0  # 確保在每個回合開始時重置計數器
        
        # 重置交易統計
        self.trade_counts = {stock: 0 for stock in self.stock_list}
        self.daily_traded_stocks.clear()
        self.stock_highest_prices = {stock: 0 for stock in self.stock_list}
        
        # 重置累計損益（每個回合重新計算）
        self.total_pl = {stock: 0.0 for stock in self.stock_list}
        self.episode_total_pl = 0.0  # 新增：记录当前回合的总损益
        
        # 重置狀態
        self.state = self._initiate_state()
        
        # 重置績效追蹤
        self.portfolio_value_history = [self.initial_cash]
        self.portfolio_return_history = [0.0]
        self.portfolio_dates = [self._get_date()]
        
        # 重置交易相關屬性
        self.min_trade_unit = 1000
        self.max_position_ratio = 0.5
        self.daily_trade_limit = 1
        self.daily_traded_stocks = set()
        self.current_date = None
        
        # 重置交易歷史
        self.trade_history = {}
        
        # 重置最後交易日期
        self.last_trade_day = {stock: self._get_date() for stock in self.stock_list}
        
        # 初始化持仓价值
        self.position_value = {stock: 0 for stock in self.stock_list}  # 每支股票的持仓价值
        
        # 重置特徵貢獻度追蹤
        self.feature_importance_history = []
        self.action_history = []
        self.reward_history = []
        
        return self.state

    def step(self, actions):
        """執行一步交易"""
        try:
            self.current_step += 1
            self.day = self.current_step
            
            # 在執行交易前檢查止損止盈
            for i, stock in enumerate(self.stock_list):
                if self._check_stop_conditions(stock):
                    # 強制平倉邏輯
                    actions[i] = -1.0  # 設置為最大賣出動作
            
            # 執行交易並獲取結果
            trade_result = self._trade(actions)
            trades_executed_this_step = trade_result['trades']
            reward = trade_result['reward']
            
            # 更新 info 字典
            info = {
                'portfolio_value': self.portfolio_value,
                'cash_balance': self.cash_balance,
                'total_reward': reward,
                'trade_executed': len(trades_executed_this_step) > 0,
                'trades_executed': len(trades_executed_this_step)
            }
            
            # 更新投資組合價值
            self.portfolio_value = self.cash_balance + sum(
                self.position_value[stock] for stock in self.stock_list
            )
            
            # 計算投資組合收益率
            current_portfolio_value_for_return = self.portfolio_value
            if len(self.portfolio_value_history) > 0:
                prev_portfolio_value_for_return = self.portfolio_value_history[-1]
                portfolio_return = (current_portfolio_value_for_return - prev_portfolio_value_for_return) / prev_portfolio_value_for_return if prev_portfolio_value_for_return != 0 else 0
            else: # 第一次step
                portfolio_return = (current_portfolio_value_for_return - self.initial_cash) / self.initial_cash if self.initial_cash != 0 else 0

            self.portfolio_value_history.append(self.portfolio_value)
            self.portfolio_return_history.append(portfolio_return)
            self.portfolio_dates.append(self._get_date())
            
            # 更新狀態
            self.state = self._update_state()
            
            # 記錄特徵狀態
            self.feature_importance_history.append(self.state)
            self.action_history.append(np.mean(actions))  # 使用平均動作值
            self.reward_history.append(reward)
            
            # 每100步計算一次特徵貢獻度
            if self.current_step % 100 == 0:
                logger.info(f"觸發特徵貢獻度計算，當前步數: {self.current_step}")
                feature_importance = self._calculate_feature_importance()
                if feature_importance:
                    logger.info(f"成功計算特徵貢獻度，準備保存")
                    if hasattr(self, 'data_service'):
                        try:
                            self.data_service.save_feature_importance(feature_importance)
                            logger.info("特徵貢獻度已保存")
                        except Exception as e:
                            logger.error(f"保存特徵貢獻度時發生錯誤: {str(e)}")
                    else:
                        logger.warning("data_service 未初始化，無法保存特徵貢獻度")
            
            # 檢查是否結束
            done = self.current_step >= self.data_length -1 # 考慮到索引從0開始
            if done:
                self.terminal = True
            
            # 如果有交易執行，處理它們
            if trades_executed_this_step:
                for single_trade_info in trades_executed_this_step:
                    # 更新每個交易信息的共通字段
                    single_trade_info.update({
                        'model_id': self.task_id or "UNKNOWN_TASK_ID",
                        'episode': self.episode,
                        'step': self.current_step,
                        'trade_date': self._get_date().strftime('%Y-%m-%d'),
                        'reward': reward,
                        'portfolio_value': self.portfolio_value,
                        'daily_return': portfolio_return,
                        'total_pl': self.episode_total_pl  # 修改：使用当前回合的总损益
                    })
                    
                    # 更新回合总损益
                    if 'txn_pl' in single_trade_info:
                        self.episode_total_pl += single_trade_info['txn_pl']
                    
                    # 使用 data_service 保存交易記錄到 trades.csv
                    if hasattr(self, 'data_service') and self.data_service:
                        self.data_service.save_trade(single_trade_info)

                    # 將當前步驟成功執行的交易添加到 self.trades 列表
                    self.trades.append(single_trade_info) 
            
            self.reward_history.append(reward)
            self.action_history.append(actions)
            
            # 如果是回測模式，記錄指標
            if self.trade_type == 'B':
                self._record_backtest_metrics(reward, info)
            
            return self.state, reward, done, info
            
        except Exception as e:
            self.training_logger.error(f"執行 step 時發生錯誤: {str(e)}")
            self.training_logger.error(traceback.format_exc())
            # 在出錯時，也應該返回符合 gym.Env.step() 簽名的元組
            # 返回一個空的狀態或最後一個有效狀態，獎勵為0，done為True，以及錯誤信息
            empty_state = np.zeros(self.observation_space.shape, dtype=np.float32) if not hasattr(self, 'state') or self.state is None else self.state
            return empty_state, 0, True, {'error': str(e), 'message': 'Step execution failed, terminating episode.'}

    def set_episode(self, episode):
        """設置當前回合數"""
        self.episode = episode

    def _get_current_price(self, stock: str) -> float:
        """安全地獲取股票數據
        
        Args:
            stock: 股票代碼
            
        Returns:
            float: 數據值
        """
        try:
            value = self.data[stock].iloc[self.day]['close']
            return float(value)
        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"獲取股票 {stock} 的 close 數據時發生錯誤: {str(e)}")
            return 0.0

    def _get_trade_price(self, stock: str) -> float:
        """取得昨天的收盤價作為今天的成交價"""
        try:
            value = self.data[stock].iloc[self.day]['close']
            return float(value)
        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"獲取股票 {stock} 的今日 close 價格時發生錯誤: {str(e)}")
            return 0.0

    def _calculate_portfolio_return(self) -> float:
        """計算投資組合收益率
        
        Returns:
            float: 投資組合收益率
        """
        try:
            if len(self.portfolio_value_history) < 2:
                return 0.0
                
            # 計算當前投資組合價值
            current_value = self.portfolio_value
            
            # 獲取前一個投資組合價值
            previous_value = self.portfolio_value_history[-1]
            
            # 計算收益率
            if previous_value > 0:
                return (current_value - previous_value) / previous_value
            else:
                return 0.0
                
        except Exception as e:
            self.training_logger.error(f"計算投資組合收益率時發生錯誤: {str(e)}")
            return 0.0

    def _initiate_state(self):
        """初始化狀態空間，使用標準化數據作為特征，但保留原始OHLCV用於交易"""
        state = []
        
        # 获取所有标准化指标列（包括 OHLCV 的标准化版本）
        first_stock = next(iter(self.data.values()))
        norm_columns = [col for col in first_stock.columns if col.endswith('_norm')]
        
        for stock in self.stock_list:
            stock_data = self.data[stock].iloc[self.current_step]
            stock_state = []
            
            # 1. 添加所有标准化指标（包括 OHLCV_norm）
            for col in norm_columns:
                stock_state.append(float(stock_data[col]))
            
            # 2. 持仓数量标准化
            position = self.shares[stock]
            max_position = self.initial_cash / float(stock_data['close'])  # 使用原始close计算最大持仓
            normalized_position = position / (max_position + 1e-8)
            stock_state.append(normalized_position)
            
            # 添加特征值範圍檢查
            for value in stock_state:
                if not np.isfinite(value):
                    logger.warning(f"非有限特征值: {value}")
                    value = 0  # 或其他適當的默認值
            
            state.extend(stock_state)
        
        # 3. 投资组合特征标准化
        normalized_cash = self.cash_balance / self.initial_cash
        normalized_portfolio = self.portfolio_value / self.initial_cash
        
        state.append(normalized_cash)
        state.append(normalized_portfolio)
        
        # 打印状态维度信息（调试用）
        if self.current_step == 0:
            logger.info(f"\n状态空间维度信息:")
            logger.info(f"每支股票标准化指标数量: {len(norm_columns)}")
            logger.info(f"每支股票额外特征数量: 1 (持仓标准化)")
            logger.info(f"投资组合特征数量: 2 (现金和总值标准化)")
            logger.info(f"总状态空间维度: {len(state)}")
        
        return np.array(state, dtype=np.float32)

    def _update_state(self):
        """更新狀態"""
        return self._initiate_state()  # 使用相同的邏輯

    def _should_trade(self, stock: str, action: float, current_date) -> bool:
        # 先檢查是否需要平倉
        if self._check_stop_conditions(stock):
            return True  # 允許平倉交易
        
        # 檢查趨勢強度
        trend_strength = self.data[stock].iloc[self.day].get('trend_strength_norm', 0)
        if abs(trend_strength) < 0.3:  # 趨勢不明顯時不交易
                return False
            
        # 檢查波動率
        volatility = self._calculate_volatility(stock)
        if volatility > 0.02:  # 波動率過高時不交易
                    return False
            
        # 檢查持倉時間
        if self.position_holding_days.get(stock, 0) < self.min_holding_days:
                return False
            
        return True

    def _should_close_position(self, stock: str) -> bool:
        """檢查是否應該平倉"""
        if stock not in self.shares:
            return False
        
        current_price = self._get_trade_price(stock)
        
        # 檢查持倉天數
        if stock in self.position_holding_days:
            if self.position_holding_days[stock] >= self.max_holding_days:
                return True
            
        # 檢查停利停損
        if stock in self.position_start_price:
            start_price = self.position_start_price[stock]
            price_change_ratio = (current_price - start_price) / start_price
            
            # 多頭部位
            if self.shares.get(stock, 0) > 0:
                if price_change_ratio >= self.stop_profit_ratio or price_change_ratio <= self.stop_loss_ratio:
                    return True
                
        return False

    def _calculate_reward(self, actions):
        """根據模式使用不同的獎勵計算方式"""
        if self.trade_type == 'B':  # 回測模式
            return self._calculate_backtest_reward(actions)
        else:  # 訓練模式
            return self._calculate_training_reward(actions)
    
    def _calculate_backtest_reward(self, actions):
        """回測模式的獎勵計算"""
        try:
            # 1. 簡單的收益率計算
            current_value = self.portfolio_value
            prev_value = self.portfolio_value_history[-1] if self.portfolio_value_history else self.initial_cash
            return (current_value - prev_value) / prev_value
            
        except Exception as e:
            logger.error(f"計算回測獎勵時發生錯誤: {str(e)}")
            return 0.0
    
    def _calculate_training_reward(self, actions):
        """修改後的獎勵計算"""
        # 計算當前回合收益率
        portfolio_return = (self.portfolio_value - self.portfolio_value_history[-1]) / self.portfolio_value_history[-1]
        
        # 計算風險調整後的收益
        volatility = np.std(self.portfolio_return_history[-20:]) if len(self.portfolio_return_history) >= 20 else 0
        risk_adjusted_return = portfolio_return / (volatility + 1e-8)
            
        # 計算交易成本懲罰
        trade_penalty = -0.001 * sum(abs(action) for action in actions)  # 降低過度交易
            
        # 計算持倉集中度懲罰
        position_values = [self.shares[stock] * self._get_trade_price(stock) for stock in self.stock_list]
        concentration_penalty = -0.001 * sum((value/self.portfolio_value)**2 for value in position_values if self.portfolio_value > 0)
        
        return risk_adjusted_return + trade_penalty + concentration_penalty

    def _calculate_long_term_return(self):
        """計算長期收益獎勵"""
        if len(self.portfolio_value_history) < 20:
            return 0
        
        # 計算20天收益率
        long_term_return = (self.portfolio_value_history[-1] - self.portfolio_value_history[-20]) / self.portfolio_value_history[-20]
        return long_term_return

    def _calculate_execution_reward(self, actions):
        """改進的交易執行獎勵"""
        reward = 0
        for i, action in enumerate(actions):
            if abs(action) > 0.0005:
                # 考慮交易方向
                if action > 0:  # 買入
                    reward += 0.001 * action
                else:  # 賣出
                    reward += 0.001 * abs(action)
                
                # 考慮交易量
                position_value = abs(self.shares[self.stock_list[i]]) * self._get_trade_price(self.stock_list[i])
                if position_value > 0:
                    reward *= min(1.0, position_value / self.initial_cash)
        
        return reward

    def _calculate_position_penalty(self):
        """改進的持倉懲罰"""
        # 持倉時間懲罰
        time_penalty = sum(
            self._get_days_since_last_trade(stock) * 0.0001
            for stock in self.stock_list
        )
        
        # 持倉集中度懲罰
        position_values = [
            self.shares[stock] * self._get_trade_price(stock)
            for stock in self.stock_list
        ]
        total_position = sum(position_values)
        if total_position > 0:
            concentration_penalty = sum(
                (value / total_position) ** 2
                for value in position_values
            )
        else:
            concentration_penalty = 0
        
        return time_penalty + 0.1 * concentration_penalty

    def _calculate_risk_reward(self):
        """計算風險控制獎勵"""
        # 計算波動率
        returns = self.portfolio_return_history[-20:]
        if len(returns) >= 20:
            volatility = np.std(returns)
            # 波動率越低，獎勵越高
            return 0.1 * (1 - min(1.0, volatility))
        return 0

    def _calculate_feature_interaction_reward(self):
        """計算特徵交互獎勵"""
        reward = 0
        # 獲取當前狀態
        current_state = self._initiate_state()
        
        # 計算特徵之間的相關性
        for i in range(len(current_state)):
            for j in range(i+1, len(current_state)):
                # 如果兩個特徵都顯著
                if abs(current_state[i]) > 0.5 and abs(current_state[j]) > 0.5:
                    # 如果特徵方向一致，給予獎勵
                    if current_state[i] * current_state[j] > 0:
                        reward += 0.001
        
        return reward

    def _trade(self, actions):
        """交易執行，使用原始 OHLCV 數據進行實際交易計算"""
        trades_executed = []
        
        for i, stock in enumerate(self.stock_list):
            try:
                action = actions[i]
                # 在執行交易前檢查止損止盈
                if self._check_stop_conditions(stock):
                    # 強制平倉邏輯
                    action = -1.0  # 設置為最大賣出動作
                
                # 使用原始價格數據進行交易計算
                trade_price = float(self.data[stock].iloc[self.current_step]['close'])
                
                # 買入邏輯（使用原始價格）
                if action > 0:
                    max_shares = int(self.cash_balance / (trade_price * (1 + self.commission_rate)))
                    shares_to_buy = int(max_shares * action)
                    
                    # 確保 shares_to_buy 是 self.min_trade_unit 的倍數
                    shares_to_buy = (shares_to_buy // self.min_trade_unit) * self.min_trade_unit
                    
                    if shares_to_buy >= self.min_trade_unit:
                        cost = shares_to_buy * trade_price
                        commission = cost * self.commission_rate
                        total_cost = cost + commission
                        
                        if self.cash_balance >= total_cost:
                            self.cash_balance -= total_cost
                            current_shares = self.shares.get(stock, 0)
                            total_shares = current_shares + shares_to_buy
                            
                            # 使用加權平均成本法更新持倉成本
                            if current_shares > 0:
                                total_cost_basis = (current_shares * self.cost_basis[stock]) + cost
                                self.cost_basis[stock] = total_cost_basis / total_shares
                            else:
                                self.cost_basis[stock] = trade_price  # 如果是第一次買入，直接使用當前價格
                            
                            self.shares[stock] = total_shares
                            
                            # 更新持倉價值
                            self.position_value[stock] = self.shares[stock] * trade_price
                            
                            trade_info = {
                                'type': self.trade_type,
                                'ticker': stock,
                                'action': 'buy',
                                'action_value': action,
                                'quantity': shares_to_buy,
                                'price_per_share': trade_price,
                                'cost_amt': total_cost,
                                'rev_amt': 0,
                                'commission': commission,
                                'slippage': 0.0,
                                'txn_pl': -commission,
                                'total_pl': self.total_pl.get(stock, 0),
                                'position': self.shares[stock],
                                'cash_balance': self.cash_balance,
                                'avg_cost': self.cost_basis[stock],  # 更新為加權平均成本
                                'position_value': self.position_value[stock]  # 更新持倉價值字段
                            }
                            trades_executed.append(trade_info)

                            self.episode_trade_count += 1  # 增加交易次數計數
                    
                # 賣出邏輯（使用原始價格）
                elif action < 0:
                    current_shares = self.shares.get(stock, 0)
                    shares_to_sell = min(current_shares, int(current_shares * abs(action)))
                    
                    # 確保 shares_to_sell 是 self.min_trade_unit 的倍數
                    shares_to_sell = (shares_to_sell // self.min_trade_unit) * self.min_trade_unit
                    
                    if shares_to_sell >= self.min_trade_unit:
                        revenue = shares_to_sell * trade_price
                        commission = revenue * self.commission_rate
                        total_revenue = revenue - commission
                        
                        self.cash_balance += total_revenue
                        self.shares[stock] = current_shares - shares_to_sell
                        
                        # 更新持倉價值
                        self.position_value[stock] = self.shares[stock] * trade_price
                        
                        # 計算當前收益
                        txn_pl = (trade_price * shares_to_sell) - (self.cost_basis[stock] * shares_to_sell) - commission
                        
                        # 更新累積損益
                        self.total_pl[stock] = self.total_pl.get(stock, 0) + txn_pl  # 累加當前交易的收益
                        
                        trade_info = {
                            'type': self.trade_type,
                            'ticker': stock,
                            'action': 'sell',
                            'action_value': action,
                            'quantity': -shares_to_sell,
                            'price_per_share': trade_price,
                            'rev_amt': total_revenue,
                            'commission': commission,
                            'cost_amt': 0.0,
                            'slippage': 0.0,
                            'txn_pl': txn_pl,
                            'total_pl': self.total_pl[stock],
                            'position': self.shares[stock],
                            'cash_balance': self.cash_balance,
                            'avg_cost': self.cost_basis[stock],
                            'position_value': self.position_value[stock]
                        }
                        trades_executed.append(trade_info)
                        
                        self.episode_trade_count += 1  # 增加交易次數計數
                
                # 更新投資組合價值（使用原始價格）
                self.portfolio_value = self.cash_balance + sum(
                    self.shares[s] * float(self.data[s].iloc[self.current_step]['close'])
                    for s in self.stock_list
                )
                
                # 在成功執行交易後更新最後交易日期
                if trades_executed:  # 如果有交易執行
                    self.last_trade_day[stock] = self._get_date()
                    
            except Exception as e:
                logger.error(f"執行交易時發生錯誤: {str(e)}")
        
        # 使用標準化數據計算獎勵
        reward = self._calculate_reward(actions)
        
        return {
            'trades': trades_executed,
            'reward': reward
        }

    def render(self, mode='human'):
        """渲染環境"""
        return self.state

    def _get_date(self):
        """獲取當前日期"""
        return next(iter(self.data.values())).index[self.current_step]

    def get_portfolio_metrics(self):
        """獲取投資組合指標"""
        try:
            metrics = {}
            
            # 檢查 current_step 是否超出範圍
            if self.current_step >= self.data_length:
                self.current_step = self.data_length - 1
            
            # 基本指標
            current_value = self.portfolio_value_history[-1]
            initial_value = self.portfolio_value_history[0]
            total_return = (current_value - initial_value) / initial_value
            
            # 計算不同時間週期的報酬率
            returns = {
                '30d': self._calculate_period_return(30),
                '90d': self._calculate_period_return(90),
                '180d': self._calculate_period_return(180),
                '360d': self._calculate_period_return(360)
            }
            
            # 計算年化報酬率
            days_passed = len(self.portfolio_value_history)
            if days_passed > 0:
                annual_return = ((1 + total_return) ** (360 / days_passed)) - 1
            else:
                annual_return = 0
            
            # 更新指標字典，確保包含交易次數
            metrics.update({
                'current_value': current_value,
                'total_return': total_return,
                'annual_return': annual_return,
                'period_returns': returns,
                'total_trades': self.episode_trade_count
            })
            
            # 添加每支股票的指標
            for stock in self.stock_list:
                try:
                    current_price = float(self.data[stock].iloc[self.current_step]['close'])
                    position_value = self.shares[stock] * current_price
                    cost_value = self.shares[stock] * self.cost_basis[stock]
                    unrealized_pl = position_value - cost_value
                    
                    metrics[stock] = {
                        'shares': self.shares[stock],
                        'current_price': current_price,
                        'cost_basis': self.cost_basis[stock],
                        'position_value': position_value,
                        'unrealized_pl': unrealized_pl
                    }
                except Exception as e:
                    print(f"處理股票 {stock} 指標時發生錯誤: {str(e)}")
                    metrics[stock] = {
                        'shares': 0,
                        'current_price': 0,
                        'cost_basis': 0,
                        'position_value': 0,
                        'unrealized_pl': 0
                    }
            
            return metrics
            
        except Exception as e:
            print(f"計算投資組合指標時發生錯誤: {str(e)}")
            return {
                'current_value': self.portfolio_value,
                'total_return': 0,
                'annual_return': 0,
                'period_returns': {'30d': 0, '90d': 0, '180d': 0, '360d': 0},
                'total_trades': self.episode_trade_count
            }

    def _calculate_period_return(self, days: int) -> float:
        """計算指定時間週期的報酬率
        
        Args:
            days: 計算週期（天數）
            
        Returns:
            float: 報酬率
        """
        if len(self.portfolio_value_history) <= days:
            return (self.portfolio_value_history[-1] - self.portfolio_value_history[0]) / self.portfolio_value_history[0]
            
        end_value = self.portfolio_value_history[-1]
        start_value = self.portfolio_value_history[-min(days, len(self.portfolio_value_history))]
        return (end_value - start_value) / start_value

    def _split_train_test_data(self, data):
        """分割訓練集和測試集
        
        Args:
            data: 原始數據字典
        """
        self.training_logger.info(f"\n開始分割數據 (測試集比例: {self.test_ratio:.1%})")
        
        for ticker, df in data.items():
            # 計算分割點
            split_point = int(len(df) * (1 - self.test_ratio))
            
            # 分割數據
            self.train_data[ticker] = df.iloc[:split_point].copy()
            self.test_data[ticker] = df.iloc[split_point:].copy()
            
            self.training_logger.info(f"\n股票 {ticker} 數據分割:")
            self.training_logger.info(f"- 總數據長度: {len(df)} 天")
            self.training_logger.info(f"- 訓練集: {len(self.train_data[ticker])} 天")
            self.training_logger.info(f"- 測試集: {len(self.test_data[ticker])} 天")
            self.training_logger.info(f"- 訓練集時間範圍: {self.train_data[ticker].index[0]} 到 {self.train_data[ticker].index[-1]}")
            self.training_logger.info(f"- 測試集時間範圍: {self.test_data[ticker].index[0]} 到 {self.test_data[ticker].index[-1]}")

    def switch_to_test_mode(self):
        """切換到測試模式"""
        self.if_train = False
        self.data = self.test_data
        self.reset()
        self.training_logger.info(f"已切換到測試模式，使用最後 {self.test_ratio:.1%} 的數據進行回測")

    def switch_to_train_mode(self):
        """切換回訓練模式"""
        self.if_train = True
        self.data = self.train_data
        self.reset()
        self.training_logger.info("已切換回訓練模式，使用訓練數據集")

    def get_current_state(self):
        """獲取環境的當前狀態"""
        return {
            'day': self.day,
            'portfolio_value': self.portfolio_value,
            'cash_balance': self.cash_balance,
            'shares': self.shares,
            'trade_counts': self.trade_counts,
            'portfolio_value_history': self.portfolio_value_history,
            'portfolio_return_history': self.portfolio_return_history,
            'total_pl': self.total_pl
        }

    def _is_valid_trade(self, stock, date):
        """檢查是否可以進行交易"""
        if date not in self.trade_history:
            self.trade_history[date] = set()
        if stock in self.trade_history[date]:
            return False
        return True

    def _record_trade(self, stock, date):
        """記錄交易"""
        if date not in self.trade_history:
            self.trade_history[date] = set()
        self.trade_history[date].add(stock) 

    def cleanup(self):
        """清理環境資源"""
        if hasattr(self, '_cleanup_called') and self._cleanup_called:
            return  # 避免重複清理
            
        try:
            self.force_stop = True  # 設置強制停止標誌
            self._cleanup_called = True  # 標記已經調用過清理
            
            # 保存最後的狀態
            if hasattr(self, 'data_service'):
                self.data_service.save_final_state({
                    'portfolio_value': self.portfolio_value,
                    'cash_balance': self.cash_balance,
                    'shares': self.shares,
                    'episode': self.episode,
                    'force_stopped': True
                })
                # 關閉數據服務連接
                self.data_service.close()
            
            # 清空交易歷史
            if hasattr(self, 'trade_history'):
                self.trade_history.clear()
            
            # 設置終止標誌
            self.terminal = True
            
            logger.info("環境資源已清理完成，強制停止設置完成")
        except Exception as e:
            logger.error(f"清理環境資源時發生錯誤: {str(e)}") 

    def _get_days_since_last_trade(self, stock: str) -> int:
        """計算距離上次交易的天數
        
        Args:
            stock: 股票代碼
            
        Returns:
            int: 距離上次交易的天數
        """
        try:
            if stock not in self.last_trade_day:
                return 0
                
            current_date = self._get_date()
            last_trade = self.last_trade_day.get(stock)
            
            if not last_trade:
                return 0
                
            # 計算日期差
            days_diff = (current_date - last_trade).days
            return max(0, days_diff)  # 確保不會返回負數
            
        except Exception as e:
            self.training_logger.error(f"計算距離上次交易天數時發生錯誤: {str(e)}")
            return 0 

    def _calculate_feature_importance(self) -> Dict:
        """計算特征重要性"""
        try:
            # 獲取當前狀態
            current_state = self._initiate_state()
            
            # 獲取所有標準化指標列
            first_stock = next(iter(self.data.values()))
            norm_columns = [col for col in first_stock.columns if col.endswith('_norm')]
            
            # 計算每個特征的貢獻度
            feature_importance = {}
            for i, stock in enumerate(self.stock_list):
                # 獲取最近N天的數據用於計算相關性
                lookback_days = 20  # 可調整的回看天數
                start_idx = max(0, self.current_step - lookback_days)
                stock_data = self.data[stock].iloc[start_idx:self.current_step + 1]
                
                # 計算每個特征的貢獻度
                for j, feature in enumerate(norm_columns):
                    # 獲取特征值的歷史序列
                    feature_values = stock_data[feature].values
                    
                    # 獲取對應的獎勵序列
                    rewards = self.reward_history[-len(feature_values):]
                    
                    # 獲取對應的動作序列
                    actions = []
                    for action in self.action_history[-len(feature_values):]:
                        if isinstance(action, (list, np.ndarray)):
                            actions.append(action[i])
                        else:
                            actions.append(action)  # 如果是標量值，直接使用
                    
                    # 確保所有序列長度一致
                    min_length = min(len(feature_values), len(rewards), len(actions))
                    feature_values = feature_values[-min_length:]
                    rewards = rewards[-min_length:]
                    actions = actions[-min_length:]
                    
                    # 計算特征與獎勵的相關性
                    reward_corr = np.corrcoef(feature_values, rewards)[0, 1] if len(feature_values) > 1 else 0
                    
                    # 計算特征與動作的相關性
                    action_corr = np.corrcoef(feature_values, actions)[0, 1] if len(feature_values) > 1 else 0
                    
                    # 計算特征重要性分數
                    score = abs(reward_corr) * 0.6 + abs(action_corr) * 0.4
                    
                    # 保存特征重要性
                    feature_key = f"{stock}_{feature}"
                    feature_importance[feature_key] = {
                        'episode': self.episode,
                        'step': self.current_step,
                        'ticker': stock,
                        'feature': feature,
                        'score': score,
                        'reward_corr': reward_corr,
                        'action_corr': action_corr,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
            
            # 添加特征值的統計信息
            feature_stats = {
                'mean': np.mean(feature_values),
                'std': np.std(feature_values),
                'min': np.min(feature_values),
                'max': np.max(feature_values)
            }
            
            # 添加特征值的趨勢分析
            feature_trend = np.polyfit(range(len(feature_values)), feature_values, 1)[0]
            
            # 在返回的字典中添加這些信息
            feature_importance[feature_key].update({
                'feature_stats': feature_stats,
                'feature_trend': feature_trend
            })
            
            return feature_importance
            
        except Exception as e:
            logger.error(f"計算特征重要性時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            return {}

    def _calculate_price_change(self, stock: str) -> float:
        """計算價格變化率
        
        Args:
            stock: 股票代碼
            
        Returns:
            float: 價格變化率
        """
        try:
            if self.current_step > 0:
                current_price = float(self.data[stock].iloc[self.current_step]['close'])
                prev_price = float(self.data[stock].iloc[self.current_step - 1]['close'])
                return (current_price - prev_price) / prev_price if prev_price > 0 else 0
            return 0
        except Exception as e:
            logger.error(f"計算價格變化率時發生錯誤: {str(e)}")
            return 0

    def _calculate_relative_price(self, stock: str) -> float:
        """計算相對價格（相對於初始價格）
        
        Args:
            stock: 股票代碼
            
        Returns:
            float: 相對價格
        """
        try:
            current_price = float(self.data[stock].iloc[self.current_step]['close'])
            initial_price = float(self.data[stock].iloc[0]['close'])
            return current_price / initial_price if initial_price > 0 else 1
        except Exception as e:
            logger.error(f"計算相對價格時發生錯誤: {str(e)}")
            return 1 

    def _record_backtest_metrics(self, reward, info):
        """記錄回測指標"""
        try:
            # 更新基本指標
            self.backtest_metrics['total_return'] = reward
            self.backtest_metrics['portfolio_value'] = info['portfolio_value']
            self.backtest_metrics['cash_balance'] = info['cash_balance']
            self.backtest_metrics['trades_executed'] = info.get('trades_executed', 0)
            self.backtest_metrics['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # 記錄每日收益率
            if len(self.portfolio_value_history) > 1:
                daily_return = (self.portfolio_value_history[-1] - self.portfolio_value_history[-2]) / self.portfolio_value_history[-2]
                self.backtest_metrics['daily_returns'].append(daily_return)
            
            # 記錄持倉歷史
            position_snapshot = {
                'date': self._get_date(),
                'positions': self.shares.copy(),
                'portfolio_value': self.portfolio_value,
                'cash_balance': self.cash_balance
            }
            self.backtest_metrics['position_history'].append(position_snapshot)
            
            # 更新風險指標
            self._update_risk_metrics()
            
            # 記錄到日誌
            self.training_logger.info(f"回測指標更新: 總收益率={reward:.4f}, 投資組合價值={info['portfolio_value']:.2f}")
            
        except Exception as e:
            self.training_logger.error(f"記錄回測指標時發生錯誤: {str(e)}")

    def _update_risk_metrics(self):
        """更新風險指標"""
        try:
            # 計算最大回撤
            portfolio_values = self.portfolio_value_history
            if len(portfolio_values) > 1:
                max_drawdown = 0
                peak = portfolio_values[0]
                
                for value in portfolio_values:
                    if value > peak:
                        peak = value
                    drawdown = (peak - value) / peak
                    max_drawdown = max(max_drawdown, drawdown)
                
                self.backtest_metrics['risk_metrics']['max_drawdown'] = max_drawdown
            
            # 計算波動率
            daily_returns = self.backtest_metrics['daily_returns']
            if len(daily_returns) > 1:
                volatility = np.std(daily_returns) * np.sqrt(252)  # 年化波動率
                self.backtest_metrics['risk_metrics']['volatility'] = volatility
            
            # 計算夏普比率
            if len(daily_returns) > 1:
                avg_return = np.mean(daily_returns) * 252  # 年化收益率
                risk_free_rate = 0.02  # 假設無風險利率為2%
                sharpe_ratio = (avg_return - risk_free_rate) / volatility if volatility > 0 else 0
                self.backtest_metrics['risk_metrics']['sharpe_ratio'] = sharpe_ratio
            
        except Exception as e:
            self.training_logger.error(f"更新風險指標時發生錯誤: {str(e)}") 

    def get_backtest_results(self):
        """獲取回測結果"""
        try:
            # 計算最終的績效指標
            final_metrics = {
                'total_return': self.backtest_metrics['total_return'],
                'final_portfolio_value': self.portfolio_value,
                'final_cash_balance': self.cash_balance,
                'total_trades': self.backtest_metrics['trades_executed'],
                'risk_metrics': self.backtest_metrics['risk_metrics'],
                'position_history': self.backtest_metrics['position_history'],
                'daily_returns': self.backtest_metrics['daily_returns']
            }
            
            # 記錄到日誌
            self.training_logger.info("\n回測結果摘要:")
            self.training_logger.info(f"總收益率: {final_metrics['total_return']:.2%}")
            self.training_logger.info(f"最終投資組合價值: {final_metrics['final_portfolio_value']:.2f}")
            self.training_logger.info(f"總交易次數: {final_metrics['total_trades']}")
            self.training_logger.info(f"最大回撤: {final_metrics['risk_metrics']['max_drawdown']:.2%}")
            self.training_logger.info(f"夏普比率: {final_metrics['risk_metrics']['sharpe_ratio']:.2f}")
            
            return final_metrics
            
        except Exception as e:
            self.training_logger.error(f"獲取回測結果時發生錯誤: {str(e)}")
            return {} 

    def _calculate_portfolio_return_norm(self):
        """計算標準化後的投資組合收益率"""
        try:
            current_portfolio_value_norm = 0
            prev_portfolio_value_norm = 0
            
            for stock in self.stock_list:
                current_price_norm = float(self.data[stock].iloc[self.current_step]['close_norm'])
                prev_price_norm = float(self.data[stock].iloc[self.current_step-1]['close_norm']) if self.current_step > 0 else 0
                position = self.shares[stock]
                current_portfolio_value_norm += position * current_price_norm
                prev_portfolio_value_norm += position * prev_price_norm
            
            portfolio_return_norm = ((current_portfolio_value_norm - prev_portfolio_value_norm) 
                                   / (prev_portfolio_value_norm + 1e-8) if prev_portfolio_value_norm > 0 else 0)
            
            return portfolio_return_norm
            
        except Exception as e:
            self.training_logger.error(f"計算標準化投資組合收益率時發生錯誤: {str(e)}")
            return 0.0 

    def _check_stop_conditions(self, stock: str) -> bool:
        """檢查止損止盈條件
        
        Args:
            stock: 股票代碼
            
        Returns:
            bool: 是否需要平倉
        """
        try:
            # 如果沒有持倉，不需要檢查
            if self.shares.get(stock, 0) == 0:
                return False
            
            current_price = self._get_trade_price(stock)
            position = self.shares[stock]
            cost_basis = self.cost_basis[stock]
            
            # 計算未實現損益率
            unrealized_pl_ratio = (current_price - cost_basis) / cost_basis if cost_basis > 0 else 0
            
            # 1. 止損條件 (-8%)
            if unrealized_pl_ratio <= self.stop_loss_ratio:
                self.training_logger.info(f"觸發止損: {stock}, 未實現損益率 = {unrealized_pl_ratio:.2%}")
                return True
            
            # 2. 止盈條件 (+15%)
            if unrealized_pl_ratio >= self.stop_profit_ratio:
                self.training_logger.info(f"觸發止盈: {stock}, 未實現損益率 = {unrealized_pl_ratio:.2%}")
                return True
            
            # 3. 檢查最大持倉天數
            if stock in self.position_holding_days:
                if self.position_holding_days[stock] >= self.max_holding_days:
                    self.training_logger.info(f"觸發最大持倉天數: {stock}, 持倉天數 = {self.position_holding_days[stock]}")
                    return True
                
            # 4. 檢查趨勢反轉
            if self._check_trend_reversal(stock):
                self.training_logger.info(f"觸發趨勢反轉: {stock}")
                return True
            
            return False
            
        except Exception as e:
            self.training_logger.error(f"檢查止損止盈條件時發生錯誤: {str(e)}")
            return False

    def _check_trend_reversal(self, stock: str) -> bool:
        """檢查趨勢是否反轉
        
        Args:
            stock: 股票代碼
            
        Returns:
            bool: 是否發生趨勢反轉
        """
        try:
            if self.day < 5:  # 需要至少5天的數據
                return False
            
            current_data = self.data[stock].iloc[self.day]
            
            # 檢查 MACD 死叉
            if current_data.get('macd_cross', 0) == -1:
                return True
            
            # 檢查 KD 死叉
            if current_data.get('kd_cross', 0) == -1:
                return True
            
            # 檢查趨勢強度減弱
            trend_strength = current_data.get('trend_strength_norm', 0)
            if trend_strength < -0.3:  # 趨勢顯著轉弱
                return True
            
            return False
            
        except Exception as e:
            self.training_logger.error(f"檢查趨勢反轉時發生錯誤: {str(e)}")
            return False 