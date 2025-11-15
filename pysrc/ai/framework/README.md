# 企業級對話框架 (Enterprise Chat Framework)

## 📋 概述

企業級對話框架是一個完整的AI對話系統架構，整合了語義分析、動作分發、上下文管理、LLM調用等核心組件，專為企業級應用設計，支持高並發、低成本、可擴展的對話服務。

## 🏗️ 架構特點

### 分層架構
- **接口層**: API路由、中間件管道
- **核心框架層**: 對話管理、上下文控制
- **智能處理層**: 語義分析、動作分發
- **記憶與存儲層**: 上下文記憶、過濾管理
- **基礎設施層**: LLM適配、向量數據庫、監控系統

### 核心組件
- **語義分析器**: 使用便宜的AI模型進行語義理解
- **動作分發器**: 根據語義結果觸發相應動作
- **上下文管理器**: 管理對話歷史和記憶
- **過濾管理器**: 過濾無意義輸入
- **成本追蹤器**: 實時監控API使用成本

## 🚀 快速開始

### 基本使用

```python
import asyncio
from pysrc.ai.framework import (
    EnterpriseChatFramework,
    FrameworkConfig,
    ResponseType
)

async def main():
    # 創建配置
    config = FrameworkConfig(
        enable_semantic_analysis=True,
        enable_action_dispatch=True,
        enable_context_memory=True,
        cost_budget_per_session=0.5
    )
    
    # 創建框架
    framework = EnterpriseChatFramework(config)
    
    # 創建對話
    session_id = await framework.create_conversation(
        user_id="user123",
        room_id="room456",
        user_role="financial_analyst"
    )
    
    # 處理消息
    response = await framework.process_message(
        session_id=session_id,
        message="請分析台積電的財務報表",
        response_type=ResponseType.TEXT
    )
    
    print(response)

asyncio.run(main())
```

### 流式響應

```python
# 流式處理
async def handle_stream():
    stream_response = framework.process_message(
        session_id=session_id,
        message="生成詳細報告",
        response_type=ResponseType.STREAM
    )
    
    async for chunk in stream_response:
        print(chunk, end="", flush=True)
```

### 自定義中間件

```python
# 添加自定義中間件
async def custom_middleware(context, message):
    # 自定義處理邏輯
    return message

framework.add_middleware(custom_middleware)
```

## 📦 組件詳解

### 1. 語義分析器 (SemanticAnalyzer)

使用便宜的AI模型進行語義理解，提取主題、實體、情感、動作標記。

```python
from pysrc.ai.framework import SemanticAnalyzer

analyzer = SemanticAnalyzer()
result = await analyzer.analyze_semantics("請分析股票", "user")
# 返回: {"topics": "股票分析", "entities": "", "sentiment": "neutral", "actions": "stock_analysis"}
```

### 2. 動作分發器 (ActionDispatcher)

根據語義分析結果觸發相應動作，支持並行執行和依賴管理。

```python
from pysrc.ai.framework import ActionDispatcher

dispatcher = ActionDispatcher()
actions = dispatcher.get_actions_from_semantic(semantic_result)
results = await dispatcher.execute_actions(actions, context)
```

### 3. 過濾管理器 (FilterManager)

過濾無意義輸入，識別垃圾消息。

```python
from pysrc.ai.framework import FilterManager

filter_manager = FilterManager()
is_meaningless = filter_manager.is_meaningless("無意義的輸入")
```

## ⚙️ 配置選項

### FrameworkConfig 參數

| 參數 | 類型 | 默認值 | 說明 |
|------|------|--------|------|
| `enable_semantic_analysis` | bool | True | 啟用語義分析 |
| `enable_action_dispatch` | bool | True | 啟用動作分發 |
| `enable_context_memory` | bool | True | 啟用上下文記憶 |
| `enable_streaming` | bool | True | 啟用流式響應 |
| `max_concurrent_conversations` | int | 100 | 最大並發對話數 |
| `conversation_timeout` | float | 300.0 | 對話超時時間(秒) |
| `max_context_messages` | int | 20 | 最大上下文消息數 |
| `cost_budget_per_session` | float | 1.0 | 每會話成本預算(美元) |
| `enable_enterprise_features` | bool | True | 啟用企業功能 |

## 🔧 擴展開發

### 自定義動作處理器

```python
from pysrc.ai.framework import ActionType, ActionResult

async def custom_action_handler(context):
    # 自定義動作邏輯
    return ActionResult(
        action_type=ActionType.CUSTOM_ACTION,
        success=True,
        data={"result": "自定義結果"}
    )

# 註冊處理器
dispatcher.register_handler(ActionType.CUSTOM_ACTION, custom_action_handler)
```

### 自定義中間件

```python
async def custom_middleware(context, message):
    # 預處理邏輯
    processed_message = preprocess(message)
    
    # 後處理邏輯
    if should_block(processed_message):
        raise ValueError("消息被阻擋")
    
    return processed_message

framework.add_middleware(custom_middleware)
```

## 📊 監控與日誌

### 性能監控

```python
# 獲取框架統計
stats = framework.get_framework_stats()
print(f"活躍對話數: {stats['active_conversations']}")
print(f"總對話數: {stats['total_conversations']}")
```

### 成本追蹤

```python
# 獲取語義分析統計
analyzer = SemanticAnalyzer()
token_stats = analyzer.get_token_stats()
print(f"總成本: ${token_stats['total_cost']:.4f}")
```

## 🏢 企業級功能

### 審計日誌
- 完整的操作記錄
- 用戶行為追蹤
- 合規性支持

### 性能監控
- 實時性能指標
- 瓶頸識別
- 自動擴展

### 成本控制
- Token使用量追蹤
- 成本預算管理
- 使用量報警

## 📁 文件結構

```
pysrc/ai/framework/
├── __init__.py                 # 包初始化
├── enterprise_chat_framework.py # 核心框架
├── semantic_analyzer.py        # 語義分析器
├── action_dispatcher.py        # 動作分發器
├── action_handlers.py          # 動作處理器
├── filter_manager.py           # 過濾管理器
├── local_semantic_analyzer.py  # 本地語義分析
├── token_calculator.py         # Token計算器
├── example_usage.py            # 使用示例
├── framework_architecture.html # 架構圖
└── README.md                   # 說明文檔
```

## 🚀 部署建議

### 生產環境配置

```python
config = FrameworkConfig(
    enable_enterprise_features=True,
    enable_audit_logging=True,
    enable_performance_monitoring=True,
    enable_token_tracking=True,
    max_concurrent_conversations=500,
    conversation_timeout=600.0,
    cost_budget_per_session=2.0
)
```

### 高可用性
- 使用Redis進行會話存儲
- 實現負載均衡
- 設置健康檢查

### 安全性
- 實現身份驗證
- 添加內容審核
- 設置訪問控制

## 📞 支持

如有問題或建議，請聯繫開發團隊。

---

**版本**: 1.0.0  
**作者**: Enterprise AI Team  
**更新日期**: 2024年1月 