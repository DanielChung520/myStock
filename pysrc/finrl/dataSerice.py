import os
import csv
import json
import logging
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any
import traceback
import uuid
import pandas as pd

logger = logging.getLogger(__name__)
current_date = datetime.now().strftime('%Y%m%d')

class FinRLDataService:
    """数据服务类（单例模式）"""
    _instances = {}
    _file_timestamps = {}  # 用于存储每个 portfolio 的时间戳
    
    @classmethod
    def get_instance(cls, model_id: str = None, config: Dict[str, Any] = None, portfolio_name: str = None):
        """获取数据服务实例（单例模式）"""
        try:
            # 获取 portfolio_name（必须提供）
            if not portfolio_name:
                if config and config.get('data_settings', {}).get('portfolio_name'):
                    portfolio_name = config['data_settings']['portfolio_name']
                else:
                    logger.error("未提供 portfolio_name，配置信息：", config)
                    raise ValueError("必须提供 portfolio_name")
            
            instance_key = portfolio_name
            logger.info(f"使用投资组合名称: {instance_key}")
            
            # 如果实例不存在，创建新实例
            if instance_key not in cls._instances:
                # 生成时间戳（只在第一次创建实例时生成）
                if instance_key not in cls._file_timestamps:
                    current_time = datetime.now()
                    cls._file_timestamps[instance_key] = current_time.strftime('%Y%m%d-%H%M')
                
                logger.info(f"创建新实例 - portfolio_name: {instance_key}, timestamp: {cls._file_timestamps[instance_key]}")
                
                # 创建新实例
                cls._instances[instance_key] = cls(
                    model_id=model_id,
                    config=config,
                    portfolio_name=instance_key,
                    timestamp=cls._file_timestamps[instance_key]
                )
            else:
                logger.info(f"使用现有实例 - portfolio_name: {instance_key}")
                # 更新现有实例的 model_id（如果需要）
                if model_id:
                    cls._instances[instance_key].model_id = model_id
                    logger.info(f"更新实例 model_id: {model_id}")
            
            return cls._instances[instance_key]
            
        except Exception as e:
            logger.error(f"获取实例时发生错误: {str(e)}")
            logger.error(f"参数 - model_id: {model_id}, portfolio_name: {portfolio_name}")
            logger.error(f"配置: {config}")
            logger.error(traceback.format_exc())
            raise

    def __init__(self, model_id: str = None, config: Dict[str, Any] = None, portfolio_name: str = None, timestamp: str = None):
        """初始化数据服务"""
        try:
            # 验证必要参数
            if not portfolio_name:
                raise ValueError("portfolio_name 是必需的参数")
                
            # 如果实例已存在，复制其属性
            if portfolio_name in self._instances:
                existing_instance = self._instances[portfolio_name]
                # 复制现有实例的属性
                for attr, value in existing_instance.__dict__.items():
                    setattr(self, attr, value)
                logger.info(f"复制现有实例属性 - portfolio_name: {portfolio_name}")
                return
                
            # 设置基本属性
            self.portfolio_name = portfolio_name
            self.model_id = model_id or str(uuid.uuid4())
            self.config = config
            
            logger.info(f"初始化新实例 - portfolio_name: {portfolio_name}, model_id: {self.model_id}")
            
            # 设置数据存储路径
            self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
            self.models_dir = os.path.join(self.data_dir, 'models')
            self.trade_history_dir = os.path.join(self.data_dir, 'trade_history')
            self.evaluation_dir = os.path.join(self.data_dir, 'evaluation')
            
            # 创建必要的目录
            os.makedirs(self.data_dir, exist_ok=True)
            os.makedirs(self.models_dir, exist_ok=True)
            os.makedirs(self.trade_history_dir, exist_ok=True)
            os.makedirs(self.evaluation_dir, exist_ok=True)
            
            # 使用传入的时间戳或生成新的
            self.timestamp = timestamp or datetime.now().strftime('%Y%m%d-%H%M')
            
            # 设置文件名前缀
            self.file_prefix = f"{self.portfolio_name}_{self.timestamp}"
            
            # 设置文件路径
            self.trade_history_file = os.path.join(
                self.trade_history_dir,
                f'trades_{self.file_prefix}.csv'
            )
            self.evaluation_file = os.path.join(
                self.evaluation_dir,
                f'evaluation_{self.file_prefix}.csv'
            )
            self.model_file = os.path.join(
                self.models_dir,
                f'model_{self.file_prefix}.h5'
            )
            self.model_config_file = os.path.join(
                self.models_dir,
                f'model_config_{self.file_prefix}.json'
            )
            
            logger.info(f"设置文件路径:")
            logger.info(f"- 交易历史: {self.trade_history_file}")
            logger.info(f"- 评估文件: {self.evaluation_file}")
            logger.info(f"- 模型文件: {self.model_file}")
            logger.info(f"- 模型配置: {self.model_config_file}")
            
            # 初始化 CSV 文件
            self._init_csv_files()
            
            # 本地缓存
            self.trade_history = []
            self.total_pl = {}
            self.evaluation_data = []
            
            # 添加特徵記錄目錄
            self.feature_dir = os.path.join(self.data_dir, 'feature')
            os.makedirs(self.feature_dir, exist_ok=True)
            
            # 設置特徵貢獻度文件路徑
            self.feature_importance_file = os.path.join(
                self.feature_dir,
                f'feature_{self.file_prefix}.csv'
            )
            
            # 初始化特徵貢獻度文件
            self._init_feature_importance_file()
            
            logger.info(f"初始化数据服务完成 - portfolio_name: {self.portfolio_name}")
            
        except Exception as e:
            logger.error(f"初始化实例时发生错误: {str(e)}")
            logger.error(f"参数 - model_id: {model_id}, portfolio_name: {portfolio_name}")
            logger.error(f"配置: {config}")
            logger.error(traceback.format_exc())
            raise

    def _init_csv_files(self):
        """初始化 CSV 文件，創建表頭"""
        # 交易歷史 CSV 表頭
        trade_headers = [
            'model_id', 'type', 'episode', 'step', 'trade_date', 'ticker',
            'action', 'action_value', 'reward', 'quantity', 'price_per_share', 'cost_amt', 'rev_amt',
            'commission', 'slippage', 'txn_pl', 'total_pl', 'position','position_value',
            'cash_balance', 'portfolio_value', 'daily_return', 'avg_cost','timestamp'
        ]
        
        # 評估指標 CSV 表頭
        eval_headers = [
            'model_id', 'type', 'episode', 'ticker', 'total_trades',
            'win_rate', 'total_pl', 'sharpe_ratio', 'sortino_ratio',
            'max_drawdown', 'volatility', 'avg_return',
            'return_30d', 'return_90d', 'return_180d', 'return_360d',
            'annual_return', 'position_pl', 'cash_ratio',
            'portfolio_value', 'daily_return', 'trade_date', 'timestamp'
        ]
        
        # 創建交易歷史 CSV
        if not os.path.exists(self.trade_history_file):
            with open(self.trade_history_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(trade_headers)
        
        # 創建評估指標 CSV
        if not os.path.exists(self.evaluation_file):
            with open(self.evaluation_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(eval_headers)

    def _init_feature_importance_file(self):
        """初始化特征重要性文件"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        filename = f"importance_{self.portfolio_name}_{timestamp}.csv"
        self.feature_importance_file = os.path.join(
            os.path.dirname(__file__), 
            'data', 
            'feature',
            filename
        )
        
        # 确保目录存在
        os.makedirs(os.path.dirname(self.feature_importance_file), exist_ok=True)
        
        # 如果文件不存在，创建文件并写入表头
        if not os.path.exists(self.feature_importance_file):
            with open(self.feature_importance_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'model_id', 'episode', 'step', 'ticker', 'feature',
                    'score', 'reward_corr', 'action_corr', 'timestamp'
                ])
                writer.writeheader()

    def save_feature_importance(self, feature_importance: Dict):
        """保存特徵貢獻度記錄
        
        Args:
            feature_importance: 特徵貢獻度字典，包含以下欄位：
                - episode: 回合數
                - step: 步數
                - ticker: 股票代碼
                - feature: 特徵名稱
                - score: 重要性分數
                - reward: 獎勵相關性
                - action: 動作相關性
                - timestamp: 時間戳
        """
        try:
            # 檢查是否有特徵貢獻度數據
            if not feature_importance:
                logger.warning("特征重要性数据为空，跳过保存")
                return
            
            file_path = self._get_feature_importance_path()
            logger.info(f"準備保存特征重要性數據到: {file_path}")
            
            for feature_key, feature_data in feature_importance.items():
                row = {
                    'model_id': self.model_id,
                    'episode': feature_data['episode'],
                    'step': feature_data['step'],
                    'ticker': feature_data['ticker'],
                    'feature': feature_data['feature'],
                    'score': feature_data['score'],
                    'reward_corr': feature_data['reward_corr'],
                    'action_corr': feature_data['action_corr'],
                    'timestamp': feature_data['timestamp']
                }
                
                # 將數據追加到CSV文件
                with open(file_path, 'a', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=list(row.keys()))
                    writer.writerow(row)
                
                logger.info(f"已保存特征 {feature_data['feature']} 的重要性數據")
            
        except Exception as e:
            logger.error(f"保存特徵貢獻度時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())

    def save_trade(self, transaction: Dict) -> None:
        """保存交易记录到 CSV 文件"""
        try:
            # 检查必要的字段是否存在
            required_fields = ['ticker', 'action', 'quantity', 'price_per_share', 'cost_amt', 
                               'rev_amt', 'commission', 'position_value'
                               ]
            missing_fields = [field for field in required_fields if field not in transaction]
            if missing_fields:
                logger.error(f"交易记录缺少必要字段: {missing_fields}")
                logger.error(f"当前交易记录: {transaction}")
                return

            # 添加调试日志
            logger.info(f"\n=== 开始保存交易记录 ===")
            logger.info(f"工作目录: {os.getcwd()}")
            logger.info(f"文件绝对路径: {os.path.abspath(self.trade_history_file)}")
            logger.info(f"交易信息: {transaction}")
            
            # 确保目录存在
            trade_dir = os.path.dirname(self.trade_history_file)
            logger.info(f"创建目录: {trade_dir}")
            os.makedirs(trade_dir, mode=0o755, exist_ok=True)
            
            # 准备 CSV 行数据
            trade_data = [
                transaction.get('model_id', self.model_id),
                transaction.get('type', 'T'),
                transaction.get('episode', 0),
                transaction.get('step', 0),
                transaction.get('trade_date', datetime.now().strftime('%Y-%m-%d')),
                transaction['ticker'],
                transaction['action'],
                round(float(transaction.get('action_value',0)), 4),
                round(float(transaction.get('reward', 0)), 4),
                transaction['quantity'],
                round(float(transaction['price_per_share']), 4),
                round(float(transaction['cost_amt']), 2),  # 交易金额
                round(float(transaction['rev_amt']), 2),
                round(float(transaction['commission']), 2),
                round(float(transaction.get('slippage', 0)), 2),
                round(float(transaction.get('txn_pl', 0)), 2),
                round(float(transaction.get('total_pl', 0)), 2),
                int(transaction.get('position', 0)),
                round(float(transaction.get('position_value', 0)), 2),
                round(float(transaction.get('cash_balance', 0)), 2),
                round(float(transaction.get('portfolio_value', 0)), 2),
                round(float(transaction.get('daily_return', 0)), 4),
                round(float(transaction.get('avg_cost', 0)), 4),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ]
            
            # 检查文件是否存在
            file_exists = os.path.exists(self.trade_history_file)
            logger.info(f"文件是否存在: {file_exists}")
            if file_exists:
                logger.info(f"当前文件大小: {os.path.getsize(self.trade_history_file)} 字节")
            
            # 写入模式选择
            mode = 'a' if file_exists and os.path.getsize(self.trade_history_file) > 0 else 'w'
            logger.info(f"使用{mode}模式打开文件")
            
            # 写入数据
            try:
                logger.info(f"开始写入文件...")
                with open(self.trade_history_file, mode, newline='', encoding='utf-8', buffering=1) as f:
                    writer = csv.writer(f)
                    
                    # 如果是新文件，写入表头
                    if mode == 'w':
                        logger.info("写入表头")
                        headers = [
                            'model_id', 'type', 'episode', 'step', 'trade_date', 'ticker',
                            'action', 'action_value', 'reward', 'quantity', 'price_per_share', 'cost_amt', 'rev_amt',
                            'commission', 'slippage', 'txn_pl', 'total_pl', 'position',
                            'cash_balance', 'portfolio_value', 'daily_return', 'timestamp'
                        ]
                        writer.writerow(headers)
                        f.flush()
                        logger.info("表头写入完成")
                    
                    # 写入交易数据
                    logger.info(f"写入交易数据: {trade_data}")
                    writer.writerow(trade_data)
                    f.flush()
                    os.fsync(f.fileno())
                    logger.info("交易数据写入完成")
            
            except IOError as e:
                logger.error(f"写入文件时发生 IO 错误: {str(e)}")
                logger.error(f"文件路径: {self.trade_history_file}")
                logger.error(f"写入模式: {mode}")
                raise
            
            # 立即验证写入
            try:
                # 确保文件被正确关闭和刷新
                import time
                time.sleep(0.1)  # 给文件系统一点时间完成写入
                
                if os.path.exists(self.trade_history_file):
                    file_size = os.path.getsize(self.trade_history_file)
                    logger.info(f"验证文件大小: {file_size} 字节")
                    
                    with open(self.trade_history_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        lines = content.splitlines()
                        logger.info(f"验证文件行数: {len(lines)}")
                        logger.info(f"文件内容预览:")
                        # for i, line in enumerate(lines):
                        #     logger.info(f"第{i+1}行: {line[:100]}...")  # 只显示前100个字符
                else:
                    logger.error(f"验证失败：文件不存在 {self.trade_history_file}")
                    return
                
                # 更新本地缓存
                self.trade_history.append(transaction)
                
                # 更新累计损益
                ticker = transaction['ticker']
                if ticker not in self.total_pl:
                    self.total_pl[ticker] = 0
                self.total_pl[ticker] += float(transaction.get('total_pl', 0))
                
                logger.info(f"=== 交易记录保存成功 ===")
                logger.info(f"股票: {transaction['ticker']}")
                logger.info(f"动作: {transaction['action']}")
                logger.info(f"文件路径: {self.trade_history_file}")
                logger.info(f"文件大小: {os.path.getsize(self.trade_history_file)} 字节")
                
            except Exception as e:
                logger.error(f"验证写入时发生错误: {str(e)}")
                logger.error(f"文件路径: {self.trade_history_file}")
                logger.error(traceback.format_exc())
                raise
            
        except Exception as e:
            logger.error(f"保存交易记录时发生错误: {str(e)}")
            logger.error(f"文件路径: {self.trade_history_file}")
            logger.error(traceback.format_exc())
            raise

    def save_evaluation(self, episode: int, env, eval_type: str = 'T') -> None:
        """保存评估指标
        
        Args:
            episode: 当前回合数
            env: 交易环境实例
            eval_type: 评估类型，'T' 为训练评估，'B' 为回测评估
        """
        try:
            metrics = env.get_portfolio_metrics()
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            trade_date = env._get_date()
            
            # 使用环境中的回合总损益
            episode_total_pl = env.episode_total_pl if hasattr(env, 'episode_total_pl') else 0.0
            
            # 获取每日报酬率
            daily_return = 0
            if len(env.portfolio_return_history) > 0:
                daily_return = env.portfolio_return_history[-1]
            
            # 获取共同指标 (Portfolio 级别)
            portfolio_total_trades = metrics.get('total_trades', 0) # <--- 從 metrics 獲取 portfolio 級別的總交易次數
            
            common_metrics = {
                'sharpe_ratio': self._calculate_sharpe_ratio(env.portfolio_return_history),
                'sortino_ratio': self._calculate_sortino_ratio(env.portfolio_return_history),
                'max_drawdown': self._calculate_max_drawdown(env.portfolio_value_history),
                'volatility': self._calculate_volatility(env.portfolio_return_history),
                'avg_return': np.mean(env.portfolio_return_history) if env.portfolio_return_history else 0,
                'period_returns': metrics['period_returns'],
                'annual_return': metrics['annual_return']
            }
            
            # 获取每支股票的评估指标
            for ticker in env.stock_list:
                stock_specific_info = metrics.get(ticker, {}) # 從 portfolio metrics 中獲取該股票的特定信息 (如未實現損益)
                
                # 获取该股票的总盈亏 (來自 DataService 自己的累計)
                stock_total_pl = self.total_pl.get(ticker, 0) # 這是 DataService 累計的個股損益
                
                # 生成评估数据
                evaluation_data = [
                    self.portfolio_name,
                    eval_type,
                    episode,
                    ticker,
                    portfolio_total_trades,
                    self._calculate_win_rate(ticker),
                    episode_total_pl,  # 使用回合总损益而不是累计总损益
                    common_metrics['sharpe_ratio'],
                    common_metrics['sortino_ratio'],
                    common_metrics['max_drawdown'],
                    common_metrics['volatility'],
                    common_metrics['avg_return'],
                    common_metrics['period_returns']['30d'] * 100,
                    common_metrics['period_returns']['90d'] * 100,
                    common_metrics['period_returns']['180d'] * 100,
                    common_metrics['period_returns']['360d'] * 100,
                    common_metrics['annual_return'] * 100,
                    stock_specific_info.get('unrealized_pl', 0), # 個股的未實現損益 from metrics[ticker]
                    env.cash_balance / env.portfolio_value if env.portfolio_value > 0 else 0,
                    env.portfolio_value,
                    daily_return * 100,
                    trade_date,
                    timestamp
                ]
                
                # 写入 CSV 文件
                file_exists = os.path.exists(self.evaluation_file)
                mode = 'a' if file_exists and os.path.getsize(self.evaluation_file) > 0 else 'w'
                
                with open(self.evaluation_file, mode, newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    if mode == 'w' or not file_exists or os.path.getsize(self.evaluation_file) == 0: # 如果是新文件或空文件
                        # 評估指標 CSV 表頭
                        eval_headers = [
                            'model_id', 'type', 'episode', 'ticker', 'total_trades',
                            'win_rate', 'total_pl', 'sharpe_ratio', 'sortino_ratio',
                            'max_drawdown', 'volatility', 'avg_return',
                            'return_30d', 'return_90d', 'return_180d', 'return_360d',
                            'annual_return', 'position_pl', 'cash_ratio',
                            'portfolio_value', 'daily_return', 'trade_date', 'timestamp'
                        ]
                        writer.writerow(eval_headers)
                    writer.writerow(evaluation_data)

                # 打印评估信息時也應該使用 portfolio_total_trades
                print(f"\n回合 {episode + 1} {eval_type}评估 - Portfolio: {self.portfolio_name} (記錄 ticker: {ticker})")
                print(f"交易日期: {trade_date}")
                print(f"Portfolio 总交易次数 (本回合): {portfolio_total_trades}") # <--- 修正打印信息
                print(f"个股 ({ticker}) 胜率: {self._calculate_win_rate(ticker):.2%}")
                print(f"个股 ({ticker}) 总损益: {stock_total_pl:.2f}") # 注意這裡的 total_pl 單位
                print(f"夏普比率: {common_metrics['sharpe_ratio']:.4f}")
                print(f"最大回撤: {common_metrics['max_drawdown']:.2%}")
                print(f"个股 ({ticker}) 当前持仓: {env.shares.get(ticker, 0)}")
                print(f"个股 ({ticker}) 未实现损益: {stock_specific_info.get('unrealized_pl', 0):.2f}")
                print("-" * 50)
            
        except Exception as e:
            logger.error(f"保存评估指标时发生错误: {str(e)}")
            logger.error(traceback.format_exc())

    def save_model(self, agent, config: Dict) -> Optional[str]:
        """保存模型和配置
        
        Args:
            agent: 訓練後的模型代理
            config: 模型配置
        """
        try:
            # 保存模型文件
            agent.model.save(self.model_file)

            # 保存模型配置
            with open(self.model_config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            logger.info(f"模型和配置已保存:")
            logger.info(f"- 模型文件: {self.model_file}")
            logger.info(f"- 配置文件: {self.model_config_file}")
            return self.model_file

        except Exception as e:
            logger.error(f"保存模型時發生錯誤: {str(e)}")
            logger.error(traceback.format_exc())
            return None

    def clear_history(self) -> bool:
        """清除所有历史记录"""
        try:
            # 清除交易历史 CSV
            if os.path.exists(self.trade_history_file):
                os.remove(self.trade_history_file)
            
            # 清除评估指标 CSV
            if os.path.exists(self.evaluation_file):
                os.remove(self.evaluation_file)
            
            # 重新初始化 CSV 文件
            self._init_csv_files()
            
            # 清除本地缓存
            self.trade_history = []
            self.total_pl = {}
            
            logger.info(f"已清除模型 {self.model_id} 的所有历史记录")
            return True
            
        except Exception as e:
            logger.error(f"清除历史记录时发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            return False

    def _calculate_sharpe_ratio(self, returns, risk_free_rate=0.02):
        """计算夏普比率"""
        if not returns:
            return 0
        returns = np.array(returns)
        excess_returns = returns - risk_free_rate/252  # 转换为日化无风险利率
        if len(excess_returns) < 2:
            return 0
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252) if np.std(excess_returns) > 0 else 0

    def _calculate_sortino_ratio(self, returns, risk_free_rate=0.02):
        """计算索提诺比率"""
        if not returns:
            return 0
        returns = np.array(returns)
        excess_returns = returns - risk_free_rate/252
        downside_returns = returns[returns < 0]
        if len(downside_returns) < 1:
            return 0
        return np.mean(excess_returns) / np.std(downside_returns) * np.sqrt(252) if np.std(downside_returns) > 0 else 0

    def _calculate_max_drawdown(self, portfolio_values):
        """计算最大回撤
        
        Args:
            portfolio_values: 投资组合价值历史
            
        Returns:
            float: 最大回撤比率
        """
        if not portfolio_values or len(portfolio_values) < 2:
            return 0.0
        
        try:
            portfolio_values = np.array(portfolio_values)
            peak_values = np.maximum.accumulate(portfolio_values)
            drawdowns = (portfolio_values - peak_values) / peak_values
            max_drawdown = abs(np.min(drawdowns))
            return float(max_drawdown) if not np.isnan(max_drawdown) else 0.0
        except Exception as e:
            logger.error(f"计算最大回撤时发生错误: {str(e)}")
            return 0.0

    def _calculate_win_rate(self, ticker: str) -> float:
        """计算特定股票的交易胜率
        
        Args:
            ticker: 股票代码
            
        Returns:
            float: 胜率（0-1之间的数值）
        """
        # 获取该股票的交易记录
        ticker_trades = [t for t in self.trade_history if t['ticker'] == ticker]
        
        if not ticker_trades:
            return 0.0
            
        # 计算获利交易次数（使用 txn_pl 而不是 profit_ratio）
        winning_trades = len([t for t in ticker_trades if float(t.get('txn_pl', 0)) > 0])
        
        return winning_trades / len(ticker_trades)

    def _calculate_volatility(self, returns: List[float]) -> float:
        """计算收益率的波动率（标准差）
        
        Args:
            returns: 收益率列表
            
        Returns:
            float: 波动率
        """
        if not returns:
            return 0.0
            
        # 使用对数收益率计算波动率
        log_returns = np.log1p(returns)
        return np.std(log_returns) * np.sqrt(252)  # 年化波动率

    def _get_current_file_paths(self):
        """获取当前使用的文件路径"""
        return {
            'trade_history': self.trade_history_file,
            'evaluation': self.evaluation_file
        }

    def _get_feature_importance_path(self) -> str:
        """获取特征重要性文件路径"""
        if not hasattr(self, 'feature_importance_file'):
            # 确保初始化了文件路径
            self._init_feature_importance_file()
        return self.feature_importance_file

class CsvReader:
    def __init__(self, data_dir: str = None):
        """初始化 CSV 读取器
        
        Args:
            data_dir: 数据目录路径
        """
        if data_dir is None:
            self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
        else:
            self.data_dir = data_dir
        
        # 设置评估和交易记录目录
        self.evaluation_dir = os.path.join(self.data_dir, 'evaluation')
        self.trade_dir = os.path.join(self.data_dir, 'trade_history')
        
        # 确保目录存在
        os.makedirs(self.evaluation_dir, exist_ok=True)
        os.makedirs(self.trade_dir, exist_ok=True)

    def get_evalue_list(self) -> List[str]:
        """获取 evaluation 目录下所有评估文件的 portfolio_name 列表
        
        Returns:
            List[str]: portfolio_name 列表
        """
        portfolio_names = set()
        for filename in os.listdir(self.evaluation_dir):
            if filename.startswith('evaluation_'):
                # 提取 portfolio_name（在第一个下划线和时间戳之间）
                parts = filename[11:].split('_')  # 去掉 'evaluation_' 前缀
                if len(parts) > 1:
                    portfolio_name = '_'.join(parts[:-1])  # 最后一部分是时间戳
                    portfolio_names.add(portfolio_name)
        return sorted(list(portfolio_names))

    def get_trade_list(self) -> List[str]:
        """获取 trade_history 目录下所有交易文件的 portfolio_name 列表
        
        Returns:
            List[str]: portfolio_name 列表
        """
        # 假設 trade_history 目錄在 finrl/data/trade_history
        trade_dir = os.path.join(os.path.dirname(__file__), 'data', 'trade_history')
        model_ids = []
        for fname in os.listdir(trade_dir):
            if fname.startswith('trades_') and fname.endswith('.csv'):
                # 取出中間的部分
                model_id = fname[len('trades_'):-len('.csv')]
                model_ids.append(model_id)
        return model_ids

    def read_evaluation(self, model_id: str) -> Dict:
        """根據 model_id 讀取指定的評估記錄"""
        evaluation_file = os.path.join(self.evaluation_dir, f"evaluation_{model_id}.csv")
        if not os.path.exists(evaluation_file):
            return {
                'status': 'error',
                'message': f"找不到評估記錄文件: evaluation_{model_id}.csv"
            }
        try:
            with open(evaluation_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                evaluations = [row for row in reader]
            return {
                'status': 'success',
                'data': evaluations
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f"讀取評估記錄時發生錯誤: {str(e)}"
            }

    def read_trades(self, model_id: str) -> Dict:
        """根據 model_id 讀取指定的交易記錄"""
        trade_file = os.path.join(self.trade_dir, f"trades_{model_id}.csv")
        if not os.path.exists(trade_file):
            return {
                'status': 'error',
                'message': f"找不到交易記錄文件: trades_{model_id}.csv"
            }
        try:
            with open(trade_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                trades = [row for row in reader]
            return {
                'status': 'success',
                'data': trades
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f"讀取交易記錄時發生錯誤: {str(e)}"
            }

    def get_model_id_from_eval_filename(self, model_id: str) -> str:
        """根据模型 ID 获取模型 ID"""
        # 假设模型 ID 格式为 '化學工業_YYYYMMDD'
        if model_id:
            return model_id
        return None

class JsonConfigService:
    @staticmethod
    def get_portfolio_list():
        """读取 finrl/data/portfolio.json，回传所有产业名称清单"""
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            portfolio_path = os.path.join(base_dir, 'data', 'portfolio.json')
            with open(portfolio_path, 'r', encoding='utf-8') as f:
                portfolio_data = json.load(f)
            # 产业名称为最外层 key
            return list(portfolio_data.keys())
        except Exception as e:
            logger.error(f"读取 portfolio.json 失败: {str(e)}")
            return []

    @staticmethod
    def get_portfolio(name):
        """根据产业名称，回传该产业下所有股票及相关信息的列表"""
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            portfolio_path = os.path.join(base_dir, 'data', 'portfolio.json')
            with open(portfolio_path, 'r', encoding='utf-8') as f:
                portfolio_data = json.load(f)
            # 取得指定产业下的股票字典
            stocks = portfolio_data.get(name, {})
            # 转为列表 [{symbol: ..., R2: ..., MAE: ..., ...}, ...]
            result = []
            for symbol, info in stocks.items():
                stock_info = {'symbol': symbol}
                stock_info.update(info)
                result.append(stock_info)
            return result
        except Exception as e:
            logger.error(f"读取 portfolio.json 产业 {name} 失败: {str(e)}")
            return []
