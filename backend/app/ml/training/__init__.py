"""
训练模块
提供完整的模型训练功能，包括：
- 基础训练器 (BaseTrainer, SupervisedTrainer, UnsupervisedTrainer)
- 迁移学习 (TransferLearner, ZeroShotLearner)
- Few-Shot学习 (FewShotLearner, MetaLearner)
"""

from .trainer import (
    BaseTrainer,
    SupervisedTrainer,
    UnsupervisedTrainer
)

from .transfer_learning import (
    TransferLearner,
    ZeroShotLearner
)

from .few_shot import (
    FewShotLearner,
    MetaLearner
)

__all__ = [
    # 基础训练器
    'BaseTrainer',
    'SupervisedTrainer',
    'UnsupervisedTrainer',

    # 迁移学习
    'TransferLearner',
    'ZeroShotLearner',

    # Few-Shot学习
    'FewShotLearner',
    'MetaLearner',
]
