"""
測試AI無意義輸入識別功能
"""

import asyncio
import sys
from pathlib import Path

# 添加項目根目錄到路徑
sys.path.append(str(Path(__file__).parent.parent.parent))

from semantic_analyzer import SemanticAnalyzer

async def test_meaningless_detection():
    """測試AI無意義輸入識別"""
    print("=== AI無意義輸入識別測試 ===\n")
    
    # 創建語義分析器
    analyzer = SemanticAnalyzer()
    
    # 測試用例 - 這些應該被AI識別為無意義
    meaningless_cases = [
        {
            'content': '你好',
            'role': 'user',
            'description': '問候語'
        },
        {
            'content': '謝謝',
            'role': 'user',
            'description': '感謝語'
        },
        {
            'content': '嗯',
            'role': 'user',
            'description': '確認語'
        },
        {
            'content': '...',
            'role': 'user',
            'description': '省略號'
        },
        {
            'content': '哈哈',
            'role': 'user',
            'description': '笑聲'
        },
        {
            'content': 'ok',
            'role': 'user',
            'description': '英文確認'
        },
        {
            'content': '好',
            'role': 'user',
            'description': '短確認'
        }
    ]
    
    # 測試用例 - 這些應該被正常分析
    meaningful_cases = [
        {
            'content': '請幫我分析一下股票投資的風險和收益',
            'role': 'user',
            'description': '正常投資諮詢'
        },
        {
            'content': 'Python的機器學習庫有哪些推薦的？',
            'role': 'user',
            'description': '技術問題'
        },
        {
            'content': '今天天氣怎麼樣？',
            'role': 'user',
            'description': '日常問題'
        }
    ]
    
    print("測試AI識別無意義輸入...")
    meaningless_count = 0
    
    for i, test_case in enumerate(meaningless_cases, 1):
        print(f"\n測試 {i}: {test_case['description']}")
        print(f"內容: '{test_case['content']}'")
        print(f"角色: {test_case['role']}")
        
        try:
            result = await analyzer.analyze_semantics(
                test_case['content'], 
                test_case['role']
            )
            
            method = result.get('method', 'N/A')
            tag = result.get('tag', 'N/A')
            
            print(f"結果:")
            print(f"  方法: {method}")
            print(f"  標籤: {tag}")
            
            if method == 'ai_meaningless':
                print(f"  ✅ AI正確識別為無意義")
                meaningless_count += 1
            elif method == 'filtered':
                print(f"  ⚠️  被過濾器識別（未到達AI）")
            else:
                print(f"  ❌ 未被識別為無意義")
            
        except Exception as e:
            print(f"  錯誤: {e}")
    
    print(f"\n無意義輸入識別結果: {meaningless_count}/{len(meaningless_cases)} 被AI識別")
    
    print(f"\n測試正常輸入分析...")
    meaningful_count = 0
    
    for i, test_case in enumerate(meaningful_cases, 1):
        print(f"\n測試 {i}: {test_case['description']}")
        print(f"內容: '{test_case['content']}'")
        print(f"角色: {test_case['role']}")
        
        try:
            result = await analyzer.analyze_semantics(
                test_case['content'], 
                test_case['role']
            )
            
            method = result.get('method', 'N/A')
            tag = result.get('tag', 'N/A')
            topics = result.get('topics', [])
            
            print(f"結果:")
            print(f"  方法: {method}")
            print(f"  標籤: {tag}")
            print(f"  主題: {topics}")
            
            if method == 'ai' and tag != '無意義':
                print(f"  ✅ 正常分析")
                meaningful_count += 1
            else:
                print(f"  ❌ 分析異常")
            
        except Exception as e:
            print(f"  錯誤: {e}")
    
    print(f"\n正常輸入分析結果: {meaningful_count}/{len(meaningful_cases)} 正常分析")
    
    # 顯示統計信息
    print(f"\n=== 統計信息 ===")
    stats = analyzer.get_token_stats()
    print(f"總請求數: {stats['total_requests']}")
    print(f"總Token數: {stats['total_tokens']}")
    print(f"總成本: ${stats['total_cost']:.6f}")
    print(f"平均每請求: {stats['average_tokens_per_request']:.1f} tokens")
    print(f"平均每請求成本: ${stats['average_cost_per_request']:.6f}")
    
    print(f"\n測試完成！請檢查 pysrc/ai/logs/semantic.log 文件查看詳細日誌。")

def check_log_file():
    """檢查日誌文件"""
    log_file = Path(__file__).parent.parent / "logs" / "semantic.log"
    
    if log_file.exists():
        print(f"\n=== 日誌文件內容 (最後10行) ===")
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines[-10:]:
                print(line.strip())
    else:
        print(f"\n日誌文件不存在: {log_file}")

if __name__ == "__main__":
    # 運行測試
    asyncio.run(test_meaningless_detection())
    
    # 檢查日誌文件
    check_log_file() 