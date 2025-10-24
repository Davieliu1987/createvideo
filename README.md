# 🎬 VidLang Studio

**Google Veo 3.1 AI视频生成工具 | AI-Powered Video Generation for English Education**

<div align="center">

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Google Veo](https://img.shields.io/badge/Google%20Veo-3.1-red.svg)
![Status](https://img.shields.io/badge/status-production%20ready-success.svg)

**[English](#english) | [中文](#chinese)**

</div>

---

<a name="chinese"></a>

## 🌟 功能特性

VidLang Studio是一个基于**Google Veo 3.1**的AI视频生成工具，专为英语教学视频批量制作设计。

### ✨ 核心功能

- 🎥 **Google Veo 3.1集成** - 真实AI视频生成
- 🚀 **异步任务队列** - Celery + Redis高性能处理
- 🎨 **智能Prompt构建** - 自动优化提示词
- 📊 **项目管理** - 完整的CRUD系统
- 🎭 **资产库** - 角色和场景管理
- 🌐 **Web界面** - 友好的用户界面
- 📡 **REST API** - 完整的API文档
- 🧪 **Mock模式** - 快速测试无需API调用

### 🎯 使用场景

- 英语教学视频批量生成
- 对话场景AI视频制作
- 教育内容自动化生产
- 语言学习素材创建

---

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Redis
- Google Veo API Key

### 一键启动

```bash
# 1. 克隆项目
git clone https://github.com/Davieliu1987/createvideo.git
cd createvideo

# 2. 安装依赖
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. 配置环境
cp env.template .env
# 编辑 .env 文件，填入你的 Google API Key

# 4. 启动服务
./start_all.sh
```

### 访问界面

- 🌐 **主页**: http://localhost:8000
- 📊 **任务监控**: http://localhost:8000/tasks.html
- 📖 **API文档**: http://localhost:8000/docs

---

## 📹 创建你的第一个视频

### Web界面方式

1. 访问 http://localhost:8000/tasks.html
2. 创建项目，填写：
   - 标题：如"English Greetings Lesson"
   - 对话脚本：描述场景和对话
3. 提交任务
4. 等待5-10分钟
5. 下载生成的视频

### API调用方式

```bash
# 创建项目
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "title":"English Greetings",
    "dialogue_script":"A bright classroom. Teacher: Good morning! Student: Good morning teacher!",
    "generation_mode":"text_only"
  }'

# 提交任务
curl -X POST http://localhost:8000/api/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}'

# 查看状态
curl http://localhost:8000/api/tasks/1
```

---

## 🛠️ 技术架构

### 后端技术栈

- **FastAPI** - 现代Python Web框架
- **SQLAlchemy** - ORM数据库操作
- **Celery** - 异步任务队列
- **Redis** - 消息代理
- **SQLite** - 轻量级数据库

### AI集成

- **Google GenAI SDK** - 官方Python SDK
- **Veo 3.1 Fast Preview** - 最新AI视频模型
- **REST API轮询** - 可靠的状态管理

### 项目结构

```
createvideo/
├── app/
│   ├── providers/
│   │   ├── veo.py          # Google Veo 3.1集成
│   │   └── mock.py         # Mock测试提供者
│   ├── tasks/
│   │   └── video_generation.py  # Celery任务
│   ├── routers/
│   │   ├── tasks.py        # 任务API
│   │   ├── projects.py     # 项目API
│   │   └── assets.py       # 资产API
│   └── main.py             # FastAPI应用
├── frontend/               # Web界面
├── storage/
│   └── outputs/           # 生成的视频
└── logs/                  # 日志文件
```

---

## 📝 示例Prompt

### ✅ 优秀的Prompt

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
- ✅ 场景描述具体
- ✅ 人物特征明确
- ✅ 对话自然流畅
- ✅ 情绪表达清晰

---

## 🔧 配置说明

### 环境变量 (.env)

```bash
# Google Veo 3.1
GOOGLE_API_KEY=your_api_key_here
VEO_MODEL_NAME=veo-3.1-fast-generate-preview
USE_MOCK_PROVIDER=False

# 数据库
DATABASE_URL=sqlite:///./storage/vidlang.db

# Redis
REDIS_URL=redis://localhost:6379/0

# 代理（如果需要）
HTTP_PROXY=http://127.0.0.1:4780
HTTPS_PROXY=http://127.0.0.1:4780
```

### 获取API Key

1. 访问 [Google AI Studio](https://aistudio.google.com)
2. 创建API Key
3. 填入`.env`文件

---

## 📚 文档

- [📖 完整用户指南](FINAL_USER_GUIDE.md)
- [🎯 快速开始](QUICKSTART.md)
- [✅ 成功报告](SUCCESS_REPORT.md)
- [🏗️ 架构文档](ARCHITECTURE.md)

---

## 🎉 验证结果

### 真实生成案例

- ✅ **任务完成**: 成功生成真实AI视频
- 📦 **文件大小**: 2.4 MB
- 🎬 **视频格式**: MP4 (H.264)
- ⏱️ **生成时间**: ~5分钟
- 🎨 **质量**: 符合Veo 3.1标准

---

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

## 📄 License

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 🌐 相关链接

- [Google Veo文档](https://ai.google.dev/gemini-api/docs/video)
- [Google AI Studio](https://aistudio.google.com)
- [FastAPI文档](https://fastapi.tiangolo.com/)

---

<a name="english"></a>

## 🌟 Features (English)

VidLang Studio is an AI-powered video generation tool based on **Google Veo 3.1**, designed for batch production of English educational videos.

### ✨ Key Features

- 🎥 **Google Veo 3.1 Integration** - Real AI video generation
- 🚀 **Async Task Queue** - High-performance with Celery + Redis
- 🎨 **Smart Prompt Builder** - Auto-optimized prompts
- 📊 **Project Management** - Complete CRUD system
- 🎭 **Asset Library** - Character and scene management
- 🌐 **Web Interface** - User-friendly UI
- 📡 **REST API** - Full API documentation
- 🧪 **Mock Mode** - Fast testing without API calls

### 🎯 Use Cases

- Batch production of English teaching videos
- AI video creation for dialogue scenarios
- Automated educational content production
- Language learning material creation

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Davieliu1987/createvideo.git
cd createvideo

# Install
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure
cp env.template .env
# Edit .env with your Google API Key

# Run
./start_all.sh
```

Visit: http://localhost:8000

---

## 📖 Documentation

- [User Guide](FINAL_USER_GUIDE.md)
- [Quick Start](QUICKSTART.md)
- [Success Report](SUCCESS_REPORT.md)

---

<div align="center">

**Made with ❤️ for English Education**

**Powered by Google Veo 3.1**

[⭐ Star us on GitHub](https://github.com/Davieliu1987/createvideo) | [📝 Report Issues](https://github.com/Davieliu1987/createvideo/issues)

</div>
