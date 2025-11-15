#!/usr/bin/env python3
"""
直接使用 ChromaDB 客戶端查看用戶專用集合中的資料
"""

import chromadb
from chromadb.config import Settings
from pathlib import Path
import json

def view_collection_directly():
    """直接查看集合資料"""
    print("=== 直接查看用戶專用集合資料 ===")
    
    try:
        # 設置向量數據庫路徑
        vector_dir = Path(__file__).parent / "vector"
        vector_db_path = vector_dir / "vectorDB"
        
        print(f"數據庫路徑: {vector_db_path}")
        
        # 創建 ChromaDB 客戶端
        client = chromadb.PersistentClient(
            path=str(vector_db_path),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True,
                is_persistent=True,
                persist_directory=str(vector_db_path)
            )
        )
        
        # 列出所有集合
        collections = client.list_collections()
        print(f"\n所有集合: {[col.name for col in collections]}")
        
        # 查找用戶集合
        user_collection_name = "user_Daniel520_messages"
        user_collection = None
        
        for collection in collections:
            if collection.name == user_collection_name:
                user_collection = collection
                break
        
        if not user_collection:
            print(f"❌ 找不到集合: {user_collection_name}")
            return
            
        print(f"\n✅ 找到集合: {user_collection.name}")
        print(f"集合描述: {user_collection.metadata}")
        
        # 獲取集合中的所有資料
        try:
            all_data = user_collection.get()
            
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
            
        # 測試查詢功能
        print(f"\n--- 測試查詢功能 ---")
        try:
            # 使用簡單的查詢
            query_results = user_collection.query(
                query_texts=["白盒測試"],
                n_results=3
            )
            
            if query_results and query_results["ids"]:
                print(f"✅ 查詢到 {len(query_results['ids'][0])} 條相關記錄")
                for i, (doc_id, distance, metadata, document) in enumerate(zip(
                    query_results["ids"][0], 
                    query_results["distances"][0], 
                    query_results["metadatas"][0], 
                    query_results["documents"][0]
                )):
                    print(f"\n查詢結果 {i+1}:")
                    print(f"ID: {doc_id}")
                    print(f"距離: {distance}")
                    print(f"角色: {metadata.get('role', 'N/A')}")
                    print(f"內容: {document[:100]}...")
            else:
                print("❌ 沒有找到相關記錄")
                
        except Exception as e:
            print(f"❌ 查詢時發生錯誤: {str(e)}")
            import traceback
            print(f"錯誤詳情: {traceback.format_exc()}")
            
    except Exception as e:
        print(f"❌ 查看集合時發生錯誤: {str(e)}")
        import traceback
        print(f"錯誤詳情: {traceback.format_exc()}")

if __name__ == "__main__":
    view_collection_directly() 