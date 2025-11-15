import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime

def setup_loggers():
    """设置通用日志和训练日志"""
    # 创建日志目录
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # 通用日志配置
    general_logger = logging.getLogger('general')
    general_logger.setLevel(logging.INFO)
    
    # 训练日志配置
    training_logger = logging.getLogger('training')
    training_logger.setLevel(logging.INFO)

    # 通用日志文件处理器
    general_handler = RotatingFileHandler(
        os.path.join(log_dir, 'general.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    general_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    general_logger.addHandler(general_handler)

    # 训练日志文件处理器
    training_handler = RotatingFileHandler(
        os.path.join(log_dir, 'training.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    training_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - [%(task_id)s] - %(message)s'
    ))
    training_logger.addHandler(training_handler)

    # 控制台处理器（同时输出到控制台）
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    
    general_logger.addHandler(console_handler)
    training_logger.addHandler(console_handler)

    return general_logger, training_logger

# 创建日志记录适配器
class TrainingLoggerAdapter(logging.LoggerAdapter):
    """训练日志适配器，用于添加任务ID上下文"""
    def process(self, msg, kwargs):
        if 'extra' not in kwargs:
            kwargs['extra'] = {}
        if 'task_id' not in kwargs['extra']:
            kwargs['extra']['task_id'] = getattr(self.extra, 'task_id', 'NO_TASK')
        return msg, kwargs

def get_training_logger(task_id):
    """获取带有任务ID的训练日志记录器"""
    logger = logging.getLogger('training')
    return TrainingLoggerAdapter(logger, {'task_id': task_id}) 