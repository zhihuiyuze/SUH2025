# Linux服务器部署指南

## 系统要求

- Ubuntu 18.04+ / CentOS 7+ / Debian 9+
- Python 3.8+
- 至少 2GB RAM
- 至少 5GB 可用磁盘空间

## 1. 系统环境准备

### 更新系统包
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
# 或者对于较新版本
sudo dnf update -y
```

### 安装必要的系统依赖
```bash
# Ubuntu/Debian
sudo apt install -y python3 python3-pip python3-venv git curl wget

# CentOS/RHEL
sudo yum install -y python3 python3-pip git curl wget
# 或者
sudo dnf install -y python3 python3-pip git curl wget
```

## 2. 项目部署

### 克隆项目（如果使用Git）
```bash
git clone <your-repository-url>
cd <your-project-directory>
```

### 或者上传项目文件
```bash
# 创建项目目录
mkdir abu-dhabi-route-optimizer
cd abu-dhabi-route-optimizer

# 上传以下关键文件：
# - app_lightweight.py
# - requirements_lightweight.txt
# - cache/ 目录（包含预计算的数据）
```

### 创建Python虚拟环境
```bash
python3 -m venv venv
source venv/bin/activate
```

### 安装Python依赖
```bash
pip install --upgrade pip
pip install -r requirements_lightweight.txt
```

## 3. 运行应用

### 开发模式运行
```bash
streamlit run app_lightweight.py --server.port 8501 --server.address 0.0.0.0
```

### 生产模式运行（推荐）
```bash
# 创建启动脚本
cat > start_app.sh << 'EOF'
#!/bin/bash
cd /path/to/your/project
source venv/bin/activate
streamlit run app_lightweight.py \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --server.enableCORS false \
    --server.enableXsrfProtection false
EOF

chmod +x start_app.sh
./start_app.sh
```

## 4. 系统服务配置（可选）

### 创建systemd服务
```bash
sudo tee /etc/systemd/system/route-optimizer.service > /dev/null << 'EOF'
[Unit]
Description=Abu Dhabi Route Optimizer
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/your/project
Environment=PATH=/path/to/your/project/venv/bin
ExecStart=/path/to/your/project/venv/bin/streamlit run app_lightweight.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable route-optimizer
sudo systemctl start route-optimizer
sudo systemctl status route-optimizer
```

## 5. 防火墙配置

### Ubuntu/Debian (ufw)
```bash
sudo ufw allow 8501/tcp
sudo ufw reload
```

### CentOS/RHEL (firewalld)
```bash
sudo firewall-cmd --permanent --add-port=8501/tcp
sudo firewall-cmd --reload
```

## 6. Nginx反向代理（可选）

### 安装Nginx
```bash
# Ubuntu/Debian
sudo apt install nginx

# CentOS/RHEL
sudo yum install nginx
```

### 配置Nginx
```bash
sudo tee /etc/nginx/sites-available/route-optimizer > /dev/null << 'EOF'
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# 启用配置
sudo ln -s /etc/nginx/sites-available/route-optimizer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 7. 验证部署

### 检查应用状态
```bash
# 检查端口是否在监听
sudo netstat -tlnp | grep 8501

# 检查进程
ps aux | grep streamlit

# 测试访问
curl http://localhost:8501
```

### 访问应用
- 直接访问：`http://your-server-ip:8501`
- 通过Nginx：`http://your-domain.com`

## 8. 故障排除

### 常见问题
1. **端口被占用**：更改端口或杀死占用进程
2. **权限问题**：确保用户有足够权限访问项目文件
3. **依赖安装失败**：检查Python版本和网络连接

### 查看日志
```bash
# 查看systemd服务日志
sudo journalctl -u route-optimizer -f

# 查看Nginx日志
sudo tail -f /var/log/nginx/error.log
```

## 9. 性能优化

### 系统优化
```bash
# 增加文件描述符限制
echo "* soft nofile 65536" | sudo tee -a /etc/security/limits.conf
echo "* hard nofile 65536" | sudo tee -a /etc/security/limits.conf

# 优化TCP参数
echo "net.core.somaxconn = 65536" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

### 应用优化
- 使用缓存机制减少计算时间
- 监控内存使用情况
- 定期清理临时文件

## 10. 备份与维护

### 自动备份脚本
```bash
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf /backup/route-optimizer-$DATE.tar.gz /path/to/your/project
find /backup -name "route-optimizer-*.tar.gz" -mtime +7 -delete
EOF

chmod +x backup.sh
# 添加到crontab定期执行
```

### 监控脚本
```bash
cat > monitor.sh << 'EOF'
#!/bin/bash
if ! pgrep -f "streamlit run app_lightweight.py" > /dev/null; then
    echo "Service is down, restarting..."
    sudo systemctl restart route-optimizer
fi
EOF

chmod +x monitor.sh
# 添加到crontab每5分钟检查一次
```

## 安全建议

1. 定期更新系统和依赖包
2. 使用防火墙限制访问
3. 配置SSL证书（Let's Encrypt）
4. 限制登录访问
5. 定期备份数据

## 联系信息

如有问题，请查看项目文档或联系技术支持。