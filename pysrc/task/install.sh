#!/bin/bash

# Task 服務系統安裝腳本
# 用於快速設置環境和安裝依賴

set -e

echo "=== Task 服務系統安裝腳本 ==="
echo ""

# 檢查 Python 版本
echo "檢查 Python 版本..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✓ Python 版本符合要求: $python_version"
else
    echo "✗ Python 版本過低: $python_version (需要 3.8+)"
    exit 1
fi

# 檢查虛擬環境
echo ""
echo "檢查虛擬環境..."
if [ -z "$VIRTUAL_ENV" ]; then
    echo "警告: 未檢測到虛擬環境"
    echo "建議在虛擬環境中運行此腳本"
    read -p "是否繼續安裝? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "安裝已取消"
        exit 1
    fi
else
    echo "✓ 檢測到虛擬環境: $VIRTUAL_ENV"
fi

# 檢查 Redis
echo ""
echo "檢查 Redis 服務..."
if command -v redis-cli &> /dev/null; then
    if redis-cli ping &> /dev/null; then
        echo "✓ Redis 服務運行正常"
    else
        echo "✗ Redis 服務未運行"
        echo "請啟動 Redis 服務後重試"
        exit 1
    fi
else
    echo "✗ 未找到 Redis"
    echo "請先安裝 Redis:"
    echo "  Mac: brew install redis"
    echo "  Ubuntu: sudo apt-get install redis-server"
    echo "  CentOS: sudo yum install redis"
    exit 1
fi

# 安裝 Python 依賴
echo ""
echo "安裝 Python 依賴..."
if [ -f "config/requirements.txt" ]; then
    pip install -r config/requirements.txt
    echo "✓ Python 依賴安裝完成"
else
    echo "✗ 找不到 requirements.txt 文件"
    exit 1
fi

# 創建必要的目錄
echo ""
echo "創建必要的目錄..."
mkdir -p logs
mkdir -p tests
echo "✓ 目錄創建完成"

# 設置文件權限
echo ""
echo "設置文件權限..."
chmod +x start_task
chmod +x stop_task
chmod +x restart_task
chmod +x check_task
chmod +x help
echo "✓ 文件權限設置完成"

# 檢查配置文件
echo ""
echo "檢查配置文件..."
if [ ! -f "config/config.ini" ]; then
    if [ -f "config/config.ini.example" ]; then
        echo "創建配置文件..."
        cp config/config.ini.example config/config.ini
        echo "✓ 配置文件已創建 (從範例複製)"
        echo "請根據需要編輯 config/config.ini"
    else
        echo "✗ 找不到配置文件範例"
        exit 1
    fi
else
    echo "✓ 配置文件已存在"
fi

# 測試安裝
echo ""
echo "測試安裝..."
echo "檢查 Python 模組..."
python3 -c "
import celery
import redis
import flask
import requests
import aiohttp
print('✓ 所有依賴模組導入成功')
"

echo ""
echo "=== 安裝完成 ==="
echo ""
echo "下一步操作:"
echo "1. 編輯配置文件: vim config/config.ini"
echo "2. 啟動服務: ./start_task"
echo "3. 檢查狀態: ./check_task"
echo "4. 查看幫助: ./help"
echo ""
echo "監控界面:"
echo "- API 服務: http://localhost:5001"
echo "- Flower 監控: http://localhost:5555"
echo ""
echo "日誌文件位置: logs/"
echo "" 