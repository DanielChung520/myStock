import tensorflow as tf
import numpy as np
import pandas as pd
from datetime import datetime
import logging
from typing import Dict, Any, List, Optional, Tuple
from ai.models.ai_analysis import StockAnalysis
from ai.aiAnalysis_service import AiAnalysysService
from services.task_service import TaskService
from ai.configData.modelEnv import model_config
from ai.RL_EnvHandler import RLConfigHandler
import traceback
import time
import os
from .RL_training_service import RLTrainingService
import random
from collections import deque
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.losses import Huber  # 添加 Huber 损失函数导入

logger = logging.getLogger(__name__)

# 初始化 RLTrainingService
rl_training_service = RLTrainingService()

class StockTradingEnv:
    def __init__(self, config=None):
        """初始化交易環境
        
        Args:
            config: 環境配置參數，如果為 None 則使用默認配置
        """
        # 使用傳入的配置或默認配置
        self.config = config if config is not None else model_config
        
        # 從配置中獲取參數
        self.initial_capital = self.config['initial_capital']['initial_cash']
        self.commission_rate = self.config['initial_capital']['commission_rate']
        self.slippage = self.config['initial_capital']['slippage']
        self.min_trade_unit = self.config['initial_capital']['min_trade_unit']
        self.max_position_ratio = self.config['initial_capital']['max_position_ratio']
        
        # 初始化交易相关的属性
        self.positions = {}  # 当前持仓数量
        self.position_costs = {}  # 每个股票的持仓成本
        self.position_avg_costs = {}  # 每个股票的平均持仓成本
        self.position_values = {}  # 每个股票的持仓价值
        self.cash = self.initial_capital  # 当前现金
        self.portfolio_value = self.initial_capital  # 当前投资组合总价值
        self.current_step = 0  # 当前时间步
        self.data = None  # 存储训练数据
        self.done = False  # 是否结束
        self.current_date = None  # 当前日期
        
        # 记录每个股票的累计损益
        self.total_pl = {}  # 每个股票的累计损益
        self.total_trades = {}  # 每个股票的总交易次数
        self.winning_trades = {}  # 每个股票的盈利交易次数
        self.losing_trades = {}  # 每个股票的亏损交易次数
        
        # 记录交易历史
        self.trade_history = []  # 交易历史记录
        self.portfolio_history = []  # 投资组合历史记录
        self.reward_history = []  # 奖励历史记录
        
        # 风险指标
        self.max_drawdown = 0  # 最大回撤
        self.peak_value = self.initial_capital  # 峰值
        self.returns = []  # 收益率序列
        
        # 奖励设置
        self.reward_type = self.config['reward_settings']['reward_type']
        self.risk_adjustment = self.config['reward_settings']['risk_adjustment']
        self.trade_penalty = self.config['reward_settings']['trade_penalty']
        
        # 任务相关属性
        self.task_id = None  # 任务ID
        self.episode = 0  # 当前回合数
        self.episode_start_time = None  # 当前回合的开始时间
        
        # 融资融券设置
        self.margin_trading = self.config['initial_capital']['margin_trading']
        self.margin_enabled = self.margin_trading['enabled']
        self.margin_rate = self.margin_trading['margin_rate']
        self.margin_interest_rate = self.margin_trading['margin_interest_rate']
        self.short_enabled = self.margin_trading['short_selling']['enabled']
        self.short_margin_rate = self.margin_trading['short_selling']['short_margin_rate']
        self.short_interest_rate = self.margin_trading['short_selling']['short_interest_rate']
        
        # 添加风险控制参数
        self.max_position_per_stock = self.initial_capital * 0.3  # 单个股票最大仓位
        self.stop_loss_threshold = -0.05  # 止损阈值
        self.take_profit_threshold = 0.1  # 止盈阈值
        self.max_drawdown_threshold = 0.2  # 最大回撤阈值
        
        # 添加奖励调整参数
        self.position_penalty = 0.0001  # 持仓惩罚因子
        self.trade_penalty = 0.0002    # 交易惩罚因子
        self.reward_scaling = 1e-4     # 奖励缩放因子

    def set_data(self, data: Dict[str, List[StockAnalysis]]):
        """设置训练数据
        
        Args:
            data: 字典，键为股票代码，值为该股票的分析数据列表
        """
        self.data = data
        self.current_step = 0
        self.done = False
        
        # 初始化每个股票的持仓相关数据
        for ticker in data.keys():
            self.positions[ticker] = 0
            self.position_costs[ticker] = 0
            self.position_avg_costs[ticker] = 0
            self.position_values[ticker] = 0
            self.total_pl[ticker] = 0
            self.total_trades[ticker] = 0
            self.winning_trades[ticker] = 0
            self.losing_trades[ticker] = 0
        
        # 设置当前日期为第一个时间步的日期
        first_ticker = list(data.keys())[0]
        self.current_date = data[first_ticker][0].date
        
        # 重置其他状态
        self.cash = self.initial_capital
        self.portfolio_value = self.initial_capital
        self.peak_value = self.initial_capital
        self.max_drawdown = 0
        self.total_reward = 0
        
        # 清空历史记录
        self.trade_history.clear()
        self.portfolio_history.clear()
        self.reward_history.clear()

    def reset(self):
        """重置环境状态"""
        # 保存任务相关属性
        task_id = self.task_id
        episode = self.episode
        
        self.current_step = 0
        self.done = False
        
        # 重置每个股票的持仓相关数据
        for ticker in self.data.keys():
            self.positions[ticker] = 0
            self.position_costs[ticker] = 0
            self.position_avg_costs[ticker] = 0
            self.position_values[ticker] = 0
            self.total_pl[ticker] = 0
            self.total_trades[ticker] = 0
            self.winning_trades[ticker] = 0
            self.losing_trades[ticker] = 0
            
        # 重置当前日期
        first_ticker = list(self.data.keys())[0]
        self.current_date = self.data[first_ticker][0].date
        
        # 重置其他状态
        self.cash = self.initial_capital
        self.portfolio_value = self.initial_capital
        self.peak_value = self.initial_capital
        self.max_drawdown = 0
        
        # 清空历史记录
        self.trade_history.clear()
        self.portfolio_history.clear()
        self.reward_history.clear()
        
        # 恢复任务相关属性
        self.task_id = task_id
        self.episode = episode
        
        # 记录回合开始时间
        self.episode_start_time = time.time()
        
        return self._get_state()

    def _get_state(self):
        """获取当前状态
        
        Returns:
            np.ndarray: 状态向量，包含每个股票的技术指标和持仓信息
        """
        if self.data is None:
            raise ValueError("数据未初始化")
            
        # 从 StockAnalysis 获取当前状态
        current_data = {ticker: data[self.current_step] for ticker, data in self.data.items()}
        
        # 构建状态向量
        state = []
        for ticker, data in current_data.items():
            # 添加空值检查和处理
            def safe_float(value, default=0.0):
                try:
                    return float(value) if value is not None else default
                except (ValueError, TypeError):
                    return default
                
            # 价格和持仓信息
            state.extend([
                safe_float(data.close),
                safe_float(data.volume),
                safe_float(self.positions.get(ticker, 0)),
                safe_float(self.position_avg_costs.get(ticker, 0)),
                safe_float(self.position_values.get(ticker, 0)),
            ])
            
            # 趋势指标
            state.extend([
                safe_float(data.ma1),
                safe_float(data.ma5),
                safe_float(data.ma10),
                safe_float(data.ma1_slope),
                safe_float(data.trend_strength),
                safe_float(data.adx),
            ])
            
            # 波动率指标
            state.extend([
                safe_float(data.atr),
                safe_float(data.bb_width),
                safe_float(data.volume_force),
            ])
            
            # 动量和市场情绪指标
            state.extend([
                safe_float(data.rsi_14),
                safe_float(data.cci),
                safe_float(data.macd),
                safe_float(data.macd_hist),
                safe_float(data.k),
                safe_float(data.d),
            ])
            
            # 价格结构
            state.extend([
                safe_float(data.hl_ratio),
                safe_float(data.gap_percent),
                safe_float(data.k_length),
            ])
            
            # 成交量结构
            state.extend([
                safe_float(data.volume_concentration),
                safe_float(data.obv_norm),
            ])
            
        # 添加现金和总资产
        state.extend([
            safe_float(self.cash),
            safe_float(self.portfolio_value),
            safe_float(self.max_drawdown)
        ])
        
        return np.array(state, dtype=np.float32)

    def calculate_reward(self, ticker: str, action: int, trade_pl: float, position: int, 
                        current_price: float, position_value: float) -> float:
        """计算奖励
        
        Args:
            ticker: 股票代码
            action: 交易动作（-1：卖出，0：持有，1：买入）
            trade_pl: 交易损益
            position: 当前持仓量
            current_price: 当前价格
            position_value: 持仓市值
        """
        reward = 0
        
        # 1. 基於總資產報酬率的獎勵
        current_total_assets = self.cash + sum(self.position_values.values())
        assets_return = (current_total_assets - self.initial_capital) / self.initial_capital
        reward += assets_return * 10  # 放大資產報酬的影響
        
        # 2. 基於單次交易損益的獎勵
        if trade_pl != 0:
            trade_return = trade_pl / self.initial_capital
            reward += trade_return * 5  # 放大交易損益的影響
        
        # 3. 基於累計損益的獎勵
        total_pl = sum(self.total_pl.values())
        total_pl_return = total_pl / self.initial_capital
        reward += total_pl_return * 3  # 加入累計損益的影響
        
        # 4. 風險控制懲罰
        if position_value > self.max_position_per_stock:
            excess_ratio = (position_value - self.max_position_per_stock) / self.max_position_per_stock
            reward -= np.clip(excess_ratio, 0, 1)
        
        # 5. 持倉收益率獎勵/懲罰
        if position > 0:
            position_return = (current_price - self.position_avg_costs[ticker]) / self.position_avg_costs[ticker]
            if position_return < self.stop_loss_threshold:
                reward -= abs(position_return) * 2  # 加重止損懲罰
            elif position_return > self.take_profit_threshold:
                reward += position_return  # 獲利了結獎勵
        
        # 6. 交易成本懲罰（降低頻繁交易）
        if action != 0:
            reward -= self.trade_penalty
        
        # 7. 回撤控制
        if self.max_drawdown > self.max_drawdown_threshold:
            drawdown_penalty = (self.max_drawdown - self.max_drawdown_threshold) / (1 - self.max_drawdown_threshold)
            reward -= drawdown_penalty * 2  # 加重回撤懲罰
        
        # 8. 現金比例控制
        cash_ratio = self.cash / current_total_assets
        if cash_ratio < 0.1:  # 現金過低
            reward -= (0.1 - cash_ratio) * 2
        elif cash_ratio > 0.9:  # 現金過高
            reward -= (cash_ratio - 0.9) * 2
        
        # 最終獎勵限制在合理範圍內
        reward = np.clip(reward, -10, 10)
        
        logger.debug(f"獎勵計算 - 股票: {ticker}, 動作: {action}, "
                    f"交易損益: {trade_pl:.2f}, 總資產報酬: {assets_return:.2%}, "
                    f"累計損益: {total_pl:.2f}, 最終獎勵: {reward:.4f}")
        
        return reward

    def step(self, actions: Dict[str, int]) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        """执行一步交易"""
        if self.current_step >= len(next(iter(self.data.values()))) - 1:
            return self._get_state(), 0, True, {}
            
        total_reward = 0
        info = {
            'txn_pl': {},
            'total_pl': {},
            'portfolio_return': 0.0
        }
        
        # 处理每支股票的交易
        for ticker in self.data.keys():
            action = actions.get(ticker, 0)
            current_price = float(self.data[ticker][self.current_step].close)
            
            # 计算交易数量
            action_units = action * self.min_trade_unit
            
            # 风险控制：检查是否需要强制平仓
            if self.positions.get(ticker, 0) > 0:
                position_return = (current_price - self.position_avg_costs[ticker]) / self.position_avg_costs[ticker]
                if position_return < self.stop_loss_threshold:
                    action_units = -self.positions[ticker]  # 强制平仓
                    logger.info(f"触发止损: {ticker}, 收益率: {position_return:.2%}")
                elif position_return > self.take_profit_threshold:
                    action_units = -self.positions[ticker]  # 获利了结
                    logger.info(f"触发止盈: {ticker}, 收益率: {position_return:.2%}")
            
            # 买入限制
            if action_units > 0:
                # 计算可用资金和最大可买入数量
                max_units = int(self.cash * self.max_position_ratio / current_price)
                action_units = min(action_units, max_units)
                
                # 计算交易成本
                commission = current_price * action_units * self.commission_rate
                slippage = current_price * action_units * self.slippage
                total_cost = current_price * action_units + commission + slippage
                
                if total_cost <= self.cash:
                    # 更新持仓
                    self.positions[ticker] = self.positions.get(ticker, 0) + action_units
                    self.position_costs[ticker] = self.position_costs.get(ticker, 0) + total_cost
                    self.position_avg_costs[ticker] = self.position_costs[ticker] / self.positions[ticker]
                    self.cash -= total_cost
                    
                    # 记录交易
                    transaction = {
                        'task_id': self.task_id,
                        'ticker': ticker,
                        'episode': self.episode,
                        'step': self.current_step,
                        'trade_date': datetime.now(),
                        'action': 1,  # 买入
                        'quantity': action_units,
                        'position': self.positions[ticker],
                        'amount': total_cost,
                        'price_per_share': current_price,
                        'total_reward': total_reward,
                        'episode_time': time.time() - self.episode_start_time,
                        'qoh_value': self.positions[ticker] * current_price,
                        'qoh_cost': self.position_costs[ticker],
                        'txn_pl': -commission - slippage,  # 買入時的單次損益為交易成本
                        'total_pl': -commission - slippage,  # 买入时的损益为交易成本
                        'ttl_pl': self.total_pl.get(ticker, 0),  # 累计损益
                        'cash_balance': self.cash
                    }
                    
                    # 保存交易记录
                    self.save_trade_history(transaction)
            
            # 卖出操作
            elif action_units < 0:
                current_position = self.positions.get(ticker, 0)
                if current_position > 0:
                    # 确保不会卖出超过持仓量
                    action_units = max(action_units, -current_position)
                    
                    # 计算交易成本和收益
                    commission = abs(current_price * action_units) * self.commission_rate
                    slippage = abs(current_price * action_units) * self.slippage
                    sale_proceeds = abs(current_price * action_units) - commission - slippage
                    
                    # 计算此次交易的盈亏
                    avg_cost = self.position_avg_costs.get(ticker, current_price)
                    trade_pl = sale_proceeds - abs(action_units) * avg_cost
                    
                    # 更新持仓
                    self.positions[ticker] = current_position + action_units
                    self.position_costs[ticker] = self.position_costs.get(ticker, 0) * (self.positions[ticker] / current_position)
                    if self.positions[ticker] > 0:
                        self.position_avg_costs[ticker] = self.position_costs[ticker] / self.positions[ticker]
                    else:
                        self.position_avg_costs[ticker] = 0
                    self.cash += sale_proceeds
                    
                    # 更新累计盈亏
                    self.total_pl[ticker] = self.total_pl.get(ticker, 0) + trade_pl
                    
                    # 记录交易
                    transaction = {
                        'task_id': self.task_id,
                        'ticker': ticker,
                        'episode': self.episode,
                        'step': self.current_step,
                        'trade_date': datetime.now(),
                        'action': -1,  # 卖出
                        'quantity': abs(action_units),
                        'position': self.positions[ticker],
                        'amount': sale_proceeds,
                        'price_per_share': current_price,
                        'total_reward': total_reward,
                        'episode_time': time.time() - self.episode_start_time,
                        'qoh_value': self.positions[ticker] * current_price,
                        'qoh_cost': self.position_costs[ticker],
                        'txn_pl': trade_pl,  # 賣出時的單次損益
                        'total_pl': trade_pl,
                        'ttl_pl': self.total_pl[ticker],
                        'cash_balance': self.cash
                    }
                    
                    # 保存交易记录
                    self.save_trade_history(transaction)
            
            # 计算奖励（使用归一化的奖励函数）
            reward = self.calculate_reward(
                ticker=ticker,
                action=action,
                trade_pl=trade_pl if 'trade_pl' in locals() else 0,
                position=self.positions.get(ticker, 0),
                current_price=current_price,
                position_value=self.position_values.get(ticker, 0)
            )
            total_reward += reward
            
            # 记录调试信息
            logger.debug(f"交易执行 - 股票: {ticker}, 动作: {action}, 数量: {action_units}, "
                        f"价格: {current_price:.2f}, 奖励: {reward:.4f}")
        
        # 归一化总奖励
        total_reward = np.clip(total_reward / len(self.data), -1, 1)
        
        # 更新当前步骤
        self.current_step += 1
        
        # 计算投资组合收益率
        portfolio_value = self.cash + sum(self.position_values.values())
        if self.initial_capital > 0:  # 添加除零保护
            info['portfolio_return'] = (portfolio_value - self.initial_capital) / self.initial_capital
        else:
            info['portfolio_return'] = 0.0
        
        # 检查是否结束
        done = self.current_step >= len(next(iter(self.data.values()))) - 1
        
        return self._get_state(), total_reward, done, info

    def get_portfolio_weights(self):
        """获取投资组合的权重分布"""
        total_value = self.get_portfolio_value()
        if total_value <= 0:
            return {}
        
        weights = {}
        for ticker, value in self.position_values.items():
            weights[ticker] = value / total_value
        return weights

    def get_portfolio_value(self):
        """获取投资组合总价值"""
        return self.cash + sum(self.position_values.values())

    def get_portfolio_metrics(self):
        """获取投资组合的评估指标"""
        metrics = {}
        for ticker in self.data.keys():
            metrics[ticker] = {
                'total_trades': self.total_trades.get(ticker, 0),
                'winning_trades': self.winning_trades.get(ticker, 0),
                'win_rate': self.winning_trades.get(ticker, 0) / self.total_trades.get(ticker, 1),
                'total_pl': self.total_pl.get(ticker, 0),
                'current_position': self.positions.get(ticker, 0),
                'avg_cost': self.position_avg_costs.get(ticker, 0),
                'market_value': self.position_values.get(ticker, 0)
            }
        return metrics

    def save_equity_curve(self, task_id, episode, env):
        """保存权益曲线数据"""
        equity_data = {
            'task_id': task_id,
            'episode': episode + 1,
            'step': env.current_step,
            'portfolio_value': float(env.get_portfolio_value()),
            'cash': float(env.cash)
        }
        
        # 添加每个股票的权益数据
        for ticker in env.data.keys():
            equity_data.update({
                f'position_{ticker}': float(env.positions.get(ticker, 0)),
                'equity': float(env.position_values.get(ticker, 0)),
                'cost': float(env.position_avg_costs.get(ticker, 0))
            })
        
        try:
            rl_training_service.create_equity_curve(equity_data)
        except Exception as e:
            logger.error(f"保存权益曲线数据时发生错误: {str(e)}")

    def save_trade_history(self, transaction: Dict) -> None:
        """保存交易历史记录
        
        Args:
            transaction: 交易记录字典
        """
        try:
            # 使用 rl_training_service 保存交易记录
            result = rl_training_service.create_trade_history(transaction)
            if not result['success']:
                logger.warning(f"保存交易記錄時發生警告: {result.get('error', '未知錯誤')}")
            
            # 同时保存到本地历史记录列表
            self.trade_history.append(transaction)
            
            # 更新累计损益
            ticker = transaction['ticker']
            if ticker not in self.total_pl:
                self.total_pl[ticker] = 0
            self.total_pl[ticker] += float(transaction['total_pl'])
            
        except Exception as e:
            logger.error(f"保存交易历史记录时发生错误: {str(e)}")
            logger.error(traceback.format_exc())

    def _clear_trade_history(self):
        """清除交易历史记录"""
        try:
            result = rl_training_service.delete_trade_history()
            if not result['success']:
                logger.warning(f"清除交易記錄時發生警告: {result.get('error', '未知錯誤')}")
            return result['success']
        except Exception as e:
            logger.error(f"清除交易記錄時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            return False

class DQNAgent:
    def __init__(self, state_size: int, action_size: int, config: Dict[str, Any], tickers: List[str]):
        """初始化 DQN Agent
        
        Args:
            state_size: 状态空间大小
            action_size: 动作空间大小
            config: 配置参数
            tickers: 股票代码列表（包含后缀）
        """
        self.state_size = state_size
        self.action_size = action_size
        self.tickers = tickers
        self.memory = deque(maxlen=10000)  # 增加经验回放池大小
        self.gamma = 0.95    # 折扣因子
        self.epsilon = 1.0   # 初始探索率
        self.epsilon_min = 0.05  # 最小探索率
        self.epsilon_decay = 0.995  # 探索率衰减
        self.learning_rate = 0.0005  # 降低学习率
        self.batch_size = 32  # 减小批量大小
        self.train_start = 1000  # 开始训练前的预热步数
        self.update_target_freq = 1000  # 目标网络更新频率
        
        # 构建网络
        self.model = self._build_model()
        self.target_model = self._build_model()
        self.update_target_model()
        
        # 添加训练指标记录
        self.loss_history = []
        self.reward_history = []
        
    def _build_model(self):
        """构建神经网络模型"""
        # 计算输出层大小（每个股票3个动作）
        output_size = len(self.tickers) * 3
        
        model = Sequential([
            Dense(128, input_dim=self.state_size, activation='relu'),
            Dropout(0.2),  # 添加 Dropout 层防止过拟合
            Dense(128, activation='relu'),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dense(output_size, activation='linear')
        ])
        
        # 使用 Huber 损失函数
        model.compile(
            loss=Huber(),  # 使用 Huber 损失函数实例
            optimizer=Adam(learning_rate=self.learning_rate)
        )
        
        logger.info(f"构建模型完成，输入维度: {self.state_size}, 输出维度: {output_size}")
        return model

    def update_target_model(self):
        """更新目标模型"""
        self.target_model.set_weights(self.model.get_weights())

    def act(self, state):
        """选择动作"""
        try:
            if not isinstance(state, np.ndarray):
                state = np.array(state)
            
            # 确保状态数组不为空
            if len(state) == 0:
                logger.warning("状态数组为空，返回默认动作（持有）")
                return {ticker: 0 for ticker in self.tickers}
            
            # 重塑状态数组
            state = state.reshape(1, -1)
            
            # 预测Q值
            act_values = self.model.predict(state, verbose=0)
            
            # 检查预测结果
            if act_values is None or len(act_values) == 0 or len(act_values[0]) == 0:
                logger.warning("模型预测结果为空，返回默认动作（持有）")
                return {ticker: 0 for ticker in self.tickers}
            
            # 为每个股票选择动作
            actions = {}
            q_values_per_stock = 3  # 每个股票有3个动作：买入、持有、卖出
            expected_q_values_length = len(self.tickers) * q_values_per_stock
            
            # 检查Q值数组长度是否符合预期
            if len(act_values[0]) != expected_q_values_length:
                logger.error(f"Q值数组长度不符合预期: 预期={expected_q_values_length}, 实际={len(act_values[0])}")
                return {ticker: 0 for ticker in self.tickers}
            
            for i, ticker in enumerate(self.tickers):
                start_idx = i * q_values_per_stock
                end_idx = start_idx + q_values_per_stock
                
                # 检查索引是否有效
                if end_idx > len(act_values[0]):
                    logger.warning(f"Q值数组长度不足，ticker={ticker}, start_idx={start_idx}, end_idx={end_idx}, q_values_len={len(act_values[0])}")
                    actions[ticker] = 0
                    continue
                
                # 获取该股票的Q值
                q_values = act_values[0][start_idx:end_idx]
                
                # 根据探索率决定是随机选择还是选择最优动作
                if np.random.rand() <= self.epsilon:
                    action = np.random.randint(-1, 2)  # 随机选择 -1, 0, 1
                else:
                    action = np.argmax(q_values) - 1  # 将[0,1,2]映射到[-1,0,1]
                
                actions[ticker] = action
                logger.debug(f"股票 {ticker} 的Q值: {q_values}, 选择动作: {action}")
            
            return actions
            
        except Exception as e:
            logger.error(f"选择动作时发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            # 发生错误时返回默认动作（持有）
            return {ticker: 0 for ticker in self.tickers}

    def remember(self, state, action, reward, next_state, done):
        """存储经验"""
        self.memory.append((state, action, reward, next_state, done))

    def replay(self, batch_size):
        """训练模型"""
        if len(self.memory) < self.train_start:
            return
        
        minibatch = random.sample(self.memory, batch_size)
        states = np.zeros((batch_size, self.state_size))
        next_states = np.zeros((batch_size, self.state_size))
        
        for i, (state, action, reward, next_state, done) in enumerate(minibatch):
            states[i] = state
            next_states[i] = next_state
        
        # 获取当前Q值和目标Q值
        current_q_values = self.model.predict(states, verbose=0)
        next_q_values = self.target_model.predict(next_states, verbose=0)
        
        # 更新Q值
        for i, (state, action, reward, next_state, done) in enumerate(minibatch):
            if done:
                current_q_values[i][action] = reward
            else:
                current_q_values[i][action] = reward + self.gamma * np.amax(next_q_values[i])
        
        # 训练模型
        history = self.model.fit(
            states, 
            current_q_values,
            batch_size=batch_size,
            epochs=1, 
            verbose=0
        )
        
        # 记录损失
        self.loss_history.append(history.history['loss'][0])
        
        # 更新探索率
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

class RLModelTrainer:
    _trainers = {}  # 存儲訓練器實例
    _stop_flags = {}  # 存儲停止標誌
    
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.is_training = False
        self.current_episode = 0
        self.total_episodes = 1000
        self.industry = None
        self.start_date = None
        self.end_date = None
        
        # 註冊訓練器實例
        RLModelTrainer._trainers[task_id] = self
    
    @classmethod
    def get_trainer(cls, task_id: str):
        """獲取訓練器實例"""
        return cls._trainers.get(task_id)
    
    @classmethod
    def stop_task(cls, task_id: str):
        """停止任務"""
        cls._stop_flags[task_id] = True
        logger.info(f"設置 RL 訓練停止標誌: {task_id}")
        
        # 獲取訓練器實例並停止訓練
        trainer = cls.get_trainer(task_id)
        if trainer:
            trainer.stop_training()
    
    def stop_training(self):
        """停止訓練"""
        self.is_training = False
        logger.info(f"停止 RL 訓練: {self.task_id}")
    
    def is_stopping(self) -> bool:
        """檢查是否正在停止"""
        return RLModelTrainer._stop_flags.get(self.task_id, False)
    
    def clear_stop_flag(self):
        """清除停止標誌"""
        if self.task_id in RLModelTrainer._stop_flags:
            del RLModelTrainer._stop_flags[self.task_id]
    
    async def emit_progress(self, event_type: str, data: Dict):
        """發送進度更新"""
        try:
            from routes.task_routes import get_socketio_instance
            sio = get_socketio_instance()
            if sio:
                await sio.emit(event_type, data)
        except Exception as e:
            logger.warning(f"發送進度更新失敗: {str(e)}")
    
    def train(self, industry: str = None, start_date: str = None, end_date: str = None, **kwargs):
        """開始訓練"""
        try:
            self.industry = industry
            self.start_date = start_date
            self.end_date = end_date
            self.is_training = True
            
            logger.info(f"開始 RL 訓練，產業: {industry}, 任務ID: {self.task_id}")
            
            # 更新任務狀態
            from services.task_service import TaskService
            TaskService.update_task_status(
                task_id=self.task_id,
                status='running',
                message=f'開始 RL 訓練，產業: {industry}',
                progress=0,
                use_new_session=True
            )
            
            # 發送開始通知
            asyncio.create_task(self.emit_progress('rl_training_started', {
                'task_id': self.task_id,
                'industry': industry,
                'start_date': start_date,
                'end_date': end_date
            }))
            
            # 模擬訓練過程
            for episode in range(self.total_episodes):
                # 檢查停止標誌
                if self.is_stopping() or not self.is_training:
                    logger.info(f"收到停止信號，停止訓練: {self.task_id}")
                    TaskService.update_task_status(
                        task_id=self.task_id,
                        status='stopped',
                        message='訓練已停止',
                        progress=0,
                        use_new_session=True
                    )
                    
                    asyncio.create_task(self.emit_progress('rl_training_stopped', {
                        'task_id': self.task_id,
                        'episode': episode,
                        'total_episodes': self.total_episodes
                    }))
                    return
                
                self.current_episode = episode
                
                # 模擬訓練步驟
                time.sleep(0.1)  # 模擬訓練時間
                
                # 計算進度
                progress = int((episode + 1) / self.total_episodes * 100)
                
                # 每 10 個 episode 更新一次進度
                if (episode + 1) % 10 == 0:
                    TaskService.update_task_status(
                        task_id=self.task_id,
                        status='running',
                        message=f'訓練中... Episode {episode + 1}/{self.total_episodes}',
                        progress=progress,
                        use_new_session=True
                    )
                    
                    # 發送進度更新
                    asyncio.create_task(self.emit_progress('rl_training_progress', {
                        'task_id': self.task_id,
                        'episode': episode + 1,
                        'total_episodes': self.total_episodes,
                        'progress': progress,
                        'industry': industry
                    }))
            
            # 訓練完成
            logger.info(f"RL 訓練完成: {self.task_id}")
            TaskService.update_task_status(
                task_id=self.task_id,
                status='completed',
                message=f'訓練完成，共 {self.total_episodes} 個 episodes',
                progress=100,
                use_new_session=True
            )
            
            # 發送完成通知
            asyncio.create_task(self.emit_progress('rl_training_completed', {
                'task_id': self.task_id,
                'total_episodes': self.total_episodes,
                'industry': industry
            }))
            
            return {
                'status': 'completed',
                'total_episodes': self.total_episodes,
                'industry': industry
            }
            
        except Exception as e:
            logger.error(f"RL 訓練失敗: {str(e)}")
            logger.error(traceback.format_exc())
            
            # 更新任務狀態為錯誤
            TaskService.update_task_status(
                task_id=self.task_id,
                status='error',
                message=f'訓練失敗: {str(e)}',
                use_new_session=True
            )
            
            # 發送錯誤通知
            asyncio.create_task(self.emit_progress('rl_training_error', {
                'task_id': self.task_id,
                'error': str(e),
                'industry': industry
            }))
            
            raise
        finally:
            # 清理資源
            self.clear_stop_flag()
            if self.task_id in RLModelTrainer._trainers:
                del RLModelTrainer._trainers[self.task_id]

