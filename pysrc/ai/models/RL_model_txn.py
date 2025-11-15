import uuid
from extensions import db
import bcrypt
import logging
from datetime import datetime
from decimal import Decimal
from sqlalchemy.dialects.mysql import JSON

class ModelEvaluation(db.Model):
    __tablename__ = 'model_evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    model_path = db.Column(db.String(200), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    metrics = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'model_path': self.model_path,
            'ticker': self.ticker,
            'metrics': self.metrics,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class EquityCurve(db.Model):
    __tablename__ = 'equity_curves'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    equity = db.Column(db.Float)
    drawdown = db.Column(db.Float)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'ticker': self.ticker,
            'date': self.date.strftime('%Y-%m-%d'),
            'equity': self.equity,
            'drawdown': self.drawdown
        }

class TradeHistory(db.Model):
    """交易歷史記錄，基於CSV格式"""
    __tablename__ = 'trade_history'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    episode = db.Column(db.Integer, nullable=False)
    step = db.Column(db.Integer, nullable=False)
    trade_date = db.Column(db.DateTime)
    action = db.Column(db.Integer)  # -1: 賣出, 0: 持有, 1: 買入
    quantity = db.Column(db.Integer)
    position = db.Column(db.Integer)
    amount = db.Column(db.Float)
    price_per_share = db.Column(db.Float)
    total_reward = db.Column(db.Float)
    episode_time = db.Column(db.Float)
    
    # 持倉和損益相關
    qoh_value = db.Column(db.Float)  # 持倉價值
    qoh_cost = db.Column(db.Float)   # 持倉平均成本
    txn_pl = db.Column(db.Float)     # 單次交易損益
    total_pl = db.Column(db.Float)   # 總損益
    ttl_pl = db.Column(db.Float)     # 累計損益
    
    # 資金相關
    cash_balance = db.Column(db.Numeric(20, 2))  # 現金餘額
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'ticker': self.ticker,
            'episode': self.episode,
            'step': self.step,
            'trade_date': self.trade_date,
            'action': self.action,
            'quantity': self.quantity,
            'position': self.position,
            'amount': self.amount,
            'price_per_share': self.price_per_share,
            'total_reward': self.total_reward,
            'episode_time': self.episode_time,
            'qoh_value': self.qoh_value,
            'qoh_cost': self.qoh_cost,
            'txn_pl': self.txn_pl,
            'total_pl': self.total_pl,
            'ttl_pl': self.ttl_pl,
            'cash_balance': float(self.cash_balance) if self.cash_balance is not None else None
        }

class MonthlyReturn(db.Model):
    """月度收益表現"""
    __tablename__ = 'monthly_returns'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    month = db.Column(db.Integer, nullable=False)
    return_value = db.Column(db.Float)  # 收益率
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'ticker': self.ticker,
            'year': self.year,
            'month': self.month,
            'return_value': self.return_value
        }

class RiskMetrics(db.Model):
    """風險指標"""
    __tablename__ = 'risk_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    sharpe_ratio = db.Column(db.Float)
    sortino_ratio = db.Column(db.Float)
    max_drawdown = db.Column(db.Float)
    volatility = db.Column(db.Float)
    var_95 = db.Column(db.Float)  # 95% VaR
    cvar_95 = db.Column(db.Float)  # 95% CVaR
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'ticker': self.ticker,
            'date': self.date.strftime('%Y-%m-%d'),
            'sharpe_ratio': self.sharpe_ratio,
            'sortino_ratio': self.sortino_ratio,
            'max_drawdown': self.max_drawdown,
            'volatility': self.volatility,
            'var_95': self.var_95,
            'cvar_95': self.cvar_95
        }

class PerformanceChart(db.Model):
    """績效圖表數據"""
    __tablename__ = 'performance_charts'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(50), nullable=False)
    ticker = db.Column(db.String(20), nullable=False)
    chart_type = db.Column(db.String(50), nullable=False)
    chart_data = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'ticker': self.ticker,
            'chart_type': self.chart_type,
            'chart_data': self.chart_data,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class ModelComparison(db.Model):
    """模型比較"""
    __tablename__ = 'model_comparisons'
    
    id = db.Column(db.Integer, primary_key=True)
    comparison_id = db.Column(db.String(50), nullable=False)
    model_id = db.Column(db.Integer, db.ForeignKey('model_evaluations.id'))
    ticker = db.Column(db.String(20), nullable=False)
    rank = db.Column(db.Integer)
    score = db.Column(db.Float)
    comparison_metrics = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    model = db.relationship('ModelEvaluation')
    
    def to_dict(self):
        return {
            'id': self.id,
            'comparison_id': self.comparison_id,
            'model_id': self.model_id,
            'ticker': self.ticker,
            'rank': self.rank,
            'score': self.score,
            'comparison_metrics': self.comparison_metrics,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class Portfolio(db.Model):
    """投資組合表"""
    __tablename__ = 'portfolios'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    composition = db.Column(JSON)  # 組合成分股及權重
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'portfolio_id': self.portfolio_id,
            'name': self.name,
            'description': self.description,
            'composition': self.composition,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class PortfolioPerformance(db.Model):
    """投資組合績效表"""
    __tablename__ = 'portfolio_performance'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.String(50), nullable=False)
    task_id = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    
    # 資產價值相關
    total_value = db.Column(db.Float)  # 總價值
    cash_balance = db.Column(db.Float)  # 現金餘額
    available_cash = db.Column(db.Float)  # 可用資金
    total_position_value = db.Column(db.Float)  # 總持倉市值
    margin_requirement = db.Column(db.Float)  # 保證金要求
    cash_utilization = db.Column(db.Float)  # 資金使用率
    
    # 收益相關
    return_daily = db.Column(db.Float)  # 日收益率
    return_cumulative = db.Column(db.Float)  # 累計收益率
    total_pl = db.Column(db.Float)  # 總累計損益
    
    # 風險相關
    volatility = db.Column(db.Float)  # 波動率
    sharpe_ratio = db.Column(db.Float)  # 夏普比率
    max_drawdown = db.Column(db.Float)  # 最大回撤
    
    # 組合特性
    diversification = db.Column(db.Float)  # 分散度
    avg_correlation = db.Column(db.Float)  # 平均相關性
    position_concentration = db.Column(db.Float)  # 持倉集中度
    
    def to_dict(self):
        return {
            'id': self.id,
            'portfolio_id': self.portfolio_id,
            'task_id': self.task_id,
            'date': self.date.strftime('%Y-%m-%d'),
            
            # 資產價值相關
            'total_value': self.total_value,
            'cash_balance': self.cash_balance,
            'available_cash': self.available_cash,
            'total_position_value': self.total_position_value,
            'margin_requirement': self.margin_requirement,
            'cash_utilization': self.cash_utilization,
            
            # 收益相關
            'return_daily': self.return_daily,
            'return_cumulative': self.return_cumulative,
            'total_pl': self.total_pl,
            
            # 風險相關
            'volatility': self.volatility,
            'sharpe_ratio': self.sharpe_ratio,
            'max_drawdown': self.max_drawdown,
            
            # 組合特性
            'diversification': self.diversification,
            'avg_correlation': self.avg_correlation,
            'position_concentration': self.position_concentration
        }

class PortfolioCorrelation(db.Model):
    """投資組合相關係數表"""
    __tablename__ = 'portfolio_correlations'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.String(50), nullable=False)
    ticker_a = db.Column(db.String(20), nullable=False)
    ticker_b = db.Column(db.String(20), nullable=False)
    correlation = db.Column(db.Float)  # 相關係數
    period_start = db.Column(db.DateTime)
    period_end = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'portfolio_id': self.portfolio_id,
            'ticker_a': self.ticker_a,
            'ticker_b': self.ticker_b,
            'correlation': self.correlation,
            'period_start': self.period_start.strftime('%Y-%m-%d') if self.period_start else None,
            'period_end': self.period_end.strftime('%Y-%m-%d') if self.period_end else None
        }