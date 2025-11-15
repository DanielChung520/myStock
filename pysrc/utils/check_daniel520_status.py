#!/usr/bin/env python3
"""
診斷 Daniel520 的向量化狀態和對話記錄問題
"""

import asyncio
import json
from pathlib import Path
import sys

# 添加項目根目錄到 Python 路徑
sys.path.insert(0, str(Path(__file__).parent))

from ai.chat.context_memory_manager import ContextMemoryManager
from vector.vectorService import MLModel
import chromadb

async def diagnose_daniel520():
    """診斷 Daniel520 的問題"""
    print("=== 診斷 Daniel520 向量化狀態 ===")
    
    try:
        # 初始化 ContextMemoryManager
        context_manager = ContextMemoryManager()
        
        # 檢查 JSON 文件
        history_file = context_manager._get_user_history_path("Daniel520")
        print(f"\n1. 檢查歷史記錄文件: {history_file}")
        
        if history_file.exists():
            with open(history_file, 'r', encoding='utf-8') as f:
                history_data = json.load(f)
            
            print(f"   文件存在，包含 {len(history_data.get('messages', []))} 條消息")
            
            # 檢查每條消息的狀態
            for i, msg in enumerate(history_data.get('messages', [])):
                print(f"   消息 {i+1}: role={msg.get('role')}, status={msg.get('status')}, vectorized={msg.get('vectorized')}")
                print(f"   內容: {msg.get('content', '')[:50]}...")
        else:
            print("   文件不存在！")
        
        # 檢查向量數據庫
        print(f"\n2. 檢查向量數據庫")
        try:
            # 初始化 MLModel
            ml_model = MLModel()
            
            # 檢查用戶消息集合
            user_id = "Daniel520"
            collection_name = f"user_{user_id}_messages"
            
            # 統計用戶消息數量
            count_result = ml_model.count_user_messages(user_id)
            print(f"   用戶 {user_id} 消息統計: {count_result}")
            
            # 查詢用戶消息
            query_result = ml_model.query_user_messages(user_id, n_results=5)
            print(f"   用戶 {user_id} 消息查詢: {query_result.get('status')}")
            
            if query_result.get('status') == 'success' and query_result.get('results', {}).get('ids'):
                results = query_result['results']
                print(f"   找到 {len(results['ids'])} 條向量記錄:")
                for i, (id, metadata, document) in enumerate(zip(results['ids'], results['metadatas'], results['documents'])):
                    print(f"     {i+1}. ID: {id}")
                    print(f"        內容: {document[:100]}...")
                    print(f"        元數據: {metadata}")
            else:
                print(f"   沒有找到向量記錄或查詢失敗")
                
        except Exception as e:
            print(f"   向量數據庫檢查失敗: {e}")
        
        # 檢查隊列狀態
        print(f"\n3. 檢查隊列狀態")
        try:
            queue_size = context_manager.processing_queue.qsize()
            print(f"   當前隊列大小: {queue_size}")
            
            # 檢查是否有未處理的任務
            pending_messages = []
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                
                for msg in history_data.get('messages', []):
                    if msg.get('status') == 'pending' and not msg.get('vectorized', False):
                        pending_messages.append(msg)
            
            print(f"   未向量化的消息數量: {len(pending_messages)}")
            for i, msg in enumerate(pending_messages):
                print(f"     {i+1}. {msg.get('role')}: {msg.get('content', '')[:50]}...")
                
        except Exception as e:
            print(f"   隊列檢查失敗: {e}")
        
        # 嘗試手動觸發向量化
        print(f"\n4. 嘗試手動觸發向量化")
        try:
            # 檢查是否有未向量化的消息
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                
                pending_count = 0
                for msg in history_data.get('messages', []):
                    if msg.get('status') == 'pending' and not msg.get('vectorized', False):
                        pending_count += 1
                
                if pending_count > 0:
                    print(f"   發現 {pending_count} 條未向量化的消息，嘗試向量化...")
                    
                    # 手動觸發向量化
                    await context_manager.vectorize_user_messages_async("Daniel520")
                    print(f"   向量化處理完成")
                else:
                    print(f"   沒有未向量化的消息")
                    
        except Exception as e:
            print(f"   手動向量化失敗: {e}")
        
        # 最終檢查
        print(f"\n5. 最終狀態檢查")
        try:
            # 重新檢查向量數據庫
            ml_model = MLModel()
            final_count_result = ml_model.count_user_messages("Daniel520")
            print(f"   最終向量記錄數量: {final_count_result}")
            
            # 重新檢查 JSON 文件
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                
                vectorized_count = sum(1 for msg in history_data.get('messages', []) if msg.get('vectorized', False))
                total_count = len(history_data.get('messages', []))
                print(f"   JSON 文件: {vectorized_count}/{total_count} 條消息已向量化")
                
        except Exception as e:
            print(f"   最終檢查失敗: {e}")
            
    except Exception as e:
        print(f"診斷過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(diagnose_daniel520()) 