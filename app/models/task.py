"""
视频生成任务模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.sql import func
from app.database import Base
import enum


class TaskStatus(str, enum.Enum):
    """任务状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class VideoTask(Base):
    """视频生成任务模型"""
    __tablename__ = "video_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    
    # 任务信息
    celery_task_id = Column(String(100), unique=True, nullable=True, index=True)
    provider_job_id = Column(String(200), nullable=True)
    provider_name = Column(String(50), default="veo", nullable=False)
    
    # 状态
    status = Column(
        SQLEnum(TaskStatus),
        default=TaskStatus.PENDING,
        nullable=False,
        index=True
    )
    progress = Column(Integer, default=0)  # 0-100
    
    # 结果
    output_video_url = Column(String(500), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # 元数据
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<VideoTask(id={self.id}, project_id={self.project_id}, status='{self.status}')>"

