#!/usr/bin/env python3
"""
任務清除功能使用示例
展示如何使用 Task Manager 的清除功能
"""

import sys
import os
import json
from datetime import datetime

# 添加路徑
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.task_manager import task_manager

def example_clear_failed_tasks():
    """示例：清除失敗的任務"""
    print("=== 清除失敗的任務示例 ===")
    
    # 1. 清除所有失敗的任務
    print("\n1. 清除所有失敗的任務:")
    result = task_manager.clear_failed_tasks()
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 2. 只清除聊天類型的失敗任務
    print("\n2. 清除聊天類型的失敗任務:")
    result = task_manager.clear_failed_tasks(task_type="chat")
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 3. 只清除特定用戶的失敗任務
    print("\n3. 清除特定用戶的失敗任務:")
    result = task_manager.clear_failed_tasks(user_id="user123")
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 4. 只清除7天前的失敗任務
    print("\n4. 清除7天前的失敗任務:")
    result = task_manager.clear_failed_tasks(days_old=7)
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 5. 組合條件：清除特定用戶7天前的聊天失敗任務
    print("\n5. 組合條件清除:")
    result = task_manager.clear_failed_tasks(
        task_type="chat",
        user_id="user123",
        days_old=7
    )
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")

def example_clear_specific_task():
    """示例：清除特定任務"""
    print("\n=== 清除特定任務示例 ===")
    
    # 假設有一個任務ID
    task_id = "example-task-id-123"
    
    print(f"清除特定任務: {task_id}")
    result = task_manager.clear_specific_task(task_id)
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")

def example_clear_old_tasks():
    """示例：清除舊任務"""
    print("\n=== 清除舊任務示例 ===")
    
    # 1. 清除7天前的所有任務
    print("\n1. 清除7天前的所有任務:")
    result = task_manager.clear_old_tasks(days_old=7)
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 2. 清除30天前的聊天任務
    print("\n2. 清除30天前的聊天任務:")
    result = task_manager.clear_old_tasks(days_old=30, task_type="chat")
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")

def example_clear_all_tasks():
    """示例：清除所有任務（危險操作）"""
    print("\n=== 清除所有任務示例 ===")
    
    # 注意：這是一個危險操作，需要確認
    print("⚠️  警告：這將清除所有任務！")
    
    # 1. 不確認的清除（會失敗）
    print("\n1. 不確認的清除:")
    result = task_manager.clear_all_tasks(confirm=False)
    print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 2. 確認的清除（實際執行）
    print("\n2. 確認的清除:")
    # 取消註釋下面的行來實際執行清除所有任務
    # result = task_manager.clear_all_tasks(confirm=True)
    # print(f"結果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    print("（已註釋，避免意外清除所有任務）")

def example_task_statistics():
    """示例：查看任務統計"""
    print("\n=== 任務統計示例 ===")
    
    # 獲取任務統計
    stats = task_manager.get_task_statistics()
    print(f"任務統計: {json.dumps(stats, indent=2, ensure_ascii=False)}")

def example_api_calls():
    """示例：通過 API 調用清除任務"""
    print("\n=== API 調用示例 ===")
    
    import requests
    
    base_url = "http://localhost:5001"
    
    # 1. 清除失敗的任務
    print("\n1. 通過 API 清除失敗的任務:")
    try:
        response = requests.post(f"{base_url}/api/tasks/clear/failed", json={
            "task_type": "chat",
            "user_id": "user123",
            "days_old": 7
        })
        print(f"API 響應: {response.status_code}")
        print(f"響應內容: {response.json()}")
    except Exception as e:
        print(f"API 調用失敗: {str(e)}")
    
    # 2. 清除特定任務
    print("\n2. 通過 API 清除特定任務:")
    try:
        response = requests.post(f"{base_url}/api/tasks/clear/specific", json={
            "task_id": "example-task-id-123"
        })
        print(f"API 響應: {response.status_code}")
        print(f"響應內容: {response.json()}")
    except Exception as e:
        print(f"API 調用失敗: {str(e)}")
    
    # 3. 清除舊任務
    print("\n3. 通過 API 清除舊任務:")
    try:
        response = requests.post(f"{base_url}/api/tasks/clear/old", json={
            "days_old": 7,
            "task_type": "chat"
        })
        print(f"API 響應: {response.status_code}")
        print(f"響應內容: {response.json()}")
    except Exception as e:
        print(f"API 調用失敗: {str(e)}")

def main():
    """主函數"""
    print("🔄 Task Manager 清除功能示例")
    print("=" * 50)
    print(f"時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 運行各種示例
        example_clear_failed_tasks()
        example_clear_specific_task()
        example_clear_old_tasks()
        example_clear_all_tasks()
        example_task_statistics()
        example_api_calls()
        
        print("\n✅ 所有示例執行完成")
        
    except Exception as e:
        print(f"❌ 執行示例時發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main() 