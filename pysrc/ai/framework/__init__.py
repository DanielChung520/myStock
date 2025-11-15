"""
企業級對話框架包
整合語義分析、動作分發、上下文管理等核心組件
"""

from .enterprise_chat_framework import (
    EnterpriseChatFramework,
    FrameworkConfig,
    ConversationContext,
    ConversationState,
    ResponseType,
    create_enterprise_chat_framework
)

from .semantic_analyzer import SemanticAnalyzer
from .action_dispatcher import ActionDispatcher, ActionType, ActionResult
from .action_handlers import ActionHandlers
from .filter_manager import FilterManager
from .local_semantic_analyzer import LocalSemanticAnalyzer
from .token_calculator import TokenCalculator

__version__ = "1.0.0"
__author__ = "Enterprise AI Team"

__all__ = [
    # 核心框架
    "EnterpriseChatFramework",
    "FrameworkConfig", 
    "ConversationContext",
    "ConversationState",
    "ResponseType",
    "create_enterprise_chat_framework",
    
    # 語義分析
    "SemanticAnalyzer",
    "LocalSemanticAnalyzer",
    
    # 動作系統
    "ActionDispatcher",
    "ActionType",
    "ActionResult", 
    "ActionHandlers",
    
    # 工具組件
    "FilterManager",
    "TokenCalculator"
] 