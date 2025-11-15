from flask import Blueprint, request, jsonify
from services.so_service import SOService
from datetime import datetime
from utils.response import success_response, error_response

so_bp = Blueprint('so', __name__)

@so_bp.route('/orders/bulk', methods=['POST'])
def bulk_create_orders():
    """批量創建訂單"""
    try:
        data = request.get_json()
        orders_data = data.get('orders', [])
        details_data = data.get('details', [])
        
        if not orders_data or not details_data:
            return error_response("訂單數據不能為空")

        SOService.bulk_create_orders(orders_data, details_data)
        return success_response("訂單創建成功")
    except Exception as e:
        return error_response(str(e))

@so_bp.route('/orders', methods=['GET'])
def get_orders():
    """查詢訂單"""
    try:
        # 解析查詢參數
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        customer_id = request.args.get('customer_id')
        dept_id = request.args.get('dept_id')

        # 轉換日期格式
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')

        orders = SOService.get_orders(start_date, end_date, customer_id, dept_id)
        return success_response([order.to_dict() for order in orders])
    except Exception as e:
        return error_response(str(e))

@so_bp.route('/orders/<string:order_id>/details', methods=['GET'])
def get_order_details(order_id):
    """獲取訂單明細"""
    try:
        details = SOService.get_order_details(order_id)
        return success_response([detail.to_dict() for detail in details])
    except Exception as e:
        return error_response(str(e))

@so_bp.route('/summary/customer', methods=['GET'])
def get_customer_summary():
    """獲取客戶銷售匯總"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')

        summary = SOService.get_customer_summary(start_date, end_date)
        return success_response([{
            'customer_id': s[0],
            'customer_name': s[1],
            'order_count': s[2],
            'total_sales': float(s[3]) if s[3] else 0,
            'total_profit': float(s[4]) if s[4] else 0
        } for s in summary])
    except Exception as e:
        return error_response(str(e))

@so_bp.route('/summary/department', methods=['GET'])
def get_department_summary():
    """獲取部門銷售匯總"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')

        summary = SOService.get_department_summary(start_date, end_date)
        return success_response([{
            'dept_id': s[0],
            'dept_name': s[1],
            'order_count': s[2],
            'total_sales': float(s[3]) if s[3] else 0,
            'total_profit': float(s[4]) if s[4] else 0
        } for s in summary])
    except Exception as e:
        return error_response(str(e))

@so_bp.route('/summary/department/hierarchy', methods=['GET'])
def get_department_hierarchy_summary():
    """獲取部門層級銷售匯總"""
    try:
        # 獲取查詢參數
        dept_id = request.args.get('dept_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        include_subordinates = request.args.get('include_subordinates', 'false').lower() == 'true'

        # 轉換日期格式
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')

        # 獲取銷售統計
        summary = SOService.get_department_hierarchy_summary(
            dept_id=dept_id,
            start_date=start_date,
            end_date=end_date,
            include_subordinates=include_subordinates
        )

        return success_response(summary)
    except Exception as e:
        return error_response(str(e))
