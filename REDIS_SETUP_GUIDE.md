# Redis 安装配置指南

**问题**: 提交视频生成任务时出现错误  
**原因**: Redis服务未运行  
**错误信息**: `Error 61 connecting to localhost:6379. Connection refused.`

---

## 🎯 为什么需要Redis？

Redis是VidLang Studio的关键组件：
- ✅ 支持Celery任务队列
- ✅ 处理异步视频生成任务
- ✅ AI脚本生成功能
- ✅ 任务状态管理

**没有Redis的影响**：
- ❌ 无法提交视频生成任务
- ❌ AI脚本生成不可用
- ✅ 其他功能正常（资产管理、项目管理、前端界面等）

---

## 🚀 安装方式（选择一种）

### 方式1: 使用Homebrew（推荐 - macOS）

#### 步骤1: 修复Homebrew权限（如果需要）
```bash
# 修复Homebrew目录权限
sudo chown -R $(whoami) /opt/homebrew

# 或者使用完整路径
sudo chown -R $(whoami) /opt/homebrew/Cellar /opt/homebrew/bin /opt/homebrew/lib
```

#### 步骤2: 安装Redis
```bash
brew install redis
```

#### 步骤3: 启动Redis
```bash
# 方式A: 作为服务启动（开机自动启动）
brew services start redis

# 方式B: 手动启动（终端关闭则停止）
redis-server

# 方式C: 后台启动
redis-server --daemonize yes
```

#### 步骤4: 验证安装
```bash
redis-cli ping
# 应返回: PONG
```

---

### 方式2: 使用Docker（推荐 - 如果Docker可用）

#### 前提条件
- Docker已安装
- 网络连接正常

#### 启动Redis容器
```bash
# 拉取并运行Redis
docker run -d \
  --name vidlang-redis \
  -p 6379:6379 \
  --restart unless-stopped \
  redis:7-alpine

# 验证运行状态
docker ps | grep redis

# 查看日志
docker logs vidlang-redis
```

#### 管理命令
```bash
# 停止Redis
docker stop vidlang-redis

# 启动Redis
docker start vidlang-redis

# 重启Redis
docker restart vidlang-redis

# 删除容器
docker rm -f vidlang-redis
```

---

### 方式3: 从源码编译

```bash
# 下载Redis
wget https://download.redis.io/redis-stable.tar.gz

# 解压
tar -xzvf redis-stable.tar.gz
cd redis-stable

# 编译
make

# 安装
sudo make install

# 启动
redis-server
```

---

## ✅ 安装后配置

### 1. 验证Redis运行
```bash
# 方法1: 使用redis-cli
redis-cli ping
# 输出: PONG

# 方法2: 使用telnet
telnet localhost 6379

# 方法3: 使用curl（通过API）
curl http://localhost:8000/health
```

### 2. 启动Celery Worker

打开新终端窗口：

```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

保持这个终端运行！

### 3. 测试完整功能

```bash
# 测试1: 创建项目
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Video",
    "dialogue_script": "Hello, world!",
    "character_id": 1,
    "scene_id": 1,
    "generation_mode": "text_only"
  }'

# 测试2: 提交任务（现在应该成功）
curl -X POST http://localhost:8000/api/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}'

# 测试3: 查看任务状态
curl http://localhost:8000/api/tasks/1 | python3 -m json.tool
```

---

## 📋 完整启动流程

### 使用启动脚本（推荐）

```bash
cd /Users/F-You/Coder/createvideo
./start.sh
```

### 手动启动（3个终端）

**终端1 - Redis**:
```bash
redis-server
# 或者
brew services start redis  # 后台运行
```

**终端2 - Celery Worker**:
```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

**终端3 - FastAPI**:
```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🔍 故障排查

### 问题1: Homebrew安装失败

**错误**: `Error: /opt/homebrew/Cellar is not writable`

**解决方案**:
```bash
# 修复权限
sudo chown -R $(whoami) /opt/homebrew
sudo chown -R $(whoami) /Users/$(whoami)/Library/Caches/Homebrew

# 然后重试
brew install redis
```

### 问题2: Docker拉取镜像超时

**错误**: `TLS handshake timeout`

**解决方案**:
1. 检查网络连接
2. 配置Docker镜像加速器
3. 使用VPN
4. 改用其他安装方式（Homebrew或源码）

### 问题3: Redis端口被占用

**错误**: `Address already in use`

**解决方案**:
```bash
# 查找占用6379端口的进程
lsof -i :6379

# 杀死进程
kill -9 <PID>

# 或者使用其他端口启动Redis
redis-server --port 6380

# 相应修改.env文件
REDIS_URL=redis://localhost:6380/0
```

### 问题4: Celery无法连接Redis

**错误**: `Error connecting to Redis`

**排查步骤**:
```bash
# 1. 确认Redis运行
redis-cli ping

# 2. 检查Redis端口
netstat -an | grep 6379

# 3. 查看Redis日志
tail -f /usr/local/var/log/redis.log  # Homebrew
# 或
docker logs vidlang-redis  # Docker

# 4. 测试连接
redis-cli
> SET test "hello"
> GET test
> EXIT
```

### 问题5: 提交任务仍然失败

**排查清单**:
- [ ] Redis是否运行？ `redis-cli ping`
- [ ] Celery Worker是否运行？ 检查终端2
- [ ] .env配置是否正确？ `cat .env | grep REDIS`
- [ ] FastAPI服务是否重启？ `curl http://localhost:8000/health`

---

## 🎯 验证完整系统

运行这个测试脚本验证所有组件：

```bash
#!/bin/bash

echo "=== VidLang Studio 系统检查 ==="
echo ""

# 1. Redis检查
echo "1. Redis服务:"
if redis-cli ping > /dev/null 2>&1; then
    echo "   ✅ Redis运行正常"
else
    echo "   ❌ Redis未运行"
fi

# 2. FastAPI检查
echo "2. FastAPI服务:"
if curl -s http://localhost:8000/health > /dev/null; then
    echo "   ✅ FastAPI运行正常"
else
    echo "   ❌ FastAPI未运行"
fi

# 3. Celery检查
echo "3. Celery Worker:"
if pgrep -f "celery.*worker" > /dev/null; then
    echo "   ✅ Celery Worker运行中"
else
    echo "   ❌ Celery Worker未运行"
fi

# 4. 数据库检查
echo "4. 数据库:"
if [ -f "vidlang.db" ]; then
    echo "   ✅ 数据库文件存在"
else
    echo "   ❌ 数据库文件不存在"
fi

echo ""
echo "=== 检查完成 ==="
```

---

## 📊 系统架构图

```
用户浏览器
    │
    ▼
FastAPI (端口8000)
    │
    ├──► SQLite数据库 ───► 存储项目/资产数据
    │
    └──► Redis (端口6379) ───► Celery任务队列
            │
            ▼
        Celery Worker
            │
            ▼
        Google Veo API
            │
            ▼
        生成视频并保存
```

---

## 🆘 获取帮助

### 查看日志
```bash
# FastAPI日志
tail -f logs/uvicorn.log

# Celery日志
tail -f logs/celery.log

# Redis日志（Homebrew）
tail -f /usr/local/var/log/redis.log

# Redis日志（Docker）
docker logs -f vidlang-redis
```

### 相关文档
- [STARTUP_SUCCESS.md](STARTUP_SUCCESS.md) - 启动成功指南
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - 详细部署文档
- [README.md](README.md) - 项目概述

### 测试端点
```bash
# 健康检查
curl http://localhost:8000/health

# 测试提交任务（应该返回友好错误或成功）
curl -X POST http://localhost:8000/api/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}' | python3 -m json.tool
```

---

## ✨ 快速命令参考

```bash
# 安装Redis
brew install redis

# 启动Redis（服务模式）
brew services start redis

# 启动Redis（前台模式）
redis-server

# 测试Redis
redis-cli ping

# 启动Celery Worker
celery -A app.celery_app worker --loglevel=info

# 查看所有进程
ps aux | grep -E "redis|celery|uvicorn"

# 停止所有服务
pkill redis-server
pkill -f celery
pkill -f uvicorn
```

---

**完成Redis安装后，所有功能将完全可用！** 🎉

