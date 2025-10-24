"""
Google Veo Provider实现 - 基于官方Gemini API
使用google-genai SDK和正确的generate_videos API
"""
import os
import time
from typing import Optional, Dict, Any
from loguru import logger

try:
    from google import genai
    from google.genai import types
except ImportError:
    logger.warning("google-genai not installed. VeoProvider will not work.")
    genai = None

from app.providers.base import BaseVideoProvider


class VeoProvider(BaseVideoProvider):
    """Google Veo视频生成Provider - 使用官方API"""
    
    def __init__(self, api_key: str, model_name: str, generation_config: Optional[Dict[str, Any]] = None):
        """
        初始化Veo Provider
        
        Args:
            api_key: Google API密钥
            model_name: Veo模型名称
            generation_config: 生成配置（可选）
        """
        super().__init__(api_key, model_name, generation_config)
        
        if genai is None:
            raise ImportError("google-genai is required for VeoProvider")
        
        # 创建客户端
        self.client = genai.Client(api_key=self.api_key)
        
        logger.info(f"Initialized VeoProvider with model: {self.model_name}")
        logger.info(f"Using google-genai SDK (Official Veo API)")
    
    def start_generation_task(self, text_prompt: str, reference_visual_path: Optional[str] = None) -> str:
        """
        启动视频生成任务
        
        Args:
            text_prompt: 文本Prompt
            reference_visual_path: 可选的视觉参考文件路径
        
        Returns:
            任务ID (operation name)
        """
        try:
            # 确定生成模式
            mode = "Text-Only" if not reference_visual_path else "Based on Visual"
            logger.info(f"Starting generation with mode: {mode}")
            logger.info(f"Text prompt: {text_prompt[:200]}...")
            
            # 准备配置
            config = {}
            if self.generation_config:
                config = self.generation_config.copy()
            
            # 发起视频生成请求
            if reference_visual_path and os.path.exists(reference_visual_path):
                # 基于视觉参考生成
                logger.info(f"Uploading reference image: {reference_visual_path}")
                
                # 上传参考图片
                with open(reference_visual_path, 'rb') as f:
                    uploaded_file = self.client.files.upload(file=f)
                logger.info(f"Reference image uploaded: {uploaded_file.name}")
                
                # 使用图片参考生成视频
                operation = self.client.models.generate_videos(
                    model=self.model_name,
                    prompt=text_prompt,
                    reference_images=[uploaded_file],
                    **config
                )
            else:
                # 纯文本生成
                logger.info("Generating video from text prompt only")
                operation = self.client.models.generate_videos(
                    model=self.model_name,
                    prompt=text_prompt,
                    **config
                )
            
            operation_name = operation.name
            logger.info(f"Video generation task started: {operation_name}")
            logger.info(f"This may take 3-10 minutes...")
            
            return operation_name
            
        except Exception as e:
            logger.error(f"Failed to start generation task: {str(e)}")
            raise
    
    def check_task_status(self, operation_name: str) -> Dict[str, Any]:
        """
        检查任务状态
        
        Args:
            operation_name: 任务ID（operation的name属性）
        
        Returns:
            状态字典
        """
        try:
            # 使用REST API查询operation状态
            # 优化：独立Session + 重试机制 + 连接池优化
            import requests
            import os
            import time
            
            # 构建REST API URL
            api_url = f"https://generativelanguage.googleapis.com/v1beta/{operation_name}"
            
            # 设置代理
            proxies = None
            if os.getenv('HTTP_PROXY'):
                proxies = {
                    'http': os.getenv('HTTP_PROXY'),
                    'https': os.getenv('HTTPS_PROXY') or os.getenv('HTTP_PROXY')
                }
            
            # 创建独立Session，避免Celery环境中的连接池问题
            session = requests.Session()
            
            # 重试机制：最多3次
            response = None
            last_error = None
            
            try:
                for retry_count in range(3):
                    try:
                        response = session.get(
                            api_url,
                            params={'key': self.api_key},
                            proxies=proxies,
                            timeout=60,  # 单次请求60秒超时
                            headers={'Connection': 'close'}  # 强制关闭连接，避免keep-alive问题
                        )
                        response.raise_for_status()
                        break  # 成功则退出重试循环
                        
                    except requests.exceptions.Timeout as e:
                        last_error = e
                        logger.warning(f"Timeout on attempt {retry_count + 1}/3, retrying in 5s...")
                        if retry_count < 2:  # 还有重试机会
                            time.sleep(5)
                            continue
                        else:  # 已经是第3次
                            logger.error(f"Failed after 3 attempts: {str(e)}")
                            raise
                            
                    except Exception as e:
                        last_error = e
                        logger.error(f"Request failed on attempt {retry_count + 1}/3: {str(e)}")
                        if retry_count < 2:
                            time.sleep(5)
                            continue
                        else:
                            raise
                
                if response is None:
                    raise Exception(f"All 3 retry attempts failed: {str(last_error)}")
                    
            finally:
                # 确保关闭session
                session.close()
            
            op_data = response.json()
            
            result = {
                "operation_name": operation_name,
                "status": "processing",
                "progress": 50,
                "video_url": None,
                "error": None
            }
            
            # 检查是否完成
            if op_data.get('done', False):
                if 'error' in op_data:
                    result["status"] = "failed"
                    result["error"] = str(op_data['error'])
                    logger.error(f"Task failed: {op_data['error']}")
                elif 'response' in op_data:
                    result["status"] = "completed"
                    result["progress"] = 100
                    
                    # 提取视频URI - 修正字段名称
                    response_data = op_data['response']
                    
                    # 尝试不同的响应格式
                    video_uri = None
                    if 'generateVideoResponse' in response_data:
                        # Veo 3.1格式
                        samples = response_data['generateVideoResponse'].get('generatedSamples', [])
                        if samples and len(samples) > 0:
                            video_uri = samples[0].get('video', {}).get('uri')
                    elif 'generatedVideos' in response_data:
                        # 旧格式
                        videos = response_data['generatedVideos']
                        if videos and len(videos) > 0:
                            video_uri = videos[0].get('video', {}).get('uri')
                    
                    if video_uri:
                        result["video_url"] = video_uri
                        logger.info(f"✅ Video generated successfully: {video_uri}")
                    else:
                        result["status"] = "failed"
                        result["error"] = "No video in response"
                        logger.error(f"Response data: {response_data}")
                else:
                    result["status"] = "failed"
                    result["error"] = "Done but no response or error"
            else:
                logger.info(f"Task still processing: {operation_name}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"HTTP request failed: {str(e)}")
            return {
                "operation_name": operation_name,
                "status": "failed",
                "progress": 0,
                "video_url": None,
                "error": f"HTTP error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Failed to check task status: {str(e)}")
            return {
                "operation_name": operation_name,
                "status": "failed",
                "progress": 0,
                "video_url": None,
                "error": str(e)
            }
    
    def download_video(self, video_url: str, output_path: str) -> str:
        """
        下载生成的视频
        
        Args:
            video_url: 视频URI（完整URL）
            output_path: 输出路径
        
        Returns:
            本地文件路径
        """
        try:
            logger.info(f"Downloading video from: {video_url}")
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 使用REST API下载文件
            import requests
            import time
            
            # 从URI提取文件ID并构建正确的下载URL
            # URI格式: https://generativelanguage.googleapis.com/v1beta/files/{file_id}:download?alt=media
            if ':download' in video_url:
                # 已经是完整的download URL，直接使用
                download_url = video_url.split('?')[0]  # 移除原有参数
            else:
                # 构建download URL
                download_url = video_url if 'files/' in video_url else f"https://generativelanguage.googleapis.com/v1beta/{video_url}"
                if ':download' not in download_url:
                    download_url = download_url + ':download'
            
            # 设置代理
            proxies = None
            if os.getenv('HTTP_PROXY'):
                proxies = {
                    'http': os.getenv('HTTP_PROXY'),
                    'https': os.getenv('HTTPS_PROXY') or os.getenv('HTTP_PROXY')
                }
            
            # 创建独立Session并重试下载
            session = requests.Session()
            downloaded = False
            last_error = None
            
            try:
                for retry_count in range(3):
                    try:
                        logger.info(f"Download attempt {retry_count + 1}/3: {download_url}")
                        response = session.get(
                            download_url,
                            params={'key': self.api_key, 'alt': 'media'},
                            proxies=proxies,
                            stream=True,
                            timeout=120,  # 下载超时2分钟
                            allow_redirects=True,
                            headers={'Connection': 'close'}
                        )
                        response.raise_for_status()
                        
                        # 保存文件
                        with open(output_path, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                        
                        downloaded = True
                        break  # 下载成功，退出重试
                        
                    except Exception as e:
                        last_error = e
                        logger.warning(f"Download failed on attempt {retry_count + 1}/3: {str(e)}")
                        if retry_count < 2:
                            time.sleep(5)
                            continue
                        else:
                            raise
                
                if not downloaded:
                    raise Exception(f"Failed to download after 3 attempts: {str(last_error)}")
                    
            finally:
                session.close()
            
            file_size = os.path.getsize(output_path)
            logger.info(f"✅ Video downloaded successfully: {output_path} ({file_size/1024/1024:.2f} MB)")
            
            # 验证文件大小
            if file_size < 100000:  # 小于100KB可能有问题
                logger.warning(f"⚠️  Video file seems too small: {file_size} bytes")
                raise Exception(f"Downloaded video file too small: {file_size} bytes")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to download video: {str(e)}")
            raise
