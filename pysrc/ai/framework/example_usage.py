"""
企業級對話框架使用示例
展示如何使用框架的各種功能
"""

import asyncio
import logging
from typing import Dict, Any

# 導入框架組件
from .enterprise_chat_framework import (
    EnterpriseChatFramework,
    FrameworkConfig,
    ResponseType
)
from .semantic_analyzer import SemanticAnalyzer
from .action_dispatcher import ActionDispatcher

# 設置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def basic_usage_example():
    """基本使用示例"""
    print("=== 企業級對話框架基本使用示例 ===")
    
    # 1. 創建框架配置
    config = FrameworkConfig(
        enable_semantic_analysis=True,
        enable_action_dispatch=True,
        enable_context_memory=True,
        enable_streaming=True,
        max_concurrent_conversations=50,
        conversation_timeout=300.0,
        max_context_messages=15,
        cost_budget_per_session=0.5  # 每會話最多0.5美元
    )
    
    # 2. 創建框架實例
    framework = EnterpriseChatFramework(config)
    
    try:
        # 3. 創建對話會話
        session_id = await framework.create_conversation(
            user_id="user123",
            room_id="room456",
            user_role="financial_analyst"
        )
        
        print(f"創建對話會話: {session_id}")
        
        # 4. 處理文本消息
        message = "請幫我分析台積電最近的財務報表"
        response = await framework.process_message(
            session_id=session_id,
            message=message,
            response_type=ResponseType.TEXT
        )
        
        print(f"AI回應: {response}")
        
        # 5. 處理流式消息
        async def handle_stream():
            stream_response = framework.process_message(
                session_id=session_id,
                message="請生成台積電的技術分析報告",
                response_type=ResponseType.STREAM
            )
            
            print("流式回應:")
            async for chunk in stream_response:
                print(chunk, end="", flush=True)
            print()
        
        await handle_stream()
        
        # 6. 獲取結構化回應
        structured_response = await framework.process_message(
            session_id=session_id,
            message="總結我們剛才的對話",
            response_type=ResponseType.STRUCTURED
        )
        
        print(f"結構化回應: {structured_response}")
        
        # 7. 獲取對話狀態
        status = await framework.get_conversation_status(session_id)
        print(f"對話狀態: {status}")
        
        # 8. 獲取框架統計
        stats = framework.get_framework_stats()
        print(f"框架統計: {stats}")
        
    finally:
        # 9. 關閉對話
        await framework.close_conversation(session_id)
        
        # 10. 關閉框架
        await framework.shutdown()

async def semantic_analysis_example():
    """語義分析示例"""
    print("\n=== 語義分析示例 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 測試語義分析
    messages = [
        "請幫我分析股票",
        "今天天氣怎麼樣",
        "無意義的輸入測試",
        "請生成財務報告"
    ]
    
    for message in messages:
        result = await analyzer.analyze_semantics(message, "user")
        print(f"消息: {message}")
        print(f"分析結果: {result}")
        print("-" * 50)

async def action_system_example():
    """動作系統示例"""
    print("\n=== 動作系統示例 ===")
    
    dispatcher = ActionDispatcher()
    
    # 模擬語義分析結果
    semantic_result = {
        "topics": "股票分析,財務報表",
        "entities": "台積電,TSMC",
        "sentiment": "positive",
        "tag": "financial_analysis",
        "actions": "stock_analysis,financial_analysis,chart_generation"
    }
    
    # 獲取動作列表
    actions = dispatcher.get_actions_from_semantic(semantic_result)
    print(f"識別的動作: {[action.value for action in actions]}")
    
    # 執行動作
    context = {
        "message": "分析台積電財務報表",
        "user_id": "user123",
        "room_id": "room456"
    }
    
    results = await dispatcher.execute_actions(actions, context)
    print(f"動作執行結果: {len(results)} 個動作完成")

async def custom_middleware_example():
    """自定義中間件示例"""
    print("\n=== 自定義中間件示例 ===")
    
    # 自定義中間件：內容審核
    async def content_moderation_middleware(context, message):
        """內容審核中間件"""
        sensitive_words = ["敏感詞1", "敏感詞2"]
        for word in sensitive_words:
            if word in message:
                raise ValueError(f"消息包含敏感詞: {word}")
        return message
    
    # 自定義中間件：用戶權限檢查
    async def permission_check_middleware(context, message):
        """權限檢查中間件"""
        if context.user_role == "admin":
            return message
        elif "管理" in message or "刪除" in message:
            raise PermissionError("權限不足")
        return message
    
    # 創建帶自定義中間件的框架
    config = FrameworkConfig()
    framework = EnterpriseChatFramework(config)
    
    # 添加自定義中間件
    framework.add_middleware(content_moderation_middleware)
    framework.add_middleware(permission_check_middleware)
    
    print("已添加自定義中間件")

async def enterprise_features_example():
    """企業功能示例"""
    print("\n=== 企業功能示例 ===")
    
    # 企業級配置
    enterprise_config = FrameworkConfig(
        enable_enterprise_features=True,
        enable_audit_logging=True,
        enable_performance_monitoring=True,
        enable_token_tracking=True,
        cost_budget_per_session=1.0,
        max_concurrent_conversations=200
    )
    
    framework = EnterpriseChatFramework(enterprise_config)
    
    # 註冊自定義處理器
    async def custom_stock_handler(context, message):
        """自定義股票處理器"""
        return {
            "action": "custom_stock_analysis",
            "data": "自定義股票分析結果",
            "timestamp": "2024-01-01T00:00:00Z"
        }
    
    framework.register_custom_handler("stock_analysis", custom_stock_handler)
    
    print("企業功能已啟用")

async def main():
    """主函數"""
    try:
        # 運行所有示例
        await basic_usage_example()
        await semantic_analysis_example()
        await action_system_example()
        await custom_middleware_example()
        await enterprise_features_example()
        
        print("\n=== 所有示例執行完成 ===")
        
    except Exception as e:
        logger.error(f"示例執行失敗: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main()) 