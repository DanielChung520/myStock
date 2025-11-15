# 語義分析 + 動作分發系統架構文檔

## 📋 系統概述

本系統實現了一個智能的語義分析 + 動作分發架構，通過AI進行語義理解，然後根據分析結果觸發相應的預備動作，最後將結果提供給主AI進行回應。

### 核心流程
```
用戶輸入 → 語義分析 → 動作分發 → 並行/串行執行 → 結果整合 → AI回應
```

## 🏗️ 架構組件

### 1. 語義分析器 (SemanticAnalyzer)
**文件**: `semantic_analyzer.py`

#### 功能
- 使用便宜的AI模型 (gpt-3.5-turbo) 進行語義分析
- 提取主題、實體、情感、標籤
- **新增**: 直接標記需要執行的動作枚舉
- 支持緩存機制，避免重複分析
- 集成過濾器，識別無意義輸入

#### 關鍵特性
- **Token優化**: 簡化的SystemPrompt，大幅減少token使用
- **動作標記**: AI直接輸出動作枚舉，提高精確度
- **成本控制**: 使用便宜模型，限制輸入/輸出長度
- **防重複**: 內容哈希檢查，避免重複API調用

#### SystemPrompt (優化後)
```json
{
    "topics": "主題1,主題2",
    "entities": "實體1,實體2", 
    "sentiment": "positive/negative/neutral",
    "tag": "簡短標籤",
    "actions": "action1,action2"
}
```

### 2. 動作分發器 (ActionDispatcher)
**文件**: `action_dispatcher.py`

#### 功能
- 根據語義分析結果確定需要執行的動作
- 管理動作的優先級、並行性、依賴關係
- 執行動作列表，支持並行和串行執行
- 提供動作執行摘要和錯誤處理

#### 動作類型 (20+種)

##### 基礎動作
- `MEANINGLESS` - 無意義輸入，跳過上下文
- `GENERAL_CHAT` - 一般對話

##### 資訊檢索動作 (可並行)
- `WEB_SEARCH` - 網路搜索
- `KNOWLEDGE_BASE_SEARCH` - 知識庫搜索
- `INTERNAL_DOC_SEARCH` - 內部文檔搜索
- `NEWS_SEARCH` - 新聞搜索

##### 資料處理動作
- `DATA_ANALYSIS` - 資料分析
- `CHART_GENERATION` - 圖表生成 (可並行)
- `REPORT_GENERATION` - 報告生成

##### 專業領域動作 (可並行)
- `STOCK_ANALYSIS` - 股票分析
- `FINANCIAL_ANALYSIS` - 財務分析
- `TECHNICAL_ANALYSIS` - 技術分析

##### 外部集成動作 (可並行)
- `API_CALL` - API調用
- `DATABASE_QUERY` - 資料庫查詢
- `EMAIL_SEND` - 發送郵件

##### 系統動作
- `SYSTEM_CONFIG` - 系統配置
- `USER_PREFERENCE` - 用戶偏好
- `SESSION_MANAGEMENT` - 會話管理

##### 學習和優化動作 (可並行)
- `FEEDBACK_COLLECTION` - 反饋收集
- `PERFORMANCE_MONITORING` - 性能監控

### 3. 動作處理器 (ActionHandlers)
**文件**: `action_handlers.py`

#### 功能
- 實現具體的動作執行邏輯
- 支持異步執行
- 提供錯誤處理和降級策略
- 可擴展的處理器註冊機制

#### 處理器類型
- 基礎處理器 (無意義、一般對話)
- 搜索處理器 (網路、知識庫、新聞)
- 分析處理器 (資料、圖表、報告)
- 專業處理器 (股票、財務、技術)
- 集成處理器 (API、資料庫)
- 系統處理器 (配置、偏好)
- 優化處理器 (反饋、監控)

### 4. 過濾管理器 (FilterManager)
**文件**: `filter_manager.py`

#### 功能
- 識別和過濾無意義輸入
- 支持動態規則配置
- 提供過濾結果緩存
- 記錄過濾統計信息

### 5. 日誌系統
**文件**: `logs/semantic_logger.py`

#### 功能
- 專門的語義分析日誌
- 性能監控和統計
- Token使用量追蹤
- 錯誤記錄和分析

## 🔄 工作流程詳解

### 步驟1: 語義分析
```python
# 輸入: 用戶消息
semantic_result = await semantic_analyzer.analyze_semantics(content, role)

# 輸出: 包含actions字段的語義分析結果
{
    "topics": ["股票", "分析"],
    "entities": ["AAPL"],
    "sentiment": "neutral",
    "tag": "股票分析請求",
    "actions": ["stock_analysis", "technical_analysis"],
    "method": "ai"
}
```

### 步驟2: 動作分發
```python
# 優先使用AI標記的動作
actions = action_dispatcher.get_actions_from_semantic(semantic_result)

# 如果AI沒有標記動作，使用後備邏輯
# 按優先級排序，返回ActionType枚舉列表
```

### 步驟3: 上下文構建
```python
context = {
    'content': content,
    'role': role,
    'semantic_result': semantic_result,
    'query': content,
    'symbol': extracted_symbol,
    'company': extracted_company,
    # ... 其他參數
}
```

### 步驟4: 動作執行
```python
# 分離並行和串行動作
parallel_actions = [action for action in actions if action.parallel]
sequential_actions = [action for action in actions if not action.parallel]

# 並行執行
parallel_results = await execute_parallel_actions(parallel_actions, context)

# 串行執行
for action in sequential_actions:
    result = await execute_single_action(action, context)
```

### 步驟5: 結果整合
```python
integrated_result = {
    'input': {...},
    'semantic_analysis': semantic_result,
    'actions': {
        'planned': [...],
        'executed': [...],
        'results': [...]
    },
    'summary': {...},
    'recommendations': {...}
}
```

## ⚙️ 配置管理

### 語義分析配置
```python
semantic_config = {
    'model': 'gpt-3.5-turbo',  # 使用便宜模型
    'max_tokens': 150,         # 限制輸出長度
    'temperature': 0.1,        # 低溫度確保一致性
    'max_input_length': 500,   # 限制輸入長度
    'cache_duration': 3600,    # 緩存1小時
}
```

### 動作配置
```python
ActionConfig(
    action_type=ActionType.STOCK_ANALYSIS,
    priority=8,                # 優先級 1-10
    parallel=True,             # 可並行執行
    timeout=20.0,              # 超時時間
    required_params=['symbol'] # 必需參數
)
```

## 📊 性能優化

### Token優化
- **SystemPrompt簡化**: 從 ~400 tokens 減少到 ~150 tokens
- **成本節省**: 每次請求節省約 $0.0001
- **日積月累**: 每天1000次請求可節省 $0.1

### 並行優化
- **並行動作**: 同時執行多個獨立動作
- **依賴管理**: 處理動作間的依賴關係
- **超時控制**: 避免單個動作阻塞整體流程

### 緩存優化
- **內容哈希**: 避免重複語義分析
- **結果緩存**: 緩存動作執行結果
- **過濾緩存**: 緩存無意義輸入判斷

## 🧪 測試架構

### 測試文件
- `test_semantic_actions.py` - 語義分析動作標記測試
- `test_action_system.py` - 完整系統流程測試
- `token_calculator.py` - Token使用量計算

### 測試用例
1. **無意義輸入測試**
   - 問候語、確認語、純表情
   - 驗證直接返回 "meaningless"

2. **專業領域測試**
   - 股票分析、財務分析、技術分析
   - 驗證正確的動作標記

3. **搜索類測試**
   - 網路搜索、知識庫搜索、新聞搜索
   - 驗證並行執行

4. **複雜請求測試**
   - 多動作組合請求
   - 驗證依賴關係和執行順序

## 🔧 開發指南

### 添加新動作類型
1. 在 `ActionType` 枚舉中添加新類型
2. 在 `ActionDispatcher._setup_default_configs()` 中添加配置
3. 在 `ActionHandlers` 中實現處理器
4. 在 `ActionDispatcher._register_handlers()` 中註冊處理器
5. 更新語義分析的動作枚舉說明

### 添加新處理器
```python
async def handle_new_action(self, context: Dict[str, Any]) -> Dict[str, Any]:
    """處理新動作"""
    try:
        # 實現具體邏輯
        result = await self._execute_new_action(context)
        return {
            'action': 'new_action',
            'data': result,
            'status': 'success'
        }
    except Exception as e:
        return {
            'action': 'new_action',
            'error': str(e),
            'status': 'failed'
        }
```

### 擴展語義分析
1. 修改 `_get_system_prompt()` 中的動作枚舉說明
2. 更新 `_validate_actions()` 中的映射關係
3. 在 `action_dispatcher.py` 中添加後備邏輯

## 📈 監控和日誌

### 日誌類型
- **語義分析日誌**: 記錄分析過程和結果
- **動作執行日誌**: 記錄動作執行狀態
- **性能監控日誌**: 記錄執行時間和資源使用
- **錯誤日誌**: 記錄異常和錯誤信息

### 關鍵指標
- Token使用量和成本
- 動作執行成功率
- 平均響應時間
- 緩存命中率
- 錯誤發生率

## 🚀 部署建議

### 環境要求
- Python 3.8+
- 異步支持 (asyncio)
- OpenAI API 訪問
- 日誌存儲空間

### 性能調優
- 調整緩存時間
- 優化並行動作數量
- 設置合理的超時時間
- 監控API使用量

### 擴展性考慮
- 支持多個AI提供商
- 動態動作配置
- 插件化處理器
- 分布式執行

## 📝 注意事項

### 開發原則
1. **保持架構一致性**: 所有新功能都應遵循現有架構
2. **優先使用AI標記**: 語義分析結果中的actions字段優先於後備邏輯
3. **並行優先**: 盡可能將動作設計為可並行執行
4. **錯誤容錯**: 單個動作失敗不應影響整體流程
5. **成本控制**: 持續監控和優化token使用量

### 常見陷阱
- 避免在語義分析中過度標記動作
- 注意動作間的依賴關係
- 合理設置超時時間
- 定期清理過期緩存
- 監控API使用限額

這個架構文檔將確保後續開發測試都在正確的軌道上進行，避免偏離設計初衷。 