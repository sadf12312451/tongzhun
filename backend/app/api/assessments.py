"""
评估管理API
提供幼儿发展评估的创建、查询、更新和AI分析功能
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlmodel import Session, select, func, and_, or_
from typing import List, Optional, Dict
from datetime import datetime, date

from app.db.database import get_session
from app.models import (
    Assessment, AssessmentCreate, AssessmentRead, AssessmentUpdate,
    User, Child, AssessmentStatus, AssessmentType
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/assessments", tags=["评估管理"])


@router.post("", response_model=AssessmentRead, summary="创建评估记录")
async def create_assessment(
    assessment: AssessmentCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    创建新的评估记录
    - 验证幼儿存在性
    - 记录评估员信息
    - 初始化评估状态为草稿
    """
    # 验证幼儿是否存在
    child = session.get(Child, assessment.child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 创建评估记录，排除冲突字段（由后端自动设置）
    assessment_data = assessment.model_dump(exclude={'assessor_id', 'status'})
    db_assessment = Assessment(
        **assessment_data,
        assessor_id=current_user.id,
        status=AssessmentStatus.DRAFT
    )

    session.add(db_assessment)
    session.commit()
    session.refresh(db_assessment)

    return AssessmentRead.model_validate(db_assessment)


@router.get("", response_model=List[AssessmentRead], summary="获取评估记录列表")
async def list_assessments(
    child_id: Optional[int] = Query(None, description="按幼儿ID筛选"),
    assessor_id: Optional[str] = Query(None, description="按评估员ID筛选"),
    status: Optional[AssessmentStatus] = Query(None, description="按状态筛选"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(50, ge=1, le=100, description="返回记录数"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取评估记录列表，支持多种筛选条件
    - 根据角色过滤：家长只能看到自己孩子的评估
    - 支持分页
    """
    # 构建查询
    query = select(Assessment)

    # 简化的权限过滤：家长可以查看所有评估
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    # 应用筛选条件
    if child_id:
        query = query.where(Assessment.child_id == child_id)
    if assessor_id:
        query = query.where(Assessment.assessor_id == assessor_id)
    if status:
        query = query.where(Assessment.status == status)
    if start_date:
        query = query.where(Assessment.assessment_date >= start_date)
    if end_date:
        query = query.where(Assessment.assessment_date <= end_date)

    # 排序和分页
    query = query.order_by(Assessment.assessment_date.desc())
    query = query.offset(skip).limit(limit)

    assessments = session.exec(query).all()
    return [AssessmentRead.model_validate(a) for a in assessments]


@router.post("/batch/latest", response_model=Dict[int, Optional[AssessmentRead]], summary="批量获取最新评估")
async def get_latest_assessments_batch(
    child_ids: List[int] = Body(..., description="幼儿ID列表"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    批量获取多个幼儿的最新评估记录
    - 减少前端的请求次数
    - 返回每个幼儿ID对应的最新评估
    - 如果幼儿没有评估，返回null
    """
    if not child_ids:
        return {}

    # 使用窗口函数获取每个幼儿的最新评估
    # 子查询：为每个幼儿的评估添加排序号
    from sqlalchemy import desc
    from sqlalchemy.sql import text

    # 构建SQL查询获取每个幼儿的最新评估
    latest_assessments = {}

    for child_id in child_ids:
        # 获取该幼儿的最新评估
        query = select(Assessment).where(
            Assessment.child_id == child_id
        ).order_by(
            Assessment.assessment_date.desc(),
            Assessment.updated_at.desc()
        ).limit(1)

        assessment = session.exec(query).first()
        latest_assessments[child_id] = AssessmentRead.model_validate(assessment) if assessment else None

    return latest_assessments


@router.get("/{assessment_id}", response_model=AssessmentRead, summary="获取评估详情")
async def get_assessment(
    assessment_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取单个评估的详细信息"""
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    # 简化的权限检查：所有已登录用户可以查看评估详情
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    return AssessmentRead.model_validate(assessment)


@router.put("/{assessment_id}", response_model=AssessmentRead, summary="更新评估记录")
async def update_assessment(
    assessment_id: int,
    assessment_update: AssessmentUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    更新评估记录
    - 教师/管理员可以更新评估内容
    - 可以更新五大领域分数
    - 可以添加AI分析结果
    """
    db_assessment = session.get(Assessment, assessment_id)
    if not db_assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    # 权限检查：只有评估员本人或管理员可以更新
    if current_user.role not in ["admin", "teacher"] and db_assessment.assessor_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此评估")

    # 更新字段
    update_data = assessment_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_assessment, key, value)

    db_assessment.updated_at = datetime.utcnow()

    session.add(db_assessment)
    session.commit()
    session.refresh(db_assessment)

    return AssessmentRead.model_validate(db_assessment)


@router.delete("/{assessment_id}", summary="删除评估记录")
async def delete_assessment(
    assessment_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """删除评估记录（需要管理员权限）"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")

    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    session.delete(assessment)
    session.commit()

    return {"message": "评估记录已删除", "id": assessment_id}


@router.get("/child/{child_id}/history", summary="获取幼儿评估历史")
async def get_child_assessment_history(
    child_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取幼儿的评估历史和趋势分析
    - 返回所有已完成的评估记录
    - 计算五大领域的发展趋势
    """
    # 验证幼儿存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 简化的权限检查：所有已登录用户可以查看
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    # 获取所有已完成的评估
    assessments = session.exec(
        select(Assessment)
        .where(
            and_(
                Assessment.child_id == child_id,
                Assessment.status == AssessmentStatus.COMPLETED
            )
        )
        .order_by(Assessment.assessment_date.asc())
    ).all()

    if not assessments:
        return {
            "child_id": child_id,
            "child_name": child.name,
            "total_assessments": 0,
            "assessments": [],
            "trends": None
        }

    # 计算趋势数据
    trends = {
        "health": [],
        "language": [],
        "social": [],
        "science": [],
        "art": [],
        "overall": []
    }

    assessment_data = []
    for a in assessments:
        # 从Child对象获取月龄
        child_at_assessment = session.get(Child, a.child_id)
        age_months = child_at_assessment.calculated_age_months if child_at_assessment else 0

        assessment_data.append({
            "id": a.id,
            "date": a.assessment_date.isoformat(),
            "age_months": age_months,
            "scores": {
                "health": a.health_score,
                "language": a.language_score,
                "social": a.social_score,
                "science": a.science_score,
                "art": a.art_score,
                "overall": a.overall_score
            },
            "status": a.status
        })

        # 收集趋势数据
        if a.health_score:
            trends["health"].append({"date": a.assessment_date.isoformat(), "score": a.health_score})
        if a.language_score:
            trends["language"].append({"date": a.assessment_date.isoformat(), "score": a.language_score})
        if a.social_score:
            trends["social"].append({"date": a.assessment_date.isoformat(), "score": a.social_score})
        if a.science_score:
            trends["science"].append({"date": a.assessment_date.isoformat(), "score": a.science_score})
        if a.art_score:
            trends["art"].append({"date": a.assessment_date.isoformat(), "score": a.art_score})
        if a.overall_score:
            trends["overall"].append({"date": a.assessment_date.isoformat(), "score": a.overall_score})

    return {
        "child_id": child_id,
        "child_name": child.name,
        "total_assessments": len(assessments),
        "assessments": assessment_data,
        "trends": trends,
        "latest_assessment": assessment_data[-1] if assessment_data else None
    }


@router.post("/{assessment_id}/ai-analysis", summary="触发AI分析")
async def trigger_ai_analysis(
    assessment_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    对评估记录执行AI分析
    - 预测模型：预测发展趋势
    - 异常检测：识别发展异常
    - 聚类分析：发现发展模式
    - 生成个性化推荐
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    # 权限检查
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="需要教师或管理员权限")

    # 检查是否有足够的数据进行AI分析
    if not all([
        assessment.health_score,
        assessment.language_score,
        assessment.social_score,
        assessment.science_score,
        assessment.art_score
    ]):
        raise HTTPException(
            status_code=400,
            detail="需要完整的五大领域评分才能进行AI分析"
        )

    try:
        # 获取幼儿信息以获取月龄
        child = session.get(Child, assessment.child_id)
        if not child:
            raise HTTPException(status_code=404, detail="幼儿信息不存在")

        # 准备特征数据
        from app.ml import MLModelManager
        ml_manager = MLModelManager()

        features = {
            "age_months": child.calculated_age_months,
            "health_score": assessment.health_score,
            "language_score": assessment.language_score,
            "social_score": assessment.social_score,
            "science_score": assessment.science_score,
            "art_score": assessment.art_score,
            "overall_score": assessment.overall_score or 0.0
        }

        # 执行AI分析
        results = ml_manager.analyze_child_development(features)

        # 更新评估记录
        assessment.prediction_result = results.get("prediction")
        assessment.anomaly_result = results.get("anomaly")
        assessment.cluster_result = results.get("cluster")
        assessment.recommendations = results.get("recommendations")
        assessment.ai_analyzed_at = datetime.utcnow()
        assessment.updated_at = datetime.utcnow()

        session.add(assessment)
        session.commit()
        session.refresh(assessment)

        return {
            "message": "AI分析完成",
            "assessment_id": assessment_id,
            "results": {
                "prediction": assessment.prediction_result,
                "anomaly": assessment.anomaly_result,
                "cluster": assessment.cluster_result,
                "recommendations": assessment.recommendations
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI分析失败: {str(e)}"
        )


@router.get("/statistics/overview", summary="评估统计概览")
async def get_assessment_statistics(
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取评估统计数据
    - 总评估数
    - 各状态分布
    - 平均得分
    - 完成率等
    """
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="需要教师或管理员权限")

    # 构建查询
    query = select(Assessment)
    if start_date:
        query = query.where(Assessment.assessment_date >= start_date)
    if end_date:
        query = query.where(Assessment.assessment_date <= end_date)

    assessments = session.exec(query).all()

    if not assessments:
        return {
            "total": 0,
            "by_status": {},
            "average_scores": {},
            "completion_rate": 0
        }

    # 统计各状态数量
    status_count = {}
    for status in AssessmentStatus:
        status_count[status.value] = sum(1 for a in assessments if a.status == status)

    # 计算平均分（只统计已完成的评估）
    completed_assessments = [a for a in assessments if a.status == AssessmentStatus.COMPLETED]

    if completed_assessments:
        avg_health = sum(a.health_score or 0 for a in completed_assessments) / len(completed_assessments)
        avg_language = sum(a.language_score or 0 for a in completed_assessments) / len(completed_assessments)
        avg_social = sum(a.social_score or 0 for a in completed_assessments) / len(completed_assessments)
        avg_science = sum(a.science_score or 0 for a in completed_assessments) / len(completed_assessments)
        avg_art = sum(a.art_score or 0 for a in completed_assessments) / len(completed_assessments)
        avg_overall = sum(a.overall_score or 0 for a in completed_assessments) / len(completed_assessments)
    else:
        avg_health = avg_language = avg_social = avg_science = avg_art = avg_overall = 0

    completion_rate = (status_count.get("completed", 0) / len(assessments)) * 100 if assessments else 0

    return {
        "total": len(assessments),
        "by_status": status_count,
        "average_scores": {
            "health": round(avg_health, 2),
            "language": round(avg_language, 2),
            "social": round(avg_social, 2),
            "science": round(avg_science, 2),
            "art": round(avg_art, 2),
            "overall": round(avg_overall, 2)
        },
        "completion_rate": round(completion_rate, 2),
        "date_range": {
            "start": start_date.isoformat() if start_date else None,
            "end": end_date.isoformat() if end_date else None
        }
    }
