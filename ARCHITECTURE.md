# VidLang Studio - 技术架构文档

## 系统架构概览

```
┌────────────────────────────────────────────────────────────────┐
│                         用户界面层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  首页    │  │ 资产库   │  │项目工作台 │  │ 任务队列 │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
└───────┼─────────────┼─────────────┼─────────────┼──────────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────────────┐
│                      API接口层 (FastAPI)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Assets Router│  │Project Router│  │ Tasks Router │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
└─────────┼──────────────────┼──────────────────┼────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌────────────────────────────────────────────────────────────────┐
│                      业务逻辑层                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Prompt Builder│  │ File Handler│  │Script Generator        │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────────────────────────────────────────┘
          │                  │                  │
          └──────────────────┴──────────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────────────┐
│                    异步任务层 (Celery)                          │
│  ┌────────────────────────────────────────────────────┐        │
│  │            Video Generation Task                   │        │
│  │  1. 构建Prompt                                      │        │
│  │  2. 处理视觉参考                                    │        │
│  │  3. 调用Provider API                                │        │
│  │  4. 轮询任务状态                                    │        │
│  │  5. 下载和存储视频                                  │        │
│  └───────────────────┬────────────────────────────────┘        │
└────────────────────────┼───────────────────────────────────────┘
                          │
          ┌───────────────┴───────────────┐
          │                               │
          ▼                               ▼
┌─────────────────┐           ┌─────────────────────┐
│  Redis (Queue)  │           │ Provider Adapters   │
│  - Task Queue   │           │  - Veo Provider     │
│  - Result Store │           │  - (Luma, Runway...) │
└─────────────────┘           └──────────┬──────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │ External Video APIs │
                              │  - Google Veo       │
                              │  - OpenAI (Script)  │
                              └─────────────────────┘
          │
          ▼
┌─────────────────┐
│  Database       │
│  - Characters   │
│  - Scenes       │
│  - Projects     │
│  - Tasks        │
└─────────────────┘
```

## 核心模块详解

### 1. 数据模型层 (app/models/)

#### Character (角色)
```python
- id: 主键
- name: 角色名称
- description: 描述
- default_prompt: 默认Prompt
- reference_image_url: 参考图URL
```

#### Scene (场景)
```python
- id: 主键
- name: 场景名称
- description: 描述
- default_prompt: 默认Prompt
- reference_image_url: 参考图URL
```

#### Project (项目)
```python
- id: 主键
- title: 项目标题
- topic_keyword: 主题关键词
- dialogue_script: 对话脚本
- knowledge_points: 知识点
- character_id: 关联角色
- scene_id: 关联场景
- generation_mode: 生成模式 (text_only | based_on_visual)
- base_visual_asset_url: 视觉参考URL
- final_prompt: 构建的最终Prompt
```

#### VideoTask (视频任务)
```python
- id: 主键
- project_id: 关联项目
- celery_task_id: Celery任务ID
- provider_job_id: Provider任务ID
- provider_name: Provider名称
- status: 任务状态 (pending | processing | completed | failed)
- progress: 进度 (0-100)
- output_video_url: 输出视频URL
- error_message: 错误信息
```

### 2. Provider适配器模式 (app/providers/)

#### 基类: BaseVideoProvider
```python
class BaseVideoProvider(ABC):
    @abstractmethod
    def start_generation_task(text_prompt, reference_visual_path=None) -> str:
        """启动生成任务，返回任务ID"""
        
    @abstractmethod
    def check_task_status(operation_name) -> dict:
        """检查任务状态"""
        
    @abstractmethod
    def download_video(video_url, output_path) -> str:
        """下载视频"""
```

#### Veo Provider实现
```python
class VeoProvider(BaseVideoProvider):
    - 使用 google.generativeai SDK
    - 支持文本和视觉参考输入
    - 异步任务轮询机制
    - 自动文件上传和下载
```

**扩展性**: 可轻松添加其他Provider（Luma、Runway等）

### 3. Celery异步任务 (app/tasks/)

#### generate_video_task
主要流程：
```
1. 获取项目和资产信息
2. 构建文本Prompt
3. 处理视觉参考（如有）
   - 下载URL到本地
   - 或使用本地路径
4. 初始化Provider
5. 启动生成任务
6. 轮询任务状态
   - 间隔: 10秒（可配置）
   - 最大尝试: 360次（1小时）
7. 下载生成的视频
8. 更新数据库状态
9. 清理临时文件
```

#### generate_script_task
AI脚本生成任务（可扩展对接OpenAI）

### 4. API接口设计

#### Assets API (/api/assets/)
- `POST /characters` - 创建角色
- `GET /characters` - 获取角色列表
- `GET /characters/{id}` - 获取角色详情
- `DELETE /characters/{id}` - 删除角色
- `POST /characters/{id}/upload-image` - 上传角色参考图
- 场景API类似

#### Projects API (/api/projects/)
- `POST /` - 创建项目
- `GET /` - 获取项目列表
- `GET /{id}` - 获取项目详情
- `PUT /{id}` - 更新项目
- `DELETE /{id}` - 删除项目
- `POST /{id}/upload-visual` - 上传视觉参考
- `POST /generate-script` - AI生成脚本

#### Tasks API (/api/tasks/)
- `POST /submit` - 提交生成任务
- `GET /` - 获取任务列表（支持状态筛选）
- `GET /{id}` - 获取任务详情
- `GET /{id}/download` - 下载视频
- `DELETE /{id}` - 删除任务

### 5. 前端架构

#### 技术栈
- **原生HTML/CSS/JavaScript** - 无框架依赖
- **Fetch API** - HTTP请求
- **模态框** - 弹窗交互
- **实时刷新** - 任务状态轮询

#### 页面结构
```
frontend/
├── index.html          # 首页仪表盘
├── assets.html         # 资产库管理
├── projects.html       # 项目工作台
├── tasks.html          # 任务队列
└── static/
    ├── css/
    │   └── style.css   # 统一样式
    └── js/
        ├── assets.js   # 资产管理逻辑
        ├── projects.js # 项目管理逻辑
        └── tasks.js    # 任务管理逻辑
```

## 数据流示例

### 纯文本生成流程

```
用户输入 → 创建项目 → 构建Prompt → 提交Celery任务
    ↓
Celery Worker接收
    ↓
调用VeoProvider.start_generation_task(text_prompt)
    ↓
Google Veo API处理
    ↓
轮询检查状态（每10秒）
    ↓
完成 → 下载视频 → 更新数据库 → 用户下载
```

### 基于视觉参考流程

```
用户上传参考图 → 保存到storage/uploads/
    ↓
创建项目（记录base_visual_asset_url）
    ↓
提交任务
    ↓
Celery Worker: 下载参考图到临时目录
    ↓
VeoProvider.start_generation_task(text_prompt, visual_path)
    ↓
上传到Google File API
    ↓
发起生成请求（text + visual）
    ↓
轮询 → 完成 → 下载 → 清理临时文件
```

## 配置管理

### 环境变量 (.env)
```python
class Settings(BaseSettings):
    # API密钥
    GOOGLE_API_KEY: str
    OPENAI_API_KEY: str
    
    # 数据库
    DATABASE_URL: str
    
    # 存储
    STORAGE_PATH: str
    UPLOAD_PATH: str
    OUTPUT_PATH: str
    
    # 任务配置
    TASK_POLL_INTERVAL: int
    MAX_POLL_ATTEMPTS: int
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
```

## 安全考虑

1. **文件上传**: 
   - 类型验证（accept属性）
   - 大小限制（MAX_UPLOAD_SIZE）
   - 唯一文件名（UUID）

2. **API访问**:
   - CORS配置（ALLOWED_ORIGINS）
   - 输入验证（Pydantic）

3. **路径安全**:
   - 文件路径限制在storage目录
   - .gitignore忽略上传文件

4. **密钥管理**:
   - 环境变量存储
   - .env不提交到Git

## 性能优化

### 当前设计
- SQLite（开发）
- 本地存储
- 单Worker

### 生产优化建议
```
1. 数据库升级
   SQLite → PostgreSQL/MySQL

2. 存储升级
   本地 → S3/GCS/OSS

3. 任务并发
   单Worker → 多Worker
   celery worker --concurrency=8

4. 缓存层
   添加Redis缓存
   - 资产列表缓存
   - Prompt模板缓存

5. 负载均衡
   Nginx → 多个FastAPI实例

6. CDN
   静态文件和视频CDN分发
```

## 可扩展性

### 1. 添加新的Video Provider

```python
# app/providers/luma.py
class LumaProvider(BaseVideoProvider):
    def start_generation_task(self, text_prompt, reference_visual_path=None):
        # 实现Luma API调用
        pass
    
    def check_task_status(self, operation_name):
        # 实现状态检查
        pass
    
    def download_video(self, video_url, output_path):
        # 实现下载逻辑
        pass
```

### 2. 添加新的脚本生成器

```python
# app/utils/script_generators.py
class OpenAIScriptGenerator:
    def generate(self, topic: str) -> dict:
        # 调用OpenAI API
        pass

class ClaudeScriptGenerator:
    def generate(self, topic: str) -> dict:
        # 调用Claude API
        pass
```

### 3. 批量处理功能

```python
# app/routers/batch.py
@router.post("/batch/submit")
async def submit_batch_tasks(projects: List[int]):
    """批量提交项目到任务队列"""
    pass
```

## 监控和日志

### 日志位置
```
logs/
├── vidlang.log    # FastAPI主日志
├── celery.log     # Celery Worker日志
├── access.log     # 访问日志（Gunicorn）
└── error.log      # 错误日志（Gunicorn）
```

### 监控工具
```bash
# Celery Flower
celery -A app.celery_app flower

# 健康检查端点
GET /health
```

## 测试策略

### 单元测试
```python
# tests/test_providers.py
def test_veo_provider_initialization()
def test_prompt_builder()
def test_file_handler()
```

### 集成测试
```python
# tests/test_api.py
def test_create_character_api()
def test_submit_task_workflow()
```

### E2E测试
```python
# tests/test_e2e.py
def test_complete_video_generation_flow()
```

## 部署架构

### Docker Compose
```yaml
services:
  - redis: 任务队列
  - api: FastAPI服务
  - celery: Worker进程
  - nginx: 反向代理（可选）
```

### Kubernetes（可选）
```
- Deployment: API服务
- Deployment: Celery Workers
- StatefulSet: Redis
- PVC: 持久化存储
- Service: 负载均衡
```

## 技术栈总结

| 层次 | 技术选型 | 说明 |
|------|---------|------|
| 前端 | HTML/CSS/JS | 轻量级，无构建步骤 |
| API | FastAPI | 现代、快速、异步 |
| 异步任务 | Celery + Redis | 成熟的任务队列 |
| 数据库 | SQLite/PostgreSQL | 灵活切换 |
| ORM | SQLAlchemy | 强大的ORM |
| 视频API | Google Veo | 最新视频生成技术 |
| 部署 | Docker/Systemd | 灵活部署选项 |

---

**架构设计原则**: 
- ✅ 模块化
- ✅ 可扩展
- ✅ 易维护
- ✅ 高性能
- ✅ 生产就绪

