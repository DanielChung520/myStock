# RL 系統設計文件（RL-SD）

## 一、RL 環境設置參數

### 1. 資料範圍設置
- **股票選擇**：（可選擇單支股票、產業、全部），默認單支，可輸入
- **時間範圍**：起始日、結束日
- **資料頻率**：日、時、15分、5分、1分、秒，默認：日
- **最少資料量**：
  - 日線：至少 2 年（500～1000 筆）
  - 分鐘線：至少 1 萬筆
  - 理想資料量：3～10 年

### 2. 技術指標設置
- **均線組**：
  - MA5、MA10、MA20、MA60
  - 可自訂天數
- **RSI**：
  - RSI14、RSI6
  - 可自訂天數
- **MACD**：
  - MACD(12,26,9)
  - 可自訂參數
- **量價指標**：
  - 成交量
  - 成交金額
  - 量比
  - 換手率
- **其他自定義指標**：
  - 可自訂參數
  - 可自訂計算方式

### 3. 初始資金設置
- **初始現金**：預設 100 萬
- **手續費率**：預設 0.1425%
- **滑點**：預設 0.1%
- **最小交易單位**：1000 股
- **最大持倉比例**：可設定（如 80%）

### 4. 動作空間設置
- **動作模式**：
  - 單純買/賣/持有（離散動作）
  - 分批買賣（連續動作，支援倉位比例）
  - 多資產資金分配（多維連續動作）
- **動作參數**：
  - 分批買賣：檔位數（如 5 檔）、比例範圍
  - 多資產：資金分配比例限制

### 5. 獎勵設置
- **獎勵模式**：
  - 資產增長（單純報酬）
  - 報酬減去手續費/滑點
  - 報酬加上風險調整（如夏普比率）
  - 懲罰過度交易
- **獎勵參數**：
  - 風險調整係數：預設 0.5
  - 交易懲罰係數：預設 0.001
  - 最大回撤懲罰：預設 0.1

### 6. 訓練參數
- **訓練回合數**：預設 1000
- **學習率**：預設 0.0003
- **折扣因子**：預設 0.99
- **批次大小**：預設 64
- **記憶體大小**：預設 100000
- **目標網路更新頻率**：預設 1000
- **探索率**：初始 1.0，衰減至 0.1

## 二、後台資料表與功能列表

### 1. 資料表設計

#### 1.1 股票歷史資料表（stock_price）
```sql
CREATE TABLE stock_price (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    open DECIMAL(10,2),
    high DECIMAL(10,2),
    low DECIMAL(10,2),
    close DECIMAL(10,2),
    volume BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(symbol, date)
);
```

#### 1.2 技術指標表（analysis）
```sql
CREATE TABLE analysis (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    ma_5 DECIMAL(10,2),
    ma_20 DECIMAL(10,2),
    rsi_14 DECIMAL(10,2),
    macd DECIMAL(10,2),
    volume BIGINT,
    -- 其他指標
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(symbol, date)
);
```

#### 1.3 持倉表（balance）
```sql
CREATE TABLE balance (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    train_log_id INTEGER NOT NULL,
    date DATE NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    quantity INTEGER,
    avg_cost DECIMAL(10,2),
    cash DECIMAL(15,2),
    total_asset DECIMAL(15,2),
    floating_pnl DECIMAL(15,2),
    realized_pnl DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 1.4 交易紀錄表（trade_record）
```sql
CREATE TABLE trade_record (
    id SERIAL PRIMARY KEY,
    train_log_id INTEGER NOT NULL,
    date DATE NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    action VARCHAR(10) NOT NULL,
    price DECIMAL(10,2),
    volume INTEGER,
    cash DECIMAL(15,2),
    position INTEGER,
    total_asset DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 1.5 訓練/回測紀錄表（rl_train_log）
```sql
CREATE TABLE rl_train_log (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    strategy_name VARCHAR(50),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    initial_cash DECIMAL(15,2),
    reward_type VARCHAR(20),
    action_type VARCHAR(20),
    status VARCHAR(20),
    model_path VARCHAR(255),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 1.6 績效指標表（performance_metric）
```sql
CREATE TABLE performance_metric (
    id SERIAL PRIMARY KEY,
    train_log_id INTEGER NOT NULL,
    total_return DECIMAL(10,4),
    max_drawdown DECIMAL(10,4),
    sharpe_ratio DECIMAL(10,4),
    sortino_ratio DECIMAL(10,4),
    win_rate DECIMAL(10,4),
    trade_count INTEGER,
    avg_trade_return DECIMAL(10,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. 功能列表

#### 2.1 資料處理功能
- **資料下載**：
  - 從 yfinance 下載股票資料
  - 支援多檔股票批次下載
  - 自動處理除權息
- **指標計算**：
  - 計算技術指標
  - 支援自定義指標
  - 批次計算與更新
- **資料清洗**：
  - 處理缺失值
  - 處理異常值
  - 資料標準化

#### 2.2 RL 環境功能
- **環境初始化**：
  - 載入歷史資料
  - 設定初始狀態
  - 初始化交易參數
- **狀態生成**：
  - 組合技術指標
  - 加入持倉資訊
  - 狀態標準化
- **動作執行**：
  - 執行買賣動作
  - 更新持倉狀態
  - 計算交易成本
- **獎勵計算**：
  - 計算即時獎勵
  - 考慮風險調整
  - 加入懲罰項

#### 2.3 訓練功能
- **Agent 初始化**：
  - 選擇 RL 演算法
  - 設定超參數
  - 初始化神經網路
- **訓練流程**：
  - 經驗收集
  - 策略更新
  - 模型評估
- **模型保存**：
  - 定期保存模型
  - 保存最佳模型
  - 記錄訓練日誌

#### 2.4 回測功能
- **回測初始化**：
  - 載入模型
  - 載入測試資料
  - 初始化回測參數
- **回測執行**：
  - 模擬交易
  - 記錄交易明細
  - 計算即時績效
- **績效計算**：
  - 計算報酬率
  - 計算風險指標
  - 生成績效報告

#### 2.5 查詢功能
- **交易紀錄查詢**：
  - 依時間範圍查詢
  - 依股票查詢
  - 依動作類型查詢
- **績效查詢**：
  - 查詢總體績效
  - 查詢期間績效
  - 查詢風險指標
- **持倉查詢**：
  - 查詢當前持倉
  - 查詢歷史持倉
  - 查詢成本資訊

#### 2.6 API 路由設計

##### 2.6.1 模型評估相關路由 (ModelEvaluation)
```
POST   /api/rl/model-evaluations          # 創建模型評估
GET    /api/rl/model-evaluations/{id}     # 獲取單個模型評估
GET    /api/rl/model-evaluations/task/{taskId}  # 獲取任務相關的所有評估
DELETE /api/rl/model-evaluations/{id}     # 刪除模型評估
```

##### 2.6.2 權益曲線相關路由 (EquityCurve)
```
POST   /api/rl/equity-curves              # 創建權益曲線
GET    /api/rl/equity-curves/{id}         # 獲取單個權益曲線
GET    /api/rl/equity-curves/task/{taskId}  # 獲取任務相關的所有權益曲線
DELETE /api/rl/equity-curves/{id}         # 刪除權益曲線
```

##### 2.6.3 交易歷史相關路由 (TradeHistory)
```
POST   /api/rl/trade-history              # 創建交易歷史
GET    /api/rl/trade-history/{id}         # 獲取單個交易歷史
GET    /api/rl/trade-history/task/{taskId}  # 獲取任務相關的所有交易歷史
DELETE /api/rl/trade-history/{id}         # 刪除交易歷史
```

##### 2.6.4 月度收益相關路由 (MonthlyReturn)
```
POST   /api/rl/monthly-returns            # 創建月度收益
GET    /api/rl/monthly-returns/{id}       # 獲取單個月度收益
GET    /api/rl/monthly-returns/task/{taskId}  # 獲取任務相關的所有月度收益
DELETE /api/rl/monthly-returns/{id}       # 刪除月度收益
```

##### 2.6.5 風險指標相關路由 (RiskMetrics)
```
POST   /api/rl/risk-metrics               # 創建風險指標
GET    /api/rl/risk-metrics/{id}          # 獲取單個風險指標
GET    /api/rl/risk-metrics/task/{taskId}   # 獲取任務相關的所有風險指標
DELETE /api/rl/risk-metrics/{id}          # 刪除風險指標
```

##### 2.6.6 績效圖表相關路由 (PerformanceChart)
```
POST   /api/rl/performance-charts         # 創建績效圖表
GET    /api/rl/performance-charts/{id}    # 獲取單個績效圖表
GET    /api/rl/performance-charts/task/{taskId}  # 獲取任務相關的所有績效圖表
DELETE /api/rl/performance-charts/{id}    # 刪除績效圖表
```

##### 2.6.7 模型比較相關路由 (ModelComparison)
```
POST   /api/rl/model-comparisons          # 創建模型比較
GET    /api/rl/model-comparisons/{id}     # 獲取單個模型比較
GET    /api/rl/model-comparisons/task/{taskId}  # 獲取任務相關的所有模型比較
DELETE /api/rl/model-comparisons/{id}     # 刪除模型比較
```

##### 2.6.8 投資組合相關路由 (Portfolio)
```
POST   /api/rl/portfolios                 # 創建投資組合
GET    /api/rl/portfolios/{id}            # 獲取投資組合
PUT    /api/rl/portfolios/{id}            # 更新投資組合
DELETE /api/rl/portfolios/{id}            # 刪除投資組合
```

##### 2.6.9 投資組合績效相關路由 (PortfolioPerformance)
```
POST   /api/rl/portfolio-performances     # 創建組合績效
GET    /api/rl/portfolio-performances/{id}  # 獲取單個組合績效
GET    /api/rl/portfolio-performances/portfolio/{portfolioId}  # 獲取組合相關的所有績效
DELETE /api/rl/portfolio-performances/{id}  # 刪除組合績效
```

##### 2.6.10 投資組合相關性路由 (PortfolioCorrelation)
```
POST   /api/rl/portfolio-correlations     # 創建組合相關性
GET    /api/rl/portfolio-correlations/{id}  # 獲取單個組合相關性
GET    /api/rl/portfolio-correlations/portfolio/{portfolioId}  # 獲取組合相關的所有相關性
DELETE /api/rl/portfolio-correlations/{id}  # 刪除組合相關性
```

##### 2.6.11 API 響應格式
所有 API 響應都遵循統一的格式：

成功響應：
```json
{
    "success": true,
    "data": {
        // 具體數據
    }
}
```

錯誤響應：
```json
{
    "success": false,
    "error": "錯誤信息描述"
}
```

##### 2.6.12 通用參數說明
- `id`: 整數類型，資源唯一標識符
- `taskId`: UUID 格式的字符串，任務唯一標識符
- `portfolioId`: UUID 格式的字符串，投資組合唯一標識符

##### 2.6.13 安全性考慮
- 所有路由都需要進行身份驗證
- 敏感操作需要進行權限驗證
- 輸入數據需要進行驗證和清理
- 建議使用 HTTPS 進行通信

## 三、前端結果回饋表

### 1. 訓練/回測結果表
| 欄位 | 說明 | 格式 |
|------|------|------|
| 訓練 ID | 識別碼 | 整數 |
| 策略名稱 | 用戶自訂名稱 | 字串 |
| 時間範圍 | 起始日～結束日 | 日期範圍 |
| 初始資金 | 設定的初始現金 | 數值 |
| 最終資產 | 回測結束時的總資產 | 數值 |
| 總報酬 | ((最終資產/初始資金)-1)×100% | 百分比 |
| 最大回撤 | 最大資產下跌幅度 | 百分比 |
| 夏普比率 | 風險調整後報酬 | 數值 |
| 交易次數 | 總交易筆數 | 整數 |
| 勝率 | 獲利交易比例 | 百分比 |
| 狀態 | 完成/失敗 | 字串 |

### 2. 交易明細表
| 欄位 | 說明 | 格式 |
|------|------|------|
| 日期 | 交易日期 | 日期 |
| 股票 | 股票代碼 | 字串 |
| 動作 | 買入/賣出/持有 | 字串 |
| 價格 | 成交價格 | 數值 |
| 數量 | 交易股數 | 整數 |
| 現金 | 交易後現金餘額 | 數值 |
| 持倉 | 交易後持有股數 | 整數 |
| 總資產 | 交易後總資產 | 數值 |

### 3. 績效圖表
- **資產曲線圖**：
  - X軸：時間
  - Y軸：資產金額
  - 支援縮放、平移
- **回撤圖**：
  - X軸：時間
  - Y軸：回撤百分比
  - 標示最大回撤
- **交易分布圖**：
  - X軸：時間
  - Y軸：價格
  - 標示買賣點
- **指標相關圖**：
  - 可選擇多個指標
  - 顯示與交易的關聯性

### 4. 策略分析表
- **特徵重要性**：
  - 各指標權重
  - 貢獻度排名
- **參數敏感度**：
  - 參數變化影響
  - 最佳參數建議
- **市場適應性**：
  - 不同行情表現
  - 穩健性分析

## 四、系統流程圖

```mermaid
graph TD
    A[前端設置] --> B[後台接收參數]
    B --> C[資料準備]
    C --> D[RL環境初始化]
    D --> E[訓練/回測]
    E --> F[結果儲存]
    F --> G[前端展示]
    
    subgraph 資料準備
    C --> C1[載入歷史資料]
    C --> C2[計算技術指標]
    C --> C3[資料清洗]
    end
    
    subgraph 訓練/回測
    E --> E1[經驗收集]
    E --> E2[策略更新]
    E --> E3[模型評估]
    end
```

## 五、注意事項

### 1. 資料一致性
- 確保各資料表之間的關聯正確
- 定期檢查資料完整性
- 建立資料驗證機制

### 2. 效能優化
- 大型資料集建立適當索引
- 考慮資料分區策略
- 優化查詢語句

### 3. 錯誤處理
- 完善的錯誤處理機制
- 詳細的日誌記錄
- 異常通知系統

### 4. 安全性
- 用戶資料加密
- 交易紀錄保護
- 存取權限控制

### 5. 擴充性
- 模組化設計
- 支援新指標加入
- 支援新演算法整合
