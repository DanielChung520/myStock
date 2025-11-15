"""
測試語義分析中的動作標記功能
"""

import asyncio
import json
from semantic_analyzer import SemanticAnalyzer

async def test_semantic_actions():
    """測試語義分析中的動作標記"""
    analyzer = SemanticAnalyzer()
    
    test_cases = [
        {
            'content': '你好',
            'expected_actions': ['meaningless'],
            'description': '無意義問候語'
        },
        {
            'content': '請幫我分析一下AAPL的股票走勢',
            'expected_actions': ['stock_analysis', 'technical_analysis'],
            'description': '股票分析請求'
        },
        {
            'content': '搜索一下人工智能的最新發展',
            'expected_actions': ['web_search', 'kb_search'],
            'description': '搜索請求'
        },
        {
            'content': '幫我生成一個銷售數據的圖表',
            'expected_actions': ['data_analysis', 'chart_generation'],
            'description': '圖表生成請求'
        },
        {
            'content': '請分析台積電的財務狀況並生成報告',
            'expected_actions': ['financial_analysis', 'data_analysis', 'report_generation'],
            'description': '複雜分析請求'
        },
        {
            'content': '我想修改系統設置',
            'expected_actions': ['system_config'],
            'description': '系統配置請求'
        }
    ]
    
    print("🧪 測試語義分析動作標記功能")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n測試 {i}: {test_case['description']}")
        print(f"輸入: {test_case['content']}")
        
        # 執行語義分析
        result = await analyzer.analyze_semantics(test_case['content'], 'user')
        
        # 顯示結果
        print(f"AI標記動作: {result.get('actions', [])}")
        print(f"期望動作: {test_case['expected_actions']}")
        
        # 檢查結果
        actual_actions = result.get('actions', [])
        expected_actions = test_case['expected_actions']
        
        # 檢查是否有重疊的動作
        overlap = set(actual_actions) & set(expected_actions)
        if overlap:
            print(f"✅ 匹配動作: {list(overlap)}")
        else:
            print("❌ 沒有匹配的動作")
        
        # 顯示完整結果
        print(f"完整語義分析結果:")
        print(f"  主題: {result.get('topics', [])}")
        print(f"  實體: {result.get('entities', [])}")
        print(f"  情感: {result.get('sentiment', 'N/A')}")
        print(f"  標籤: {result.get('tag', 'N/A')}")
        print(f"  方法: {result.get('method', 'N/A')}")
        
        print("-" * 40)
    
    # 顯示token統計
    print(f"\n📊 Token使用統計:")
    stats = analyzer.get_token_stats()
    print(f"總請求數: {stats['total_requests']}")
    print(f"總Token數: {stats['total_tokens']}")
    print(f"總成本: ${stats['total_cost']:.6f}")
    print(f"平均每請求Token: {stats['average_tokens_per_request']:.1f}")
    print(f"平均每請求成本: ${stats['average_cost_per_request']:.6f}")

if __name__ == "__main__":
    asyncio.run(test_semantic_actions()) 