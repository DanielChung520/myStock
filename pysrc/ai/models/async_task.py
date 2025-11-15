from extensions import db
from datetime import datetime
import json

class AsyncTask(db.Model):
    __tablename__ = 'async_tasks'
    
    id = db.Column(db.String(36), primary_key=True)
    task_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    progress = db.Column(db.Float, default=0)
    message = db.Column(db.String(500))
    start_time = db.Column(db.DateTime, default=datetime.now)
    end_time = db.Column(db.DateTime)
    created_by = db.Column(db.String(50))
    task_metadata = db.Column(db.JSON)
    parameters = db.Column(db.JSON)
    result = db.Column(db.JSON)
    
    def __init__(self, **kwargs):
        if 'metadata' in kwargs:
            kwargs['task_metadata'] = kwargs.pop('metadata')
        super(AsyncTask, self).__init__(**kwargs)
        if self.start_time is None:
            self.start_time = datetime.now()
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_type': self.task_type,
            'status': self.status,
            'progress': self.progress,
            'message': self.message,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'created_by': self.created_by,
            'metadata': self.task_metadata,
            'parameters': self.parameters,
            'result': self.result
        } 