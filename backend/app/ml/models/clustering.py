"""
发展模式聚类模型
使用K-Means聚类识别幼儿的典型发展模式
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Union, List, Optional
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
import matplotlib.pyplot as plt
import seaborn as sns
import logging

from .base import BaseModel
import sys
sys.path.append('/workspace/backend')
from app.ml.configs.model_config import CLUSTERING_CONFIG

logger = logging.getLogger(__name__)


class PatternClustering(BaseModel):
    """
    幼儿发展模式聚类模型
    识别5种典型发展模式，支持个性化教育
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化聚类模型

        Args:
            config: 模型配置，默认使用CLUSTERING_CONFIG
        """
        config = config or CLUSTERING_CONFIG.to_dict()
        super().__init__(config, name=config.get('name', 'pattern_clustering'))

        self.scaler = StandardScaler()
        self.pca = None
        self.kmeans = None

        # 配置参数
        self.n_clusters = config['params'].get('n_clusters', 5)
        self.cluster_patterns = config['params'].get('cluster_patterns', {})
        self.feature_weights = config['params'].get('feature_weights', {})

        # 聚类中心和统计信息
        self.cluster_centers = None
        self.cluster_stats = None

        # 构建模型
        self.build_model()

    def build_model(self):
        """构建聚类模型"""
        # K-Means聚类
        self.kmeans = KMeans(
            n_clusters=self.n_clusters,
            init=self.config['params'].get('init', 'k-means++'),
            n_init=self.config['params'].get('n_init', 10),
            max_iter=self.config['params'].get('max_iter', 300),
            random_state=self.config['params'].get('random_state', 42),
            algorithm='lloyd',
            tol=1e-4
        )

        # PCA降维（用于可视化）
        self.pca = PCA(n_components=2, random_state=42)

        self.model = self.kmeans

        logger.info(f"构建K-Means聚类模型，聚类数: {self.n_clusters}")

    def train(self, X: Union[np.ndarray, pd.DataFrame],
              y: Union[np.ndarray, pd.Series] = None,
              evaluate: bool = True,
              **kwargs) -> Dict[str, Any]:
        """
        训练聚类模型

        Args:
            X: 特征数据（五大领域评分）
            y: 标签（不使用，聚类是无监督的）
            evaluate: 是否评估聚类质量
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        # 准备数据
        X_prepared = self._prepare_features(X)
        X_weighted = self._apply_feature_weights(X_prepared)
        X_scaled = self.scaler.fit_transform(X_weighted)

        # 训练K-Means
        self.kmeans.fit(X_scaled)

        # 获取聚类标签
        labels = self.kmeans.labels_

        # 计算聚类中心（原始尺度）
        self.cluster_centers = self.scaler.inverse_transform(self.kmeans.cluster_centers_)

        # 计算每个聚类的统计信息
        self.cluster_stats = self._calculate_cluster_stats(X_prepared, labels)

        # 为聚类分配模式名称
        self._assign_cluster_patterns()

        # 评估聚类质量
        metrics = {}
        if evaluate and len(np.unique(labels)) > 1:
            metrics = self._evaluate_clustering(X_scaled, labels)

        # PCA降维用于可视化
        self.pca.fit(X_scaled)

        # 更新元数据
        self.is_trained = True
        self.metadata['training_samples'] = len(X)
        self.metadata['feature_names'] = list(X_prepared.columns)
        self.metadata['n_clusters'] = self.n_clusters
        self.metadata['performance_metrics'] = metrics

        logger.info(f"聚类训练完成，识别出 {self.n_clusters} 种发展模式")

        return {
            'n_samples': len(X),
            'n_clusters': self.n_clusters,
            'cluster_sizes': dict(zip(*np.unique(labels, return_counts=True))),
            'metrics': metrics,
            'cluster_patterns': self.cluster_patterns
        }

    def predict(self, X: Union[np.ndarray, pd.DataFrame],
                return_details: bool = True,
                **kwargs) -> Union[np.ndarray, pd.DataFrame]:
        """
        预测发展模式

        Args:
            X: 特征数据
            return_details: 是否返回详细信息
            **kwargs: 其他参数

        Returns:
            聚类结果
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练，请先训练模型")

        # 准备数据
        X_prepared = self._prepare_features(X)
        X_weighted = self._apply_feature_weights(X_prepared)
        X_scaled = self.scaler.transform(X_weighted)

        # 预测聚类
        clusters = self.kmeans.predict(X_scaled)

        if return_details:
            # 计算到各聚类中心的距离
            distances = self._calculate_distances_to_centers(X_scaled)

            # 获取模式名称
            pattern_names = [self.cluster_patterns.get(c, f"模式{c}") for c in clusters]

            # 生成个性化建议
            suggestions = [self._generate_pattern_suggestions(c, X_prepared.iloc[i])
                          for i, c in enumerate(clusters)]

            # 计算模式匹配度
            pattern_scores = self._calculate_pattern_scores(X_scaled, clusters)

            results = pd.DataFrame({
                'cluster': clusters,
                'pattern_name': pattern_names,
                'pattern_score': pattern_scores,
                'suggestions': suggestions
            })

            # 添加到各聚类中心的距离
            for i in range(self.n_clusters):
                results[f'distance_to_cluster_{i}'] = distances[:, i]

            return results
        else:
            return clusters

    def _prepare_features(self, X: Union[pd.DataFrame, np.ndarray]) -> pd.DataFrame:
        """准备特征数据，只使用五大领域评分"""
        if isinstance(X, np.ndarray):
            columns = ['health_score', 'language_score', 'social_score',
                      'science_score', 'art_score']
            X = pd.DataFrame(X[:, :5], columns=columns)

        # 选择五大领域评分
        feature_cols = ['health_score', 'language_score', 'social_score',
                       'science_score', 'art_score']

        X_features = pd.DataFrame()
        for col in feature_cols:
            if col in X.columns:
                X_features[col] = X[col]
            else:
                X_features[col] = 3.0  # 默认中等水平

        return X_features

    def _apply_feature_weights(self, X: pd.DataFrame) -> pd.DataFrame:
        """应用特征权重"""
        X_weighted = X.copy()

        for feature, weight in self.feature_weights.items():
            if feature in X_weighted.columns:
                X_weighted[feature] *= weight

        return X_weighted

    def _calculate_cluster_stats(self, X: pd.DataFrame, labels: np.ndarray) -> Dict:
        """计算每个聚类的统计信息"""
        stats = {}

        for cluster_id in range(self.n_clusters):
            cluster_mask = labels == cluster_id
            cluster_data = X[cluster_mask]

            stats[cluster_id] = {
                'size': int(cluster_mask.sum()),
                'mean': cluster_data.mean().to_dict(),
                'std': cluster_data.std().to_dict(),
                'min': cluster_data.min().to_dict(),
                'max': cluster_data.max().to_dict()
            }

        return stats

    def _assign_cluster_patterns(self):
        """根据聚类中心特征分配模式名称"""
        if self.cluster_centers is None:
            return

        # 根据聚类中心的特征判断模式
        for i in range(self.n_clusters):
            center = self.cluster_centers[i]

            # 计算各维度的相对强度
            health, language, social, science, art = center[:5]
            avg_score = np.mean(center[:5])

            # 判断模式类型
            if avg_score >= 4.0:
                pattern = "全面发展优秀型"
            elif language > avg_score + 0.3 and social > avg_score + 0.3:
                pattern = "语言社交特长型"
            elif science > avg_score + 0.3 and art > avg_score + 0.3:
                pattern = "科学艺术特长型"
            elif health > avg_score + 0.3:
                pattern = "运动健康特长型"
            elif avg_score <= 2.5:
                pattern = "需要重点关注型"
            else:
                # 使用预定义的模式
                pattern = self.cluster_patterns.get(i, f"发展模式{i+1}")

            self.cluster_patterns[i] = pattern

    def _evaluate_clustering(self, X: np.ndarray, labels: np.ndarray) -> Dict[str, float]:
        """评估聚类质量"""
        metrics = {}

        try:
            # 轮廓系数 (-1到1，越大越好)
            metrics['silhouette_score'] = silhouette_score(X, labels)

            # Calinski-Harabasz指数（越大越好）
            metrics['calinski_harabasz_score'] = calinski_harabasz_score(X, labels)

            # Davies-Bouldin指数（越小越好）
            metrics['davies_bouldin_score'] = davies_bouldin_score(X, labels)

            # 簇内平方和
            metrics['inertia'] = self.kmeans.inertia_

        except Exception as e:
            logger.warning(f"评估聚类时出错: {e}")

        return metrics

    def _calculate_distances_to_centers(self, X: np.ndarray) -> np.ndarray:
        """计算到各聚类中心的距离"""
        from sklearn.metrics import pairwise_distances
        return pairwise_distances(X, self.kmeans.cluster_centers_)

    def _calculate_pattern_scores(self, X: np.ndarray, clusters: np.ndarray) -> np.ndarray:
        """计算模式匹配度（0-1之间）"""
        distances = self._calculate_distances_to_centers(X)
        # 选择对应聚类的距离
        cluster_distances = distances[range(len(clusters)), clusters]
        # 转换为0-1的分数（距离越近分数越高）
        max_dist = distances.max()
        scores = 1 - (cluster_distances / max_dist)
        return scores

    def _generate_pattern_suggestions(self, cluster_id: int, features: pd.Series) -> str:
        """根据发展模式生成建议"""
        pattern = self.cluster_patterns.get(cluster_id, f"模式{cluster_id}")
        suggestions = []

        if pattern == "全面发展优秀型":
            suggestions.append("继续保持全面发展")
            suggestions.append("可以尝试更有挑战性的活动")
            suggestions.append("培养领导力和创新能力")

        elif pattern == "语言社交特长型":
            suggestions.append("鼓励参加演讲、辩论活动")
            suggestions.append("培养阅读和写作兴趣")
            suggestions.append("适当加强理科思维训练")

        elif pattern == "科学艺术特长型":
            suggestions.append("提供更多STEAM教育机会")
            suggestions.append("鼓励创意和实验探索")
            suggestions.append("平衡发展语言表达能力")

        elif pattern == "运动健康特长型":
            suggestions.append("发展体育特长")
            suggestions.append("培养团队合作精神")
            suggestions.append("加强认知和语言训练")

        elif pattern == "需要重点关注型":
            suggestions.append("制定个性化发展计划")
            suggestions.append("增加一对一辅导")
            suggestions.append("关注心理健康")
            # 根据具体薄弱项给建议
            weak_areas = features[features < 3.0].index.tolist()
            for area in weak_areas:
                area_name = area.replace('_score', '')
                suggestions.append(f"重点提升{area_name}能力")

        return " | ".join(suggestions[:3])  # 返回前3条建议

    def visualize_clusters(self, X: Union[np.ndarray, pd.DataFrame] = None,
                          save_path: str = None) -> plt.Figure:
        """
        可视化聚类结果

        Args:
            X: 数据（如果为None，使用训练数据）
            save_path: 保存路径

        Returns:
            matplotlib图形对象
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练")

        fig, axes = plt.subplots(1, 2, figsize=(15, 6))

        # 如果提供了数据，进行预测
        if X is not None:
            X_prepared = self._prepare_features(X)
            X_weighted = self._apply_feature_weights(X_prepared)
            X_scaled = self.scaler.transform(X_weighted)
            labels = self.kmeans.predict(X_scaled)
        else:
            # 使用训练数据
            X_scaled = self.kmeans.cluster_centers_
            labels = range(self.n_clusters)

        # PCA降维可视化
        X_pca = self.pca.transform(X_scaled)

        # 绘制聚类结果
        ax1 = axes[0]
        scatter = ax1.scatter(X_pca[:, 0], X_pca[:, 1], c=labels,
                            cmap='viridis', s=100, alpha=0.6)
        ax1.set_title('聚类结果（PCA投影）')
        ax1.set_xlabel('第一主成分')
        ax1.set_ylabel('第二主成分')
        plt.colorbar(scatter, ax=ax1)

        # 绘制雷达图显示各模式特征
        ax2 = axes[1]
        angles = np.linspace(0, 2 * np.pi, 5, endpoint=False)
        angles = np.concatenate((angles, [angles[0]]))

        features = ['健康', '语言', '社交', '科学', '艺术']

        for i in range(self.n_clusters):
            values = self.cluster_centers[i][:5]
            values = np.concatenate((values, [values[0]]))
            ax2.plot(angles, values, 'o-', linewidth=2,
                    label=self.cluster_patterns.get(i, f'模式{i}'))

        ax2.set_xticks(angles[:-1])
        ax2.set_xticklabels(features)
        ax2.set_ylim(0, 5)
        ax2.set_title('各发展模式特征')
        ax2.legend(loc='upper right')
        ax2.grid(True)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=100, bbox_inches='tight')

        return fig
    def _get_save_data(self) -> Dict[str, Any]:
        """重写保存方法，保存clustering特定的属性"""
        return {
            'scaler': self.scaler,
            'kmeans': self.kmeans,
            'pca': self.pca,
            'n_clusters': self.n_clusters,
            'cluster_patterns': self.cluster_patterns,
            'feature_weights': self.feature_weights,
            'cluster_centers': self.cluster_centers,
            'cluster_stats': self.cluster_stats
        }

    def _restore_from_load(self, model_data: Dict[str, Any]):
        """从加载的数据中恢复模型状态"""
        if 'scaler' in model_data:
            self.scaler = model_data['scaler']
        if 'kmeans' in model_data:
            self.kmeans = model_data['kmeans']
        if 'pca' in model_data:
            self.pca = model_data['pca']
        if 'n_clusters' in model_data:
            self.n_clusters = model_data['n_clusters']
        if 'cluster_patterns' in model_data:
            self.cluster_patterns = model_data['cluster_patterns']
        if 'feature_weights' in model_data:
            self.feature_weights = model_data['feature_weights']
        if 'cluster_centers' in model_data:
            self.cluster_centers = model_data['cluster_centers']
        if 'cluster_stats' in model_data:
            self.cluster_stats = model_data['cluster_stats']
