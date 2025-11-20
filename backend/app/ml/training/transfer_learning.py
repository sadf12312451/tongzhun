"""
迁移学习实现
支持预训练和微调的完整迁移学习流程
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

from .trainer import BaseTrainer, SupervisedTrainer, UnsupervisedTrainer

logger = logging.getLogger(__name__)


class TransferLearner:
    """
    迁移学习管理器
    实现预训练(Pre-train)和微调(Fine-tune)两阶段训练
    """

    def __init__(self, model, config: Dict[str, Any] = None):
        """
        初始化迁移学习器

        Args:
            model: 要训练的模型
            config: 训练配置
        """
        self.model = model
        self.config = config or {}

        # 创建训练器（根据模型类型选择）
        self.trainer = self._create_trainer()

        # 训练状态
        self.is_pretrained = False
        self.is_finetuned = False

        # 训练历史
        self.pretrain_history = []
        self.finetune_history = []

        logger.info(f"初始化迁移学习器: {model.name}")

    def _create_trainer(self) -> BaseTrainer:
        """
        根据模型类型创建合适的训练器

        Returns:
            训练器实例
        """
        # 判断是监督学习还是无监督学习
        model_name = self.model.__class__.__name__.lower()

        if 'predictor' in model_name or 'recommender' in model_name:
            # 需要标签的模型使用监督学习训练器
            return SupervisedTrainer(self.model, self.config)
        else:
            # 聚类和异常检测使用无监督学习训练器
            return UnsupervisedTrainer(self.model, self.config)

    def pretrain(self, X_pretrain, y_pretrain=None, **kwargs) -> Dict[str, Any]:
        """
        预训练阶段：使用大量生成数据或公开数据集

        Args:
            X_pretrain: 预训练数据特征
            y_pretrain: 预训练数据标签（可选）
            **kwargs: 其他训练参数

        Returns:
            预训练结果
        """
        logger.info("=" * 60)
        logger.info("开始预训练阶段")
        logger.info(f"预训练数据: {len(X_pretrain)} 条")
        logger.info("=" * 60)

        # 执行预训练
        result = self.trainer.train(X_pretrain, y_pretrain, **kwargs)

        # 更新状态
        self.is_pretrained = True
        self.pretrain_history.append({
            'timestamp': datetime.now().isoformat(),
            'samples': len(X_pretrain),
            'result': result
        })

        logger.info("✅ 预训练完成")
        return result

    def finetune(self, X_finetune, y_finetune=None,
                 learning_rate: Optional[float] = None,
                 epochs: Optional[int] = None,
                 **kwargs) -> Dict[str, Any]:
        """
        微调阶段：使用少量真实数据进行Few-Shot学习

        Args:
            X_finetune: 微调数据特征
            y_finetune: 微调数据标签（可选）
            learning_rate: 微调学习率（通常比预训练小）
            epochs: 微调轮数
            **kwargs: 其他训练参数

        Returns:
            微调结果
        """
        if not self.is_pretrained:
            logger.warning("⚠️  模型尚未预训练，建议先进行预训练")

        logger.info("=" * 60)
        logger.info("开始微调阶段 (Few-Shot Learning)")
        logger.info(f"微调数据: {len(X_finetune)} 条")
        logger.info("=" * 60)

        # 设置微调特定的参数
        finetune_kwargs = kwargs.copy()
        if learning_rate is not None:
            finetune_kwargs['learning_rate'] = learning_rate
        if epochs is not None:
            finetune_kwargs['epochs'] = epochs

        # 执行微调
        result = self.trainer.train(X_finetune, y_finetune, **finetune_kwargs)

        # 更新状态
        self.is_finetuned = True
        self.finetune_history.append({
            'timestamp': datetime.now().isoformat(),
            'samples': len(X_finetune),
            'result': result
        })

        logger.info("✅ 微调完成")
        return result

    def train_with_transfer_learning(self,
                                     X_pretrain, y_pretrain=None,
                                     X_finetune=None, y_finetune=None,
                                     **kwargs) -> Dict[str, Any]:
        """
        完整的迁移学习流程：预训练 + 微调

        Args:
            X_pretrain: 预训练数据特征
            y_pretrain: 预训练数据标签（可选）
            X_finetune: 微调数据特征（可选）
            y_finetune: 微调数据标签（可选）
            **kwargs: 其他参数

        Returns:
            完整训练结果
        """
        results = {
            'method': 'Transfer Learning',
            'started_at': datetime.now().isoformat()
        }

        # 阶段1: 预训练
        pretrain_result = self.pretrain(X_pretrain, y_pretrain, **kwargs)
        results['pretrain'] = pretrain_result

        # 阶段2: 微调（如果提供了微调数据）
        if X_finetune is not None:
            finetune_result = self.finetune(X_finetune, y_finetune, **kwargs)
            results['finetune'] = finetune_result
        else:
            logger.info("未提供微调数据，跳过微调阶段")
            results['finetune'] = None

        results['completed_at'] = datetime.now().isoformat()
        results['is_pretrained'] = self.is_pretrained
        results['is_finetuned'] = self.is_finetuned

        return results

    def save_model(self, path: str) -> str:
        """
        保存迁移学习后的模型

        Args:
            path: 保存路径

        Returns:
            保存的文件路径
        """
        saved_path = self.trainer.save_model(path)

        # 同时保存迁移学习的元数据
        meta_path = Path(path).with_suffix('.transfer.json')
        metadata = {
            'is_pretrained': self.is_pretrained,
            'is_finetuned': self.is_finetuned,
            'pretrain_history': self.pretrain_history,
            'finetune_history': self.finetune_history,
            'saved_at': datetime.now().isoformat()
        }

        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        logger.info(f"迁移学习元数据已保存: {meta_path}")

        return saved_path

    def get_transfer_learning_report(self) -> Dict[str, Any]:
        """
        生成迁移学习报告

        Returns:
            迁移学习报告字典
        """
        report = {
            'model_name': self.model.name,
            'transfer_learning_status': {
                'is_pretrained': self.is_pretrained,
                'is_finetuned': self.is_finetuned
            },
            'pretrain_history': self.pretrain_history,
            'finetune_history': self.finetune_history,
            'total_pretrain_samples': sum(h['samples'] for h in self.pretrain_history),
            'total_finetune_samples': sum(h['samples'] for h in self.finetune_history),
            'generated_at': datetime.now().isoformat()
        }

        return report


class ZeroShotLearner:
    """
    零样本学习器
    在没有真实数据的情况下，完全依赖规则引擎和生成数据
    """

    def __init__(self, model, config: Dict[str, Any] = None):
        """
        初始化零样本学习器

        Args:
            model: 模型实例
            config: 配置
        """
        self.model = model
        self.config = config or {}

        logger.info(f"初始化零样本学习器: {model.name}")

    def train_with_generated_data(self, data_generator, n_samples: int = 1000, **kwargs):
        """
        使用数据生成器创建训练数据并训练

        Args:
            data_generator: 数据生成器函数或对象
            n_samples: 生成样本数量
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        logger.info(f"零样本学习：生成 {n_samples} 条训练数据")

        # 生成数据
        if callable(data_generator):
            generated_data = data_generator(n_samples, **kwargs)
        else:
            generated_data = data_generator.generate_batch(n_samples)

        # 提取特征和标签
        if isinstance(generated_data, dict) and 'students' in generated_data:
            X = pd.DataFrame(generated_data['students'])
        else:
            X = generated_data

        # 训练模型
        trainer = UnsupervisedTrainer(self.model, self.config)
        result = trainer.train(X)

        logger.info("✅ 零样本学习完成")

        return result
