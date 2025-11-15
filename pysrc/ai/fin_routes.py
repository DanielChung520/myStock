from flask import Blueprint, request
from ai.fin_service import FinancialService
import logging
from utils.response import success_response, error_response
from datetime import datetime

fin_bp = Blueprint('financial', __name__, url_prefix='/api/financial')
logger = logging.getLogger(__name__)

@fin_bp.route('/balance_sheet/update_all', methods=['POST'])
def update_all_balance_sheets():
    """
    更新所有股票的资产负债表数据
    """
    try:
        count = FinancialService.update_all_balance_sheets()
        return success_response({
            'message': f'成功更新 {count} 条资产负债表数据',
            'count': count
        })
    except Exception as e:
        logger.error(f"更新资产负债表数据失败: {str(e)}")
        return error_response(str(e))

@fin_bp.route('/balance_sheet/<ticker>', methods=['GET'])
def get_balance_sheet(ticker):
    """
    获取指定股票的资产负债表数据
    """
    try:
        # 获取查询参数
        query_date = request.args.get('query_date')
        quarters = request.args.get('quarters', default=4, type=int)
        
        # 转换日期格式
        if query_date:
            try:
                query_date = datetime.strptime(query_date, '%Y-%m-%d').date()
            except ValueError:
                return error_response('日期格式错误，请使用YYYY-MM-DD格式')
        
        data = FinancialService.get_balance_sheet(ticker, query_date, quarters)
        return success_response({
            'items': data,
            'count': len(data)
        })
    except Exception as e:
        logger.error(f"获取资产负债表数据失败: {str(e)}")
        return error_response(str(e))

@fin_bp.route('/income_statement/update_all', methods=['POST'])
def update_all_income_statements():
    """
    更新所有股票的利润表数据
    """
    try:
        count = FinancialService.update_all_income_statements()
        return success_response({
            'message': f'成功更新 {count} 条利润表数据',
            'count': count
        })
    except Exception as e:
        logger.error(f"更新利润表数据失败: {str(e)}")
        return error_response(str(e))

@fin_bp.route('/income_statement/<ticker>', methods=['GET'])
def get_income_statement(ticker):
    """
    获取指定股票的利润表数据
    """
    try:
        # 获取查询参数
        query_date = request.args.get('query_date')
        quarters = request.args.get('quarters', default=4, type=int)
        
        # 转换日期格式
        if query_date:
            try:
                query_date = datetime.strptime(query_date, '%Y-%m-%d').date()
            except ValueError:
                return error_response('日期格式错误，请使用YYYY-MM-DD格式')
        
        data = FinancialService.get_income_statement(ticker, query_date, quarters)
        return success_response({
            'items': data,
            'count': len(data)
        })
    except Exception as e:
        logger.error(f"获取利润表数据失败: {str(e)}")
        return error_response(str(e))

@fin_bp.route('/cash_flow/update_all', methods=['POST'])
def update_all_cash_flows():
    """
    更新所有股票的现金流量表数据
    """
    try:
        count = FinancialService.update_all_cash_flows()
        return success_response({
            'message': f'成功更新 {count} 条现金流量表数据',
            'count': count
        })
    except Exception as e:
        logger.error(f"更新现金流量表数据失败: {str(e)}")
        return error_response(str(e))

@fin_bp.route('/cash_flow/<ticker>', methods=['GET'])
def get_cash_flow(ticker):
    """
    获取指定股票的现金流量表数据
    """
    try:
        # 获取查询参数
        query_date = request.args.get('query_date')
        quarters = request.args.get('quarters', default=4, type=int)
        
        # 转换日期格式
        if query_date:
            try:
                query_date = datetime.strptime(query_date, '%Y-%m-%d').date()
            except ValueError:
                return error_response('日期格式错误，请使用YYYY-MM-DD格式')
        
        data = FinancialService.get_cash_flow(ticker, query_date, quarters)
        return success_response({
            'items': data,
            'count': len(data)
        })
    except Exception as e:
        logger.error(f"获取现金流量表数据失败: {str(e)}")
        return error_response(str(e))

