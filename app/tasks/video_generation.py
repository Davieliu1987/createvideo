"""
视频生成任务
"""
import os
import time
import uuid
from datetime import datetime
from loguru import logger

from app.celery_app import celery_app
from app.config import settings
from app.database import SessionLocal
from app.models.project import Project
from app.models.task import VideoTask, TaskStatus
from app.models.asset import Character, Scene
from app.providers.veo import VeoProvider
from app.providers.mock import MockProvider
from app.utils.prompt_builder import build_video_prompt, get_visual_reference_path
from app.utils.file_handler import download_file_from_url, cleanup_temp_file


@celery_app.task(bind=True, name="vidlang.generate_video")
def generate_video_task(self, project_id: int):
    """
    视频生成主任务
    
    Args:
        project_id: 项目ID
    """
    db = SessionLocal()
    task_record = None
    
    try:
        logger.info(f"Starting video generation for project {project_id}")
        
        # 1. 获取项目信息
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        # 2. 获取或创建任务记录
        task_record = db.query(VideoTask).filter(
            VideoTask.celery_task_id == self.request.id
        ).first()
        
        if not task_record:
            # 如果不存在，创建新的任务记录
            task_record = VideoTask(
                project_id=project_id,
                celery_task_id=self.request.id,
                provider_name="veo",
                status=TaskStatus.PENDING,
                started_at=datetime.utcnow()
            )
            db.add(task_record)
        else:
            # 如果已存在，更新状态
            task_record.status = TaskStatus.PROCESSING
            task_record.started_at = datetime.utcnow()
        
        db.commit()
        
        # 3. 获取相关资产
        character = None
        scene = None
        if project.character_id:
            character = db.query(Character).filter(Character.id == project.character_id).first()
        if project.scene_id:
            scene = db.query(Scene).filter(Scene.id == project.scene_id).first()
        
        # 4. 构建文本Prompt
        text_prompt = build_video_prompt(project, character, scene)
        logger.info(f"Built prompt: {text_prompt[:200]}...")
        
        # 保存构建的Prompt
        project.final_prompt = text_prompt
        db.commit()
        
        # 5. 获取视觉参考路径
        visual_reference_url = get_visual_reference_path(project, character)
        visual_local_path = None
        
        if visual_reference_url:
            logger.info(f"Visual reference mode: {visual_reference_url}")
            # 如果是URL，下载到本地临时文件
            if visual_reference_url.startswith(("http://", "https://")):
                temp_filename = f"temp_{uuid.uuid4()}{os.path.splitext(visual_reference_url)[1]}"
                visual_local_path = os.path.join(settings.STORAGE_PATH, "temp", temp_filename)
                os.makedirs(os.path.dirname(visual_local_path), exist_ok=True)
                download_file_from_url(visual_reference_url, visual_local_path)
            else:
                # 如果是本地路径，直接使用
                visual_local_path = visual_reference_url
        
        # 6. 初始化Provider并启动生成任务
        # 根据配置选择Provider（测试模式或真实模式）
        if settings.USE_MOCK_PROVIDER:
            logger.info("Using MockProvider (Test Mode)")
            provider = MockProvider(
                api_key="mock",
                model_name="mock-model",
                generation_config={}
            )
        else:
            logger.info("Using VeoProvider (Production Mode)")
            provider = VeoProvider(
                api_key=settings.GOOGLE_API_KEY,
                model_name=settings.VEO_MODEL_NAME,
                generation_config={}  # 使用默认配置
            )
        
        # 更新状态为处理中
        task_record.status = TaskStatus.PROCESSING
        task_record.progress = 10
        db.commit()
        
        # 启动生成任务
        provider_job_id = provider.start_generation_task(
            text_prompt=text_prompt,
            reference_visual_path=visual_local_path
        )
        
        task_record.provider_job_id = provider_job_id
        task_record.progress = 20
        db.commit()
        
        logger.info(f"Provider task started: {provider_job_id}")
        
        # 7. 轮询任务状态
        poll_count = 0
        max_polls = settings.MAX_POLL_ATTEMPTS
        poll_interval = settings.TASK_POLL_INTERVAL
        
        while poll_count < max_polls:
            time.sleep(poll_interval)
            poll_count += 1
            
            logger.info(f"Polling attempt {poll_count}/{max_polls}")
            
            # 检查任务状态
            status_result = provider.check_task_status(provider_job_id)
            
            # 更新进度
            task_record.progress = status_result.get("progress", 50)
            db.commit()
            
            if status_result["status"] == "completed":
                logger.info("Video generation completed!")
                
                video_url = status_result.get("video_url")
                if not video_url:
                    raise ValueError("No video URL in completed response")
                
                # 8. 下载视频
                output_filename = f"video_{project_id}_{uuid.uuid4()}.mp4"
                output_path = os.path.join(settings.OUTPUT_PATH, output_filename)
                os.makedirs(settings.OUTPUT_PATH, exist_ok=True)
                
                logger.info(f"Downloading video to: {output_path}")
                provider.download_video(video_url, output_path)
                
                # 9. 更新任务记录
                task_record.status = TaskStatus.COMPLETED
                task_record.progress = 100
                task_record.output_video_url = output_path
                task_record.completed_at = datetime.utcnow()
                db.commit()
                
                logger.info(f"Task completed successfully: {output_path}")
                break
                
            elif status_result["status"] == "failed":
                error_msg = status_result.get("error", "Unknown error")
                raise Exception(f"Provider task failed: {error_msg}")
            
            else:
                logger.info(f"Task still processing... Progress: {status_result['progress']}%")
        
        else:
            # 超时
            raise TimeoutError(f"Task polling timeout after {max_polls} attempts")
        
        # 10. 清理临时文件
        if visual_local_path and visual_local_path.startswith(settings.STORAGE_PATH):
            cleanup_temp_file(visual_local_path)
        
        return {
            "task_id": task_record.id,
            "status": "completed",
            "output_path": task_record.output_video_url
        }
        
    except Exception as e:
        logger.error(f"Video generation failed: {str(e)}", exc_info=True)
        
        # 更新任务状态为失败
        if task_record:
            task_record.status = TaskStatus.FAILED
            task_record.error_message = str(e)
            task_record.completed_at = datetime.utcnow()
            db.commit()
        
        raise
        
    finally:
        db.close()


@celery_app.task(name="vidlang.generate_script")
def generate_script_task(topic_keyword: str) -> dict:
    """
    AI生成脚本任务
    
    Args:
        topic_keyword: 主题关键词
    
    Returns:
        包含脚本和知识点的字典
    """
    try:
        logger.info(f"Generating script for topic: {topic_keyword}")
        
        # 这里可以接入OpenAI等AI服务
        # 为了演示，先返回模拟数据
        
        # TODO: 实际实现AI脚本生成
        dialogue_script = f"""Teacher: Hello! Today we're learning about {topic_keyword}.
Student: That sounds interesting! Can you explain it to me?
Teacher: Of course! Let me break it down for you.
Student: I understand now. Thank you!"""
        
        knowledge_points = f"""- Definition of {topic_keyword}
- Key concepts and examples
- Practical applications
- Common mistakes to avoid"""
        
        return {
            "dialogue_script": dialogue_script,
            "knowledge_points": knowledge_points
        }
        
    except Exception as e:
        logger.error(f"Script generation failed: {str(e)}")
        raise

