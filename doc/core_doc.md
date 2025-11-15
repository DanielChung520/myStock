# LangChain 核心模塊說明文檔

## 1. 聊天主題管理 (lc_chat_manager.py)

### 主要功能
- 管理多個聊天主題
- 處理對話流程控制
- 維護對話歷史記錄

### 核心類
- `ChatTopicManager`: 聊天主題管理器
  - 添加/切換聊天主題
  - 處理用戶消息
  - 管理對話歷史

### 主要方法
- `add_topic()`: 添加新的聊天主題
- `switch_topic()`: 切換當前聊天主題
- `process_message()`: 處理用戶消息
- `get_topic_history()`: 獲取主題對話歷史
- `clear_topic_history()`: 清除主題對話歷史

## 2. 鏈式管理 (lc_chain_manager.py)

### 主要功能
- 管理不同類型的LangChain處理鏈
- 支持LLM鏈、順序鏈和轉換鏈
- 提供鏈的創建、運行和組合功能

### 核心類
- `ChainManager`: 鏈式管理器
  - 維護鏈的字典和配置信息
  - 提供多種鏈的創建方法
  - 支持鏈的運行和組合

### 主要方法
- `create_llm_chain()`: 創建基本的LLM鏈
  - 參數：chain_id, prompt_template, input_variables
  - 返回：LLMChain實例
  - 功能：創建並配置基本的語言模型鏈

- `create_sequential_chain()`: 創建順序鏈
  - 參數：chain_id, chain_list, input_variables, output_variables
  - 返回：SequentialChain實例
  - 功能：將多個鏈按順序組合

- `create_transform_chain()`: 創建轉換鏈
  - 參數：chain_id, transform_func, input_variables, output_variables
  - 返回：TransformChain實例
  - 功能：創建自定義轉換函數的鏈

- `get_chain()`: 獲取特定鏈
  - 參數：chain_id
  - 返回：對應的鏈實例或None
  - 功能：根據ID獲取已創建的鏈

- `run_chain()`: 運行特定鏈
  - 參數：chain_id, inputs
  - 返回：鏈的運行結果
  - 功能：執行指定鏈並返回結果

- `combine_chains()`: 組合多個鏈
  - 參數：chain_id, chain_ids, input_variables, output_variables
  - 返回：SimpleSequentialChain實例
  - 功能：將多個現有鏈組合成新的順序鏈

### 內部狀態
- `chains`: 存儲所有創建的鏈的字典
- `chain_configs`: 存儲每個鏈的配置信息

## 3. 記憶管理 (lc_memory_manager.py)

### 主要功能
- 管理對話記憶
- 支持不同類型的記憶存儲
- 提供記憶的讀寫操作

### 核心類
- `MemoryManager`: 記憶管理器
  - 管理對話記憶
  - 處理記憶存儲
  - 提供記憶操作接口

### 主要方法
- `create_memory()`: 創建新的記憶存儲
- `add_memory()`: 添加記憶
- `get_memory()`: 獲取記憶
- `clear_memory()`: 清除記憶
- `search_memory()`: 搜索記憶

## 4. 上下文管理 (lc_context_manager.py)

### 主要功能
- 管理對話和文檔上下文
- 處理文檔向量化
- 提供上下文搜索功能

### 核心類
- `ContextManager`: 上下文管理器
  - 管理文檔和對話上下文
  - 處理向量存儲
  - 提供搜索功能

### 主要方法
- `create_document_context()`: 創建文檔上下文
- `create_conversation_context()`: 創建對話上下文
- `search_document_context()`: 搜索文檔上下文
- `update_context()`: 更新上下文
- `clear_context()`: 清除上下文

## 5. 文檔處理 (lc_document_processor.py)

### 主要功能
- 處理文檔載入和分割
- 支持多種文檔格式
- 管理向量存儲

### 核心類
- `DocumentProcessor`: 文檔處理器
  - 載入和處理文檔
  - 分割文檔
  - 管理向量存儲

### 主要方法
- `load_document()`: 載入文檔
- `load_directory()`: 載入目錄
- `split_documents()`: 分割文檔
- `create_vectorstore()`: 創建向量存儲
- `search_documents()`: 搜索文檔

## 6. 代理管理 (lc_agent_manager.py)

### 主要功能
- 管理代理和工具
- 支持自定義工具
- 處理代理的運行和記憶

### 核心類
- `AgentManager`: 代理管理器
  - 創建和管理代理
  - 註冊和管理工具
  - 處理代理運行

### 主要方法
- `create_tool()`: 創建工具
- `create_agent()`: 創建代理
- `run_agent()`: 運行代理
- `add_custom_tool()`: 添加自定義工具
- `get_available_tools()`: 獲取可用工具

## 7. 輸出解析 (lc_output_parser.py)

### 主要功能
- 提供多種輸出解析器
- 支持結構化輸出
- 處理不同格式的輸出

### 核心類
- `OutputParser`: 輸出解析器
  - 管理不同類型的解析器
  - 處理結構化輸出
  - 提供格式轉換

### 主要方法
- `create_pydantic_parser()`: 創建Pydantic解析器
- `create_list_parser()`: 創建列表解析器
- `create_structured_parser()`: 創建結構化解析器
- `parse_output()`: 解析輸出
- `get_format_instructions()`: 獲取格式說明

## 8. 緩存管理 (lc_cache_manager.py)

### 主要功能
- 管理不同類型的緩存
- 支持內存、SQLite和Redis緩存
- 提供緩存操作接口

### 核心類
- `CacheManager`: 緩存管理器
  - 管理不同類型的緩存
  - 處理緩存操作
  - 提供緩存接口

### 主要方法
- `create_memory_cache()`: 創建內存緩存
- `create_sqlite_cache()`: 創建SQLite緩存
- `create_redis_cache()`: 創建Redis緩存
- `set_value()`: 設置緩存值
- `get_value()`: 獲取緩存值
- `clear_cache()`: 清除緩存

## 9. 評估管理 (lc_evaluator.py)

### 主要功能
- 提供多種評估方法
- 支持響應和文檔評估
- 計算相似度和評估指標

### 核心類
- `Evaluator`: 評估器
  - 創建和管理評估器
  - 執行評估操作
  - 計算評估指標

### 主要方法
- `create_evaluator()`: 創建評估器
- `evaluate_response()`: 評估響應
- `evaluate_qa()`: 評估問答
- `evaluate_documents()`: 評估文檔
- `calculate_similarity()`: 計算相似度
- `evaluate_retrieval()`: 評估檢索效果

## 使用建議

1. 模塊組合
   - 根據需求選擇合適的模塊組合
   - 注意模塊間的依賴關係
   - 合理使用緩存和記憶管理

2. 性能優化
   - 使用適當的緩存策略
   - 優化文檔處理和向量化
   - 合理設置評估指標

3. 擴展性
   - 支持自定義工具和解析器
   - 可以擴展新的評估方法
   - 靈活配置緩存和存儲方式
