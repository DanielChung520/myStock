from flask import Blueprint, request
from ai.stk_service import StockListService
from utils.validators import validate_uuid4
import logging
from utils.response import success_response, error_response
from datetime import datetime

stk_bp = Blueprint('stock', __name__, url_prefix='/api/stock')
logger = logging.getLogger(__name__)

@stk_bp.route('/import-all', methods=['POST'])
def import_all_stocks():
    """一次性导入所有类型的股票（上市、上櫃、興櫃）"""
    try:
        total_count = 0
        results = {}
        
        # 导入上市股票
        count = StockListService.import_stocks_from_twse("2")
        total_count += count
        results['listed'] = count
        
        # 导入上櫃股票
        count = StockListService.import_stocks_from_twse("4")
        total_count += count
        results['otc'] = count
        
        # 导入興櫃股票
        count = StockListService.import_stocks_from_twse("5")
        total_count += count
        results['emerging'] = count
        
        return success_response({
            "message": f"成功导入 {total_count} 支新股票",
            "details": results,
            "total": total_count
        })
    except Exception as e:
        logger.error(f"导入股票数据失败: {str(e)}")
        return error_response("导入股票数据失败", 500)

@stk_bp.route('/import/<mode>', methods=['POST'])
def import_stocks(mode):
    """
    从TWSE导入股票数据
    mode: 2=上市, 4=上櫃, 5=興櫃
    """
    try:
        if mode not in ["2", "4", "5"]:
            return error_response("无效的模式参数", 400)
        
        count = StockListService.import_stocks_from_twse(mode)
        return success_response({
            "message": f"成功导入 {count} 支新股票",
            "count": count
        })
    except Exception as e:
        logger.error(f"导入股票数据失败: {str(e)}")
        return error_response("导入股票数据失败", 500)

@stk_bp.route('/update-status', methods=['POST'])
def update_stock_status():
    """更新所有台湾股票状态"""
    try:
        count = StockListService.update_stock_status_from_twse()
        return success_response({
            "message": f"成功更新 {count} 支股票状态",
            "count": count
        })
    except Exception as e:
        logger.error(f"更新股票状态失败: {str(e)}")
        return error_response("更新股票状态失败", 500)

@stk_bp.route('/list', methods=['GET'])
def get_stocks():
    """获取股票列表"""
    try:
        # 获取查询参数
        region = request.args.get('region')
        type = request.args.get('type')
        industry = request.args.get('industry')
        status = request.args.get('status')

        # 获取股票列表
        stocks = StockListService.get_stocks_by_filters(
            region=region,
            type=type,
            industry=industry,
            status=status
        )

        # 转换为字典列表
        result = [{
            'id': stock.id,
            'ticker': stock.ticker,
            'stk_no': stock.stk_no,
            'name': stock.name,
            'region': stock.region,
            'industry': stock.industry,
            'type': stock.type,
            'status': stock.status,
            'market_date': stock.market_date.strftime('%Y-%m-%d') if stock.market_date else None,
            'isin': stock.isin,
            'cfi': stock.cfi,
            'remark': stock.remark
        } for stock in stocks]

        return success_response(result)
    except Exception as e:
        logger.error(f"获取股票列表失败: {str(e)}")
        return error_response("获取股票列表失败", 500)

@stk_bp.route('/<stock_id>', methods=['GET'])
def get_stock(stock_id):
    """获取单个股票信息"""
    try:
        if not validate_uuid4(stock_id):
            return error_response("无效的股票ID", 400)

        stock = StockListService.get_stock_by_id(stock_id)
        if not stock:
            return error_response("股票不存在", 404)

        result = {
            'id': stock.id,
            'ticker': stock.ticker,
            'name': stock.name,
            'region': stock.region,
            'industry': stock.industry,
            'type': stock.type,
            'status': stock.status,
            'market_date': stock.market_date.strftime('%Y-%m-%d') if stock.market_date else None,
            'isin': stock.isin,
            'cfi': stock.cfi,
            'remark': stock.remark
        }

        return success_response(result)
    except Exception as e:
        logger.error(f"获取股票信息失败: {str(e)}")
        return error_response("获取股票信息失败", 500)

@stk_bp.route('/search', methods=['GET'])
def search_stocks():
    """搜索股票"""
    try:
        keyword = request.args.get('keyword')
        if not keyword:
            return error_response("请输入搜索关键词", 400)

        stocks = StockListService.search_stocks(keyword)
        result = [{
            'id': stock.id,
            'ticker': stock.ticker,
            'stk_no': stock.stk_no,
            'name': stock.name,
            'region': stock.region,
            'industry': stock.industry,
            'type': stock.type,
            'status': stock.status,
            'market_date': stock.market_date.strftime('%Y-%m-%d') if stock.market_date else None,
            'isin': stock.isin,
            'cfi': stock.cfi,
            'remark': stock.remark
        } for stock in stocks]

        return success_response(result)
    except Exception as e:
        logger.error(f"搜索股票失败: {str(e)}")
        return error_response("搜索股票失败", 500)

@stk_bp.route('/<stock_id>', methods=['PUT'])
def update_stock(stock_id):
    """更新股票信息"""
    try:
        if not validate_uuid4(stock_id):
            return error_response("无效的股票ID", 400)

        data = request.get_json()
        if not data:
            return error_response("无效的请求数据", 400)

        stock = StockListService.update_stock(stock_id, data)
        if not stock:
            return error_response("股票不存在", 404)

        return success_response({
            "message": "股票信息更新成功",
            "stock_id": stock.id
        })
    except Exception as e:
        logger.error(f"更新股票信息失败: {str(e)}")
        return error_response("更新股票信息失败", 500)

@stk_bp.route('/<stock_id>', methods=['DELETE'])
def delete_stock(stock_id):
    """删除股票"""
    try:
        if not validate_uuid4(stock_id):
            return error_response("无效的股票ID", 400)

        success = StockListService.delete_stock(stock_id)
        if not success:
            return error_response("股票不存在", 404)

        return success_response({
            "message": "股票删除成功",
            "stock_id": stock_id
        })
    except Exception as e:
        logger.error(f"删除股票失败: {str(e)}")
        return error_response("删除股票失败", 500)

@stk_bp.route('/ticker/<ticker>', methods=['GET'])
def get_stock_by_ticker(ticker):
    """通过股票代码获取股票信息"""
    try:
        stock = StockListService.get_stock_by_ticker(ticker)
        if not stock:
            return error_response("股票不存在", 404)

        result = {
            'id': stock.id,
            'ticker': stock.ticker,
            'stk_no': stock.stk_no,
            'name': stock.name,
            'region': stock.region,
            'industry': stock.industry,
            'type': stock.type,
            'status': stock.status,
            'market_date': stock.market_date.strftime('%Y-%m-%d') if stock.market_date else None,
            'isin': stock.isin,
            'cfi': stock.cfi,
            'remark': stock.remark
        }

        return success_response(result)
    except Exception as e:
        logger.error(f"获取股票信息失败: {str(e)}")
        return error_response("获取股票信息失败", 500)

@stk_bp.route('/stk_no/<stk_no>', methods=['GET'])
def get_stock_by_stk_no(stk_no):
    """通过股票代码获取股票信息"""
    try:
        stock = StockListService.get_stock_by_stk_no(stk_no)
        if not stock:
            return error_response("股票不存在", 404)

        result = {
            'id': stock.id,
            'ticker': stock.ticker,
            'stk_no': stock.stk_no,
            'name': stock.name,
            'region': stock.region,
            'industry': stock.industry,
            'type': stock.type,
            'status': stock.status,
            'market_date': stock.market_date.strftime('%Y-%m-%d') if stock.market_date else None,
            'isin': stock.isin,
            'cfi': stock.cfi,
            'remark': stock.remark
        }

        return success_response(result)
    except Exception as e:
        logger.error(f"获取股票信息失败: {str(e)}")
        return error_response("获取股票信息失败", 500)

@stk_bp.route('/price/download', methods=['POST'])
def download_stock_prices():
    """下载所有股票的价格数据"""
    try:
        count = StockListService.download_all_stocks_data()
        return success_response({
            "message": f"成功下载 {count} 条股票价格数据",
            "count": count
        })
    except Exception as e:
        logger.error(f"下载股票价格数据失败: {str(e)}")
        return error_response("下载股票价格数据失败", 500)

@stk_bp.route('/price/ticker/<ticker>', methods=['GET'])
def get_price_by_ticker(ticker):
    """根据股票代码获取价格数据"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 转换日期字符串为datetime对象
        start_date = datetime.strptime(start_date, '%Y-%m-%d') if start_date else None
        end_date = datetime.strptime(end_date, '%Y-%m-%d') if end_date else None
        
        data = StockListService.get_stock_price_by_ticker(ticker, start_date, end_date)
        return success_response(data)
    except Exception as e:
        logger.error(f"获取股票价格数据失败: {str(e)}")
        return error_response("获取股票价格数据失败", 500)

@stk_bp.route('/price/stk_no/<stk_no>', methods=['GET'])
def get_price_by_stk_no(stk_no):
    """根据股票代码获取价格数据"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 转换日期字符串为datetime对象
        start_date = datetime.strptime(start_date, '%Y-%m-%d') if start_date else None
        end_date = datetime.strptime(end_date, '%Y-%m-%d') if end_date else None
        
        data = StockListService.get_stock_price_by_stk_no(stk_no, start_date, end_date)
        return success_response(data)
    except Exception as e:
        logger.error(f"获取股票价格数据失败: {str(e)}")
        return error_response("获取股票价格数据失败", 500)

@stk_bp.route('/price/industry/<industry>', methods=['GET'])
def get_price_by_industry(industry):
    """根据行业获取股票价格数据"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 转换日期字符串为datetime对象
        start_date = datetime.strptime(start_date, '%Y-%m-%d') if start_date else None
        end_date = datetime.strptime(end_date, '%Y-%m-%d') if end_date else None
        
        data = StockListService.get_stock_price_by_industry(industry, start_date, end_date)
        return success_response(data)
    except Exception as e:
        logger.error(f"获取行业股票价格数据失败: {str(e)}")
        return error_response("获取行业股票价格数据失败", 500)

@stk_bp.route('/price/type/<type>', methods=['GET'])
def get_price_by_type(type):
    """根据类型获取股票价格数据"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 转换日期字符串为datetime对象
        start_date = datetime.strptime(start_date, '%Y-%m-%d') if start_date else None
        end_date = datetime.strptime(end_date, '%Y-%m-%d') if end_date else None
        
        data = StockListService.get_stock_price_by_type(type, start_date, end_date)
        return success_response(data)
    except Exception as e:
        logger.error(f"获取类型股票价格数据失败: {str(e)}")
        return error_response("获取类型股票价格数据失败", 500)

@stk_bp.route('/price/date/<date>', methods=['GET'])
def get_price_by_date(date):
    """获取指定日期的所有股票价格数据"""
    try:
        date = datetime.strptime(date, '%Y-%m-%d')
        data = StockListService.get_all_stocks_price_by_date(date)
        return success_response(data)
    except Exception as e:
        logger.error(f"获取指定日期股票价格数据失败: {str(e)}")
        return error_response("获取指定日期股票价格数据失败", 500)

