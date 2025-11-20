"""
观察记录API
"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlmodel import Session, select, and_
from typing import List, Optional, Dict
from datetime import datetime, date
import json
import os
import shutil
from pathlib import Path

from app.db.database import get_session
from app.models.observation_record import (
    ObservationRecord, ObservationRecordCreate, ObservationRecordRead, ObservationRecordUpdate,
    RecordType, DevelopmentDomain
)
from app.models.user import User
from app.models.child import Child
from app.core.security import get_current_user

router = APIRouter(prefix="/api/records", tags=["观察记录"])

# 配置上传目录
UPLOAD_DIR = Path("/workspace/backend/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
(UPLOAD_DIR / "images").mkdir(exist_ok=True)
(UPLOAD_DIR / "videos").mkdir(exist_ok=True)
(UPLOAD_DIR / "thumbnails").mkdir(exist_ok=True)


@router.post("", response_model=ObservationRecordRead, summary="创建观察记录")
async def create_record(
    child_id: int = Form(...),
    record_type: RecordType = Form(RecordType.daily),
    title: str = Form(None),
    content: str = Form(...),
    category: str = Form(None),
    observation_date: date = Form(...),
    observation_time: str = Form(None),
    location: str = Form(None),
    domain: Optional[DevelopmentDomain] = Form(None),
    tags: str = Form(None),  # JSON字符串
    is_public: bool = Form(True),
    media_urls: str = Form(None),  # JSON字符串
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """创建新的观察记录"""

    # 验证幼儿存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 解析JSON字段
    tags_list = json.loads(tags) if tags else None
    media_list = json.loads(media_urls) if media_urls else None

    # 创建记录
    record = ObservationRecord(
        child_id=child_id,
        observer_id=current_user.id,
        record_type=record_type,
        title=title or f"{record_type.value}记录",
        content=content,
        category=category,
        observation_date=observation_date,
        observation_time=observation_time,
        location=location,
        domain=domain,
        tags=tags_list,
        is_public=is_public,
        media_urls=media_list,
        media_count=len(media_list) if media_list else 0
    )

    session.add(record)
    session.commit()
    session.refresh(record)

    # 构建响应
    response = ObservationRecordRead.model_validate(record)
    response.child_name = child.name
    response.observer_name = current_user.username

    return response


@router.get("", response_model=List[ObservationRecordRead], summary="获取观察记录列表")
async def list_records(
    child_id: Optional[int] = Query(None, description="幼儿ID"),
    record_type: Optional[RecordType] = Query(None, description="记录类型"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    is_public: Optional[bool] = Query(None, description="是否公开"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取观察记录列表"""

    query = select(ObservationRecord)

    # 根据用户角色过滤
    if current_user.role == "parent":
        # 家长只能看到公开的记录
        query = query.where(ObservationRecord.is_public == True)

    # 应用筛选条件
    if child_id:
        query = query.where(ObservationRecord.child_id == child_id)
    if record_type:
        query = query.where(ObservationRecord.record_type == record_type)
    if start_date:
        query = query.where(ObservationRecord.observation_date >= start_date)
    if end_date:
        query = query.where(ObservationRecord.observation_date <= end_date)
    if is_public is not None:
        query = query.where(ObservationRecord.is_public == is_public)

    # 排序和分页
    query = query.order_by(ObservationRecord.observation_date.desc(), ObservationRecord.created_at.desc())
    query = query.offset(skip).limit(limit)

    records = session.exec(query).all()

    # 构建响应，添加额外信息
    result = []
    for record in records:
        child = session.get(Child, record.child_id)
        observer = session.get(User, record.observer_id)

        record_dict = ObservationRecordRead.model_validate(record)
        record_dict.child_name = child.name if child else "未知"
        record_dict.observer_name = observer.username if observer else "未知"

        # 模拟点赞状态（后续可以从点赞表查询）
        record_dict.liked = False

        result.append(record_dict)

    return result


@router.get("/{record_id}", response_model=ObservationRecordRead, summary="获取观察记录详情")
async def get_record(
    record_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取单个观察记录详情"""

    record = session.get(ObservationRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    # 权限检查
    if current_user.role == "parent" and not record.is_public:
        raise HTTPException(status_code=403, detail="无权访问此记录")

    # 构建响应
    child = session.get(Child, record.child_id)
    observer = session.get(User, record.observer_id)

    response = ObservationRecordRead.model_validate(record)
    response.child_name = child.name if child else "未知"
    response.observer_name = observer.username if observer else "未知"
    response.liked = False

    return response


@router.put("/{record_id}", response_model=ObservationRecordRead, summary="更新观察记录")
async def update_record(
    record_id: int,
    record_update: ObservationRecordUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """更新观察记录"""

    record = session.get(ObservationRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    # 权限检查：只有创建者或管理员可以修改
    if record.observer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权修改此记录")

    # 更新字段
    update_data = record_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(record, key, value)

    record.updated_at = datetime.utcnow()

    session.add(record)
    session.commit()
    session.refresh(record)

    # 构建响应
    child = session.get(Child, record.child_id)
    observer = session.get(User, record.observer_id)

    response = ObservationRecordRead.model_validate(record)
    response.child_name = child.name if child else "未知"
    response.observer_name = observer.username if observer else "未知"

    return response


@router.delete("/{record_id}", summary="删除观察记录")
async def delete_record(
    record_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """删除观察记录"""

    record = session.get(ObservationRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    # 权限检查
    if record.observer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权删除此记录")

    session.delete(record)
    session.commit()

    return {"message": "记录删除成功"}


@router.post("/upload", summary="上传媒体文件")
async def upload_media(
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """上传图片或视频文件"""

    # 检查文件类型
    allowed_image_types = ["image/jpeg", "image/png", "image/webp"]
    allowed_video_types = ["video/mp4", "video/webm"]

    file_type = None
    if file.content_type in allowed_image_types:
        file_type = "image"
        upload_subdir = "images"
    elif file.content_type in allowed_video_types:
        file_type = "video"
        upload_subdir = "videos"
    else:
        raise HTTPException(status_code=400, detail="不支持的文件类型")

    # 生成文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    new_filename = f"{current_user.id}_{timestamp}.{file_extension}"

    # 保存文件
    file_path = UPLOAD_DIR / upload_subdir / new_filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 返回文件信息
    return {
        "type": file_type,
        "url": f"/uploads/{upload_subdir}/{new_filename}",
        "filename": new_filename,
        "size": file_path.stat().st_size
    }


@router.post("/{record_id}/like", summary="点赞/取消点赞")
async def toggle_like(
    record_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """点赞或取消点赞"""

    record = session.get(ObservationRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    # 这里简化处理，直接增减点赞数
    # 实际应该有一个点赞表来记录用户的点赞
    record.likes_count = (record.likes_count or 0) + 1

    session.add(record)
    session.commit()

    return {
        "liked": True,
        "likes_count": record.likes_count
    }


@router.get("/statistics/overview", summary="获取统计数据")
async def get_statistics(
    child_id: Optional[int] = Query(None),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取观察记录统计数据"""

    query = select(ObservationRecord)

    if current_user.role == "parent":
        query = query.where(ObservationRecord.is_public == True)

    if child_id:
        query = query.where(ObservationRecord.child_id == child_id)

    records = session.exec(query).all()

    # 统计各类型记录数
    type_counts = {}
    for record in records:
        type_counts[record.record_type.value] = type_counts.get(record.record_type.value, 0) + 1

    return {
        "total": len(records),
        "by_type": type_counts,
        "this_month": len([r for r in records if r.observation_date.month == datetime.now().month]),
        "this_week": len([r for r in records if (datetime.now().date() - r.observation_date).days <= 7])
    }