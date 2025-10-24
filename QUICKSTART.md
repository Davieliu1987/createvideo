# VidLang Studio - 快速开始指南

这是一个5分钟快速开始指南，帮助你快速体验 VidLang Studio 的核心功能。

## 前提条件

确保你已经安装：
- Python 3.10+
- Redis

## 1. 安装和配置（2分钟）

```bash
# 进入项目目录
cd /path/to/createvideo

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，至少填写 GOOGLE_API_KEY
```

**重要**: 在 `.env` 文件中设置你的 Google API Key:
```env
GOOGLE_API_KEY=your_actual_api_key_here
```

## 2. 启动服务（1分钟）

```bash
# 确保Redis运行中
redis-server --daemonize yes

# 启动应用（使用启动脚本）
./start.sh
```

或者手动启动（需要3个终端）：

**终端1 - Redis:**
```bash
redis-server
```

**终端2 - Celery Worker:**
```bash
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

**终端3 - FastAPI:**
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 3. 体验核心功能（2分钟）

### 访问应用

打开浏览器访问: http://localhost:8000

### 步骤 1: 创建资产（30秒）

1. 点击导航栏 **"资产库"**
2. 在"角色管理"区域点击 **"+ 添加角色"**
3. 填写信息：
   - 名称: `Davie`
   - 描述: `A friendly English teacher`
   - 默认Prompt: `A friendly English teacher with a warm smile, wearing casual clothes`
4. （可选）上传参考图片
5. 点击 **"创建"**

### 步骤 2: 创建项目（1分钟）

1. 点击导航栏 **"项目工作台"**
2. 填写表单：
   - 项目标题: `日常问候对话`
   - 主题关键词: `greetings`
   - 点击 **"AI生成脚本"** 按钮（会自动填充对话脚本）
   - 选择角色: `Davie`
   - 生成模式: 选择 **"📝 纯文本生成"**
3. 查看 **Prompt预览** 区域，确认内容正确
4. 点击 **"创建并提交到队列"**

### 步骤 3: 监控任务（30秒）

1. 点击导航栏 **"任务队列"**
2. 查看你的任务状态
3. 勾选 **"自动刷新"** 以实时查看进度
4. 等待任务完成（通常需要几分钟）
5. 完成后点击 **"下载"** 按钮获取视频

## 功能示例

### 纯文本生成模式示例

```
场景: 教室
角色: Davie（英语老师）
对话:
Teacher: Good morning! How are you today?
Student: I'm fine, thank you. And you?
Teacher: I'm great! Let's start our lesson.
```

### 基于视觉参考模式示例

如果你想要更精确的视觉效果：

1. 准备一张参考图片（如特定表情的Davie）
2. 在创建项目时选择 **"🖼️ 基于视觉参考"**
3. 上传你的参考图片
4. 系统将根据这张图片生成视频

## 常见问题

### Q: 启动时报错 "Redis connection failed"
**A**: 确保Redis正在运行。运行 `redis-cli ping`，应该返回 `PONG`。

### Q: 任务一直显示"待处理"
**A**: 检查Celery Worker是否运行。查看终端2的日志输出。

### Q: 视频生成失败
**A**: 检查以下几点：
1. `.env` 中的 `GOOGLE_API_KEY` 是否正确
2. API配额是否充足
3. 网络连接是否正常
4. 查看 `logs/celery.log` 日志

### Q: 如何使用OpenAI生成更好的脚本？
**A**: 在 `.env` 中设置 `OPENAI_API_KEY`，然后使用项目工作台的"AI生成脚本"功能。

## 下一步

- 📖 阅读 [README.md](README.md) 了解完整功能
- 📚 查看 [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) 了解部署选项
- 🔧 访问 http://localhost:8000/docs 查看API文档
- 🎨 尝试创建更多角色和场景
- 🚀 探索批量生产工作流

## 技术架构概览

```
┌─────────────┐
│   前端界面   │ (HTML + JS + CSS)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  FastAPI    │ (REST API)
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌──────────────┐
│   SQLite    │ ◄───┤ Celery Worker│
└─────────────┘     └──────┬───────┘
                            │
                            ▼
                    ┌──────────────┐
                    │  Redis Queue │
                    └──────┬───────┘
                            │
                            ▼
                    ┌──────────────┐
                    │ Google Veo   │
                    └──────────────┘
```

## 性能提示

- **并发处理**: 可以启动多个Celery Worker以提高处理速度
  ```bash
  celery -A app.celery_app worker --concurrency=4
  ```

- **批量创建**: 可以通过API批量创建项目和提交任务

- **监控**: 使用 `celery flower` 监控任务队列
  ```bash
  pip install flower
  celery -A app.celery_app flower
  ```

## 获取帮助

- **日志位置**: `logs/vidlang.log` 和 `logs/celery.log`
- **健康检查**: http://localhost:8000/health
- **API交互**: http://localhost:8000/docs

---

**开始创作你的第一个英语对话视频吧！🎬**

