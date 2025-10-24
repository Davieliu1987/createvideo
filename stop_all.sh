#!/bin/bash

# VidLang Studio - 停止脚本

echo "🛑 停止 VidLang Studio..."
echo ""

# 停止FastAPI
echo "停止 FastAPI..."
pkill -9 -f "uvicorn.*app.main" 2>/dev/null || true

# 停止Celery Worker
echo "停止 Celery Worker..."
pkill -9 -f "celery.*app.celery_app" 2>/dev/null || true

# 可选：停止Redis（如果需要）
# echo "停止 Redis..."
# pkill -9 redis-server 2>/dev/null || true

sleep 2

echo ""
echo "✅ 所有服务已停止"

