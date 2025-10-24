"""
项目模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.sql import func
from app.database import Base
import enum


class GenerationMode(str, enum.Enum):
    """生成模式枚举"""
    TEXT_ONLY = "text_only"
    BASED_ON_VISUAL = "based_on_visual"


class Project(Base):
    """项目模型"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    topic_keyword = Column(String(100), nullable=True)
    
    # 脚本内容
    dialogue_script = Column(Text, nullable=False)
    knowledge_points = Column(Text, nullable=True)
    
    # 角色和场景
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=True)
    scene_id = Column(Integer, ForeignKey("scenes.id"), nullable=True)
    
    # 生成模式
    generation_mode = Column(
        SQLEnum(GenerationMode),
        default=GenerationMode.TEXT_ONLY,
        nullable=False
    )
    base_visual_asset_url = Column(String(500), nullable=True)
    
    # 构建的Prompt
    final_prompt = Column(Text, nullable=True)
    
    # 元数据
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Project(id={self.id}, title='{self.title}')>"

