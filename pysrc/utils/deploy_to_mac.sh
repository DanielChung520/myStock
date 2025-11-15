#!/bin/bash
# Mac環境部署腳本

set -e

echo "🚀 開始部署MyStock任務管理服務到Mac環境..."

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 檢查是否為root用戶
if [ "$EUID" -eq 0 ]; then
    echo -e "${RED}❌ 請不要使用root用戶運行此腳本${NC}"
    exit 1
fi

# 函數：打印帶顏色的消息
print_status() {
    echo -e "${BLUE}📋 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 1. 檢測Mac環境
print_status "檢測Mac環境..."
if [[ "$OSTYPE" != "darwin"* ]]; then
    print_error "此腳本僅適用於Mac環境"
    exit 1
fi

print_success "檢測到Mac環境: $(sw_vers -productName) $(sw_vers -productVersion)"

# 2. 檢查Homebrew
print_status "檢查Homebrew..."
if ! command -v brew &> /dev/null; then
    print_error "未安裝Homebrew，請先安裝Homebrew："
    echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    exit 1
fi
print_success "Homebrew已安裝"

# 3. 更新Homebrew
print_status "更新Homebrew..."
brew update
print_success "Homebrew更新完成"

# 4. 安裝基礎依賴
print_status "安裝基礎依賴..."
brew install python@3.11 redis curl wget git vim htop

# 檢查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_success "Python版本: $PYTHON_VERSION"

# 5. 配置Redis
print_status "配置Redis服務..."
brew services start redis

# 檢查Redis狀態
if redis-cli ping > /dev/null 2>&1; then
    print_success "Redis服務啟動成功"
else
    print_error "Redis服務啟動失敗"
    exit 1
fi

# 6. 創建項目目錄
print_status "創建項目目錄..."
PROJECT_DIR="$HOME/mystock"
# 如果目錄已存在，先備份
if [ -d "$PROJECT_DIR" ]; then
    BACKUP_DIR="${PROJECT_DIR}_backup_$(date +%Y%m%d_%H%M%S)"
    print_warning "部署目錄已存在，備份到: $BACKUP_DIR"
    mv "$PROJECT_DIR" "$BACKUP_DIR"
fi
mkdir -p "$PROJECT_DIR"

# 7. 複製項目文件
print_status "複製項目文件..."
# 檢測當前腳本位置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CURRENT_DIR="$(pwd)"

echo "當前目錄: $CURRENT_DIR"
echo "腳本目錄: $SCRIPT_DIR"

# 判斷運行位置並複製pysrc內容
if [ -f "pysrc/app.py" ]; then
    # 在項目根目錄運行（myStock目錄）
    print_status "從項目根目錄複製pysrc內容..."
    cp -r pysrc/* "$PROJECT_DIR/"
    print_success "從 pysrc/ 複製文件到 $PROJECT_DIR"
elif [ -f "app.py" ] && [ -d "task" ]; then
    # 在pysrc目錄運行
    print_status "從pysrc目錄複製當前內容..."
    cp -r . "$PROJECT_DIR/"
    print_success "從當前pysrc目錄複製文件到 $PROJECT_DIR"
else
    print_error "找不到正確的項目結構"
    print_error "期望的結構："
    print_error "  方案1: 在項目根目錄運行，包含 pysrc/app.py"
    print_error "  方案2: 在pysrc目錄運行，包含 app.py 和 task/"
    print_error ""
    print_error "當前目錄內容:"
    ls -la
    exit 1
fi

cd "$PROJECT_DIR"

# 8. 創建虛擬環境
print_status "創建Python虛擬環境..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
print_success "虛擬環境創建完成"

# 9. 安裝Python依賴
print_status "安裝Python依賴..."

# 安裝主項目依賴
if [ -f "requirements.txt" ]; then
    print_status "安裝主項目依賴..."
    pip install -r requirements.txt
    print_success "主項目依賴安裝完成"
fi

# 安裝任務服務依賴
if [ -d "task" ] && [ -f "task/requirements.txt" ]; then
    print_status "安裝任務服務依賴..."
    pip install -r task/requirements.txt
    print_success "任務服務依賴安裝完成"
fi

# 確保Celery相關依賴已安裝
print_status "檢查Celery依賴..."
pip install celery>=5.3.0 redis>=4.5.0 flower>=2.0.0
print_success "Celery依賴安裝完成"

print_success "所有Python依賴安裝完成"

# 10. 創建必要目錄
print_status "創建必要目錄..."
mkdir -p logs data temp backup
print_success "目錄創建完成"

# 11. 創建環境變量文件
print_status "創建環境變量配置..."
cat > .env << EOF
# Flask應用配置
FLASK_ENV=production
FLASK_PORT=5000

# 任務服務配置
TASK_SERVICE_PORT=5001
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# 數據庫配置
DATABASE_URL=sqlite:///data/app.db

# 日誌配置
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
EOF
print_success "環境變量配置完成"

# 12. 創建啟動腳本
print_status "創建啟動腳本..."

# 主應用啟動腳本
cat > start_app.sh << 'EOF'
#!/bin/bash
cd "$HOME/mystock"
source venv/bin/activate
python app.py
EOF

# 任務Worker啟動腳本
cat > start_worker.sh << 'EOF'
#!/bin/bash
cd "$HOME/mystock"
source venv/bin/activate
python task/core/start_service.py --mode worker
EOF

# 任務Beat啟動腳本
cat > start_beat.sh << 'EOF'
#!/bin/bash
cd "$HOME/mystock"
source venv/bin/activate
python task/core/start_service.py --mode beat
EOF

# 任務API啟動腳本
cat > start_api.sh << 'EOF'
#!/bin/bash
cd "$HOME/mystock"
source venv/bin/activate
python task/core/start_service.py --mode api --port 5001
EOF

# Flower監控啟動腳本
cat > start_flower.sh << 'EOF'
#!/bin/bash
cd "$HOME/mystock"
source venv/bin/activate
python -m celery -A task.celery_app flower --port=5555
EOF

# 服務管理腳本
cat > service_manager.sh << 'EOF'
#!/bin/bash
# Mac服務管理腳本

PROJECT_DIR="$HOME/mystock"

case "$1" in
    start)
        echo "🚀 啟動所有服務..."
        cd "$PROJECT_DIR"
        
        # 啟動Redis（如果未運行）
        brew services start redis
        
        # 啟動各個服務（在後台運行）
        ./start_app.sh > logs/app.log 2>&1 &
        echo $! > logs/app.pid
        
        ./start_worker.sh > logs/worker.log 2>&1 &
        echo $! > logs/worker.pid
        
        ./start_beat.sh > logs/beat.log 2>&1 &
        echo $! > logs/beat.pid
        
        ./start_api.sh > logs/api.log 2>&1 &
        echo $! > logs/api.pid
        
        ./start_flower.sh > logs/flower.log 2>&1 &
        echo $! > logs/flower.pid
        
        echo "所有服務已啟動"
        ;;
    stop)
        echo "🛑 停止所有服務..."
        cd "$PROJECT_DIR"
        
        # 停止各個服務
        if [ -f logs/app.pid ]; then
            kill $(cat logs/app.pid) 2>/dev/null || true
            rm logs/app.pid
        fi
        
        if [ -f logs/worker.pid ]; then
            kill $(cat logs/worker.pid) 2>/dev/null || true
            rm logs/worker.pid
        fi
        
        if [ -f logs/beat.pid ]; then
            kill $(cat logs/beat.pid) 2>/dev/null || true
            rm logs/beat.pid
        fi
        
        if [ -f logs/api.pid ]; then
            kill $(cat logs/api.pid) 2>/dev/null || true
            rm logs/api.pid
        fi
        
        if [ -f logs/flower.pid ]; then
            kill $(cat logs/flower.pid) 2>/dev/null || true
            rm logs/flower.pid
        fi
        
        echo "所有服務已停止"
        ;;
    restart)
        echo "🔄 重啟所有服務..."
        $0 stop
        sleep 2
        $0 start
        ;;
    status)
        echo "📊 服務狀態："
        cd "$PROJECT_DIR"
        
        services=("app" "worker" "beat" "api" "flower")
        for service in "${services[@]}"; do
            if [ -f "logs/${service}.pid" ]; then
                PID=$(cat logs/${service}.pid)
                if ps -p $PID > /dev/null 2>&1; then
                    echo "  ✅ $service: 運行中 (PID: $PID)"
                else
                    echo "  ❌ $service: 未運行"
                fi
            else
                echo "  ❌ $service: 未運行"
            fi
        done
        
        # 檢查Redis
        if redis-cli ping > /dev/null 2>&1; then
            echo "  ✅ Redis: 運行中"
        else
            echo "  ❌ Redis: 未運行"
        fi
        ;;
    logs)
        echo "📝 查看日誌..."
        cd "$PROJECT_DIR"
        tail -f logs/app.log
        ;;
    *)
        echo "用法: $0 {start|stop|restart|status|logs}"
        exit 1
        ;;
esac
EOF

# 設置執行權限
chmod +x start_app.sh start_worker.sh start_beat.sh start_api.sh start_flower.sh service_manager.sh
print_success "啟動腳本創建完成"

# 13. 創建自動啟動配置（可選）
print_status "配置自動啟動..."
cat > ~/Library/LaunchAgents/com.mystock.app.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.mystock.app</string>
    <key>ProgramArguments</key>
    <array>
        <string>$PROJECT_DIR/service_manager.sh</string>
        <string>start</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>WorkingDirectory</key>
    <string>$PROJECT_DIR</string>
</dict>
</plist>
EOF

print_success "自動啟動配置完成（可選）"

# 14. 檢查服務狀態
print_status "檢查服務狀態..."
sleep 3

echo ""
echo "🔍 服務狀態檢查："
echo "=================="

# 檢查Redis
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Redis: 運行中${NC}"
else
    echo -e "${RED}❌ Redis: 未運行${NC}"
fi

echo ""
echo "🌐 服務訪問地址："
echo "=================="
echo -e "${BLUE}主Flask應用:${NC} http://localhost:5000"
echo -e "${BLUE}任務API服務:${NC} http://localhost:5001"
echo -e "${BLUE}Flower監控:${NC} http://localhost:5555"

echo ""
echo "📋 管理命令："
echo "=================="
echo -e "${YELLOW}啟動所有服務:${NC} $PROJECT_DIR/service_manager.sh start"
echo -e "${YELLOW}停止所有服務:${NC} $PROJECT_DIR/service_manager.sh stop"
echo -e "${YELLOW}重啟所有服務:${NC} $PROJECT_DIR/service_manager.sh restart"
echo -e "${YELLOW}查看服務狀態:${NC} $PROJECT_DIR/service_manager.sh status"
echo -e "${YELLOW}查看日誌:${NC} $PROJECT_DIR/service_manager.sh logs"

echo ""
echo "🚀 手動啟動服務："
echo "=================="
echo "cd $PROJECT_DIR"
echo "source venv/bin/activate"
echo "./start_app.sh &      # 啟動主應用"
echo "./start_worker.sh &   # 啟動Worker"
echo "./start_api.sh &      # 啟動API服務"
echo "./start_flower.sh &   # 啟動Flower監控"

echo ""
print_success "🎉 Mac環境部署完成！"
echo ""
echo "📚 更多信息請查看："
echo "- 部署文檔: $PROJECT_DIR/task/vm_deployment.md"
echo "- 使用指南: $PROJECT_DIR/task/README.md"
echo "- 虛擬環境說明: $PROJECT_DIR/VM_VENV_EXPLANATION.md" 