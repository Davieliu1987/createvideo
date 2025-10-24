#!/bin/bash

# VidLang Studio 启动脚本

echo "🎬 VidLang Studio - 启动中..."
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，请先运行: python3 -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查依赖
echo "📦 检查依赖..."
pip install -q -r requirements.txt

# 检查Redis
echo "🔍 检查Redis..."
if ! command -v redis-cli &> /dev/null; then
    echo "⚠️  Redis未安装，请先安装Redis"
    echo "   macOS: brew install redis"
    echo "   Ubuntu: sudo apt install redis-server"
    exit 1
fi

# 启动Redis（如果未运行）
if ! redis-cli ping &> /dev/null; then
    echo "🚀 启动Redis..."
    redis-server --daemonize yes
    sleep 2
fi

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "⚠️  .env文件不存在，从模板创建..."
    cp .env.example .env
    echo "   请编辑 .env 文件，填写必要的API密钥"
    exit 1
fi

# 创建必要的目录
mkdir -p storage/uploads storage/outputs storage/temp logs

# 启动Celery Worker（后台）
echo "🔨 启动Celery Worker..."
celery -A app.celery_app worker --loglevel=info --logfile=logs/celery.log &
CELERY_PID=$!
echo "   Celery PID: $CELERY_PID"

# 等待Celery启动
sleep 3

# 启动FastAPI
echo "🚀 启动FastAPI服务..."
echo "   访问: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 捕获退出信号，清理Celery进程
trap "echo ''; echo '🛑 停止服务...'; kill $CELERY_PID 2>/dev/null; exit" INT TERM

# 启动FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

