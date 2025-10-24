# VidLang Studio - 部署指南

## 目录

1. [系统要求](#系统要求)
2. [快速开始](#快速开始)
3. [详细安装步骤](#详细安装步骤)
4. [配置说明](#配置说明)
5. [启动服务](#启动服务)
6. [生产环境部署](#生产环境部署)
7. [故障排查](#故障排查)

---

## 系统要求

### 必需环境

- **Python**: 3.10 或更高版本
- **Redis**: 6.0 或更高版本
- **存储空间**: 至少 10GB（用于视频存储）

### 推荐配置

- **CPU**: 4核心或更多
- **内存**: 8GB 或更多
- **网络**: 稳定的互联网连接（用于API调用）

---

## 快速开始

### macOS

```bash
# 1. 克隆项目（如果需要）
cd /path/to/createvideo

# 2. 安装Redis
brew install redis
brew services start redis

# 3. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填写必要的API密钥

# 6. 启动服务
chmod +x start.sh
./start.sh
```

### Linux (Ubuntu/Debian)

```bash
# 1. 安装Redis
sudo apt update
sudo apt install redis-server
sudo systemctl start redis
sudo systemctl enable redis

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑配置文件

# 5. 启动服务
chmod +x start.sh
./start.sh
```

---

## 详细安装步骤

### 1. Python环境设置

```bash
# 检查Python版本
python3 --version  # 应该 >= 3.10

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 升级pip
pip install --upgrade pip
```

### 2. 安装依赖

```bash
# 安装所有依赖
pip install -r requirements.txt

# 验证安装
python -c "import fastapi, celery, google.generativeai; print('依赖安装成功')"
```

### 3. Redis设置

**macOS (Homebrew):**
```bash
brew install redis
brew services start redis

# 测试连接
redis-cli ping  # 应返回 PONG
```

**Ubuntu/Debian:**
```bash
sudo apt install redis-server
sudo systemctl start redis
sudo systemctl enable redis

# 测试连接
redis-cli ping
```

**Docker (可选):**
```bash
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

---

## 配置说明

### 环境变量配置

复制 `.env.example` 到 `.env` 并配置：

```bash
cp .env.example .env
```

**必需配置项：**

```env
# Google Generative AI (Veo)
GOOGLE_API_KEY=your_google_api_key_here

# OpenAI (用于脚本生成，可选)
OPENAI_API_KEY=your_openai_api_key_here
```

**可选配置项：**

```env
# 数据库路径
DATABASE_URL=sqlite:///./vidlang.db

# Redis连接
REDIS_URL=redis://localhost:6379/0

# 存储路径
STORAGE_PATH=./storage
UPLOAD_PATH=./storage/uploads
OUTPUT_PATH=./storage/outputs

# 生成配置
DEFAULT_ASPECT_RATIO=16:9
DEFAULT_DURATION=5
DEFAULT_FPS=24

# 任务超时设置
CELERY_TASK_TIME_LIMIT=3600
TASK_POLL_INTERVAL=10
MAX_POLL_ATTEMPTS=360
```

### 获取API密钥

#### Google Generative AI (Veo)

1. 访问 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 登录Google账号
3. 创建API密钥
4. 复制密钥到 `.env` 文件的 `GOOGLE_API_KEY`

#### OpenAI (可选)

1. 访问 [OpenAI Platform](https://platform.openai.com/api-keys)
2. 登录账号
3. 创建API密钥
4. 复制密钥到 `.env` 文件的 `OPENAI_API_KEY`

---

## 启动服务

### 使用启动脚本（推荐）

```bash
chmod +x start.sh
./start.sh
```

### 手动启动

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

### 访问应用

- **前端界面**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

---

## 生产环境部署

### 1. 使用Gunicorn + Nginx

**安装Gunicorn:**
```bash
pip install gunicorn
```

**启动命令:**
```bash
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log
```

**Nginx配置示例:**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/createvideo/frontend/static;
    }

    location /storage {
        alias /path/to/createvideo/storage;
    }
}
```

### 2. 使用Systemd服务

**创建服务文件:** `/etc/systemd/system/vidlang-api.service`

```ini
[Unit]
Description=VidLang Studio API
After=network.target redis.service

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/createvideo
Environment="PATH=/path/to/createvideo/venv/bin"
ExecStart=/path/to/createvideo/venv/bin/gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Celery Worker服务:** `/etc/systemd/system/vidlang-celery.service`

```ini
[Unit]
Description=VidLang Studio Celery Worker
After=network.target redis.service

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/createvideo
Environment="PATH=/path/to/createvideo/venv/bin"
ExecStart=/path/to/createvideo/venv/bin/celery -A app.celery_app worker --loglevel=info
Restart=always

[Install]
WantedBy=multi-user.target
```

**启用服务:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable vidlang-api vidlang-celery
sudo systemctl start vidlang-api vidlang-celery
```

### 3. 使用Docker（推荐生产环境）

**创建Dockerfile:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建存储目录
RUN mkdir -p storage/uploads storage/outputs storage/temp logs

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml:**

```yaml
version: '3.8'

services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./storage:/app/storage
      - ./logs:/app/logs
    depends_on:
      - redis

  celery:
    build: .
    command: celery -A app.celery_app worker --loglevel=info
    env_file:
      - .env
    volumes:
      - ./storage:/app/storage
      - ./logs:/app/logs
    depends_on:
      - redis

volumes:
  redis_data:
```

**启动:**
```bash
docker-compose up -d
```

---

## 故障排查

### Redis连接失败

**问题**: `Error connecting to Redis`

**解决**:
```bash
# 检查Redis是否运行
redis-cli ping

# 如果未运行，启动Redis
# macOS:
brew services start redis
# Linux:
sudo systemctl start redis
```

### Celery Worker无法启动

**问题**: Celery连接失败

**解决**:
1. 检查Redis连接
2. 确认环境变量 `CELERY_BROKER_URL` 正确
3. 查看日志: `logs/celery.log`

### Google API调用失败

**问题**: `401 Unauthorized` 或 `API key not valid`

**解决**:
1. 检查 `.env` 中的 `GOOGLE_API_KEY` 是否正确
2. 验证API密钥是否有效
3. 确认已启用Generative AI API

### 视频生成超时

**问题**: 任务一直处于 `processing` 状态

**解决**:
1. 检查网络连接
2. 增加 `MAX_POLL_ATTEMPTS` 值
3. 查看Celery日志: `logs/celery.log`

### 端口被占用

**问题**: `Address already in use`

**解决**:
```bash
# 查找占用端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>

# 或使用其他端口
uvicorn app.main:app --port 8001
```

---

## 日志查看

```bash
# FastAPI日志
tail -f logs/vidlang.log

# Celery日志
tail -f logs/celery.log

# 访问日志（如果使用Gunicorn）
tail -f logs/access.log
```

---

## 备份与恢复

### 备份数据库

```bash
# SQLite
cp vidlang.db vidlang.db.backup

# 或使用日期标记
cp vidlang.db "vidlang_$(date +%Y%m%d).db"
```

### 备份存储文件

```bash
tar -czf storage_backup.tar.gz storage/
```

---

## 性能优化建议

1. **使用PostgreSQL替代SQLite**（生产环境）
2. **配置CDN**用于静态文件和视频分发
3. **使用对象存储**（S3/GCS）替代本地存储
4. **增加Celery Worker数量**以提高并发处理能力
5. **配置Redis持久化**以防止任务丢失

---

## 联系与支持

如有问题，请查看：
- API文档: http://localhost:8000/docs
- 项目README: [README.md](README.md)
- 日志文件: `logs/` 目录

---

**祝您使用愉快！🎬**

