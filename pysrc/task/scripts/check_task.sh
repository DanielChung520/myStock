#!/bin/bash
# 檢查 Task 服務狀態腳本

API_PORT=5001
FLOWER_PORT=5555
REDIS_PORT=6379

echo "=== 檢查 Task 服務狀態 ==="
echo ""

# 檢查虛擬環境
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "❌ 虛擬環境未激活"
    if [ -f "../venv/bin/activate" ]; then
        source ../venv/bin/activate
        echo "✓ 已自動激活虛擬環境: $VIRTUAL_ENV"
    else
        echo "❌ 找不到虛擬環境，請先創建並激活"
        exit 1
    fi
else
    echo "✓ 虛擬環境已激活: $VIRTUAL_ENV"
fi

echo ""

# 檢查 Redis
echo "=== 檢查 Redis ==="
if redis-cli ping &> /dev/null; then
    echo "✓ Redis 連接正常 (端口: $REDIS_PORT)"
else
    echo "❌ Redis 未運行或無法連接"
    echo "  請執行: brew services start redis (Mac) 或 sudo systemctl start redis (Linux)"
    exit 1
fi

echo ""

# 檢查 API 服務
echo "=== 檢查 API 服務 ==="
if curl -s http://localhost:$API_PORT/health > /dev/null; then
    echo "✓ API 服務正常 (端口: $API_PORT)"
    # 獲取 API 響應詳情
    api_response=$(curl -s http://localhost:$API_PORT/health)
    echo "  API 響應: $api_response"
else
    echo "❌ API 服務無響應 (端口: $API_PORT)"
    API_STATUS="DOWN"
fi

echo ""

# 檢查 Flower 監控
echo "=== 檢查 Flower 監控 ==="
if curl -s http://localhost:$FLOWER_PORT > /dev/null; then
    echo "✓ Flower 監控正常 (端口: $FLOWER_PORT)"
    echo "  監控地址: http://localhost:$FLOWER_PORT"
else
    echo "❌ Flower 監控無響應 (端口: $FLOWER_PORT)"
    FLOWER_STATUS="DOWN"
fi

echo ""

# 檢查 Celery Worker
echo "=== 檢查 Celery Worker ==="
worker_processes=$(ps aux | grep -E "celery.*core.celery_app_simple.*worker" | grep -v grep | wc -l)
if [ $worker_processes -gt 0 ]; then
    echo "✓ Celery Worker 運行中 (進程數: $worker_processes)"
    # 顯示 Worker 進程詳情
    ps aux | grep -E "celery.*core.celery_app_simple.*worker" | grep -v grep | while read line; do
        echo "  $line"
    done
else
    echo "❌ Celery Worker 未運行"
    WORKER_STATUS="DOWN"
fi

echo ""

# 檢查 Celery Beat
echo "=== 檢查 Celery Beat ==="
beat_processes=$(ps aux | grep -E "celery.*core.celery_app_simple.*beat" | grep -v grep | wc -l)
if [ $beat_processes -gt 0 ]; then
    echo "✓ Celery Beat 運行中 (進程數: $beat_processes)"
    # 顯示 Beat 進程詳情
    ps aux | grep -E "celery.*core.celery_app_simple.*beat" | grep -v grep | while read line; do
        echo "  $line"
    done
else
    echo "❌ Celery Beat 未運行"
    BEAT_STATUS="DOWN"
fi

echo ""

# 檢查任務處理能力
echo "=== 檢查任務處理能力 ==="
if [ "$API_STATUS" != "DOWN" ]; then
    # 測試提交一個簡單任務
    test_response=$(curl -s -X POST http://localhost:$API_PORT/api/tasks/submit \
        -H "Content-Type: application/json" \
        -d '{"task_type": "test", "task_data": {"test": "check"}}')
    
    if echo "$test_response" | grep -q "success"; then
        echo "✓ 任務提交測試成功"
        echo "  測試響應: $test_response"
    else
        echo "❌ 任務提交測試失敗"
        echo "  錯誤響應: $test_response"
    fi
    
    # 檢查隊列狀態
    queue_status=$(curl -s http://localhost:$API_PORT/api/queues/status)
    echo "  隊列狀態: $queue_status"
else
    echo "❌ 無法測試任務處理（API 服務未運行）"
fi

echo ""

# 檢查進程總覽
echo "=== 進程總覽 ==="
echo "相關進程列表:"
ps aux | grep -E "(core.start_service|celery.*core.celery_app_simple)" | grep -v grep | while read line; do
    echo "  $line"
done

echo ""

# 總結
echo "=== 服務狀態總結 ==="
if [ "$API_STATUS" = "DOWN" ] || [ "$FLOWER_STATUS" = "DOWN" ] || [ "$WORKER_STATUS" = "DOWN" ] || [ "$BEAT_STATUS" = "DOWN" ]; then
    echo "❌ 部分服務異常，建議執行重啟:"
    echo "  ./restart_task.sh"
    exit 1
else
    echo "✓ 所有服務運行正常"
    echo "  API 服務: http://localhost:$API_PORT"
    echo "  Flower 監控: http://localhost:$FLOWER_PORT"
    echo "  Worker 進程: $worker_processes 個"
    echo "  Beat 進程: $beat_processes 個"
fi

echo ""
echo "=== 檢查完成 ===" 