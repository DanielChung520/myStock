import uuid
from extensions import db
import bcrypt
import logging
from datetime import datetime
from decimal import Decimal

class StockList(db.Model):
    __tablename__ = 'stk_list'
    
    id = db.Column(db.String(45), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticker = db.Column(db.String(45), nullable=True)
    region = db.Column(db.String(45), nullable=True)
    stk_no = db.Column(db.String(45), nullable=True)
    name = db.Column(db.String(255), nullable=True)
    industry = db.Column(db.String(45), nullable=True)
    isin = db.Column(db.String(45), nullable=True)
    market_date = db.Column(db.DateTime, nullable=True)
    type = db.Column(db.String(45), nullable=True)
    cfi = db.Column(db.String(45), nullable=True)
    status = db.Column(db.String(45), nullable=True)
    remark = db.Column(db.String(255), nullable=True)

    def __repr__(self):
        return f'<StockList {self.ticker}>'

class Ticker(db.Model):
    __tablename__ = 'ticker'
    
    ticker = db.Column(db.String(24), primary_key=True)
    date = db.Column(db.DateTime, primary_key=True)
    open = db.Column(db.Numeric(12, 4), nullable=True)
    high = db.Column(db.Numeric(12, 4), nullable=True)
    low = db.Column(db.Numeric(12, 4), nullable=True)
    close = db.Column(db.Numeric(12, 4), nullable=True)
    adj_close = db.Column(db.Numeric(12, 4), nullable=True)
    volume = db.Column(db.Numeric(15, 1), nullable=True)

    def __repr__(self):
        return f'<Ticker {self.ticker} {self.date}>'

    def to_dict(self):
        return {
            'ticker': self.ticker,
            'date': self.date.strftime('%Y-%m-%d'),
            'open': float(self.open) if self.open else None,
            'high': float(self.high) if self.high else None,
            'low': float(self.low) if self.low else None,
            'close': float(self.close) if self.close else None,
            'adj_close': float(self.adj_close) if self.adj_close else None,
            'volume': float(self.volume) if self.volume else None
        }