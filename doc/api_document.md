# API 路由文檔

## 目錄
- [功能管理](#功能管理)
- [用戶管理](#用戶管理)
  - [用戶基礎操作](#用戶基礎操作)
  - [用戶認證](#用戶認證)
- [角色管理](#角色管理)
  - [角色基礎操作](#角色基礎操作)
  - [角色功能管理](#角色功能管理)
- [AI 服務](#ai-服務)
  - [AI 角色管理](#ai-角色管理)
  - [聊天室管理](#聊天室管理)
  - [LLM 模型管理](#llm-模型管理)
  - [AI 分析](#ai-分析)
  - [聊天服務](#聊天服務)
  - [分析服務](#分析服務)
- [股票服務](#股票服務)
  - [股票基礎管理](#股票基礎管理)
  - [股票價格管理](#股票價格管理)
- [RAG 服務](#rag-服務)
  - [知識庫管理](#知識庫管理)
  - [經驗庫管理](#經驗庫管理)
  - [資源管理](#資源管理)
- [向量服務](#向量服務)
  - [模型管理](#模型管理)
  - [交易與指標查詢](#交易與指標查詢)
  - [資料庫管理](#資料庫管理)
- [地圖服務](#地圖服務)
  - [區域管理](#區域管理)
  - [地圖區域管理](#地圖區域管理)
  - [國家管理](#國家管理)
- [地理編碼服務](#地理編碼服務)
- [任務管理](#任務管理)
  - [HTTP 接口](#http-接口)
  - [WebSocket 事件](#websocket-事件)

## 功能管理
**基礎路徑**: `/api/function`  
**代碼路徑**: `routes/function_routes.py`

| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/function` | GET | 獲取所有功能列表 | `get_functions()` |
| `/api/function` | POST | 創建新功能 | `create_function()` |
| `/api/function/<uid>` | GET | 獲取特定功能 | `get_function()` |
| `/api/function/<uid>` | PUT | 更新功能 | `update_function()` |
| `/api/function/<uid>` | DELETE | 刪除功能 | `delete_function()` |

## 用戶管理
**基礎路徑**: `/api`  
**代碼路徑**: `routes/users_routes.py`

### 用戶基礎操作
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/users/` | GET | 獲取所有用戶列表 | `users_list()` |
| `/api/users/` | POST | 創建新用戶 | `create_user()` |
| `/api/users/<user_id>` | GET | 檢查用戶是否存在 | `user_operations()` |
| `/api/users/<user_id>` | PUT | 更新用戶信息 | `user_operations()` |
| `/api/users/<user_id>` | DELETE | 刪除用戶 | `user_operations()` |

### 用戶認證
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/users/auth/login` | POST | 用戶登錄 | `login()` |
| `/api/users/auth/validate` | GET | 驗證令牌 | `validate_token()` |
| `/api/users/auth/register` | POST | 用戶註冊 | `register()` |
| `/api/users/auth/change-password` | POST | 修改密碼 | `change_password()` |
| `/api/users/reset-password/<user_id>` | POST | 重置密碼 | `reset_password()` |

## 角色管理
**基礎路徑**: `/api/role`  
**代碼路徑**: `routes/role_routes.py`

### 角色基礎操作
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/role/` | POST | 創建新角色 | `create_role()` |
| `/api/role/` | GET | 獲取所有角色 | `get_all_roles()` |
| `/api/role/<role_id>` | GET | 獲取特定角色 | `get_role()` |
| `/api/role/<role_id>` | PUT | 更新角色 | `update_role()` |
| `/api/role/<role_id>` | DELETE | 刪除角色 | `delete_role()` |

### 角色功能管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/role/function` | POST | 創建或更新角色功能權限 | `create_role_function()` |
| `/api/role/function` | GET | 獲取所有角色功能權限 | `get_all_role_functions()` |
| `/api/role/function/<role_id>` | GET | 獲取特定角色的功能權限 | `get_role_functions()` |
| `/api/role/function/<role_function_id>` | PUT | 更新角色功能權限 | `update_role_function()` |

## AI 服務
**基礎路徑**: `/api/ai`  
**代碼路徑**: `ai/ai_routes.py`

### AI 角色管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/ai/roles` | GET | 獲取所有 AI 角色列表 | `get_ai_roles()` |
| `/api/ai/roles/<role_name>` | GET | 獲取特定 AI 角色資料 | `get_ai_role()` |
| `/api/ai/roles` | POST | 新增 AI 角色 | `add_ai_role()` |
| `/api/ai/roles/<role_name>` | PUT | 更新 AI 角色 | `update_ai_role()` |
| `/api/ai/roles/<role_name>` | DELETE | 刪除 AI 角色 | `delete_ai_role()` |

### 聊天室管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/ai/rooms` | GET | 獲取所有 AI 角色房間列表 | `get_ai_role_rooms()` |
| `/api/ai/rooms/<role_name>/titles` | GET | 獲取角色的對話標題列表 | `get_titles_by_role_name()` |
| `/api/ai/rooms/<role_name>/<title>` | GET | 獲取特定對話內容 | `get_room_content()` |
| `/api/ai/rooms` | POST | 新增 AI 角色房間 | `add_ai_role_room()` |
| `/api/ai/rooms/<role_name>/<title>` | PUT | 更新 AI 角色房間 | `update_ai_role_room()` |
| `/api/ai/rooms/<role_name>/<title>` | DELETE | 軟刪除 AI 角色房間 | `delete_ai_role_room()` |
| `/api/ai/rooms/cleanup` | POST | 硬刪除過期的角色房間 | `cleanup_expired_rooms()` |

### LLM 模型管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/ai/llm/models` | GET | 獲取所有可用的 LLM 模型列表 | `get_available_models()` |
| `/api/ai/llm/models/<provider_name>` | GET | 獲取特定提供商的模型配置 | `get_provider_models()` |
| `/api/ai/llm/chat` | POST | 創建聊天對話 | `create_chat_completion()` |

### AI 分析
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/ai/analysis/moving-avg-config` | GET | 獲取移動平均配置 | `get_moving_avg_config()` |
| `/api/ai/analysis/moving-avg-config` | POST | 創建移動平均配置 | `create_moving_avg_config()` |
| `/api/ai/analysis/moving-avg-config/<config_id>` | PUT | 更新移動平均配置 | `update_moving_avg_config()` |
| `/api/ai/analysis/moving-avg-config/<config_id>` | DELETE | 刪除移動平均配置 | `delete_moving_avg_config()` |
| `/api/ai/analysis/stock` | GET | 獲取股票分析 | `get_stock_analysis()` |
| `/api/ai/analysis/stock/latest/<ticker>` | GET | 獲取最新股票分析 | `get_latest_stock_analysis()` |
| `/api/ai/analysis/stock/pattern` | GET | 獲取股票模式分析 | `get_stock_analysis_by_pattern()` |
| `/api/ai/analysis/stock/<ticker>` | POST | 分析特定股票數據 | `analyze_stock_data()` |
| `/api/ai/analysis/stock/all` | POST | 分析所有股票 | `analyze_all_stocks()` |

### 聊天服務
**路徑前綴**: `/api/ai/chat`  
**代碼路徑**: `ai/api/chat_routes.py`

#### HTTP 接口
| 路由 | 方法 | 功能描述 | 對應函數 | 請求參數 |
|------|------|----------|----------|----------|
| `/api/ai/chat/test` | GET | 測試路由 | `test_route()` | - |
| `/api/ai/chat/conversation/create` | POST | 創建新的對話 | `create_conversation()` | `user_id`, `role_name`, `title` |
| `/api/ai/chat/conversation/<room_id>/message` | POST | 添加消息並獲取回應 | `add_message()` | `user_id`, `content`, `user_role`, `deep_think`, `web_search`, `provider`, `model_id` |
| `/api/ai/chat/conversation/<room_id>/stream` | POST | **串流式添加消息並獲取回應** | `stream_message()` | `user_id`, `content`, `user_role`, `deep_think`, `web_search`, `provider`, `model_id` |
| `/api/ai/chat/conversation/<room_id>/messages` | GET | 獲取對話的所有消息 | `get_messages()` | `user_id`, `limit` |
| `/api/ai/chat/conversation/<room_id>` | DELETE | 刪除對話 | `delete_conversation()` | `user_id` |
| `/api/ai/chat/conversations` | GET | 獲取用戶的所有聊天室列表 | `get_conversations()` | `user_id`, `page`, `page_size` |
| `/api/ai/chat/conversation/<room_id>/title` | PUT | 更新對話標題 | `update_conversation_title()` | `user_id`, `title` |
| `/api/ai/chat/conversations/search` | GET | 根據標題搜索聊天室 | `search_conversations()` | `user_id`, `query`, `page`, `page_size` |
| `/api/ai/chat/conversations/similar` | GET | 搜索相似對話 | `search_similar_conversations()` | `query`, `role`, `k` |
| `/api/ai/chat/conversation/<room_id>/details` | GET | 獲取對話詳細信息 | `get_conversation_details()` | - |

#### 詳細 API 說明

##### 測試路由
**GET** `/api/ai/chat/test`

**回應**:
```json
{
    "message": "Chat routes are working!",
    "status": "success"
}
```

##### 創建對話
**POST** `/api/ai/chat/conversation/create`

**請求體**:
```json
{
    "user_id": "用戶ID",
    "role_name": "角色名稱",
    "title": "對話標題"
}
```

**回應**:
```json
{
    "conversation_id": "對話室ID",
    "room_id": "對話室ID",
    "title": "對話標題",
    "created_at": "創建時間",
    "user_role": "用戶角色"
}
```

##### 發送消息
**POST** `/api/ai/chat/conversation/<room_id>/message`

**請求體**:
```json
{
    "user_id": "用戶ID",
    "content": "消息內容",
    "user_role": "用戶角色",
    "deep_think": false,
    "web_search": false,
    "provider": "模型提供商",
    "model_id": "模型ID"
}
```

**回應**:
```json
{
    "role": "assistant",
    "content": "回應內容",
    "model": "使用的模型",
    "usage": {
        "prompt_tokens": 100,
        "completion_tokens": 50,
        "total_tokens": 150
    },
    "deep_think": false,
    "web_search": false
}
```

##### 串流式發送消息
**POST** `/api/ai/chat/conversation/<room_id>/stream`

**請求體**:
```json
{
    "user_id": "用戶ID",
    "content": "消息內容",
    "user_role": "用戶角色",
    "deep_think": false,
    "web_search": false,
    "provider": "模型提供商",
    "model_id": "模型ID"
}
```

**回應格式** (Server-Sent Events):
```
data: {"token": "你", "room_id": "room_123"}

data: {"token": "好", "room_id": "room_123"}

data: {"token": "！", "room_id": "room_123"}

data: {"status": "complete", "room_id": "room_123"}
```

**前端使用示例**:
```javascript
const response = await fetch('/api/ai/chat/conversation/room_123/stream', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
    },
    body: JSON.stringify({
        user_id: 'user_456',
        content: '你好，請介紹一下你自己',
        user_role: 'default',
        deep_think: false,
        web_search: false,
        provider: 'claude'
    }),
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value, { stream: true });
    const lines = chunk.split('\n');
    
    for (const line of lines) {
        if (line.startsWith('data: ')) {
            const data = JSON.parse(line.slice(6));
            if (data.token) {
                console.log('收到 token:', data.token);
                // 更新 UI 顯示
            } else if (data.status === 'complete') {
                console.log('串流完成');
            }
        }
    }
}
```

##### 獲取對話列表
**GET** `/api/ai/chat/conversations?user_id=<user_id>&page=<page>&page_size=<page_size>`

**回應**:
```json
{
    "total": 100,
    "page": 1,
    "page_size": 10,
    "rooms": [
        {
            "room_id": "對話室ID",
            "title": "對話標題",
            "created_at": "創建時間",
            "user_role": "用戶角色",
            "message_count": 10,
            "total_tokens": 1500
        }
    ]
}
```

##### 搜索相似對話
**GET** `/api/ai/chat/conversations/similar?query=<query>&role=<role>&k=<k>`

**回應**:
```json
{
    "query": "搜索查詢",
    "results": [
        {
            "conversation_id": "對話ID",
            "role": "角色",
            "timestamp": "時間戳",
            "participants": {
                "ai": "AI角色",
                "user": "用戶角色"
            },
            "topics": ["主題1", "主題2"],
            "entities": ["實體1", "實體2"],
            "tags": ["標籤1", "標籤2"],
            "content": "對話內容摘要"
        }
    ]
}
```

### 分析服務
**路徑前綴**: `/api/analyze`  
**代碼路徑**: `ai/analysis_routes.py`

| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/analyze/analyze/stock/<ticker>` | POST | 分析單一股票的數據 | `analyze_stock()` |
| `/api/analyze/all` | POST | 分析所有股票數據 | `analyze_all_stocks()` |
| `/api/analyze/analysis/<ticker>` | GET | 獲取股票的技術分析結果 | `get_stock_analysis()` |
| `/api/analyze/results` | GET | 獲取分析結果 | `get_analysis_results()` |
| `/api/analyze/moving-avg-config` | GET | 列出移動平均配置 | `list_moving_avg_configs()` |
| `/api/analyze/moving-avg-config/<config_id>` | GET | 獲取移動平均配置 | `get_moving_avg_config()` |
| `/api/analyze/moving-avg-config/<config_id>` | PUT | 更新移動平均配置 | `update_moving_avg_config()` |

## 股票服務
**基礎路徑**: `/api/stock`  
**代碼路徑**: `ai/stk_routes.py`

### 股票基礎管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/stock/import-all` | POST | 導入所有類型股票 | `import_all_stocks()` |
| `/api/stock/import/<mode>` | POST | 導入特定類型股票 | `import_stocks()` |
| `/api/stock/update-status` | POST | 更新所有台灣股票狀態 | `update_stock_status()` |
| `/api/stock/list` | GET | 獲取股票列表 | `get_stocks()` |
| `/api/stock/<stock_id>` | GET | 獲取單個股票信息 | `get_stock()` |
| `/api/stock/search` | GET | 搜索股票 | `search_stocks()` |
| `/api/stock/<stock_id>` | PUT | 更新股票信息 | `update_stock()` |
| `/api/stock/<stock_id>` | DELETE | 刪除股票 | `delete_stock()` |
| `/api/stock/ticker/<ticker>` | GET | 根據股票代碼獲取信息 | `get_stock_by_ticker()` |
| `/api/stock/stk_no/<stk_no>` | GET | 根據證券代碼獲取信息 | `get_stock_by_stk_no()` |

### 股票價格管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/stock/price/download` | POST | 下載股票價格數據 | `download_stock_prices()` |
| `/api/stock/price/ticker/<ticker>` | GET | 根據股票代碼獲取價格 | `get_price_by_ticker()` |
| `/api/stock/price/stk_no/<stk_no>` | GET | 根據證券代碼獲取價格 | `get_price_by_stk_no()` |
| `/api/stock/price/industry/<industry>` | GET | 獲取行業股票價格 | `get_price_by_industry()` |
| `/api/stock/price/type/<type>` | GET | 獲取特定類型股票價格 | `get_price_by_type()` |
| `/api/stock/price/date/<date>` | GET | 獲取特定日期股票價格 | `get_price_by_date()` |

## 財務服務
**基礎路徑**: `/api/financial`  
**代碼路徑**: `ai/fin_routes.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/financial/reports` | 財務報表 | `get_financial_reports()` |
| `/api/financial/analysis` | 財務分析 | `analyze_financials()` |
| `/api/financial/metrics` | 財務指標 | `get_financial_metrics()` |

## 強化學習
**基礎路徑**: `/api/rl`  
**代碼路徑**: `routes/RL_config_routes.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/rl/config` | RL 配置管理 | `manage_rl_config()` |
| `/api/rl/models` | RL 模型管理 | `manage_rl_models()` |
| `/api/rl/environments` | RL 環境配置 | `configure_environments()` |

### RL 數據
**基礎路徑**: `/api/rl_data`  
**代碼路徑**: `finrl/dataRoutes.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/rl_data/collect` | 數據收集 | `collect_data()` |
| `/api/rl_data/process` | 數據處理 | `process_data()` |
| `/api/rl_data/export` | 數據導出 | `export_data()` |

### RL 訓練
**基礎路徑**: `/api/rl_training`  
**代碼路徑**: `ai/RL_training_route.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/rl_training/start` | 開始訓練 | `start_training()` |
| `/api/rl_training/stop` | 停止訓練 | `stop_training()` |
| `/api/rl_training/status` | 訓練狀態 | `get_training_status()` |
| `/api/rl_training/metrics` | 訓練指標 | `get_training_metrics()` |

## 業務服務
**基礎路徑**: `/api/sales`  
**代碼路徑**: `routes/so_routes.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/sales/orders` | 訂單管理 | `manage_orders()` |
| `/api/sales/customers` | 客戶管理 | `manage_customers()` |
| `/api/sales/reports` | 銷售報表 | `generate_sales_reports()` |

### 業務單位
**基礎路徑**: `/api/bu`  
**代碼路徑**: `routes/bu_routes.py`

| 路由 | 功能描述 | 對應函數 |
|------|----------|----------|
| `/api/bu/manage` | 業務單位管理 | `manage_business_units()` |
| `/api/bu/metrics` | 業務指標 | `get_bu_metrics()` |
| `/api/bu/reports` | 業務報表 | `generate_bu_reports()` |

## 地理服務
**基礎路徑**: `/api/map`  
**代碼路徑**: `map/map_blueprint.py`

### 區域管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/map/regions` | GET | 獲取所有區域定義 | `get_regions()` |
| `/api/map/regions` | POST | 創建新區域 | `create_region()` |
| `/api/map/regions/<region_id>` | GET | 獲取特定區域 | `get_region_by_id()` |
| `/api/map/regions/<region_id>` | PUT | 更新區域 | `update_region()` |
| `/api/map/regions/<region_id>` | DELETE | 刪除區域 | `delete_region()` |

### 地圖區域管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/map/map-regions` | GET | 獲取所有地圖區域 | `get_map_regions()` |
| `/api/map/map-regions` | POST | 創建新地圖區域 | `create_map_region()` |
| `/api/map/map-regions/<path_id>` | GET | 獲取特定地圖區域 | `handle_map_region()` |
| `/api/map/map-regions/<path_id>` | PUT | 更新地圖區域 | `handle_map_region()` |
| `/api/map/map-regions/<path_id>` | DELETE | 刪除地圖區域 | `handle_map_region()` |
| `/api/map/map-regions/batch` | PUT | 批量更新地圖區域 | `batch_update_map_regions()` |
| `/api/map/map-regions/<path_id>/reset` | PUT | 重置地圖區域 | `reset_map_region()` |
| `/api/map/map-regions/by-region/<region_id>` | GET | 獲取特定區域的所有地圖區域 | `get_map_regions_by_region()` |

### 國家管理
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/map/countries` | GET | 獲取所有國家 | `get_countries()` |
| `/api/map/countries` | POST | 創建新國家 | `create_country()` |
| `/api/map/countries/<country_id>` | GET | 獲取特定國家 | `get_country_by_id()` |
| `/api/map/countries/<country_id>` | PUT | 更新國家 | `update_country()` |
| `/api/map/countries/<country_id>` | DELETE | 刪除國家 | `delete_country()` |

## RAG 服務
**基礎路徑**: `/api/rag`  
**代碼路徑**: `rag/routes/`

### 知識庫管理
**路徑前綴**: `/api/rag/knowledge`  
**代碼路徑**: `rag/routes/knowledge_routes.py`

| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/rag/knowledge/add` | POST | 添加新文檔 | `add_document()` |
| `/api/rag/knowledge/process/<doc_id>` | POST | 手動處理文檔 | `process_document()` |
| `/api/rag/knowledge/search` | GET | 搜索文檔 | `search_documents()` |
| `/api/rag/knowledge/<doc_id>` | GET | 獲取文檔詳情 | `get_document()` |
| `/api/rag/knowledge/<doc_id>` | PUT | 更新文檔 | `update_document()` |
| `/api/rag/knowledge/<doc_id>` | DELETE | 刪除文檔 | `delete_document()` |
| `/api/rag/knowledge/<doc_id>/status` | GET | 獲取文檔處理狀態 | `get_document_status()` |

## 地理編碼服務
**基礎路徑**: `/api/geocoding`  
**代碼路徑**: `routes/geo_routes.py`

| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/geocoding/address-to-coords` | POST | 將地址轉換為經緯度座標 | `address_to_coords()` |

### 地址轉座標 API
**請求格式**:
```json
{
    "address": "完整地址字符串"
}
```

**回應格式**:
```json
{
    "success": true,
    "data": {
        "latitude": 緯度,
        "longitude": 經度,
        "display_name": "格式化地址",
        "used_address": "使用的地址",
        "original_address": "原始地址",
        "attributes": {
            "country": "國家",
            "country_code": "國家代碼",
            "state": "州/省",
            "city": "城市",
            "district": "區",
            "suburb": "郊區",
            "postcode": "郵編",
            "road": "街道"
        }
    }
}
```

## 任務管理
**基礎路徑**: `/api/task`  
**代碼路徑**: `routes/task_routes.py`

### HTTP 接口
| 路由 | 方法 | 功能描述 | 對應函數 |
|------|------|----------|----------|
| `/api/task/create` | POST | 創建新任務 | `create_task()` |
| `/api/task/<task_id>` | GET | 獲取任務狀態 | `get_task()` |
| `/api/task/list` | GET | 獲取任務列表 | `list_tasks()` |
| `/api/task/<task_id>` | DELETE | 刪除任務 | `delete_task()` |
| `/api/task/stop` | POST | 停止任務 | `stop_task()` |
| `/api/task/create_rl_training` | POST | 創建強化學習訓練任務 | `create_rl_training_task()` |

### WebSocket 事件
| 事件名稱 | 功能描述 | 對應函數 |
|----------|----------|----------|
| `subscribe_task` | 訂閱任務更新 | `handle_subscribe_task()` |
| `create_task` | 創建任務 | `handle_create_task()` |
| `stop_task` | 停止任務 | `handle_stop_task()` |

### 支持的任務類型
- `stock_analysis`: 股票分析任務
- `data_download`: 股票數據下載任務
- `rl_training`: 強化學習訓練任務