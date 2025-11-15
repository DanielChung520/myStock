#!/usr/bin/env python3
"""
查看用戶專用集合中的資料
"""

import asyncio
import json
from pathlib import Path
import sys

# 添加項目根目錄到 Python 路徑
sys.path.insert(0, str(Path(__file__).parent))

from ai.chat.context_memory_manager import ContextMemoryManager

async def view_user_collection():
    """查看用戶專用集合中的資料"""
    print("=== 查看用戶專用集合資料 ===")
    
    try:
        # 初始化 ContextMemoryManager
        context_manager = ContextMemoryManager()
        
        # 初始化向量數據庫
        await context_manager._init_vector_db()
        
        if not context_manager.vector_db:
            print("❌ 向量數據庫不可用")
            return
            
        user_id = "Daniel520"
        collection_name = f"user_{user_id}_messages"
        
        print(f"\n--- 查看集合: {collection_name} ---")
        
        # 檢查集合是否存在
        if collection_name not in context_manager.vector_db.collections:
            print(f"❌ 集合 {collection_name} 不存在")
            return
            
        collection = context_manager.vector_db.collections[collection_name]
        
        # 獲取集合中的所有資料
        try:
            all_data = collection.get()
            
            if not all_data or not all_data["ids"]:
                print("❌ 集合中沒有資料")
                return
                
            print(f"✅ 找到 {len(all_data['ids'])} 條記錄")
            
            # 顯示每條記錄的詳細信息
            for i, (doc_id, metadata, document) in enumerate(zip(all_data["ids"], all_data["metadatas"], all_data["documents"])):
                print(f"\n--- 記錄 {i+1} ---")
                print(f"ID: {doc_id}")
                print(f"用戶ID: {metadata.get('user_id', 'N/A')}")
                print(f"消息索引: {metadata.get('message_index', 'N/A')}")
                print(f"角色: {metadata.get('role', 'N/A')}")
                print(f"時間戳: {metadata.get('timestamp', 'N/A')}")
                print(f"標籤: {metadata.get('tags', 'N/A')}")
                print(f"主題: {metadata.get('topics', 'N/A')}")
                print(f"實體: {metadata.get('entities', 'N/A')}")
                print(f"意圖: {metadata.get('intent', 'N/A')}")
                print(f"情感: {metadata.get('sentiment', 'N/A')}")
                print(f"向量化時間: {metadata.get('vectorized_at', 'N/A')}")
                print(f"內容預覽: {document[:200]}..." if len(document) > 200 else f"內容: {document}")
                
        except Exception as e:
            print(f"❌ 獲取集合資料時發生錯誤: {str(e)}")
            import traceback
            print(f"錯誤詳情: {traceback.format_exc()}")
            
        # 測試搜索功能
        print(f"\n--- 測試搜索功能 ---")
        try:
            search_results = await context_manager.search_user_messages(
                query="白盒測試",
                user_id=user_id,
                k=3
            )
            
            if search_results:
                print(f"✅ 搜索到 {len(search_results)} 條相關記錄")
                for i, result in enumerate(search_results):
                    print(f"\n搜索結果 {i+1}:")
                    print(f"ID: {result.get('id', 'N/A')}")
                    print(f"距離: {result.get('distance', 'N/A')}")
                    print(f"內容: {result.get('document', 'N/A')[:100]}...")
            else:
                print("❌ 沒有找到相關記錄")
                
        except Exception as e:
            print(f"❌ 搜索時發生錯誤: {str(e)}")
            
    except Exception as e:
        print(f"❌ 查看集合時發生錯誤: {str(e)}")
        import traceback
        print(f"錯誤詳情: {traceback.format_exc()}")

if __name__ == "__main__":
    asyncio.run(view_user_collection()) 