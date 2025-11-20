"""
班级管理API
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, col
from typing import List, Optional
from datetime import datetime

from app.db.database import get_session
from app.models import (
    Class, ClassCreate, ClassRead, ClassUpdate,
    User, Child
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/classes", tags=["班级管理"])


@router.post("", response_model=ClassRead, status_code=201)
def create_class(
    class_data: ClassCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    创建班级

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    # 验证班级名称唯一性
    existing_class = session.exec(
        select(Class).where(Class.name == class_data.name)
    ).first()
    if existing_class:
        raise HTTPException(status_code=400, detail="班级名称已存在")

    # 验证教师ID存在性和角色
    if class_data.teacher_id:
        teacher = session.get(User, class_data.teacher_id)
        if not teacher:
            raise HTTPException(status_code=404, detail="教师不存在")
        if teacher.role != "teacher":
            raise HTTPException(status_code=400, detail="指定用户不是教师")

    # 创建班级
    db_class = Class(**class_data.model_dump())
    session.add(db_class)
    session.commit()
    session.refresh(db_class)

    # 构建响应
    class_read = ClassRead(**db_class.model_dump())
    if class_data.teacher_id:
        class_read.teacher_name = teacher.full_name

    return class_read


@router.get("", response_model=dict)
def get_classes(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回记录数"),
    name: Optional[str] = Query(None, description="班级名称搜索"),
    grade: Optional[str] = Query(None, description="年级"),
    teacher_id: Optional[str] = Query(None, description="教师ID"),
    is_active: Optional[bool] = Query(None, description="是否活跃"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取班级列表（带分页、搜索、过滤）

    权限：所有已登录用户
    """
    # 构建查询
    statement = select(Class, User.full_name).outerjoin(
        User, Class.teacher_id == User.id
    )

    # 应用过滤条件
    if name:
        statement = statement.where(col(Class.name).contains(name))
    if grade:
        statement = statement.where(Class.grade == grade)
    if teacher_id:
        statement = statement.where(Class.teacher_id == teacher_id)
    if is_active is not None:
        statement = statement.where(Class.is_active == is_active)

    # 获取总数
    count_statement = select(Class)
    if name:
        count_statement = count_statement.where(col(Class.name).contains(name))
    if grade:
        count_statement = count_statement.where(Class.grade == grade)
    if teacher_id:
        count_statement = count_statement.where(Class.teacher_id == teacher_id)
    if is_active is not None:
        count_statement = count_statement.where(Class.is_active == is_active)

    total = len(session.exec(count_statement).all())

    # 分页查询
    statement = statement.offset(skip).limit(limit)
    results = session.exec(statement).all()

    # 构建响应
    classes = []
    for class_obj, teacher_name in results:
        class_dict = class_obj.model_dump()
        class_dict["teacher_name"] = teacher_name
        classes.append(class_dict)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": classes
    }


@router.get("/{class_id}", response_model=ClassRead)
def get_class(
    class_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取单个班级详细信息

    权限：所有已登录用户
    """
    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 获取教师名称
    teacher_name = None
    if class_obj.teacher_id:
        teacher = session.get(User, class_obj.teacher_id)
        if teacher:
            teacher_name = teacher.full_name

    # 构建响应
    class_read = ClassRead(**class_obj.model_dump())
    class_read.teacher_name = teacher_name

    return class_read


@router.put("/{class_id}", response_model=ClassRead)
def update_class(
    class_id: int,
    class_update: ClassUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    更新班级信息

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    # 获取班级
    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    update_data = class_update.model_dump(exclude_unset=True)

    # 验证班级名称唯一性
    if "name" in update_data and update_data["name"] != class_obj.name:
        existing_class = session.exec(
            select(Class).where(Class.name == update_data["name"])
        ).first()
        if existing_class:
            raise HTTPException(status_code=400, detail="班级名称已存在")

    # 验证教师ID
    teacher_name = None
    if "teacher_id" in update_data:
        teacher_id = update_data["teacher_id"]
        if teacher_id:
            teacher = session.get(User, teacher_id)
            if not teacher:
                raise HTTPException(status_code=404, detail="教师不存在")
            if teacher.role != "teacher":
                raise HTTPException(status_code=400, detail="指定用户不是教师")
            teacher_name = teacher.full_name

    # 验证容量
    if "capacity" in update_data:
        new_capacity = update_data["capacity"]
        if new_capacity < class_obj.current_count:
            raise HTTPException(
                status_code=400,
                detail=f"容量不能小于当前学生数({class_obj.current_count})"
            )

    # 更新班级信息
    for key, value in update_data.items():
        setattr(class_obj, key, value)

    class_obj.updated_at = datetime.utcnow()

    session.commit()
    session.refresh(class_obj)

    # 构建响应
    class_read = ClassRead(**class_obj.model_dump())
    if class_obj.teacher_id:
        if not teacher_name:
            teacher = session.get(User, class_obj.teacher_id)
            if teacher:
                teacher_name = teacher.full_name
        class_read.teacher_name = teacher_name

    return class_read


@router.delete("/{class_id}", response_model=dict)
def delete_class(
    class_id: int,
    permanent: bool = Query(False, description="是否永久删除"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    删除班级（默认软删除）

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 检查是否有学生
    if class_obj.current_count > 0 and permanent:
        raise HTTPException(
            status_code=400,
            detail=f"班级内还有{class_obj.current_count}名学生，请先转移学生"
        )

    if permanent:
        # 永久删除
        session.delete(class_obj)
        session.commit()
        return {"message": "班级已永久删除"}
    else:
        # 软删除
        class_obj.is_active = False
        class_obj.updated_at = datetime.utcnow()
        session.commit()
        return {"message": "班级已标记为不活跃"}


@router.post("/{class_id}/assign-teacher", response_model=ClassRead)
def assign_teacher(
    class_id: int,
    teacher_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    分配教师到班级

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    teacher = session.get(User, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="教师不存在")
    if teacher.role != "teacher":
        raise HTTPException(status_code=400, detail="指定用户不是教师")

    # 分配教师
    class_obj.teacher_id = teacher_id
    class_obj.updated_at = datetime.utcnow()

    session.commit()
    session.refresh(class_obj)

    # 构建响应
    class_read = ClassRead(**class_obj.model_dump())
    class_read.teacher_name = teacher.full_name

    return class_read


@router.get("/{class_id}/students", response_model=dict)
def get_class_students(
    class_id: int,
    is_active: bool = Query(True, description="是否在园"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取班级学生列表

    权限：所有已登录用户
    """
    # 验证班级存在
    class_obj = session.get(Class, class_id)
    if not class_obj:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 查询班级内的学生
    statement = select(Child).where(
        Child.class_id == class_id,
        Child.is_active == is_active
    )
    children = session.exec(statement).all()

    # 构建响应
    children_list = []
    for child in children:
        child_dict = child.model_dump()
        child_dict["age_months"] = child.calculated_age_months
        children_list.append(child_dict)

    return {
        "class_id": class_id,
        "class_name": class_obj.name,
        "total": len(children_list),
        "capacity": class_obj.capacity,
        "items": children_list
    }


@router.get("/stats/overview", response_model=dict)
def get_classes_stats(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取班级统计概览

    权限：教师、管理员
    """
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 活跃班级总数
    active_classes = session.exec(
        select(Class).where(Class.is_active == True)
    ).all()
    total = len(active_classes)

    # 按年级统计
    grade_stats = {}
    for class_obj in active_classes:
        grade = class_obj.grade or "未分类"
        if grade not in grade_stats:
            grade_stats[grade] = {
                "count": 0,
                "total_students": 0,
                "total_capacity": 0
            }
        grade_stats[grade]["count"] += 1
        grade_stats[grade]["total_students"] += class_obj.current_count
        grade_stats[grade]["total_capacity"] += class_obj.capacity

    # 教师分配统计
    teachers_assigned = len([c for c in active_classes if c.teacher_id])
    teachers_unassigned = total - teachers_assigned

    # 容量统计
    total_capacity = sum(c.capacity for c in active_classes)
    total_students = sum(c.current_count for c in active_classes)
    utilization_rate = (total_students / total_capacity * 100) if total_capacity > 0 else 0

    # 详细班级列表
    class_details = []
    for class_obj in active_classes:
        teacher_name = None
        if class_obj.teacher_id:
            teacher = session.get(User, class_obj.teacher_id)
            if teacher:
                teacher_name = teacher.full_name

        class_details.append({
            "id": class_obj.id,
            "name": class_obj.name,
            "grade": class_obj.grade,
            "teacher_name": teacher_name,
            "current_count": class_obj.current_count,
            "capacity": class_obj.capacity,
            "utilization": f"{(class_obj.current_count / class_obj.capacity * 100):.1f}%" if class_obj.capacity > 0 else "0%"
        })

    return {
        "total_classes": total,
        "total_capacity": total_capacity,
        "total_students": total_students,
        "utilization_rate": f"{utilization_rate:.1f}%",
        "by_grade": grade_stats,
        "teachers": {
            "assigned": teachers_assigned,
            "unassigned": teachers_unassigned
        },
        "class_list": class_details
    }


@router.get("/teacher/{teacher_id}", response_model=dict)
def get_teacher_classes(
    teacher_id: str,
    is_active: bool = Query(True, description="是否活跃"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取教师负责的班级列表

    权限：所有已登录用户
    """
    # 验证教师存在
    teacher = session.get(User, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="教师不存在")
    if teacher.role != "teacher":
        raise HTTPException(status_code=400, detail="指定用户不是教师")

    # 查询教师负责的班级
    statement = select(Class).where(
        Class.teacher_id == teacher_id,
        Class.is_active == is_active
    )
    classes = session.exec(statement).all()

    # 构建响应
    class_list = []
    for class_obj in classes:
        class_dict = class_obj.model_dump()
        class_dict["teacher_name"] = teacher.full_name
        class_list.append(class_dict)

    return {
        "teacher_id": teacher_id,
        "teacher_name": teacher.full_name,
        "total": len(class_list),
        "items": class_list
    }
