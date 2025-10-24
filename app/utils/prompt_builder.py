"""
Prompt构建工具
"""
from typing import Optional
from app.models.project import Project, GenerationMode
from app.models.asset import Character, Scene


def build_video_prompt(
    project: Project,
    character: Optional[Character] = None,
    scene: Optional[Scene] = None
) -> str:
    """
    构建视频生成的完整Prompt
    
    Args:
        project: 项目对象
        character: 角色对象（可选）
        scene: 场景对象（可选）
    
    Returns:
        完整的文本Prompt
    """
    prompt_parts = []
    
    # 1. 场景描述
    if scene:
        prompt_parts.append(f"Scene: {scene.name}")
        if scene.default_prompt:
            prompt_parts.append(scene.default_prompt)
        elif scene.description:
            prompt_parts.append(scene.description)
    
    # 2. 角色描述
    if character:
        prompt_parts.append(f"Character: {character.name}")
        if character.default_prompt:
            prompt_parts.append(character.default_prompt)
        elif character.description:
            prompt_parts.append(character.description)
    
    # 3. 对话内容
    if project.dialogue_script:
        prompt_parts.append(f"Dialogue:\n{project.dialogue_script}")
    
    # 4. 知识点
    if project.knowledge_points:
        prompt_parts.append(f"Key Points:\n{project.knowledge_points}")
    
    # 5. 拼接成完整Prompt
    final_prompt = "\n\n".join(prompt_parts)
    
    return final_prompt


def get_visual_reference_path(
    project: Project,
    character: Optional[Character] = None
) -> Optional[str]:
    """
    获取视觉参考路径
    
    优先级：
    1. 项目级的base_visual_asset_url
    2. 角色的default reference_image_url
    
    Args:
        project: 项目对象
        character: 角色对象（可选）
    
    Returns:
        视觉参考路径或None
    """
    # 如果不是基于视觉的生成模式，返回None
    if project.generation_mode != GenerationMode.BASED_ON_VISUAL:
        return None
    
    # 优先使用项目级上传的视觉参考
    if project.base_visual_asset_url:
        return project.base_visual_asset_url
    
    # 否则使用角色的默认参考图
    if character and character.reference_image_url:
        return character.reference_image_url
    
    return None

