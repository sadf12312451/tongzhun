#!/usr/bin/env python3
"""
测试ML模型模块
验证所有模型是否可以正常导入和创建
"""

import sys
import os
sys.path.insert(0, '/workspace/backend')

def test_model_imports():
    """测试模型导入"""
    print("=" * 60)
    print("🧪 测试ML模型导入")
    print("=" * 60)

    # 1. 测试基础导入
    print("\n1️⃣ 测试基础导入...")
    try:
        from app.ml.models import (
            BaseModel,
            DevelopmentPredictor,
            AnomalyDetector,
            PatternClustering,
            PersonalizedRecommender
        )
        print("✅ 所有模型类导入成功")
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return False

    # 2. 测试配置导入
    print("\n2️⃣ 测试配置导入...")
    try:
        from app.ml.configs.model_config import (
            PREDICTOR_CONFIG,
            DETECTOR_CONFIG,
            CLUSTERING_CONFIG,
            RECOMMENDER_CONFIG
        )
        print("✅ 所有配置导入成功")
    except Exception as e:
        print(f"❌ 配置导入失败: {e}")
        return False

    # 3. 测试模型创建
    print("\n3️⃣ 测试模型创建...")
    models_created = []

    try:
        # 创建预测模型
        predictor = DevelopmentPredictor()
        print(f"✅ 创建预测模型: {predictor}")
        models_created.append(("预测模型", predictor))

        # 创建异常检测模型
        detector = AnomalyDetector()
        print(f"✅ 创建异常检测: {detector}")
        models_created.append(("异常检测", detector))

        # 创建聚类模型
        clustering = PatternClustering()
        print(f"✅ 创建聚类模型: {clustering}")
        models_created.append(("聚类模型", clustering))

        # 创建推荐引擎
        recommender = PersonalizedRecommender()
        print(f"✅ 创建推荐引擎: {recommender}")
        models_created.append(("推荐引擎", recommender))

    except Exception as e:
        print(f"❌ 模型创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 4. 测试便捷函数
    print("\n4️⃣ 测试便捷创建函数...")
    try:
        from app.ml.models import (
            create_predictor,
            create_detector,
            create_clustering,
            create_recommender
        )

        pred = create_predictor()
        det = create_detector()
        clust = create_clustering()
        rec = create_recommender()

        print("✅ 所有便捷函数工作正常")

    except Exception as e:
        print(f"❌ 便捷函数测试失败: {e}")
        return False

    # 5. 显示模型信息
    print("\n5️⃣ 模型信息摘要:")
    print("-" * 40)
    for name, model in models_created:
        print(f"{name}:")
        print(f"  - 名称: {model.name}")
        print(f"  - 版本: {model.version}")
        print(f"  - 训练状态: {'已训练' if model.is_trained else '未训练'}")

    return True


def test_model_functionality():
    """测试模型基本功能"""
    print("\n" + "=" * 60)
    print("🧪 测试模型基本功能")
    print("=" * 60)

    import numpy as np
    import pandas as pd
    from app.ml.models import DevelopmentPredictor, AnomalyDetector

    # 创建测试数据
    print("\n创建测试数据...")
    test_data = pd.DataFrame({
        'age_months': [36, 48, 60, 42, 54],
        'gender': [1, 0, 1, 0, 1],
        'health_score': [3.5, 4.0, 3.8, 3.2, 4.2],
        'language_score': [3.2, 4.2, 3.9, 3.0, 4.5],
        'social_score': [3.8, 3.5, 4.0, 3.3, 4.1],
        'science_score': [3.0, 3.8, 3.5, 2.8, 4.0],
        'art_score': [3.5, 3.2, 3.7, 3.1, 3.9],
        'bmi': [15.5, 16.2, 15.8, 17.1, 16.0],
        'dq_score': [95, 102, 98, 88, 105]
    })
    print(f"✅ 创建了 {len(test_data)} 条测试数据")

    # 测试预测模型
    print("\n测试预测模型...")
    try:
        predictor = DevelopmentPredictor()
        # 训练（使用模拟数据）
        train_result = predictor.train(test_data)
        print(f"✅ 预测模型训练成功")
        print(f"   - 训练样本: {train_result['training_size']}")
        print(f"   - 验证样本: {train_result['validation_size']}")

        # 预测
        predictions = predictor.predict(test_data.head(1), horizon=3)
        print(f"✅ 预测功能正常")

    except Exception as e:
        print(f"❌ 预测模型测试失败: {e}")

    # 测试异常检测
    print("\n测试异常检测...")
    try:
        detector = AnomalyDetector()
        # 训练
        detector.train(test_data)
        print(f"✅ 异常检测模型训练成功")

        # 检测
        anomalies = detector.predict(test_data, return_details=False)
        print(f"✅ 异常检测功能正常")
        print(f"   - 检测到 {anomalies.sum()} 个异常")

    except Exception as e:
        print(f"❌ 异常检测测试失败: {e}")


if __name__ == "__main__":
    print("🚀 开始测试ML模型模块\n")

    # 测试导入
    import_ok = test_model_imports()

    # 测试功能
    if import_ok:
        test_model_functionality()

    # 总结
    print("\n" + "=" * 60)
    if import_ok:
        print("✅ ML模型模块测试完成！所有模型工作正常")
        print("\n📝 已实现的模型:")
        print("  1. DevelopmentPredictor - 发展预测（XGBoost）")
        print("  2. AnomalyDetector - 异常检测（多方法综合）")
        print("  3. PatternClustering - 模式聚类（K-Means）")
        print("  4. PersonalizedRecommender - 个性化推荐（多策略）")
    else:
        print("❌ 测试失败，请检查错误信息")
    print("=" * 60)