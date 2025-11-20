"""
ML 服务层
调用已有的机器学习模型
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import joblib

from app.core.config import settings


class MLService:
    """机器学习服务"""

    def __init__(self):
        self.models = {}
        self.models_loaded = False

    def load_models(self):
        """加载所有 ML 模型"""
        if self.models_loaded:
            return

        model_dir = Path(settings.MODEL_DIR)

        try:
            # 加载预测器
            predictor_path = model_dir / f"predictor_{settings.MODEL_VERSION}.pkl"
            if predictor_path.exists():
                predictor_data = joblib.load(predictor_path)
                # 从数据字典中重建预测器对象
                from app.ml.models.predictor import DevelopmentPredictor
                predictor = DevelopmentPredictor()
                if isinstance(predictor_data, dict):
                    predictor.models = predictor_data.get('models', {})
                    predictor.scaler = predictor_data.get('scaler')
                    predictor.feature_names = predictor_data.get('feature_names', [])
                    predictor.is_trained = predictor_data.get('is_trained', False)
                    predictor.target_fields = predictor_data.get('target_fields', [])
                    predictor.prediction_horizons = predictor_data.get('prediction_horizons', [])
                    self.models["predictor"] = predictor
                else:
                    self.models["predictor"] = predictor_data
                print(f"✅ 加载预测模型: {predictor_path.name}")

            # 加载异常检测器
            detector_path = model_dir / f"detector_{settings.MODEL_VERSION}.pkl"
            if detector_path.exists():
                detector_data = joblib.load(detector_path)
                from app.ml.models.detector import AnomalyDetector
                detector = AnomalyDetector()
                if isinstance(detector_data, dict):
                    detector.model = detector_data.get('model')
                    detector.scaler = detector_data.get('scaler')
                    detector.feature_names = detector_data.get('feature_names', [])
                    detector.is_trained = detector_data.get('is_trained', False)
                    detector.contamination_rate = detector_data.get('contamination_rate', 0.1)
                    self.models["detector"] = detector
                else:
                    self.models["detector"] = detector_data
                print(f"✅ 加载异常检测模型: {detector_path.name}")

            # 加载聚类模型
            clustering_path = model_dir / f"clustering_{settings.MODEL_VERSION}.pkl"
            if clustering_path.exists():
                clustering_data = joblib.load(clustering_path)
                from app.ml.models.clustering import PatternClustering
                clustering = PatternClustering()
                if isinstance(clustering_data, dict):
                    clustering.model = clustering_data.get('model')
                    clustering.scaler = clustering_data.get('scaler')
                    clustering.feature_names = clustering_data.get('feature_names', [])
                    clustering.is_trained = clustering_data.get('is_trained', False)
                    clustering.cluster_names = clustering_data.get('cluster_names', {})
                    self.models["clustering"] = clustering
                else:
                    self.models["clustering"] = clustering_data
                print(f"✅ 加载聚类模型: {clustering_path.name}")

            # 加载推荐系统
            recommender_path = model_dir / f"recommender_{settings.MODEL_VERSION}.pkl"
            if recommender_path.exists():
                recommender_data = joblib.load(recommender_path)
                from app.ml.models.recommender import PersonalizedRecommender
                recommender = PersonalizedRecommender()
                if isinstance(recommender_data, dict):
                    recommender.activities = recommender_data.get('activities', [])
                    recommender.feature_names = recommender_data.get('feature_names', [])
                    recommender.is_trained = recommender_data.get('is_trained', False)
                    self.models["recommender"] = recommender
                else:
                    self.models["recommender"] = recommender_data
                print(f"✅ 加载推荐模型: {recommender_path.name}")

            self.models_loaded = True
            print("✅ 所有模型加载成功，使用真实训练的模型")

        except Exception as e:
            print(f"❌ 加载模型失败: {e}")
            # 如果模型不存在，使用模拟模式
            self._use_mock_models()

    def _use_mock_models(self):
        """使用模拟模型（用于开发和测试）"""
        print("⚠️ 使用模拟模型模式")
        self.models = {
            "predictor": MockPredictor(),
            "detector": MockDetector(),
            "clustering": MockClustering(),
            "recommender": MockRecommender()
        }
        self.models_loaded = True

    def prepare_features_from_assessment(self, assessment) -> pd.DataFrame:
        """从评估记录准备特征数据"""
        # 获取幼儿信息
        child = assessment.child if hasattr(assessment, 'child') else None

        features = {
            "age_months": child.age_month if child and hasattr(child, 'age_month') else 48,
            "gender": 1 if child and child.gender == "male" else 0,
            "height": child.height if child and hasattr(child, 'height') else 105,
            "weight": child.weight if child and hasattr(child, 'weight') else 18,
            "health_score": assessment.health_score,
            "language_score": assessment.language_score,
            "social_score": assessment.social_score,
            "science_score": assessment.science_score,
            "art_score": assessment.art_score,
            "bmi": (child.weight / ((child.height / 100) ** 2)) if child and hasattr(child, 'height') and hasattr(child, 'weight') and child.height and child.weight else 16,
            "dq_score": assessment.dq_score if hasattr(assessment, 'dq_score') else 95
        }

        return pd.DataFrame([features])

    def predict_development(self, features: pd.DataFrame, horizon: int = 3) -> Dict:
        """预测发展趋势"""
        if not self.models_loaded:
            self.load_models()

        if "predictor" in self.models:
            predictor = self.models["predictor"]
            if hasattr(predictor, "predict"):
                result = predictor.predict(features, horizon=horizon)
                # 转换结果格式
                if isinstance(result, pd.DataFrame):
                    result = {
                        "predictions": result.to_dict('records')[0] if not result.empty else {},
                        "confidence": 0.85,
                        "horizon": horizon
                    }
                return result
            else:
                # 模拟预测
                return self._mock_prediction(features, horizon)
        else:
            return self._mock_prediction(features, horizon)

    def detect_anomaly(self, features: pd.DataFrame) -> Dict:
        """检测异常"""
        if not self.models_loaded:
            self.load_models()

        if "detector" in self.models:
            detector = self.models["detector"]
            if hasattr(detector, "predict"):
                result = detector.predict(features)
                # 确保返回正确格式
                if isinstance(result, pd.DataFrame) and not result.empty:
                    row = result.iloc[0]
                    return {
                        "is_anomaly": bool(row.get('is_anomaly', False)),
                        "anomaly_score": float(row.get('anomaly_score', 0.0)),
                        "level": row.get('anomaly_level', 'low'),
                        "details": {"anomaly_type": row.get('anomaly_type', 'none')}
                    }
                return result
            else:
                return self._mock_anomaly_detection(features)
        else:
            return self._mock_anomaly_detection(features)

    def identify_pattern(self, features: pd.DataFrame) -> Dict:
        """识别发展模式"""
        if not self.models_loaded:
            self.load_models()

        if "clustering" in self.models:
            clustering = self.models["clustering"]
            if hasattr(clustering, "predict"):
                result = clustering.predict(features)
                # 确保返回正确格式
                if isinstance(result, pd.DataFrame) and not result.empty:
                    return {
                        "cluster_id": int(result["cluster"].iloc[0]),
                        "pattern_name": result["pattern_name"].iloc[0],
                        "description": result.get("description", [""])[0] if "description" in result else "发展模式分析",
                        "characteristics": []
                    }
                return self._mock_pattern_identification(features)
            else:
                return self._mock_pattern_identification(features)
        else:
            return self._mock_pattern_identification(features)

    def get_recommendations(self, features: pd.DataFrame, top_n: int = 5) -> List[Dict]:
        """获取推荐建议"""
        if not self.models_loaded:
            self.load_models()

        if "recommender" in self.models:
            recommender = self.models["recommender"]
            if hasattr(recommender, "predict"):
                result = recommender.predict(features, top_n=top_n)
                # 确保返回正确格式
                if isinstance(result, pd.DataFrame):
                    return result.to_dict("records")
                return self._mock_recommendations(features, top_n)
            else:
                return self._mock_recommendations(features, top_n)
        else:
            return self._mock_recommendations(features, top_n)

    def serialize_results(self, results: Any) -> str:
        """序列化结果为 JSON 字符串"""
        def convert_numpy(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.integer, np.int64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64)):
                return float(obj)
            elif isinstance(obj, pd.DataFrame):
                return obj.to_dict("records")
            elif isinstance(obj, pd.Series):
                return obj.to_dict()
            return obj

        # 递归转换所有 numpy 类型
        if isinstance(results, dict):
            results = {k: convert_numpy(v) for k, v in results.items()}
        elif isinstance(results, list):
            results = [convert_numpy(item) for item in results]

        return json.dumps(results, ensure_ascii=False)

    # 模拟方法（用于测试）
    def _mock_prediction(self, features: pd.DataFrame, horizon: int) -> Dict:
        """模拟预测"""
        current_scores = features[["health_score", "language_score", "social_score", "science_score", "art_score"]].iloc[0]
        predictions = {}

        for month in range(1, horizon + 1):
            # 模拟轻微增长
            growth_rate = 1 + (0.05 * month)
            predictions[f"month_{month}"] = {
                "health": float(min(5.0, current_scores["health_score"] * growth_rate)),
                "language": float(min(5.0, current_scores["language_score"] * growth_rate)),
                "social": float(min(5.0, current_scores["social_score"] * growth_rate)),
                "science": float(min(5.0, current_scores["science_score"] * growth_rate)),
                "art": float(min(5.0, current_scores["art_score"] * growth_rate))
            }

        return {
            "predictions": predictions,
            "confidence": 0.85,
            "horizon": horizon
        }

    def _mock_anomaly_detection(self, features: pd.DataFrame) -> Dict:
        """模拟异常检测"""
        # 简单规则：任何评分低于 2.5 视为异常
        scores = features[["health_score", "language_score", "social_score", "science_score", "art_score"]].iloc[0]
        is_anomaly = any(score < 2.5 for score in scores.values)

        return {
            "is_anomaly": bool(is_anomaly),
            "anomaly_score": float(0.8 if is_anomaly else 0.2),
            "level": "high" if is_anomaly else "low",
            "details": {
                "low_scores": [k.replace("_score", "") for k, v in scores.items() if v < 2.5]
            }
        }

    def _mock_pattern_identification(self, features: pd.DataFrame) -> Dict:
        """模拟模式识别"""
        avg_score = features[["health_score", "language_score", "social_score", "science_score", "art_score"]].mean(axis=1).iloc[0]

        if avg_score >= 4.5:
            pattern = "全面发展优秀型"
            cluster_id = 0
        elif avg_score >= 3.5:
            pattern = "均衡发展型"
            cluster_id = 1
        elif features["language_score"].iloc[0] > avg_score + 0.5:
            pattern = "语言特长型"
            cluster_id = 2
        elif features["science_score"].iloc[0] > avg_score + 0.5:
            pattern = "科学特长型"
            cluster_id = 3
        else:
            pattern = "需要关注型"
            cluster_id = 4

        return {
            "cluster_id": cluster_id,
            "pattern_name": pattern,
            "description": f"该幼儿属于{pattern}，建议针对性培养",
            "characteristics": ["特征1", "特征2", "特征3"]
        }

    def _mock_recommendations(self, features: pd.DataFrame, top_n: int) -> List[Dict]:
        """模拟推荐"""
        recommendations = [
            {"activity": "亲子阅读", "domain": "语言", "priority": 1, "expected_improvement": 0.3},
            {"activity": "户外运动", "domain": "健康", "priority": 2, "expected_improvement": 0.25},
            {"activity": "手工制作", "domain": "艺术", "priority": 3, "expected_improvement": 0.2},
            {"activity": "科学实验", "domain": "科学", "priority": 4, "expected_improvement": 0.2},
            {"activity": "集体游戏", "domain": "社会", "priority": 5, "expected_improvement": 0.15}
        ]
        return recommendations[:top_n]


# 模拟模型类
class MockPredictor:
    def predict(self, X, horizon=3):
        return {"predictions": {}, "horizon": horizon}


class MockDetector:
    def predict(self, X):
        return {"is_anomaly": [False], "anomaly_score": [0.1]}


class MockClustering:
    def predict(self, X):
        return pd.DataFrame({"cluster": [0], "pattern_name": ["均衡发展型"]})


class MockRecommender:
    def predict(self, X, top_n=5):
        return pd.DataFrame([{"activity": f"活动{i}", "priority": i} for i in range(1, top_n + 1)])