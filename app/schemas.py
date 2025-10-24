"""
Pydantic模型（请求/响应模式）
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.project import GenerationMode
from app.models.task import TaskStatus


# ===== 资产相关 =====

class CharacterBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    default_prompt: Optional[str] = None
    reference_image_url: Optional[str] = None


class CharacterCreate(CharacterBase):
    pass


class CharacterResponse(CharacterBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SceneBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    default_prompt: Optional[str] = None
    reference_image_url: Optional[str] = None


class SceneCreate(SceneBase):
    pass


class SceneResponse(SceneBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ===== 项目相关 =====

class ProjectBase(BaseModel):
    title: str = Field(..., max_length=200)
    topic_keyword: Optional[str] = Field(None, max_length=100)
    dialogue_script: str
    knowledge_points: Optional[str] = None
    character_id: Optional[int] = None
    scene_id: Optional[int] = None
    generation_mode: GenerationMode = GenerationMode.TEXT_ONLY
    base_visual_asset_url: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    topic_keyword: Optional[str] = None
    dialogue_script: Optional[str] = None
    knowledge_points: Optional[str] = None
    character_id: Optional[int] = None
    scene_id: Optional[int] = None
    generation_mode: Optional[GenerationMode] = None
    base_visual_asset_url: Optional[str] = None


class ProjectResponse(ProjectBase):
    id: int
    final_prompt: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class GenerateScriptRequest(BaseModel):
    topic_keyword: str = Field(..., max_length=200)


class GenerateScriptResponse(BaseModel):
    dialogue_script: str
    knowledge_points: str


# ===== 任务相关 =====

class TaskResponse(BaseModel):
    id: int
    project_id: int
    celery_task_id: Optional[str] = None
    provider_job_id: Optional[str] = None
    provider_name: str
    status: TaskStatus
    progress: int
    output_video_url: Optional[str] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubmitProjectRequest(BaseModel):
    project_id: int


class SubmitProjectResponse(BaseModel):
    task_id: int
    celery_task_id: str
    message: str

