"""
发展预测模型
基于XGBoost的幼儿发展预测模型，预测未来3-6个月的发展趋势
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Union, List, Optional
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import logging

from .base import BaseModel
import sys
sys.path.append('/workspace/backend')
from app.ml.configs.model_config import PREDICTOR_CONFIG

logger = logging.getLogger(__name__)


class DevelopmentPredictor(BaseModel):
    """
    幼儿发展预测模型
    预测未来3-6个月的五大领域发展趋势
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化预测模型

        Args:
            config: 模型配置，默认使用PREDICTOR_CONFIG
        """
        config = config or PREDICTOR_CONFIG.to_dict()
        super().__init__(config, name=config.get('name', 'development_predictor'))

        self.scaler = StandardScaler()
        self.feature_names = config['params'].get('features', [])
        self.prediction_horizons = config['params'].get('prediction_horizons', [3, 6])
        self.models = {}  # 存储不同预测时间的模型

        # 构建模型
        self.build_model()

    def build_model(self):
        """构建XGBoost模型"""
        # 为每个预测时间和每个领域创建模型
        self.target_fields = ['health_score', 'language_score', 'social_score',
                              'science_score', 'art_score']

        for horizon in self.prediction_horizons:
            self.models[f"{horizon}m"] = {}
            for field in self.target_fields:
                # XGBoost回归模型参数
                params = {
                    'n_estimators': self.config['params'].get('n_estimators', 100),
                    'max_depth': self.config['params'].get('max_depth', 6),
                    'learning_rate': self.config['params'].get('learning_rate', 0.1),
                    'objective': self.config['params'].get('objective', 'reg:squarederror'),
                    'booster': self.config['params'].get('booster', 'gbtree'),
                    'n_jobs': self.config['params'].get('n_jobs', -1),
                    'random_state': self.config['params'].get('random_state', 42),
                    'subsample': 0.8,
                    'colsample_bytree': 0.8,
                    'reg_alpha': 0.1,
                    'reg_lambda': 0.1
                }
                self.models[f"{horizon}m"][field] = xgb.XGBRegressor(**params)

        logger.info(f"构建了 {len(self.models)} 个时间点的预测模型")

    def _prepare_features(self, X: Union[pd.DataFrame, np.ndarray]) -> pd.DataFrame:
        """
        准备特征数据

        Args:
            X: 输入特征

        Returns:
            处理后的特征DataFrame
        """
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=self.feature_names)

        # 确保包含所需特征
        missing_features = set(self.feature_names) - set(X.columns)
        if missing_features:
            logger.warning(f"缺少特征: {missing_features}")

        # 选择并重排序特征
        X = X[self.feature_names].copy()

        # 处理缺失值
        X.fillna(X.mean(), inplace=True)

        # 性别编码（如果是字符串）
        if 'gender' in X.columns and X['gender'].dtype == 'object':
            X['gender'] = X['gender'].map({'男': 1, '女': 0}).fillna(0.5)

        return X

    def train(self, X: Union[np.ndarray, pd.DataFrame],
              y: Union[np.ndarray, pd.DataFrame] = None,
              validation_split: float = 0.2,
              **kwargs) -> Dict[str, Any]:
        """
        训练预测模型

        Args:
            X: 特征数据（包含当前的五大领域评分等）
            y: 目标数据（未来的五大领域评分），如果为None则使用模拟数据
            validation_split: 验证集比例
            **kwargs: 其他训练参数

        Returns:
            训练结果
        """
        # 准备特征
        X_prepared = self._prepare_features(X)

        # 如果没有提供目标数据，生成模拟的未来数据
        if y is None:
            logger.info("未提供目标数据，使用模拟数据训练")
            y = self._generate_simulated_targets(X_prepared)

        # 标准化特征
        X_scaled = self.scaler.fit_transform(X_prepared)

        # 分割训练集和验证集
        X_train, X_val, y_train, y_val = train_test_split(
            X_scaled, y, test_size=validation_split,
            random_state=self.config['params'].get('random_state', 42)
        )

        # 训练结果
        results = {
            'training_size': len(X_train),
            'validation_size': len(X_val),
            'models_trained': {},
            'validation_metrics': {}
        }

        # 训练每个时间点和每个领域的模型
        for horizon in self.prediction_horizons:
            horizon_key = f"{horizon}m"
            results['models_trained'][horizon_key] = {}
            results['validation_metrics'][horizon_key] = {}

            for field in self.target_fields:
                if isinstance(y_train, pd.DataFrame) and f"{field}_{horizon}m" in y_train.columns:
                    y_field_train = y_train[f"{field}_{horizon}m"]
                    y_field_val = y_val[f"{field}_{horizon}m"]
                else:
                    # 使用当前值作为默认目标（简化版）
                    if isinstance(y_train, pd.DataFrame):
                        y_field_train = y_train[field]
                        y_field_val = y_val[field]
                    else:
                        field_idx = self.target_fields.index(field)
                        y_field_train = y_train[:, field_idx] if len(y_train.shape) > 1 else y_train
                        y_field_val = y_val[:, field_idx] if len(y_val.shape) > 1 else y_val

                # 训练模型
                model = self.models[horizon_key][field]
                model.fit(X_train, y_field_train,
                         eval_set=[(X_val, y_field_val)],
                         verbose=False)

                # 验证
                y_pred = model.predict(X_val)
                mse = mean_squared_error(y_field_val, y_pred)
                mae = mean_absolute_error(y_field_val, y_pred)
                r2 = r2_score(y_field_val, y_pred)

                results['models_trained'][horizon_key][field] = True
                results['validation_metrics'][horizon_key][field] = {
                    'mse': float(mse),
                    'mae': float(mae),
                    'r2': float(r2)
                }

        # 更新元数据
        self.is_trained = True
        self.metadata['training_samples'] = len(X_train)
        self.metadata['feature_names'] = self.feature_names
        self.metadata['performance_metrics'] = results['validation_metrics']

        logger.info(f"训练完成，平均R²分数: {self._calculate_avg_r2(results['validation_metrics']):.3f}")

        return results

    def predict(self, X: Union[np.ndarray, pd.DataFrame],
                horizon: int = None,
                return_confidence: bool = True,
                **kwargs) -> Union[np.ndarray, pd.DataFrame, Dict]:
        """
        预测未来发展

        Args:
            X: 特征数据
            horizon: 预测时间（月），None表示预测所有时间点
            return_confidence: 是否返回置信度
            **kwargs: 其他参数

        Returns:
            预测结果
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练，请先训练模型")

        # 准备特征
        X_prepared = self._prepare_features(X)
        X_scaled = self.scaler.transform(X_prepared)

        # 确定预测时间点
        horizons = [horizon] if horizon else self.prediction_horizons

        predictions = {}

        for h in horizons:
            horizon_key = f"{h}m"
            if horizon_key not in self.models:
                logger.warning(f"不支持{h}个月的预测")
                continue

            predictions[horizon_key] = {}

            for field in self.target_fields:
                model = self.models[horizon_key][field]
                pred = model.predict(X_scaled)
                predictions[horizon_key][field] = pred

                # 计算置信度（基于训练时的性能）
                if return_confidence and self.metadata.get('performance_metrics'):
                    metrics = self.metadata['performance_metrics'].get(horizon_key, {}).get(field, {})
                    r2 = metrics.get('r2', 0.5)
                    confidence = max(0.0, min(1.0, r2))  # 使用R²作为置信度
                    predictions[horizon_key][f"{field}_confidence"] = confidence

        # 格式化输出
        if len(horizons) == 1:
            # 单个时间点，返回DataFrame
            horizon_key = f"{horizons[0]}m"
            result_df = pd.DataFrame(predictions[horizon_key])
            return result_df
        else:
            # 多个时间点，返回字典
            return predictions

    def predict_with_explanation(self, X: Union[np.ndarray, pd.DataFrame]) -> Dict[str, Any]:
        """
        带解释的预测

        Args:
            X: 特征数据

        Returns:
            包含预测结果和解释的字典
        """
        predictions = self.predict(X, return_confidence=True)

        # 获取特征重要性
        feature_importance = self._get_avg_feature_importance()

        # 生成解释
        explanation = self._generate_explanation(X, predictions, feature_importance)

        return {
            'predictions': predictions,
            'feature_importance': feature_importance,
            'explanation': explanation
        }

    def _generate_simulated_targets(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        生成模拟的未来目标数据（用于无真实未来数据时的训练）

        Args:
            X: 当前特征

        Returns:
            模拟的未来目标
        """
        targets = pd.DataFrame()

        # 基于当前值和年龄生成未来值
        age_factor = X['age_months'].values / 72  # 6岁为1.0

        for horizon in self.prediction_horizons:
            growth_rate = 0.05 * horizon  # 每月增长0.05分

            for field in self.target_fields:
                if field in X.columns:
                    current_value = X[field].values
                    # 添加增长和随机噪声
                    future_value = current_value + growth_rate * age_factor + np.random.normal(0, 0.1, len(X))
                    # 限制在1-5范围内
                    future_value = np.clip(future_value, 1.0, 5.0)
                    targets[f"{field}_{horizon}m"] = future_value

        return targets

    def _calculate_avg_r2(self, metrics: Dict) -> float:
        """计算平均R²分数"""
        all_r2 = []
        for horizon_metrics in metrics.values():
            for field_metrics in horizon_metrics.values():
                if 'r2' in field_metrics:
                    all_r2.append(field_metrics['r2'])
        return np.mean(all_r2) if all_r2 else 0.0

    def _get_avg_feature_importance(self) -> pd.DataFrame:
        """获取平均特征重要性"""
        importance_sum = np.zeros(len(self.feature_names))
        count = 0

        for horizon_models in self.models.values():
            for model in horizon_models.values():
                if hasattr(model, 'feature_importances_'):
                    importance_sum += model.feature_importances_
                    count += 1

        if count > 0:
            avg_importance = importance_sum / count
            return pd.DataFrame({
                'feature': self.feature_names,
                'importance': avg_importance
            }).sort_values('importance', ascending=False)

        return pd.DataFrame()

    def _generate_explanation(self, X: pd.DataFrame,
                             predictions: Dict,
                             feature_importance: pd.DataFrame) -> str:
        """
        生成预测解释

        Args:
            X: 输入特征
            predictions: 预测结果
            feature_importance: 特征重要性

        Returns:
            文字解释
        """
        explanation = []

        # 最重要的特征
        if not feature_importance.empty:
            top_features = feature_importance.head(3)['feature'].tolist()
            explanation.append(f"预测主要基于: {', '.join(top_features)}")

        # 预测趋势
        if '3m' in predictions and '6m' in predictions:
            trend_3m = np.mean([v for k, v in predictions['3m'].items() if not k.endswith('_confidence')])
            trend_6m = np.mean([v for k, v in predictions['6m'].items() if not k.endswith('_confidence')])

            if trend_6m > trend_3m:
                explanation.append("预测显示整体呈上升趋势")
            elif trend_6m < trend_3m:
                explanation.append("预测显示需要关注发展速度")
            else:
                explanation.append("预测显示发展稳定")

        return " | ".join(explanation)
    def _get_save_data(self) -> Dict[str, Any]:
        """重写保存方法，保存predictor特定的属性"""
        return {
            'models': self.models,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'prediction_horizons': self.prediction_horizons,
            'target_fields': self.target_fields
        }

    def _restore_from_load(self, model_data: Dict[str, Any]):
        """从加载的数据中恢复模型状态"""
        if 'models' in model_data:
            self.models = model_data['models']
        if 'scaler' in model_data:
            self.scaler = model_data['scaler']
        if 'feature_names' in model_data:
            self.feature_names = model_data['feature_names']
        if 'prediction_horizons' in model_data:
            self.prediction_horizons = model_data['prediction_horizons']
        if 'target_fields' in model_data:
            self.target_fields = model_data['target_fields']
