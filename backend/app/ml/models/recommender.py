"""
个性化推荐引擎
基于多策略的教育活动推荐系统
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Union, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
import logging
import json

from .base import BaseModel
import sys
sys.path.append('/workspace/backend')
from app.ml.configs.model_config import RECOMMENDER_CONFIG

logger = logging.getLogger(__name__)


class PersonalizedRecommender(BaseModel):
    """
    个性化教育推荐引擎
    基于政策目标、发展模式、薄弱领域和成功案例生成推荐
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化推荐引擎

        Args:
            config: 模型配置，默认使用RECOMMENDER_CONFIG
        """
        config = config or RECOMMENDER_CONFIG.to_dict()
        super().__init__(config, name=config.get('name', 'personalized_recommender'))

        # 推荐策略权重
        self.strategy_weights = config['params'].get('strategy_weights', {})
        self.top_k = config['params'].get('top_k', 5)
        self.min_relevance_score = config['params'].get('min_relevance_score', 0.7)

        # 活动库
        self.activity_database = self._initialize_activity_database()
        self.success_cases = []  # 成功案例库

        # 构建模型
        self.build_model()

    def build_model(self):
        """构建推荐模型"""
        # 这里的"模型"主要是推荐逻辑和相似度计算
        self.model = {
            'activity_embeddings': None,  # 活动向量表示
            'case_embeddings': None,       # 案例向量表示
            'policy_rules': self._initialize_policy_rules()
        }

        logger.info("推荐引擎初始化完成")

    def train(self, X: Union[np.ndarray, pd.DataFrame],
              y: Union[np.ndarray, pd.DataFrame] = None,
              success_cases: List[Dict] = None,
              **kwargs) -> Dict[str, Any]:
        """
        训练推荐模型（主要是学习成功案例）

        Args:
            X: 幼儿特征数据
            y: 活动效果反馈（可选）
            success_cases: 成功案例列表
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        # 存储成功案例
        if success_cases:
            self.success_cases.extend(success_cases)

        # 从数据中学习活动效果
        if y is not None:
            self._learn_from_feedback(X, y)

        # 更新活动和案例的向量表示
        self._update_embeddings()

        # 更新元数据
        self.is_trained = True
        self.metadata['training_samples'] = len(X) if isinstance(X, (pd.DataFrame, np.ndarray)) else 0
        self.metadata['success_cases'] = len(self.success_cases)
        self.metadata['activities'] = len(self.activity_database)

        logger.info(f"推荐引擎训练完成，包含 {len(self.activity_database)} 个活动")

        return {
            'activities_count': len(self.activity_database),
            'success_cases_count': len(self.success_cases),
            'training_samples': self.metadata['training_samples']
        }

    def predict(self, X: Union[np.ndarray, pd.DataFrame],
                pattern_cluster: Optional[int] = None,
                return_details: bool = True,
                **kwargs) -> Union[List[str], pd.DataFrame]:
        """
        生成个性化推荐

        Args:
            X: 幼儿特征数据
            pattern_cluster: 发展模式聚类（可选）
            return_details: 是否返回详细信息
            **kwargs: 其他参数

        Returns:
            推荐结果
        """
        # 准备特征
        features = self._prepare_features(X)

        # 多策略推荐
        recommendations = []

        for idx in range(len(features)):
            child_features = features.iloc[idx]

            # 1. 基于政策目标的推荐
            policy_recs = self._recommend_by_policy(child_features)

            # 2. 基于发展模式的推荐
            pattern_recs = self._recommend_by_pattern(child_features, pattern_cluster)

            # 3. 基于薄弱领域的推荐
            weakness_recs = self._recommend_by_weakness(child_features)

            # 4. 基于成功案例的推荐
            success_recs = self._recommend_by_success_cases(child_features)

            # 综合推荐
            combined_recs = self._combine_recommendations({
                'policy': policy_recs,
                'pattern': pattern_recs,
                'weakness': weakness_recs,
                'success': success_recs
            })

            recommendations.append(combined_recs)

        if return_details:
            # 返回详细的推荐信息
            results = []
            for i, recs in enumerate(recommendations):
                child_result = pd.DataFrame(recs[:self.top_k])
                child_result['child_idx'] = i
                results.append(child_result)

            return pd.concat(results, ignore_index=True) if results else pd.DataFrame()
        else:
            # 只返回活动ID列表
            return [[r['activity_id'] for r in recs[:self.top_k]]
                   for recs in recommendations]

    def _learn_from_feedback(self, X: Union[np.ndarray, pd.DataFrame],
                            y: Union[np.ndarray, pd.DataFrame]):
        """从反馈数据中学习活动效果"""
        # 简化实现：在真实系统中这里会更新活动的效果评估
        logger.info("从反馈数据中学习活动效果")
        pass

    def _update_embeddings(self):
        """更新活动和案例的向量表示"""
        # 简化实现：生成活动的简单向量表示
        if self.model is None:
            self.build_model()

        # 为每个活动创建简单的特征向量
        activity_vectors = []
        for activity in self.activity_database:
            # 使用活动的关键特征创建向量
            vector = [
                activity.get('difficulty', 2) / 5.0,  # 难度归一化
                activity.get('duration', 30) / 60.0,   # 时长归一化
                activity.get('expected_improvement', 0.3),
                1.0 if activity.get('policy_aligned', False) else 0.0
            ]
            activity_vectors.append(vector)

        self.model['activity_embeddings'] = np.array(activity_vectors)
        logger.info(f"更新了 {len(activity_vectors)} 个活动的向量表示")

    def _prepare_features(self, X: Union[pd.DataFrame, np.ndarray]) -> pd.DataFrame:
        """准备特征数据"""
        if isinstance(X, np.ndarray):
            columns = ['age_months', 'gender', 'health_score', 'language_score',
                      'social_score', 'science_score', 'art_score']
            X = pd.DataFrame(X, columns=columns[:X.shape[1]])

        return X

    def _initialize_activity_database(self) -> List[Dict]:
        """初始化活动数据库"""
        activities = []

        # 运动游戏类
        activities.extend([
            {
                'activity_id': 'PE001',
                'name': '趣味障碍跑',
                'category': '运动游戏',
                'target_field': 'health',
                'age_range': [36, 72],
                'difficulty': 2,
                'duration': 30,
                'materials': '锥形筒、跳绳、平衡木',
                'description': '通过设置不同障碍，锻炼幼儿协调性和体能',
                'expected_improvement': 0.3,
                'policy_aligned': True
            },
            {
                'activity_id': 'PE002',
                'name': '小小篮球赛',
                'category': '运动游戏',
                'target_field': 'health',
                'age_range': [48, 72],
                'difficulty': 3,
                'duration': 45,
                'materials': '儿童篮球、小篮筐',
                'description': '培养团队合作和运动技能',
                'expected_improvement': 0.4,
                'policy_aligned': True
            }
        ])

        # 语言活动类
        activities.extend([
            {
                'activity_id': 'LA001',
                'name': '故事接龙',
                'category': '语言活动',
                'target_field': 'language',
                'age_range': [36, 60],
                'difficulty': 2,
                'duration': 20,
                'materials': '故事卡片、图画书',
                'description': '培养语言表达和想象力',
                'expected_improvement': 0.35,
                'policy_aligned': True
            },
            {
                'activity_id': 'LA002',
                'name': '小小演说家',
                'category': '语言活动',
                'target_field': 'language',
                'age_range': [48, 72],
                'difficulty': 3,
                'duration': 30,
                'materials': '话筒道具、主题卡片',
                'description': '锻炼公众表达能力',
                'expected_improvement': 0.4,
                'policy_aligned': True
            }
        ])

        # 社交互动类
        activities.extend([
            {
                'activity_id': 'SO001',
                'name': '角色扮演游戏',
                'category': '社交互动',
                'target_field': 'social',
                'age_range': [36, 72],
                'difficulty': 2,
                'duration': 40,
                'materials': '角色服装、道具',
                'description': '培养社交技能和同理心',
                'expected_improvement': 0.35,
                'policy_aligned': True
            },
            {
                'activity_id': 'SO002',
                'name': '合作拼图',
                'category': '社交互动',
                'target_field': 'social',
                'age_range': [36, 60],
                'difficulty': 2,
                'duration': 30,
                'materials': '大型拼图',
                'description': '培养合作和沟通能力',
                'expected_improvement': 0.3,
                'policy_aligned': True
            }
        ])

        # 科学探索类
        activities.extend([
            {
                'activity_id': 'SC001',
                'name': '小小科学家',
                'category': '科学探索',
                'target_field': 'science',
                'age_range': [48, 72],
                'difficulty': 3,
                'duration': 45,
                'materials': '放大镜、实验器材',
                'description': '通过简单实验培养科学思维',
                'expected_improvement': 0.4,
                'policy_aligned': True
            },
            {
                'activity_id': 'SC002',
                'name': '自然观察日记',
                'category': '科学探索',
                'target_field': 'science',
                'age_range': [36, 72],
                'difficulty': 2,
                'duration': 30,
                'materials': '观察本、彩色笔',
                'description': '培养观察力和记录能力',
                'expected_improvement': 0.3,
                'policy_aligned': True
            }
        ])

        # 艺术创作类
        activities.extend([
            {
                'activity_id': 'AR001',
                'name': '创意手工坊',
                'category': '艺术创作',
                'target_field': 'art',
                'age_range': [36, 72],
                'difficulty': 2,
                'duration': 40,
                'materials': '彩纸、胶水、剪刀',
                'description': '培养创造力和精细动作',
                'expected_improvement': 0.35,
                'policy_aligned': True
            },
            {
                'activity_id': 'AR002',
                'name': '音乐律动',
                'category': '艺术创作',
                'target_field': 'art',
                'age_range': [36, 60],
                'difficulty': 1,
                'duration': 25,
                'materials': '音响、乐器',
                'description': '培养音乐节奏感和表现力',
                'expected_improvement': 0.3,
                'policy_aligned': True
            }
        ])

        return activities

    def _initialize_policy_rules(self) -> Dict:
        """初始化政策规则"""
        return {
            'age_appropriate': True,  # 年龄适宜性
            'balanced_development': True,  # 全面发展
            'progressive_difficulty': True,  # 循序渐进
            'individual_differences': True  # 个体差异
        }

    def _recommend_by_policy(self, features: pd.Series) -> List[Dict]:
        """基于政策目标的推荐"""
        recommendations = []
        age_months = features.get('age_months', 48)

        for activity in self.activity_database:
            # 检查年龄适宜性
            if activity['age_range'][0] <= age_months <= activity['age_range'][1]:
                # 检查是否符合政策
                if activity.get('policy_aligned', False):
                    score = self._calculate_policy_score(features, activity)
                    if score >= self.min_relevance_score:
                        recommendations.append({
                            'activity_id': activity['activity_id'],
                            'name': activity['name'],
                            'category': activity['category'],
                            'score': score,
                            'reason': '符合政策发展目标'
                        })

        return sorted(recommendations, key=lambda x: x['score'], reverse=True)

    def _recommend_by_pattern(self, features: pd.Series,
                             pattern_cluster: Optional[int]) -> List[Dict]:
        """基于发展模式的推荐"""
        recommendations = []

        # 根据发展模式选择合适的活动
        if pattern_cluster is not None:
            # 根据聚类结果推荐
            pattern_activities = self._get_activities_for_pattern(pattern_cluster)
            for activity_id in pattern_activities:
                activity = self._get_activity_by_id(activity_id)
                if activity:
                    recommendations.append({
                        'activity_id': activity_id,
                        'name': activity['name'],
                        'category': activity['category'],
                        'score': 0.8,
                        'reason': f'适合发展模式{pattern_cluster}'
                    })

        return recommendations

    def _recommend_by_weakness(self, features: pd.Series) -> List[Dict]:
        """基于薄弱领域的推荐"""
        recommendations = []

        # 找出薄弱领域（低于3分的）
        weak_fields = []
        for field in ['health_score', 'language_score', 'social_score',
                     'science_score', 'art_score']:
            if field in features and features[field] < 3.0:
                weak_fields.append(field.replace('_score', ''))

        # 推荐针对薄弱领域的活动
        for activity in self.activity_database:
            if activity['target_field'] in weak_fields:
                score = 1.0 - (features.get(f"{activity['target_field']}_score", 3) / 5.0)
                recommendations.append({
                    'activity_id': activity['activity_id'],
                    'name': activity['name'],
                    'category': activity['category'],
                    'score': score,
                    'reason': f'强化{activity["target_field"]}能力'
                })

        return sorted(recommendations, key=lambda x: x['score'], reverse=True)

    def _recommend_by_success_cases(self, features: pd.Series) -> List[Dict]:
        """基于成功案例的推荐"""
        recommendations = []

        if not self.success_cases:
            return recommendations

        # 找相似的成功案例
        for case in self.success_cases:
            similarity = self._calculate_similarity(features, case.get('features', {}))
            if similarity > 0.7:  # 相似度阈值
                for activity_id in case.get('activities', []):
                    activity = self._get_activity_by_id(activity_id)
                    if activity:
                        recommendations.append({
                            'activity_id': activity_id,
                            'name': activity['name'],
                            'category': activity['category'],
                            'score': similarity * case.get('improvement', 0.5),
                            'reason': '基于相似成功案例'
                        })

        return sorted(recommendations, key=lambda x: x['score'], reverse=True)

    def _combine_recommendations(self, strategy_recs: Dict[str, List]) -> List[Dict]:
        """综合多种策略的推荐"""
        combined = {}

        for strategy, recs in strategy_recs.items():
            weight = self.strategy_weights.get(f"{strategy}_based", 0.25)

            for rec in recs:
                activity_id = rec['activity_id']
                if activity_id not in combined:
                    combined[activity_id] = rec.copy()
                    combined[activity_id]['score'] = 0
                    combined[activity_id]['reasons'] = []

                combined[activity_id]['score'] += rec['score'] * weight
                combined[activity_id]['reasons'].append(rec['reason'])

        # 合并原因
        for item in combined.values():
            item['reason'] = ' | '.join(item['reasons'][:2])  # 最多显示2个原因
            del item['reasons']

        return sorted(combined.values(), key=lambda x: x['score'], reverse=True)

    def _calculate_policy_score(self, features: pd.Series, activity: Dict) -> float:
        """计算政策匹配分数"""
        score = 0.5  # 基础分

        # 年龄匹配度
        age = features.get('age_months', 48)
        age_range = activity['age_range']
        if age_range[0] <= age <= age_range[1]:
            score += 0.2

        # 难度适配
        avg_score = features[['health_score', 'language_score', 'social_score',
                            'science_score', 'art_score']].mean()
        if abs(activity['difficulty'] - avg_score) < 1:
            score += 0.2

        # 发展需求匹配
        target_field = activity['target_field']
        if target_field and f'{target_field}_score' in features:
            if features[f'{target_field}_score'] < 3.5:
                score += 0.1  # 需要加强的领域

        return min(1.0, score)

    def _calculate_similarity(self, features1: pd.Series, features2: Dict) -> float:
        """计算两个特征的相似度"""
        # 简单的余弦相似度
        fields = ['health_score', 'language_score', 'social_score',
                 'science_score', 'art_score']

        vec1 = [features1.get(f, 3.0) for f in fields]
        vec2 = [features2.get(f, 3.0) for f in fields]

        vec1 = np.array(vec1).reshape(1, -1)
        vec2 = np.array(vec2).reshape(1, -1)

        return cosine_similarity(vec1, vec2)[0, 0]

    def _get_activity_by_id(self, activity_id: str) -> Optional[Dict]:
        """根据ID获取活动"""
        for activity in self.activity_database:
            if activity['activity_id'] == activity_id:
                return activity
        return None

    def _get_activities_for_pattern(self, pattern: int) -> List[str]:
        """根据发展模式获取推荐活动"""
        # 这里简化处理，实际应该有更复杂的映射
        pattern_activities = {
            0: ['PE001', 'LA001', 'SO001', 'SC001', 'AR001'],  # 全面发展
            1: ['LA001', 'LA002', 'SO001', 'SO002'],  # 语言社交
            2: ['SC001', 'SC002', 'AR001', 'AR002'],  # 科学艺术
            3: ['PE001', 'PE002', 'SO001'],  # 运动健康
            4: ['LA001', 'SO002', 'AR002']  # 需要关注
        }
        return pattern_activities.get(pattern, [])