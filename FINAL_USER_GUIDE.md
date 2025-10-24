# 🎬 VidLang Studio - 用户指南

**Google Veo 3.1 AI视频生成工具**

---

## 🚀 快速开始

### 1. 一键启动

```bash
cd /Users/F-You/Coder/createvideo
./start_all.sh
```

所有服务将自动启动：
- ✅ Redis
- ✅ Celery Worker  
- ✅ FastAPI服务

### 2. 访问界面

浏览器打开：
- **主页**: http://localhost:8000
- **任务监控**: http://localhost:8000/tasks.html  
- **API文档**: http://localhost:8000/docs

### 3. 停止服务

```bash
./stop_all.sh
```

---

## 📹 创建视频

### 方式1：Web界面

1. 访问 http://localhost:8000/tasks.html
2. 点击"创建项目"
3. 填写：
   - 标题：如"English Greetings Lesson"
   - 对话脚本：描述场景和对话
   - 生成模式：选择"Text-Only"
4. 提交任务
5. 等待5-10分钟
6. 下载生成的视频

### 方式2：API调用

```bash
# 1. 创建项目
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "title":"English Greetings",
    "dialogue_script":"A bright classroom. Teacher: Good morning! Student: Good morning teacher!",
    "generation_mode":"text_only"
  }'

# 返回: {"id": 1, ...}

# 2. 提交任务
curl -X POST http://localhost:8000/api/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}'

# 返回: {"task_id": 1, ...}

# 3. 查看任务状态
curl http://localhost:8000/api/tasks/1

# 4. 任务完成后，视频在：
# ./storage/outputs/video_xxx.mp4
```

---

## 📝 Prompt写作技巧

### ✅ 好的Prompt

```
A bright modern classroom filled with natural sunlight from large windows. 
A young friendly female English teacher wearing a blue blouse stands 
confidently near a whiteboard with a warm smile. 

Teacher gesturing warmly: Good morning everyone! Welcome to our English 
lesson today! Today we are going to learn about daily greetings in English. 

Students enthusiastically: Good morning teacher!

Teacher clapping: Wonderful! Excellent pronunciation!
```

**特点**:
- ✅ 描述具体场景
- ✅ 人物特征明确
- ✅ 对话自然流畅
- ✅ 情绪表达清晰
- ✅ 长度适中（200-500字）

### ❌ 避免的Prompt

```
Teacher teaches students English.
```

**问题**:
- ❌ 太简短
- ❌ 缺少细节
- ❌ 没有对话
- ❌ 场景不明确

---

## 🎯 最佳实践

### 1. Prompt构建

**结构**:
```
[场景描述] + [人物描述] + [对话内容] + [动作/表情]
```

**示例**:
```
场景: A modern bright classroom with sunlight
人物: A friendly female teacher in blue blouse  
对话: Teacher: Good morning! Student: Good morning teacher!
动作: Teacher smiling and gesturing
```

### 2. 视频时长

- 默认：~8秒
- 适合：简短对话
- 建议：控制对话在2-3轮

### 3. 生成时间

- 正常：5-10分钟
- 高峰：10-15分钟
- 轮询间隔：10秒

### 4. 文件大小

- 一般：2-3 MB
- 分辨率：取决于Veo模型
- 格式：MP4 (H.264)

---

## 🔧 配置说明

### 环境变量 (.env)

```bash
# 数据库
DATABASE_URL=sqlite:///./storage/vidlang.db

# Redis
REDIS_URL=redis://localhost:6379/0

# Google Veo 3.1
GOOGLE_API_KEY=你的API Key
VEO_MODEL_NAME=veo-3.1-fast-generate-preview
USE_MOCK_PROVIDER=False

# 代理（如果需要）
HTTP_PROXY=http://127.0.0.1:4780
HTTPS_PROXY=http://127.0.0.1:4780
GRPC_PROXY=http://127.0.0.1:4780
```

### 切换Mock模式

**测试用Mock模式**（不调用真实API）:
```bash
# 修改.env
USE_MOCK_PROVIDER=True

# 重启服务
./stop_all.sh
./start_all.sh
```

**真实Veo 3.1模式**:
```bash
# 修改.env
USE_MOCK_PROVIDER=False

# 重启服务
./stop_all.sh
./start_all.sh
```

---

## 📊 监控和日志

### 实时监控

```bash
# Celery日志
tail -f logs/celery.log

# FastAPI日志
tail -f logs/fastapi.log
```

### 任务状态

访问：http://localhost:8000/tasks.html

状态说明：
- **PENDING**: 等待中
- **PROCESSING**: 生成中  
- **COMPLETED**: 已完成
- **FAILED**: 失败

### 检查服务

```bash
# 检查所有进程
ps aux | grep -E "celery|uvicorn|redis"

# 测试API
curl http://localhost:8000/health
```

---

## ❓ 常见问题

### Q: 任务一直PENDING？

**A**: 检查Celery是否运行
```bash
ps aux | grep celery
# 如果没有，重启
./start_all.sh
```

### Q: 生成失败：Connection refused?

**A**: 检查Redis
```bash
redis-cli ping
# 应返回：PONG
# 如果失败，启动Redis
redis-server
```

### Q: 下载的视频无法播放？

**A**: 
1. 检查文件大小（应该>1MB）
2. 查看日志是否有错误
3. 确认Mock模式是否关闭

### Q: API Key无效？

**A**:
1. 访问 https://aistudio.google.com
2. 生成新的API Key
3. 更新.env文件
4. 重启服务

### Q: 生成太慢？

**A**: 
- Google Veo正常需要5-10分钟
- 可先用Mock模式测试流程
- 检查网络连接

### Q: 代理配置？

**A**:
如果在中国，需要VPN：
```bash
# .env中设置
HTTP_PROXY=http://127.0.0.1:你的端口
HTTPS_PROXY=http://127.0.0.1:你的端口
```

---

## 🎓 示例项目

### 示例1：日常问候

```json
{
  "title": "Daily Greetings",
  "dialogue_script": "A bright classroom. Teacher: Good morning! How are you? Student: I'm fine, thank you! And you? Teacher: I'm great! Let's start our lesson.",
  "knowledge_points": "Good morning, How are you, I'm fine",
  "generation_mode": "text_only"
}
```

### 示例2：自我介绍

```json
{
  "title": "Self Introduction",
  "dialogue_script": "A modern office. Person A: Hello! My name is Tom. Nice to meet you! Person B: Hi Tom! I'm Lisa. Nice to meet you too! Tom: Where are you from? Lisa: I'm from New York.",
  "knowledge_points": "Hello, My name is, Nice to meet you, Where are you from",
  "generation_mode": "text_only"
}
```

### 示例3：购物对话

```json
{
  "title": "Shopping Conversation",
  "dialogue_script": "A bright store. Customer: Excuse me, how much is this? Clerk: It's 20 dollars. Customer: OK, I'll take it. Clerk: Thank you! Have a nice day!",
  "knowledge_points": "How much, dollars, Thank you, Have a nice day",
  "generation_mode": "text_only"
}
```

---

## 📱 技术支持

### 文档
- **API文档**: http://localhost:8000/docs
- **Google Veo**: https://ai.google.dev/gemini-api/docs/video
- **项目报告**: `SUCCESS_REPORT.md`

### 日志位置
- Celery: `logs/celery.log`
- FastAPI: `logs/fastapi.log`
- 视频输出: `storage/outputs/`

### 数据库
- 位置: `storage/vidlang.db`
- 类型: SQLite
- 查看: `sqlite3 storage/vidlang.db`

---

## 🚀 高级功能（规划中）

- [ ] 基于图片/视频的生成模式
- [ ] 批量任务处理
- [ ] 视频剪辑和后期
- [ ] 多语言支持
- [ ] 用户系统
- [ ] 云端部署

---

## 📞 获取帮助

遇到问题？

1. 查看 `SUCCESS_REPORT.md`
2. 检查日志文件
3. 访问API文档
4. 查看示例项目

---

**🎉 开始创作你的英语教学视频吧！**

