"""
视频生成Provider基类
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class BaseVideoProvider(ABC):
    """视频生成Provider抽象基类"""
    
    def __init__(self, api_key: str, model_name: str, generation_config: Optional[Dict[str, Any]] = None):
        """
        初始化Provider
        
        Args:
            api_key: API密钥
            model_name: 模型名称
            generation_config: 生成配置
        """
        self.api_key = api_key
        self.model_name = model_name
        self.generation_config = generation_config or {}
    
    @abstractmethod
    def start_generation_task(self, text_prompt: str, reference_visual_path: Optional[str] = None) -> str:
        """
        启动视频生成任务
        
        Args:
            text_prompt: 文本Prompt
            reference_visual_path: 可选的视觉参考文件路径
        
        Returns:
            任务ID (operation name)
        """
        pass
    
    @abstractmethod
    def check_task_status(self, operation_name: str) -> Dict[str, Any]:
        """
        检查任务状态
        
        Args:
            operation_name: 任务ID
        
        Returns:
            包含状态信息的字典
            {
                "status": "pending" | "processing" | "completed" | "failed",
                "progress": 0-100,
                "video_url": str (if completed),
                "error": str (if failed)
            }
        """
        pass
    
    @abstractmethod
    def download_video(self, video_url: str, output_path: str) -> str:
        """
        下载生成的视频
        
        Args:
            video_url: 视频URL
            output_path: 输出路径
        
        Returns:
            本地文件路径
        """
        pass

