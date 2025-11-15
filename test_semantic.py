#!/usr/bin/env python3
"""
語義分析測試腳本
可以單獨運行測試語義分析功能
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加項目路徑
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from pysrc.ai.chat.semantic_analyzer import SemanticAnalyzer

async def test_basic_analysis():
    """基本語義分析測試"""
    print("=== 基本語義分析測試 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 測試用例
    test_cases = [
        {
            'content': '請幫我分析一下股票投資的風險和收益',
            'role': 'user',
            'expected_topics': ['投資理財', '股票', '風險管理']
        },
        {
            'content': 'Python的機器學習庫有哪些推薦的？',
            'role': 'user',
            'expected_topics': ['技術開發', 'Python', '機器學習']
        },
        {
            'content': '這個系統運行得很好，謝謝你的幫助！',
            'role': 'user',
            'expected_sentiment': 'positive'
        },
        {
            'content': '根據您的問題，我建議使用scikit-learn進行機器學習開發。',
            'role': 'ai',
            'expected_entities': ['scikit-learn']
        },
        {
            'content': '我的代碼出現了錯誤，不知道該怎麼辦',
            'role': 'user',
            'expected_sentiment': 'negative'
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 測試 {i} ---")
        print(f"內容: {test_case['content']}")
        print(f"角色: {test_case['role']}")
        
        try:
            result = await analyzer.analyze_semantics(
                test_case['content'], 
                test_case['role']
            )
            
            print(f"分析結果:")
            print(f"  主題: {result.get('topics', [])}")
            print(f"  實體: {result.get('entities', [])}")
            print(f"  情感: {result.get('sentiment', 'N/A')}")
            print(f"  標籤: {result.get('tag', 'N/A')}")
            print(f"  方法: {result.get('method', 'N/A')}")
            
            # 驗證結果
            if 'expected_topics' in test_case:
                expected = test_case['expected_topics']
                actual = result.get('topics', [])
                if any(topic in actual for topic in expected):
                    print(f"  ✅ 主題驗證通過")
                else:
                    print(f"  ❌ 主題驗證失敗: 期望 {expected}, 實際 {actual}")
            
            if 'expected_sentiment' in test_case:
                expected = test_case['expected_sentiment']
                actual = result.get('sentiment', '')
                if actual == expected:
                    print(f"  ✅ 情感驗證通過")
                else:
                    print(f"  ❌ 情感驗證失敗: 期望 {expected}, 實際 {actual}")
            
            if 'expected_entities' in test_case:
                expected = test_case['expected_entities']
                actual = result.get('entities', [])
                if any(entity in actual for entity in expected):
                    print(f"  ✅ 實體驗證通過")
                else:
                    print(f"  ❌ 實體驗證失敗: 期望 {expected}, 實際 {actual}")
                    
        except Exception as e:
            print(f"  ❌ 測試失敗: {e}")

async def test_cache_functionality():
    """測試緩存功能"""
    print("\n=== 緩存功能測試 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 測試內容
    test_content = "請幫我分析一下股票投資的風險和收益"
    test_role = "user"
    
    print(f"測試內容: {test_content}")
    print(f"測試角色: {test_role}")
    
    # 第一次分析
    print("\n第一次分析:")
    result1 = await analyzer.analyze_semantics(test_content, test_role)
    print(f"  方法: {result1.get('method', 'N/A')}")
    print(f"  緩存: {result1.get('cached', False)}")
    
    # 第二次分析（應該使用緩存）
    print("\n第二次分析:")
    result2 = await analyzer.analyze_semantics(test_content, test_role)
    print(f"  方法: {result2.get('method', 'N/A')}")
    print(f"  緩存: {result2.get('cached', False)}")
    
    # 檢查緩存統計
    cache_stats = analyzer.get_cache_stats()
    print(f"\n緩存統計: {cache_stats}")

async def test_content_truncation():
    """測試內容截斷功能"""
    print("\n=== 內容截斷測試 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 長文本測試
    long_content = """
    這是一個非常長的文本，用來測試內容截斷功能。我們需要確保當輸入內容超過最大長度限制時，
    系統能夠智能地截斷內容，而不是簡單地從中間切斷。這樣可以保持語義的完整性，
    並且確保截斷後的內容仍然具有意義。我們希望截斷發生在句子的邊界，
    而不是在單詞的中間，這樣可以保持文本的可讀性。
    
    另外，我們還需要測試各種不同的情況，包括：
    1. 包含多個句子的長文本
    2. 包含特殊字符的文本
    3. 包含數字和符號的文本
    4. 中英文混合的文本
    
    這樣可以確保我們的截斷功能在各種情況下都能正常工作。
    """
    
    print(f"原始長度: {len(long_content)} 字符")
    
    # 測試截斷
    truncated = analyzer._truncate_content(long_content, 200)
    print(f"截斷後長度: {len(truncated)} 字符")
    print(f"截斷後內容: {truncated}")
    
    # 分析截斷後的內容
    result = await analyzer.analyze_semantics(truncated, "user")
    print(f"分析結果: {result.get('tag', 'N/A')}")

async def test_batch_analysis():
    """測試批量分析"""
    print("\n=== 批量分析測試 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 批量測試數據
    batch_data = [
        {'content': '股票投資分析', 'role': 'user'},
        {'content': 'Python編程技巧', 'role': 'user'},
        {'content': '機器學習算法', 'role': 'ai'},
        {'content': '系統架構設計', 'role': 'ai'},
        {'content': '數據庫優化', 'role': 'user'}
    ]
    
    print(f"批量分析 {len(batch_data)} 條內容...")
    
    results = await analyzer.batch_analyze(batch_data)
    
    for i, result in enumerate(results, 1):
        print(f"\n結果 {i}:")
        print(f"  內容: {result['content']}")
        print(f"  角色: {result['role']}")
        print(f"  標籤: {result['analysis'].get('tag', 'N/A')}")
        print(f"  主題: {result['analysis'].get('topics', [])}")

async def test_error_handling():
    """測試錯誤處理"""
    print("\n=== 錯誤處理測試 ===")
    
    analyzer = SemanticAnalyzer()
    
    # 測試空內容
    print("測試空內容:")
    result = await analyzer.analyze_semantics("", "user")
    print(f"  結果: {result.get('method', 'N/A')}")
    
    # 測試None內容
    print("\n測試None內容:")
    result = await analyzer.analyze_semantics(None, "user")
    print(f"  結果: {result.get('method', 'N/A')}")
    
    # 測試特殊字符
    print("\n測試特殊字符:")
    result = await analyzer.analyze_semantics("!@#$%^&*()", "user")
    print(f"  結果: {result.get('tag', 'N/A')}")

async def main():
    """主測試函數"""
    print("開始語義分析測試...")
    print("=" * 50)
    
    try:
        # 執行各種測試
        await test_basic_analysis()
        await test_cache_functionality()
        await test_content_truncation()
        await test_batch_analysis()
        await test_error_handling()
        
        print("\n" + "=" * 50)
        print("所有測試完成！")
        
    except Exception as e:
        print(f"\n測試過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 設置日誌
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 運行測試
    asyncio.run(main()) 