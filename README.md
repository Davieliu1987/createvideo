# VidLang Studio - MVP v0.3

一个强大的英语对话视频批量生产工具，支持纯文本和基于视觉参考的视频生成。

## 核心功能

### 📦 模块一：资产库管理 (Asset Management)
- 角色管理：维护角色库，包括名称、描述、默认参考图等
- 场景管理：管理场景模板和参考素材

### 🎬 模块二：项目工作台 (Project Workbench)
- 项目创建与编辑
- AI自动生成对话脚本
- **两种生成模式**：
  - **Text-Only**: 纯文本生成，适合创意探索
  - **Based on Visual**: 基于视觉参考生成，适合定向优化
- 实时Prompt预览

### 🚀 模块三：视频生成引擎 (Generation Engine)
- 多Provider支持（Google Veo、Luma等）
- 异步任务队列
- 实时状态监控
- 自动下载和存储

## 技术架构

- **后端**: FastAPI + Python 3.10+
- **异步任务**: Celery + Redis
- **数据库**: SQLite (可升级到PostgreSQL)
- **存储**: 本地存储 (可扩展到S3/GCS)
- **视频API**: Google Generative AI (Veo)

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 到 `.env` 并填写配置：

```bash
cp .env.example .env
```

### 3. 启动服务

```bash
# 启动Redis
redis-server

# 启动Celery Worker（新终端）
celery -A app.celery_app worker --loglevel=info

# 启动FastAPI服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问应用

- 后台管理界面: http://localhost:8000
- API文档: http://localhost:8000/docs

## 项目结构

```
createvideo/
├── app/
│   ├── main.py              # FastAPI入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── celery_app.py        # Celery配置
│   ├── models/              # 数据模型
│   │   ├── asset.py
│   │   ├── project.py
│   │   └── task.py
│   ├── providers/           # 视频Provider适配器
│   │   ├── base.py
│   │   └── veo.py
│   ├── routers/             # API路由
│   │   ├── assets.py
│   │   ├── projects.py
│   │   └── tasks.py
│   ├── tasks/               # Celery任务
│   │   └── video_generation.py
│   └── utils/               # 工具函数
│       ├── prompt_builder.py
│       └── file_handler.py
├── frontend/                # 前端界面
│   ├── index.html
│   ├── assets.html
│   ├── projects.html
│   └── static/
│       ├── css/
│       └── js/
├── storage/                 # 本地文件存储
│   ├── uploads/
│   └── outputs/
├── requirements.txt
├── .env.example
└── README.md
```

## 使用指南

### 创建资产

1. 进入"资产库"页面
2. 添加角色（如Davie、Lily等）
3. 上传默认参考图片
4. 添加场景模板

### 创建项目

1. 进入"项目工作台"
2. 填写项目标题和主题关键词
3. 使用AI生成脚本或手动输入
4. 选择角色和场景
5. **选择生成模式**：
   - 纯文本生成：直接生成
   - 基于视觉参考：上传参考图/视频
6. 预览Prompt
7. 添加到生成队列

### 监控任务

1. 进入"任务队列"页面
2. 查看实时状态
3. 下载完成的视频

## API文档

### 资产管理

- `POST /api/assets/characters` - 创建角色
- `GET /api/assets/characters` - 获取角色列表
- `POST /api/assets/scenes` - 创建场景

### 项目管理

- `POST /api/projects` - 创建项目
- `GET /api/projects` - 获取项目列表
- `POST /api/projects/{id}/generate-script` - AI生成脚本
- `POST /api/projects/{id}/submit` - 提交生成任务

### 任务管理

- `GET /api/tasks` - 获取任务列表
- `GET /api/tasks/{id}` - 获取任务详情
- `GET /api/tasks/{id}/download` - 下载视频

## 开发路线图

- [x] v0.1: 基础架构和纯文本生成
- [x] v0.2: 资产库和Prompt构建
- [x] v0.3: 多模态生成（纯文本+视觉参考）
- [ ] v0.4: 批量导入和模板系统
- [ ] v0.5: 视频编辑和后处理
- [ ] v1.0: 生产环境部署

## 许可证

MIT License

