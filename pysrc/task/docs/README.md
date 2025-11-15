# Task 服務系統

## 概述

Task 服務系統是一個基於 Celery 的異步任務處理系統，專門用於處理 AI 聊天記錄的保存和向量化。系統採用模組化設計，支持配置化管理，提供簡潔的命令行接口。

## 目錄結構

```
pysrc/task/
├── restart_task          # 重啟服務指令檔
├── stop_task             # 停止服務指令檔
├── start_task            # 啟動服務指令檔
├── check_task            # 檢查狀態指令檔
├── help                  # 幫助指令檔
├── config/               # 配置文件目錄
│   ├── config.ini        # 主配置文件
│   └── requirements.txt  # Python 依賴
├── core/                 # 核心程式目錄
│   ├── api_server.py     # API 服務器
│   ├── task_manager.py   # 任務管理器
│   ├── celery_app_simple.py  # Celery 應用
│   └── start_service.py  # 服務啟動器
├── docs/                 # 說明文件目錄
│   ├── README.md         # 主要說明
│   └── README_CONFIG.md  # 配置說明
├── logs/                 # 日誌文件目錄
├── scripts/              # Shell 腳本目錄
│   ├── restart_with_config.sh  # 重啟腳本
│   ├── stop_task.sh      # 停止腳本
│   └── check_task.sh     # 檢查腳本
├── tasks/                # Celery 任務目錄
│   ├── ai_tasks.py       # AI 相關任務
│   └── generic_tasks.py  # 通用任務
└── tests/                # 測試文件目錄
```

## 快速開始

### 1. 環境準備

確保已安裝並激活 Python 虛擬環境：

```bash
cd pysrc/task
source ../venv/bin/activate
```

### 2. 安裝依賴

```bash
pip install -r config/requirements.txt
```

### 3. 配置服務

編輯配置文件：

```bash
vim config/config.ini
```

主要配置項：
- `api_port`: API 服務端口 (預設: 5001)
- `flower_port`: Flower 監控端口 (預設: 5555)
- `celery_concurrency`: Worker 並發數 (預設: 4)
- `log_level`: 日誌級別 (預設: info)

### 4. 啟動服務

```bash
./start_task
```

### 5. 檢查狀態

```bash
./check_task
```

## 常用指令

### 服務管理

```bash
./start_task      # 啟動服務
./stop_task       # 停止服務
./restart_task    # 重啟服務
./check_task      # 檢查狀態
./help            # 顯示幫助
```

### 日誌查看

```bash
# 查看 API 服務日誌
tail -f logs/api.log

# 查看 Worker 日誌
tail -f logs/worker.log

# 查看 Beat 調度器日誌
tail -f logs/beat.log

# 查看 Flower 監控日誌
tail -f logs/flower.log
```

### 監控界面

- **API 服務**: http://localhost:5001
- **Flower 監控**: http://localhost:5555

## 系統架構

### 核心組件

1. **API 服務器** (`core/api_server.py`)
   - 提供 RESTful API 接口
   - 處理任務提交和查詢請求

2. **任務管理器** (`core/task_manager.py`)
   - 管理任務的提交和執行
   - 提供任務狀態查詢功能

3. **Celery 應用** (`core/celery_app_simple.py`)
   - 配置 Celery 工作流程
   - 定義任務隊列和路由

4. **服務啟動器** (`core/start_service.py`)
   - 統一服務啟動入口
   - 支持不同啟動模式

### 任務類型

1. **AI 任務** (`tasks/ai_tasks.py`)
   - 聊天記錄保存
   - 消息向量化處理
   - 歷史記錄查詢

2. **通用任務** (`tasks/generic_tasks.py`)
   - 系統維護任務
   - 數據清理任務
   - 健康檢查任務

## 配置說明

### 配置文件格式

```ini
[service]
api_port = 5001
flower_port = 5555

[redis]
host = localhost
port = 6379
db = 0

[celery]
concurrency = 4
queue = default
hostname = worker@%h

[logging]
level = info
api_log_file = api.log
worker_log_file = worker.log
beat_log_file = beat.log
flower_log_file = flower.log

[system]
pid_file = task_pids.txt
startup_delay = 3
final_delay = 5
```

### 環境變量

系統支持通過環境變量覆蓋配置：

```bash
export API_PORT=8080
export CELERY_CONCURRENCY=8
./restart_task
```

## 故障排除

### 常見問題

1. **服務啟動失敗**
   ```bash
   # 檢查 Redis 連接
   redis-cli ping
   
   # 檢查虛擬環境
   echo $VIRTUAL_ENV
   
   # 查看詳細日誌
   tail -f logs/api.log
   ```

2. **任務執行失敗**
   ```bash
   # 檢查 Worker 狀態
   ./check_task
   
   # 查看 Worker 日誌
   tail -f logs/worker.log
   ```

3. **配置問題**
   ```bash
   # 檢查配置文件
   cat config/config.ini
   
   # 重新載入配置
   ./restart_task
   ```

### 日誌分析

- **ERROR**: 嚴重錯誤，需要立即處理
- **WARNING**: 警告信息，可能影響功能
- **INFO**: 一般信息，用於監控
- **DEBUG**: 調試信息，開發時使用

## 開發指南

### 添加新任務

1. 在 `tasks/` 目錄下創建新文件
2. 定義任務函數
3. 在 `core/celery_app_simple.py` 中註冊任務
4. 重啟服務

### 修改配置

1. 編輯 `config/config.ini`
2. 或修改 `scripts/restart_with_config.sh` 開頭變量
3. 重啟服務

### 擴展功能

- 添加新的 API 端點到 `core/api_server.py`
- 擴展任務管理器功能到 `core/task_manager.py`
- 增加新的任務類型到 `tasks/` 目錄

## 版本信息

- **當前版本**: 1.0.0
- **Python 版本**: 3.8+
- **Celery 版本**: 5.0+
- **Redis 版本**: 6.0+

## 聯繫方式

如有問題或建議，請查看 `docs/README_CONFIG.md` 獲取詳細配置說明。 