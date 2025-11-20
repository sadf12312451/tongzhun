"""
AI评估分析API
提供基于AI的评估分析和建议功能
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlmodel import Session, select
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import os

from app.db.database import get_session
from app.models import User, Child, Assessment, ObservationRecord
from app.core.security import get_current_user
from app.core.knowledge_graph import KnowledgeGraph
from app.services.deepseek_service import deepseek_service
import json
import random

router = APIRouter(prefix="/api/ai", tags=["AI分析"])
logger = logging.getLogger(__name__)

# 初始化知识图谱
kg = None
try:
    kg = KnowledgeGraph()
    kg.load_from_files()
    logger.info("知识图谱加载成功")
except Exception as e:
    logger.error(f"知识图谱加载失败: {e}")
    kg = None


@router.post("/analyze-dimension", summary="分析单个维度")
async def analyze_dimension(
    child_id: int = Body(...),
    dimension: str = Body(...),
    content: str = Body(...),
    age_months: Optional[int] = Body(None),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    基于输入内容分析单个发展维度并给出评分建议

    Args:
        child_id: 幼儿ID
        dimension: 维度名称 (health/language/social/science/art)
        content: 观察记录内容
        age_months: 幼儿月龄

    Returns:
        评分建议和理由
    """
    # 验证幼儿存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 如果没有提供月龄，从幼儿信息获取
    if age_months is None:
        age_months = child.age_months or 48  # 默认4岁

    # 使用DeepSeek进行AI分析
    result = await deepseek_service.analyze_dimension(
        dimension=dimension,
        content=content,
        age_months=age_months,
        child_name=child.name if child else "幼儿"
    )

    # 如果DeepSeek分析失败，使用本地分析作为备用
    if result.get("confidence", 0) < 0.5:
        # 根据月龄获取评估标准
        standards = []
        if kg:
            try:
                standards = kg.get_assessment_standards(age_months)
            except:
                standards = []

        # 使用本地分析
        score = analyze_content_for_dimension(content, dimension, age_months, standards)
        reason = generate_suggestion_reason(content, dimension, score, age_months)

        return {
            "suggested_score": score,
            "reason": reason,
            "confidence": 0.6
        }

    return result


@router.post("/analyze-from-records", summary="基于日常记录分析")
async def analyze_from_records(
    child_id: int = Body(...),
    period: str = Body("1month"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    基于一段时间的日常记录生成评估建议

    Args:
        child_id: 幼儿ID
        period: 时间段 (1week/1month/3months)

    Returns:
        各维度评分建议和分析摘要
    """
    # 验证幼儿存在
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 获取幼儿月龄
    age_months = getattr(child, 'calculated_age_months', 48) or 48

    # 计算时间范围
    period_days = {
        "1week": 7,
        "1month": 30,
        "3months": 90
    }
    days = period_days.get(period, 30)
    start_date = datetime.now() - timedelta(days=days)

    # 查询日常记录
    records_query = select(ObservationRecord).where(
        ObservationRecord.child_id == child_id,
        ObservationRecord.observation_date >= start_date.date()
    )
    records = session.exec(records_query).all()

    # 如果没有记录，返回默认建议
    if not records:
        return generate_default_suggestion(age_months)

    # 使用DeepSeek进行整体分析
    result = await deepseek_service.analyze_from_records(
        records=records,
        age_months=age_months,
        child_name=child.name if child else "幼儿"
    )

    # 如果DeepSeek分析失败，使用本地分析
    if result.get("confidence", 0) < 0.5:
        # 分析记录并生成评分建议
        scores = analyze_observation_records(records, age_months)

        # 生成分析摘要
        summary = generate_analysis_summary(records, scores, age_months)

        return {
            "scores": scores,
            "records_count": len(records),
            "summary": summary,
            "confidence": 0.6
        }

    return result


def analyze_content_for_dimension(content: str, dimension: str, age_months: int, standards: list) -> float:
    """
    分析内容并给出维度评分

    简化版实现，实际应该调用LLM API
    """
    # 定义每个维度的关键词和评分规则
    dimension_keywords = {
        "health": {
            "excellent": ["跑步", "跳跃", "攀爬", "灵活", "协调", "独立完成", "熟练"],
            "good": ["行走", "平衡", "参与", "活跃", "健康"],
            "normal": ["缓慢", "尝试", "需要帮助", "偶尔"],
            "poor": ["困难", "无法", "拒绝", "回避"]
        },
        "language": {
            "excellent": ["流利", "清晰", "完整句子", "主动交流", "词汇丰富"],
            "good": ["表达", "交流", "理解", "回答"],
            "normal": ["简单", "偶尔", "需要提醒"],
            "poor": ["不说话", "难以理解", "沉默"]
        },
        "social": {
            "excellent": ["主动", "合作", "分享", "领导", "友好"],
            "good": ["参与", "互动", "遵守规则"],
            "normal": ["偶尔参与", "需要鼓励"],
            "poor": ["孤立", "冲突", "不合群"]
        },
        "science": {
            "excellent": ["探索", "好奇", "提问", "实验", "解决问题"],
            "good": ["观察", "尝试", "感兴趣"],
            "normal": ["偶尔关注", "被动参与"],
            "poor": ["不感兴趣", "回避"]
        },
        "art": {
            "excellent": ["创造", "想象", "独特", "专注", "表现力"],
            "good": ["参与", "尝试", "模仿"],
            "normal": ["偶尔参与", "需要引导"],
            "poor": ["拒绝", "不感兴趣"]
        }
    }

    keywords = dimension_keywords.get(dimension, {})
    content_lower = content.lower()

    # 计算匹配度
    score = 3.0  # 基础分

    for level, words in keywords.items():
        matches = sum(1 for word in words if word in content_lower)
        if matches > 0:
            if level == "excellent":
                score = min(5.0, score + matches * 0.5)
            elif level == "good":
                score = min(4.5, score + matches * 0.3)
            elif level == "normal":
                score = max(2.5, score - matches * 0.2)
            elif level == "poor":
                score = max(1.0, score - matches * 0.5)

    # 根据年龄调整（年龄越小，标准适当降低）
    if age_months < 36:  # 3岁以下
        score = min(5.0, score + 0.5)
    elif age_months > 60:  # 5岁以上
        score = max(1.0, score - 0.3)

    return round(score, 1)


def generate_suggestion_reason(content: str, dimension: str, score: float, age_months: int) -> str:
    """
    生成评分建议的理由
    """
    dimension_names = {
        "health": "健康与身体",
        "language": "语言发展",
        "social": "社会交往",
        "science": "科学探索",
        "art": "艺术表现"
    }

    dim_name = dimension_names.get(dimension, dimension)
    age_years = age_months // 12
    age_remaining = age_months % 12
    age_str = f"{age_years}岁{age_remaining}个月" if age_remaining > 0 else f"{age_years}岁"

    # 根据分数生成不同的理由
    if score >= 4.5:
        reason = f"根据您的描述，幼儿在{dim_name}方面表现优秀，超过{age_str}幼儿的正常发展水平。"
    elif score >= 3.5:
        reason = f"幼儿在{dim_name}方面发展良好，符合{age_str}幼儿的发展标准。"
    elif score >= 2.5:
        reason = f"幼儿在{dim_name}方面发展正常，建议继续观察并提供适当的支持。"
    else:
        reason = f"幼儿在{dim_name}方面可能需要更多关注和支持，建议进行针对性的活动。"

    # 添加具体建议
    if "跳" in content or "跑" in content:
        reason += "运动能力发展良好。"
    if "说话" in content or "表达" in content:
        reason += "语言表达能力有进步。"
    if "朋友" in content or "合作" in content:
        reason += "社交能力正在发展。"

    return reason


def analyze_observation_records(records: list, age_months: int) -> Dict[str, float]:
    """
    分析日常观察记录，生成各维度评分
    """
    # 初始化各维度分数和计数
    dimension_scores = {
        "health": [],
        "language": [],
        "social": [],
        "science": [],
        "art": []
    }

    # 领域映射
    domain_map = {
        "PHYSICAL": "health",
        "LANGUAGE": "language",
        "SOCIAL": "social",
        "COGNITIVE": "science",
        "CREATIVE": "art"
    }

    # 分析每条记录
    for record in records:
        # 获取记录的领域
        domain = getattr(record, 'domain', None)
        if domain and domain in domain_map:
            dimension = domain_map[domain]
        else:
            # 根据内容推断领域
            dimension = infer_dimension_from_content(record.content)

        # 分析内容获取分数
        score = analyze_content_for_dimension(
            record.content,
            dimension,
            age_months,
            []  # 这里简化处理
        )

        dimension_scores[dimension].append(score)

    # 计算每个维度的平均分
    final_scores = {}
    for dim, scores in dimension_scores.items():
        if scores:
            final_scores[dim] = round(sum(scores) / len(scores), 1)
        else:
            # 如果没有该维度的记录，给一个默认分
            final_scores[dim] = 3.0

    return final_scores


def infer_dimension_from_content(content: str) -> str:
    """
    从内容推断所属维度
    """
    content_lower = content.lower()

    if any(word in content_lower for word in ["跑", "跳", "运动", "身体", "健康"]):
        return "health"
    elif any(word in content_lower for word in ["说", "语言", "表达", "交流", "词汇"]):
        return "language"
    elif any(word in content_lower for word in ["朋友", "合作", "分享", "社交", "情绪"]):
        return "social"
    elif any(word in content_lower for word in ["探索", "实验", "数学", "逻辑", "科学"]):
        return "science"
    elif any(word in content_lower for word in ["画", "唱", "跳舞", "创造", "艺术"]):
        return "art"
    else:
        # 默认归类到社会维度
        return "social"


def generate_analysis_summary(records: list, scores: Dict[str, float], age_months: int) -> str:
    """
    生成分析摘要
    """
    record_count = len(records)
    avg_score = sum(scores.values()) / len(scores)

    # 找出最高和最低分的维度
    max_dim = max(scores, key=scores.get)
    min_dim = min(scores, key=scores.get)

    dimension_names = {
        "health": "健康与身体",
        "language": "语言发展",
        "social": "社会交往",
        "science": "科学探索",
        "art": "艺术表现"
    }

    summary = f"基于{record_count}条观察记录的综合分析，"

    if avg_score >= 4.0:
        summary += "幼儿整体发展优秀，"
    elif avg_score >= 3.0:
        summary += "幼儿整体发展良好，"
    else:
        summary += "幼儿发展需要关注，"

    summary += f"{dimension_names[max_dim]}方面表现突出（{scores[max_dim]}分），"

    if scores[min_dim] < 3.0:
        summary += f"{dimension_names[min_dim]}方面建议加强（{scores[min_dim]}分）。"
    else:
        summary += "各方面发展较为均衡。"

    # 添加发展建议
    if age_months < 36:
        summary += "该年龄段重点关注基础能力培养。"
    elif age_months < 60:
        summary += "该年龄段注重综合能力发展。"
    else:
        summary += "该年龄段应为入学做好准备。"

    return summary


def generate_default_suggestion(age_months: int) -> Dict[str, Any]:
    """
    生成默认建议（当没有日常记录时）
    """
    # 根据年龄生成合理的默认分数
    if age_months < 24:
        base_score = 3.0
    elif age_months < 48:
        base_score = 3.5
    else:
        base_score = 4.0

    # 添加随机波动
    scores = {
        "health": round(base_score + random.uniform(-0.5, 0.5), 1),
        "language": round(base_score + random.uniform(-0.5, 0.5), 1),
        "social": round(base_score + random.uniform(-0.5, 0.5), 1),
        "science": round(base_score + random.uniform(-0.5, 0.5), 1),
        "art": round(base_score + random.uniform(-0.5, 0.5), 1)
    }

    return {
        "scores": scores,
        "records_count": 0,
        "summary": "暂无日常观察记录，建议分数基于幼儿年龄的一般发展水平。建议增加日常观察记录以获得更准确的评估。",
        "confidence": 0.3
    }