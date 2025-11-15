"""
動作系統測試腳本
測試語義分析 + 動作分發的完整流程
"""

import asyncio
import json
import logging
from typing import Dict, Any

from .semantic_analyzer import SemanticAnalyzer
from .action_dispatcher import ActionDispatcher, ActionType
from .action_handlers import ActionHandlers

# 設置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ActionSystemTester:
    """動作系統測試器"""
    
    def __init__(self):
        self.semantic_analyzer = SemanticAnalyzer()
        self.action_dispatcher = ActionDispatcher()
        self.action_handlers = ActionHandlers()
        self._register_handlers()
    
    def _register_handlers(self):
        """註冊所有動作處理器"""
        # 基礎動作
        self.action_dispatcher.register_handler(
            ActionType.MEANINGLESS, 
            self.action_handlers.handle_meaningless
        )
        self.action_dispatcher.register_handler(
            ActionType.GENERAL_CHAT, 
            self.action_handlers.handle_general_chat
        )
        
        # 資訊檢索動作
        self.action_dispatcher.register_handler(
            ActionType.WEB_SEARCH, 
            self.action_handlers.handle_web_search
        )
        self.action_dispatcher.register_handler(
            ActionType.KNOWLEDGE_BASE_SEARCH, 
            self.action_handlers.handle_knowledge_base_search
        )
        self.action_dispatcher.register_handler(
            ActionType.NEWS_SEARCH, 
            self.action_handlers.handle_news_search
        )
        
        # 資料處理動作
        self.action_dispatcher.register_handler(
            ActionType.DATA_ANALYSIS, 
            self.action_handlers.handle_data_analysis
        )
        self.action_dispatcher.register_handler(
            ActionType.CHART_GENERATION, 
            self.action_handlers.handle_chart_generation
        )
        
        # 專業領域動作
        self.action_dispatcher.register_handler(
            ActionType.STOCK_ANALYSIS, 
            self.action_handlers.handle_stock_analysis
        )
        self.action_dispatcher.register_handler(
            ActionType.FINANCIAL_ANALYSIS, 
            self.action_handlers.handle_financial_analysis
        )
        
        # 外部集成動作
        self.action_dispatcher.register_handler(
            ActionType.API_CALL, 
            self.action_handlers.handle_api_call
        )
        self.action_dispatcher.register_handler(
            ActionType.DATABASE_QUERY, 
            self.action_handlers.handle_database_query
        )
        
        # 系統動作
        self.action_dispatcher.register_handler(
            ActionType.SYSTEM_CONFIG, 
            self.action_handlers.handle_system_config
        )
        
        # 學習和優化動作
        self.action_dispatcher.register_handler(
            ActionType.FEEDBACK_COLLECTION, 
            self.action_handlers.handle_feedback_collection
        )
        self.action_dispatcher.register_handler(
            ActionType.PERFORMANCE_MONITORING, 
            self.action_handlers.handle_performance_monitoring
        )
    
    async def test_complete_flow(self, content: str, role: str = "user") -> Dict[str, Any]:
        """測試完整流程：語義分析 -> 動作分發 -> 動作執行"""
        print(f"\n{'='*60}")
        print(f"測試輸入: {content}")
        print(f"角色: {role}")
        print(f"{'='*60}")
        
        # 步驟1: 語義分析
        print("\n📊 步驟1: 語義分析")
        semantic_result = await self.semantic_analyzer.analyze_semantics(content, role)
        print(f"語義分析結果:")
        print(f"  主題: {semantic_result.get('topics', [])}")
        print(f"  實體: {semantic_result.get('entities', [])}")
        print(f"  情感: {semantic_result.get('sentiment', 'N/A')}")
        print(f"  標籤: {semantic_result.get('tag', 'N/A')}")
        print(f"  方法: {semantic_result.get('method', 'N/A')}")
        print(f"  AI標記動作: {semantic_result.get('actions', [])}")
        
        # 步驟2: 動作分發
        print("\n🎯 步驟2: 動作分發")
        actions = self.action_dispatcher.get_actions_from_semantic(semantic_result)
        print(f"識別的動作: {[action.value for action in actions]}")
        
        # 檢查是否使用了AI標記的動作
        ai_actions = semantic_result.get('actions', [])
        if ai_actions and [action.value for action in actions] == ai_actions:
            print("✅ 使用AI標記的動作")
        elif ai_actions:
            print("⚠️  AI標記動作與最終動作不一致，使用後備邏輯")
        else:
            print("ℹ️  使用後備邏輯判斷動作")
        
        # 步驟3: 構建上下文
        print("\n🔧 步驟3: 構建上下文")
        context = {
            'content': content,
            'role': role,
            'semantic_result': semantic_result,
            'query': content,  # 用於搜索類動作
            'symbol': self._extract_stock_symbol(content),  # 提取股票代碼
            'company': self._extract_company_name(content),  # 提取公司名稱
            'data_source': content,  # 用於資料分析
            'chart_type': 'line',  # 默認圖表類型
        }
        print(f"上下文參數: {list(context.keys())}")
        
        # 步驟4: 執行動作
        print("\n⚡ 步驟4: 執行動作")
        action_results = await self.action_dispatcher.execute_actions(actions, context)
        
        # 步驟5: 結果分析
        print("\n📈 步驟5: 結果分析")
        summary = self.action_dispatcher.get_action_summary(action_results)
        
        print(f"動作執行摘要:")
        print(f"  總動作數: {summary['total_actions']}")
        print(f"  成功動作: {summary['successful_actions']}")
        print(f"  失敗動作: {summary['failed_actions']}")
        print(f"  總執行時間: {summary['total_execution_time']:.3f}秒")
        
        print(f"\n動作詳情:")
        for action_name, stats in summary['action_breakdown'].items():
            success_rate = (stats['success_count'] / stats['count']) * 100
            print(f"  {action_name}: {stats['count']}次, 成功率{success_rate:.1f}%, 總時間{stats['total_time']:.3f}秒")
        
        if summary['errors']:
            print(f"\n錯誤詳情:")
            for error in summary['errors']:
                print(f"  {error['action']}: {error['error']}")
        
        # 步驟6: 整合結果
        print("\n🎉 步驟6: 整合結果")
        integrated_result = self._integrate_results(semantic_result, action_results, summary)
        
        return integrated_result
    
    def _extract_stock_symbol(self, content: str) -> str:
        """提取股票代碼"""
        import re
        # 匹配4-6位數字或字母組合
        pattern = r'\b[A-Z]{2,6}\d{0,2}\b'
        matches = re.findall(pattern, content.upper())
        return matches[0] if matches else ""
    
    def _extract_company_name(self, content: str) -> str:
        """提取公司名稱"""
        import re
        # 匹配包含"公司"、"集團"、"股份"等關鍵詞的名稱
        pattern = r'[\u4e00-\u9fa5]+(?:公司|集團|股份|有限)'
        matches = re.findall(pattern, content)
        return matches[0] if matches else ""
    
    def _integrate_results(self, semantic_result: Dict[str, Any], 
                          action_results: list, summary: Dict[str, Any]) -> Dict[str, Any]:
        """整合所有結果"""
        return {
            'input': {
                'content': semantic_result.get('original_content', ''),
                'role': semantic_result.get('role', 'user')
            },
            'semantic_analysis': semantic_result,
            'actions': {
                'planned': [action.value for action in self.action_dispatcher.get_actions_from_semantic(semantic_result)],
                'executed': [result.action_type.value for result in action_results],
                'results': [result.__dict__ for result in action_results]
            },
            'summary': summary,
            'recommendations': self._generate_recommendations(semantic_result, action_results),
            'timestamp': asyncio.get_event_loop().time()
        }
    
    def _generate_recommendations(self, semantic_result: Dict[str, Any], 
                                action_results: list) -> Dict[str, Any]:
        """生成建議"""
        recommendations = {
            'context_strategy': 'enhance',  # enhance, skip, minimal
            'ai_prompt_enhancement': [],
            'follow_up_actions': []
        }
        
        # 檢查是否有無意義輸入
        if semantic_result.get('method') == 'ai_meaningless':
            recommendations['context_strategy'] = 'skip'
            recommendations['ai_prompt_enhancement'].append('直接回應，無需上下文')
        
        # 檢查是否有搜索結果
        search_results = [r for r in action_results if 'search' in r.action_type.value]
        if search_results:
            recommendations['ai_prompt_enhancement'].append('包含搜索結果到AI提示詞')
        
        # 檢查是否有分析結果
        analysis_results = [r for r in action_results if 'analysis' in r.action_type.value]
        if analysis_results:
            recommendations['ai_prompt_enhancement'].append('包含分析結果到AI提示詞')
        
        # 檢查是否需要後續動作
        if any('chart' in r.action_type.value for r in action_results):
            recommendations['follow_up_actions'].append('生成圖表')
        
        if any('report' in r.action_type.value for r in action_results):
            recommendations['follow_up_actions'].append('生成報告')
        
        return recommendations
    
    async def run_test_suite(self):
        """運行測試套件"""
        test_cases = [
            # 無意義輸入
            {
                'content': '你好',
                'role': 'user',
                'description': '無意義問候語'
            },
            {
                'content': '謝謝',
                'role': 'user',
                'description': '無意義感謝語'
            },
            
            # 股票相關
            {
                'content': '請幫我分析一下AAPL的股票走勢',
                'role': 'user',
                'description': '股票分析請求'
            },
            {
                'content': 'TSLA最近的財務報表怎麼樣？',
                'role': 'user',
                'description': '財務分析請求'
            },
            
            # 搜索相關
            {
                'content': '搜索一下人工智能的最新發展',
                'role': 'user',
                'description': '搜索請求'
            },
            {
                'content': '查詢台積電的最新新聞',
                'role': 'user',
                'description': '新聞搜索請求'
            },
            
            # 資料分析相關
            {
                'content': '幫我分析一下銷售數據的趨勢',
                'role': 'user',
                'description': '資料分析請求'
            },
            {
                'content': '生成一個股價走勢圖',
                'role': 'user',
                'description': '圖表生成請求'
            },
            
            # 系統相關
            {
                'content': '我想修改系統設置',
                'role': 'user',
                'description': '系統配置請求'
            },
            
            # 複雜請求
            {
                'content': '請分析台積電的財務狀況，並生成相關圖表和報告',
                'role': 'user',
                'description': '複雜多動作請求'
            }
        ]
        
        print("🚀 開始動作系統測試套件")
        print(f"總共 {len(test_cases)} 個測試用例")
        
        all_results = []
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{'#'*80}")
            print(f"測試用例 {i}/{len(test_cases)}: {test_case['description']}")
            print(f"{'#'*80}")
            
            try:
                result = await self.test_complete_flow(test_case['content'], test_case['role'])
                all_results.append({
                    'test_case': test_case,
                    'result': result,
                    'success': True
                })
            except Exception as e:
                print(f"❌ 測試失敗: {e}")
                all_results.append({
                    'test_case': test_case,
                    'error': str(e),
                    'success': False
                })
        
        # 生成測試報告
        await self._generate_test_report(all_results)
    
    async def _generate_test_report(self, all_results: list):
        """生成測試報告"""
        print(f"\n{'='*80}")
        print("📊 測試報告")
        print(f"{'='*80}")
        
        successful_tests = [r for r in all_results if r['success']]
        failed_tests = [r for r in all_results if not r['success']]
        
        print(f"總測試數: {len(all_results)}")
        print(f"成功: {len(successful_tests)}")
        print(f"失敗: {len(failed_tests)}")
        print(f"成功率: {(len(successful_tests) / len(all_results)) * 100:.1f}%")
        
        # 統計動作類型
        action_stats = {}
        for result in successful_tests:
            actions = result['result']['actions']['executed']
            for action in actions:
                action_stats[action] = action_stats.get(action, 0) + 1
        
        print(f"\n動作統計:")
        for action, count in sorted(action_stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {action}: {count}次")
        
        # 顯示失敗的測試
        if failed_tests:
            print(f"\n失敗的測試:")
            for test in failed_tests:
                print(f"  {test['test_case']['description']}: {test['error']}")
        
        # 性能統計
        total_time = sum(
            result['result']['summary']['total_execution_time'] 
            for result in successful_tests
        )
        avg_time = total_time / len(successful_tests) if successful_tests else 0
        
        print(f"\n性能統計:")
        print(f"  總執行時間: {total_time:.3f}秒")
        print(f"  平均執行時間: {avg_time:.3f}秒")
        
        # 保存詳細報告
        report_data = {
            'timestamp': asyncio.get_event_loop().time(),
            'summary': {
                'total_tests': len(all_results),
                'successful_tests': len(successful_tests),
                'failed_tests': len(failed_tests),
                'success_rate': (len(successful_tests) / len(all_results)) * 100,
                'total_execution_time': total_time,
                'average_execution_time': avg_time
            },
            'action_stats': action_stats,
            'detailed_results': all_results
        }
        
        # 保存到文件
        with open('action_system_test_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"\n📄 詳細報告已保存到: action_system_test_report.json")
    
    async def close(self):
        """關閉資源"""
        await self.action_handlers.close()


async def main():
    """主函數"""
    tester = ActionSystemTester()
    
    try:
        await tester.run_test_suite()
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main()) 