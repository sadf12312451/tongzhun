"""
幼儿管理API
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, col
from typing import List, Optional
from datetime import datetime

from app.db.database import get_session
from app.models import (
    Child, ChildCreate, ChildRead, ChildUpdate,
    User, Class,
    Gender, HealthStatus, DevelopmentStatus,
    ChildHealthRecord
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/children", tags=["幼儿管理"])


@router.post("", response_model=ChildRead, status_code=201)
def create_child(
    child: ChildCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    创建幼儿档案

    权限：教师、管理员
    """
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 验证班级ID存在性
    if child.class_id:
        class_obj = session.get(Class, child.class_id)
        if not class_obj:
            raise HTTPException(status_code=404, detail="班级不存在")

        # 检查班级容量
        if class_obj.current_count >= class_obj.capacity:
            raise HTTPException(status_code=400, detail="班级已满")

    # 创建幼儿记录
    db_child = Child(**child.model_dump())
    db_child.age_months = db_child.calculated_age_months or 0

    session.add(db_child)

    # 更新班级人数
    if child.class_id:
        class_obj.current_count += 1

    session.commit()
    session.refresh(db_child)

    # 构建响应
    child_read = ChildRead(**db_child.model_dump())
    if child.class_id:
        child_read.class_name = class_obj.name

    return child_read


@router.get("", response_model=dict)
def get_children(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回记录数"),
    name: Optional[str] = Query(None, description="姓名搜索"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    gender: Optional[Gender] = Query(None, description="性别"),
    health_status: Optional[HealthStatus] = Query(None, description="健康状态"),
    development_status: Optional[DevelopmentStatus] = Query(None, description="发展状态"),
    is_active: Optional[bool] = Query(None, description="是否在园"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿列表（带分页、搜索、过滤）

    权限：所有已登录用户
    """
    # 构建查询
    statement = select(Child, Class.name).outerjoin(
        Class, Child.class_id == Class.id
    )

    # 应用过滤条件
    if name:
        statement = statement.where(col(Child.name).contains(name))
    if class_id is not None:
        statement = statement.where(Child.class_id == class_id)
    if gender:
        statement = statement.where(Child.gender == gender)
    if health_status:
        statement = statement.where(Child.health_status == health_status)
    if development_status:
        statement = statement.where(Child.development_status == development_status)
    if is_active is not None:
        statement = statement.where(Child.is_active == is_active)

    # 获取总数
    count_statement = select(Child)
    if name:
        count_statement = count_statement.where(col(Child.name).contains(name))
    if class_id is not None:
        count_statement = count_statement.where(Child.class_id == class_id)
    if gender:
        count_statement = count_statement.where(Child.gender == gender)
    if health_status:
        count_statement = count_statement.where(Child.health_status == health_status)
    if development_status:
        count_statement = count_statement.where(Child.development_status == development_status)
    if is_active is not None:
        count_statement = count_statement.where(Child.is_active == is_active)

    total = len(session.exec(count_statement).all())

    # 分页查询
    statement = statement.offset(skip).limit(limit)
    results = session.exec(statement).all()

    # 构建响应
    children = []
    for child, class_name in results:
        child_dict = child.model_dump()
        child_dict["class_name"] = class_name
        child_dict["age_months"] = child.calculated_age_months or 0

        # 查询最新健康记录（只获取关键信息）
        health_statement = select(ChildHealthRecord).where(
            ChildHealthRecord.child_id == child.id
        ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)

        latest_health_records = session.exec(health_statement).all()
        if latest_health_records:
            health_record = latest_health_records[0]
            child_dict["latest_health_summary"] = {
                "height": health_record.height,
                "weight": health_record.weight,
                "bmi": health_record.bmi,
                "record_date": health_record.record_date.isoformat() if health_record.record_date else None
            }
        else:
            child_dict["latest_health_summary"] = None

        children.append(child_dict)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": children
    }


@router.get("/{child_id}", response_model=dict)
def get_child(
    child_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取单个幼儿详细信息（包含最新健康记录）

    权限：所有已登录用户
    """
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 获取班级名称
    class_name = None
    if child.class_id:
        class_obj = session.get(Class, child.class_id)
        if class_obj:
            class_name = class_obj.name

    # 构建响应
    child_data = child.model_dump()
    # 确保 age_months 有值
    child_data['age_months'] = child.calculated_age_months or 0

    child_read = ChildRead(**child_data)
    child_read.class_name = class_name

    # 查询最新的健康记录
    health_statement = select(ChildHealthRecord).where(
        ChildHealthRecord.child_id == child_id
    ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)

    latest_health_records = session.exec(health_statement).all()

    # 构建包含健康数据的响应
    response = child_read.model_dump()
    if latest_health_records:
        health_record = latest_health_records[0]
        response["latest_health"] = {
            "record_date": health_record.record_date.isoformat() if health_record.record_date else None,
            "height": health_record.height,
            "weight": health_record.weight,
            "bmi": health_record.bmi,
            "vision_left": health_record.vision_left,
            "vision_right": health_record.vision_right,
            "hearing_status": health_record.hearing_status,
            "blood_type": health_record.blood_type,
            "allergies": health_record.allergies,
            "special_needs": health_record.special_needs
        }
    else:
        response["latest_health"] = None

    return response


@router.put("/{child_id}", response_model=ChildRead)
def update_child(
    child_id: int,
    child_update: ChildUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    更新幼儿信息

    权限：教师、管理员
    """
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 获取幼儿记录
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 如果更新班级，需要处理班级人数
    old_class_id = child.class_id
    update_data = child_update.model_dump(exclude_unset=True)

    if "class_id" in update_data and update_data["class_id"] != old_class_id:
        new_class_id = update_data["class_id"]

        # 从旧班级移除
        if old_class_id:
            old_class = session.get(Class, old_class_id)
            if old_class:
                old_class.current_count = max(0, old_class.current_count - 1)

        # 添加到新班级
        if new_class_id:
            new_class = session.get(Class, new_class_id)
            if not new_class:
                raise HTTPException(status_code=404, detail="新班级不存在")
            if new_class.current_count >= new_class.capacity:
                raise HTTPException(status_code=400, detail="新班级已满")
            new_class.current_count += 1

    # 更新幼儿信息
    for key, value in update_data.items():
        setattr(child, key, value)

    child.updated_at = datetime.utcnow()

    # 如果更新了生日，重新计算月龄
    if "birth_date" in update_data:
        child.age_months = child.calculated_age_months

    session.commit()
    session.refresh(child)

    # 构建响应
    class_name = None
    if child.class_id:
        class_obj = session.get(Class, child.class_id)
        if class_obj:
            class_name = class_obj.name

    child_read = ChildRead(**child.model_dump())
    child_read.age_months = child.calculated_age_months
    child_read.class_name = class_name

    return child_read


@router.delete("/{child_id}", response_model=dict)
def delete_child(
    child_id: int,
    permanent: bool = Query(False, description="是否永久删除"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    删除幼儿档案（默认软删除）

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    if permanent:
        # 永久删除
        # 更新班级人数
        if child.class_id:
            class_obj = session.get(Class, child.class_id)
            if class_obj:
                class_obj.current_count = max(0, class_obj.current_count - 1)

        session.delete(child)
        session.commit()
        return {"message": "幼儿档案已永久删除"}
    else:
        # 软删除
        child.is_active = False
        child.updated_at = datetime.utcnow()

        # 从班级移除
        if child.class_id:
            class_obj = session.get(Class, child.class_id)
            if class_obj:
                class_obj.current_count = max(0, class_obj.current_count - 1)
            child.class_id = None

        session.commit()
        return {"message": "幼儿已标记为离园"}


@router.post("/{child_id}/assign-class", response_model=ChildRead)
def assign_class(
    child_id: int,
    class_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    分配幼儿到班级

    权限：教师、管理员
    """
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    new_class = session.get(Class, class_id)
    if not new_class:
        raise HTTPException(status_code=404, detail="班级不存在")

    if new_class.current_count >= new_class.capacity:
        raise HTTPException(status_code=400, detail="班级已满")

    # 从旧班级移除
    old_class_id = child.class_id
    if old_class_id:
        old_class = session.get(Class, old_class_id)
        if old_class:
            old_class.current_count = max(0, old_class.current_count - 1)

    # 添加到新班级
    child.class_id = class_id
    child.updated_at = datetime.utcnow()
    new_class.current_count += 1

    session.commit()
    session.refresh(child)

    # 构建响应
    child_read = ChildRead(**child.model_dump())
    child_read.age_months = child.calculated_age_months
    child_read.class_name = new_class.name

    return child_read


@router.get("/class/{class_id}", response_model=dict)
def get_children_by_class(
    class_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    is_active: bool = Query(True, description="是否在园"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取班级内的幼儿列表

    权限：所有已登录用户
    """
    # 验证班级存在
    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 查询班级内的幼儿
    statement = select(Child).where(
        Child.class_id == class_id,
        Child.is_active == is_active
    ).offset(skip).limit(limit)

    children = session.exec(statement).all()

    # 构建响应
    children_list = []
    for child in children:
        child_dict = child.model_dump()
        child_dict["age_months"] = child.calculated_age_months
        child_dict["class_name"] = class_obj.name
        children_list.append(child_dict)

    return {
        "class_id": class_id,
        "class_name": class_obj.name,
        "total": len(children_list),
        "items": children_list
    }


@router.get("/stats/overview", response_model=dict)
def get_children_stats(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿统计概览

    权限：教师、管理员
    """
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 总人数
    total = len(session.exec(select(Child).where(Child.is_active == True)).all())

    # 按性别统计
    male_count = len(session.exec(
        select(Child).where(Child.gender == Gender.male, Child.is_active == True)
    ).all())
    female_count = total - male_count

    # 按健康状态统计
    health_stats = {}
    for status in HealthStatus:
        count = len(session.exec(
            select(Child).where(Child.health_status == status, Child.is_active == True)
        ).all())
        health_stats[status.value] = count

    # 按发展状态统计
    development_stats = {}
    for status in DevelopmentStatus:
        count = len(session.exec(
            select(Child).where(Child.development_status == status, Child.is_active == True)
        ).all())
        development_stats[status.value] = count

    # 按班级统计
    classes = session.exec(select(Class)).all()
    class_stats = []
    for class_obj in classes:
        count = len(session.exec(
            select(Child).where(Child.class_id == class_obj.id, Child.is_active == True)
        ).all())
        class_stats.append({
            "class_id": class_obj.id,
            "class_name": class_obj.name,
            "count": count,
            "capacity": class_obj.capacity
        })

    return {
        "total": total,
        "gender": {
            "male": male_count,
            "female": female_count
        },
        "health_status": health_stats,
        "development_status": development_stats,
        "by_class": class_stats
    }
