"""
AI 分析 API 路由
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session
from typing import Optional, Dict

from app.db.database import get_session
from app.services.ml_service import MLService
from app.models import Assessment

router = APIRouter()


@router.post("/predict/{assessment_id}")
async def predict_development(
    assessment_id: int,
    horizon: int = 3,
    session: Session = Depends(get_session)
):
    """
    预测幼儿未来发展趋势

    Args:
        assessment_id: 评估记录 ID
        horizon: 预测时间跨度（月）
    """
    # 获取评估记录
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        ml_service = MLService()

        # 准备特征数据
        features = ml_service.prepare_features_from_assessment(assessment)

        # 执行预测
        predictions = ml_service.predict_development(features, horizon)

        # 保存预测结果
        assessment.prediction_result = ml_service.serialize_results(predictions)
        session.add(assessment)
        session.commit()

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "predictions": predictions,
            "horizon": horizon
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect-anomaly/{assessment_id}")
async def detect_anomaly(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """
    检测发展异常

    Args:
        assessment_id: 评估记录 ID
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        ml_service = MLService()

        # 准备特征数据
        features = ml_service.prepare_features_from_assessment(assessment)

        # 执行异常检测
        anomaly_results = ml_service.detect_anomaly(features)

        # 保存检测结果
        assessment.anomaly_result = ml_service.serialize_results(anomaly_results)
        session.add(assessment)
        session.commit()

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "is_anomaly": anomaly_results["is_anomaly"],
            "anomaly_score": anomaly_results["anomaly_score"],
            "anomaly_level": anomaly_results["level"],
            "details": anomaly_results.get("details", {})
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cluster/{assessment_id}")
async def identify_pattern(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """
    识别发展模式

    Args:
        assessment_id: 评估记录 ID
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        ml_service = MLService()

        # 准备特征数据
        features = ml_service.prepare_features_from_assessment(assessment)

        # 执行聚类分析
        cluster_results = ml_service.identify_pattern(features)

        # 保存聚类结果
        assessment.cluster_result = ml_service.serialize_results(cluster_results)
        session.add(assessment)
        session.commit()

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "pattern": cluster_results["pattern_name"],
            "cluster_id": cluster_results["cluster_id"],
            "description": cluster_results["description"],
            "characteristics": cluster_results.get("characteristics", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recommend/{assessment_id}")
async def get_recommendations(
    assessment_id: int,
    top_n: int = 5,
    session: Session = Depends(get_session)
):
    """
    获取个性化发展建议

    Args:
        assessment_id: 评估记录 ID
        top_n: 返回建议数量
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        ml_service = MLService()

        # 准备特征数据
        features = ml_service.prepare_features_from_assessment(assessment)

        # 获取推荐建议
        recommendations = ml_service.get_recommendations(features, top_n)

        # 保存推荐结果
        assessment.recommendations = ml_service.serialize_results(recommendations)
        session.add(assessment)
        session.commit()

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "recommendations": recommendations,
            "count": len(recommendations)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/comprehensive/{assessment_id}")
async def comprehensive_analysis(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """
    综合 AI 分析（包括预测、异常检测、聚类、推荐）

    Args:
        assessment_id: 评估记录 ID
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        ml_service = MLService()

        # 准备特征数据
        features = ml_service.prepare_features_from_assessment(assessment)

        # 执行所有分析
        results = {}

        # 1. 发展预测
        results["prediction"] = ml_service.predict_development(features, horizon=3)

        # 2. 异常检测
        results["anomaly"] = ml_service.detect_anomaly(features)

        # 3. 模式识别
        results["pattern"] = ml_service.identify_pattern(features)

        # 4. 个性化推荐
        results["recommendations"] = ml_service.get_recommendations(features, top_n=5)

        # 保存所有结果
        assessment.prediction_result = ml_service.serialize_results(results["prediction"])
        assessment.anomaly_result = ml_service.serialize_results(results["anomaly"])
        assessment.cluster_result = ml_service.serialize_results(results["pattern"])
        assessment.recommendations = ml_service.serialize_results(results["recommendations"])

        session.add(assessment)
        session.commit()

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "analysis_results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))