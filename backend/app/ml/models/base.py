"""
基础模型类
所有ML模型的基类，提供通用功能
"""

import os
import json
import pickle
import joblib
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Union, List
from datetime import datetime
import numpy as np
import pandas as pd
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseModel(ABC):
    """
    所有机器学习模型的基类
    提供模型保存、加载、训练、预测等通用功能
    """

    def __init__(self, config: Dict[str, Any], name: str = None):
        """
        初始化基础模型

        Args:
            config: 模型配置字典
            name: 模型名称
        """
        self.config = config
        self.name = name or config.get('name', 'base_model')
        self.version = config.get('version', 'v1.0')
        self.model = None
        self.is_trained = False
        self.metadata = {
            'created_at': datetime.now().isoformat(),
            'updated_at': None,
            'training_samples': 0,
            'feature_names': [],
            'performance_metrics': {}
        }

        # 模型保存路径
        self.model_dir = Path(config.get('model_save_path', '/workspace/backend/app/ml/pretrained'))
        self.model_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"初始化模型: {self.name} ({self.version})")

    @abstractmethod
    def build_model(self):
        """构建模型（子类必须实现）"""
        pass

    @abstractmethod
    def train(self, X: Union[np.ndarray, pd.DataFrame],
              y: Union[np.ndarray, pd.Series] = None,
              **kwargs) -> Dict[str, Any]:
        """
        训练模型（子类必须实现）

        Args:
            X: 特征数据
            y: 标签数据（可选，用于监督学习）
            **kwargs: 其他训练参数

        Returns:
            训练结果字典
        """
        pass

    @abstractmethod
    def predict(self, X: Union[np.ndarray, pd.DataFrame], **kwargs) -> Union[np.ndarray, pd.DataFrame]:
        """
        预测（子类必须实现）

        Args:
            X: 特征数据
            **kwargs: 其他预测参数

        Returns:
            预测结果
        """
        pass

    def save(self, path: str = None, save_format: str = 'joblib') -> str:
        """
        保存模型

        Args:
            path: 保存路径
            save_format: 保存格式 ('joblib', 'pickle')

        Returns:
            保存的文件路径
        """
        if not self.is_trained and self.model is None:
            raise ValueError("模型尚未训练，无法保存")

        # 确定保存路径
        if path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self.name}_{self.version}_{timestamp}"
            path = self.model_dir / f"{filename}.pkl"
        else:
            path = Path(path)

        # 更新元数据
        self.metadata['updated_at'] = datetime.now().isoformat()

        # 保存模型和元数据
        model_data = {
            'model': self.model,
            'config': self.config,
            'metadata': self.metadata,
            'name': self.name,
            'version': self.version,
            'is_trained': self.is_trained
        }

        # 让子类添加额外的属性
        if hasattr(self, '_get_save_data'):
            extra_data = self._get_save_data()
            model_data.update(extra_data)

        try:
            if save_format == 'joblib':
                joblib.dump(model_data, path)
            else:
                with open(path, 'wb') as f:
                    pickle.dump(model_data, f)

            logger.info(f"模型已保存到: {path}")

            # 保存元数据为JSON（便于查看）
            meta_path = path.with_suffix('.json')
            with open(meta_path, 'w', encoding='utf-8') as f:
                # 只保存可序列化的元数据
                json_metadata = {
                    'name': self.name,
                    'version': self.version,
                    'metadata': self.metadata,
                    'config': {k: v for k, v in self.config.items()
                              if isinstance(v, (str, int, float, bool, list, dict))}
                }
                json.dump(json_metadata, f, indent=2, ensure_ascii=False)

            return str(path)

        except Exception as e:
            logger.error(f"保存模型失败: {e}")
            raise

    @classmethod
    def load(cls, path: str, load_format: str = 'joblib') -> 'BaseModel':
        """
        加载模型

        Args:
            path: 模���文件路径
            load_format: 加载格式 ('joblib', 'pickle')

        Returns:
            加载的模型实例
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"模型文件不存在: {path}")

        try:
            if load_format == 'joblib':
                model_data = joblib.load(path)
            else:
                with open(path, 'rb') as f:
                    model_data = pickle.load(f)

            # 创建模型实例
            instance = cls(model_data['config'])
            instance.model = model_data['model']
            instance.metadata = model_data['metadata']
            instance.version = model_data['version']
            instance.is_trained = model_data['is_trained']

            # 让子类恢复特定的属性
            if hasattr(instance, '_restore_from_load'):
                instance._restore_from_load(model_data)

            logger.info(f"模型已加载: {instance.name} ({instance.version})")
            return instance

        except Exception as e:
            logger.error(f"加载模型失败: {e}")
            raise

    @classmethod
    def load_pretrained(cls, model_type: str = None) -> 'BaseModel':
        """
        加载预训练模型

        Args:
            model_type: 模型类型

        Returns:
            预训练模型实例
        """
        # 查找最新的预训练模型
        model_dir = Path('/workspace/backend/app/ml/pretrained')
        if not model_dir.exists():
            raise FileNotFoundError(f"预训练模型目录不存在: {model_dir}")

        # 根据模型类型查找文件
        pattern = f"{model_type or cls.__name__.lower()}*.pkl"
        model_files = list(model_dir.glob(pattern))

        if not model_files:
            raise FileNotFoundError(f"未找到预训练模型: {pattern}")

        # 选择最新的模型文件
        latest_model = max(model_files, key=lambda p: p.stat().st_mtime)

        return cls.load(str(latest_model))

    def validate(self, X: Union[np.ndarray, pd.DataFrame],
                 y: Union[np.ndarray, pd.Series] = None) -> Dict[str, Any]:
        """
        验证模型性能

        Args:
            X: 验证特征
            y: 验证标签

        Returns:
            验证指标字典
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练")

        predictions = self.predict(X)

        # 子类应该重写此方法以提供具体的验证逻辑
        return {
            'predictions': predictions,
            'validation_size': len(X)
        }

    def get_feature_importance(self) -> Optional[pd.DataFrame]:
        """
        获取特征重要性

        Returns:
            特征重要性DataFrame
        """
        if not hasattr(self.model, 'feature_importances_'):
            logger.warning(f"{self.name} 模型不支持特征重要性")
            return None

        importance_df = pd.DataFrame({
            'feature': self.metadata.get('feature_names', []),
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)

        return importance_df

    def get_params(self) -> Dict[str, Any]:
        """获取模型参数"""
        if self.model and hasattr(self.model, 'get_params'):
            return self.model.get_params()
        return self.config.get('params', {})

    def set_params(self, **params):
        """设置模型参数"""
        if self.model and hasattr(self.model, 'set_params'):
            self.model.set_params(**params)

        # 更新配置
        if 'params' not in self.config:
            self.config['params'] = {}
        self.config['params'].update(params)

    def __repr__(self) -> str:
        """字符串表示"""
        status = "已训练" if self.is_trained else "未训练"
        return f"{self.__class__.__name__}(name='{self.name}', version='{self.version}', status='{status}')"

    def __str__(self) -> str:
        """友好的字符串表示"""
        return f"{self.name} ({self.version}) - {('已训练' if self.is_trained else '未训练')}"