from models.bu import SalesOrder, SalesOrderDetail, BU
from extensions import db
from datetime import datetime
from sqlalchemy import and_, or_, func

class SOService:
    @staticmethod
    def bulk_create_orders(orders_data, details_data):
        """批量創建訂單及其明細"""
        try:
            # 創建訂單
            for order_data in orders_data:
                order = SalesOrder(**order_data)
                db.session.add(order)
            
            # 創建訂單明細
            for detail_data in details_data:
                detail = SalesOrderDetail(**detail_data)
                db.session.add(detail)
            
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise Exception(f"創建訂單失敗: {str(e)}")

    @staticmethod
    def get_orders(start_date=None, end_date=None, customer_id=None, dept_id=None):
        """根據條件查詢訂單"""
        query = SalesOrder.query

        # 添加時間範圍過濾
        if start_date:
            query = query.filter(SalesOrder.order_date >= start_date)
        if end_date:
            query = query.filter(SalesOrder.order_date <= end_date)

        # 添加客戶過濾
        if customer_id:
            query = query.filter(SalesOrder.customer_id == customer_id)

        # 添加部門過濾
        if dept_id:
            query = query.filter(SalesOrder.dept_id == dept_id)

        return query.all()

    @staticmethod
    def get_order_details(order_id):
        """獲取訂單明細"""
        return SalesOrderDetail.query.filter_by(order_id=order_id).all()

    @staticmethod
    def get_customer_summary(start_date=None, end_date=None):
        """獲取客戶銷售匯總"""
        query = db.session.query(
            SalesOrder.customer_id,
            SalesOrder.customer_name,
            db.func.count(SalesOrder.order_id).label('order_count'),
            db.func.sum(SalesOrder.total_amount).label('total_sales'),
            db.func.sum(SalesOrder.gross_profit).label('total_profit')
        ).group_by(SalesOrder.customer_id, SalesOrder.customer_name)

        if start_date:
            query = query.filter(SalesOrder.order_date >= start_date)
        if end_date:
            query = query.filter(SalesOrder.order_date <= end_date)

        return query.all()

    @staticmethod
    def get_department_summary(start_date=None, end_date=None):
        """獲取部門銷售匯總"""
        query = db.session.query(
            SalesOrder.dept_id,
            SalesOrder.dept_name,
            db.func.count(SalesOrder.order_id).label('order_count'),
            db.func.sum(SalesOrder.total_amount).label('total_sales'),
            db.func.sum(SalesOrder.gross_profit).label('total_profit')
        ).group_by(SalesOrder.dept_id, SalesOrder.dept_name)

        if start_date:
            query = query.filter(SalesOrder.order_date >= start_date)
        if end_date:
            query = query.filter(SalesOrder.order_date <= end_date)

        return query.all()

    @staticmethod
    def get_department_hierarchy_summary(dept_id=None, start_date=None, end_date=None, include_subordinates=False):
        """
        獲取部門銷售匯總（支持層級查詢）
        """
        try:
            # 基礎查詢條件
            query_conditions = []
            if start_date:
                query_conditions.append(SalesOrder.order_date >= start_date)
            if end_date:
                query_conditions.append(SalesOrder.order_date <= end_date)

            if dept_id and include_subordinates:
                # 獲取指定部門及其所有下屬部門
                dept_hierarchy = BU.get_hierarchy(dept_id, direction='down', recursive=True)
                dept_ids = [dept.org_code for dept in dept_hierarchy]
                print(f"查詢部門及下屬: {dept_ids}")

                # 構建兩個查詢：部門明細和部門匯總
                # 1. 各部門明細查詢
                detail_summary = db.session.query(
                    SalesOrder.dept_id,
                    SalesOrder.dept_name,
                    func.count(SalesOrder.order_id).label('order_count'),
                    func.sum(SalesOrder.total_amount).label('total_sales'),
                    func.sum(SalesOrder.actual_cost).label('total_cost'),
                    func.sum(SalesOrder.gross_profit).label('total_profit'),
                    func.avg(SalesOrder.discount_rate).label('avg_discount'),
                    func.count(func.distinct(SalesOrder.customer_id)).label('customer_count'),
                    func.count(func.distinct(SalesOrderDetail.product_category)).label('product_category_count')
                ).outerjoin(
                    SalesOrderDetail, SalesOrderDetail.order_id == SalesOrder.order_id
                ).filter(
                    SalesOrder.dept_id.in_(dept_ids),
                    *query_conditions
                ).group_by(
                    SalesOrder.dept_id,
                    SalesOrder.dept_name
                ).all()

                # 2. 部門總計查詢
                total_summary = db.session.query(
                    func.count(SalesOrder.order_id).label('order_count'),
                    func.sum(SalesOrder.total_amount).label('total_sales'),
                    func.sum(SalesOrder.actual_cost).label('total_cost'),
                    func.sum(SalesOrder.gross_profit).label('total_profit'),
                    func.avg(SalesOrder.discount_rate).label('avg_discount'),
                    func.count(func.distinct(SalesOrder.customer_id)).label('customer_count'),
                    func.count(func.distinct(SalesOrderDetail.product_category)).label('product_category_count')
                ).outerjoin(
                    SalesOrderDetail, SalesOrderDetail.order_id == SalesOrder.order_id
                ).filter(
                    SalesOrder.dept_id.in_(dept_ids),
                    *query_conditions
                ).first()

                # 格式化部門明細結果
                formatted_results = [{
                    'dept_id': r.dept_id,
                    'dept_name': r.dept_name,
                    'order_count': r.order_count,
                    'total_sales': float(r.total_sales) if r.total_sales else 0,
                    'total_cost': float(r.total_cost) if r.total_cost else 0,
                    'total_profit': float(r.total_profit) if r.total_profit else 0,
                    'avg_discount': float(r.avg_discount) if r.avg_discount else 0,
                    'customer_count': r.customer_count,
                    'product_category_count': r.product_category_count
                } for r in detail_summary]

                # 添加總計數據
                if total_summary and formatted_results:
                    total = {
                        'dept_id': dept_id,  # 使用查詢的部門ID
                        'dept_name': f"{dept_id}部門及下屬總計",
                        'order_count': total_summary.order_count,
                        'total_sales': float(total_summary.total_sales) if total_summary.total_sales else 0,
                        'total_cost': float(total_summary.total_cost) if total_summary.total_cost else 0,
                        'total_profit': float(total_summary.total_profit) if total_summary.total_profit else 0,
                        'avg_discount': float(total_summary.avg_discount) if total_summary.avg_discount else 0,
                        'customer_count': total_summary.customer_count,
                        'product_category_count': total_summary.product_category_count
                    }
                    formatted_results.append(total)

                return formatted_results
            else:
                # 只查詢指定部門
                query = db.session.query(
                    SalesOrder.dept_id,
                    SalesOrder.dept_name,
                    func.count(SalesOrder.order_id).label('order_count'),
                    func.sum(SalesOrder.total_amount).label('total_sales'),
                    func.sum(SalesOrder.actual_cost).label('total_cost'),
                    func.sum(SalesOrder.gross_profit).label('total_profit'),
                    func.avg(SalesOrder.discount_rate).label('avg_discount'),
                    func.count(func.distinct(SalesOrder.customer_id)).label('customer_count'),
                    func.count(func.distinct(SalesOrderDetail.product_category)).label('product_category_count')
                ).outerjoin(
                    SalesOrderDetail, SalesOrderDetail.order_id == SalesOrder.order_id
                ).filter(
                    SalesOrder.dept_id == dept_id,
                    *query_conditions
                ).group_by(
                    SalesOrder.dept_id,
                    SalesOrder.dept_name
                )

                results = query.all()
                return [{
                    'dept_id': r.dept_id,
                    'dept_name': r.dept_name,
                    'order_count': r.order_count,
                    'total_sales': float(r.total_sales) if r.total_sales else 0,
                    'total_cost': float(r.total_cost) if r.total_cost else 0,
                    'total_profit': float(r.total_profit) if r.total_profit else 0,
                    'avg_discount': float(r.avg_discount) if r.avg_discount else 0,
                    'customer_count': r.customer_count,
                    'product_category_count': r.product_category_count
                } for r in results]

        except Exception as e:
            print(f"部門銷售統計查詢錯誤: {str(e)}")
            raise
