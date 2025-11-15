#!/bin/bash
# 強制停止所有 Task 相關進程

echo "=== 強制停止 Task 服務 ==="

# 停止 API 服務
pkill -f "core.start_service"
echo "✓ 已停止 API 服務進程"

# 停止 Celery Worker/Beat/Flower
pkill -f "celery.*core.celery_app_simple"
echo "✓ 已停止 Celery 相關進程"

# 等待進程完全停止
sleep 2

# 檢查是否還有殘留進程
remaining=$(ps aux | grep -E "(core.start_service|celery.*core.celery_app_simple)" | grep -v grep | wc -l)
if [ $remaining -gt 0 ]; then
    echo "⚠ 仍有 $remaining 個殘留進程，強制終止..."
    pkill -9 -f "core.start_service"
    pkill -9 -f "celery.*core.celery_app_simple"
    sleep 1
fi

echo "✓ 所有 Task 服務已停止" 