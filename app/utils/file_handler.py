"""
文件处理工具
"""
import os
import shutil
import uuid
from typing import Optional
from pathlib import Path
from loguru import logger


def save_upload_file(file_content: bytes, original_filename: str, upload_dir: str) -> str:
    """
    保存上传的文件
    
    Args:
        file_content: 文件内容
        original_filename: 原始文件名
        upload_dir: 上传目录
    
    Returns:
        保存后的文件路径
    """
    try:
        # 生成唯一文件名
        file_ext = Path(original_filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        
        # 确保目录存在
        os.makedirs(upload_dir, exist_ok=True)
        
        # 完整路径
        file_path = os.path.join(upload_dir, unique_filename)
        
        # 保存文件
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"File saved: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Failed to save file: {str(e)}")
        raise


def download_file_from_url(url: str, output_path: str) -> str:
    """
    从URL下载文件到本地
    
    Args:
        url: 文件URL
        output_path: 输出路径
    
    Returns:
        本地文件路径
    """
    import requests
    
    try:
        logger.info(f"Downloading file from: {url}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 下载文件
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"File downloaded to: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Failed to download file: {str(e)}")
        raise


def cleanup_temp_file(file_path: str) -> None:
    """
    清理临时文件
    
    Args:
        file_path: 文件路径
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Temp file cleaned up: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to cleanup temp file: {str(e)}")


def get_file_size_mb(file_path: str) -> float:
    """
    获取文件大小（MB）
    
    Args:
        file_path: 文件路径
    
    Returns:
        文件大小（MB）
    """
    size_bytes = os.path.getsize(file_path)
    return size_bytes / (1024 * 1024)

