# 📋 下一步操作指南

## 🎯 当前状态

✅ **已完成**:
- FastAPI服务运行正常
- 数据库已初始化
- 前端页面全部可访问
- Google API Key已配置
- 错误提示已优化

⚠️ **待完成**:
- Redis服务安装和启动
- Celery Worker启动

---

## 🚀 快速解决方案（推荐）

### 方式1: 使用安装脚本

在**新的终端窗口**中执行：

```bash
cd /Users/F-You/Coder/createvideo
./install-redis.sh
```

这个脚本会：
1. 检查Redis是否已安装
2. 修复Homebrew权限（需要输入密码：davie）
3. 安装Redis
4. 启动Redis服务
5. 验证安装

### 方式2: 手动安装（如果脚本失败）

```bash
# 1. 修复权限（输入密码：davie）
sudo chown -R davie /opt/homebrew

# 2. 安装Redis
brew install redis

# 3. 启动Redis
brew services start redis

# 4. 验证
redis-cli ping
# 应返回: PONG
```

---

## 📝 安装完成后

### 1. 启动Celery Worker

打开**第二个新终端**：

```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

**保持这个终端运行！**

### 2. 测试视频生成任务

在浏览器中：
1. 访问 http://localhost:8000/projects.html
2. 创建一个新项目
3. 点击"创建并提交到队列"
4. 应该显示成功提示
5. 前往任务队列页面查看进度

或者使用命令行测试：

```bash
# 提交任务
curl -X POST http://localhost:8000/api/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}' | python3 -m json.tool

# 查看任务状态
curl http://localhost:8000/api/tasks | python3 -m json.tool
```

---

## 🔧 如果仍然遇到问题

### 问题1: Homebrew安装失败

```bash
# 完全重装Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 问题2: 使用Docker替代

```bash
# 启动Redis容器（需要先解决Docker网络问题）
docker run -d --name vidlang-redis -p 6379:6379 redis:7-alpine

# 验证
docker ps | grep redis
```

### 问题3: 下载预编译版本

访问 https://redis.io/download 下载macOS版本

---

## 📊 系统检查清单

执行这个命令检查所有服务状态：

```bash
echo "=== 系统状态检查 ==="
echo ""
echo "1. FastAPI服务:"
curl -s http://localhost:8000/health && echo "✅" || echo "❌"
echo ""
echo "2. Redis服务:"
redis-cli ping && echo "✅" || echo "❌"
echo ""
echo "3. Celery Worker:"
pgrep -f "celery.*worker" && echo "✅" || echo "❌"
```

---

## 🎬 完整启动流程

安装Redis后，完整的启动流程：

### 使用启动脚本（最简单）

```bash
cd /Users/F-You/Coder/createvideo
./start.sh
```

### 手动启动（如果需要调试）

**终端1 - Redis**（后台运行，只需执行一次）:
```bash
brew services start redis
```

**终端2 - Celery Worker**（保持运行）:
```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

**终端3 - FastAPI**（已在运行，如果没有则执行）:
```bash
cd /Users/F-You/Coder/createvideo
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🌐 访问地址

服务就绪后访问：
- 🏠 首页: http://localhost:8000
- 📦 资产库: http://localhost:8000/assets.html
- 🎬 项目工作台: http://localhost:8000/projects.html
- 🚀 任务队列: http://localhost:8000/tasks.html
- 📚 API文档: http://localhost:8000/docs

---

## 📚 相关文档

- [REDIS_SETUP_GUIDE.md](REDIS_SETUP_GUIDE.md) - Redis详细安装指南
- [STARTUP_SUCCESS.md](STARTUP_SUCCESS.md) - 启动成功后的使用指南
- [FRONTEND_FIX_REPORT.md](FRONTEND_FIX_REPORT.md) - 前端问题修复报告
- [API_KEY_CONFIGURED.md](API_KEY_CONFIGURED.md) - API Key配置说明

---

## 💡 提示

1. **Redis只需要安装一次**，之后会在系统启动时自动运行
2. **Celery Worker需要保持运行**，关闭终端会停止
3. **FastAPI服务可以用nohup后台运行**，或保持终端开启
4. 建议使用 `./start.sh` 脚本一键启动所有服务

---

## ✅ 验证成功标志

当看到以下输出时，说明一切正常：

```bash
# Redis验证
$ redis-cli ping
PONG

# Celery验证
[2025-10-23 18:00:00,000: INFO/MainProcess] Connected to redis://localhost:6379/0
[2025-10-23 18:00:00,000: INFO/MainProcess] celery@hostname ready.

# API验证
$ curl http://localhost:8000/health
{"status":"healthy","app_name":"VidLang Studio","version":"0.3.0"}

# 任务提交验证
$ curl -X POST http://localhost:8000/api/tasks/submit -H "Content-Type: application/json" -d '{"project_id":1}'
{"task_id":1,"celery_task_id":"...","message":"Video generation task submitted successfully"}
```

---

**🎉 完成安装后，你就可以使用完整的视频生成功能了！**

