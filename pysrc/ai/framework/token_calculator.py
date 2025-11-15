"""
Token計算器
比較優化前後的SystemPrompt長度
"""

import tiktoken
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

def count_tokens(text: str) -> int:
    """計算文本的token數量"""
    try:
        tokenizer = tiktoken.get_encoding("cl100k_base")
        return len(tokenizer.encode(text))
    except Exception as e:
        print(f"Token計算失敗: {e}")
        return len(text) // 4  # 粗略估算

def compare_prompts():
    """比較優化前後的SystemPrompt"""
    
    # 優化前的SystemPrompt
    old_prompt = """你是一個語義分析專家。請對輸入的文本進行簡潔的語義分析，並標記需要執行的動作。

分析要求：
1. 提取3-5個主要主題（用逗號分隔）
2. 識別2-3個重要名詞/實體（用逗號分隔）
3. 判斷情感傾向：positive/negative/neutral
4. 生成1個簡短標籤（10字以內）
5. 標記需要執行的動作枚舉（用逗號分隔）

動作枚舉說明：
- meaningless: 無意義輸入（問候語、確認語、純表情等）
- general_chat: 一般對話
- web_search: 需要網路搜索
- kb_search: 需要知識庫搜索
- doc_search: 需要內部文檔搜索
- news_search: 需要新聞搜索
- data_analysis: 需要資料分析
- chart_gen: 需要生成圖表
- report_gen: 需要生成報告
- stock_analysis: 需要股票分析
- financial_analysis: 需要財務分析
- technical_analysis: 需要技術分析
- api_call: 需要API調用
- db_query: 需要資料庫查詢
- system_config: 需要系統配置
- user_pref: 需要用戶偏好設置
- session_mgmt: 需要會話管理
- feedback: 需要收集反饋
- perf_monitor: 需要性能監控

重要指示：
- 如果輸入是無意義的內容（如：你好、謝謝、嗯、...、哈哈等問候語、確認語或純表情），請直接回復"meaningless"
- 如果輸入內容過短（少於3個字符）或純符號，請直接回復"meaningless"
- 如果輸入是重複字符或無實際意義，請直接回復"meaningless"
- 動作枚舉要準確對應用戶的實際需求，不要過度標記

輸出格式（JSON）：
{
    "topics": "主題1,主題2,主題3",
    "entities": "實體1,實體2",
    "sentiment": "positive/negative/neutral",
    "tag": "簡短標籤",
    "actions": "action1,action2,action3"
}

注意：
- 只返回JSON格式，不要其他文字
- 保持簡潔，避免冗長描述
- 如果無法識別，使用"general"作為主題
- 動作枚舉要按優先級排序，最重要的動作放在前面
- 對於無意義輸入，直接回復"meaningless"而不是JSON
"""

    # 優化後的SystemPrompt
    new_prompt = """語義分析專家。分析文本並標記動作。

輸出JSON格式：
{
    "topics": "主題1,主題2",
    "entities": "實體1,實體2", 
    "sentiment": "positive/negative/neutral",
    "tag": "簡短標籤",
    "actions": "action1,action2"
}

動作枚舉：
meaningless(無意義), general_chat(一般對話), web_search(網路搜索), kb_search(知識庫), 
doc_search(文檔), news_search(新聞), data_analysis(資料分析), chart_gen(圖表), 
report_gen(報告), stock_analysis(股票), financial_analysis(財務), technical_analysis(技術), 
api_call(API), db_query(資料庫), system_config(系統), user_pref(偏好), session_mgmt(會話), 
feedback(反饋), perf_monitor(監控)

規則：
- 無意義輸入(你好/謝謝/嗯等)直接回復"meaningless"
- 動作按重要性排序
- 只返回JSON，無其他文字"""

    # 計算token數量
    old_tokens = count_tokens(old_prompt)
    new_tokens = count_tokens(new_prompt)
    
    # 計算節省比例
    saved_tokens = old_tokens - new_tokens
    saved_percentage = (saved_tokens / old_tokens) * 100
    
    # 計算成本節省 (假設使用gpt-3.5-turbo)
    cost_per_1k_tokens = 0.0005  # $0.0005 per 1K input tokens
    saved_cost = (saved_tokens / 1000) * cost_per_1k_tokens
    
    print("📊 SystemPrompt Token 比較")
    print("=" * 50)
    print(f"優化前: {old_tokens} tokens")
    print(f"優化後: {new_tokens} tokens")
    print(f"節省: {saved_tokens} tokens ({saved_percentage:.1f}%)")
    print(f"成本節省: ${saved_cost:.6f} per request")
    
    # 如果每天1000次請求的節省
    daily_savings = saved_cost * 1000
    monthly_savings = daily_savings * 30
    yearly_savings = daily_savings * 365
    
    print(f"\n💰 成本節省預估 (假設每天1000次請求):")
    print(f"每日節省: ${daily_savings:.4f}")
    print(f"每月節省: ${monthly_savings:.2f}")
    print(f"每年節省: ${yearly_savings:.2f}")
    
    # 顯示字符數比較
    old_chars = len(old_prompt)
    new_chars = len(new_prompt)
    saved_chars = old_chars - new_chars
    saved_chars_percentage = (saved_chars / old_chars) * 100
    
    print(f"\n📝 字符數比較:")
    print(f"優化前: {old_chars} 字符")
    print(f"優化後: {new_chars} 字符")
    print(f"節省: {saved_chars} 字符 ({saved_chars_percentage:.1f}%)")
    
    return {
        'old_tokens': old_tokens,
        'new_tokens': new_tokens,
        'saved_tokens': saved_tokens,
        'saved_percentage': saved_percentage,
        'saved_cost': saved_cost
    }

if __name__ == "__main__":
    compare_prompts() 