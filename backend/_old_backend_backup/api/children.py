"""
幼儿管理 API 路由
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlmodel import Session, select
from typing import Optional, List
from datetime import datetime

from app.db.database import get_session
from app.models import Child, ChildCreate, ChildUpdate, ChildRead

router = APIRouter()


@router.post("/", response_model=ChildRead)
async def create_child(
    child: ChildCreate,
    session: Session = Depends(get_session)
):
    """创建幼儿记录"""
    db_child = Child.from_orm(child)
    session.add(db_child)
    session.commit()
    session.refresh(db_child)
    return db_child


@router.get("/{child_id}", response_model=ChildRead)
async def get_child(
    child_id: int,
    session: Session = Depends(get_session)
):
    """获取幼儿详情"""
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")
    return child


@router.put("/{child_id}", response_model=ChildRead)
async def update_child(
    child_id: int,
    child_update: ChildUpdate,
    session: Session = Depends(get_session)
):
    """更新幼儿信息"""
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 更新字段
    for key, value in child_update.dict(exclude_unset=True).items():
        setattr(child, key, value)

    child.updated_at = datetime.utcnow()
    session.add(child)
    session.commit()
    session.refresh(child)
    return child


@router.delete("/{child_id}")
async def delete_child(
    child_id: int,
    session: Session = Depends(get_session)
):
    """删除幼儿记录"""
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    session.delete(child)
    session.commit()
    return {"status": "success", "message": "幼儿记录已删除"}


@router.get("/", response_model=List[ChildRead])
async def list_children(
    class_name: Optional[str] = None,
    gender: Optional[str] = None,
    age_min: Optional[int] = Query(None, ge=0),
    age_max: Optional[int] = Query(None, le=72),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session)
):
    """列出幼儿"""
    statement = select(Child)

    # 应用过滤条件
    if class_name:
        statement = statement.where(Child.class_name == class_name)
    if gender:
        statement = statement.where(Child.gender == gender)
    if age_min is not None:
        statement = statement.where(Child.age_month >= age_min)
    if age_max is not None:
        statement = statement.where(Child.age_month <= age_max)

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    children = session.exec(statement).all()
    return children


@router.get("/search/{keyword}")
async def search_children(
    keyword: str,
    session: Session = Depends(get_session)
):
    """搜索幼儿"""
    statement = select(Child).where(
        Child.name.contains(keyword) |
        Child.class_name.contains(keyword)
    )
    children = session.exec(statement).all()
    return children


@router.get("/statistics/summary")
async def get_statistics(
    session: Session = Depends(get_session)
):
    """获取统计信息"""
    from sqlmodel import func

    # 总人数
    total_count = session.exec(select(func.count(Child.id))).first()

    # 性别分布
    gender_stats = session.exec(
        select(Child.gender, func.count(Child.id))
        .group_by(Child.gender)
    ).all()

    # 年龄分布
    age_groups = [
        ("3-4岁", 36, 48),
        ("4-5岁", 48, 60),
        ("5-6岁", 60, 72)
    ]
    age_stats = []
    for label, min_age, max_age in age_groups:
        count = session.exec(
            select(func.count(Child.id))
            .where(Child.age_month >= min_age)
            .where(Child.age_month < max_age)
        ).first()
        age_stats.append({"label": label, "count": count})

    # 班级分布
    class_stats = session.exec(
        select(Child.class_name, func.count(Child.id))
        .group_by(Child.class_name)
    ).all()

    return {
        "total_count": total_count,
        "gender_distribution": dict(gender_stats),
        "age_distribution": age_stats,
        "class_distribution": dict(class_stats)
    }