"""
ML模型模块
包含所有机器学习模型的实现
"""

from .base import BaseModel
from .predictor import DevelopmentPredictor
from .detector import AnomalyDetector
from .clustering import PatternClustering
from .recommender import PersonalizedRecommender

__all__ = [
    'BaseModel',
    'DevelopmentPredictor',
    'AnomalyDetector',
    'PatternClustering',
    'PersonalizedRecommender'
]

# 便捷的模型创建函数
def create_predictor(config=None):
    """创建发展预测模型"""
    return DevelopmentPredictor(config)

def create_detector(config=None):
    """创建异常检测模型"""
    return AnomalyDetector(config)

def create_clustering(config=None):
    """创建聚类模型"""
    return PatternClustering(config)

def create_recommender(config=None):
    """创建推荐引擎"""
    return PersonalizedRecommender(config)