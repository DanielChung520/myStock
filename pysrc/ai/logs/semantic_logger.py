"""
語義分析日誌配置
專門用於監控語義分析的性能和成本
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional

def setup_semantic_logger(name: str = "semantic_analyzer", 
                         log_file: Optional[str] = None,
                         max_bytes: int = 1024 * 1024,  # 1MB
                         backup_count: int = 1) -> logging.Logger:
    """
    設置語義分析專用日誌器
    
    Args:
        name: 日誌器名稱
        log_file: 日誌文件路徑，如果為None則使用默認路徑
        max_bytes: 單個日誌文件最大大小（字節）
        backup_count: 備份文件數量
    
    Returns:
        配置好的日誌器
    """
    
    # 確定日誌文件路徑
    if log_file is None:
        logs_dir = Path(__file__).parent
        log_file = logs_dir / "semantic.log"
    
    # 確保日誌目錄存在
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 創建日誌器
    logger = logging.getLogger(name)
    
    # 如果日誌器已經配置過，直接返回
    if logger.handlers:
        return logger
    
    # 設置日誌級別
    logger.setLevel(logging.INFO)
    
    # 創建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 創建文件處理器（帶輪轉）
    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # 創建控制台處理器（可選）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)  # 控制台只顯示警告及以上級別
    console_handler.setFormatter(formatter)
    
    # 添加處理器到日誌器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # 防止日誌重複
    logger.propagate = False
    
    return logger

def get_semantic_logger(name: str = "semantic_analyzer") -> logging.Logger:
    """
    獲取語義分析日誌器
    
    Args:
        name: 日誌器名稱
    
    Returns:
        語義分析日誌器
    """
    return logging.getLogger(name)

# 預定義的日誌器實例
semantic_logger = setup_semantic_logger()

def log_semantic_analysis(content: str, role: str, result: dict, token_usage: Optional[dict] = None):
    """
    記錄語義分析結果
    
    Args:
        content: 分析內容
        role: 角色（user/ai）
        result: 分析結果
        token_usage: token使用信息
    """
    method = result.get('method', 'unknown')
    tag = result.get('tag', 'N/A')
    sentiment = result.get('sentiment', 'N/A')
    cached = result.get('cached', False)
    
    # 基本信息
    log_msg = f"語義分析 - 角色:{role} 方法:{method} 標籤:{tag} 情感:{sentiment} 緩存:{cached}"
    
    # 添加token信息
    if token_usage:
        total_tokens = token_usage.get('total_tokens', 0)
        total_cost = token_usage.get('total_cost', 0.0)
        model = token_usage.get('model', 'N/A')
        log_msg += f" Tokens:{total_tokens} 成本:${total_cost:.6f} 模型:{model}"
    
    # 添加內容預覽（限制長度）
    content_preview = content[:50] + "..." if len(content) > 50 else content
    log_msg += f" 內容:'{content_preview}'"
    
    semantic_logger.info(log_msg)

def log_filtered_input(content: str, role: str, filter_reason: str, filter_info: dict):
    """
    記錄被過濾的輸入
    
    Args:
        content: 被過濾的內容
        role: 角色
        filter_reason: 過濾原因
        filter_info: 過濾信息
    """
    tag = filter_info.get('tag', 'N/A')
    description = filter_info.get('description', '')
    
    content_preview = content[:50] + "..." if len(content) > 50 else content
    log_msg = f"過濾輸入 - 角色:{role} 原因:{filter_reason} 標籤:{tag} 描述:{description} 內容:'{content_preview}'"
    
    semantic_logger.info(log_msg)

def log_token_stats(stats: dict):
    """
    記錄token統計信息
    
    Args:
        stats: token統計字典
    """
    total_requests = stats.get('total_requests', 0)
    total_tokens = stats.get('total_tokens', 0)
    total_cost = stats.get('total_cost', 0.0)
    avg_tokens = stats.get('average_tokens_per_request', 0.0)
    avg_cost = stats.get('average_cost_per_request', 0.0)
    
    log_msg = f"Token統計 - 請求:{total_requests} 總Token:{total_tokens} 總成本:${total_cost:.6f} 平均Token:{avg_tokens:.1f} 平均成本:${avg_cost:.6f}"
    
    semantic_logger.info(log_msg)

def log_error(error_msg: str, error_details: Optional[str] = None):
    """
    記錄錯誤信息
    
    Args:
        error_msg: 錯誤消息
        error_details: 錯誤詳情
    """
    if error_details:
        semantic_logger.error(f"{error_msg} - {error_details}")
    else:
        semantic_logger.error(error_msg)

def log_performance(operation: str, duration: float, additional_info: Optional[str] = None):
    """
    記錄性能信息
    
    Args:
        operation: 操作名稱
        duration: 執行時間（秒）
        additional_info: 額外信息
    """
    log_msg = f"性能監控 - 操作:{operation} 耗時:{duration:.3f}秒"
    if additional_info:
        log_msg += f" {additional_info}"
    
    semantic_logger.info(log_msg)

def log_ai_meaningless(content: str, role: str):
    """
    記錄AI識別的無意義輸入
    
    Args:
        content: 被AI識別為無意義的內容
        role: 角色
    """
    content_preview = content[:50] + "..." if len(content) > 50 else content
    log_msg = f"AI識別無意義 - 角色:{role} 內容:'{content_preview}'"
    
    semantic_logger.info(log_msg) 