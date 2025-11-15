import os
import time
import json
import random
import logging
import numpy as np
import traceback
from datetime import datetime
from collections import deque
from typing import Dict, List, Optional, Any, Tuple

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.losses import Huber
import pandas as pd

# 添加父目錄到系統路徑
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .env_stocktrading import StockTradingEnv
from .dataSerice import FinRLDataService
from .db_handler import DBHandler
from ai.RL_EnvHandler import RLConfigHandler
from ai.aiAnalysis_service import AiAnalysysService
from utils.logger_config import get_training_logger, setup_loggers
from finrl.rl_task import RLTask, rl_task
from flask_socketio import SocketIO
from finrl.dataNormalState import DataNormalState

# 设置日志记录器
general_logger, _ = setup_loggers()
logger = general_logger

# tech_indicator_list 僅作為參考，實際 state 組裝已自動偵測 _norm 欄位
tech_indicator_list = []

class DQNAgent:
    def __init__(self, state_size: int, action_size: int, config: Dict[str, Any], tickers: List[str]):
        """初始化 DQN 智能體
        
        Args:
            state_size: 狀態空間維度
            action_size: 動作空間維度
            config: 配置參數
            tickers: 股票代碼列表
        """
        self.state_size = state_size
        self.action_size = action_size
        self.memory = deque(maxlen=config.get('memory_size', 5000))
        self.gamma = config.get('gamma', 0.85)
        self.epsilon = 1.0
        self.epsilon_min = 0.3
        self.epsilon_decay = 0.99
        self.learning_rate = config.get('learning_rate', 0.001)
        self.batch_size = config.get('batch_size', 64)
        self.tickers = tickers
        self.config = config  # 保存配置
        
        # 創建主網絡和目標網絡
        self.model = self._build_model(config.get('model_architecture', {}))
        self.target_model = self._build_model(config.get('model_architecture', {}))
        self.update_target_model()
        
        # 添加損失歷史記錄
        self.loss_history = []
        
        # 打印網絡結構
        print("\n模型結構:")
        self.model.summary()
        
        print(f"\n訓練參數:")
        print(f"狀態空間維度: {state_size}")
        print(f"動作空間維度: {action_size}")
        print(f"學習率: {self.learning_rate}")
        print(f"折扣因子: {self.gamma}")
        print(f"探索率: {self.epsilon}")
        print(f"探索率衰減: {self.epsilon_decay}")
        print(f"最小探索率: {self.epsilon_min}")
        print(f"批次大小: {self.batch_size}")
        print(f"記憶體大小: {config.get('memory_size', 5000)}")

        self.scale_factor = 0.6  # 初始縮放比例
        self.volatility_threshold = 0.05  # 波動率閾值（可調整）
        self.performance_threshold = 0.1  # 模型表現閾值（可調整）
        self.reward_scale = config.get('reward_scale', 1.0)  # 獎勵縮放因子
        self.reward_clip = config.get('reward_clip', 10.0)   # 獎勵裁剪閾值

        self.price_history = {ticker: [] for ticker in tickers}  # 添加價格歷史記錄

    def _build_model(self, architecture: Dict):
        """構建神經網絡模型"""
        print("\n構建神經網絡模型:")
        print(f"輸入維度 (state_size): {self.state_size}")
        print(f"輸出維度 (action_size): {self.action_size}")
        
        model = Sequential()
        
        # 輸入層
        model.add(Dense(
            architecture.get('first_layer', 128),
            input_dim=self.state_size,
            activation='relu',
            kernel_initializer='he_uniform'
        ))
        model.add(BatchNormalization())
        model.add(Dropout(0.3))
        
        # 隱藏層
        hidden_layers = architecture.get('hidden_layers', [64, 32])
        for units in hidden_layers:
            model.add(Dense(
                units,
                activation='relu',
                kernel_initializer='he_uniform'
            ))
            model.add(BatchNormalization())
            model.add(Dropout(0.3))
        
        # 輸出層
        model.add(Dense(
            self.action_size,
            activation='tanh',  # 使用 tanh 確保輸出在 [-1, 1] 範圍內
            kernel_initializer='glorot_uniform'
        ))
        
        # 編譯模型
        model.compile(
            loss='mse',
            optimizer=Adam(learning_rate=self.learning_rate)
        )
        
        print("\n模型結構:")
        model.summary()
        
        return model

    def update_target_model(self):
        """更新目標網絡"""
        self.target_model.set_weights(self.model.get_weights())

    def remember(self, state, action, reward, next_state, done):
        """存儲經驗"""
        self.memory.append((state, action, reward, next_state, done))

    def _calculate_price_trend(self, ticker: str, window: int = 5) -> float:
        """計算價格趨勢
        
        Args:
            ticker: 股票代碼
            window: 計算趨勢的時間窗口
            
        Returns:
            float: 趨勢值，正數表示上漲趨勢，負數表示下跌趨勢
        """
        try:
            # 使用最近 window 天的收盤價
            recent_prices = self.price_history.get(ticker, [])[-window:]
            
            if len(recent_prices) < window:
                return 0.0
            
            # 使用簡單的線性回歸斜率作為趨勢指標
            x = np.arange(len(recent_prices))
            y = np.array(recent_prices)
            slope = np.polyfit(x, y, 1)[0]
            
            # 標準化趨勢值到 [-1, 1] 範圍
            normalized_trend = np.clip(slope / (np.mean(recent_prices) + 1e-8), -1, 1)
            
            return normalized_trend
            
        except Exception as e:
            print(f"計算價格趨勢時發生錯誤: {str(e)}")
            return 0.0

    def act(self, state):
        """改進的動作選擇"""
        if np.random.rand() <= self.epsilon:
            # 降低交易頻率
            actions = np.zeros(self.action_size)
            for i in range(self.action_size):
                if np.random.rand() < 0.1:  # 降低到10%的交易概率
                    # 使用當前價格更新價格歷史
                    current_price = state[i * (self.state_size // self.action_size)]  # 假設價格是每個股票狀態的第一個特徵
                    ticker = self.tickers[i]
                    self.price_history[ticker].append(current_price)
                    
                    # 考慮趨勢
                    price_trend = self._calculate_price_trend(ticker)
                    if price_trend > 0.1:  # 上漲趨勢
                        actions[i] = np.random.uniform(0.1, 0.3)  # 更保守的買入
                    elif price_trend < -0.1:  # 下跌趨勢
                        actions[i] = np.random.uniform(-0.3, -0.1)  # 更保守的賣出
            return actions
            
        # 使用模型預測
        act_values = self.model.predict(state.reshape(1, -1), verbose=0)
        # 限制動作幅度
        return np.clip(act_values[0] * 0.3, -0.3, 0.3)

    def replay(self, batch_size):
        """训练模型"""
        if len(self.memory) < batch_size:
            return None
        
        # 获取第一个状态的维度
        first_state = self.memory[0][0]
        if len(first_state) != self.state_size:
            logger.error(f"状态维度不匹配: 期望 {self.state_size}, 实际 {len(first_state)}")
            # 重新构建模型以匹配新的状态维度
            self.state_size = len(first_state)
            self.model = self._build_model(self.config.get('model_architecture', {}))
            self.target_model = self._build_model(self.config.get('model_architecture', {}))
            self.update_target_model()
        
        total_loss = 0
        n_times = 2 if self.epsilon > 0.5 else 1
        
        for _ in range(n_times):
            minibatch = random.sample(self.memory, batch_size)
            
            # 获取第一个状态的维度，用于初始化数组
            first_state = minibatch[0][0]
            state_dim = len(first_state)
            
            # 使用正确的维度初始化数组
            states = np.zeros((batch_size, state_dim))
            next_states = np.zeros((batch_size, state_dim))
            actions = np.zeros((batch_size, self.action_size))
            rewards = np.zeros(batch_size)
            dones = np.zeros(batch_size)
            
            # 填充数据
            for i, (state, action, reward, next_state, done) in enumerate(minibatch):
                # 确保所有状态向量具有相同的维度
                if len(state) != state_dim or len(next_state) != state_dim:
                    logger.error(f"状态维度不匹配: 期望 {state_dim}, 实际: state={len(state)}, next_state={len(next_state)}")
                    continue
                    
                states[i] = state
                next_states[i] = next_state
                actions[i] = action
                rewards[i] = reward
                dones[i] = done
            
            # 使用 Double DQN 方式更新 Q 值
            current_q_values = self.model.predict(states, verbose=0)
            next_q_values = self.target_model.predict(next_states, verbose=0)
            next_actions = np.argmax(self.model.predict(next_states, verbose=0), axis=1)
            
            # 计算目标 Q 值
            for i in range(batch_size):
                if dones[i]:
                    current_q_values[i] = rewards[i]
                else:
                    # 對獎勵進行標準化和裁剪
                    clipped_reward = np.clip(rewards[i] / self.reward_scale, -self.reward_clip, self.reward_clip)
                    current_q_values[i] = clipped_reward + self.gamma * next_q_values[i][next_actions[i]]
            
            # 训练模型
            history = self.model.fit(
                states,
                current_q_values,
                batch_size=batch_size,
                epochs=1,
                verbose=0
            )
            
            total_loss += history.history['loss'][0]
        
        # 更新探索率
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        
        return total_loss / n_times

    def update_scale_factor(self, recent_volatility: float, recent_performance: float):
        """動態調整縮放比例"""
        if recent_volatility > self.volatility_threshold:
            # 高波動時降低縮放比例
            self.scale_factor = max(0.3, self.scale_factor * 0.9)
        elif recent_performance > self.performance_threshold:
            # 模型表現好時提高縮放比例
            self.scale_factor = min(0.9, self.scale_factor * 1.1)

class RLModelTrainer:
    # 添加類變量來存儲所有活動的訓練器實例
    _active_trainers = {}
    _stop_flags = {}  # 用于存储任务停止标志
    
    @classmethod
    def get_trainer(cls, task_id):
        """獲取指定任務ID的訓練器實例"""
        return cls._active_trainers.get(task_id)
    
    @classmethod
    def register_trainer(cls, trainer):
        """註冊訓練器實例"""
        cls._active_trainers[trainer.task_id] = trainer
        logger.info(f"註冊訓練器實例: {trainer.task_id}")
    
    @classmethod
    def unregister_trainer(cls, task_id):
        """註銷訓練器實例"""
        if task_id in cls._active_trainers:
            del cls._active_trainers[task_id]
            logger.info(f"註銷訓練器實例: {task_id}")
    
    @classmethod
    def should_stop(cls, task_id):
        """检查任务是否应该停止"""
        return cls._stop_flags.get(task_id, False)
    
    @classmethod
    def set_stop_flag(cls, task_id, value=True):
        """设置任务停止标志"""
        cls._stop_flags[task_id] = value
        logger.info(f"设置任务 {task_id} 的停止标志为 {value}")
    
    @classmethod
    def clear_stop_flag(cls, task_id):
        """清除任务停止标志"""
        if task_id in cls._stop_flags:
            del cls._stop_flags[task_id]
            logger.info(f"清除任务 {task_id} 的停止标志")

    def __init__(self, task_id: str, config=None, portfolio_name=None):
        """初始化训练器
        
        Args:
            task_id: 任务ID
            config: 配置参数
            portfolio_name: 投资组合名称
        """
        # 生成唯一的实例标识
        self.task_id = task_id
        self.instance_id = f"{task_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 初始化日志记录器
        self.training_logger = get_training_logger(self.instance_id)
        self.training_logger.info(f"初始化新的训练实例: {self.instance_id}")
        
        # 处理配置参数
        if config is None:
            config_handler = RLConfigHandler()
            active_config = config_handler.get_active_config()
            self.config = active_config['parameters']
            self.training_logger.info("使用系统默认配置")
        else:
            self.config = config.copy()  # 创建配置的副本
            self.training_logger.info("使用传入的配置参数")
        
        # 设置投资组合名称
        if portfolio_name:
            self.portfolio_name = portfolio_name
            self.training_logger.info(f"使用指定的投资组合名称: {portfolio_name}")
        else:
            self.portfolio_name = self.config.get('data_settings', {}).get('portfolio_name', '半導體業')
            self.training_logger.info(f"使用配置中的投资组合名称: {self.portfolio_name}")
        
        # 设置文件前缀
        self.file_prefix = f"{self.portfolio_name}_{datetime.now().strftime('%Y%m%d-%H%M')}"
        
        # 初始化其他属性
        self.tickers = []
        self._training_status = 'pending'
        self.trade_history = []
        self.total_pl = {}
        self.current_progress = 0
        self.max_drawdown = 0
        self.episode_start_time = None
        self.best_total_reward = float('-inf')
        self.reward_improvement_threshold = 0.1
        self.best_model_weights = None
        self.no_improvement_count = 0
        self.max_no_improvement_episodes = 100
        self.backtest_interval = 2
        self.trade_type = 'T'
        
        # 初始化数据库处理器
        self.db_handler = DBHandler()
        
        # 初始化数据服务（使用实例特定的ID）
        self.data_service = FinRLDataService.get_instance(
            model_id=self.instance_id,
            config=self.config,
            portfolio_name=self.portfolio_name
        )
        
        # 注册训练器实例
        self.register_trainer(self)
        self.training_logger.info("训练器初始化完成")

        # 初始化模型評估相關屬性
        self.best_model_metrics = None
        self.best_total_reward = float('-inf')
        self.best_model_weights = None

    def _get_file_timestamp(self) -> str:
        """獲取當前時間戳，格式為 YYYYMMDD:HHMM"""
        current_time = datetime.now()
        return current_time.strftime("%Y%m%d:%H%M")

    def _emit_progress_event(self, progress: float, message: str = None):
        """發送進度事件"""
        try:
            if not self.task_id:
                return
                
            rl_task.update_task_status(
                task_id=self.task_id,
                status='running',
                message=message or f'訓練進度: {progress:.1f}%',
                progress=progress
            )
        except Exception as e:
            logger.error(f"發送進度事件時發生錯誤: {str(e)}")

    def _emit_error_event(self, error: str, context: str = None):
        """统一错误处理和事件发送"""
        try:
            error_msg = f"{context + ': ' if context else ''}{error}"
            logger.error(error_msg)
            
            # 更新任务状态
            rl_task.update_task_status(
                task_id=self.task_id,
                status='error',
                message=error_msg
            )
            
            # 记录错误到训练日志
            self.training_logger.error(error_msg)
            
        except Exception as e:
            logger.error(f"发送错误事件时发生错误: {str(e)}")
            logger.error(traceback.format_exc())

    def _emit_completed_event(self, message: str, metadata: dict = None):
        """发送完成事件"""
        try:
            # 更新任务状态
            rl_task.update_task_status(
                task_id=self.task_id,
                status='completed',
                message=message,
                progress=100,
                metadata=metadata
            )
            
            # 发送完成事件
            event_data = {
                'id': self.task_id,
                'status': 'completed',
                'message': message,
                'progress': 100
            }
            if metadata:
                event_data['metadata'] = metadata
            
            socketio.emit('rl_training_completed', event_data)
            
        except Exception as e:
            logger.error(f"发送完成事件时发生错误: {str(e)}")
            logger.error(traceback.format_exc())

    def _emit_stopped_event(self, message: str):
        """发送停止事件"""
        try:
            # 更新任务状态
            rl_task.update_task_status(
                task_id=self.task_id,
                status='stopped',
                message=message,
                progress=0
            )
            
            # 发送停止事件
            event_data = {
                'id': self.task_id,
                'status': 'stopped',
                'message': message,
                'progress': 0
            }
            socketio.emit('rl_training_stopped', event_data)
            
        except Exception as e:
            logger.error(f"发送停止事件时发生错误: {str(e)}")
            logger.error(traceback.format_exc())

    def _check_stop_status(self) -> bool:
        """检查是否应该停止训练"""
        try:
            if not self.task_id:
                return True
                
            task = rl_task.get_task(self.task_id)
            if not task:
                return True
                
            if task['status'] in ['stopping', 'stopped']:
                logger.info(f"检测到停止信号，任务 {self.task_id}")
                return True
                
            return False
        except Exception as e:
            logger.error(f"检查停止状态时发生错误: {str(e)}")
            return False  # 修改為 False，避免錯誤導致訓練中斷

    def stop_training(self):
        """停止训练"""
        try:
            self.training_logger.info(f"收到停止信号，任务 {self.task_id} 将立即停止")
            
            # 设置停止标志
            self.set_stop_flag(self.task_id)
            self._training_status = 'stopping'
            
            # 发送停止中状态
            self._emit_progress_event(self.current_progress)
            
            # 安全地清理资源
            if hasattr(self, 'agent') and self.agent is not None:
                if hasattr(self.agent, 'model') and self.agent.model is not None:
                    try:
                        self.agent.model = None
                        if hasattr(self.agent, 'target_model'):
                            self.agent.target_model = None
                    except Exception as e:
                        self.training_logger.warning(f"清理模型资源时发生警告: {str(e)}")
            
            self._training_status = 'stopped'
            
            # 发送已停止状态
            self._emit_stopped_event('训练已停止')
            
            return True
            
        except Exception as e:
            self._emit_error_event(str(e), "停止训练时发生错误")
            return False
        finally:
            # 最后再清理环境，避免其他地方访问到已清理的对象
            if hasattr(self, 'env') and self.env is not None:
                try:
                    self.env = None
                except Exception as e:
                    self.training_logger.warning(f"清理环境资源时发生警告: {str(e)}")
            # 确保注销训练器实例
            self.unregister_trainer(self.task_id)

    def initialize_environment(self):
        """初始化交易環境和智能體"""
        try:
            # 准备数据
            data = self.prepare_data()
            
            # 初始化环境
            self.env = StockTradingEnv(
                data=data,
                initial_cash=self.config['initial_capital'].get('initial_cash', 2000000),
                commission_rate=self.config['initial_capital'].get('commission_rate', 0.001425),
                tech_indicator_list=[],
                if_train=True,
                test_ratio=0.25,
                config=self.config,
                task_id=self.task_id  # 确保传递正确的 task_id
            )
            
            # 初始化智能体
            self.agent = DQNAgent(
                state_size=self.env.state_dim,
                action_size=self.env.action_dim,
                config=self.config['training_parameters'],
                tickers=list(data.keys())
            )
            
            self.training_logger.info("成功初始化环境和智能体")
            return True
            
        except Exception as e:
            self.training_logger.error(f"初始化环境时发生错误: {str(e)}")
            return False

    def prepare_data(self, portfolio_name=None):
        """準備訓練數據，直接使用 DataNormalState 獲取標準化數據"""
        try:
            # 優先使用參數，其次用 self.portfolio_name，再用 config 預設
            pname = portfolio_name or self.portfolio_name or self.config['data_settings'].get('portfolio_name', '半導體業')
            days = self.config['data_settings'].get('training_days', 100)
            
            # 創建 DataNormalState 實例
            data_normalizer = DataNormalState(portfolio_name=pname, days=days)
            
            # 獲取 inactive 的 MA/MV 欄位
            inactive_columns = AiAnalysysService.get_inactive_ma_mv_columns()
            logger.info(f"Inactive columns: {inactive_columns}")
            
            # 直接調用 get_stock_norm 獲取標準化數據
            data_dict = {}
            tickers = data_normalizer.load_portfolio()
            
            for ticker in tickers:
                logger.info(f"\n處理股票 {ticker} 的數據...")
                # 使用 data_normalizer 實例調用 get_stock_norm
                norm_data = data_normalizer.get_stock_norm(ticker)
                if norm_data and norm_data.get("status") == "success" and "data" in norm_data:
                    records = norm_data["data"].get("records", [])
                    if not records:
                        logger.warning(f"股票 {ticker} 沒有數據記錄")
                        continue
                    
                    # 將 records 轉換為 DataFrame
                    df = pd.DataFrame(records)
                    logger.info(f"原始數據欄位: {df.columns.tolist()}")
                    
                    # 檢查數據類型
                    logger.info(f"數據類型:\n{df.dtypes}")
                    
                    # 檢查是否有 None 值
                    null_counts = df.isnull().sum()
                    if null_counts.any():
                        logger.warning(f"發現 None 值的欄位:\n{null_counts[null_counts > 0]}")
                    
                    # 確保必要的欄位存在
                    required_columns = ['date', 'ticker']
                    ohlcv_columns = ['open', 'high', 'low', 'close', 'volume']
                    
                    # 檢查是否有原始 OHLCV 資料
                    has_ohlcv = all(col in df.columns for col in ohlcv_columns)
                    logger.info(f"是否有原始 OHLCV 資料: {has_ohlcv}")
                    
                    if not has_ohlcv:
                        # 如果沒有原始 OHLCV，檢查是否有標準化版本
                        ohlcv_norm_columns = [f"{col}_norm" for col in ohlcv_columns]
                        has_ohlcv_norm = all(col in df.columns for col in ohlcv_norm_columns)
                        logger.info(f"是否有標準化 OHLCV 資料: {has_ohlcv_norm}")
                        
                        if has_ohlcv_norm:
                            # 使用標準化資料作為原始資料
                            for col in ohlcv_columns:
                                df[col] = df[f"{col}_norm"].astype(float)
                        else:
                            raise ValueError(f"股票 {ticker} 的數據中缺少必要的 OHLCV 欄位")
                    else:
                        # 確保 OHLCV 欄位為浮點數
                        for col in ohlcv_columns:
                            df[col] = pd.to_numeric(df[col], errors='coerce').astype(float)
                    
                    # 確保日期和股票代碼欄位存在
                    if 'date' not in df.columns:
                        raise ValueError(f"股票 {ticker} 的數據中缺少 'date' 欄位")
                    if 'ticker' not in df.columns:
                        df['ticker'] = ticker
                    
                    # 設置日期索引
                    df['date'] = pd.to_datetime(df['date'])
                    df = df.set_index('date')
                    
                    # 過濾欄位：所有欄位 - inactive 欄位
                    all_columns = df.columns.tolist()
                    keep_columns = [col for col in all_columns if col not in inactive_columns]
                    logger.info(f"保留的欄位數量: {len(keep_columns)}")
                    
                    # 確保至少保留 OHLCV 欄位
                    for col in ohlcv_columns:
                        if col not in keep_columns:
                            keep_columns.append(col)
                    
                    # 過濾 DataFrame
                    df = df[keep_columns]
                    
                    # 處理所有數值欄位
                    for col in df.columns:
                        if col != 'ticker':  # 跳過非數值欄位
                            try:
                                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(float)
                            except Exception as e:
                                logger.error(f"轉換欄位 {col} 時發生錯誤: {str(e)}")
                                logger.error(f"欄位 {col} 的數據樣本: {df[col].head()}")
                    
                    # 再次檢查是否有 None 值
                    null_counts = df.isnull().sum()
                    if null_counts.any():
                        logger.warning(f"處理後仍有 None 值的欄位:\n{null_counts[null_counts > 0]}")
                    
                    data_dict[ticker] = df
                    logger.info(f"股票 {ticker} 數據處理完成，最終欄位: {df.columns.tolist()}")
            
            logger.info(f"成功取得 {len(data_dict)} 支股票的標準化資料 (產業: {pname})")
            return data_dict
        except Exception as e:
            logger.error(f"準備數據時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            raise

    def save_best_model(self):
        """保存最佳模型"""
        self.training_logger.info("正在保存最佳模型...")
        try:
            # 保存模型權重
            self.best_model_weights = self.agent.model.get_weights()
            
            # 從 env 獲取 episode
            if hasattr(self, 'env') and self.env:
                self.config['episode'] = self.env.episode
            else:
                self.config['episode'] = -1  # 如果無法獲取，設置為 -1
            
            # 保存模型和配置
            self.data_service.save_model(self.agent, self.config)
            
            print("已保存最佳模型")
        except Exception as e:
            logger.error(f"保存最佳模型時發生錯誤: {str(e)}")

    def emit_progress(self, event_type, data):
        """發送 WebSocket 事件"""
        if self.socketio:
            try:
                self.socketio.emit(event_type, {
                    'id': self.model_id,
                    **data
                })
            except Exception as e:
                logger.error(f"發送 WebSocket 事件時發生錯誤: {str(e)}")

    def train(self):
        """執行訓練過程"""
        try:
            # 發送訓練開始事件
            self._emit_progress_event(0, '開始訓練')
            self.training_logger.info("開始訓練過程")

            # 準備訓練數據
            try:
                data = self.prepare_data()
                self.training_logger.info(f"成功準備訓練數據，包含 {len(data)} 支股票")
            except Exception as e:
                self._emit_error_event(str(e), "準備訓練數據時發生錯誤")
                self.training_logger.error(f"準備訓練數據時發生錯誤: {str(e)}")
                return False

            # 從配置中獲取參數
            total_episodes = self.config['training_parameters'].get('episodes', 100)
            batch_size = self.config['training_parameters'].get('batch_size', 32)
            initial_cash = self.config['initial_capital'].get('initial_cash', 2000000)
            commission_rate = self.config['initial_capital'].get('commission_rate', 0.001425)
            step_check_interval = self.config['training_parameters'].get('step_check_interval', 20) # 新增：每多少step檢查一次停止狀態
            
            # 記錄訓練參數
            self.training_logger.info("\n訓練參數配置:")
            self.training_logger.info(f"總回合數: {total_episodes}")
            self.training_logger.info(f"批次大小: {batch_size}")
            self.training_logger.info(f"初始資金: {initial_cash}")
            self.training_logger.info(f"手續費率: {commission_rate}")
            
            # 初始化環境和智能體
            try:
                self.env = StockTradingEnv(
                    data=data,
                    initial_cash=initial_cash,
                    commission_rate=commission_rate,
                    tech_indicator_list=[],  # 讓環境自動偵測 _norm 欄位
                    if_train=True,
                    test_ratio=0.25,
                    config=self.config,
                    task_id=self.task_id,
                    portfolio_name=self.portfolio_name  # 确保传递 portfolio_name
                )
                self.env.trade_type = self.trade_type # 將 RLModelTrainer 的 trade_type 傳遞給環境
                
                self.agent = DQNAgent(
                    state_size=self.env.state_dim,
                    action_size=self.env.action_dim,
                    config=self.config['training_parameters'],
                    tickers=list(data.keys())
                )
                self.training_logger.info("成功初始化環境和智能體")
            except Exception as e:
                self._emit_error_event(str(e), "初始化環境和智能體時發生錯誤")
                self.training_logger.error(f"初始化環境和智能體時發生錯誤: {str(e)}")
                return False

            # 添加训练监控指标
            no_trade_episodes = 0  # 连续无交易回合计数
            improvement_threshold = 0.01  # 改进阈值
            
            for episode in range(total_episodes):
                self.training_logger.info(f"\n========== 開始第 {episode + 1}/{total_episodes} 回合訓練 ==========")
                
                # 檢查是否需要停止訓練 (在 episode 開始時)
                if self._check_stop_status():
                    self.training_logger.info(f"检测到停止信号 (episode {episode + 1} 开始)，终止训练")
                    # 在這裡可以考慮是否需要做一些清理或保存最終狀態的操作
                    # self.stop_training() // 或者更通用的清理方法
                    return True # 立即退出 train 方法

                self.episode_start_time = time.time()
                self.env.set_episode(episode)
                if hasattr(self, 'env') and self.env:
                    self.env.trade_type = self.trade_type
                state = self.env.reset()
                self.training_logger.info(f"環境已重置，當前 episode: {self.env.episode}, trade_type: {self.env.trade_type}")
                
                total_reward = 0
                done = False
                step = 0 # 在這裡初始化 step
                
                self.current_progress = (episode / total_episodes) * 100
                self._emit_progress_event(self.current_progress, f'訓練中 - 回合 {episode + 1}/{total_episodes}')

                trades_executed = False # 重置 trades_executed 標記
                while not done:
                    # === 在 step 循环内增加检查点 ===
                    if step > 0 and step % step_check_interval == 0: 
                        if self._check_stop_status():
                            self.training_logger.info(f"检测到停止信号 (episode {episode + 1}, step {step})，终止训练")
                            # 同樣，這裡可以考慮清理操作
                            # self.stop_training()
                            return True # 立即退出 train 方法
                    # === 检查点结束 ===

                    actions = self.agent.act(state)
                    next_state, reward, done, info = self.env.step(actions)
                    
                    if info.get('trade_executed', False):
                        trades_executed = True # 只要本回合有一次交易，就標記為 True
                    
                    self.agent.remember(state, actions, reward, next_state, done)
                    state = next_state
                    total_reward += reward
                    step += 1
                    
                    if len(self.agent.memory) > self.config['training_parameters']['batch_size']:
                        self.agent.replay(self.config['training_parameters']['batch_size'])

                    if done:
                        metrics = self.env.get_portfolio_metrics()
                        self.data_service.save_evaluation(episode, self.env, eval_type=self.trade_type)
                        
                        self.training_logger.info(
                            f"\n回合 {episode + 1} 總結:\n"
                            f"總步數: {step}\n"
                            f"總獎勵: {total_reward:.4f}\n"
                            f"探索率: {self.agent.epsilon:.4f}\n"
                            f"執行時間: {time.time() - self.episode_start_time:.2f} 秒"
                        )
                        break
                
                # 回合結束，記錄統計信息
                episode_time = time.time() - self.episode_start_time
                self.training_logger.info(f"\n========== 第 {episode + 1} 回合結束 ==========")
                self.training_logger.info(f"總步數: {step}")
                self.training_logger.info(f"總獎勵: {total_reward:.4f}")
                
                # 打印當前回合訓練評估指標
                self.training_logger.info(f"\n當前回合訓練評估指標：")
                self.training_logger.info(f"夏普比率: {metrics.get('sharpe_ratio', 0):.4f}")
                self.training_logger.info(f"總收益率: {metrics.get('total_return', 0):.2%}")
                self.training_logger.info(f"最大回撤: {metrics.get('max_drawdown', 0):.2%}")
                
                # 檢查是否有交易發生
                if not trades_executed : # 檢查本回合是否真的沒有交易
                    no_trade_episodes += 1
                    if no_trade_episodes >= 10:
                        self.training_logger.warning("连续多回合无交易，调整探索率")
                        self.agent.epsilon = min(1.0, self.agent.epsilon * 1.2)
                        no_trade_episodes = 0
                else:
                    no_trade_episodes = 0 # 如果有交易，重置計數器
                
                # 每回合結束後更新目標網絡
                self.agent.update_target_model()

                # === 修改回測邏輯 ===
                if (episode + 1) % self.backtest_interval == 0:  # 每 self.backtest_interval 回合執行回測
                    self.training_logger.info(f"\n--- 執行第 {episode + 1} 回合回測評估 ---")
                    # 設置回測類型
                    original_trade_type = self.trade_type
                    self.trade_type = 'B'
                    if hasattr(self, 'env') and self.env:
                        self.env.trade_type = 'B' # 確保環境也知道是回測
                    
                    try:
                        # backtest 方法內部會調用 self.data_service.save_evaluation 保存 'B' 類型的評估
                        backtest_metrics_comparison = self.backtest(episode=episode) 
                        self.training_logger.info(f"回測指標 (用於比較) for episode {episode+1}: {backtest_metrics_comparison}") # 修改日誌
                        
                        # 檢查回測指標是否有效
                        if backtest_metrics_comparison and isinstance(backtest_metrics_comparison, dict):
                            if self._is_better_model(backtest_metrics_comparison):
                                self.training_logger.info("發現更好的模型，更新 best_model_metrics 並保存模型")
                                self.best_model_metrics = backtest_metrics_comparison.copy() # 更新最佳指標
                                self.save_best_model()
                            else:
                                self.training_logger.info("當前模型未超過最佳紀錄，繼續訓練")
                        else:
                            self.training_logger.warning("回測未返回有效指標 (用於比較)，跳過評估")
                            
                    except Exception as e:
                        self.training_logger.error(f"回測過程發生錯誤: {str(e)}")
                        self.training_logger.error(traceback.format_exc())
                    finally:
                        # 回測結束後恢復為訓練類型
                        self.trade_type = original_trade_type
                        if hasattr(self, 'env') and self.env:
                            self.env.trade_type = original_trade_type
                        self.training_logger.info(f"回測結束，trade_type 恢復為: {self.trade_type}")

                # 動態調整學習率
                if episode > 0 and episode % 10 == 0:
                    if total_reward < self.best_total_reward * (1 + improvement_threshold):
                        new_lr = max(1e-5, self.agent.learning_rate * 0.9)  # 設置學習率下限
                        self.agent.model.optimizer.learning_rate.assign(new_lr)
                        self.training_logger.info(f"調整學習率至: {new_lr}")

                # 動態調整探索率衰減
                if episode > total_episodes // 2:
                    self.agent.epsilon_decay = 0.95  # 後半段加快衰減
                else:
                    self.agent.epsilon_decay = 0.99  # 前半段保持較慢衰減

            self.training_logger.info("\n訓練完成！")
            
            # 訓練完成後進行最終回測
            self.training_logger.info("\n開始最終回測評估...")
            original_final_trade_type = self.trade_type
            self.trade_type = 'B'  # 設置為回測類型
            if hasattr(self, 'env') and self.env:
                self.env.trade_type = 'B' # 確保環境也知道是回測
            
            # backtest 方法內部會調用 self.data_service.save_evaluation 保存 'B' 類型的評估
            final_backtest_metrics_comparison = self.backtest(episode=total_episodes-1) 
            self.training_logger.info(f"最終回測績效 (用於比較): {final_backtest_metrics_comparison}") # 修改日誌
            
            # === 新增：檢查最終回測的模型是否更佳並保存 ===
            if final_backtest_metrics_comparison and isinstance(final_backtest_metrics_comparison, dict):
                if self._is_better_model(final_backtest_metrics_comparison):
                    self.training_logger.info("最終回測的模型優於先前所有模型，更新 best_model_metrics 並保存模型。")
                    self.best_model_metrics = final_backtest_metrics_comparison.copy() # 更新最佳指標
                    self.save_best_model()
                else:
                    self.training_logger.info("最終回測的模型未超越先前最佳紀錄，不額外保存。")
            else:
                self.training_logger.warning("最終回測未返回有效指標，跳過模型比較與保存。")
            # === 新增結束 ===
            
            # 保存交易歷史 (交易歷史的 type 已在 env 中處理)
            self._save_trade_history() 
            # 最終回測的評估指標已在 backtest 方法內部通過 data_service 保存
            
            self.trade_type = original_final_trade_type  # 恢復為訓練類型
            if hasattr(self, 'env') and self.env:
                self.env.trade_type = original_final_trade_type
            
            return True
            
        except Exception as e:
            self._emit_error_event(str(e), "訓練過程中發生錯誤")
            self.training_logger.error(f"訓練過程中發生錯誤: {str(e)}")
            self.training_logger.error(traceback.format_exc())
            return False

    def backtest(self, episode: int = -1) -> Dict:
        """執行回測
        
        Args:
            episode: 當前回合數，-1 表示最終回測
            
        Returns:
            Dict: 回測指標 (簡化版，用於比較模型好壞)
        """
        try:
            self.training_logger.info(f"\n開始回測評估...")
            # 1. 完整保存當前狀態
            current_weights = self.agent.model.get_weights()
            original_epsilon = self.agent.epsilon
            original_if_train = self.env.if_train
            original_trade_type = self.env.trade_type
            
            # 2. 完整切換到回測模式
            self.env.if_train = False
            self.env.trade_type = 'B'
            self.env.data = self.env.test_data
            state = self.env.reset()
            
            # 3. 設置動態探索率
            self.agent.epsilon = max(0.1, original_epsilon * 0.5)
            
            # 4. 添加回測開始日誌
            self.training_logger.info(f"開始回測評估 (episode {episode})")
            self.training_logger.info(f"初始探索率: {self.agent.epsilon:.4f}")
            
            # 4. 執行回測
            total_reward = 0
            done = False
            step = 0
            trades_executed = 0
            
            while not done:
                # 動態調整探索率
                if step % 50 == 0:  # 每50步調整一次
                    self.agent.epsilon = max(0.05, self.agent.epsilon * 0.95)  # 緩慢降低探索率
                    self.training_logger.info(f"回測步驟 {step}: 當前探索率 = {self.agent.epsilon:.4f}")
                
                actions = self.agent.act(state)
                next_state, reward, done, info = self.env.step(actions)
                
                if info.get('trade_executed', False):
                    trades_executed += 1
                    self.training_logger.info(f"回測步驟 {step}: 執行交易，動作值={actions}, 獎勵={reward:.4f}")
                
                state = next_state
                total_reward += reward
                step += 1
                
                if step % 20 == 0:
                    self.training_logger.info(f"回測進度: {step} 步, 已執行 {trades_executed} 筆交易")
            
            # 5. 計算回測指標
            backtest_metrics = self.env.get_portfolio_metrics()
            
            # 添加：保存回測評估記錄
            if hasattr(self, 'data_service') and self.data_service:
                self.data_service.save_evaluation(
                    episode=episode,
                    env=self.env,
                    eval_type='B'  # 明確指定為回測類型
                )
                self.training_logger.info(f"回測評估指標已保存 (episode {episode})")
            
            # 添加回測結束日誌
            self.training_logger.info(f"回測完成: 總步數={step}, 總交易數={trades_executed}, 總獎勵={total_reward:.4f}")
            
            # 回測結束後獲取結果
            backtest_results = self.env.get_backtest_results()
            
            # 保存回測結果
            if hasattr(self, 'data_service') and self.data_service:
                self.data_service.save_backtest_results(backtest_results, episode)
            
            return backtest_results
            
        except Exception as e:
            self.training_logger.error(f"回測過程發生錯誤: {str(e)}")
            return {}
            
        finally:
            # 6. 完整恢復原始狀態
            self.agent.model.set_weights(current_weights)
            self.agent.epsilon = original_epsilon
            self.env.if_train = original_if_train
            self.env.trade_type = original_trade_type
            if original_if_train:
                self.env.data = self.env.train_data
                self.env.reset()

    def _is_better_model(self, metrics: Dict) -> bool:
        """判斷是否是更好的模型"""
        self.training_logger.info(f"--- _is_better_model CALLED ---") # 新增日誌
        self.training_logger.info(f"Current metrics for comparison: {metrics}") # 新增日誌
        self.training_logger.info(f"Best model metrics so far: {getattr(self, 'best_model_metrics', 'Not set yet')}") # 新增日誌

        if not metrics:
            self.training_logger.warning("_is_better_model: Received empty or None metrics. Returning False.") # 新增日誌
            return False
            
        try:
            current_total_return = metrics.get('total_return', 0)
            current_max_drawdown = metrics.get('max_drawdown', 1) # 假設回撤是負數或0，越接近0越好
            current_annual_return = metrics.get('annual_return', 0)

            # 確保指標是數值類型
            if not all(isinstance(val, (int, float)) for val in [current_total_return, current_max_drawdown, current_annual_return]):
                self.training_logger.error(f"_is_better_model: Non-numeric value in current metrics. TR:{current_total_return}, MD:{current_max_drawdown}, AR:{current_annual_return}. Returning False.")
                return False

            current_score = (
                current_total_return * 0.4 +
                (1 - abs(current_max_drawdown)) * 0.3 + # abs() 確保處理正負回撤值
                current_annual_return * 0.3
            )
            self.training_logger.info(f"Calculated current_score: {current_score:.4f}") # 新增日誌
        
            if not hasattr(self, 'best_model_metrics') or self.best_model_metrics is None: # 修正：更嚴謹的初次檢查
                self.training_logger.info("_is_better_model: First evaluation or no best_model_metrics. Setting current as best.") # 新增日誌
                self.best_model_metrics = metrics.copy() # 保存副本
                # 注意：這裡第一次比較時，應該直接認為當前是最佳並觸發保存
                # 但 _is_better_model 的職責是比較，實際保存由外部邏輯決定
                # 所以，這裡的 self.best_model_metrics 的更新應該在外部判斷後
                # 或者，如果希望第一次必定保存，外部邏輯需要在調用 _is_better_model 前處理
                # 目前的結構是，如果 _is_better_model 返回 True，外部才保存，並更新 self.best_model_metrics (通過 _update_best_model)
                # 所以，如果 self.best_model_metrics 未設定，我們應該讓 current_score > best_score (設 best_score 為負無窮)
                best_score = float('-inf') # 確保第一次比較時 current_score 更大
            else:
                best_total_return = self.best_model_metrics.get('total_return', 0)
                best_max_drawdown = self.best_model_metrics.get('max_drawdown', 1)
                best_annual_return = self.best_model_metrics.get('annual_return', 0)

                if not all(isinstance(val, (int, float)) for val in [best_total_return, best_max_drawdown, best_annual_return]):
                    self.training_logger.error(f"_is_better_model: Non-numeric value in best_model_metrics. TR:{best_total_return}, MD:{best_max_drawdown}, AR:{best_annual_return}. Considering current as better.")
                    # 如果舊的最佳指標有問題，可能也傾向於接受新的
                    best_score = float('-inf') 
                else:
                    best_score = (
                        best_total_return * 0.4 +
                        (1 - abs(best_max_drawdown)) * 0.3 +
                        best_annual_return * 0.3
                    )
            self.training_logger.info(f"Calculated best_score: {best_score:.4f}") # 新增日誌
        
            is_better = current_score > best_score
            if is_better:
                self.training_logger.info(f"_is_better_model: New model IS BETTER. Current score {current_score:.4f} > Best score {best_score:.4f}")
                # 更新 best_model_metrics 的操作移到調用 _is_better_model 之後的 if 塊中
            else:
                self.training_logger.info(f"_is_better_model: New model IS NOT BETTER. Current score {current_score:.4f} <= Best score {best_score:.4f}")
            return is_better
            
        except Exception as e:
            self.training_logger.error(f"比較模型績效時發生錯誤: {str(e)}")
            self.training_logger.error(f"Error with metrics: current={metrics}, best_so_far={getattr(self, 'best_model_metrics', 'Not set yet')}")
            self.training_logger.error(traceback.format_exc())
            return False

    def _update_best_model(self, episode: int, metrics: Dict):
        """更新最佳模型記錄"""
        self.best_model_metrics = {
                'episode': episode,
            'sharpe_ratio': metrics['sharpe_ratio'],
            'total_return': metrics['total_return'],
            'max_drawdown': metrics['max_drawdown']
        }
        self.best_model_weights = self.agent.model.get_weights()

    def _print_metrics(self, metrics: Dict):
        """打印評估指標"""
        print("\n績效評估:")
        print(f"夏普比率: {metrics['sharpe_ratio']:.4f}")
        print(f"總收益率: {metrics['total_return']:.2%}")
        print(f"最大回撤: {metrics['max_drawdown']:.2%}")
        print(f"年化收益率: {metrics['annual_return']:.2%}")
        print("\n分期收益率:")
        print(f"30天: {metrics['period_returns']['30d']:.2%}")
        print(f"90天: {metrics['period_returns']['90d']:.2%}")
        print(f"180天: {metrics['period_returns']['180d']:.2%}")
        print(f"360天: {metrics['period_returns']['360d']:.2%}")
        print("-" * 50)

    def get_current_status(self):
        """獲取模型的當前狀態"""
        return {
            'episode': self.episode,
            'current_progress': self.current_progress,
            'max_drawdown': self.max_drawdown,
            'best_model_metrics': self.best_model_metrics,
            'no_improvement_count': self.no_improvement_count
        }

    def _trade(self, actions):
        """執行交易"""
        # 在 _trade 方法開始時添加日誌
        self.training_logger.info(f"\n開始執行交易:")
        self.training_logger.info(f"當前現金餘額: {self.cash_balance}")
        self.training_logger.info(f"當前投資組合價值: {self.portfolio_value}")
        self.training_logger.info(f"動作值: {actions}")
        
        trades_executed = []
        reward = 0
        prev_portfolio_value = self.portfolio_value
        
        # 获取当前交易日期和時間
        current_trade_date = self._get_date()
        current_time = datetime.now().strftime("%H%M")
        
        # 生成檔案名
        file_date = current_trade_date.strftime("%Y%m%d")
        trade_file_name = f"trades_{self.file_prefix}.{file_date}.{current_time}.csv"
        eval_file_name = f"evaluation_{self.file_prefix}.{file_date}.{current_time}.csv"
        
        # 如果是新的一天，重置交易記錄
        if self.day > 0 and self.day % 1 == 0:
            self.daily_traded_stocks.clear()
        
        # 先計算當前的投資組合價值
        current_total_value = self.cash_balance + sum(
            self.shares[stock] * float(self.data[stock].iloc[self.day - 1]['close'] if self.day > 0 else self.data[stock].iloc[0]['close'])
            for stock in self.stock_list
        )
        
        # 打印當前動作值和投資組合狀態
        log_msg = "\n當前投資組合狀態:\n"
        log_msg += f"現金餘額: {self.cash_balance:.2f}\n"
        log_msg += f"投資組合總值: {current_total_value:.2f}\n"
        log_msg += f"最大倉位比例: {self.max_position_ratio:.2%}\n"
        
        log_msg += "\n當前動作值:\n"
        for i, stock in enumerate(self.stock_list):
            trade_price = float(self.data[stock].iloc[self.day - 1]['close'] if self.day > 0 else self.data[stock].iloc[0]['close'])
            log_msg += f"{stock}: 動作值={actions[i]:.4f}, 交易價格={trade_price:.2f}\n"
        
        self.training_logger.info(log_msg)
        
        for i, stock in enumerate(self.stock_list):
            # ... existing code ...
            
            # 買入邏輯中的 trade_info：
            if action_value > 0 and self.cash_balance > 0:
                # ... 其他買入邏輯保持不變 ...
                
                if shares_to_buy >= self.min_trade_unit:
                    # ... 計算交易成本等邏輯保持不變 ...
                    
                    # 更新持倉和平均成本
                    current_shares = self.shares.get(stock, 0)
                    current_cost_basis = self.cost_basis.get(stock, 0)
                    
                    # 計算新的平均成本
                    total_shares = current_shares + shares_to_buy
                    total_cost = (current_shares * current_cost_basis) + (shares_to_buy * trade_price)
                    new_cost_basis = total_cost / total_shares if total_shares > 0 else 0
                    
                    # 更新持倉資訊
                    self.shares[stock] = total_shares
                    self.cost_basis[stock] = new_cost_basis
                    
                    trade_info = {
                        'ticker': stock,
                        'action': 'buy',
                        'action_value': action_value,
                        'quantity': shares_to_buy,
                        'price': trade_price,
                        'amount': total_cost,
                        'commission': commission,
                        'txn_pl': txn_pl,
                        'total_pl': self.total_pl[stock],
                        'position': self.shares[stock],
                        'cash_balance': self.cash_balance,
                        'avg_cost': new_cost_basis,  # 使用新計算的平均成本
                        'feature_values': {
                            feature: float(stock_data[feature])
                            for feature in norm_columns
                        }
                    }
                    
            # 賣出邏輯中的 trade_info：
            elif action_value < 0 and self.shares.get(stock, 0) > 0:
                # ... 其他賣出邏輯保持不變 ...
                
                if shares_to_sell >= self.min_trade_unit:
                    # ... 計算交易成本等邏輯保持不變 ...
                    
                    # 取得當前平均成本（用於計算損益）
                    current_cost_basis = self.cost_basis[stock]
                    
                    # 計算當次損益
                    txn_pl = (trade_price - current_cost_basis) * shares_to_sell - commission
                    
                    # 更新持倉
                    remaining_shares = self.shares[stock] - shares_to_sell
                    self.shares[stock] = remaining_shares
                    
                    # 只有在全部賣出時才重置平均成本
                    if remaining_shares == 0:
                        self.cost_basis[stock] = 0
                    
                    trade_info = {
                        'ticker': stock,
                        'action': 'sell',
                        'action_value': action_value,
                        'quantity': -shares_to_sell,
                        'price': trade_price,
                        'amount': total_revenue,
                        'commission': commission,
                        'txn_pl': txn_pl,
                        'total_pl': self.total_pl[stock],
                        'position': remaining_shares,
                        'cash_balance': self.cash_balance,
                        'avg_cost': self.cost_basis[stock],  # 使用當前的平均成本
                        'feature_values': {
                            feature: float(stock_data[feature])
                            for feature in norm_columns
                        }
                    }

    def _save_trade_history(self):
        """保存交易歷史"""
        if not self.trade_history: # RLModelTrainer 本身的 trade_history 似乎沒有被使用，交易記錄直接由 env -> dataservice
            # 檢查 self.env.trades 是否有數據，或者依賴 DataService 自動處理
            # 目前的邏輯是 env 在 step 中調用 data_service.save_trade()
            # 所以 RLModelTrainer._save_trade_history() 可能不需要做太多事，或者可以移除
            # 除非 self.trade_history 是用來收集 env 返回的 trades_executed
            self.training_logger.info("RLModelTrainer._save_trade_history: self.trade_history 是空的，交易歷史由 DataService 處理。")
            return 
            
        # 以下是原始邏輯，如果 self.trade_history 被填充了則會執行
        timestamp = self._get_file_timestamp()
        trade_file = os.path.join(
            os.path.dirname(__file__),
            'data',
            'trade_history',
            f'trades_{self.file_prefix}.{timestamp}.csv' # 這會創建一個獨立的交易文件
        )
        
        os.makedirs(os.path.dirname(trade_file), exist_ok=True)
        df = pd.DataFrame(self.trade_history)
        df.to_csv(trade_file, index=False)
        self.training_logger.info(f"RLModelTrainer._save_trade_history: 交易歷史已保存到 {trade_file}")

def main():
    """主入口函數，用於直接執行訓練"""
    try:
        # 配置日誌
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 創建模型ID（使用時間戳）
        model_id = f"model_{int(time.time())}"
        
        # 讀取 RL_EnvConfig.json 配置
        config_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'RL_EnvConfig.json')
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        # 找到 v0.0.2 版本的配置
        target_version = "v0.0.2"
        config = None
        for cfg in config_data['configs']:
            if cfg['version'] == target_version:
                config = cfg['parameters']
                break
        
        if config is None:
            raise ValueError(f"找不到版本 {target_version} 的配置")

        # 創建訓練器
        trainer = RLModelTrainer(model_id=model_id, config=config)
        
        # 開始訓練
        logger.info(f"開始訓練模型 {model_id}，使用配置版本 {target_version}")
        success = trainer.train()
        
        if success:
            logger.info(f"模型 {model_id} 訓練完成")
        else:
            logger.error(f"模型 {model_id} 訓練失敗")
    except Exception as e:
        logger.error(f"執行訓練時發生錯誤: {str(e)}")
        logger.error(traceback.format_exc())


if __name__ == "__main__":
    main() 