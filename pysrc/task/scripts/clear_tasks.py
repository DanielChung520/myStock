#!/usr/bin/env python3
"""
任務清除腳本
提供命令行界面來清除失敗的任務或特定任務
"""

import sys
import os
import argparse
import json
import requests
from datetime import datetime

# 添加路徑
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.task_manager import task_manager

def clear_failed_tasks(task_type=None, user_id=None, days_old=None):
    """清除失敗的任務"""
    print(f"正在清除失敗的任務...")
    print(f"過濾條件: task_type={task_type}, user_id={user_id}, days_old={days_old}")
    
    result = task_manager.clear_failed_tasks(
        task_type=task_type,
        user_id=user_id,
        days_old=days_old
    )
    
    if result.get('status') == 'success':
        print(f"✅ 成功清除 {result.get('cleared_count', 0)} 個失敗任務")
        print(f"消息: {result.get('message', '')}")
    else:
        print(f"❌ 清除失敗: {result.get('error', '未知錯誤')}")
    
    return result

def clear_specific_task(task_id):
    """清除特定任務"""
    print(f"正在清除特定任務: {task_id}")
    
    result = task_manager.clear_specific_task(task_id)
    
    if result.get('status') == 'success':
        print(f"✅ 成功清除任務: {task_id}")
        print(f"消息: {result.get('message', '')}")
    else:
        print(f"❌ 清除失敗: {result.get('error', '未知錯誤')}")
    
    return result

def clear_old_tasks(days_old=7, task_type=None):
    """清除舊任務"""
    print(f"正在清除 {days_old} 天前的舊任務...")
    if task_type:
        print(f"任務類型: {task_type}")
    
    result = task_manager.clear_old_tasks(
        days_old=days_old,
        task_type=task_type
    )
    
    if result.get('status') == 'success':
        print(f"✅ 成功清除 {result.get('cleared_count', 0)} 個舊任務")
        print(f"消息: {result.get('message', '')}")
    else:
        print(f"❌ 清除失敗: {result.get('error', '未知錯誤')}")
    
    return result

def clear_all_tasks(confirm=False):
    """清除所有任務"""
    if not confirm:
        print("⚠️  警告: 這將清除所有任務！")
        print("請使用 --confirm 參數來確認此操作")
        return {'status': 'error', 'error': '需要確認'}
    
    print("⚠️  正在清除所有任務...")
    
    result = task_manager.clear_all_tasks(confirm=True)
    
    if result.get('status') == 'success':
        print(f"✅ 成功清除 {result.get('cleared_count', 0)} 個任務")
        print(f"消息: {result.get('message', '')}")
    else:
        print(f"❌ 清除失敗: {result.get('error', '未知錯誤')}")
    
    return result

def list_failed_tasks(task_type=None, user_id=None):
    """列出失敗的任務"""
    print("正在獲取失敗的任務列表...")
    
    history = task_manager.get_task_history()
    failed_tasks = []
    
    for task_info in history:
        task_id = task_info.get('task_id')
        if not task_id:
            continue
        
        # 檢查任務狀態
        status = task_manager.get_task_status(task_id)
        if status.get('state') != 'FAILURE':
            continue
        
        # 檢查過濾條件
        if task_type and task_info.get('type') != task_type:
            continue
        
        if user_id and task_info.get('data', {}).get('user_id') != user_id:
            continue
        
        failed_tasks.append({
            'task_id': task_id,
            'type': task_info.get('type'),
            'user_id': task_info.get('data', {}).get('user_id'),
            'submitted_at': task_info.get('submitted_at'),
            'error': status.get('error', '未知錯誤')
        })
    
    if failed_tasks:
        print(f"\n找到 {len(failed_tasks)} 個失敗的任務:")
        print("-" * 80)
        for i, task in enumerate(failed_tasks, 1):
            print(f"{i}. 任務ID: {task['task_id']}")
            print(f"   類型: {task['type']}")
            print(f"   用戶: {task['user_id']}")
            print(f"   提交時間: {task['submitted_at']}")
            print(f"   錯誤: {task['error'][:100]}...")
            print()
    else:
        print("沒有找到失敗的任務")
    
    return failed_tasks

def show_task_statistics():
    """顯示任務統計信息"""
    print("正在獲取任務統計信息...")
    
    stats = task_manager.get_task_statistics()
    
    if stats.get('status') == 'error':
        print(f"❌ 獲取統計失敗: {stats.get('error', '未知錯誤')}")
        return
    
    print("\n📊 任務統計信息:")
    print("-" * 40)
    print(f"總任務數: {stats.get('total_tasks', 0)}")
    print(f"活躍任務: {stats.get('active_tasks', 0)}")
    print(f"已完成: {stats.get('completed_tasks', 0)}")
    print(f"失敗任務: {stats.get('failed_tasks', 0)}")
    print(f"成功率: {stats.get('success_rate', 0):.1f}%")
    
    # 按類型統計
    type_stats = stats.get('type_statistics', {})
    if type_stats:
        print("\n📈 按類型統計:")
        for task_type, type_info in type_stats.items():
            total = type_info.get('total', 0)
            completed = type_info.get('completed', 0)
            failed = type_info.get('failed', 0)
            success_rate = (completed / total * 100) if total > 0 else 0
            print(f"  {task_type}: 總計{total}, 完成{completed}, 失敗{failed}, 成功率{success_rate:.1f}%")

def main():
    parser = argparse.ArgumentParser(description='任務清除工具')
    parser.add_argument('action', choices=['clear-failed', 'clear-specific', 'clear-old', 'clear-all', 'list-failed', 'stats'],
                       help='執行的操作')
    
    # 清除失敗任務的參數
    parser.add_argument('--task-type', help='任務類型過濾')
    parser.add_argument('--user-id', help='用戶ID過濾')
    parser.add_argument('--days-old', type=int, help='天數過濾（清除失敗任務時）')
    
    # 清除特定任務的參數
    parser.add_argument('--task-id', help='要清除的任務ID')
    
    # 清除舊任務的參數
    parser.add_argument('--days', type=int, default=7, help='清除多少天前的任務（默認7天）')
    
    # 清除所有任務的參數
    parser.add_argument('--confirm', action='store_true', help='確認清除所有任務')
    
    args = parser.parse_args()
    
    print(f"🔄 任務清除工具 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        if args.action == 'clear-failed':
            clear_failed_tasks(
                task_type=args.task_type,
                user_id=args.user_id,
                days_old=args.days_old
            )
        
        elif args.action == 'clear-specific':
            if not args.task_id:
                print("❌ 錯誤: 清除特定任務需要提供 --task-id 參數")
                sys.exit(1)
            clear_specific_task(args.task_id)
        
        elif args.action == 'clear-old':
            clear_old_tasks(
                days_old=args.days,
                task_type=args.task_type
            )
        
        elif args.action == 'clear-all':
            clear_all_tasks(confirm=args.confirm)
        
        elif args.action == 'list-failed':
            list_failed_tasks(
                task_type=args.task_type,
                user_id=args.user_id
            )
        
        elif args.action == 'stats':
            show_task_statistics()
        
    except KeyboardInterrupt:
        print("\n⚠️  操作被用戶中斷")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 執行過程中發生錯誤: {str(e)}")
        sys.exit(1)
    
    print("\n✅ 操作完成")

if __name__ == '__main__':
    main() 