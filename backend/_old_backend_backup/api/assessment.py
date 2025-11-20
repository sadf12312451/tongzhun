"""
评估管理 API 路由
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlmodel import Session, select
from typing import Optional, List
from datetime import datetime

from app.db.database import get_session
from app.models import Assessment, AssessmentCreate, AssessmentRead

router = APIRouter()


@router.post("/", response_model=AssessmentRead)
async def create_assessment(
    assessment: AssessmentCreate,
    session: Session = Depends(get_session)
):
    """创建评估记录"""
    db_assessment = Assessment.from_orm(assessment)
    session.add(db_assessment)
    session.commit()
    session.refresh(db_assessment)
    return db_assessment


@router.get("/{assessment_id}", response_model=AssessmentRead)
async def get_assessment(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """获取评估详情"""
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")
    return assessment


@router.get("/child/{child_id}", response_model=List[AssessmentRead])
async def get_child_assessments(
    child_id: int,
    session: Session = Depends(get_session)
):
    """获取幼儿的所有评估记录"""
    statement = select(Assessment).where(Assessment.child_id == child_id)
    assessments = session.exec(statement).all()
    return assessments


@router.delete("/{assessment_id}")
async def delete_assessment(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """删除评估记录"""
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    session.delete(assessment)
    session.commit()
    return {"status": "success", "message": "评估记录已删除"}


@router.get("/", response_model=List[AssessmentRead])
async def list_assessments(
    assessment_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session)
):
    """列出评估记录"""
    statement = select(Assessment)

    # 应用过滤条件
    if assessment_type:
        statement = statement.where(Assessment.assessment_type == assessment_type)
    if start_date:
        statement = statement.where(Assessment.created_at >= start_date)
    if end_date:
        statement = statement.where(Assessment.created_at <= end_date)

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    assessments = session.exec(statement).all()
    return assessments


@router.get("/statistics/overview")
async def get_assessment_statistics(
    session: Session = Depends(get_session)
):
    """获取评估统计信息"""
    from sqlmodel import func

    # 总评估数
    total_count = session.exec(select(func.count(Assessment.id))).first()

    # 按类型统计
    type_stats = session.exec(
        select(Assessment.assessment_type, func.count(Assessment.id))
        .group_by(Assessment.assessment_type)
    ).all()

    # 平均分统计
    avg_scores = session.exec(
        select(
            func.avg(Assessment.health_score).label("health"),
            func.avg(Assessment.language_score).label("language"),
            func.avg(Assessment.social_score).label("social"),
            func.avg(Assessment.science_score).label("science"),
            func.avg(Assessment.art_score).label("art")
        )
    ).first()

    return {
        "total_count": total_count,
        "type_distribution": dict(type_stats),
        "average_scores": {
            "health": round(avg_scores[0], 2) if avg_scores[0] else 0,
            "language": round(avg_scores[1], 2) if avg_scores[1] else 0,
            "social": round(avg_scores[2], 2) if avg_scores[2] else 0,
            "science": round(avg_scores[3], 2) if avg_scores[3] else 0,
            "art": round(avg_scores[4], 2) if avg_scores[4] else 0
        }
    }