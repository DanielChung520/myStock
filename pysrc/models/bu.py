from datetime import datetime
from extensions import db
from sqlalchemy import text, Numeric  # 新增 Numeric 導入

class BU(db.Model):
    __tablename__ = 'org'  # 根据实际表名调整
    
    id = db.Column(db.String(50), primary_key=True, nullable=False)
    org_code = db.Column(db.String(45), nullable=False)
    parent = db.Column(db.String(45))
    name = db.Column(db.String(255))
    name_cn = db.Column(db.String(255))
    type = db.Column(db.String(45))
    region = db.Column(db.String(255))
    latitude = db.Column(Numeric(15, 12))
    longitude = db.Column(Numeric(15, 12))
    area = db.Column(db.String(255))
    leader = db.Column(db.String(45))
    deputy = db.Column(db.String(45))
    void = db.Column(db.String(45))
    create_at = db.Column(db.DateTime, default=datetime.utcnow)
    update_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if self.latitude:
            result['latitude'] = float(self.latitude)
        if self.longitude:
            result['longitude'] = float(self.longitude)
        return result

    @classmethod
    def get_hierarchy(cls, org_code, direction='down', recursive=True):
        """
        改進後的層級查詢方法，使用 org_code
        """
        if direction == 'down':
            if recursive:
                # 遞迴查詢所有子節點（包含自身）
                cte = f"""
                WITH RECURSIVE org_hierarchy AS (
                    SELECT * FROM org WHERE org_code = :org_code
                    UNION ALL
                    SELECT o.* FROM org o
                    JOIN org_hierarchy oh ON o.parent = oh.id
                )
                SELECT * FROM org_hierarchy
                """
            else:
                # 直接查詢子節點
                cte = "SELECT * FROM org WHERE parent = (SELECT id FROM org WHERE org_code = :org_code)"
        else:  # direction == 'up'
            if recursive:
                cte = f"""
                WITH RECURSIVE org_hierarchy AS (
                    SELECT * FROM org WHERE org_code = :org_code
                    UNION ALL
                    SELECT o.* FROM org o
                    JOIN org_hierarchy oh ON oh.parent = o.id
                )
                SELECT * FROM org_hierarchy
                """
            else:
                cte = """
                SELECT p.* FROM org c
                JOIN org p ON c.parent = p.id
                WHERE c.org_code = :org_code
                """
        
        return cls.query.from_statement(text(cte)).params(org_code=org_code)

class SalesOrder(db.Model):
    __tablename__ = 'sales_order'
    
    order_id = db.Column(db.String(20), primary_key=True)
    order_date = db.Column(db.DateTime, nullable=False)
    order_status = db.Column(db.Integer, nullable=False, default=1)
    order_source = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    actual_cost = db.Column(db.Numeric(12, 2), nullable=False)
    gross_profit = db.Column(db.Numeric(12, 2), nullable=False)
    customer_id = db.Column(db.String(20), nullable=False, index=True)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_type = db.Column(db.Integer, nullable=False)
    customer_level = db.Column(db.Integer, nullable=False)
    industry_type = db.Column(db.String(50))
    dept_id = db.Column(db.String(20), nullable=False, index=True)
    dept_name = db.Column(db.String(50), nullable=False)
    sales_id = db.Column(db.String(20), nullable=False, index=True)
    sales_name = db.Column(db.String(50), nullable=False)
    promotion_id = db.Column(db.String(20))
    discount_rate = db.Column(db.Numeric(4, 2))
    payment_method = db.Column(db.Integer)
    payment_terms = db.Column(db.String(50))
    delivery_date = db.Column(db.DateTime)
    is_holiday = db.Column(db.Boolean, default=False)
    season_flag = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 關聯
    details = db.relationship('SalesOrderDetail', backref='order', lazy='dynamic')

    def to_dict(self):
        return {
            'order_id': self.order_id,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'order_status': self.order_status,
            'order_source': self.order_source,
            'total_amount': float(self.total_amount) if self.total_amount else None,
            'actual_cost': float(self.actual_cost) if self.actual_cost else None,
            'gross_profit': float(self.gross_profit) if self.gross_profit else None,
            'customer_id': self.customer_id,
            'customer_name': self.customer_name,
            'customer_type': self.customer_type,
            'customer_level': self.customer_level,
            'industry_type': self.industry_type,
            'dept_id': self.dept_id,
            'dept_name': self.dept_name,
            'sales_id': self.sales_id,
            'sales_name': self.sales_name,
            'discount_rate': float(self.discount_rate) if self.discount_rate else None,
            'payment_method': self.payment_method,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class SalesOrderDetail(db.Model):
    __tablename__ = 'sales_order_detail'
    
    detail_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    order_id = db.Column(db.String(20), db.ForeignKey('sales_order.order_id'), nullable=False, index=True)
    product_id = db.Column(db.String(20), nullable=False, index=True)
    product_name = db.Column(db.String(100), nullable=False)
    product_category = db.Column(db.String(50), nullable=False)
    product_spec = db.Column(db.String(50))
    brand_name = db.Column(db.String(50))
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_price = db.Column(db.Numeric(12, 2), nullable=False)
    unit_cost = db.Column(db.Numeric(10, 2), nullable=False)
    gross_profit = db.Column(db.Numeric(12, 2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.detail_id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'product_category': self.product_category,
            'product_spec': self.product_spec,
            'brand_name': self.brand_name,
            'quantity': self.quantity,
            'unit_price': float(self.unit_price) if self.unit_price else None,
            'total_price': float(self.total_price) if self.total_price else None,
            'unit_cost': float(self.unit_cost) if self.unit_cost else None,
            'gross_profit': float(self.gross_profit) if self.gross_profit else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
