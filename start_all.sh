#!/bin/bash

# VidLang Studio - 一键启动脚本
# Google Veo 3.1 真实模式

set -e

echo "🎬 VidLang Studio - 启动中..."
echo ""

# 检查环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在！请先运行: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# 检查Redis
if ! pgrep -x "redis-server" > /dev/null; then
    echo "⚠️  Redis未运行，正在启动..."
    redis-server --daemonize yes
    sleep 2
fi

# 检查.env
if [ ! -f ".env" ]; then
    echo "❌ .env文件不存在！"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 创建必要目录
mkdir -p logs storage/outputs storage/uploads

# 停止旧进程
echo "🧹 清理旧进程..."
pkill -9 -f "celery.*app.celery_app" 2>/dev/null || true
pkill -9 -f "uvicorn.*app.main" 2>/dev/null || true
sleep 2

# 启动Celery Worker
echo "🚀 启动Celery Worker..."
nohup celery -A app.celery_app worker --loglevel=info --concurrency=1 > logs/celery.log 2>&1 &
sleep 5

# 启动FastAPI
echo "🚀 启动FastAPI服务..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > logs/fastapi.log 2>&1 &
sleep 5

# 检查服务状态
echo ""
echo "📊 检查服务状态..."
echo ""

# 检查Redis
if pgrep -x "redis-server" > /dev/null; then
    echo "✅ Redis: 运行中"
else
    echo "❌ Redis: 未运行"
fi

# 检查Celery
if pgrep -f "celery.*worker" > /dev/null; then
    echo "✅ Celery Worker: 运行中"
else
    echo "❌ Celery Worker: 未运行"
fi

# 检查FastAPI
if pgrep -f "uvicorn" > /dev/null; then
    echo "✅ FastAPI: 运行中"
else
    echo "❌ FastAPI: 未运行"
fi

# 测试API
echo ""
echo "🔍 测试API连接..."
sleep 2
if curl -s http://localhost:8000/health | grep -q "healthy"; then
    echo "✅ API响应正常"
else
    echo "❌ API无响应"
fi

echo ""
echo "═══════════════════════════════════════════"
echo "🎉 VidLang Studio 已启动！"
echo "═══════════════════════════════════════════"
echo ""
echo "📍 访问地址："
echo "   - 主页: http://localhost:8000"
echo "   - 任务监控: http://localhost:8000/tasks.html"
echo "   - API文档: http://localhost:8000/docs"
echo ""
echo "📝 日志文件："
echo "   - Celery: logs/celery.log"
echo "   - FastAPI: logs/fastapi.log"
echo ""
echo "⚙️  配置:"
echo "   - 模式: Google Veo 3.1 真实模式"
echo "   - 模型: veo-3.1-fast-generate-preview"
echo ""
echo "🛑 停止服务："
echo "   ./stop_all.sh"
echo ""
echo "═══════════════════════════════════════════"

