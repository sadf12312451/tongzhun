"""
ML模块配置文件
定义所有模型的默认参数和配置
"""

from typing import Dict, Any
from dataclasses import dataclass
from enum import Enum


class ModelType(Enum):
    """模型类型枚举"""
    PREDICTOR = "predictor"
    DETECTOR = "detector"
    CLUSTERING = "clustering"
    RECOMMENDER = "recommender"


@dataclass
class ModelConfig:
    """模型配置基类"""
    name: str
    version: str
    model_type: ModelType
    params: Dict[str, Any]

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "model_type": self.model_type.value,
            "params": self.params
        }


# XGBoost发展预测模型配置
PREDICTOR_CONFIG = ModelConfig(
    name="development_predictor",
    version="v1.0",
    model_type=ModelType.PREDICTOR,
    params={
        # XGBoost参数
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.1,
        "objective": "reg:squarederror",
        "booster": "gbtree",
        "n_jobs": -1,
        "random_state": 42,

        # 特征工程
        "features": [
            "age_months",
            "gender",
            "health_score",
            "language_score",
            "social_score",
            "science_score",
            "art_score",
            "bmi",
            "dq_score"
        ],

        # 预测配置
        "prediction_horizons": [3, 6],  # 预测3个月和6个月
        "confidence_threshold": 0.8
    }
)

# 异常检测模型配置
DETECTOR_CONFIG = ModelConfig(
    name="anomaly_detector",
    version="v1.0",
    model_type=ModelType.DETECTOR,
    params={
        # Isolation Forest参数
        "n_estimators": 100,
        "contamination": 0.1,  # 预期异常比例
        "random_state": 42,

        # Z-score参数
        "z_threshold": 2.5,  # 2.5个标准差之外视为异常

        # 政策标准阈值
        "policy_thresholds": {
            "health_score": {"min": 2.0, "max": 5.0},
            "language_score": {"min": 2.0, "max": 5.0},
            "social_score": {"min": 2.0, "max": 5.0},
            "science_score": {"min": 2.0, "max": 5.0},
            "art_score": {"min": 2.0, "max": 5.0},
            "dq_score": {"min": 70, "max": 130}
        },

        # 异常等级定义
        "anomaly_levels": {
            "high": {"score": 0.8, "description": "需要立即关注"},
            "medium": {"score": 0.5, "description": "建议重点观察"},
            "low": {"score": 0.3, "description": "轻微偏离正常"}
        }
    }
)

# K-Means聚类配置
CLUSTERING_CONFIG = ModelConfig(
    name="pattern_clustering",
    version="v1.0",
    model_type=ModelType.CLUSTERING,
    params={
        # K-Means参数
        "n_clusters": 5,
        "init": "k-means++",
        "n_init": 10,
        "max_iter": 300,
        "random_state": 42,

        # 聚类模式定义
        "cluster_patterns": {
            0: "全面发展优秀型",
            1: "语言社交特长型",
            2: "科学艺术特长型",
            3: "运动健康特长型",
            4: "需要重点关注型"
        },

        # 特征权重
        "feature_weights": {
            "health_score": 1.0,
            "language_score": 1.0,
            "social_score": 1.0,
            "science_score": 1.0,
            "art_score": 1.0
        }
    }
)

# 推荐引擎配置
RECOMMENDER_CONFIG = ModelConfig(
    name="personalized_recommender",
    version="v1.0",
    model_type=ModelType.RECOMMENDER,
    params={
        # 推荐策略权重
        "strategy_weights": {
            "policy_based": 0.4,      # 基于政策目标
            "pattern_based": 0.3,      # 基于发展模式
            "weakness_based": 0.2,     # 基于薄弱领域
            "success_based": 0.1       # 基于成功案例
        },

        # 推荐数量
        "top_k": 5,

        # 推荐内容库
        "activity_categories": [
            "运动游戏",
            "语言活动",
            "社交互动",
            "科学探索",
            "艺术创作"
        ],

        # 推荐评分阈值
        "min_relevance_score": 0.7
    }
)

# 迁移学习配置
TRANSFER_LEARNING_CONFIG = {
    "few_shot": {
        "min_samples": 50,      # 最少样本数
        "max_samples": 100,     # 最多样本数
        "finetune_layers": 2,   # 微调层数
        "learning_rate": 0.01,  # 微调学习率
        "epochs": 10            # 微调轮数
    },
    "zero_shot": {
        "use_rule_engine": True,        # 使用规则引擎
        "use_data_generator": True,     # 使用数据生成器
        "initial_samples": 200,          # 初始生成样本数
        "confidence_threshold": 0.6     # 置信度阈值
    }
}

# 训练配置
TRAINING_CONFIG = {
    "batch_size": 32,
    "validation_split": 0.2,
    "test_split": 0.1,
    "cross_validation_folds": 5,
    "early_stopping_patience": 10,
    "save_best_model": True,
    "model_save_path": "/workspace/backend/app/ml/pretrained",
    "log_path": "/workspace/backend/app/ml/experiments/logs"
}

# 数据预处理配置
PREPROCESSING_CONFIG = {
    "handle_missing": "mean",          # 缺失值处理：mean/median/mode/drop
    "scaling_method": "standard",      # 标准化方法：standard/minmax/robust
    "encoding_method": "onehot",       # 编码方法：onehot/label/ordinal
    "outlier_method": "iqr",           # 异常值处理：iqr/zscore/isolation
    "feature_selection": {
        "method": "mutual_info",       # 特征选择：mutual_info/chi2/anova
        "k_best": 10                   # 选择前k个特征
    }
}

# 评估指标配置
METRICS_CONFIG = {
    "regression": [
        "mse",           # 均方误差
        "rmse",          # 均方根误差
        "mae",           # 平均绝对误差
        "r2",            # R²分数
        "mape"           # 平均绝对百分比误差
    ],
    "classification": [
        "accuracy",      # 准确率
        "precision",     # 精确率
        "recall",        # 召回率
        "f1",            # F1分数
        "auc"            # AUC值
    ],
    "clustering": [
        "silhouette",    # 轮廓系数
        "calinski",      # Calinski-Harabasz指数
        "davies",        # Davies-Bouldin指数
        "inertia"        # 簇内平方和
    ]
}

# 获取配置的便捷函数
def get_model_config(model_type: ModelType) -> ModelConfig:
    """获取指定类型的模型配置"""
    configs = {
        ModelType.PREDICTOR: PREDICTOR_CONFIG,
        ModelType.DETECTOR: DETECTOR_CONFIG,
        ModelType.CLUSTERING: CLUSTERING_CONFIG,
        ModelType.RECOMMENDER: RECOMMENDER_CONFIG
    }
    return configs.get(model_type)

def get_all_configs() -> Dict[str, ModelConfig]:
    """获取所有模型配置"""
    return {
        "predictor": PREDICTOR_CONFIG,
        "detector": DETECTOR_CONFIG,
        "clustering": CLUSTERING_CONFIG,
        "recommender": RECOMMENDER_CONFIG
    }