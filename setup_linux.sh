#!/bin/bash

# Abu Dhabi Route Optimizer - Linux快速部署脚本
# 适用于 Ubuntu/Debian/CentOS/RHEL

set -e

echo "=== Abu Dhabi Route Optimizer Linux部署脚本 ==="
echo "开始自动部署..."

# 检测操作系统
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$NAME
    VER=$VERSION_ID
elif type lsb_release >/dev/null 2>&1; then
    OS=$(lsb_release -si)
    VER=$(lsb_release -sr)
else
    OS=$(uname -s)
    VER=$(uname -r)
fi

echo "检测到操作系统: $OS $VER"

# 1. 更新系统包
echo "=== 步骤1: 更新系统包 ==="
if [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
    sudo apt update && sudo apt upgrade -y
    INSTALL_CMD="sudo apt install -y"
elif [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]]; then
    if command -v dnf &> /dev/null; then
        sudo dnf update -y
        INSTALL_CMD="sudo dnf install -y"
    else
        sudo yum update -y
        INSTALL_CMD="sudo yum install -y"
    fi
else
    echo "不支持的操作系统: $OS"
    exit 1
fi

# 2. 安装必要的系统依赖
echo "=== 步骤2: 安装系统依赖 ==="
$INSTALL_CMD python3 python3-pip python3-venv git curl wget

# 3. 检查Python版本
echo "=== 步骤3: 检查Python版本 ==="
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
    echo "Python版本检查通过: $PYTHON_VERSION"
else
    echo "错误: 需要Python 3.8+，当前版本: $PYTHON_VERSION"
    exit 1
fi

# 4. 创建项目目录
echo "=== 步骤4: 创建项目目录 ==="
PROJECT_DIR="$HOME/abu-dhabi-route-optimizer"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# 5. 创建虚拟环境
echo "=== 步骤5: 创建Python虚拟环境 ==="
python3 -m venv venv
source venv/bin/activate

# 6. 升级pip
echo "=== 步骤6: 升级pip ==="
pip install --upgrade pip

# 7. 创建requirements文件
echo "=== 步骤7: 创建依赖文件 ==="
cat > requirements_lightweight.txt << 'EOF'
# 轻量级部署版本依赖
streamlit>=1.28.0
numpy>=1.24.0
pandas>=2.0.0
folium>=0.14.0
networkx>=3.1.0
plotly>=5.15.0
requests>=2.31.0
EOF

# 8. 安装Python依赖
echo "=== 步骤8: 安装Python依赖 ==="
pip install -r requirements_lightweight.txt

# 9. 创建缓存目录
echo "=== 步骤9: 创建缓存目录 ==="
mkdir -p cache

# 10. 创建示例缓存文件
echo "=== 步骤10: 创建示例数据文件 ==="
cat > cache/sample_graph.json << 'EOF'
{
    "nodes": [
        {"id": 0, "lat": 24.4539, "lon": 54.3773},
        {"id": 1, "lat": 24.4639, "lon": 54.3673}
    ],
    "edges": [
        {"source": 0, "target": 1, "weight": 1.0}
    ]
}
EOF

# 11. 创建启动脚本
echo "=== 步骤11: 创建启动脚本 ==="
cat > start_app.sh << EOF
#!/bin/bash
cd $PROJECT_DIR
source venv/bin/activate
streamlit run app_lightweight.py \\
    --server.port 8501 \\
    --server.address 0.0.0.0 \\
    --server.headless true \\
    --server.enableCORS false \\
    --server.enableXsrfProtection false
EOF

chmod +x start_app.sh

# 12. 创建systemd服务文件
echo "=== 步骤12: 创建系统服务 ==="
USERNAME=$(whoami)
sudo tee /etc/systemd/system/route-optimizer.service > /dev/null << EOF
[Unit]
Description=Abu Dhabi Route Optimizer
After=network.target

[Service]
Type=simple
User=$USERNAME
WorkingDirectory=$PROJECT_DIR
Environment=PATH=$PROJECT_DIR/venv/bin
ExecStart=$PROJECT_DIR/venv/bin/streamlit run app_lightweight.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# 13. 配置防火墙
echo "=== 步骤13: 配置防火墙 ==="
if command -v ufw &> /dev/null; then
    sudo ufw allow 8501/tcp
    sudo ufw --force enable
elif command -v firewall-cmd &> /dev/null; then
    sudo firewall-cmd --permanent --add-port=8501/tcp
    sudo firewall-cmd --reload
fi

# 14. 创建监控脚本
echo "=== 步骤14: 创建监控脚本 ==="
cat > monitor.sh << 'EOF'
#!/bin/bash
if ! pgrep -f "streamlit run app_lightweight.py" > /dev/null; then
    echo "$(date): Service is down, restarting..." >> /var/log/route-optimizer.log
    sudo systemctl restart route-optimizer
fi
EOF

chmod +x monitor.sh

# 15. 显示部署信息
echo "=== 部署完成 ==="
echo "项目目录: $PROJECT_DIR"
echo "启动脚本: $PROJECT_DIR/start_app.sh"
echo "监控脚本: $PROJECT_DIR/monitor.sh"
echo ""
echo "=== 下一步操作 ==="
echo "1. 将你的app_lightweight.py文件复制到: $PROJECT_DIR/"
echo "2. 将cache目录中的数据文件复制到: $PROJECT_DIR/cache/"
echo "3. 启动应用:"
echo "   cd $PROJECT_DIR"
echo "   ./start_app.sh"
echo ""
echo "或者使用系统服务:"
echo "   sudo systemctl daemon-reload"
echo "   sudo systemctl enable route-optimizer"
echo "   sudo systemctl start route-optimizer"
echo ""
echo "访问地址: http://$(hostname -I | awk '{print $1}'):8501"
echo ""
echo "查看服务状态: sudo systemctl status route-optimizer"
echo "查看日志: sudo journalctl -u route-optimizer -f"

deactivate
echo "部署脚本执行完成！"