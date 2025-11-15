#!/usr/bin/env python3
"""
獨立的向量化子進程腳本
完全隔離的進程，避免段錯誤
"""

import sys
import os
import json
import time
import asyncio
from pathlib import Path
from datetime import datetime

# 自動設置 PYTHONPATH，確保 vector package 可導入
project_root = str(Path(__file__).parent.parent)
os.environ['PYTHONPATH'] = project_root + ':' + os.environ.get('PYTHONPATH', '')
sys.path.insert(0, project_root)


def main():
    if len(sys.argv) != 2:
        print("使用方法: python vectorize_subprocess.py <user_id>")
        sys.exit(1)
    
    user_id = sys.argv[1]
    print(f"子進程開始向量化用戶: {user_id}")
    
    try:
        # 在子進程中初始化向量化處理器
        from vector.vectorService import SafeVectorizer
        vectorizer = SafeVectorizer()
        
        # 運行異步向量化
        asyncio.run(vectorizer.vectorize_user_messages_safe(user_id))
        
        print("子進程向量化完成")
        sys.exit(0)
        
    except Exception as e:
        print(f"子進程向量化失敗: {e}")
        import traceback
        print(f"異常堆疊: {traceback.format_exc()}")
        sys.exit(1)

if __name__ == "__main__":
    main()
