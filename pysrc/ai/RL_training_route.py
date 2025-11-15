from flask import Blueprint, request, jsonify
from ai.RL_training_service import RLTrainingService
from utils.validators import validate_uuid4
import logging
from utils.response import success_response, error_response
from datetime import datetime

rl_training_bp = Blueprint('rl_training', __name__, url_prefix='/api/rl_training')
logger = logging.getLogger(__name__)

# 创建服务实例
service = RLTrainingService()

# ModelEvaluation 路由
@rl_training_bp.route('/model-evaluations', methods=['POST'])
def create_model_evaluation():
    try:
        data = request.get_json()
        result = service.create_model_evaluation(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating model evaluation: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-evaluations/<int:evaluation_id>', methods=['GET'])
def get_model_evaluation(evaluation_id):
    try:
        result = service.get_model_evaluation(evaluation_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting model evaluation: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-evaluations/task/<task_id>', methods=['GET'])
def get_model_evaluations_by_task(task_id):
    try:
        # 如果 task_id 为 'null' 或空，返回所有评估数据
        if task_id == 'null' or task_id == 'undefined' or not task_id:
            result = service.get_model_evaluations_by_task(None)
        else:
            # 验证 task_id 格式
            if not validate_uuid4(task_id):
                return error_response("Invalid task ID format")
            result = service.get_model_evaluations_by_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting model evaluations by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-evaluations/<int:evaluation_id>', methods=['DELETE'])
def delete_model_evaluation(evaluation_id):
    try:
        result = service.delete_model_evaluation(evaluation_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting model evaluation: {str(e)}")
        return error_response(str(e))

# EquityCurve 路由
@rl_training_bp.route('/equity-curves', methods=['POST'])
def create_equity_curve():
    try:
        data = request.get_json()
        result = service.create_equity_curve(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating equity curve: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/equity-curves/<int:curve_id>', methods=['GET'])
def get_equity_curve(curve_id):
    try:
        result = service.get_equity_curve(curve_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting equity curve: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/equity-curves/task/<task_id>', methods=['GET'])
def get_equity_curves_by_task(task_id):
    try:
        if not validate_uuid4(task_id):
            return error_response("Invalid task ID format")
        result = service.get_equity_curves_by_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting equity curves by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/equity-curves/<int:curve_id>', methods=['DELETE'])
def delete_equity_curve(curve_id):
    try:
        result = service.delete_equity_curve(curve_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting equity curve: {str(e)}")
        return error_response(str(e))

# TradeHistory 路由
@rl_training_bp.route('/trade-history', methods=['POST'])
def create_trade_history():
    try:
        data = request.get_json()
        result = service.create_trade_history(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating trade history: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/trade-history/<int:trade_id>', methods=['GET'])
def get_trade_history(trade_id):
    try:
        result = service.get_trade_history(trade_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting trade history: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/trade-history', methods=['GET'])
def get_trade_histories():
    try:
        result = service.get_trade_histories_by_task()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting trade histories: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/trade-history/<int:trade_id>', methods=['DELETE'])
def delete_trade_history(trade_id):
    try:
        result = service.delete_trade_history(trade_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting trade history: {str(e)}")
        return error_response(str(e))

# MonthlyReturn 路由
@rl_training_bp.route('/monthly-returns', methods=['POST'])
def create_monthly_return():
    try:
        data = request.get_json()
        result = service.create_monthly_return(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating monthly return: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/monthly-returns/<int:return_id>', methods=['GET'])
def get_monthly_return(return_id):
    try:
        result = service.get_monthly_return(return_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting monthly return: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/monthly-returns/task/<task_id>', methods=['GET'])
def get_monthly_returns_by_task(task_id):
    try:
        if not validate_uuid4(task_id):
            return error_response("Invalid task ID format")
        result = service.get_monthly_returns_by_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting monthly returns by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/monthly-returns/<int:return_id>', methods=['DELETE'])
def delete_monthly_return(return_id):
    try:
        result = service.delete_monthly_return(return_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting monthly return: {str(e)}")
        return error_response(str(e))

# RiskMetrics 路由
@rl_training_bp.route('/risk-metrics', methods=['POST'])
def create_risk_metrics():
    try:
        data = request.get_json()
        result = service.create_risk_metrics(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating risk metrics: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/risk-metrics/<int:metrics_id>', methods=['GET'])
def get_risk_metrics(metrics_id):
    try:
        result = service.get_risk_metrics(metrics_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting risk metrics: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/risk-metrics/task/<task_id>', methods=['GET'])
def get_risk_metrics_by_task(task_id):
    try:
        if not validate_uuid4(task_id):
            return error_response("Invalid task ID format")
        result = service.get_risk_metrics_by_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting risk metrics by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/risk-metrics/<int:metrics_id>', methods=['DELETE'])
def delete_risk_metrics(metrics_id):
    try:
        result = service.delete_risk_metrics(metrics_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting risk metrics: {str(e)}")
        return error_response(str(e))

# PerformanceChart 路由
@rl_training_bp.route('/performance-charts', methods=['POST'])
def create_performance_chart():
    try:
        data = request.get_json()
        result = service.create_performance_chart(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating performance chart: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/performance-charts/<int:chart_id>', methods=['GET'])
def get_performance_chart(chart_id):
    try:
        result = service.get_performance_chart(chart_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting performance chart: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/performance-charts/task/<task_id>', methods=['GET'])
def get_performance_charts_by_task(task_id):
    try:
        if not validate_uuid4(task_id):
            return error_response("Invalid task ID format")
        result = service.get_performance_charts_by_task(task_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting performance charts by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/performance-charts/<int:chart_id>', methods=['DELETE'])
def delete_performance_chart(chart_id):
    try:
        result = service.delete_performance_chart(chart_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting performance chart: {str(e)}")
        return error_response(str(e))

# ModelComparison 路由
@rl_training_bp.route('/model-comparisons', methods=['POST'])
def create_model_comparison():
    try:
        data = request.get_json()
        result = service.create_model_comparison(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating model comparison: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-comparisons/<int:comparison_id>', methods=['GET'])
def get_model_comparison(comparison_id):
    try:
        result = service.get_model_comparison(comparison_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting model comparison: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-comparisons/task/<comparison_id>', methods=['GET'])
def get_model_comparisons_by_task(comparison_id):
    try:
        if not validate_uuid4(comparison_id):
            return error_response("Invalid comparison ID format")
        result = service.get_model_comparisons_by_task(comparison_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting model comparisons by task: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/model-comparisons/<int:comparison_id>', methods=['DELETE'])
def delete_model_comparison(comparison_id):
    try:
        result = service.delete_model_comparison(comparison_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting model comparison: {str(e)}")
        return error_response(str(e))

# Portfolio 路由
@rl_training_bp.route('/portfolios', methods=['POST'])
def create_portfolio():
    try:
        data = request.get_json()
        result = service.create_portfolio(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating portfolio: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolios/<portfolio_id>', methods=['GET'])
def get_portfolio(portfolio_id):
    try:
        if not validate_uuid4(portfolio_id):
            return error_response("Invalid portfolio ID format")
        result = service.get_portfolio(portfolio_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting portfolio: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolios/<portfolio_id>', methods=['PUT'])
def update_portfolio(portfolio_id):
    try:
        if not validate_uuid4(portfolio_id):
            return error_response("Invalid portfolio ID format")
        data = request.get_json()
        result = service.update_portfolio(portfolio_id, data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error updating portfolio: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolios/<portfolio_id>', methods=['DELETE'])
def delete_portfolio(portfolio_id):
    try:
        if not validate_uuid4(portfolio_id):
            return error_response("Invalid portfolio ID format")
        result = service.delete_portfolio(portfolio_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting portfolio: {str(e)}")
        return error_response(str(e))

# PortfolioPerformance 路由
@rl_training_bp.route('/portfolio-performances', methods=['POST'])
def create_portfolio_performance():
    try:
        data = request.get_json()
        result = service.create_portfolio_performance(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating portfolio performance: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-performances/<int:performance_id>', methods=['GET'])
def get_portfolio_performance(performance_id):
    try:
        result = service.get_portfolio_performance(performance_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting portfolio performance: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-performances/portfolio/<portfolio_id>', methods=['GET'])
def get_portfolio_performances_by_portfolio(portfolio_id):
    try:
        if not validate_uuid4(portfolio_id):
            return error_response("Invalid portfolio ID format")
        result = service.get_portfolio_performances_by_portfolio(portfolio_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting portfolio performances by portfolio: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-performances/<int:performance_id>', methods=['DELETE'])
def delete_portfolio_performance(performance_id):
    try:
        result = service.delete_portfolio_performance(performance_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting portfolio performance: {str(e)}")
        return error_response(str(e))

# PortfolioCorrelation 路由
@rl_training_bp.route('/portfolio-correlations', methods=['POST'])
def create_portfolio_correlation():
    try:
        data = request.get_json()
        result = service.create_portfolio_correlation(data)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating portfolio correlation: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-correlations/<int:correlation_id>', methods=['GET'])
def get_portfolio_correlation(correlation_id):
    try:
        result = service.get_portfolio_correlation(correlation_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting portfolio correlation: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-correlations/portfolio/<portfolio_id>', methods=['GET'])
def get_portfolio_correlations_by_portfolio(portfolio_id):
    try:
        if not validate_uuid4(portfolio_id):
            return error_response("Invalid portfolio ID format")
        result = service.get_portfolio_correlations_by_portfolio(portfolio_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting portfolio correlations by portfolio: {str(e)}")
        return error_response(str(e))

@rl_training_bp.route('/portfolio-correlations/<int:correlation_id>', methods=['DELETE'])
def delete_portfolio_correlation(correlation_id):
    try:
        result = service.delete_portfolio_correlation(correlation_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error deleting portfolio correlation: {str(e)}")
        return error_response(str(e))

