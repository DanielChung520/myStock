from typing import List, Dict, Optional, Any
from datetime import datetime
from extensions import db
from .models.RL_model_txn import (
    ModelEvaluation, EquityCurve, TradeHistory, MonthlyReturn,
    RiskMetrics, PerformanceChart, ModelComparison,
    Portfolio, PortfolioPerformance, PortfolioCorrelation
)
import logging
import traceback

logger = logging.getLogger(__name__)

class RLTrainingService:
    @staticmethod
    def handle_error(e: Exception) -> Dict:
        """统一错误处理"""
        return {"success": False, "error": str(e)}

    def commit_changes(self) -> None:
        """提交数据库更改"""
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e

    # ModelEvaluation 服务方法
    def create_model_evaluation(self, data: Dict) -> Dict:
        try:
            model_eval = ModelEvaluation(**data)
            db.session.add(model_eval)
            self.commit_changes()
            return {"success": True, "data": model_eval.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_model_evaluation(self, evaluation_id: int) -> Dict:
        try:
            model_eval = ModelEvaluation.query.get(evaluation_id)
            if not model_eval:
                return {"success": False, "error": "Model evaluation not found"}
            return {"success": True, "data": model_eval.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_model_evaluations_by_task(self, task_id: str) -> Dict:
        try:
            if not task_id:
                # 如果 task_id 为 null 或空，返回所有评估数据
                evaluations = ModelEvaluation.query.all()
            else:
                evaluations = ModelEvaluation.query.filter_by(task_id=task_id).all()
            return {"success": True, "data": [eval.to_dict() for eval in evaluations]}
        except Exception as e:
            return self.handle_error(e)

    def delete_model_evaluation(self, evaluation_id: int) -> Dict:
        try:
            model_eval = ModelEvaluation.query.get(evaluation_id)
            if not model_eval:
                return {"success": False, "error": "Model evaluation not found"}
            db.session.delete(model_eval)
            self.commit_changes()
            return {"success": True, "message": "Model evaluation deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # EquityCurve 服务方法
    def create_equity_curve(self, data: Dict) -> Dict:
        try:
            equity_curve = EquityCurve(**data)
            db.session.add(equity_curve)
            self.commit_changes()
            return {"success": True, "data": equity_curve.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_equity_curve(self, curve_id: int) -> Dict:
        try:
            equity_curve = EquityCurve.query.get(curve_id)
            if not equity_curve:
                return {"success": False, "error": "Equity curve not found"}
            return {"success": True, "data": equity_curve.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_equity_curves_by_task(self, task_id: str) -> Dict:
        try:
            curves = EquityCurve.query.filter_by(task_id=task_id).all()
            return {"success": True, "data": [curve.to_dict() for curve in curves]}
        except Exception as e:
            return self.handle_error(e)

    def delete_equity_curve(self, curve_id: int) -> Dict:
        try:
            equity_curve = EquityCurve.query.get(curve_id)
            if not equity_curve:
                return {"success": False, "error": "Equity curve not found"}
            db.session.delete(equity_curve)
            self.commit_changes()
            return {"success": True, "message": "Equity curve deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # TradeHistory 服务方法
    def create_trade_history(self, data: Dict) -> Dict:
        """创建交易历史记录
        
        Args:
            data: 包含以下字段的字典：
                - task_id: 任务ID
                - ticker: 股票代码
                - episode: 回合数
                - step: 步骤数
                - trade_date: 交易日期
                - action: 交易动作
                - quantity: 交易数量
                - position: 持仓数量
                - amount: 交易金额
                - price_per_share: 每股价格
                - total_reward: 总奖励
                - episode_time: 回合用时
                - qoh_value: 持仓价值
                - qoh_cost: 持仓成本
                - total_pl: 总损益
                - ttl_pl: 累计损益
                - cash_balance: 现金余额
        
        Returns:
            Dict: {'success': bool, 'error': str}
        """
        try:
            # 创建交易历史记录
            trade_history = TradeHistory(
                task_id=data['task_id'],
                ticker=data['ticker'],
                episode=data['episode'],
                step=data['step'],
                trade_date=data['trade_date'],
                action=data['action'],
                quantity=data['quantity'],
                position=data['position'],
                amount=data['amount'],
                price_per_share=data['price_per_share'],
                total_reward=data['total_reward'],
                episode_time=data['episode_time'],
                qoh_value=data['qoh_value'],
                qoh_cost=data['qoh_cost'],
                total_pl=data['total_pl'],
                ttl_pl=data['ttl_pl'],
                cash_balance=data['cash_balance']
            )
            
            # 保存到数据库
            db.session.add(trade_history)
            db.session.commit()
            
            return {'success': True, 'error': None}
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"创建交易历史记录时发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            return {'success': False, 'error': str(e)}

    def get_trade_history(self, trade_id: int) -> Dict:
        try:
            trade = TradeHistory.query.get(trade_id)
            if not trade:
                return {"success": False, "error": "Trade history not found"}
            return {"success": True, "data": trade.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_trade_histories_by_task(self) -> Dict:
        try:
            trades = TradeHistory.query.all()
            return {"success": True, "data": [trade.to_dict() for trade in trades]}
        except Exception as e:
            return self.handle_error(e)

    def delete_trade_history(self) -> Dict:
        """刪除所有交易記錄"""
        try:
            # 直接刪除所有記錄
            TradeHistory.query.delete()
            self.commit_changes()
            return {"success": True, "message": "所有交易記錄已成功刪除"}
        except Exception as e:
            return self.handle_error(e)

    # MonthlyReturn 服务方法
    def create_monthly_return(self, data: Dict) -> Dict:
        try:
            monthly_return = MonthlyReturn(**data)
            db.session.add(monthly_return)
            self.commit_changes()
            return {"success": True, "data": monthly_return.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_monthly_return(self, return_id: int) -> Dict:
        try:
            monthly_return = MonthlyReturn.query.get(return_id)
            if not monthly_return:
                return {"success": False, "error": "Monthly return not found"}
            return {"success": True, "data": monthly_return.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_monthly_returns_by_task(self, task_id: str) -> Dict:
        try:
            returns = MonthlyReturn.query.filter_by(task_id=task_id).all()
            return {"success": True, "data": [ret.to_dict() for ret in returns]}
        except Exception as e:
            return self.handle_error(e)

    def delete_monthly_return(self, return_id: int) -> Dict:
        try:
            monthly_return = MonthlyReturn.query.get(return_id)
            if not monthly_return:
                return {"success": False, "error": "Monthly return not found"}
            db.session.delete(monthly_return)
            self.commit_changes()
            return {"success": True, "message": "Monthly return deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # RiskMetrics 服务方法
    def create_risk_metrics(self, data: Dict) -> Dict:
        try:
            risk_metrics = RiskMetrics(**data)
            db.session.add(risk_metrics)
            self.commit_changes()
            return {"success": True, "data": risk_metrics.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_risk_metrics(self, metrics_id: int) -> Dict:
        try:
            risk_metrics = RiskMetrics.query.get(metrics_id)
            if not risk_metrics:
                return {"success": False, "error": "Risk metrics not found"}
            return {"success": True, "data": risk_metrics.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_risk_metrics_by_task(self, task_id: str) -> Dict:
        try:
            metrics = RiskMetrics.query.filter_by(task_id=task_id).all()
            return {"success": True, "data": [metric.to_dict() for metric in metrics]}
        except Exception as e:
            return self.handle_error(e)

    def delete_risk_metrics(self, metrics_id: int) -> Dict:
        try:
            risk_metrics = RiskMetrics.query.get(metrics_id)
            if not risk_metrics:
                return {"success": False, "error": "Risk metrics not found"}
            db.session.delete(risk_metrics)
            self.commit_changes()
            return {"success": True, "message": "Risk metrics deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # PerformanceChart 服务方法
    def create_performance_chart(self, data: Dict) -> Dict:
        try:
            chart = PerformanceChart(**data)
            db.session.add(chart)
            self.commit_changes()
            return {"success": True, "data": chart.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_performance_chart(self, chart_id: int) -> Dict:
        try:
            chart = PerformanceChart.query.get(chart_id)
            if not chart:
                return {"success": False, "error": "Performance chart not found"}
            return {"success": True, "data": chart.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_performance_charts_by_task(self, task_id: str) -> Dict:
        try:
            charts = PerformanceChart.query.filter_by(task_id=task_id).all()
            return {"success": True, "data": [chart.to_dict() for chart in charts]}
        except Exception as e:
            return self.handle_error(e)

    def delete_performance_chart(self, chart_id: int) -> Dict:
        try:
            chart = PerformanceChart.query.get(chart_id)
            if not chart:
                return {"success": False, "error": "Performance chart not found"}
            db.session.delete(chart)
            self.commit_changes()
            return {"success": True, "message": "Performance chart deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # ModelComparison 服务方法
    def create_model_comparison(self, data: Dict) -> Dict:
        try:
            comparison = ModelComparison(**data)
            db.session.add(comparison)
            self.commit_changes()
            return {"success": True, "data": comparison.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_model_comparison(self, comparison_id: int) -> Dict:
        try:
            comparison = ModelComparison.query.get(comparison_id)
            if not comparison:
                return {"success": False, "error": "Model comparison not found"}
            return {"success": True, "data": comparison.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_model_comparisons_by_task(self, comparison_id: str) -> Dict:
        try:
            comparisons = ModelComparison.query.filter_by(comparison_id=comparison_id).all()
            return {"success": True, "data": [comp.to_dict() for comp in comparisons]}
        except Exception as e:
            return self.handle_error(e)

    def delete_model_comparison(self, comparison_id: int) -> Dict:
        try:
            comparison = ModelComparison.query.get(comparison_id)
            if not comparison:
                return {"success": False, "error": "Model comparison not found"}
            db.session.delete(comparison)
            self.commit_changes()
            return {"success": True, "message": "Model comparison deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # Portfolio 服务方法
    def create_portfolio(self, data: Dict) -> Dict:
        try:
            portfolio = Portfolio(**data)
            db.session.add(portfolio)
            self.commit_changes()
            return {"success": True, "data": portfolio.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_portfolio(self, portfolio_id: str) -> Dict:
        try:
            portfolio = Portfolio.query.filter_by(portfolio_id=portfolio_id).first()
            if not portfolio:
                return {"success": False, "error": "Portfolio not found"}
            return {"success": True, "data": portfolio.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def update_portfolio(self, portfolio_id: str, data: Dict) -> Dict:
        try:
            portfolio = Portfolio.query.filter_by(portfolio_id=portfolio_id).first()
            if not portfolio:
                return {"success": False, "error": "Portfolio not found"}
            
            for key, value in data.items():
                setattr(portfolio, key, value)
            
            self.commit_changes()
            return {"success": True, "data": portfolio.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def delete_portfolio(self, portfolio_id: str) -> Dict:
        try:
            portfolio = Portfolio.query.filter_by(portfolio_id=portfolio_id).first()
            if not portfolio:
                return {"success": False, "error": "Portfolio not found"}
            db.session.delete(portfolio)
            self.commit_changes()
            return {"success": True, "message": "Portfolio deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # PortfolioPerformance 服务方法
    def create_portfolio_performance(self, data: Dict) -> Dict:
        """创建投资组合绩效记录
        
        Args:
            data: 包含以下字段的字典：
                - portfolio_id: 投资组合ID
                - task_id: 任务ID
                - date: 日期
                - total_value: 总价值
                - cash_balance: 现金余额
                - available_cash: 可用资金
                - total_position_value: 总持仓市值
                - margin_requirement: 保证金要求
                - cash_utilization: 资金使用率
                - return_daily: 日收益率
                - return_cumulative: 累计收益率
                - total_pl: 总累计损益
                - volatility: 波动率
                - sharpe_ratio: 夏普比率
                - max_drawdown: 最大回撤
                - diversification: 分散度
                - avg_correlation: 平均相关性
                - position_concentration: 持仓集中度
        """
        try:
            # 确保数值字段为float类型
            float_fields = [
                'total_value', 'cash_balance', 'available_cash',
                'total_position_value', 'margin_requirement', 'cash_utilization',
                'return_daily', 'return_cumulative', 'total_pl',
                'volatility', 'sharpe_ratio', 'max_drawdown',
                'diversification', 'avg_correlation', 'position_concentration'
            ]
            
            for field in float_fields:
                if field in data:
                    data[field] = float(data[field])
            
            performance = PortfolioPerformance(**data)
            db.session.add(performance)
            self.commit_changes()
            return {"success": True, "data": performance.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_portfolio_performance(self, performance_id: int) -> Dict:
        try:
            performance = PortfolioPerformance.query.get(performance_id)
            if not performance:
                return {"success": False, "error": "Portfolio performance not found"}
            return {"success": True, "data": performance.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_portfolio_performances_by_portfolio(self, portfolio_id: str) -> Dict:
        try:
            performances = PortfolioPerformance.query.filter_by(portfolio_id=portfolio_id).all()
            return {"success": True, "data": [perf.to_dict() for perf in performances]}
        except Exception as e:
            return self.handle_error(e)

    def delete_portfolio_performance(self, performance_id: int) -> Dict:
        try:
            performance = PortfolioPerformance.query.get(performance_id)
            if not performance:
                return {"success": False, "error": "Portfolio performance not found"}
            db.session.delete(performance)
            self.commit_changes()
            return {"success": True, "message": "Portfolio performance deleted successfully"}
        except Exception as e:
            return self.handle_error(e)

    # PortfolioCorrelation 服务方法
    def create_portfolio_correlation(self, data: Dict) -> Dict:
        try:
            correlation = PortfolioCorrelation(**data)
            db.session.add(correlation)
            self.commit_changes()
            return {"success": True, "data": correlation.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_portfolio_correlation(self, correlation_id: int) -> Dict:
        try:
            correlation = PortfolioCorrelation.query.get(correlation_id)
            if not correlation:
                return {"success": False, "error": "Portfolio correlation not found"}
            return {"success": True, "data": correlation.to_dict()}
        except Exception as e:
            return self.handle_error(e)

    def get_portfolio_correlations_by_portfolio(self, portfolio_id: str) -> Dict:
        try:
            correlations = PortfolioCorrelation.query.filter_by(portfolio_id=portfolio_id).all()
            return {"success": True, "data": [corr.to_dict() for corr in correlations]}
        except Exception as e:
            return self.handle_error(e)

    def delete_portfolio_correlation(self, correlation_id: int) -> Dict:
        try:
            correlation = PortfolioCorrelation.query.get(correlation_id)
            if not correlation:
                return {"success": False, "error": "Portfolio correlation not found"}
            db.session.delete(correlation)
            self.commit_changes()
            return {"success": True, "message": "Portfolio correlation deleted successfully"}
        except Exception as e:
            return self.handle_error(e)
