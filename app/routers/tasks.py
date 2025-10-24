"""
任务管理API路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from loguru import logger
import os

from app.database import get_db
from app.models.task import VideoTask, TaskStatus
from app.models.project import Project
from app.schemas import TaskResponse, SubmitProjectRequest, SubmitProjectResponse
from app.tasks.video_generation import generate_video_task

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.post("/submit", response_model=SubmitProjectResponse)
def submit_video_generation(request: SubmitProjectRequest, db: Session = Depends(get_db)):
    """提交视频生成任务"""
    try:
        # 验证项目存在
        project = db.query(Project).filter(Project.id == request.project_id).first()
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {request.project_id} not found"
            )
        
        # 检查是否已有pending/processing的任务
        existing_task = db.query(VideoTask).filter(
            VideoTask.project_id == request.project_id,
            VideoTask.status.in_([TaskStatus.PENDING, TaskStatus.PROCESSING])
        ).first()
        
        if existing_task:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Project {request.project_id} already has a task in progress"
            )
        
        # 提交Celery任务
        try:
            celery_result = generate_video_task.delay(request.project_id)
            celery_task_id = celery_result.id
        except Exception as celery_error:
            # 检测Redis连接错误
            error_msg = str(celery_error)
            if "Connection refused" in error_msg or "Error 61" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail={
                        "error": "Redis服务未运行",
                        "message": "视频生成功能需要Redis服务支持。请先启动Redis服务。",
                        "solution": [
                            "方式1: 安装并启动Redis",
                            "  brew install redis",
                            "  brew services start redis",
                            "",
                            "方式2: 使用Docker运行Redis",
                            "  docker run -d --name vidlang-redis -p 6379:6379 redis:7-alpine",
                            "",
                            "方式3: 手动启动Redis",
                            "  redis-server"
                        ],
                        "docs": "查看 STARTUP_SUCCESS.md 获取详细指导"
                    }
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Celery任务提交失败: {error_msg}"
                )
        
        # 获取创建的任务记录（由Celery任务创建）
        # 这里我们先创建一个占位记录
        task = VideoTask(
            project_id=request.project_id,
            celery_task_id=celery_task_id,
            provider_name="veo",
            status=TaskStatus.PENDING,
            progress=0
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        logger.info(f"Submitted video generation task for project {request.project_id}: {celery_task_id}")
        
        return SubmitProjectResponse(
            task_id=task.id,
            celery_task_id=celery_task_id,
            message="Video generation task submitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit task: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("", response_model=List[TaskResponse])
def list_tasks(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: Session = Depends(get_db)
):
    """获取任务列表"""
    query = db.query(VideoTask).order_by(VideoTask.created_at.desc())
    
    if status_filter:
        try:
            status_enum = TaskStatus(status_filter)
            query = query.filter(VideoTask.status == status_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}"
            )
    
    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """获取单个任务详情"""
    task = db.query(VideoTask).filter(VideoTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found"
        )
    return task


@router.get("/{task_id}/download")
def download_video(task_id: int, db: Session = Depends(get_db)):
    """下载生成的视频"""
    task = db.query(VideoTask).filter(VideoTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found"
        )
    
    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Task is not completed yet. Current status: {task.status}"
        )
    
    if not task.output_video_url or not os.path.exists(task.output_video_url):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video file not found"
        )
    
    return FileResponse(
        path=task.output_video_url,
        media_type="video/mp4",
        filename=f"video_task_{task_id}.mp4"
    )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """删除任务记录"""
    task = db.query(VideoTask).filter(VideoTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found"
        )
    
    # 删除输出文件（如果存在）
    if task.output_video_url and os.path.exists(task.output_video_url):
        try:
            os.remove(task.output_video_url)
            logger.info(f"Deleted output video: {task.output_video_url}")
        except Exception as e:
            logger.warning(f"Failed to delete output video: {str(e)}")
    
    db.delete(task)
    db.commit()
    logger.info(f"Deleted task: {task_id}")

