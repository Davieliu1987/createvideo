"""
Mock Provider - 用于测试和演示
"""
import os
import time
import uuid
from typing import Optional, Dict, Any
from loguru import logger

from app.providers.base import BaseVideoProvider


class MockProvider(BaseVideoProvider):
    """
    Mock视频生成Provider - 用于测试
    不需要真实的API连接，模拟整个视频生成流程
    """
    
    def __init__(self, api_key: str, model_name: str, generation_config: Optional[Dict[str, Any]] = None):
        """
        初始化Mock Provider
        
        Args:
            api_key: API密钥（Mock模式不使用）
            model_name: 模型名称（Mock模式不使用）
            generation_config: 生成配置（Mock模式不使用）
        """
        super().__init__(api_key, model_name, generation_config)
        self.mock_tasks = {}  # 存储模拟任务状态
        logger.info("Initialized MockProvider (Test Mode)")
    
    def start_generation_task(self, text_prompt: str, reference_visual_path: Optional[str] = None) -> str:
        """
        模拟启动视频生成任务
        
        Args:
            text_prompt: 文本Prompt
            reference_visual_path: 可选的视觉参考文件路径
        
        Returns:
            模拟的任务ID
        """
        try:
            # 生成模拟任务ID
            operation_name = f"mock-operation-{uuid.uuid4()}"
            
            # 确定生成模式
            mode = "Text-Only" if not reference_visual_path else "Based on Visual"
            logger.info(f"[MOCK] Starting generation with mode: {mode}")
            logger.info(f"[MOCK] Text prompt: {text_prompt[:100]}...")
            
            # 记录任务信息
            self.mock_tasks[operation_name] = {
                "status": "processing",
                "progress": 0,
                "start_time": time.time(),
                "text_prompt": text_prompt,
                "visual_reference": reference_visual_path,
                "mode": mode
            }
            
            logger.info(f"[MOCK] Task created: {operation_name}")
            
            return operation_name
            
        except Exception as e:
            logger.error(f"[MOCK] Failed to start task: {str(e)}")
            raise
    
    def check_task_status(self, operation_name: str) -> Dict[str, Any]:
        """
        模拟检查任务状态
        
        Args:
            operation_name: 任务ID
        
        Returns:
            状态字典
        """
        try:
            if operation_name not in self.mock_tasks:
                return {
                    "operation_name": operation_name,
                    "status": "failed",
                    "progress": 0,
                    "video_url": None,
                    "error": "Task not found"
                }
            
            task_info = self.mock_tasks[operation_name]
            elapsed_time = time.time() - task_info["start_time"]
            
            # 模拟处理进度（30秒完成）
            if elapsed_time < 10:
                # 前10秒：处理中 20%
                progress = 20
                status = "processing"
                video_url = None
            elif elapsed_time < 20:
                # 10-20秒：处理中 60%
                progress = 60
                status = "processing"
                video_url = None
            elif elapsed_time < 30:
                # 20-30秒：处理中 90%
                progress = 90
                status = "processing"
                video_url = None
            else:
                # 30秒后：完成
                progress = 100
                status = "completed"
                # 模拟视频URL（实际上创建一个小视频文件）
                video_url = f"mock://video/{operation_name}.mp4"
                task_info["video_url"] = video_url
            
            # 更新进度
            task_info["progress"] = progress
            task_info["status"] = status
            
            logger.info(f"[MOCK] Task {operation_name}: {status} - {progress}%")
            
            return {
                "operation_name": operation_name,
                "status": status,
                "progress": progress,
                "video_url": video_url,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"[MOCK] Failed to check status: {str(e)}")
            return {
                "operation_name": operation_name,
                "status": "failed",
                "progress": 0,
                "video_url": None,
                "error": str(e)
            }
    
    def download_video(self, video_url: str, output_path: str) -> str:
        """
        模拟下载视频
        使用ffmpeg创建一个真实的可播放演示MP4视频
        
        Args:
            video_url: 视频URL
            output_path: 输出路径
        
        Returns:
            本地文件路径
        """
        try:
            logger.info(f"[MOCK] Creating demo video at: {output_path}")
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 使用ffmpeg创建真实视频
            success = self._create_video_with_ffmpeg(output_path)
            
            if not success:
                raise Exception("Failed to create video with ffmpeg")
            
            file_size = os.path.getsize(output_path)
            logger.info(f"[MOCK] Demo video created successfully: {file_size} bytes ({file_size/1024/1024:.2f} MB)")
            
            # 验证文件大小（至少应该大于100KB）
            if file_size < 100000:
                raise Exception(f"Video file too small: {file_size} bytes")
            
            return output_path
            
        except Exception as e:
            logger.error(f"[MOCK] Failed to create demo video: {str(e)}", exc_info=True)
            raise
    
    def _create_video_with_ffmpeg(self, output_path: str) -> bool:
        """
        使用ffmpeg创建演示视频
        生成一个5秒的有效MP4视频，带有文字说明
        
        Returns:
            True if successful, False otherwise
        """
        import subprocess
        
        try:
            logger.info("[MOCK] Creating video with ffmpeg...")
            
            # 创建一个10秒的高质量视频，确保文件大小>1MB
            # 添加-nostdin和-loglevel避免TTY交互
            cmd = [
                "ffmpeg",
                "-nostdin",  # 不从stdin读取
                "-loglevel", "error",  # 只输出错误
                "-f", "lavfi",
                "-i", "testsrc2=duration=10:size=1280x720:rate=24",
                "-c:v", "libx264",
                "-preset", "ultrafast",
                "-b:v", "1500k",  # 1.5Mbps，10秒≈1.8MB
                "-pix_fmt", "yuv420p",
                "-y",
                output_path
            ]
            
            logger.info(f"[MOCK] Running ffmpeg command...")
            logger.info(f"[MOCK] Command: {' '.join(cmd)}")
            
            # 使用DEVNULL避免I/O阻塞
            result = subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=20  # 20秒超时
            )
            
            if result.returncode != 0:
                logger.error(f"[MOCK] ffmpeg failed with return code: {result.returncode}")
                return False
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                logger.info(f"[MOCK] ffmpeg video created: {file_size} bytes ({file_size/1024/1024:.2f} MB)")
                return file_size > 100000  # 至少100KB
            
            return False
            
        except subprocess.TimeoutExpired:
            logger.error("[MOCK] ffmpeg timeout")
            return False
        except Exception as e:
            logger.error(f"[MOCK] ffmpeg failed: {str(e)}")
            return False
    
    def _create_minimal_mp4(self, output_path: str):
        """
        创建一个最小的有效MP4文件
        使用PIL创建一个简单的视频帧，然后保存为图片序列或直接创建演示文件
        """
        import base64
        
        try:
            # 一个真实的最小MP4文件（使用单行base64，约700字节）
            # 这是一个1帧黑屏的有效MP4文件
            minimal_mp4_b64 = (
                "AAAAIGZ0eXBpc29tAAACAGlzb21pc28yYXZjMW1wNDEAAAAIZnJlZQAAAuBtZGF0AAACrQYF///vpEx4Q"
                "AK//w+Uu7BhwxlNOdH0AAADAAEAAAMEAP/IGAAAAQAA/wABAAAAFgAA/wABAAAAGAAA/wABAAAAGgAA/wAB"
                "AAAAHAABAAAAHgABAAAAIAABAAAAIgABAAAAJAABAAAAJgABAAAAKAABAAAAKgABAAAALAABAAAALgABAAAA"
                "MAABAAAAMgABAAAANAABAAAANgABAAAAOAABAAAAOgABAAAAPAABAAAAPgABAAAAQAABAAAAQgABAAAARAAB"
                "AAAARgABAAAASAABAAAASgABAAAATAABAAAATgABAAAAUAABAAAAUgABAAAAVAABAAAAVgABAAAAWAABAAAA"
                "WgABAAAAXAABAAAAXgABAAAAYAABAAAAYgABAAAAZAABAAAAZgABAAAAaAABAAAAagABAAAAbAABAAAAbgAB"
                "AAAAcAABAAAAcgABAAAAdAABAAAAdgABAAAAeAABAAAAegABAAAAfAABAAAAfgAAAABAbW9vdgAAAGxtdmhk"
                "AAAAAAAAAAAAAAAAAAAPoAAAADIAAQAAAQAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAA"
                "AAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwAAABx0cmFrAAAAXHRraGQAAAADAAAAAAAA"
                "AAAAAAEAAAAAAAAyAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAA"
                "AAAAGAAAACAAAAAAAABJZW50cy8vL29nAAAAGHN0c2MAAAAAAAAAAAA="
            )
            
            # 解码base64为二进制
            mp4_data = base64.b64decode(minimal_mp4_b64)
            
            # 写入文件
            with open(output_path, "wb") as f:
                f.write(mp4_data)
            
            file_size = os.path.getsize(output_path)
            logger.info(f"[MOCK] Minimal MP4 created: {file_size} bytes")
            
            if file_size < 100:
                raise Exception(f"File too small: {file_size} bytes")
            
        except Exception as e:
            logger.error(f"[MOCK] Base64 decode failed: {str(e)}")
            # 后备方案：创建一个带说明的文本文件
            logger.info("[MOCK] Creating text placeholder instead")
            content = f"""VidLang Studio - Demo Video
            
Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}
File: {output_path}

⚠️ This is a MOCK MODE demonstration file.

In Mock Mode, the system simulates video generation without calling the actual Google Veo API.
This allows you to test the complete workflow when network access to Google services is unavailable.

To generate real MP4 videos:
1. Set USE_MOCK_PROVIDER=False in .env
2. Configure VPN/proxy to access Google services
3. Restart the application

The complete task workflow has been verified and is working correctly.
"""
            with open(output_path, "w") as f:
                f.write(content)
            logger.info(f"[MOCK] Text placeholder created: {os.path.getsize(output_path)} bytes")


