#!/bin/bash

# Abu Dhabi Route Recommender - 1Panel一键部署脚本
# 适用于1Panel环境的快速部署

set -e

echo "🚀 Abu Dhabi Route Recommender - 1Panel部署脚本"
echo "=================================================="

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    echo "❌ 请使用root权限运行此脚本"
    echo "   sudo bash deploy-1panel.sh"
    exit 1
fi

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先在1Panel中安装Docker"
    exit 1
fi

# 检查docker-compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "⚠️  docker-compose未找到，尝试安装..."
    curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
fi

# 设置项目目录
PROJECT_DIR="/opt/abu-dhabi-routes"
echo "📁 项目目录: $PROJECT_DIR"

# 创建项目目录
mkdir -p $PROJECT_DIR
mkdir -p $PROJECT_DIR/logs

# 询问部署方式
echo ""
echo "选择部署方式:"
echo "1. 轻量级版本 (推荐) - 适合演示和在线部署"
echo "2. 完整版本 - 需要完整数据集"
echo "3. 仅更新现有部署"

read -p "请选择 (1-3): " deploy_choice

case $deploy_choice in
    1)
        DEPLOY_TYPE="lightweight"
        MAIN_FILE="app_lightweight.py"
        REQUIREMENTS_FILE="requirements_lightweight.txt"
        echo "✅ 选择轻量级版本部署"
        ;;
    2)
        DEPLOY_TYPE="full"
        MAIN_FILE="main.py"
        REQUIREMENTS_FILE="requirements.txt"
        echo "✅ 选择完整版本部署"
        ;;
    3)
        DEPLOY_TYPE="update"
        echo "🔄 更新现有部署"
        ;;
    *)
        echo "❌ 无效选择，退出"
        exit 1
        ;;
esac

if [ "$DEPLOY_TYPE" != "update" ]; then
    # 检查必要文件是否存在
    if [ ! -f "$MAIN_FILE" ] || [ ! -f "$REQUIREMENTS_FILE" ]; then
        echo "❌ 缺少必要文件，请确保以下文件存在:"
        echo "   - $MAIN_FILE"
        echo "   - $REQUIREMENTS_FILE"
        echo "   - Dockerfile"
        echo "   - docker-compose.yml"
        exit 1
    fi

    # 复制文件到项目目录
    echo "📋 复制项目文件..."
    cp $MAIN_FILE $PROJECT_DIR/
    cp $REQUIREMENTS_FILE $PROJECT_DIR/
    cp Dockerfile $PROJECT_DIR/
    cp docker-compose.yml $PROJECT_DIR/
    
    # 复制其他必要文件
    [ -f "*.md" ] && cp *.md $PROJECT_DIR/ 2>/dev/null || true
fi

# 进入项目目录
cd $PROJECT_DIR

# 停止现有容器
echo "🛑 停止现有容器..."
docker-compose down 2>/dev/null || true

# 构建和启动
if [ "$DEPLOY_TYPE" != "update" ]; then
    echo "🔨 构建Docker镜像..."
    docker-compose build --no-cache
fi

echo "🚀 启动应用容器..."
docker-compose up -d

# 等待应用启动
echo "⏳ 等待应用启动..."
sleep 30

# 检查容器状态
if docker-compose ps | grep -q "Up"; then
    echo "✅ 部署成功！"
    echo ""
    echo "📊 应用信息:"
    echo "   🌐 访问地址: http://$(hostname -I | awk '{print $1}'):8501"
    echo "   📁 项目目录: $PROJECT_DIR"
    echo "   🐳 容器名称: abu-dhabi-route-app"
    echo ""
    echo "🔧 管理命令:"
    echo "   查看日志: docker-compose logs -f"
    echo "   重启应用: docker-compose restart"
    echo "   停止应用: docker-compose down"
    echo "   更新应用: bash $0"
    echo ""
    echo "📱 1Panel管理:"
    echo "   可在1Panel容器管理中查看和管理此应用"
else
    echo "❌ 部署失败，请检查日志:"
    echo "   docker-compose logs"
fi

# 创建1Panel应用配置 (如果1Panel API可用)
if command -v 1pctl &> /dev/null; then
    echo "🔧 配置1Panel应用管理..."
    # 这里可以添加1Panel API调用来注册应用
fi

echo ""
echo "🎉 部署完成！"