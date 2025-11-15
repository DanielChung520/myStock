#!/bin/bash
# 重啟 Task 服務腳本 (支持 ini 配置文件)

# 獲取腳本所在目錄的父目錄（即 task 目錄）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TASK_DIR="$(dirname "$SCRIPT_DIR")"
PYSRC_DIR="$(dirname "$TASK_DIR")"

# 讀取配置文件
CONFIG_FILE="config/config.ini"

# 讀取 ini 配置文件的函數
read_ini() {
    local file="$1"
    local section="$2"
    local key="$3"
    
    if [ -f "$file" ]; then
        # 使用 awk 讀取 ini 文件
        awk -F '=' -v section="$section" -v key="$key" '
        BEGIN { in_section = 0 }
        /^\[/ { 
            if ($0 ~ "\\[" section "\\]") {
                in_section = 1
            } else {
                in_section = 0
            }
        }
        in_section && $1 ~ "^" key "[[:space:]]*=" {
            gsub(/^[^=]*=[[:space:]]*/, "")
            gsub(/[[:space:]]*$/, "")
            print $0
        }
        ' "$file"
    fi
}

# 讀取配置
echo "=== 讀取配置文件: $CONFIG_FILE ==="

# 服務端口配置
API_PORT=$(read_ini "$CONFIG_FILE" "service" "api_port")
FLOWER_PORT=$(read_ini "$CONFIG_FILE" "service" "flower_port")

# Redis 配置
REDIS_HOST=$(read_ini "$CONFIG_FILE" "redis" "host")
REDIS_PORT=$(read_ini "$CONFIG_FILE" "redis" "port")
REDIS_DB=$(read_ini "$CONFIG_FILE" "redis" "db")

# Celery 配置
CELERY_CONCURRENCY=$(read_ini "$CONFIG_FILE" "celery" "concurrency")
CELERY_QUEUE=$(read_ini "$CONFIG_FILE" "celery" "queue")
CELERY_HOSTNAME=$(read_ini "$CONFIG_FILE" "celery" "hostname")

# 日誌配置
LOG_LEVEL=$(read_ini "$CONFIG_FILE" "logging" "level")
API_LOG_FILE=$(read_ini "$CONFIG_FILE" "logging" "api_log_file")
WORKER_LOG_FILE=$(read_ini "$CONFIG_FILE" "logging" "worker_log_file")
BEAT_LOG_FILE=$(read_ini "$CONFIG_FILE" "logging" "beat_log_file")
FLOWER_LOG_FILE=$(read_ini "$CONFIG_FILE" "logging" "flower_log_file")

# 系統配置
PID_FILE=$(read_ini "$CONFIG_FILE" "system" "pid_file")
STARTUP_DELAY=$(read_ini "$CONFIG_FILE" "system" "startup_delay")
FINAL_DELAY=$(read_ini "$CONFIG_FILE" "system" "final_delay")

# 設置默認值（如果配置文件不存在或讀取失敗）
API_PORT=${API_PORT:-5001}
FLOWER_PORT=${FLOWER_PORT:-5555}
REDIS_HOST=${REDIS_HOST:-localhost}
REDIS_PORT=${REDIS_PORT:-6379}
REDIS_DB=${REDIS_DB:-0}
CELERY_CONCURRENCY=${CELERY_CONCURRENCY:-4}
CELERY_QUEUE=${CELERY_QUEUE:-default}
CELERY_HOSTNAME=${CELERY_HOSTNAME:-worker@%h}
LOG_LEVEL=${LOG_LEVEL:-info}
API_LOG_FILE=${API_LOG_FILE:-logs/api.log}
WORKER_LOG_FILE=${WORKER_LOG_FILE:-logs/worker.log}
BEAT_LOG_FILE=${BEAT_LOG_FILE:-logs/beat.log}
FLOWER_LOG_FILE=${FLOWER_LOG_FILE:-logs/flower.log}
PID_FILE=${PID_FILE:-task_pids.txt}
STARTUP_DELAY=${STARTUP_DELAY:-3}
FINAL_DELAY=${FINAL_DELAY:-5}

# 顯示配置信息
echo "=== Task 服務配置 ==="
echo "API 端口: $API_PORT"
echo "Flower 端口: $FLOWER_PORT"
echo "Redis: $REDIS_HOST:$REDIS_PORT/$REDIS_DB"
echo "Celery 並發數: $CELERY_CONCURRENCY"
echo "Celery 隊列: $CELERY_QUEUE"
echo "日誌級別: $LOG_LEVEL"
echo ""

echo "=== 重啟 Task 服務 ==="
echo ""

# 檢查虛擬環境
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "激活虛擬環境..."
    
    if [ -f "$PYSRC_DIR/venv/bin/activate" ]; then
        source "$PYSRC_DIR/venv/bin/activate"
        echo "✓ 已激活虛擬環境: $VIRTUAL_ENV"
    else
        echo "❌ 找不到虛擬環境，請先創建並激活"
        echo "預期路徑: $PYSRC_DIR/venv/bin/activate"
        exit 1
    fi
else
    echo "✓ 虛擬環境已激活: $VIRTUAL_ENV"
fi

echo ""

# 停止所有相關服務
echo "=== 停止現有服務 ==="
echo "正在停止相關進程..."

# 停止 API 服務
pkill -f "core.start_service" 2>/dev/null
echo "✓ 已停止 API 服務進程"

# 停止 Celery 進程
pkill -f "celery.*core.celery_app_simple" 2>/dev/null
echo "✓ 已停止 Celery 進程"

# 等待進程完全停止
sleep $STARTUP_DELAY

# 檢查是否還有殘留進程
remaining_processes=$(ps aux | grep -E "(core.start_service|celery.*core.celery_app_simple)" | grep -v grep | wc -l)
if [ $remaining_processes -gt 0 ]; then
    echo "⚠ 仍有 $remaining_processes 個殘留進程，強制終止..."
    pkill -9 -f "core.start_service" 2>/dev/null
    pkill -9 -f "celery.*core.celery_app_simple" 2>/dev/null
    sleep 2
fi

echo "✓ 所有服務已停止"
echo ""

# 檢查 Redis
echo "=== 檢查 Redis ==="
if ! redis-cli -h $REDIS_HOST -p $REDIS_PORT ping &> /dev/null; then
    echo "❌ Redis 未運行，嘗試啟動..."
    if command -v brew &> /dev/null; then
        brew services start redis
        sleep 2
    else
        echo "請手動啟動 Redis: sudo systemctl start redis"
        exit 1
    fi
fi

if redis-cli -h $REDIS_HOST -p $REDIS_PORT ping &> /dev/null; then
    echo "✓ Redis 連接正常 ($REDIS_HOST:$REDIS_PORT)"
else
    echo "❌ Redis 啟動失敗"
    exit 1
fi

echo ""

# 啟動服務
echo "=== 啟動服務 ==="

echo "腳本目錄: $SCRIPT_DIR"
echo "Task 目錄: $TASK_DIR"
echo "PySrc 目錄: $PYSRC_DIR"

# 創建logs目錄
echo "創建logs目錄..."
mkdir -p "$TASK_DIR/logs"
echo "✓ logs目錄已創建/確認存在"

# 啟動 API 服務
echo "啟動 API 服務..."
cd "$PYSRC_DIR" && nohup python -m task.core.start_service --mode api --port $API_PORT > "$TASK_DIR/$API_LOG_FILE" 2>&1 &
API_PID=$!
cd "$TASK_DIR"
sleep $STARTUP_DELAY

# 檢查 API 服務是否啟動成功
if curl -s http://localhost:$API_PORT/health > /dev/null; then
    echo "✓ API 服務啟動成功 (PID: $API_PID, 端口: $API_PORT)"
else
    echo "❌ API 服務啟動失敗"
    echo "檢查日誌: tail -f $API_LOG_FILE"
    exit 1
fi

# 啟動 Celery Worker
echo "啟動 Celery Worker..."
cd "$TASK_DIR" && PYTHONPATH="$PYSRC_DIR:$PYTHONPATH" nohup celery -A core.celery_app_simple worker --loglevel=$LOG_LEVEL --queues=$CELERY_QUEUE --concurrency=$CELERY_CONCURRENCY --hostname=$CELERY_HOSTNAME > "$TASK_DIR/$WORKER_LOG_FILE" 2>&1 &
WORKER_PID=$!
cd "$TASK_DIR"
sleep $STARTUP_DELAY

# 檢查 Worker 是否啟動成功
worker_processes=$(ps aux | grep -E "celery.*core.celery_app_simple.*worker" | grep -v grep | wc -l)
if [ $worker_processes -gt 0 ]; then
    echo "✓ Celery Worker 啟動成功 (進程數: $worker_processes, 隊列: $CELERY_QUEUE)"
else
    echo "❌ Celery Worker 啟動失敗"
    echo "檢查日誌: tail -f $WORKER_LOG_FILE"
fi

# 啟動 Celery Beat
echo "啟動 Celery Beat..."
cd "$TASK_DIR" && PYTHONPATH="$PYSRC_DIR:$PYTHONPATH" nohup celery -A core.celery_app_simple beat --loglevel=$LOG_LEVEL > "$TASK_DIR/$BEAT_LOG_FILE" 2>&1 &
BEAT_PID=$!
cd "$TASK_DIR"
sleep $STARTUP_DELAY

# 檢查 Beat 是否啟動成功
beat_processes=$(ps aux | grep -E "celery.*core.celery_app_simple.*beat" | grep -v grep | wc -l)
if [ $beat_processes -gt 0 ]; then
    echo "✓ Celery Beat 啟動成功 (進程數: $beat_processes)"
else
    echo "❌ Celery Beat 啟動失敗"
    echo "檢查日誌: tail -f $BEAT_LOG_FILE"
fi

# 啟動 Flower 監控
echo "啟動 Flower 監控..."
cd "$TASK_DIR" && PYTHONPATH="$PYSRC_DIR:$PYTHONPATH" nohup celery -A core.celery_app_simple flower --port=$FLOWER_PORT > "$TASK_DIR/$FLOWER_LOG_FILE" 2>&1 &
FLOWER_PID=$!
cd "$TASK_DIR"
sleep $STARTUP_DELAY

# 檢查 Flower 是否啟動成功
if curl -s http://localhost:$FLOWER_PORT > /dev/null; then
    echo "✓ Flower 監控啟動成功 (PID: $FLOWER_PID, 端口: $FLOWER_PORT)"
else
    echo "❌ Flower 監控啟動失敗"
    echo "檢查日誌: tail -f $FLOWER_LOG_FILE"
fi

echo ""

# 保存進程 ID 到文件
echo "API_PID=$API_PID" > $PID_FILE
echo "WORKER_PID=$WORKER_PID" >> $PID_FILE
echo "BEAT_PID=$BEAT_PID" >> $PID_FILE
echo "FLOWER_PID=$FLOWER_PID" >> $PID_FILE

echo "✓ 進程 ID 已保存到 $PID_FILE"

echo ""

# 等待服務完全啟動
echo "等待服務完全啟動..."
sleep $FINAL_DELAY

# 最終檢查
echo "=== 最終檢查 ==="
"$SCRIPT_DIR/check_task.sh"

echo ""
echo "=== 重啟完成 ==="
echo "服務地址:"
echo "  API 服務: http://localhost:$API_PORT"
echo "  Flower 監控: http://localhost:$FLOWER_PORT"
echo ""
echo "日誌文件:"
echo "  API 日誌: tail -f $API_LOG_FILE"
echo "  Worker 日誌: tail -f $WORKER_LOG_FILE"
echo "  Beat 日誌: tail -f $BEAT_LOG_FILE"
echo "  Flower 日誌: tail -f $FLOWER_LOG_FILE"
echo ""
echo "進程 ID: $PID_FILE"
echo ""
echo "配置文件: $CONFIG_FILE"
echo "如需修改配置，請編輯 $CONFIG_FILE 文件" 