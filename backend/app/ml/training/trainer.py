"""
通用训练器基类
提供模型训练的基础功能和接口
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseTrainer(ABC):
    """
    训练器基类
    所有训练器都应该继承此类
    """

    def __init__(self, model, config: Dict[str, Any] = None):
        """
        初始化训练器

        Args:
            model: 要训练的模型实例
            config: 训练配置
        """
        self.model = model
        self.config = config or {}
        self.history = []  # 训练历史
        self.best_score = None
        self.best_model = None

        # 路径设置
        self.data_dir = Path(self.config.get('data_dir', '/workspace/backend/data'))
        self.model_dir = Path(self.config.get('model_dir', '/workspace/backend/app/ml/saved_models'))
        self.model_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"初始化训练器: {self.__class__.__name__}")

    @abstractmethod
    def prepare_data(self, *args, **kwargs) -> Tuple[Any, Any]:
        """
        准备训练数据（子类必须实现）

        Returns:
            (X_train, y_train) 或其他数据格式
        """
        pass

    @abstractmethod
    def train_step(self, X, y, **kwargs) -> Dict[str, Any]:
        """
        执行一次训练步骤（子类必须实现）

        Args:
            X: 输入特征
            y: 目标变量
            **kwargs: 其他参数

        Returns:
            训练结果字典
        """
        pass

    def train(self, X, y=None, validation_split: float = 0.2, **kwargs) -> Dict[str, Any]:
        """
        执行完整的训练流程

        Args:
            X: 训练数据特征
            y: 训练数据标签（可选）
            validation_split: 验证集比例
            **kwargs: 其他训练参数

        Returns:
            训练结果
        """
        logger.info(f"开始训练 {self.model.name}")

        # 记录训练开始时间
        start_time = datetime.now()

        # 执行训练步骤
        result = self.train_step(X, y, validation_split=validation_split, **kwargs)

        # 记录训练时间
        duration = (datetime.now() - start_time).total_seconds()
        result['training_duration'] = duration

        # 保存训练历史
        self.history.append({
            'timestamp': datetime.now().isoformat(),
            'result': result
        })

        logger.info(f"训练完成，耗时 {duration:.2f}秒")

        return result

    def evaluate(self, X_test, y_test=None, **kwargs) -> Dict[str, Any]:
        """
        评估模型性能

        Args:
            X_test: 测试数据特征
            y_test: 测试数据标签（可选）
            **kwargs: 其他评估参数

        Returns:
            评估结果
        """
        logger.info(f"评估模型 {self.model.name}")

        if not self.model.is_trained:
            raise ValueError("模型尚未训练，请先训练模型")

        # 使用模型进行预测
        predictions = self.model.predict(X_test, **kwargs)

        evaluation_result = {
            'test_samples': len(X_test),
            'predictions': predictions,
            'timestamp': datetime.now().isoformat()
        }

        return evaluation_result

    def save_model(self, path: Optional[str] = None) -> str:
        """
        保存模型

        Args:
            path: 保存路径（可选）

        Returns:
            保存的文件路径
        """
        if path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self.model.name}_{timestamp}.pkl"
            path = self.model_dir / filename

        saved_path = self.model.save(str(path))
        logger.info(f"模型已保存到: {saved_path}")

        return saved_path

    def load_model(self, path: str):
        """
        加载模型

        Args:
            path: 模型文件路径
        """
        self.model = self.model.__class__.load(path)
        logger.info(f"模型已加载: {path}")

    def get_training_history(self) -> List[Dict]:
        """
        获取训练历史

        Returns:
            训练历史记录列表
        """
        return self.history

    def save_training_report(self, output_path: Optional[str] = None) -> str:
        """
        保存训练报告

        Args:
            output_path: 输出路径

        Returns:
            报告文件路径
        """
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = self.model_dir / f"training_report_{timestamp}.json"

        report = {
            'model_name': self.model.name,
            'trainer_class': self.__class__.__name__,
            'config': self.config,
            'history': self.history,
            'best_score': self.best_score,
            'created_at': datetime.now().isoformat()
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        logger.info(f"训练报告已保存: {output_path}")
        return str(output_path)


class SupervisedTrainer(BaseTrainer):
    """
    监督学习训练器
    用于需要标签数据的模型
    """

    def prepare_data(self, X, y, test_size: float = 0.2) -> Tuple:
        """
        准备监督学习数据

        Args:
            X: 特征数据
            y: 标签数据
            test_size: 测试集比例

        Returns:
            (X_train, X_test, y_train, y_test)
        """
        from sklearn.model_selection import train_test_split

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size,
            random_state=self.config.get('random_state', 42)
        )

        logger.info(f"数据准备完成: 训练集 {len(X_train)}, 测试集 {len(X_test)}")

        return X_train, X_test, y_train, y_test

    def train_step(self, X, y, validation_split: float = 0.2, **kwargs) -> Dict[str, Any]:
        """
        监督学习训练步骤

        Args:
            X: 输入特征
            y: 目标标签
            validation_split: 验证集比例
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        # 调用模型的训练方法
        result = self.model.train(X, y, validation_split=validation_split, **kwargs)

        return result


class UnsupervisedTrainer(BaseTrainer):
    """
    无监督学习训练器
    用于不需要标签的模型（如聚类、异常检测）
    """

    def prepare_data(self, X) -> pd.DataFrame:
        """
        准备无监督学习数据

        Args:
            X: 特征数据

        Returns:
            处理后的特征数据
        """
        logger.info(f"无监督学习数据准备完成: {len(X)} 个样本")
        return X

    def train_step(self, X, y=None, **kwargs) -> Dict[str, Any]:
        """
        无监督学习训练步骤

        Args:
            X: 输入特征
            y: 占位参数（无监督学习不使用）
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        # 调用模型的训练方法
        result = self.model.train(X, y=None, **kwargs)

        return result
