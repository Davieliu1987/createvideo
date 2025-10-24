"""
资产管理API路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from loguru import logger

from app.database import get_db
from app.models.asset import Character, Scene
from app.schemas import (
    CharacterCreate, CharacterResponse,
    SceneCreate, SceneResponse
)
from app.utils.file_handler import save_upload_file
from app.config import settings

router = APIRouter(prefix="/api/assets", tags=["Assets"])


# ===== 角色管理 =====

@router.post("/characters", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
def create_character(character: CharacterCreate, db: Session = Depends(get_db)):
    """创建角色"""
    try:
        # 检查名称是否已存在
        existing = db.query(Character).filter(Character.name == character.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Character with name '{character.name}' already exists"
            )
        
        db_character = Character(**character.model_dump())
        db.add(db_character)
        db.commit()
        db.refresh(db_character)
        
        logger.info(f"Created character: {db_character.name} (ID: {db_character.id})")
        return db_character
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create character: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/characters", response_model=List[CharacterResponse])
def list_characters(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """获取角色列表"""
    characters = db.query(Character).offset(skip).limit(limit).all()
    return characters


@router.get("/characters/{character_id}", response_model=CharacterResponse)
def get_character(character_id: int, db: Session = Depends(get_db)):
    """获取单个角色"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Character {character_id} not found"
        )
    return character


@router.delete("/characters/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_character(character_id: int, db: Session = Depends(get_db)):
    """删除角色"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Character {character_id} not found"
        )
    
    db.delete(character)
    db.commit()
    logger.info(f"Deleted character: {character_id}")


@router.post("/characters/{character_id}/upload-image")
def upload_character_image(
    character_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传角色参考图"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Character {character_id} not found"
        )
    
    try:
        # 保存文件
        file_content = file.file.read()
        file_path = save_upload_file(file_content, file.filename, settings.UPLOAD_PATH)
        
        # 更新角色
        character.reference_image_url = file_path
        db.commit()
        
        logger.info(f"Uploaded image for character {character_id}: {file_path}")
        
        return {
            "character_id": character_id,
            "image_url": file_path,
            "message": "Image uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Failed to upload image: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ===== 场景管理 =====

@router.post("/scenes", response_model=SceneResponse, status_code=status.HTTP_201_CREATED)
def create_scene(scene: SceneCreate, db: Session = Depends(get_db)):
    """创建场景"""
    try:
        # 检查名称是否已存在
        existing = db.query(Scene).filter(Scene.name == scene.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Scene with name '{scene.name}' already exists"
            )
        
        db_scene = Scene(**scene.model_dump())
        db.add(db_scene)
        db.commit()
        db.refresh(db_scene)
        
        logger.info(f"Created scene: {db_scene.name} (ID: {db_scene.id})")
        return db_scene
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create scene: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/scenes", response_model=List[SceneResponse])
def list_scenes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """获取场景列表"""
    scenes = db.query(Scene).offset(skip).limit(limit).all()
    return scenes


@router.get("/scenes/{scene_id}", response_model=SceneResponse)
def get_scene(scene_id: int, db: Session = Depends(get_db)):
    """获取单个场景"""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene {scene_id} not found"
        )
    return scene


@router.delete("/scenes/{scene_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scene(scene_id: int, db: Session = Depends(get_db)):
    """删除场景"""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene {scene_id} not found"
        )
    
    db.delete(scene)
    db.commit()
    logger.info(f"Deleted scene: {scene_id}")


@router.post("/scenes/{scene_id}/upload-image")
def upload_scene_image(
    scene_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传场景参考图"""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene {scene_id} not found"
        )
    
    try:
        # 保存文件
        file_content = file.file.read()
        file_path = save_upload_file(file_content, file.filename, settings.UPLOAD_PATH)
        
        # 更新场景
        scene.reference_image_url = file_path
        db.commit()
        
        logger.info(f"Uploaded image for scene {scene_id}: {file_path}")
        
        return {
            "scene_id": scene_id,
            "image_url": file_path,
            "message": "Image uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Failed to upload image: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

