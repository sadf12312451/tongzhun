"""
异常检测模型
基于多种方法的幼儿发展异常检测，包括政策标准、统计方法和机器学习
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Union, List, Optional, Tuple
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.covariance import EllipticEnvelope
from scipy import stats
import logging

from .base import BaseModel
import sys
sys.path.append('/workspace/backend')
from app.ml.configs.model_config import DETECTOR_CONFIG

logger = logging.getLogger(__name__)


class AnomalyDetector(BaseModel):
    """
    幼儿发展异常检测模型
    综合使用政策标准、统计方法和机器学习进行异常检测
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化异常检测模型

        Args:
            config: 模型配置，默认使用DETECTOR_CONFIG
        """
        config = config or DETECTOR_CONFIG.to_dict()
        super().__init__(config, name=config.get('name', 'anomaly_detector'))

        self.scaler = StandardScaler()
        self.isolation_forest = None
        self.elliptic_envelope = None

        # 配置参数
        self.z_threshold = config['params'].get('z_threshold', 2.5)
        self.policy_thresholds = config['params'].get('policy_thresholds', {})
        self.anomaly_levels = config['params'].get('anomaly_levels', {})
        self.contamination = config['params'].get('contamination', 0.1)

        # 构建模型
        self.build_model()

    def build_model(self):
        """构建异常检测模型"""
        # Isolation Forest
        self.isolation_forest = IsolationForest(
            n_estimators=self.config['params'].get('n_estimators', 100),
            contamination=self.contamination,
            random_state=self.config['params'].get('random_state', 42),
            max_samples='auto',
            max_features=1.0,
            bootstrap=False,
            n_jobs=-1
        )

        # Elliptic Envelope（鲁棒协方差）
        self.elliptic_envelope = EllipticEnvelope(
            contamination=self.contamination,
            random_state=self.config['params'].get('random_state', 42)
        )

        self.model = {
            'isolation_forest': self.isolation_forest,
            'elliptic_envelope': self.elliptic_envelope
        }

        logger.info("异常检测模型构建完成")

    def train(self, X: Union[np.ndarray, pd.DataFrame],
              y: Union[np.ndarray, pd.Series] = None,
              **kwargs) -> Dict[str, Any]:
        """
        训练异常检测模型

        Args:
            X: 特征数据
            y: 标签（可选，如果有已知的异常标签）
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        # 准备数据
        X_prepared = self._prepare_features(X)
        X_scaled = self.scaler.fit_transform(X_prepared)

        # 训练Isolation Forest
        self.isolation_forest.fit(X_scaled)

        # 训练Elliptic Envelope
        try:
            self.elliptic_envelope.fit(X_scaled)
        except Exception as e:
            logger.warning(f"Elliptic Envelope训练失败: {e}")
            self.elliptic_envelope = None

        # 如果提供了标签，计算训练性能
        performance = {}
        if y is not None:
            predictions = self.predict(X)
            performance = self._evaluate_performance(predictions, y)

        # 更新元数据
        self.is_trained = True
        self.metadata['training_samples'] = len(X)
        self.metadata['feature_names'] = list(X_prepared.columns)
        self.metadata['performance_metrics'] = performance

        logger.info(f"训练完成，使用 {len(X)} 个样本")

        return {
            'training_size': len(X),
            'models_trained': ['isolation_forest', 'elliptic_envelope'],
            'performance': performance
        }

    def predict(self, X: Union[np.ndarray, pd.DataFrame],
                return_details: bool = True,
                **kwargs) -> Union[np.ndarray, pd.DataFrame]:
        """
        检测异常

        Args:
            X: 特征数据
            return_details: 是否返回详细信息
            **kwargs: 其他参数

        Returns:
            异常检测结果
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练，请先训练模型")

        # 准备数据
        X_prepared = self._prepare_features(X)
        X_scaled = self.scaler.transform(X_prepared)

        # 1. 政策标准检测
        policy_anomalies = self._detect_by_policy(X_prepared)

        # 2. 统计方法检测（Z-score）
        statistical_anomalies = self._detect_by_statistics(X_prepared)

        # 3. Isolation Forest检测
        isolation_predictions = self.isolation_forest.predict(X_scaled)
        isolation_scores = self.isolation_forest.score_samples(X_scaled)
        isolation_anomalies = (isolation_predictions == -1).astype(int)

        # 4. Elliptic Envelope检测（如果可用）
        if self.elliptic_envelope:
            try:
                envelope_predictions = self.elliptic_envelope.predict(X_scaled)
                envelope_anomalies = (envelope_predictions == -1).astype(int)
            except:
                envelope_anomalies = np.zeros(len(X))
        else:
            envelope_anomalies = np.zeros(len(X))

        # 综合判断
        anomaly_matrix = np.column_stack([
            policy_anomalies['is_anomaly'].values,
            statistical_anomalies['is_anomaly'].values,
            isolation_anomalies,
            envelope_anomalies
        ])

        # 投票机制：至少2种方法检测为异常
        final_anomalies = (anomaly_matrix.sum(axis=1) >= 2).astype(int)

        # 计算异常分数和等级
        anomaly_scores = anomaly_matrix.mean(axis=1)
        anomaly_levels = self._determine_anomaly_levels(anomaly_scores)

        if return_details:
            # 返回详细结果
            results = pd.DataFrame({
                'is_anomaly': final_anomalies,
                'anomaly_score': anomaly_scores,
                'anomaly_level': anomaly_levels,
                'policy_anomaly': policy_anomalies['is_anomaly'].values,
                'statistical_anomaly': statistical_anomalies['is_anomaly'].values,
                'isolation_anomaly': isolation_anomalies,
                'envelope_anomaly': envelope_anomalies
            })

            # 添加异常维度信息
            anomaly_dims = self._identify_anomaly_dimensions(X_prepared, policy_anomalies)
            results['anomaly_dimensions'] = anomaly_dims

            # 添加建议
            results['intervention_suggestions'] = results.apply(
                lambda row: self._generate_suggestions(row, X_prepared.iloc[row.name]),
                axis=1
            )

            return results
        else:
            return final_anomalies

    def _prepare_features(self, X: Union[pd.DataFrame, np.ndarray]) -> pd.DataFrame:
        """准备特征数据"""
        if isinstance(X, np.ndarray):
            # 假设列顺序为标准顺序
            columns = ['age_months', 'gender', 'health_score', 'language_score',
                      'social_score', 'science_score', 'art_score', 'bmi', 'dq_score']
            X = pd.DataFrame(X, columns=columns[:X.shape[1]])

        # 确保必要的列存在
        required_cols = ['health_score', 'language_score', 'social_score',
                        'science_score', 'art_score']
        for col in required_cols:
            if col not in X.columns:
                X[col] = 3.0  # 默认中等水平

        # 如果模型已训练，只返回训练时使用的特征
        if self.is_trained and 'feature_names' in self.metadata:
            trained_features = self.metadata['feature_names']
            # 确保所有训练特征都存在
            for col in trained_features:
                if col not in X.columns:
                    if 'score' in col:
                        X[col] = 3.0  # 评分类默认值
                    elif col in ['bmi', 'dq_score']:
                        X[col] = 95.0  # BMI和DQ默认值
                    elif col in ['age_months']:
                        X[col] = 48
                    elif col == 'gender':
                        X[col] = 0.5
                    else:
                        X[col] = 0.0
            X = X[trained_features]

        return X

    def _detect_by_policy(self, X: pd.DataFrame) -> pd.DataFrame:
        """基于政策标准的异常检测"""
        anomalies = pd.DataFrame(index=X.index)
        anomalies['is_anomaly'] = False

        for field, thresholds in self.policy_thresholds.items():
            if field in X.columns:
                min_val = thresholds.get('min', -np.inf)
                max_val = thresholds.get('max', np.inf)

                # 检查是否超出政策标准范围
                out_of_range = (X[field] < min_val) | (X[field] > max_val)
                anomalies[f'{field}_anomaly'] = out_of_range
                anomalies['is_anomaly'] |= out_of_range

        return anomalies

    def _detect_by_statistics(self, X: pd.DataFrame) -> pd.DataFrame:
        """基于统计方法的异常检测（Z-score）"""
        anomalies = pd.DataFrame(index=X.index)
        anomalies['is_anomaly'] = False

        # 计算Z-score
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            z_scores = np.abs(stats.zscore(X[col].fillna(X[col].mean())))
            anomalies[f'{col}_zscore'] = z_scores
            anomalies[f'{col}_outlier'] = z_scores > self.z_threshold
            anomalies['is_anomaly'] |= (z_scores > self.z_threshold)

        return anomalies

    def _determine_anomaly_levels(self, scores: np.ndarray) -> List[str]:
        """确定异常等级"""
        levels = []
        for score in scores:
            if score >= self.anomaly_levels['high']['score']:
                levels.append('high')
            elif score >= self.anomaly_levels['medium']['score']:
                levels.append('medium')
            elif score >= self.anomaly_levels['low']['score']:
                levels.append('low')
            else:
                levels.append('normal')
        return levels

    def _identify_anomaly_dimensions(self, X: pd.DataFrame,
                                    policy_anomalies: pd.DataFrame) -> List[str]:
        """识别异常维度"""
        dimensions = []

        for idx in X.index:
            anomaly_dims = []

            # 检查各个领域
            for field in ['health_score', 'language_score', 'social_score',
                         'science_score', 'art_score']:
                if f'{field}_anomaly' in policy_anomalies.columns:
                    if policy_anomalies.loc[idx, f'{field}_anomaly']:
                        field_name = field.replace('_score', '')
                        anomaly_dims.append(field_name)

            dimensions.append(','.join(anomaly_dims) if anomaly_dims else 'none')

        return dimensions

    def _generate_suggestions(self, row: pd.Series, features: pd.Series) -> str:
        """生成干预建议"""
        suggestions = []

        if row['anomaly_level'] == 'high':
            suggestions.append("建议立即进行专业评估")

            # 根据异常维度给出具体建议
            if 'health' in row.get('anomaly_dimensions', ''):
                suggestions.append("加强体育锻炼和健康管理")
            if 'language' in row.get('anomaly_dimensions', ''):
                suggestions.append("增加语言交流和阅读活动")
            if 'social' in row.get('anomaly_dimensions', ''):
                suggestions.append("提供更多社交互动机会")
            if 'science' in row.get('anomaly_dimensions', ''):
                suggestions.append("开展科学探索活动")
            if 'art' in row.get('anomaly_dimensions', ''):
                suggestions.append("鼓励艺术创作和表达")

        elif row['anomaly_level'] == 'medium':
            suggestions.append("建议重点观察和适度干预")

        elif row['anomaly_level'] == 'low':
            suggestions.append("继续观察，适时调整教育方案")

        else:
            suggestions.append("发展正常，继续保持")

        return " | ".join(suggestions)

    def _evaluate_performance(self, predictions: Union[np.ndarray, pd.DataFrame],
                             y_true: Union[np.ndarray, pd.Series]) -> Dict[str, float]:
        """评估模型性能"""
        if isinstance(predictions, pd.DataFrame):
            predictions = predictions['is_anomaly'].values

        # 计算基本指标
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

        return {
            'accuracy': accuracy_score(y_true, predictions),
            'precision': precision_score(y_true, predictions, zero_division=0),
            'recall': recall_score(y_true, predictions, zero_division=0),
            'f1_score': f1_score(y_true, predictions, zero_division=0)
        }

    def detect_trends(self, X: pd.DataFrame, time_window: int = 3) -> pd.DataFrame:
        """
        检测发展趋势异常（需要时间序列数据）

        Args:
            X: 包含时间信息的数据
            time_window: 时间窗口（月）

        Returns:
            趋势异常检测结果
        """
        # 这里简化实现，实际应该分析时间序列
        results = self.predict(X)

        # 添加趋势分析
        results['trend_anomaly'] = False

        # 如果有时间数据，可以计算趋势
        if 'timestamp' in X.columns or 'date' in X.columns:
            # 实现趋势分析逻辑
            pass

        return results
    def _get_save_data(self) -> Dict[str, Any]:
        """重写保存方法，保存detector特定的属性"""
        return {
            'scaler': self.scaler,
            'isolation_forest': self.isolation_forest,
            'elliptic_envelope': self.elliptic_envelope,
            'policy_thresholds': self.policy_thresholds,
            'z_threshold': self.z_threshold,
            'anomaly_levels': self.anomaly_levels
        }

    def _restore_from_load(self, model_data: Dict[str, Any]):
        """从加载的数据中恢复模型状态"""
        if 'scaler' in model_data:
            self.scaler = model_data['scaler']
        if 'isolation_forest' in model_data:
            self.isolation_forest = model_data['isolation_forest']
        if 'elliptic_envelope' in model_data:
            self.elliptic_envelope = model_data['elliptic_envelope']
        if 'policy_thresholds' in model_data:
            self.policy_thresholds = model_data['policy_thresholds']
        if 'z_threshold' in model_data:
            self.z_threshold = model_data['z_threshold']
        if 'anomaly_levels' in model_data:
            self.anomaly_levels = model_data['anomaly_levels']
