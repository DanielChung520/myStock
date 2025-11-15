#!/usr/bin/env python3
"""
聊天管理器測試腳本
測試 LangChain 和簡化模式的功能
"""

import asyncio
import sys
from pathlib import Path

# 添加項目路徑
project_root = Path(__file__).parent / "pysrc"
sys.path.append(str(project_root))

async def test_chat_manager():
    """測試聊天管理器"""
    try:
        from ai.chat.chat_manager import ChatManager
        
        print("=== 聊天管理器測試 ===")
        
        # 創建聊天管理器
        chat_manager = ChatManager()
        
        # 測試基本聊天功能
        print("\n1. 測試基本聊天功能...")
        result = await chat_manager.chat_completion(
            room_id="test_room_001",
            user_id="test_user_001",
            user_role="測試角色",
            message="你好，請介紹一下你自己",
            deep_think=False,
            web_search=False
        )
        
        print(f"回應: {result['response']}")
        print(f"模型: {result['model']}")
        print(f"Token 使用: {result['usage']}")
        
        # 測試流式聊天
        print("\n2. 測試流式聊天功能...")
        print("流式回應: ", end="", flush=True)
        async for token in chat_manager.stream_chat_completion(
            room_id="test_room_002",
            user_id="test_user_001",
            user_role="測試角色",
            message="請用流式方式回應這個問題",
            deep_think=False,
            web_search=False
        ):
            print(token, end="", flush=True)
        print("\n")
        
        # 測試獲取歷史記錄
        print("\n3. 測試歷史記錄功能...")
        history = await chat_manager.get_chat_history("test_user_001", "test_room_001")
        print(f"歷史記錄: {len(history.get('messages', []))} 條消息")
        
        # 測試搜索功能
        print("\n4. 測試搜索功能...")
        similar = await chat_manager.search_similar_conversations(
            query="自我介紹",
            role="測試角色",
            k=3
        )
        print(f"找到 {len(similar)} 個相似對話")
        
        # 測試對話詳情
        print("\n5. 測試對話詳情功能...")
        details = await chat_manager.get_conversation_details("test_room_001")
        print(f"對話詳情: {details}")
        
        # 關閉資源
        await chat_manager.close()
        
        print("\n=== 測試完成 ===")
        
    except Exception as e:
        print(f"測試失敗: {str(e)}")
        import traceback
        traceback.print_exc()

async def test_context_memory_manager():
    """測試上下文記憶管理器"""
    try:
        from ai.chat.context_memory_manager import ContextMemoryManager
        
        print("\n=== 上下文記憶管理器測試 ===")
        
        # 創建管理器
        context_manager = ContextMemoryManager()
        
        # 啟動處理
        await context_manager.start_processing()
        
        # 測試添加上下文
        print("\n1. 測試添加上下文...")
        await context_manager.add_to_queue("context", {
            "conversation_id": "test_conv_001",
            "role": "測試角色",
            "messages": [
                {"role": "user", "content": "你好"},
                {"role": "assistant", "content": "你好！我是測試助手"}
            ]
        })
        
        # 等待處理
        await asyncio.sleep(2)
        
        # 測試搜索
        print("\n2. 測試搜索功能...")
        contexts = await context_manager.search_similar_contexts(
            query="你好",
            role="測試角色",
            k=3
        )
        print(f"找到 {len(contexts)} 個相關上下文")
        
        # 測試獲取上下文
        print("\n3. 測試獲取上下文...")
        context = await context_manager.get_conversation_context("test_conv_001")
        print(f"上下文: {context}")
        
        # 關閉管理器
        await context_manager.close()
        
        print("\n=== 上下文記憶管理器測試完成 ===")
        
    except Exception as e:
        print(f"上下文記憶管理器測試失敗: {str(e)}")
        import traceback
        traceback.print_exc()

async def main():
    """主測試函數"""
    print("開始測試聊天系統...")
    
    # 測試聊天管理器
    await test_chat_manager()
    
    # 測試上下文記憶管理器
    await test_context_memory_manager()
    
    print("\n所有測試完成！")

if __name__ == "__main__":
    asyncio.run(main()) 