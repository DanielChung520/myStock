# 語義分析 + 動作分發系統快速參考

## 🚀 快速開始

### 基本使用
```python
from semantic_analyzer import SemanticAnalyzer
from action_dispatcher import ActionDispatcher, ActionType
from action_handlers import ActionHandlers

# 初始化
analyzer = SemanticAnalyzer()
dispatcher = ActionDispatcher()
handlers = ActionHandlers()

# 註冊處理器
dispatcher.register_handler(ActionType.STOCK_ANALYSIS, handlers.handle_stock_analysis)

# 完整流程
semantic_result = await analyzer.analyze_semantics("分析AAPL股票", "user")
actions = dispatcher.get_actions_from_semantic(semantic_result)
results = await dispatcher.execute_actions(actions, context)
```

## 📋 動作枚舉速查

### 基礎動作
| 枚舉 | 說明 | 並行 | 優先級 |
|------|------|------|--------|
| `meaningless` | 無意義輸入 | ❌ | 10 |
| `general_chat` | 一般對話 | ❌ | 5 |

### 搜索動作 (可並行)
| 枚舉 | 說明 | 優先級 | 必需參數 |
|------|------|--------|----------|
| `web_search` | 網路搜索 | 8 | `query` |
| `kb_search` | 知識庫搜索 | 7 | `query` |
| `doc_search` | 文檔搜索 | 8 | `query` |
| `news_search` | 新聞搜索 | 6 | `query` |

### 分析動作
| 枚舉 | 說明 | 並行 | 優先級 | 必需參數 |
|------|------|------|--------|----------|
| `data_analysis` | 資料分析 | ❌ | 7 | `data_source` |
| `chart_gen` | 圖表生成 | ✅ | 6 | `data`, `chart_type` |
| `report_gen` | 報告生成 | ❌ | 5 | - |

### 專業動作 (可並行)
| 枚舉 | 說明 | 優先級 | 必需參數 |
|------|------|--------|----------|
| `stock_analysis` | 股票分析 | 8 | `symbol` |
| `financial_analysis` | 財務分析 | 7 | `company` |
| `technical_analysis` | 技術分析 | 7 | `symbol`, `timeframe` |

### 系統動作
| 枚舉 | 說明 | 並行 | 優先級 |
|------|------|------|--------|
| `system_config` | 系統配置 | ❌ | 9 |
| `user_pref` | 用戶偏好 | ❌ | 8 |
| `session_mgmt` | 會話管理 | ❌ | 6 |

## 🔧 配置參數

### 語義分析配置
```python
semantic_config = {
    'model': 'gpt-3.5-turbo',    # AI模型
    'max_tokens': 150,           # 最大輸出tokens
    'temperature': 0.1,          # 溫度
    'max_input_length': 500,     # 最大輸入長度
    'cache_duration': 3600,      # 緩存時間(秒)
}
```

### 動作配置
```python
ActionConfig(
    action_type=ActionType.STOCK_ANALYSIS,
    priority=8,                  # 優先級 1-10
    parallel=True,               # 是否可並行
    timeout=20.0,                # 超時時間(秒)
    required_params=['symbol'],  # 必需參數
    dependencies=[...]           # 依賴動作
)
```

## 📊 語義分析結果格式

### 標準輸出
```json
{
    "topics": ["股票", "分析"],
    "entities": ["AAPL"],
    "sentiment": "neutral",
    "tag": "股票分析請求",
    "actions": ["stock_analysis", "technical_analysis"],
    "method": "ai",
    "cached": false
}
```

### 無意義輸入
```json
{
    "topics": ["general"],
    "entities": [],
    "sentiment": "neutral",
    "tag": "無意義",
    "actions": ["meaningless"],
    "method": "ai_meaningless",
    "cached": false
}
```

## 🎯 SystemPrompt 模板

### 優化後的簡短版本
```
語義分析專家。分析文本並標記動作。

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
- 只返回JSON，無其他文字
```

## 🔄 工作流程檢查清單

### 開發新功能時
- [ ] 在 `ActionType` 枚舉中添加新類型
- [ ] 在 `ActionDispatcher` 中添加配置
- [ ] 在 `ActionHandlers` 中實現處理器
- [ ] 註冊處理器到分發器
- [ ] 更新語義分析的動作枚舉說明
- [ ] 添加測試用例
- [ ] 更新文檔

### 調試問題時
- [ ] 檢查語義分析結果中的 `actions` 字段
- [ ] 確認動作枚舉映射是否正確
- [ ] 檢查處理器是否已註冊
- [ ] 驗證上下文參數是否完整
- [ ] 查看日誌中的錯誤信息
- [ ] 檢查並行/串行執行邏輯

## 📈 性能監控

### 關鍵指標
```python
# Token使用統計
stats = analyzer.get_token_stats()
print(f"總請求: {stats['total_requests']}")
print(f"總Token: {stats['total_tokens']}")
print(f"總成本: ${stats['total_cost']:.6f}")

# 動作執行摘要
summary = dispatcher.get_action_summary(results)
print(f"成功動作: {summary['successful_actions']}")
print(f"失敗動作: {summary['failed_actions']}")
print(f"總時間: {summary['total_execution_time']:.3f}秒")
```

### 日誌查看
```python
# 語義分析日誌
from logs.semantic_logger import get_semantic_logger
logger = get_semantic_logger("semantic_analyzer")

# 性能監控
from logs.semantic_logger import log_performance
log_performance("動作執行", duration, f"動作:{action_type}")
```

## 🚨 常見問題

### Q: 動作沒有被執行？
A: 檢查語義分析結果中的 `actions` 字段，確認動作枚舉是否正確映射。

### Q: 並行動作沒有並行執行？
A: 確認動作配置中的 `parallel=True`，檢查依賴關係。

### Q: Token使用量過高？
A: 檢查SystemPrompt長度，考慮進一步優化或使用更便宜的模型。

### Q: 緩存沒有生效？
A: 檢查內容哈希是否正確，確認緩存時間設置。

### Q: 動作執行超時？
A: 調整動作配置中的 `timeout` 參數，檢查網絡連接。

## 🔗 相關文件

- `ARCHITECTURE.md` - 完整架構文檔
- `semantic_analyzer.py` - 語義分析器實現
- `action_dispatcher.py` - 動作分發器實現
- `action_handlers.py` - 動作處理器實現
- `filter_manager.py` - 過濾管理器實現
- `logs/semantic_logger.py` - 日誌系統實現
- `test_*.py` - 測試文件

## 📞 開發支持

### 測試命令
```bash
# 測試語義分析動作標記
python test_semantic_actions.py

# 測試完整系統流程
python test_action_system.py

# 計算Token使用量
python token_calculator.py
```

### 調試模式
```python
# 啟用詳細日誌
import logging
logging.basicConfig(level=logging.DEBUG)

# 禁用緩存進行測試
analyzer._cache.clear()
```

這個快速參考指南將幫助您在開發過程中快速找到需要的信息。 