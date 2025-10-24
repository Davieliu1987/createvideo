#!/bin/bash

echo "🚀 VidLang Studio - Redis 安装脚本"
echo "=================================="
echo ""

# 检查是否已安装
if command -v redis-server &> /dev/null; then
    echo "✅ Redis已安装"
    redis-server --version
    
    # 检查是否运行
    if redis-cli ping &> /dev/null; then
        echo "✅ Redis正在运行"
        echo ""
        echo "无需安装，可以直接使用！"
        exit 0
    else
        echo "⚠️  Redis已安装但未运行"
        echo ""
        echo "正在启动Redis..."
        redis-server --daemonize yes
        sleep 2
        
        if redis-cli ping &> /dev/null; then
            echo "✅ Redis启动成功！"
            exit 0
        fi
    fi
fi

echo "📦 开始安装Redis..."
echo ""

# 修复Homebrew权限
echo "步骤1: 修复Homebrew权限（需要输入密码）"
sudo chown -R $(whoami) /opt/homebrew /Users/$(whoami)/Library/Caches/Homebrew 2>/dev/null

# 安装Redis
echo ""
echo "步骤2: 安装Redis"
brew install redis

# 启动Redis
echo ""
echo "步骤3: 启动Redis服务"
brew services start redis

# 验证
echo ""
echo "步骤4: 验证安装"
sleep 3

if redis-cli ping &> /dev/null; then
    echo "✅ Redis安装并启动成功！"
    echo ""
    echo "Redis信息:"
    redis-cli INFO server | grep redis_version
    echo ""
    echo "下一步:"
    echo "1. 启动Celery Worker:"
    echo "   cd /Users/F-You/Coder/createvideo"
    echo "   source venv/bin/activate"
    echo "   celery -A app.celery_app worker --loglevel=info"
    echo ""
    echo "2. 或者使用启动脚本:"
    echo "   ./start.sh"
else
    echo "❌ Redis启动失败"
    echo ""
    echo "请手动执行:"
    echo "1. redis-server --daemonize yes"
    echo "2. redis-cli ping"
fi

