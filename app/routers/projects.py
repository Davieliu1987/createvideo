"""
项目管理API路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from loguru import logger

from app.database import get_db
from app.models.project import Project
from app.schemas import (
    ProjectCreate, ProjectResponse, ProjectUpdate,
    GenerateScriptRequest, GenerateScriptResponse
)
from app.tasks.video_generation import generate_script_task
from app.utils.file_handler import save_upload_file
from app.config import settings

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """创建项目"""
    try:
        db_project = Project(**project.model_dump())
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"Created project: {db_project.title} (ID: {db_project.id})")
        return db_project
        
    except Exception as e:
        logger.error(f"Failed to create project: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("", response_model=List[ProjectResponse])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """获取项目列表"""
    projects = db.query(Project).order_by(Project.created_at.desc()).offset(skip).limit(limit).all()
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """获取单个项目"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """更新项目"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    try:
        # 更新字段
        for field, value in project_update.model_dump(exclude_unset=True).items():
            setattr(project, field, value)
        
        db.commit()
        db.refresh(project)
        
        logger.info(f"Updated project: {project_id}")
        return project
        
    except Exception as e:
        logger.error(f"Failed to update project: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """删除项目"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    db.delete(project)
    db.commit()
    logger.info(f"Deleted project: {project_id}")


@router.post("/{project_id}/upload-visual")
def upload_visual_reference(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传项目视觉参考"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    try:
        # 保存文件
        file_content = file.file.read()
        file_path = save_upload_file(file_content, file.filename, settings.UPLOAD_PATH)
        
        # 更新项目
        project.base_visual_asset_url = file_path
        db.commit()
        
        logger.info(f"Uploaded visual reference for project {project_id}: {file_path}")
        
        return {
            "project_id": project_id,
            "visual_url": file_path,
            "message": "Visual reference uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Failed to upload visual reference: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/generate-script", response_model=GenerateScriptResponse)
async def generate_script(request: GenerateScriptRequest):
    """AI生成脚本"""
    try:
        logger.info(f"Generating script for: {request.topic_keyword}")
        
        # 调用Celery任务（同步获取结果，用于演示）
        result = generate_script_task.delay(request.topic_keyword)
        # 等待结果（实际生产环境可能需要异步处理）
        script_data = result.get(timeout=30)
        
        return script_data
        
    except Exception as e:
        logger.error(f"Failed to generate script: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

