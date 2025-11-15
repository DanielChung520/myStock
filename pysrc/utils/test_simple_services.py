#!/usr/bin/env python3
"""
測試簡化版Task服務
"""

import requests
import time
import json

def test_api_health():
    """測試API健康檢查"""
    try:
        response = requests.get('http://localhost:5001/health', timeout=5)
        print(f"API健康檢查: {response.status_code}")
        if response.status_code == 200:
            print(f"API響應: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"API健康檢查失敗: {e}")
        return False

def test_flower():
    """測試Flower監控"""
    try:
        response = requests.get('http://localhost:5555', timeout=5)
        print(f"Flower監控: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"Flower監控失敗: {e}")
        return False

def test_celery_worker():
    """測試Celery Worker"""
    try:
        from task.celery_app_simple import celery_app
        
        # 提交一個簡單的測試任務
        result = celery_app.send_task('task.tasks.generic_tasks.health_check')
        print(f"測試任務已提交: {result.id}")
        
        # 等待任務完成
        for i in range(10):
            if result.ready():
                print(f"任務完成: {result.get()}")
                return True
            time.sleep(1)
            print(f"等待任務完成... ({i+1}/10)")
        
        print("任務超時")
        return False
        
    except Exception as e:
        print(f"Celery Worker測試失敗: {e}")
        return False

def main():
    """主測試函數"""
    print("=== 測試簡化版Task服務 ===")
    
    # 等待服務啟動
    print("等待服務啟動...")
    time.sleep(3)
    
    # 測試各項服務
    api_ok = test_api_health()
    flower_ok = test_flower()
    worker_ok = test_celery_worker()
    
    print("\n=== 測試結果 ===")
    print(f"API服務: {'✅ 正常' if api_ok else '❌ 失敗'}")
    print(f"Flower監控: {'✅ 正常' if flower_ok else '❌ 失敗'}")
    print(f"Celery Worker: {'✅ 正常' if worker_ok else '❌ 失敗'}")
    
    if all([api_ok, flower_ok, worker_ok]):
        print("\n🎉 所有服務都正常運行！")
    else:
        print("\n⚠️  部分服務有問題，請檢查日誌")

if __name__ == '__main__':
    main() 