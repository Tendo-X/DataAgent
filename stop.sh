#!/bin/bash

echo "🛑 停止DataAgent系统..."

# 停止所有服务
docker-compose down

# 清理（可选）
read -p "是否清理数据卷？这将删除所有数据 (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "��️ 清理数据卷..."
    docker-compose down -v
    docker system prune -f
fi

echo "✅ DataAgent系统已停止"
