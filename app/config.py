"""
应用配置管理
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用信息
    APP_NAME: str = "VidLang Studio"
    APP_VERSION: str = "0.3.0"
    DEBUG: bool = True
    
    # 数据库
    DATABASE_URL: str = "sqlite:///./vidlang.db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 文件存储
    STORAGE_PATH: str = "./storage"
    UPLOAD_PATH: str = "./storage/uploads"
    OUTPUT_PATH: str = "./storage/outputs"
    MAX_UPLOAD_SIZE: int = 100  # MB
    
    # Google Generative AI
    GOOGLE_API_KEY: str = ""
    VEO_MODEL_NAME: str = "veo-2.0-flash-generate-001"
    
    # 测试模式（当网络无法访问Google时使用）
    USE_MOCK_PROVIDER: bool = False  # 设置为True启用测试模式
    
    # 生成配置
    DEFAULT_ASPECT_RATIO: str = "16:9"
    DEFAULT_DURATION: int = 5
    DEFAULT_FPS: int = 24
    
    # OpenAI (脚本生成)
    OPENAI_API_KEY: str = ""
    SCRIPT_GENERATION_MODEL: str = "gpt-4-turbo-preview"
    
    # 安全
    SECRET_KEY: str = "change_this_in_production"
    ALLOWED_ORIGINS: str = "http://localhost:8000,http://localhost:3000"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    CELERY_TASK_TRACK_STARTED: bool = True
    CELERY_TASK_TIME_LIMIT: int = 3600
    
    # 轮询配置
    TASK_POLL_INTERVAL: int = 10
    MAX_POLL_ATTEMPTS: int = 360
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """获取允许的CORS源列表"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()

