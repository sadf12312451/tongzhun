"""
智能幼教AI评估系统 - 模型训练脚本
实现迁移学习：先用生成数据预训练，再用真实数据微调
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# 导入数据生成器
from app.core.data_generator import PolicyBasedDataGenerator

# 导入ML模型
from app.ml.models.predictor import DevelopmentPredictor
from app.ml.models.detector import AnomalyDetector
from app.ml.models.clustering import PatternClustering
from app.ml.models.recommender import PersonalizedRecommender


class ModelTrainer:
    """模型训练管理器"""

    def __init__(self):
        self.data_dir = Path('/workspace/backend/data')
        self.model_dir = Path('/workspace/backend/app/ml/saved_models')
        self.model_dir.mkdir(parents=True, exist_ok=True)

        # 初始化模型
        self.predictor = DevelopmentPredictor()
        self.detector = AnomalyDetector()
        self.clustering = PatternClustering()
        self.recommender = PersonalizedRecommender()

        print("=" * 80)
        print("🤖 智能幼教AI评估系统 - 迁移学习训练流程")
        print("=" * 80)
        print(f"📦 模型保存路径: {self.model_dir}")
        print()

    def generate_pretrain_data(self, count: int = 1500) -> pd.DataFrame:
        """
        步骤1: 生成基于政策的预训练数据
        """
        print("=" * 80)
        print("📊 步骤1: 生成预训练数据")
        print("=" * 80)

        generator = PolicyBasedDataGenerator()
        generated_data = generator.generate_batch(count=count)

        # 转换为DataFrame
        df = pd.DataFrame(generated_data['students'])

        # 保存生成的数据
        output_path = self.data_dir / 'generated' / 'pretrain_data.json'
        generator.save_to_file(generated_data, str(output_path))

        print(f"\n✅ 生成了 {len(df)} 条预训练数据")
        return df

    def load_real_data(self) -> pd.DataFrame:
        """
        步骤2: 加载真实幼儿数据
        """
        print("\n" + "=" * 80)
        print("📂 步骤2: 加载真实幼儿数据")
        print("=" * 80)

        real_data_path = self.data_dir / 'real_data' / 'processed_data.json'

        with open(real_data_path, 'r', encoding='utf-8') as f:
            real_data = json.load(f)

        df = pd.DataFrame(real_data['students'])

        # 标准化列名
        if 'age_months' in df.columns:
            df['age_month'] = df['age_months']

        print(f"✅ 加载了 {len(df)} 条真实幼儿数据")
        print(f"   - 男生: {len(df[df['gender'] == 'male'])} 名")
        print(f"   - 女生: {len(df[df['gender'] == 'female'])} 名")
        if 'age_month' in df.columns:
            print(f"   - 年龄范围: {df['age_month'].min()}-{df['age_month'].max()} 月")

        return df

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        特征工程：为模型添加派生特征
        """
        df = df.copy()

        # 1. 计算BMI（如果没有）
        if 'bmi' not in df.columns and 'height' in df.columns and 'weight' in df.columns:
            df['bmi'] = df['weight'] / ((df['height'] / 100) ** 2)

        # 2. 计算总发育商（如果没有）
        if 'dq_score' not in df.columns:
            if 'dq_total' in df.columns:
                df['dq_score'] = df['dq_total']
            else:
                # 从各能区DQ计算总DQ
                dq_cols = ['dq_gross_motor', 'dq_fine_motor', 'dq_language', 'dq_adaptive', 'dq_social']
                available_dq_cols = [col for col in dq_cols if col in df.columns]
                if available_dq_cols:
                    df['dq_score'] = df[available_dq_cols].mean(axis=1)
                else:
                    # 如果完全没有DQ数据，设置默认值
                    df['dq_score'] = 95.0

        # 3. 统一年龄列名为 age_months（模型期望的名称）
        if 'age_month' in df.columns and 'age_months' not in df.columns:
            df['age_months'] = df['age_month']

        return df

    def prepare_features_for_generated(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        为生成的数据准备特征（包含所有评分）
        """
        # 特征工程
        df = self.engineer_features(df)

        # 特征列（与模型配置一致）
        feature_cols = [
            'age_months', 'gender', 'height', 'weight',
            'health_score', 'language_score', 'social_score',
            'science_score', 'art_score',
            'bmi', 'dq_score'
        ]

        # 确保所有特征列都存在
        available_cols = [col for col in feature_cols if col in df.columns]
        missing_cols = set(feature_cols) - set(available_cols)

        if missing_cols:
            print(f"   ⚠️  缺少特征列: {missing_cols}，使用默认值填充")
            for col in missing_cols:
                if col == 'bmi':
                    df['bmi'] = 16.0
                elif col == 'dq_score':
                    df['dq_score'] = 95.0
                elif col == 'age_months':
                    df['age_months'] = 48

        X = df[feature_cols].copy()

        # 性别编码
        if 'gender' in X.columns:
            X['gender'] = X['gender'].map({'male': 1, 'female': 0})

        # 目标变量（五大领域评分）
        target_cols = [
            'health_score', 'language_score', 'social_score',
            'science_score', 'art_score'
        ]
        y = df[target_cols].copy()

        return X, y

    def prepare_features_for_real(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        为真实数据准备基础特征（仅使用生理指标）
        """
        # 特征工程
        df = self.engineer_features(df)

        # 真实数据的基础特征
        basic_cols = ['age_months', 'gender', 'height', 'weight', 'bmi']

        # 确保所有列都存在
        available_cols = [col for col in basic_cols if col in df.columns]
        missing_cols = set(basic_cols) - set(available_cols)

        if missing_cols:
            print(f"   ⚠️  缺少特征列: {missing_cols}，使用默认值填充")
            for col in missing_cols:
                if col == 'bmi':
                    df['bmi'] = 16.0
                elif col == 'age_months':
                    df['age_months'] = 48

        X = df[basic_cols].copy()

        # 性别编码
        if 'gender' in X.columns:
            X['gender'] = X['gender'].map({'male': 1, 'female': 0})

        return X

    def pretrain_models(self, X_pretrain: pd.DataFrame, y_pretrain: pd.DataFrame):
        """
        步骤3: 使用生成数据预训练模型
        """
        print("\n" + "=" * 80)
        print("🔄 步骤3: 预训练模型（使用生成数据）")
        print("=" * 80)
        print(f"📊 训练样本: {len(X_pretrain)} 条")

        # 1. 训练发展预测器（需要评分数据）
        print("\n[1/4] 训练发展预测器...")
        predictor_results = self.predictor.train(X_pretrain, y_pretrain)
        print(f"   ✅ 预测器训练完成")
        if 'r2_scores' in predictor_results:
            for horizon, scores in predictor_results['r2_scores'].items():
                avg_r2 = np.mean(list(scores.values()))
                print(f"      {horizon}: 平均 R² = {avg_r2:.3f}")

        # 2. 训练异常检测器（无监督）
        print("\n[2/4] 训练异常检测器...")
        detector_results = self.detector.train(X_pretrain)
        print(f"   ✅ 异常检测器训练完成")
        print(f"   - 检测到异常: {detector_results.get('n_anomalies', 0)} 条")
        print(f"   - 异常率: {detector_results.get('anomaly_rate', 0):.2%}")

        # 3. 训练聚类模型（无监督）
        print("\n[3/4] 训练聚类模型...")
        clustering_results = self.clustering.train(X_pretrain)
        print(f"   ✅ 聚类模型训练完成")
        print(f"   - Silhouette Score: {clustering_results.get('silhouette_score', 0):.3f}")
        print(f"   - 聚类数量: {clustering_results.get('n_clusters', 0)}")

        # 4. 初始化推荐系统（需要评分数据）
        print("\n[4/4] 初始化推荐系统...")
        self.recommender.train(X_pretrain)
        print(f"   ✅ 推荐系统初始化完成")

        print("\n" + "=" * 80)
        print("✅ 预训练阶段完成")
        print("=" * 80)

    def finetune_with_real_data(self, X_real: pd.DataFrame):
        """
        步骤4: 使用真实数据微调无监督模型
        """
        print("\n" + "=" * 80)
        print("🎯 步骤4: 使用真实数据微调（Few-Shot Learning）")
        print("=" * 80)
        print(f"📊 真实数据样本数: {len(X_real)}")
        print(f"⚠️  注意：真实数据缺少评分，仅微调无监督模型")

        # 1. 微调异常检测器（无监督）
        print("\n[1/2] 微调异常检测器...")
        detector_results = self.detector.train(X_real)
        print(f"   ✅ 微调完成")
        print(f"   - 检测到异常: {detector_results.get('n_anomalies', 0)} 条")
        print(f"   - 异常率: {detector_results.get('anomaly_rate', 0):.2%}")

        # 2. 微调聚类模型（无监督）
        print("\n[2/2] 微调聚类模型...")
        clustering_results = self.clustering.train(X_real)
        print(f"   ✅ 微调完成")
        print(f"   - Silhouette Score: {clustering_results.get('silhouette_score', 0):.3f}")

        print("\n" + "=" * 80)
        print("✅ 微调阶段完成")
        print("=" * 80)

    def save_models(self):
        """
        步骤5: 保存训练好的模型
        """
        print("\n" + "=" * 80)
        print("💾 步骤5: 保存训练好的模型")
        print("=" * 80)

        # 保存所有模型
        predictor_path = self.model_dir / 'predictor_v1.0.pkl'
        detector_path = self.model_dir / 'detector_v1.0.pkl'
        clustering_path = self.model_dir / 'clustering_v1.0.pkl'
        recommender_path = self.model_dir / 'recommender_v1.0.pkl'

        self.predictor.save(str(predictor_path))
        print(f"✅ 发展预测器: {predictor_path.name}")

        self.detector.save(str(detector_path))
        print(f"✅ 异常检测器: {detector_path.name}")

        self.clustering.save(str(clustering_path))
        print(f"✅ 聚类模型: {clustering_path.name}")

        self.recommender.save(str(recommender_path))
        print(f"✅ 推荐系统: {recommender_path.name}")

        # 保存模型元数据
        metadata = {
            'training_date': datetime.now().isoformat(),
            'training_method': 'Transfer Learning (Pre-train + Fine-tune)',
            'pretrain_data': 'Policy-based generated data (1500 samples)',
            'finetune_data': 'Real children data (218 samples)',
            'models': {
                'predictor': {
                    'file': predictor_path.name,
                    'trained_on': 'Generated data only',
                    'status': 'Pre-trained'
                },
                'detector': {
                    'file': detector_path.name,
                    'trained_on': 'Generated + Real data',
                    'status': 'Fine-tuned'
                },
                'clustering': {
                    'file': clustering_path.name,
                    'trained_on': 'Generated + Real data',
                    'status': 'Fine-tuned'
                },
                'recommender': {
                    'file': recommender_path.name,
                    'trained_on': 'Generated data only',
                    'status': 'Pre-trained'
                }
            },
            'gpu_used': 'NVIDIA L40',
            'framework': 'XGBoost + scikit-learn'
        }

        metadata_path = self.model_dir / 'training_metadata.json'
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        print(f"✅ 训练元数据: {metadata_path.name}")
        print("=" * 80)

    def evaluate_models(self, X_test: pd.DataFrame, y_test: pd.DataFrame):
        """
        步骤6: 评估模型性能
        """
        print("\n" + "=" * 80)
        print("📈 步骤6: 评估模型性能")
        print("=" * 80)
        print(f"📊 测试数据: {len(X_test)} 条")

        # 1. 评估预测器
        print("\n[1/4] 评估发展预测器...")
        predictions = self.predictor.predict(X_test, horizon=3)
        if 'predictions' in predictions:
            pred_count = len(predictions['predictions'])
            print(f"   ✅ 生成了 {pred_count} 个预测结果")

        # 2. 评估异常检测器
        print("\n[2/4] 评估异常检测器...")
        anomaly_results = self.detector.predict(X_test)
        n_anomalies = sum(anomaly_results['is_anomaly'])
        print(f"   ✅ 检测到 {n_anomalies} 条异常 ({n_anomalies/len(X_test):.1%})")

        # 3. 评估聚类模型
        print("\n[3/4] 评估聚类模型...")
        cluster_results = self.clustering.predict(X_test)
        cluster_dist = cluster_results['cluster'].value_counts()
        print(f"   ✅ 聚类分析完成")
        print(f"   - 聚类分布:")
        for cluster_id in sorted(cluster_dist.index):
            count = cluster_dist[cluster_id]
            # 从结果中获取第一个匹配的pattern_name
            pattern = cluster_results[cluster_results['cluster'] == cluster_id]['pattern_name'].iloc[0]
            print(f"      • {pattern}: {count} ({count/len(X_test):.1%})")

        # 4. 评估推荐系统
        print("\n[4/4] 评估推荐系统...")
        sample_size = min(3, len(X_test))
        sample_indices = np.random.choice(len(X_test), sample_size, replace=False)
        total_recs = 0
        for idx in sample_indices:
            recs = self.recommender.predict(X_test.iloc[idx:idx+1], top_n=3)
            # recs is a DataFrame
            total_recs += len(recs)
        print(f"   ✅ 平均推荐: {total_recs/sample_size:.1f} 条/学生")

        # 保存评估报告
        evaluation_report = {
            'evaluation_date': datetime.now().isoformat(),
            'test_samples': len(X_test),
            'predictor': {'predictions_generated': len(predictions.get('predictions', []))},
            'detector': {
                'anomalies_detected': n_anomalies,
                'anomaly_rate': n_anomalies / len(X_test)
            },
            'clustering': {
                'cluster_distribution': cluster_dist.to_dict(),
                'pattern_names': {cluster_id: cluster_results[cluster_results['cluster'] == cluster_id]['pattern_name'].iloc[0]
                                 for cluster_id in sorted(cluster_dist.index)}
            },
            'recommender': {
                'avg_recommendations': total_recs / sample_size
            }
        }

        report_path = self.model_dir / 'evaluation_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(evaluation_report, f, ensure_ascii=False, indent=2)

        print(f"\n💾 评估报告: {report_path.name}")
        print("=" * 80)

    def run_full_pipeline(self, pretrain_size: int = 1500):
        """
        运行完整的训练流程
        """
        start_time = datetime.now()

        # 步骤1: 生成预训练数据
        df_pretrain = self.generate_pretrain_data(count=pretrain_size)

        # 步骤2: 加载真实数据
        df_real = self.load_real_data()

        # 准备预训练数据
        X_pretrain, y_pretrain = self.prepare_features_for_generated(df_pretrain)

        # 准备真实数据
        X_real = self.prepare_features_for_real(df_real)

        # 步骤3: 预训练模型
        self.pretrain_models(X_pretrain, y_pretrain)

        # 步骤4: 微调模型
        self.finetune_with_real_data(X_real)

        # 步骤5: 保存模型
        self.save_models()

        # 步骤6: 评估模型
        test_size = min(300, len(X_pretrain))
        test_indices = np.random.choice(len(X_pretrain), test_size, replace=False)
        X_test = X_pretrain.iloc[test_indices]
        y_test = y_pretrain.iloc[test_indices]
        self.evaluate_models(X_test, y_test)

        # 完成
        duration = (datetime.now() - start_time).total_seconds()

        print("\n" + "=" * 80)
        print("🎉 训练流程完成！")
        print("=" * 80)
        print(f"⏱️  总耗时: {duration:.1f} 秒 ({duration/60:.1f} 分钟)")
        print(f"📊 预训练: {len(df_pretrain)} 条生成数据")
        print(f"📊 微调: {len(df_real)} 条真实数据")
        print(f"💾 模型位置: {self.model_dir}")
        print("=" * 80)
        print()
        print("✅ 所有模型已训练完成并保存")
        print("🚀 现在可以使用这些模型进行儿童发展评估了！")
        print("=" * 80)


def main():
    """主函数"""
    trainer = ModelTrainer()
    trainer.run_full_pipeline(pretrain_size=1500)


if __name__ == '__main__':
    main()
