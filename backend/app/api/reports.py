"""
报告生成与管理API
提供AI评估报告的生成、查询、分享和导出功能
"""
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlmodel import Session, select, and_
from typing import List, Optional
from datetime import datetime, timedelta, date
import secrets
import hashlib
import asyncio
import logging
import json
from concurrent.futures import ThreadPoolExecutor
import threading

from app.db.database import get_session
from app.models import (
    Report, ReportCreate, ReportRead, ReportUpdate,
    Assessment, User, Child, ChildHealthRecord,
    ReportType, ReportFormat, ReportStatus
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/reports", tags=["报告管理"])
logger = logging.getLogger(__name__)

# 创建线程池执行器（用于真正的异步执行）
executor = ThreadPoolExecutor(max_workers=3, thread_name_prefix="report_generator")


def generate_share_code(report_id: int) -> str:
    """生成唯一的分享码"""
    random_part = secrets.token_urlsafe(12)
    hash_part = hashlib.md5(f"{report_id}{datetime.utcnow().timestamp()}".encode()).hexdigest()[:8]
    return f"{random_part}-{hash_part}"


@router.post("", response_model=ReportRead, summary="生成报告")
async def create_report(
    report: ReportCreate,
    use_llm: bool = Query(True, description="是否使用LLM智能分析"),
    observation_period: str = Query("1month", description="观察记录时间范围（1week/1month/3months）"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    从评估记录生成智能报告（异步处理）
    - 立即返回报告记录（状态为generating）
    - 在独立线程中进行实际的报告生成
    - 使用LLM进行深度分析
    - 集成RAG系统检索政策依据
    """
    # 验证评估记录
    assessment = session.get(Assessment, report.assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    # 验证observation_period参数
    if observation_period not in ["1week", "1month", "3months"]:
        raise HTTPException(
            status_code=400,
            detail="时间范围参数错误，必须是 1week/1month/3months"
        )

    # 立即创建报告记录（状态为generating）
    from app.models import Report as ReportModel

    db_report = ReportModel(
        child_id=assessment.child_id,  # 从评估记录获取child_id
        assessment_id=report.assessment_id,
        report_type=report.report_type,
        format=report.format,
        title=report.title or f"评估报告-{datetime.now().strftime('%Y%m%d')}",
        content="{}",  # 初始内容为空
        file_path=None,
        status=ReportStatus.generating,  # 生成中状态
        generated_by=str(current_user.id),  # 转换为字符串
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    session.add(db_report)
    session.commit()
    session.refresh(db_report)

    logger.info(f"✅ 创建报告记录 ID: {db_report.id}, 状态: generating")

    # 使用线程池执行报告生成（真正的异步，不阻塞主线程）
    executor.submit(
        generate_report_in_thread,
        report_id=db_report.id,
        assessment_id=assessment.id,
        report_type=report.report_type.value,
        format=report.format.value,
        use_llm=use_llm,
        observation_period=observation_period,
        generated_by=current_user.id
    )

    logger.info(f"📝 报告 {db_report.id} 已提交到线程池")

    return ReportRead.model_validate(db_report)


def generate_report_in_thread(
    report_id: int,
    assessment_id: int,
    report_type: str,
    format: str,
    use_llm: bool,
    observation_period: str,
    generated_by: int
):
    """
    在独立线程中生成报告（同步函数）
    """
    logger.info(f"🔄 线程 {threading.current_thread().name} 开始生成报告 {report_id}")

    # 创建新的数据库会话（线程安全）
    from app.db.database import SessionLocal
    from app.models import Report as ReportModel, Assessment

    session = SessionLocal()

    try:
        # 获取报告和评估记录
        db_report = session.get(ReportModel, report_id)
        assessment = session.get(Assessment, assessment_id)

        if not db_report or not assessment:
            logger.error(f"❌ 报告 {report_id} 或评估 {assessment_id} 不存在")
            return

        # 使用增强报告服务生成报告
        from app.services.enhanced_report_service import EnhancedReportService
        import asyncio

        report_service = EnhancedReportService(session)

        # 生成报告内容（在新的事件循环中运行异步代码）
        logger.info(f"📊 正在为报告 {report_id} 生成内容...")

        # 创建新的事件循环（线程安全）
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            # 在新的事件循环中运行异步函数
            generated_report = loop.run_until_complete(
                report_service.generate_intelligent_report(
                    assessment=assessment,
                    report_type=report_type,
                    format=format,
                    use_llm=use_llm,
                    generated_by=generated_by,
                    observation_period=observation_period,
                    report_id=report_id  # 传递现有报告ID
                )
            )

            # 更新报告内容和状态
            db_report.content = generated_report.content
            db_report.file_path = generated_report.file_path
            db_report.status = ReportStatus.completed
            db_report.updated_at = datetime.utcnow()

            session.commit()

            logger.info(f"✅ 报告 {report_id} 生成完成")

        finally:
            loop.close()

    except Exception as e:
        logger.error(f"❌ 生成报告 {report_id} 失败: {str(e)}")

        # 更新报告状态为失败
        if db_report:
            db_report.status = ReportStatus.failed  # 失败状态
            db_report.content = json.dumps({
                "error": str(e),
                "message": "报告生成失败，请重试"
            }, ensure_ascii=False)
            db_report.updated_at = datetime.utcnow()
            session.commit()

    finally:
        session.close()
        logger.info(f"🔚 线程 {threading.current_thread().name} 完成报告 {report_id} 生成")


async def generate_report_content(
    assessment: Assessment,
    report_type: ReportType,
    session: Session
) -> dict:
    """
    根据评估数据生成报告内容
    使用RAG系统和知识图谱提供政策依据
    """
    child = session.get(Child, assessment.child_id)

    # 查询最新健康记录
    from sqlmodel import col
    health_record = None
    try:
        health_statement = select(ChildHealthRecord).where(
            ChildHealthRecord.child_id == assessment.child_id
        ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)
        health_records = session.exec(health_statement).all()
        if health_records:
            health_record = health_records[0]
    except Exception as e:
        logger.warning(f"查询健康记录失败: {e}")

    # 基础信息
    content = {
        "child_info": {
            "name": child.name,
            "gender": child.gender,
            "age_months": child.calculated_age_months,
            "class_name": ""  # 可以通过class_id查询
        },
        "assessment_info": {
            "date": assessment.assessment_date.isoformat(),
            "assessor": assessment.assessor_id,
            "age_months": child.calculated_age_months  # 从Child获取
        },
        "scores": {
            "health": assessment.health_score,
            "language": assessment.language_score,
            "social": assessment.social_score,
            "science": assessment.science_score,
            "art": assessment.art_score,
            "overall": assessment.overall_score
        }
    }

    # 添加健康档案数据
    if health_record:
        content["health_record"] = {
            "height": health_record.height,
            "weight": health_record.weight,
            "bmi": health_record.bmi,
            "head_circumference": health_record.head_circumference,
            "vision_left": health_record.vision_left,
            "vision_right": health_record.vision_right,
            "hearing_left": health_record.hearing_left,
            "hearing_right": health_record.hearing_right,
            "blood_type": health_record.blood_type,
            "allergies": health_record.allergies,
            "record_date": health_record.record_date.isoformat() if health_record.record_date else None
        }
    else:
        content["health_record"] = None

    # 添加AI分析结果
    if assessment.prediction_result:
        content["prediction"] = assessment.prediction_result
    if assessment.anomaly_result:
        content["anomaly"] = assessment.anomaly_result
    if assessment.cluster_result:
        content["cluster"] = assessment.cluster_result
    if assessment.recommendations:
        content["recommendations"] = assessment.recommendations

    # 根据报告类型添加特定内容
    if report_type == ReportType.COMPREHENSIVE:
        # 综合报告：包含所有维度的详细分析
        content["detailed_analysis"] = await generate_comprehensive_analysis(assessment, session)

    elif report_type == ReportType.DEVELOPMENT:
        # 发展趋势报告：对比历史数据
        content["trend_analysis"] = await generate_trend_analysis(assessment, session)

    elif report_type == ReportType.COMPARISON:
        # 同龄对比报告：与同年龄段儿童对比
        content["peer_comparison"] = await generate_peer_comparison(assessment, session)

    elif report_type == ReportType.INTERVENTION:
        # 干预建议报告：针对性的教育建议
        content["intervention_plan"] = await generate_intervention_plan(assessment, session)

    # 添加政策依据（使用RAG系统）
    try:
        from app.rag import create_rag_system
        rag = create_rag_system()

        # 为每个领域查询政策依据
        policy_references = {}
        domains = ["健康", "语言", "社会", "科学", "艺术"]
        age_months = child.calculated_age_months  # 从Child获取月龄
        for domain in domains:
            query = f"{age_months}月龄儿童{domain}发展标准"
            results = rag.search(query, k=2)
            if results:
                policy_references[domain] = results

        content["policy_references"] = policy_references
    except Exception as e:
        content["policy_references"] = {"error": str(e)}

    return content


async def generate_comprehensive_analysis(assessment: Assessment, session: Session) -> dict:
    """生成综合分析内容"""
    analysis = {
        "strengths": [],
        "areas_for_improvement": [],
        "developmental_milestones": [],
        "recommendations": []
    }

    # 识别优势领域
    scores = [
        ("健康", assessment.health_score),
        ("语言", assessment.language_score),
        ("社会", assessment.social_score),
        ("科学", assessment.science_score),
        ("艺术", assessment.art_score)
    ]
    scores.sort(key=lambda x: x[1] or 0, reverse=True)

    if scores[0][1] and scores[0][1] >= 4.0:
        analysis["strengths"].append(f"{scores[0][0]}领域表现优秀，得分{scores[0][1]}")
    if scores[1][1] and scores[1][1] >= 4.0:
        analysis["strengths"].append(f"{scores[1][0]}领域表现良好，得分{scores[1][1]}")

    # 识别需要改进的领域
    if scores[-1][1] and scores[-1][1] < 3.0:
        analysis["areas_for_improvement"].append(f"{scores[-1][0]}领域需要关注，得分{scores[-1][1]}")
    if scores[-2][1] and scores[-2][1] < 3.0:
        analysis["areas_for_improvement"].append(f"{scores[-2][0]}领域需要加强，得分{scores[-2][1]}")

    return analysis


async def generate_trend_analysis(assessment: Assessment, session: Session) -> dict:
    """生成发展趋势分析"""
    # 获取该幼儿的历史评估
    previous_assessments = session.exec(
        select(Assessment)
        .where(
            and_(
                Assessment.child_id == assessment.child_id,
                Assessment.assessment_date < assessment.assessment_date,
                Assessment.status == "completed"
            )
        )
        .order_by(Assessment.assessment_date.desc())
        .limit(3)
    ).all()

    trends = {
        "has_history": len(previous_assessments) > 0,
        "comparison_count": len(previous_assessments),
        "trends": {}
    }

    if previous_assessments:
        latest_prev = previous_assessments[0]
        # 计算各领域变化
        domains = {
            "health": (assessment.health_score, latest_prev.health_score),
            "language": (assessment.language_score, latest_prev.language_score),
            "social": (assessment.social_score, latest_prev.social_score),
            "science": (assessment.science_score, latest_prev.science_score),
            "art": (assessment.art_score, latest_prev.art_score)
        }

        for domain, (current, previous) in domains.items():
            if current and previous:
                change = current - previous
                trends["trends"][domain] = {
                    "current": current,
                    "previous": previous,
                    "change": round(change, 2),
                    "direction": "上升" if change > 0 else ("下降" if change < 0 else "持平")
                }

    return trends


async def generate_peer_comparison(assessment: Assessment, session: Session) -> dict:
    """生成同龄对比分析"""
    # 获取幼儿当前月龄
    child = session.get(Child, assessment.child_id)
    if not child:
        return {"has_peers": False, "message": "幼儿信息不存在"}

    age_months = child.calculated_age_months

    # 获取同年龄段的其他幼儿评估数据
    age_range_min = age_months - 3
    age_range_max = age_months + 3

    # 查询同龄幼儿的评估（通过Child的月龄范围）
    # 注意：这里需要关联Child表来过滤年龄
    peer_assessments = []
    all_assessments = session.exec(
        select(Assessment)
        .where(
            and_(
                Assessment.child_id != assessment.child_id,
                Assessment.status == "completed"
            )
        )
    ).all()

    # 手动过滤同龄评估
    for a in all_assessments:
        a_child = session.get(Child, a.child_id)
        if a_child and abs(a_child.calculated_age_months - age_months) <= 3:
            peer_assessments.append(a)

    if not peer_assessments:
        return {
            "has_peers": False,
            "message": "暂无同龄对比数据"
        }

    # 计算同龄平均分
    avg_scores = {
        "health": sum(a.health_score or 0 for a in peer_assessments) / len(peer_assessments),
        "language": sum(a.language_score or 0 for a in peer_assessments) / len(peer_assessments),
        "social": sum(a.social_score or 0 for a in peer_assessments) / len(peer_assessments),
        "science": sum(a.science_score or 0 for a in peer_assessments) / len(peer_assessments),
        "art": sum(a.art_score or 0 for a in peer_assessments) / len(peer_assessments)
    }

    comparison = {
        "has_peers": True,
        "peer_count": len(peer_assessments),
        "age_range": f"{age_range_min}-{age_range_max}个月",
        "comparisons": {}
    }

    # 对比各领域
    for domain in ["health", "language", "social", "science", "art"]:
        current_score = getattr(assessment, f"{domain}_score")
        peer_avg = avg_scores[domain]

        if current_score:
            diff = current_score - peer_avg
            comparison["comparisons"][domain] = {
                "child_score": current_score,
                "peer_average": round(peer_avg, 2),
                "difference": round(diff, 2),
                "status": "高于平均" if diff > 0.3 else ("低于平均" if diff < -0.3 else "接近平均")
            }

    return comparison


async def generate_intervention_plan(assessment: Assessment, session: Session) -> dict:
    """生成干预建议方案"""
    plan = {
        "priority_areas": [],
        "short_term_goals": [],
        "long_term_goals": [],
        "activities": [],
        "parent_guidance": []
    }

    # 识别需要优先关注的领域
    domains = {
        "健康": assessment.health_score,
        "语言": assessment.language_score,
        "社会": assessment.social_score,
        "科学": assessment.science_score,
        "艺术": assessment.art_score
    }

    for domain, score in domains.items():
        if score and score < 3.0:
            plan["priority_areas"].append({
                "domain": domain,
                "current_score": score,
                "target_score": 3.5,
                "urgency": "高" if score < 2.5 else "中"
            })

    # 从AI推荐中提取建议
    if assessment.recommendations:
        recommendations = assessment.recommendations
        if isinstance(recommendations, dict):
            plan["short_term_goals"] = recommendations.get("short_term", [])
            plan["long_term_goals"] = recommendations.get("long_term", [])
            plan["activities"] = recommendations.get("activities", [])
            plan["parent_guidance"] = recommendations.get("parent_tips", [])

    return plan


@router.get("", response_model=List[ReportRead], summary="获取报告列表")
async def list_reports(
    assessment_id: Optional[int] = Query(None, description="按评估ID筛选"),
    report_type: Optional[ReportType] = Query(None, description="按报告类型筛选"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取报告列表，支持筛选和分页"""
    query = select(Report)

    # 简化的权限过滤：所有已登录用户可以查看报告列表
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    # 应用筛选
    if assessment_id:
        query = query.where(Report.assessment_id == assessment_id)
    if report_type:
        query = query.where(Report.report_type == report_type)
    if start_date:
        query = query.where(Report.created_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        query = query.where(Report.created_at <= datetime.combine(end_date, datetime.max.time()))

    # 排序和分页
    query = query.order_by(Report.created_at.desc())
    query = query.offset(skip).limit(limit)

    reports = session.exec(query).all()
    return [ReportRead.model_validate(r) for r in reports]


@router.get("/{report_id}/status", summary="获取报告生成状态")
async def get_report_status(
    report_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取报告生成状态
    返回报告的当前状态：processing/completed/draft（failed）
    """
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    # 简化的权限检查
    # TODO: 添加更严格的权限验证

    return {
        "id": report.id,
        "status": report.status.value if hasattr(report.status, 'value') else report.status,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "updated_at": report.updated_at.isoformat() if report.updated_at else None,
        "has_content": bool(report.content and report.content != "{}")
    }


@router.get("/{report_id}", response_model=ReportRead, summary="获取报告详情")
async def get_report(
    report_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取单个报告的详细信息"""
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    # 简化的权限检查：所有已登录用户可以查看报告详情
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    # 更新浏览次数
    report.view_count = (report.view_count or 0) + 1
    # 注释掉 last_viewed_at，数据库表中没有此字段
    # report.last_viewed_at = datetime.utcnow()
    session.add(report)
    session.commit()

    return ReportRead.model_validate(report)


@router.post("/{report_id}/share", summary="生成分享链接")
async def share_report(
    report_id: int,
    expires_hours: int = Query(72, ge=1, le=720, description="分享有效期（小时）"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    生成报告分享码和链接
    - 默认有效期72小时
    - 分享码可用于无需登录访问
    """
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    # 简化的权限检查：所有已登录用户可以分享报告
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    # 生成分享码
    share_code = generate_share_code(report_id)
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)

    report.share_code = share_code
    report.share_expires_at = expires_at

    session.add(report)
    session.commit()

    return {
        "report_id": report_id,
        "share_code": share_code,
        "share_url": f"/api/reports/shared/{share_code}",
        "expires_at": expires_at.isoformat(),
        "expires_in_hours": expires_hours
    }


@router.get("/shared/{share_code}", response_model=ReportRead, summary="通过分享码访问报告")
async def get_shared_report(
    share_code: str,
    session: Session = Depends(get_session)
):
    """通过分享码访问报告（无需登录）"""
    report = session.exec(
        select(Report).where(Report.share_code == share_code)
    ).first()

    if not report:
        raise HTTPException(status_code=404, detail="分享链接不存在")

    # 检查是否过期
    if report.share_expires_at and report.share_expires_at < datetime.utcnow():
        raise HTTPException(status_code=410, detail="分享链接已过期")

    # 更新浏览次数
    report.view_count = (report.view_count or 0) + 1
    report.last_viewed_at = datetime.utcnow()
    session.add(report)
    session.commit()

    return ReportRead.model_validate(report)


@router.post("/{report_id}/export", summary="导出报告")
async def export_report(
    report_id: int,
    format: ReportFormat = Query(ReportFormat.html, description="导出格式"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    导出报告为不同格式（混合方案）
    - 优先返回已生成的文件
    - 动态渲染其他格式
    - 支持 HTML/Markdown/JSON/PDF/Word
    """
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    # 简化的权限检查：所有已登录用户可以导出报告
    # TODO: 如果需要更严格的权限控制，需要在 Child 模型中添加 parent_id 字段

    try:
        import base64
        from pathlib import Path

        # 方案1: 如果格式匹配且有文件路径，直接读取文件
        if report.format == format and report.file_path:
            file_path = Path(report.file_path)

            if file_path.exists():
                # 判断是否是二进制文件
                is_binary = format in [ReportFormat.pdf, ReportFormat.docx]

                if is_binary:
                    # 二进制文件读取并base64编码
                    with open(file_path, 'rb') as f:
                        binary_content = f.read()

                    return {
                        "format": format.value,
                        "content": base64.b64encode(binary_content).decode('utf-8'),
                        "filename": f"report_{report_id}.{format.value}",
                        "source": "cached_file",
                        "encoding": "base64"
                    }
                else:
                    # 文本文件直接读取
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                    return {
                        "format": format.value,
                        "content": content,
                        "filename": f"report_{report_id}.{format.value}",
                        "source": "cached_file"
                    }

        # 方案2: 动态渲染（格式不匹配或文件不存在）
        from app.services.enhanced_report_service import EnhancedReportService
        import json

        report_service = EnhancedReportService(session)

        # 解析 content（现在是 JSON 字符串）
        try:
            content_dict = json.loads(report.content) if isinstance(report.content, str) else report.content
        except:
            content_dict = {}

        # JSON格式直接返回数据（格式化输出）
        if format == ReportFormat.json:
            return {
                "format": "json",
                "content": json.dumps(content_dict, ensure_ascii=False, indent=2),  # 格式化JSON
                "filename": f"report_{report_id}.json",
                "source": "database"
            }

        # PDF和Word格式需要特殊处理，不调用render_content
        if format == ReportFormat.pdf:
            # 生成PDF文件
            from tempfile import NamedTemporaryFile
            import os

            try:
                # 创建临时HTML文件（使用PDF专用模板）
                with NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as tmp_html:
                    html_content = await report_service.render_content(content_dict, 'pdf_html')  # 使用pdf专用模板
                    tmp_html.write(html_content)
                    tmp_html_path = tmp_html.name

                # 创建临时PDF文件
                with NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_pdf:
                    tmp_pdf_path = tmp_pdf.name

                # 使用weasyprint转换
                from weasyprint import HTML
                HTML(filename=tmp_html_path).write_pdf(tmp_pdf_path)

                # 读取PDF内容
                with open(tmp_pdf_path, 'rb') as f:
                    pdf_content = f.read()

                # 清理临时文件
                os.unlink(tmp_html_path)
                os.unlink(tmp_pdf_path)

                return {
                    "format": "pdf",
                    "content": base64.b64encode(pdf_content).decode('utf-8'),
                    "filename": f"report_{report_id}.pdf",
                    "source": "dynamic_render",
                    "encoding": "base64"
                }
            except Exception as e:
                # 如果PDF生成失败，尝试返回HTML
                try:
                    html_fallback = await report_service.render_content(content_dict, 'html')
                    return {
                        "format": "html",
                        "content": html_fallback,
                        "filename": f"report_{report_id}.html",
                        "source": "fallback",
                        "error": f"PDF生成失败: {str(e)}"
                    }
                except:
                    # 如果连HTML也失败，返回错误
                    raise HTTPException(
                        status_code=500,
                        detail=f"PDF生成失败: {str(e)}"
                    )

        elif format == ReportFormat.docx:
            # 生成Word文件
            from tempfile import NamedTemporaryFile
            import os

            try:
                from docx import Document
                from docx.shared import Pt
                from docx.enum.text import WD_ALIGN_PARAGRAPH

                # 创建Word文档
                doc = Document()

                # 添加标题
                title = doc.add_heading(content_dict.get('title', '评估报告'), 0)
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER

                # 添加基本信息
                doc.add_heading('基本信息', level=1)
                child_info = content_dict.get('child_info', {})
                doc.add_paragraph(f"姓名：{child_info.get('name', '')}")
                doc.add_paragraph(f"性别：{child_info.get('gender', '')}")
                doc.add_paragraph(f"年龄：{child_info.get('age', '')}")
                doc.add_paragraph(f"班级：{child_info.get('class', '')}")

                # 添加评估分数
                doc.add_heading('发展评估', level=1)
                scores = content_dict.get('assessment_scores', {})
                table = doc.add_table(rows=2, cols=5)
                table.style = 'Light Grid Accent 1'

                headers = ['健康', '语言', '社会', '科学', '艺术']
                for i, header in enumerate(headers):
                    table.cell(0, i).text = header

                score_values = [
                    str(scores.get('health', 0)),
                    str(scores.get('language', 0)),
                    str(scores.get('social', 0)),
                    str(scores.get('science', 0)),
                    str(scores.get('art', 0))
                ]
                for i, score in enumerate(score_values):
                    table.cell(1, i).text = score

                # 添加AI分析
                if 'ai_analysis' in content_dict:
                    doc.add_heading('AI智能分析', level=1)
                    ai = content_dict['ai_analysis']
                    if ai.get('overall_evaluation'):
                        doc.add_paragraph(ai['overall_evaluation'])

                # 保存到临时文件
                with NamedTemporaryFile(suffix='.docx', delete=False) as tmp_file:
                    doc.save(tmp_file.name)
                    tmp_path = tmp_file.name

                # 读取Word内容
                with open(tmp_path, 'rb') as f:
                    docx_content = f.read()

                # 清理临时文件
                os.unlink(tmp_path)

                return {
                    "format": "docx",
                    "content": base64.b64encode(docx_content).decode('utf-8'),
                    "filename": f"report_{report_id}.docx",
                    "source": "dynamic_render",
                    "encoding": "base64"
                }
            except Exception as e:
                # 如果Word生成失败，尝试返回Markdown
                try:
                    markdown_fallback = await report_service.render_content(content_dict, 'markdown')
                    return {
                        "format": "markdown",
                        "content": markdown_fallback,
                        "filename": f"report_{report_id}.md",
                        "source": "fallback",
                        "error": f"Word生成失败: {str(e)}"
                    }
                except:
                    # 如果连Markdown也失败，返回错误
                    raise HTTPException(
                        status_code=500,
                        detail=f"Word生成失败: {str(e)}"
                    )
        else:
            # HTML和Markdown等文本格式渲染
            rendered_content = await report_service.render_content(
                content_dict,  # 传递字典
                format.value
            )

            # 文本格式直接返回
            return {
                "format": format.value,
                "content": rendered_content,
                "filename": f"report_{report_id}.{format.value}",
                "source": "dynamic_render"
            }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"导出失败: {str(e)}"
        )


def convert_to_markdown(report: Report) -> str:
    """将报告转换为Markdown格式 - 完整版"""
    import json

    # 解析 content（现在是 JSON 字符串）
    try:
        content = json.loads(report.content) if isinstance(report.content, str) else report.content
    except:
        content = {}

    md = f"# {content.get('title', '幼儿发展评估报告')}\n\n"
    md += f"> {content.get('report_type', 'AI智能分析报告')} | {content.get('report_date', '')}\n\n"
    md += "---\n\n"

    # 1. 基本信息
    if "child_info" in content:
        child = content["child_info"]
        md += "## 👶 基本信息\n\n"
        md += "| 项目 | 内容 |\n"
        md += "|------|------|\n"
        md += f"| 姓名 | {child.get('name', '')} |\n"
        md += f"| 性别 | {child.get('gender', '')} |\n"
        md += f"| 年龄 | {child.get('age', '')} |\n"
        md += f"| 班级 | {child.get('class', '')} |\n\n"

    # 1.5 健康档案
    if "health_record" in content and content["health_record"]:
        hr = content["health_record"]
        md += "## 🏥 健康档案\n\n"
        md += "| 项目 | 数值 |\n"
        md += "|------|------|\n"
        if hr.get('height'):
            md += f"| 身高 | {hr.get('height')} cm |\n"
        if hr.get('weight'):
            md += f"| 体重 | {hr.get('weight')} kg |\n"
        if hr.get('bmi'):
            md += f"| BMI | {hr.get('bmi')} |\n"
        if hr.get('head_circumference'):
            md += f"| 头围 | {hr.get('head_circumference')} cm |\n"
        if hr.get('vision_left') or hr.get('vision_right'):
            md += f"| 视力 | 左眼: {hr.get('vision_left', '--')} / 右眼: {hr.get('vision_right', '--')} |\n"
        if hr.get('hearing_left') or hr.get('hearing_right'):
            md += f"| 听力 | 左耳: {hr.get('hearing_left', '--')} / 右耳: {hr.get('hearing_right', '--')} |\n"
        if hr.get('blood_type'):
            md += f"| 血型 | {hr.get('blood_type')}型 |\n"
        if hr.get('allergies'):
            md += f"| 过敏史 | {hr.get('allergies')} |\n"
        if hr.get('record_date'):
            md += f"| 记录日期 | {hr.get('record_date')} |\n"
        md += "\n"

    # 2. 评估得分
    if "assessment_scores" in content:
        scores = content["assessment_scores"]
        md += "## 📊 发展评估\n\n"
        md += "| 领域 | 得分 |\n"
        md += "|------|------|\n"
        md += f"| 健康 | {scores.get('health', 'N/A')}/5.0 |\n"
        md += f"| 语言 | {scores.get('language', 'N/A')}/5.0 |\n"
        md += f"| 社会 | {scores.get('social', 'N/A')}/5.0 |\n"
        md += f"| 科学 | {scores.get('science', 'N/A')}/5.0 |\n"
        md += f"| 艺术 | {scores.get('art', 'N/A')}/5.0 |\n"
        md += f"| **平均分** | **{scores.get('average', 'N/A')}/5.0** |\n\n"

    # 3. AI 智能分析概要
    if "ai_analysis" in content:
        ai = content["ai_analysis"]
        md += "## 🤖 AI 智能分析\n\n"

        md += "### 整体评价\n"
        md += f"{ai.get('overall_evaluation', '')}\n\n"

        if "strengths" in ai and ai["strengths"]:
            md += "### 优势领域\n"
            for strength in ai["strengths"]:
                md += f"- ✅ {strength}\n"
            md += "\n"

        if "areas_for_improvement" in ai and ai["areas_for_improvement"]:
            md += "### 待提升领域\n"
            for area in ai["areas_for_improvement"]:
                md += f"- ⚠️ {area}\n"
            md += "\n"

        # 4. 详细分析
        if "detailed_analysis" in ai:
            md += "## 📋 各领域详细分析\n\n"
            detailed = ai["detailed_analysis"]

            for domain in ["health", "language", "social", "science", "art"]:
                domain_names = {
                    "health": "健康领域",
                    "language": "语言领域",
                    "social": "社会领域",
                    "science": "科学领域",
                    "art": "艺术领域"
                }
                if domain in detailed:
                    md += f"### {domain_names[domain]}\n\n"
                    md += f"{detailed[domain]}\n\n"

        # 5. 家长指导
        if "parent_guidance" in ai:
            md += "## 👨‍👩‍👧 家长指导建议\n\n"
            md += f"{ai['parent_guidance']}\n\n"

        # 6. 教师建议
        if "teacher_suggestions" in ai:
            md += "## 👩‍🏫 教师教学建议\n\n"
            md += f"{ai['teacher_suggestions']}\n\n"

        # 7. 跟进计划
        if "follow_up_plan" in ai:
            md += "## 📅 跟进计划\n\n"
            md += f"{ai['follow_up_plan']}\n\n"

    # 8. 个性化推荐
    if "personalized_recommendations" in content and content["personalized_recommendations"]:
        md += "## 🎯 个性化发展建议\n\n"
        for idx, rec in enumerate(content["personalized_recommendations"], 1):
            md += f"### 建议 {idx}：{rec.get('domain', '')}\n\n"
            md += f"**优先级**: {'⭐' * rec.get('priority', 1)}\n\n"
            md += f"**活动内容**: {rec.get('activity', '')}\n\n"
            md += f"**理由**: {rec.get('reason', '')}\n\n"
            md += f"**预期效果**: {rec.get('expected_outcome', '')}\n\n"

    # 9. 个性化活动方案
    if "personalized_activities" in content and content["personalized_activities"]:
        md += "## 🎨 个性化活动方案\n\n"
        for idx, activity in enumerate(content["personalized_activities"], 1):
            md += f"### 活动 {idx}：{activity.get('activity_name', '')}\n\n"
            md += f"**领域**: {activity.get('domain', '')}\n\n"

            if "materials" in activity:
                md += f"**材料准备**: {', '.join(activity['materials'])}\n\n"

            if "steps" in activity:
                md += "**活动步骤**:\n\n"
                for step_idx, step in enumerate(activity['steps'], 1):
                    md += f"{step_idx}. {step}\n"
                md += "\n"

            md += f"**时长**: {activity.get('duration', '')}\n\n"
            md += f"**频率**: {activity.get('frequency', '')}\n\n"

            if "tips" in activity:
                md += f"**💡 提示**: {activity['tips']}\n\n"

    # 10. 政策参考
    if "policy_references" in content and content["policy_references"]:
        md += "## 📚 政策参考\n\n"
        for ref in content["policy_references"]:
            md += f"### {ref.get('source', '政策文档')}\n"
            md += f"{ref.get('content', '')}\n\n"

    md += "\n---\n\n"
    md += f"*报告生成时间：{content.get('data_source', {}).get('generation_time', '')}*\n"

    return md


def convert_to_html(report: Report) -> str:
    """将报告转换为HTML格式"""
    import json

    # 解析 content（现在是 JSON 字符串）
    try:
        content = json.loads(report.content) if isinstance(report.content, str) else report.content
    except:
        content = {}

    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>幼儿发展评估报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #2c3e50; }}
        h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        .meta {{ color: #7f8c8d; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>幼儿发展评估报告</h1>
    <div class="meta">
        <p>报告编号: {report.id}</p>
        <p>报告类型: {report.report_type.value}</p>
        <p>生成时间: {report.created_at.strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
"""

    if "child_info" in content:
        child = content["child_info"]
        html += f"""
    <h2>幼儿信息</h2>
    <ul>
        <li>姓名: {child.get('name', '')}</li>
        <li>性别: {child.get('gender', '')}</li>
        <li>月龄: {child.get('age_months', '')}个月</li>
    </ul>
"""

    # 添加健康档案数据
    if "health_record" in content and content["health_record"]:
        hr = content["health_record"]
        html += f"""
    <h2>健康档案</h2>
    <table>
        <tr><th>项目</th><th>数值</th></tr>
"""
        if hr.get('height'):
            html += f"        <tr><td>身高</td><td>{hr.get('height')} cm</td></tr>\n"
        if hr.get('weight'):
            html += f"        <tr><td>体重</td><td>{hr.get('weight')} kg</td></tr>\n"
        if hr.get('bmi'):
            html += f"        <tr><td>BMI</td><td>{hr.get('bmi')}</td></tr>\n"
        if hr.get('head_circumference'):
            html += f"        <tr><td>头围</td><td>{hr.get('head_circumference')} cm</td></tr>\n"
        if hr.get('vision_left') or hr.get('vision_right'):
            html += f"        <tr><td>视力</td><td>左眼: {hr.get('vision_left', '--')} / 右眼: {hr.get('vision_right', '--')}</td></tr>\n"
        if hr.get('hearing_left') or hr.get('hearing_right'):
            html += f"        <tr><td>听力</td><td>左耳: {hr.get('hearing_left', '--')} / 右耳: {hr.get('hearing_right', '--')}</td></tr>\n"
        if hr.get('blood_type'):
            html += f"        <tr><td>血型</td><td>{hr.get('blood_type')}型</td></tr>\n"
        if hr.get('allergies'):
            html += f"        <tr><td>过敏史</td><td>{hr.get('allergies')}</td></tr>\n"
        if hr.get('record_date'):
            html += f"        <tr><td>记录日期</td><td>{hr.get('record_date')}</td></tr>\n"
        html += """    </table>
"""

    if "scores" in content:
        scores = content["scores"]
        html += f"""
    <h2>评估得分</h2>
    <table>
        <tr><th>领域</th><th>得分</th></tr>
        <tr><td>健康</td><td>{scores.get('health', 'N/A')}</td></tr>
        <tr><td>语言</td><td>{scores.get('language', 'N/A')}</td></tr>
        <tr><td>社会</td><td>{scores.get('social', 'N/A')}</td></tr>
        <tr><td>科学</td><td>{scores.get('science', 'N/A')}</td></tr>
        <tr><td>艺术</td><td>{scores.get('art', 'N/A')}</td></tr>
        <tr><td>综合</td><td>{scores.get('overall', 'N/A')}</td></tr>
    </table>
"""

    if "recommendations" in content:
        html += f"<h2>发展建议</h2><ul>"
        recommendations = content["recommendations"]
        if isinstance(recommendations, list):
            for rec in recommendations:
                html += f"<li>{rec}</li>"
        html += f"</ul>"

    html += """
    <hr>
    <p style="text-align: center; color: #7f8c8d; font-size: 0.9em;">
        本报告由智慧幼教AI评估系统生成
    </p>
</body>
</html>
"""

    return html


@router.delete("/{report_id}", summary="删除报告")
async def delete_report(
    report_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """删除报告（需要管理员权限）"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")

    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    session.delete(report)
    session.commit()

    return {"message": "报告已删除", "id": report_id}


@router.get("/statistics/overview", summary="报告统计概览")
async def get_report_statistics(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """获取报告统计数据"""
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="需要教师或管理员权限")

    query = select(Report)
    if start_date:
        query = query.where(Report.created_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        query = query.where(Report.created_at <= datetime.combine(end_date, datetime.max.time()))

    reports = session.exec(query).all()

    # 统计各类型数量
    type_count = {}
    for report_type in ReportType:
        type_count[report_type.value] = sum(1 for r in reports if r.report_type == report_type)

    # 统计格式分布
    format_count = {}
    for report_format in ReportFormat:
        format_count[report_format.value] = sum(1 for r in reports if r.format == report_format)

    # 统计状态分布
    status_count = {}
    for report_status in ReportStatus:
        status_count[report_status.value] = sum(1 for r in reports if r.status == report_status)

    total_views = sum(r.view_count or 0 for r in reports)
    shared_count = sum(1 for r in reports if r.share_code)

    return {
        "total": len(reports),
        "by_type": type_count,
        "by_format": format_count,
        "by_status": status_count,
        "total_views": total_views,
        "shared_count": shared_count,
        "date_range": {
            "start": start_date.isoformat() if start_date else None,
            "end": end_date.isoformat() if end_date else None
        }
    }
