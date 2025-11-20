"""
模块化训练框架使用示例
展示如何使用 app/ml/training/ 模块进行模型训练
"""

import numpy as np
import pandas as pd
from pathlib import Path

# 导入模块化训练组件
from app.ml.training import (
    SupervisedTrainer,
    UnsupervisedTrainer,
    TransferLearner,
    ZeroShotLearner,
    FewShotLearner,
    MetaLearner
)

# 导入模型
from app.ml.models.predictor import DevelopmentPredictor
from app.ml.models.detector import AnomalyDetector
from app.ml.models.clustering import PatternClustering

# 导入数据生成器
from app.core.data_generator import PolicyBasedDataGenerator


def example_1_basic_training():
    """
    示例1：基础训练 - 使用 SupervisedTrainer
    """
    print("\n" + "=" * 80)
    print("示例1：基础训练")
    print("=" * 80)

    # 生成一些测试数据
    generator = PolicyBasedDataGenerator()
    data = generator.generate_batch(count=100)
    df = pd.DataFrame(data['students'])

    # 准备特征
    feature_cols = ['age_months', 'gender', 'height', 'weight']
    X = df[feature_cols].copy()
    X['gender'] = X['gender'].map({'male': 1, 'female': 0})

    target_cols = ['health_score', 'language_score', 'social_score',
                   'science_score', 'art_score']
    y = df[target_cols].copy()

    # 创建并训练模型
    predictor = DevelopmentPredictor()
    trainer = SupervisedTrainer(predictor)

    result = trainer.train(X, y, validation_split=0.2)

    print(f"✅ 训练完成")
    print(f"   验证样本数: {result.get('validation_samples', 0)}")


def example_2_transfer_learning():
    """
    示例2：迁移学习 - 预训练 + 微调
    """
    print("\n" + "=" * 80)
    print("示例2：迁移学习（预训练 + 微调）")
    print("=" * 80)

    # 生成大量预训练数据
    generator = PolicyBasedDataGenerator()
    pretrain_data = generator.generate_batch(count=500)
    df_pretrain = pd.DataFrame(pretrain_data['students'])

    # 准备预训练特征
    basic_cols = ['age_months', 'gender', 'height', 'weight']
    X_pretrain = df_pretrain[basic_cols].copy()
    X_pretrain['gender'] = X_pretrain['gender'].map({'male': 1, 'female': 0})

    # 生成少量微调数据
    finetune_data = generator.generate_batch(count=50)
    df_finetune = pd.DataFrame(finetune_data['students'])
    X_finetune = df_finetune[basic_cols].copy()
    X_finetune['gender'] = X_finetune['gender'].map({'male': 1, 'female': 0})

    # 创建迁移学习器
    detector = AnomalyDetector()
    transfer_learner = TransferLearner(detector)

    # 预训练
    pretrain_result = transfer_learner.pretrain(X_pretrain)
    print(f"✅ 预训练完成: {len(X_pretrain)} 条样本")

    # 微调
    finetune_result = transfer_learner.finetune(X_finetune)
    print(f"✅ 微调完成: {len(X_finetune)} 条样本")

    # 生成报告
    report = transfer_learner.get_transfer_learning_report()
    print(f"\n📊 迁移学习报告:")
    print(f"   预训练样本总数: {report['total_pretrain_samples']}")
    print(f"   微调样本总数: {report['total_finetune_samples']}")
    print(f"   预训练状态: {report['transfer_learning_status']['is_pretrained']}")
    print(f"   微调状态: {report['transfer_learning_status']['is_finetuned']}")


def example_3_few_shot_learning():
    """
    示例3：Few-Shot学习 - 小样本学习
    """
    print("\n" + "=" * 80)
    print("示例3：Few-Shot学习（小样本 + 数据增强）")
    print("=" * 80)

    # 生成少量真实数据（模拟）
    generator = PolicyBasedDataGenerator()
    real_data = generator.generate_batch(count=80)
    df_real = pd.DataFrame(real_data['students'])

    # 准备特征
    basic_cols = ['age_months', 'gender', 'height', 'weight']
    X_real = df_real[basic_cols].copy()
    X_real['gender'] = X_real['gender'].map({'male': 1, 'female': 0})

    # 创建Few-Shot学习器
    clustering = PatternClustering()
    few_shot = FewShotLearner(clustering)

    # 获取推荐策略
    strategy = few_shot.get_optimal_strategy(n_samples=len(X_real))
    print(f"📋 推荐策略: {strategy}")

    # 数据增强
    X_aug, _ = few_shot.augment_data(X_real, factor=3)
    print(f"🔄 数据增强: {len(X_real)} → {len(X_aug)} 条")

    # 训练
    result = few_shot.train_with_few_shot(
        X_real,
        use_augmentation=True,
        use_pretrained=False
    )

    print(f"✅ Few-Shot学习完成")
    print(f"   原始样本: {result['original_samples']}")
    print(f"   增强后样本: {result.get('augmented_samples', 'N/A')}")


def example_4_zero_shot_learning():
    """
    示例4：零样本学习 - 纯生成数据训练
    """
    print("\n" + "=" * 80)
    print("示例4：零样本学习（无真实数据）")
    print("=" * 80)

    # 创建零样本学习器
    detector = AnomalyDetector()
    zero_shot = ZeroShotLearner(detector)

    # 使用数据生成器训练
    generator = PolicyBasedDataGenerator()
    result = zero_shot.train_with_generated_data(
        data_generator=generator,
        n_samples=300
    )

    print(f"✅ 零样本学习完成（使用生成数据）")


def example_5_meta_learning():
    """
    示例5：元学习 - 学习如何学习
    """
    print("\n" + "=" * 80)
    print("示例5：元学习（多任务学习）")
    print("=" * 80)

    # 创建元学习器
    predictor = DevelopmentPredictor()
    meta_learner = MetaLearner(predictor)

    generator = PolicyBasedDataGenerator()

    # 学习多个任务
    for task_id in range(1, 4):
        # 生成任务数据
        task_data = generator.generate_batch(count=60)
        df_task = pd.DataFrame(task_data['students'])

        # 准备特征
        feature_cols = ['age_months', 'gender', 'height', 'weight']
        X_task = df_task[feature_cols].copy()
        X_task['gender'] = X_task['gender'].map({'male': 1, 'female': 0})

        target_cols = ['health_score', 'language_score', 'social_score']
        y_task = df_task[target_cols].copy()

        # 学习任务
        result = meta_learner.learn_task(
            task_data=(X_task, y_task),
            task_name=f"幼儿评估任务_{task_id}"
        )

        print(f"✅ 任务 {task_id} 学习完成")

    print(f"\n📊 元学习总结:")
    print(f"   已学习任务数: {len(meta_learner.task_history)}")

    # 快速适应新任务
    new_task_data = generator.generate_batch(count=10)
    df_new = pd.DataFrame(new_task_data['students'])
    X_new = df_new[feature_cols].copy()
    X_new['gender'] = X_new['gender'].map({'male': 1, 'female': 0})
    y_new = df_new[target_cols].copy()

    adapt_result = meta_learner.adapt_to_new_task(X_new, y_new, n_shots=5)
    print(f"✅ 快速适应新任务完成（5-shot learning）")


def main():
    """运行所有示例"""
    print("\n" + "=" * 80)
    print("🎓 模块化训练框架使用示例")
    print("=" * 80)
    print("本脚本展示如何使用 app/ml/training/ 中的模块化组件")
    print()

    # 运行示例
    example_1_basic_training()
    example_2_transfer_learning()
    example_3_few_shot_learning()
    example_4_zero_shot_learning()
    example_5_meta_learning()

    print("\n" + "=" * 80)
    print("✅ 所有示例运行完成！")
    print("=" * 80)
    print("\n💡 提示:")
    print("   - 实际训练请使用 train_models.py")
    print("   - 本脚本仅用于学习模块化组件的使用方法")
    print("   - 可以根据需要组合不同的训练策略")
    print("=" * 80)


if __name__ == '__main__':
    main()
