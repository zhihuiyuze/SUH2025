# Linux服务器快速运行指南

## 🚀 一键部署（推荐）

下载并运行自动部署脚本：

```bash
# 下载部署脚本
wget https://your-repo/setup_linux.sh
# 或者
curl -O https://your-repo/setup_linux.sh

# 给脚本执行权限
chmod +x setup_linux.sh

# 运行部署脚本
./setup_linux.sh
```

## 📋 手动部署步骤

### 1. 系统要求检查
```bash
# 检查Python版本（需要3.8+）
python3 --version

# 检查可用内存（建议2GB+）
free -h

# 检查磁盘空间（需要5GB+）
df -h
```

### 2. 安装依赖
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git

# CentOS/RHEL
sudo yum install -y python3 python3-pip git
```

### 3. 创建项目环境
```bash
# 创建项目目录
mkdir abu-dhabi-route-optimizer
cd abu-dhabi-route-optimizer

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装Python包
pip install streamlit numpy pandas folium networkx plotly requests
```

### 4. 上传项目文件
将以下文件上传到服务器项目目录：
- `app_lightweight.py`
- `cache/` 目录（包含所有数据文件）

### 5. 运行应用
```bash
# 激活虚拟环境
source venv/bin/activate

# 启动应用
streamlit run app_lightweight.py --server.port 8501 --server.address 0.0.0.0
```

## 🔧 生产环境配置

### 系统服务配置
```bash
# 创建服务文件
sudo nano /etc/systemd/system/route-optimizer.service

# 添加以下内容：
[Unit]
Description=Abu Dhabi Route Optimizer
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/abu-dhabi-route-optimizer
Environment=PATH=/path/to/abu-dhabi-route-optimizer/venv/bin
ExecStart=/path/to/abu-dhabi-route-optimizer/venv/bin/streamlit run app_lightweight.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
Restart=always

[Install]
WantedBy=multi-user.target

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable route-optimizer
sudo systemctl start route-optimizer
```

### 防火墙配置
```bash
# Ubuntu/Debian
sudo ufw allow 8501/tcp

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=8501/tcp
sudo firewall-cmd --reload
```

## 🌐 访问应用

应用启动后，可以通过以下方式访问：
- `http://你的服务器IP:8501`
- 例如：`http://192.168.1.100:8501`

## 📊 监控和维护

### 检查服务状态
```bash
# 查看服务状态
sudo systemctl status route-optimizer

# 查看实时日志
sudo journalctl -u route-optimizer -f

# 检查端口是否在监听
sudo netstat -tlnp | grep 8501
```

### 重启服务
```bash
sudo systemctl restart route-optimizer
```

### 停止服务
```bash
sudo systemctl stop route-optimizer
```

## 🐛 常见问题解决

### 问题1：端口被占用
```bash
# 查看占用8501端口的进程
sudo lsof -i :8501

# 杀死进程
sudo kill -9 进程ID
```

### 问题2：权限问题
```bash
# 检查文件权限
ls -la app_lightweight.py

# 修改文件权限
chmod 644 app_lightweight.py
chmod -R 755 cache/
```

### 问题3：Python包缺失
```bash
# 重新安装依赖
source venv/bin/activate
pip install --upgrade -r requirements_lightweight.txt
```

### 问题4：内存不足
```bash
# 检查内存使用
free -h
top

# 如果内存不足，考虑：
# 1. 增加交换空间
# 2. 升级服务器配置
# 3. 优化应用配置
```

## 💡 性能优化建议

1. **服务器配置**：
   - 最少2GB RAM
   - 2核CPU
   - SSD硬盘

2. **网络配置**：
   - 使用Nginx反向代理
   - 配置SSL证书
   - 启用Gzip压缩

3. **应用优化**：
   - 启用Streamlit缓存
   - 预加载数据
   - 定期清理日志

## 🔐 安全建议

1. 更新系统和依赖包
2. 配置防火墙规则
3. 使用非root用户运行
4. 定期备份数据
5. 监控系统资源

## 📞 技术支持

如遇到问题，请检查：
1. 系统日志：`sudo journalctl -u route-optimizer`
2. 应用日志：应用界面的错误信息
3. 系统资源：内存、CPU、磁盘使用情况

更多详细信息请参考 `LINUX_SETUP.md` 文档。