from extensions import db
from datetime import datetime

class AsyncTask(db.Model):
    """異步任務模型"""
    __tablename__ = 'async_tasks'
    
    # 主鍵
    id = db.Column(db.String(36), primary_key=True)
    
    # 基本信息
    task_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    progress = db.Column(db.Float, default=0)
    message = db.Column(db.String(500))
    
    # 時間信息
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    
    # 創建者
    created_by = db.Column(db.String(50))
    
    # JSON 字段
    task_metadata = db.Column(db.JSON)
    parameters = db.Column(db.JSON)
    result = db.Column(db.JSON)
    
    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'task_type': self.task_type,
            'status': self.status,
            'progress': self.progress,
            'message': self.message,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'created_by': self.created_by,
            'metadata': self.task_metadata if self.task_metadata is not None else {},
            'parameters': self.parameters if self.parameters is not None else {},
            'result': self.result
        } 