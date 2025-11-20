"""
演示训练好的AI模型使用
展示如何加载模型并进行儿童发展评估
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json

# 导入模型
from app.ml.models.predictor import DevelopmentPredictor
from app.ml.models.detector import AnomalyDetector
from app.ml.models.clustering import PatternClustering
from app.ml.models.recommender import PersonalizedRecommender


def load_trained_models():
    """加载训练好的模型"""
    model_dir = Path('/workspace/backend/app/ml/saved_models')

    print("=" * 80)
    print("📦 加载训练好的AI模型")
    print("=" * 80)

    # 使用类方法加载模型
    predictor = DevelopmentPredictor.load(str(model_dir / 'predictor_v1.0.pkl'))
    print("✅ 发展预测器加载完成")

    detector = AnomalyDetector.load(str(model_dir / 'detector_v1.0.pkl'))
    print("✅ 异常检测器加载完成")

    clustering = PatternClustering.load(str(model_dir / 'clustering_v1.0.pkl'))
    print("✅ 聚类模型加载完成")

    recommender = PersonalizedRecommender.load(str(model_dir / 'recommender_v1.0.pkl'))
    print("✅ 推荐系统加载完成")

    print()
    return predictor, detector, clustering, recommender


def create_sample_children():
    """创建示例儿童数据"""
    print("=" * 80)
    print("👶 创建示例儿童数据")
    print("=" * 80)

    children = pd.DataFrame([
        {
            'name': '小明',
            'age_months': 48,
            'gender': 1,  # male
            'height': 105.0,
            'weight': 17.5,
            'health_score': 4.2,
            'language_score': 3.8,
            'social_score': 4.0,
            'science_score': 3.5,
            'art_score': 3.6,
            'bmi': 15.9,
            'dq_score': 98.0
        },
        {
            'name': '小红',
            'age_months': 54,
            'gender': 0,  # female
            'height': 110.0,
            'weight': 18.5,
            'health_score': 3.9,
            'language_score': 4.5,
            'social_score': 4.3,
            'science_score': 3.7,
            'art_score': 4.2,
            'bmi': 15.3,
            'dq_score': 105.0
        },
        {
            'name': '小刚',
            'age_months': 60,
            'gender': 1,
            'age_months': 60,
            'height': 115.0,
            'weight': 20.0,
            'health_score': 4.5,
            'language_score': 3.2,
            'social_score': 3.4,
            'science_score': 4.0,
            'art_score': 3.0,
            'bmi': 15.1,
            'dq_score': 92.0
        }
    ])

    for idx, child in children.iterrows():
        print(f"{idx+1}. {child['name']} - {child['age_months']}月龄, "
              f"健康:{child['health_score']}, 语言:{child['language_score']}, "
              f"社会:{child['social_score']}, 科学:{child['science_score']}, "
              f"艺术:{child['art_score']}")

    print()
    return children


def demo_predictor(predictor, children):
    """演示发展预测器"""
    print("=" * 80)
    print("🔮 发展预测演示")
    print("=" * 80)

    X = children[['age_months', 'gender', 'height', 'weight',
                  'health_score', 'language_score', 'social_score',
                  'science_score', 'art_score', 'bmi', 'dq_score']]

    # 预测3个月后的发展
    predictions = predictor.predict(X, horizon=3, return_confidence=True)

    if 'predictions' in predictions and len(predictions['predictions']) > 0:
        print("📊 3个月后发展预测:")
        for idx, child in children.iterrows():
            print(f"\n{child['name']}:")
            pred = predictions['predictions'][idx]
            for field in ['health_score', 'language_score', 'social_score',
                         'science_score', 'art_score']:
                current = child[field]
                future = pred.get(field, current)
                change = future - current
                print(f"  • {field.replace('_score', '')}: {current:.1f} → {future:.1f} "
                      f"({'↑' if change > 0 else '↓'}{abs(change):.1f})")
    else:
        print("⚠️  预测功能需要更多训练数据")

    print()


def demo_detector(detector, children):
    """演示异常检测器"""
    print("=" * 80)
    print("🔍 异常检测演示")
    print("=" * 80)

    X = children[['age_months', 'gender', 'height', 'weight',
                  'health_score', 'language_score', 'social_score',
                  'science_score', 'art_score', 'bmi', 'dq_score']]

    results = detector.predict(X, return_details=True)

    print("📊 异常检测结果:")
    for idx, child in children.iterrows():
        result = results.iloc[idx]
        is_anomaly = result['is_anomaly']
        score = result['anomaly_score']

        status = "⚠️  检测到异常" if is_anomaly else "✅ 正常发展"
        print(f"\n{child['name']}: {status} (异常分数: {score:.2f})")

        if is_anomaly:
            print(f"  异常维度: {result.get('anomaly_dimensions', '未知')}")
            print(f"  建议: {result.get('intervention_suggestions', '建议咨询专业人员')}")

    print()


def demo_clustering(clustering, children):
    """演示聚类模型"""
    print("=" * 80)
    print("🎯 发展模式识别演示")
    print("=" * 80)

    X = children[['age_months', 'gender', 'height', 'weight',
                  'health_score', 'language_score', 'social_score',
                  'science_score', 'art_score', 'bmi', 'dq_score']]

    results = clustering.predict(X, return_details=True)

    print("📊 发展模式识别结果:")
    for idx, child in children.iterrows():
        result = results.iloc[idx]
        cluster = result['cluster']
        pattern_name = result['pattern_name']
        pattern_score = result.get('pattern_score', 0.0)

        print(f"\n{child['name']}:")
        print(f"  • 发展模式: {pattern_name}")
        print(f"  • 匹配度: {pattern_score:.1%}")
        if 'suggestions' in result and result['suggestions']:
            print(f"  • 建议: {result['suggestions']}")

    print()


def demo_recommender(recommender, children):
    """演示推荐系统"""
    print("=" * 80)
    print("💡 个性化推荐演示")
    print("=" * 80)

    X = children[['age_months', 'gender', 'height', 'weight',
                  'health_score', 'language_score', 'social_score',
                  'science_score', 'art_score', 'bmi', 'dq_score']]

    for idx, child in children.iterrows():
        print(f"\n📝 {child['name']}的个性化推荐:")

        recommendations = recommender.predict(
            X.iloc[idx:idx+1],
            top_n=3,
            return_details=True
        )

        if len(recommendations) > 0:
            for i, rec in recommendations.iterrows():
                print(f"  {i+1}. {rec.get('name', '未知活动')}")
                print(f"     类别: {rec.get('category', '未知')}")
                print(f"     目标: {rec.get('target_field', '未知')}")
                print(f"     时长: {rec.get('duration', 30)}分钟")
                print(f"     描述: {rec.get('description', '无描述')}")
        else:
            print("  暂无推荐")

    print()


def generate_summary_report(predictor, detector, clustering, recommender):
    """生成训练总结报告"""
    print("=" * 80)
    print("📄 训练总结报告")
    print("=" * 80)

    model_dir = Path('/workspace/backend/app/ml/saved_models')

    # 读取训练元数据
    with open(model_dir / 'training_metadata.json', 'r') as f:
        metadata = json.load(f)

    # 读取评估报告
    with open(model_dir / 'evaluation_report.json', 'r') as f:
        evaluation = json.load(f)

    print(f"\n🗓️  训练时间: {metadata['training_date']}")
    print(f"🔧 训练方法: {metadata['training_method']}")
    print(f"💻 GPU: {metadata['gpu_used']}")
    print(f"🛠️  框架: {metadata['framework']}")

    print(f"\n📊 训练数据:")
    print(f"  • 预训练: {metadata['pretrain_data']}")
    print(f"  • 微调: {metadata['finetune_data']}")

    print(f"\n🤖 模型状态:")
    for model_name, model_info in metadata['models'].items():
        status_emoji = "✅" if model_info['status'] == 'Fine-tuned' else "⚡"
        print(f"  {status_emoji} {model_name}: {model_info['status']}")
        print(f"     训练数据: {model_info['trained_on']}")

    print(f"\n📈 评估结果 (测试集: {evaluation['test_samples']}条):")
    print(f"  • 异常检测: {evaluation['detector']['anomalies_detected']}条异常 "
          f"({evaluation['detector']['anomaly_rate']:.1%})")
    print(f"  • 聚类分析: 识别出{len(evaluation['clustering']['pattern_names'])}种发展模式")
    print(f"  • 推荐系统: 平均{evaluation['recommender']['avg_recommendations']:.1f}条推荐/学生")

    print("\n💾 模型文件:")
    for pkl_file in model_dir.glob('*.pkl'):
        size_kb = pkl_file.stat().st_size / 1024
        print(f"  • {pkl_file.name}: {size_kb:.1f} KB")

    print()


def main():
    """主函数"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "智慧幼教 AI 评估系统" + " " * 38 + "║")
    print("║" + " " * 25 + "训练模型演示" + " " * 41 + "║")
    print("╚" + "═" * 78 + "╝")
    print()

    # 1. 加载模型
    predictor, detector, clustering, recommender = load_trained_models()

    # 2. 创建示例数据
    children = create_sample_children()

    # 3. 演示各个模型
    demo_predictor(predictor, children)
    demo_detector(detector, children)
    demo_clustering(clustering, children)
    demo_recommender(recommender, children)

    # 4. 生成总结报告
    generate_summary_report(predictor, detector, clustering, recommender)

    print("=" * 80)
    print("✅ 演示完成！")
    print("=" * 80)
    print()
    print("📌 下一步:")
    print("  1. 集成到FastAPI后端")
    print("  2. 开发前端界面")
    print("  3. 部署到生产环境")
    print("=" * 80)


if __name__ == '__main__':
    main()
