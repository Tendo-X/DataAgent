#!/bin/bash

echo "�� 启动DataAgent自动数仓搭建系统..."

# 检查Docker和Docker Compose是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p logs
mkdir -p data/postgres
mkdir -p data/redis
mkdir -p data/doris

# 设置权限
echo "🔐 设置权限..."
chmod +x start.sh
chmod +x stop.sh

# 启动服务
echo "🐳 启动Docker容器..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 30

# 检查服务状态
echo "🔍 检查服务状态..."
docker-compose ps

echo ""
echo "✅ DataAgent系统启动完成！"
echo ""
echo "📊 访问地址："
echo "   - Web界面: http://localhost:3000"
echo "   - Agent API: http://localhost:8000"
echo "   - Airflow UI: http://localhost:8081"
echo "   - Doris FE: http://localhost:8030"
echo ""
echo "📝 查看日志："
echo "   docker-compose logs -f [service_name]"
echo ""
echo "🛑 停止服务："
echo "   ./stop.sh"
