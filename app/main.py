"""
FastAPI主应用
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from loguru import logger

from app.config import settings
from app.database import init_db
from app.routers import assets, projects, tasks

# 配置日志
logger.add("logs/vidlang.log", rotation="500 MB", retention="10 days")

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="英语对话视频批量生产工具",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(assets.router)
app.include_router(projects.router)
app.include_router(tasks.router)

# 挂载静态文件
if os.path.exists("frontend/static"):
    app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

# 挂载存储文件（用于预览）
if os.path.exists(settings.STORAGE_PATH):
    app.mount("/storage", StaticFiles(directory=settings.STORAGE_PATH), name="storage")


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # 初始化数据库
    init_db()
    logger.info("Database initialized")
    
    # 确保存储目录存在
    os.makedirs(settings.STORAGE_PATH, exist_ok=True)
    os.makedirs(settings.UPLOAD_PATH, exist_ok=True)
    os.makedirs(settings.OUTPUT_PATH, exist_ok=True)
    os.makedirs(os.path.join(settings.STORAGE_PATH, "temp"), exist_ok=True)
    logger.info("Storage directories created")
    
    logger.info(f"Application started successfully on http://localhost:8000")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("Shutting down application")


@app.get("/", response_class=HTMLResponse)
async def root():
    """首页"""
    try:
        with open("frontend/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(content="""
        <html>
            <head><title>VidLang Studio</title></head>
            <body>
                <h1>VidLang Studio v0.3</h1>
                <p>Welcome! Frontend files not found. Please check installation.</p>
                <p><a href="/docs">API Documentation</a></p>
            </body>
        </html>
        """)


@app.get("/assets.html", response_class=HTMLResponse)
async def assets_page():
    """资产库页面"""
    try:
        with open("frontend/assets.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Page not found</h1>", status_code=404)


@app.get("/projects.html", response_class=HTMLResponse)
async def projects_page():
    """项目工作台页面"""
    try:
        with open("frontend/projects.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Page not found</h1>", status_code=404)


@app.get("/tasks.html", response_class=HTMLResponse)
async def tasks_page():
    """任务队列页面"""
    try:
        with open("frontend/tasks.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Page not found</h1>", status_code=404)


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

