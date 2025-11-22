"""
健康记录管理API
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, col
from typing import List, Optional
from datetime import datetime, date

from app.db.database import get_session
from app.models import (
    ChildHealthRecord, HealthRecordCreate, HealthRecordRead, HealthRecordUpdate,
    User, Child,
    VisionStatus, HearingStatus, BloodType,
    GrowthChart, HealthStatistics
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/health-records", tags=["健康记录管理"])


@router.post("", response_model=HealthRecordRead, status_code=201)
def create_health_record(
    record: HealthRecordCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    创建健康记录

    权限：教师、管理员、校医
    """
    if current_user.role not in ["teacher", "admin", "doctor"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 验证幼儿是否存在
    child = session.get(Child, record.child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 创建健康记录
    db_record = ChildHealthRecord(**record.model_dump())

    # 自动计算BMI
    if db_record.height and db_record.weight and not db_record.bmi:
        db_record.bmi = db_record.calculate_bmi()

    session.add(db_record)
    session.commit()
    session.refresh(db_record)

    # 构建响应
    record_read = HealthRecordRead(**db_record.model_dump())
    record_read.child_name = child.name
    record_read.age_months = child.calculated_age_months

    return record_read


@router.get("", response_model=dict)
def get_health_records(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回记录数"),
    child_id: Optional[int] = Query(None, description="幼儿ID"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取健康记录列表（带分页、搜索、过滤）

    权限：所有已登录用户
    """
    # 构建查询
    statement = select(ChildHealthRecord, Child.name).join(
        Child, ChildHealthRecord.child_id == Child.id
    )

    # 应用过滤条件
    if child_id is not None:
        statement = statement.where(ChildHealthRecord.child_id == child_id)
    if start_date:
        statement = statement.where(ChildHealthRecord.record_date >= start_date)
    if end_date:
        statement = statement.where(ChildHealthRecord.record_date <= end_date)

    # 按记录日期降序排列
    statement = statement.order_by(col(ChildHealthRecord.record_date).desc())

    # 获取总数
    count_statement = select(ChildHealthRecord)
    if child_id is not None:
        count_statement = count_statement.where(ChildHealthRecord.child_id == child_id)
    if start_date:
        count_statement = count_statement.where(ChildHealthRecord.record_date >= start_date)
    if end_date:
        count_statement = count_statement.where(ChildHealthRecord.record_date <= end_date)

    total = len(session.exec(count_statement).all())

    # 分页查询
    statement = statement.offset(skip).limit(limit)
    results = session.exec(statement).all()

    # 构建响应
    records = []
    for record, child_name in results:
        record_dict = record.model_dump()
        record_dict["child_name"] = child_name
        records.append(record_dict)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": records
    }


@router.get("/{record_id}", response_model=HealthRecordRead)
def get_health_record(
    record_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取单条健康记录详情

    权限：所有已登录用户
    """
    record = session.get(ChildHealthRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="健康记录不存在")

    # 获取幼儿信息
    child = session.get(Child, record.child_id)
    if not child:
        raise HTTPException(status_code=404, detail="关联幼儿不存在")

    # 构建响应
    record_read = HealthRecordRead(**record.model_dump())
    record_read.child_name = child.name
    record_read.age_months = child.calculated_age_months

    return record_read


@router.put("/{record_id}", response_model=HealthRecordRead)
def update_health_record(
    record_id: int,
    record_update: HealthRecordUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    更新健康记录

    权限：教师、管理员、校医
    """
    if current_user.role not in ["teacher", "admin", "doctor"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 获取健康记录
    record = session.get(ChildHealthRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="健康记录不存在")

    # 更新记录
    update_data = record_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(record, key, value)

    # 如果更新了身高体重，重新计算BMI
    if "height" in update_data or "weight" in update_data:
        record.bmi = record.calculate_bmi()

    record.updated_at = datetime.utcnow()

    session.commit()
    session.refresh(record)

    # 获取幼儿信息
    child = session.get(Child, record.child_id)

    # 构建响应
    record_read = HealthRecordRead(**record.model_dump())
    record_read.child_name = child.name if child else None
    record_read.age_months = child.calculated_age_months if child else None

    return record_read


@router.delete("/{record_id}", response_model=dict)
def delete_health_record(
    record_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    删除健康记录

    权限：管理员
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限操作")

    record = session.get(ChildHealthRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="健康记录不存在")

    session.delete(record)
    session.commit()

    return {"message": "健康记录已删除"}


@router.get("/child/{child_id}/latest", response_model=HealthRecordRead)
def get_latest_health_record(
    child_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿最新的健康记录

    权限：所有已登录用户
    """
    # 验证幼儿是否存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 查询最新记录
    statement = select(ChildHealthRecord).where(
        ChildHealthRecord.child_id == child_id
    ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)

    records = session.exec(statement).all()
    if not records:
        raise HTTPException(status_code=404, detail="该幼儿暂无健康记录")

    record = records[0]

    # 构建响应
    record_read = HealthRecordRead(**record.model_dump())
    record_read.child_name = child.name
    record_read.age_months = child.calculated_age_months

    return record_read


@router.get("/child/{child_id}/growth-chart", response_model=GrowthChart)
def get_growth_chart(
    child_id: int,
    months: int = Query(12, ge=1, le=36, description="查询最近几个月的数据"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿生长曲线数据

    权限：所有已登录用户
    """
    # 验证幼儿是否存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 计算起始日期
    from datetime import timedelta
    end_date = date.today()
    start_date = end_date - timedelta(days=months * 30)

    # 查询健康记录
    statement = select(ChildHealthRecord).where(
        ChildHealthRecord.child_id == child_id,
        ChildHealthRecord.record_date >= start_date,
        ChildHealthRecord.record_date <= end_date
    ).order_by(ChildHealthRecord.record_date)

    records = session.exec(statement).all()

    # 构建生长曲线数据
    growth_chart = GrowthChart(child_id=child_id)

    for record in records:
        if record.record_date:
            growth_chart.dates.append(record.record_date.isoformat())
        if record.height is not None:
            growth_chart.heights.append(record.height)
        if record.weight is not None:
            growth_chart.weights.append(record.weight)
        if record.bmi is not None:
            growth_chart.bmis.append(record.bmi)

    # TODO: 添加标准生长曲线数据（根据年龄和性别）
    # 这里可以根据WHO或中国儿童生长标准添加参考曲线

    return growth_chart


@router.get("/child/{child_id}/statistics", response_model=HealthStatistics)
def get_health_statistics(
    child_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿健康统计信息

    权限：所有已登录用户
    """
    # 验证幼儿是否存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 查询最新健康记录
    statement = select(ChildHealthRecord).where(
        ChildHealthRecord.child_id == child_id
    ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)

    latest_records = session.exec(statement).all()

    # 构建统计信息
    stats = HealthStatistics(
        child_id=child_id,
        child_name=child.name
    )

    if latest_records:
        latest = latest_records[0]
        stats.latest_height = latest.height
        stats.latest_weight = latest.weight
        stats.latest_bmi = latest.bmi

        # 添加健康预警
        warnings = []

        # BMI预警
        if latest.bmi:
            if latest.bmi < 13.5:  # 偏瘦
                warnings.append("体重偏轻，建议加强营养")
            elif latest.bmi > 18.5:  # 超重
                warnings.append("体重偏重，建议增加运动")

        # 视力预警
        if latest.vision_left and latest.vision_left < "4.8":
            warnings.append("左眼视力需要关注")
        if latest.vision_right and latest.vision_right < "4.8":
            warnings.append("右眼视力需要关注")

        # 听力预警
        if latest.hearing_status == "attention":
            warnings.append("听力状态需要复查")

        # 过敏预警
        if latest.allergies:
            warnings.append(f"过敏注意：{latest.allergies}")

        stats.health_warnings = warnings

        # 查询历史记录以判断生长趋势
        # 获取3个月前的记录
        from datetime import timedelta
        three_months_ago = date.today() - timedelta(days=90)
        history_statement = select(ChildHealthRecord).where(
            ChildHealthRecord.child_id == child_id,
            ChildHealthRecord.record_date <= three_months_ago
        ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)

        history_records = session.exec(history_statement).all()
        if history_records:
            history = history_records[0]
            # 计算生长速度
            if history.height and latest.height:
                height_growth = latest.height - history.height
                if height_growth > 3:  # 3个月长高超过3cm
                    stats.growth_trend = "fast"
                elif height_growth < 1:  # 3个月长高不足1cm
                    stats.growth_trend = "slow"
                else:
                    stats.growth_trend = "normal"

    return stats


@router.post("/batch", response_model=dict)
def create_health_records_batch(
    records: List[HealthRecordCreate],
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    批量创建健康记录

    权限：管理员、校医
    """
    if current_user.role not in ["admin", "doctor"]:
        raise HTTPException(status_code=403, detail="无权限操作")

    created_records = []
    failed_records = []

    for record in records:
        try:
            # 验证幼儿是否存在
            child = session.get(Child, record.child_id)
            if not child:
                failed_records.append({
                    "child_id": record.child_id,
                    "error": "幼儿不存在"
                })
                continue

            # 创建健康记录
            db_record = ChildHealthRecord(**record.model_dump())
            if db_record.height and db_record.weight and not db_record.bmi:
                db_record.bmi = db_record.calculate_bmi()

            session.add(db_record)
            created_records.append(record.child_id)

        except Exception as e:
            failed_records.append({
                "child_id": record.child_id,
                "error": str(e)
            })

    session.commit()

    return {
        "success_count": len(created_records),
        "failed_count": len(failed_records),
        "created_child_ids": created_records,
        "failed_records": failed_records
    }