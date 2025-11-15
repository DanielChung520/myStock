#!/usr/bin/env python3
"""
測試向量化功能的腳本
"""

import asyncio
import logging
import sys
import os

# 添加路徑
sys.path.append(os.path.dirname(__file__))

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def test_vectorization():
    """測試向量化功能"""
    try:
        from ai.chat.context_memory_manager import ContextMemoryManager
        
        # 創建管理器實例
        manager = ContextMemoryManager()
        
        # 測試向量化少量消息
        test_user_id = "test_user_vectorization"
        
        # 創建測試消息
        test_messages = [
            {
                "content": "這是一個測試消息",
                "role": "user",
                "timestamp": "2025-01-01T00:00:00",
                "tags": ["測試"],
                "metadata": {
                    "semantic_analysis": {
                        "topics": ["測試"],
                        "sentiment": "neutral"
                    }
                }
            },
            {
                "content": "這是另一個測試消息",
                "role": "ai",
                "timestamp": "2025-01-01T00:01:00",
                "tags": ["測試", "回應"],
                "metadata": {
                    "semantic_analysis": {
                        "topics": ["測試"],
                        "sentiment": "positive"
                    }
                }
            }
        ]
        
        print("開始測試向量化功能...")
        
        # 保存測試消息
        for i, msg in enumerate(test_messages):
            await manager.save_message(
                user_id=test_user_id,
                room_id="test_room",
                role=msg["role"],
                content=msg["content"],
                tags=msg["tags"]
            )
            print(f"已保存消息 {i+1}")
        
        # 測試向量化
        print("開始向量化測試...")
        await manager.vectorize_user_messages_async(test_user_id)
        print("向量化測試完成")
        
        # 清理測試數據
        print("測試完成，請手動清理測試數據")
        
    except Exception as e:
        print(f"測試失敗: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_vectorization()) 