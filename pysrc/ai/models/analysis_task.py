from extensions import db
from datetime import datetime

class AnalysisTask(db.Model):
    __tablename__ = 'analysis_tasks'
    
    id = db.Column(db.String(36), primary_key=True)
    status = db.Column(db.String(20), nullable=False)  # pending, running, completed, error
    progress = db.Column(db.Float, default=0)  # 0-100
    message = db.Column(db.String(500))
    start_time = db.Column(db.DateTime, default=datetime.now)
    end_time = db.Column(db.DateTime)
    total_stocks = db.Column(db.Integer)
    processed_stocks = db.Column(db.Integer, default=0)
    current_stock = db.Column(db.String(20))
    
    def __init__(self, **kwargs):
        super(AnalysisTask, self).__init__(**kwargs)
        if self.start_time is None:
            self.start_time = datetime.now()
    
    def to_dict(self):
        return {
            'id': self.id,
            'status': self.status,
            'progress': self.progress,
            'message': self.message,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'total_stocks': self.total_stocks,
            'processed_stocks': self.processed_stocks,
            'current_stock': self.current_stock
        } 