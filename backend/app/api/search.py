"""
RAG 政策搜索 API 路由
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

from app.services.rag_service import RAGService

router = APIRouter()


@router.get("/policy")
async def search_policy(
    query: str = Query(..., description="搜索查询"),
    k: int = Query(5, description="返回结果数量"),
    age_month: Optional[int] = Query(None, description="幼儿月龄"),
    domain: Optional[str] = Query(None, description="发展领域")
):
    """
    搜索相关政策文档

    Args:
        query: 搜索查询
        k: 返回结果数量
        age_month: 幼儿月龄（用于过滤）
        domain: 发展领域（健康、语言、社会、科学、艺术）
    """
    try:
        rag_service = RAGService()

        # 构建过滤条件
        filters = {}
        if age_month:
            # 根据月龄确定年龄段
            if age_month < 48:
                filters["age_range"] = "3-4岁"
            elif age_month < 60:
                filters["age_range"] = "4-5岁"
            else:
                filters["age_range"] = "5-6岁"

        if domain:
            filters["domain"] = domain

        # 执行搜索
        results = rag_service.search(query, k=k, filters=filters)

        return {
            "status": "success",
            "query": query,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/policy/match/{assessment_id}")
async def match_policy_for_assessment(
    assessment_id: int,
    k: int = Query(3, description="每个领域返回的政策数量")
):
    """
    为评估结果匹配相关政策

    Args:
        assessment_id: 评估记录 ID
        k: 每个领域返回的政策数量
    """
    from app.db.database import get_session
    from app.models import Assessment
    from sqlmodel import Session

    session = next(get_session())
    assessment = session.get(Assessment, assessment_id)

    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        rag_service = RAGService()

        # 获取幼儿信息
        child = assessment.child
        age_month = child.age_month if child else 48

        # 为每个领域匹配政策
        matched_policies = {}
        domains = [
            ("health", assessment.health_score, "健康领域"),
            ("language", assessment.language_score, "语言领域"),
            ("social", assessment.social_score, "社会领域"),
            ("science", assessment.science_score, "科学领域"),
            ("art", assessment.art_score, "艺术领域")
        ]

        for domain_key, score, domain_name in domains:
            # 根据评分构建查询
            if score < 3:
                query = f"{age_month}月龄幼儿{domain_name}发展滞后的指导建议"
            elif score < 4:
                query = f"{age_month}月龄幼儿{domain_name}发展标准"
            else:
                query = f"{age_month}月龄幼儿{domain_name}优秀发展目标"

            # 搜索相关政策
            results = rag_service.search(query, k=k, filters={"domain": domain_name})
            matched_policies[domain_key] = {
                "score": score,
                "query": query,
                "policies": results
            }

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "matched_policies": matched_policies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge-graph/query")
async def query_knowledge_graph(
    entity_type: str = Query(..., description="实体类型"),
    entity_name: Optional[str] = Query(None, description="实体名称"),
    relation_type: Optional[str] = Query(None, description="关系类型")
):
    """
    查询知识图谱

    Args:
        entity_type: 实体类型（age_range, domain, goal, activity）
        entity_name: 实体名称
        relation_type: 关系类型
    """
    try:
        from app.services.kg_service import KnowledgeGraphService

        kg_service = KnowledgeGraphService()

        # 执行查询
        results = kg_service.query(
            entity_type=entity_type,
            entity_name=entity_name,
            relation_type=relation_type
        )

        return {
            "status": "success",
            "query": {
                "entity_type": entity_type,
                "entity_name": entity_name,
                "relation_type": relation_type
            },
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge-graph/path")
async def find_path(
    source: str = Query(..., description="起始节点"),
    target: str = Query(..., description="目标节点"),
    max_depth: int = Query(3, description="最大搜索深度")
):
    """
    在知识图谱中查找路径

    Args:
        source: 起始节点
        target: 目标节点
        max_depth: 最大搜索深度
    """
    try:
        from app.services.kg_service import KnowledgeGraphService

        kg_service = KnowledgeGraphService()

        # 查找路径
        path = kg_service.find_path(source, target, max_depth)

        if not path:
            return {
                "status": "not_found",
                "message": f"未找到从 {source} 到 {target} 的路径"
            }

        return {
            "status": "success",
            "source": source,
            "target": target,
            "path": path,
            "length": len(path)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/standards/{age_range}/{domain}")
async def get_development_standards(
    age_range: str,
    domain: str
):
    """
    获取特定年龄段和领域的发展标准

    Args:
        age_range: 年龄段（3-4岁、4-5岁、5-6岁）
        domain: 发展领域（健康、语言、社会、科学、艺术）
    """
    try:
        rag_service = RAGService()

        # 构建查询
        query = f"{age_range}{domain}发展标准目标要求"

        # 搜索政策
        results = rag_service.search(
            query,
            k=10,
            filters={
                "age_range": age_range,
                "domain": domain
            }
        )

        # 整理标准
        standards = {
            "age_range": age_range,
            "domain": domain,
            "goals": [],
            "activities": [],
            "evaluation_criteria": []
        }

        for result in results:
            content = result.get("content", "")
            if "目标" in content:
                standards["goals"].append(content)
            elif "活动" in content or "游戏" in content:
                standards["activities"].append(content)
            elif "评价" in content or "标准" in content:
                standards["evaluation_criteria"].append(content)

        return {
            "status": "success",
            "standards": standards
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))