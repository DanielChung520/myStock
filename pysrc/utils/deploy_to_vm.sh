#!/bin/bash
# 虛擬機部署腳本 - 簡化版

set -e

echo "🚀 開始部署MyStock任務管理服務到虛擬機..."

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

# 1. 檢測系統類型並更新
print_status "檢測系統類型..."
if command -v apt &> /dev/null; then
    # Ubuntu/Debian系統
    print_status "檢測到Ubuntu/Debian系統，使用apt..."
    print_status "更新系統..."
    sudo apt update && sudo apt upgrade -y
    print_success "系統更新完成"
    
    print_status "安裝基礎依賴..."
    sudo apt install -y python3 python3-pip python3-venv redis-server curl wget git vim htop ufw
    print_success "基礎依賴安裝完成"
    
elif command -v yum &> /dev/null; then
    # CentOS/RHEL系統
    print_status "檢測到CentOS/RHEL系統，使用yum..."
    print_status "更新系統..."
    sudo yum update -y
    print_success "系統更新完成"
    
    print_status "安裝基礎依賴..."
    sudo yum install -y python3 python3-pip redis curl wget git vim htop firewalld
    print_success "基礎依賴安裝完成"
    
elif command -v dnf &> /dev/null; then
    # Fedora系統
    print_status "檢測到Fedora系統，使用dnf..."
    print_status "更新系統..."
    sudo dnf update -y
    print_success "系統更新完成"
    
    print_status "安裝基礎依賴..."
    sudo dnf install -y python3 python3-pip redis curl wget git vim htop firewalld
    print_success "基礎依賴安裝完成"
    
else
    print_error "不支持的系統類型，請手動安裝以下依賴："
    echo "- python3"
    echo "- python3-pip" 
    echo "- python3-venv"
    echo "- redis-server"
    echo "- curl"
    echo "- wget"
    echo "- git"
    echo "- vim"
    echo "- htop"
    echo "- ufw (Ubuntu) 或 firewalld (CentOS)"
    exit 1
fi

# 2. 配置Redis
print_status "配置Redis服務..."

# 檢測Redis服務名稱
if systemctl list-unit-files | grep -q redis-server; then
    REDIS_SERVICE="redis-server"
elif systemctl list-unit-files | grep -q redis; then
    REDIS_SERVICE="redis"
else
    print_error "未找到Redis服務，請手動安裝Redis"
    exit 1
fi

sudo systemctl start $REDIS_SERVICE
sudo systemctl enable $REDIS_SERVICE

# 檢查Redis狀態
if redis-cli ping > /dev/null 2>&1; then
    print_success "Redis服務啟動成功"
else
    print_error "Redis服務啟動失敗"
    exit 1
fi

# 4. 創建項目目錄
print_status "創建項目目錄..."
sudo mkdir -p /opt/mystock
sudo chown $USER:$USER /opt/mystock

# 5. 複製項目文件到虛擬機
print_status "複製項目文件..."
# 注意：這裡假設腳本在項目根目錄運行
# 如果腳本在pysrc目錄，需要調整路徑
if [ -f "app.py" ]; then
    # 腳本在pysrc目錄
    cp -r . /opt/mystock/
else
    # 腳本在項目根目錄
    cp -r pysrc/* /opt/mystock/
fi

cd /opt/mystock

# 6. 創建虛擬環境
print_status "創建Python虛擬環境..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
print_success "虛擬環境創建完成"

# 7. 安裝Python依賴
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

# 8. 創建必要目錄
print_status "創建必要目錄..."
mkdir -p logs data temp backup
print_success "目錄創建完成"

# 9. 配置防火牆
print_status "配置防火牆..."

# 檢測防火牆類型
if command -v ufw &> /dev/null; then
    # Ubuntu/Debian ufw
    print_status "使用ufw防火牆..."
    sudo ufw allow ssh
    sudo ufw allow 5000  # 主Flask應用
    sudo ufw allow 5001  # 任務API服務
    sudo ufw allow 5555  # Flower監控
    sudo ufw --force enable
    print_success "ufw防火牆配置完成"
    
elif command -v firewall-cmd &> /dev/null; then
    # CentOS/RHEL/Fedora firewalld
    print_status "使用firewalld防火牆..."
    sudo firewall-cmd --permanent --add-service=ssh
    sudo firewall-cmd --permanent --add-port=5000/tcp  # 主Flask應用
    sudo firewall-cmd --permanent --add-port=5001/tcp  # 任務API服務
    sudo firewall-cmd --permanent --add-port=5555/tcp  # Flower監控
    sudo firewall-cmd --reload
    sudo systemctl enable firewalld
    sudo systemctl start firewalld
    print_success "firewalld防火牆配置完成"
    
else
    print_warning "未檢測到支持的防火牆，請手動配置以下端口："
    echo "- 22 (SSH)"
    echo "- 5000 (主Flask應用)"
    echo "- 5001 (任務API服務)"
    echo "- 5555 (Flower監控)"
fi

# 10. 創建環境變量文件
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

# 11. 創建systemd服務文件
print_status "創建系統服務..."

# 主Flask應用服務
sudo tee /etc/systemd/system/mystock-app.service > /dev/null << EOF
[Unit]
Description=MyStock Flask Application
After=network.target redis.service
Wants=redis.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/opt/mystock
Environment=PATH=/opt/mystock/venv/bin
ExecStart=/opt/mystock/venv/bin/python app.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# 任務Worker服務
sudo tee /etc/systemd/system/mystock-task-worker.service > /dev/null << EOF
[Unit]
Description=MyStock Task Worker
After=network.target redis.service
Wants=redis.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/opt/mystock
Environment=PATH=/opt/mystock/venv/bin
ExecStart=/opt/mystock/venv/bin/python task/core/start_service.py --mode worker
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# 任務Beat服務
sudo tee /etc/systemd/system/mystock-task-beat.service > /dev/null << EOF
[Unit]
Description=MyStock Task Beat Scheduler
After=network.target redis.service
Wants=redis.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/opt/mystock
Environment=PATH=/opt/mystock/venv/bin
ExecStart=/opt/mystock/venv/bin/python task/core/start_service.py --mode beat
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# 任務API服務
sudo tee /etc/systemd/system/mystock-task-api.service > /dev/null << EOF
[Unit]
Description=MyStock Task API Service
After=network.target redis.service
Wants=redis.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/opt/mystock
Environment=PATH=/opt/mystock/venv/bin
ExecStart=/opt/mystock/venv/bin/python task/core/start_service.py --mode api --port 5001
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Flower監控服務
sudo tee /etc/systemd/system/mystock-flower.service > /dev/null << EOF
[Unit]
Description=MyStock Flower Monitor
After=network.target redis.service
Wants=redis.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/opt/mystock
Environment=PATH=/opt/mystock/venv/bin
ExecStart=/opt/mystock/venv/bin/python -m celery -A task.celery_app flower --port=5555
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

print_success "系統服務創建完成"

# 12. 啟用和啟動服務
print_status "啟用和啟動服務..."
sudo systemctl daemon-reload

# 啟用服務
sudo systemctl enable mystock-app
sudo systemctl enable mystock-task-worker
sudo systemctl enable mystock-task-beat
sudo systemctl enable mystock-task-api
sudo systemctl enable mystock-flower

# 啟動服務
sudo systemctl start mystock-app
sudo systemctl start mystock-task-worker
sudo systemctl start mystock-task-beat
sudo systemctl start mystock-task-api
sudo systemctl start mystock-flower

print_success "服務啟動完成"

# 13. 創建服務管理腳本
print_status "創建服務管理腳本..."
cat > /opt/mystock/service_manager.sh << 'EOF'
#!/bin/bash
# 服務管理腳本

case "$1" in
    start)
        echo "🚀 啟動所有服務..."
        sudo systemctl start mystock-app mystock-task-worker mystock-task-beat mystock-task-api mystock-flower
        ;;
    stop)
        echo "🛑 停止所有服務..."
        sudo systemctl stop mystock-app mystock-task-worker mystock-task-beat mystock-task-api mystock-flower
        ;;
    restart)
        echo "🔄 重啟所有服務..."
        sudo systemctl restart mystock-app mystock-task-worker mystock-task-beat mystock-task-api mystock-flower
        ;;
    status)
        echo "📊 服務狀態："
        sudo systemctl status mystock-app --no-pager
        sudo systemctl status mystock-task-worker --no-pager
        sudo systemctl status mystock-task-beat --no-pager
        sudo systemctl status mystock-task-api --no-pager
        sudo systemctl status mystock-flower --no-pager
        ;;
    logs)
        echo "📝 查看日誌..."
        sudo journalctl -u mystock-app -f
        ;;
    *)
        echo "用法: $0 {start|stop|restart|status|logs}"
        exit 1
        ;;
esac
EOF

chmod +x /opt/mystock/service_manager.sh
print_success "服務管理腳本創建完成"

# 14. 檢查服務狀態
print_status "檢查服務狀態..."
sleep 5

echo ""
echo "🔍 服務狀態檢查："
echo "=================="

services=("mystock-app" "mystock-task-worker" "mystock-task-beat" "mystock-task-api" "mystock-flower")
all_running=true

for service in "${services[@]}"; do
    if sudo systemctl is-active --quiet $service; then
        echo -e "${GREEN}✅ $service: 運行中${NC}"
    else
        echo -e "${RED}❌ $service: 未運行${NC}"
        all_running=false
    fi
done

echo ""
echo "🌐 服務訪問地址："
echo "=================="
echo -e "${BLUE}主Flask應用:${NC} http://$(hostname -I | awk '{print $1}'):5000"
echo -e "${BLUE}任務API服務:${NC} http://$(hostname -I | awk '{print $1}'):5001"
echo -e "${BLUE}Flower監控:${NC} http://$(hostname -I | awk '{print $1}'):5555"

echo ""
echo "📋 管理命令："
echo "=================="
echo -e "${YELLOW}查看服務狀態:${NC} /opt/mystock/service_manager.sh status"
echo -e "${YELLOW}重啟所有服務:${NC} /opt/mystock/service_manager.sh restart"
echo -e "${YELLOW}查看日誌:${NC} /opt/mystock/service_manager.sh logs"

echo ""
if $all_running; then
    print_success "🎉 部署完成！所有服務運行正常"
else
    print_warning "⚠️  部署完成，但部分服務未正常啟動，請檢查日誌"
fi

echo ""
echo "📚 更多信息請查看："
echo "- 部署文檔: /opt/mystock/task/vm_deployment.md"
echo "- 使用指南: /opt/mystock/task/README.md"
echo "- 虛擬環境說明: /opt/mystock/VM_VENV_EXPLANATION.md" 