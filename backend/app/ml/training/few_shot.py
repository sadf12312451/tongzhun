"""
Few-Shot学习实现
使用少量样本进行有效学习的方法
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from datetime import datetime
import logging

from .transfer_learning import TransferLearner

logger = logging.getLogger(__name__)


class FewShotLearner:
    """
    Few-Shot学习器
    专门处理小样本学习场景（50-200条样本）
    """

    def __init__(self, model, config: Dict[str, Any] = None):
        """
        初始化Few-Shot学习器

        Args:
            model: 模型实例
            config: 配置参数
        """
        self.model = model
        self.config = config or {}

        # Few-Shot学习的默认配置
        self.min_samples = self.config.get('min_samples', 50)
        self.max_samples = self.config.get('max_samples', 200)
        self.augmentation_factor = self.config.get('augmentation_factor', 3)

        logger.info(f"初始化Few-Shot学习器: {model.name}")
        logger.info(f"样本范围: {self.min_samples}-{self.max_samples}")

    def validate_sample_size(self, X) -> bool:
        """
        验证样本数量是否适合Few-Shot学习

        Args:
            X: 输入数据

        Returns:
            是否有效
        """
        n_samples = len(X)

        if n_samples < self.min_samples:
            logger.warning(f"⚠️  样本数量过少 ({n_samples} < {self.min_samples})，建议使用Zero-Shot或增加样本")
            return False

        if n_samples > self.max_samples:
            logger.info(f"样本数量 ({n_samples}) 超过Few-Shot范围，可以使用标准训练")

        return True

    def augment_data(self, X, y=None, factor: Optional[int] = None) -> Tuple:
        """
        数据增强：通过添加噪声等方式扩充小样本数据

        Args:
            X: 输入特征
            y: 标签（可选）
            factor: 增强倍数

        Returns:
            增强后的 (X_aug, y_aug)
        """
        factor = factor or self.augmentation_factor

        logger.info(f"数据增强: {len(X)} 条 -> {len(X) * factor} 条 (x{factor})")

        X_list = [X]
        y_list = [y] if y is not None else []

        # 生成增强数据
        for i in range(factor - 1):
            # 添加小量随机噪声
            noise_level = 0.05  # 5%的噪声
            X_noisy = X.copy()

            # 对数值列添加噪声
            numeric_cols = X.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                noise = np.random.normal(0, X[col].std() * noise_level, len(X))
                X_noisy[col] = X[col] + noise

            X_list.append(X_noisy)

            if y is not None:
                y_list.append(y)

        # 合并
        X_aug = pd.concat(X_list, ignore_index=True)
        y_aug = pd.concat(y_list, ignore_index=True) if y is not None else None

        return X_aug, y_aug

    def train_with_few_shot(self, X, y=None,
                           use_augmentation: bool = True,
                           use_pretrained: bool = True,
                           pretrain_data=None,
                           **kwargs) -> Dict[str, Any]:
        """
        Few-Shot学习的完整训练流程

        Args:
            X: 少量真实样本特征
            y: 少量真实样本标签（可选）
            use_augmentation: 是否使用数据增强
            use_pretrained: 是否使用预训练
            pretrain_data: 预训练数据（如果use_pretrained=True）
            **kwargs: 其他参数

        Returns:
            训练结果
        """
        logger.info("=" * 60)
        logger.info("Few-Shot学习流程")
        logger.info(f"真实样本数: {len(X)}")
        logger.info("=" * 60)

        # 验证样本数量
        self.validate_sample_size(X)

        results = {
            'method': 'Few-Shot Learning',
            'original_samples': len(X),
            'started_at': datetime.now().isoformat()
        }

        # 策略1: 使用预训练模型 + Few-Shot微调（推荐）
        if use_pretrained and pretrain_data is not None:
            logger.info("策略: 预训练 + Few-Shot微调")

            transfer_learner = TransferLearner(self.model, self.config)

            # 预训练
            X_pretrain, y_pretrain = pretrain_data
            pretrain_result = transfer_learner.pretrain(X_pretrain, y_pretrain)
            results['pretrain'] = pretrain_result

            # Few-Shot微调
            if use_augmentation:
                X_aug, y_aug = self.augment_data(X, y)
                results['augmented_samples'] = len(X_aug)
            else:
                X_aug, y_aug = X, y

            finetune_result = transfer_learner.finetune(
                X_aug, y_aug,
                learning_rate=0.001,  # 小学习率
                **kwargs
            )
            results['finetune'] = finetune_result

        # 策略2: 仅使用数据增强 + 直接训练
        else:
            logger.info("策略: 数据增强 + 直接训练")

            if use_augmentation:
                X_aug, y_aug = self.augment_data(X, y)
                results['augmented_samples'] = len(X_aug)
            else:
                X_aug, y_aug = X, y

            # 直接训练
            from .trainer import SupervisedTrainer, UnsupervisedTrainer

            if y is not None:
                trainer = SupervisedTrainer(self.model, self.config)
            else:
                trainer = UnsupervisedTrainer(self.model, self.config)

            train_result = trainer.train(X_aug, y_aug, **kwargs)
            results['training'] = train_result

        results['completed_at'] = datetime.now().isoformat()

        logger.info("✅ Few-Shot学习完成")

        return results

    def get_optimal_strategy(self, n_samples: int) -> str:
        """
        根据样本数量推荐最佳学习策略

        Args:
            n_samples: 样本数量

        Returns:
            推荐的策略名称
        """
        if n_samples < 50:
            strategy = "Zero-Shot (使用规则引擎或生成数据)"
        elif n_samples < 100:
            strategy = "Few-Shot + 预训练 + 数据增强"
        elif n_samples < 200:
            strategy = "Few-Shot + 预训练"
        else:
            strategy = "标准训练"

        logger.info(f"样本数 {n_samples}: 推荐策略 -> {strategy}")

        return strategy


class MetaLearner:
    """
    元学习器
    学习如何快速学习（Learn to Learn）
    适用于需要快速适应新任务的场景
    """

    def __init__(self, base_model, config: Dict[str, Any] = None):
        """
        初始化元学习器

        Args:
            base_model: 基础模型
            config: 配置
        """
        self.base_model = base_model
        self.config = config or {}
        self.task_history = []  # 任务学习历史

        logger.info(f"初始化元学习器: {base_model.name}")

    def learn_task(self, task_data, task_name: str = None) -> Dict[str, Any]:
        """
        学习一个新任务

        Args:
            task_data: 任务数据
            task_name: 任务名称

        Returns:
            学习结果
        """
        task_name = task_name or f"task_{len(self.task_history) + 1}"

        logger.info(f"学习新任务: {task_name}")

        # 使用Few-Shot学习器
        few_shot = FewShotLearner(self.base_model, self.config)

        X_task, y_task = task_data
        result = few_shot.train_with_few_shot(X_task, y_task)

        # 记录任务历史
        self.task_history.append({
            'task_name': task_name,
            'samples': len(X_task),
            'result': result,
            'timestamp': datetime.now().isoformat()
        })

        logger.info(f"✅ 任务 {task_name} 学习完成")

        return result

    def adapt_to_new_task(self, X_new, y_new=None, n_shots: int = 5) -> Dict[str, Any]:
        """
        快速适应新任务（使用极少样本）

        Args:
            X_new: 新任务的少量样本
            y_new: 新任务的标签
            n_shots: N-shot学习（使用N个样本）

        Returns:
            适应结果
        """
        logger.info(f"快速适应新任务: {n_shots}-shot learning")

        # 使用前n个样本进行快速学习
        X_few = X_new[:n_shots]
        y_few = y_new[:n_shots] if y_new is not None else None

        # 利用历史任务的经验
        if self.task_history:
            logger.info(f"利用 {len(self.task_history)} 个历史任务的经验")

        # 快速微调
        few_shot = FewShotLearner(self.base_model, self.config)
        result = few_shot.train_with_few_shot(
            X_few, y_few,
            use_augmentation=True,
            use_pretrained=True if self.base_model.is_trained else False
        )

        logger.info("✅ 快速适应完成")

        return result
