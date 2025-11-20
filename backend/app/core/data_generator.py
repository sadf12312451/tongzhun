"""
基于政策标准的智能数据生成器
完全基于国家政策文档生成科学、合理的儿童发展数据
不依赖单一幼儿园数据，具有良好的泛化性

政策依据：
1. 《3-6岁儿童学习与发展指南》（教育部2012年）
2. 《0岁～6岁儿童发育行为评估量表》（WS/T 580-2017）
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import random
from dataclasses import dataclass
from enum import Enum


class AgeGroup(Enum):
    """年龄组枚举"""
    AGE_3_4 = "3-4岁"
    AGE_4_5 = "4-5岁"
    AGE_5_6 = "5-6岁"


class DevelopmentDomain(Enum):
    """五大发展领域枚举（基于3-6岁指南）"""
    HEALTH = "健康"
    LANGUAGE = "语言"
    SOCIAL = "社会"
    SCIENCE = "科学"
    ART = "艺术"


class DevelopmentArea(Enum):
    """五大能区枚举（基于WS/T 580-2017）"""
    GROSS_MOTOR = "大运动"
    FINE_MOTOR = "精细动作"
    LANGUAGE = "语言"
    ADAPTIVE = "适应能力"
    SOCIAL = "社会行为"


@dataclass
class PolicyStandard:
    """政策标准数据结构"""
    age_group: str
    height_range: Tuple[float, float]  # (min, max)
    weight_range: Tuple[float, float]  # (min, max)
    domain_standards: Dict[str, str]   # 各领域发展标准


class PolicyBasedDataGenerator:
    """
    基于政策标准的数据生成器
    核心创新：完全基于国家政策文档，不依赖特定幼儿园数据
    """

    def __init__(self):
        """初始化数据生成器，加载政策标准"""
        self._load_policy_standards()
        self._load_dq_standards()

    def _load_policy_standards(self):
        """
        加载《3-6岁儿童学习与发展指南》中的标准
        包括生理指标和五大领域发展标准
        """
        self.standards_3_6 = {
            AgeGroup.AGE_3_4: PolicyStandard(
                age_group="3-4岁",
                height_range=(94.9, 111.7),  # 基于指南中的数据
                weight_range=(12.7, 21.2),
                domain_standards={
                    DevelopmentDomain.HEALTH.value: "身心状态良好，情绪安定愉快",
                    DevelopmentDomain.LANGUAGE.value: "能听懂日常会话，愿意表达",
                    DevelopmentDomain.SOCIAL.value: "愿意与他人交往，能与同伴友好相处",
                    DevelopmentDomain.SCIENCE.value: "对事物好奇，愿意探究",
                    DevelopmentDomain.ART.value: "喜欢艺术活动，能用声音、动作表现"
                }
            ),
            AgeGroup.AGE_4_5: PolicyStandard(
                age_group="4-5岁",
                height_range=(100.7, 119.2),
                weight_range=(14.1, 24.2),
                domain_standards={
                    DevelopmentDomain.HEALTH.value: "动作发展良好，有一定的平衡能力",
                    DevelopmentDomain.LANGUAGE.value: "能清楚地表达自己的想法",
                    DevelopmentDomain.SOCIAL.value: "能与同伴合作，理解基本规则",
                    DevelopmentDomain.SCIENCE.value: "能观察比较，发现简单规律",
                    DevelopmentDomain.ART.value: "能用多种方式表现，有初步创造性"
                }
            ),
            AgeGroup.AGE_5_6: PolicyStandard(
                age_group="5-6岁",
                height_range=(106.1, 125.8),
                weight_range=(15.9, 27.1),
                domain_standards={
                    DevelopmentDomain.HEALTH.value: "动作灵活协调，有较强的平衡能力",
                    DevelopmentDomain.LANGUAGE.value: "能有序、连贯、清楚地讲述",
                    DevelopmentDomain.SOCIAL.value: "能主动合作，理解并遵守规则",
                    DevelopmentDomain.SCIENCE.value: "能主动探究，尝试简单的实验",
                    DevelopmentDomain.ART.value: "有自己的审美观点，能创造性表现"
                }
            )
        }

    def _load_dq_standards(self):
        """
        加载WS/T 580-2017中的发育商(DQ)标准
        """
        self.dq_standards = {
            "优秀": (130, float('inf')),
            "良好": (110, 129),
            "中等": (80, 109),
            "临界偏低": (70, 79),
            "智力发育障碍": (0, 69)
        }

        # 五大能区的评估权重
        self.area_weights = {
            DevelopmentArea.GROSS_MOTOR.value: 0.2,
            DevelopmentArea.FINE_MOTOR.value: 0.2,
            DevelopmentArea.LANGUAGE.value: 0.2,
            DevelopmentArea.ADAPTIVE.value: 0.2,
            DevelopmentArea.SOCIAL.value: 0.2
        }

    def _get_age_group(self, age_months: int) -> AgeGroup:
        """根据月龄获取年龄组"""
        if 36 <= age_months < 48:
            return AgeGroup.AGE_3_4
        elif 48 <= age_months < 60:
            return AgeGroup.AGE_4_5
        elif 60 <= age_months <= 72:
            return AgeGroup.AGE_5_6
        else:
            # 对于超出3-6岁范围的，返回最接近的组
            if age_months < 36:
                return AgeGroup.AGE_3_4
            else:
                return AgeGroup.AGE_5_6

    def _generate_age_months(self) -> int:
        """
        生成月龄
        基于幼儿园实际年龄分布，主要集中在36-72月
        """
        # 使用截断正态分布，中心在54月（4.5岁）
        age = np.random.normal(54, 10)
        age = np.clip(age, 36, 72)
        return int(age)

    def _generate_gender(self) -> str:
        """
        生成性别
        基于统计学男女比例约1.05:1
        """
        return 'male' if np.random.random() < 0.512 else 'female'

    def _generate_height(self, age_months: int, gender: str) -> float:
        """
        根据年龄和性别生成身高
        基于《3-6岁儿童学习与发展指南》的标准范围
        """
        age_group = self._get_age_group(age_months)
        standard = self.standards_3_6[age_group]
        min_height, max_height = standard.height_range

        # 性别差异：男童平均身高略高于女童（约2-3%）
        if gender == 'male':
            min_height *= 1.01
            max_height *= 1.01
        else:
            min_height *= 0.99
            max_height *= 0.99

        # 使用正态分布，大部分儿童在中间范围
        mean_height = (min_height + max_height) / 2
        std_height = (max_height - min_height) / 6  # 99.7%在范围内

        height = np.random.normal(mean_height, std_height)
        height = np.clip(height, min_height, max_height)

        return round(height, 1)

    def _generate_weight(self, age_months: int, gender: str, height: float) -> float:
        """
        根据年龄、性别和身高生成体重
        考虑身高体重的相关性
        """
        age_group = self._get_age_group(age_months)
        standard = self.standards_3_6[age_group]
        min_weight, max_weight = standard.weight_range

        # 性别差异
        if gender == 'male':
            min_weight *= 1.02
            max_weight *= 1.02
        else:
            min_weight *= 0.98
            max_weight *= 0.98

        # 基于身高调整体重（身高体重相关性）
        height_range = standard.height_range
        height_ratio = (height - height_range[0]) / (height_range[1] - height_range[0])

        # 体重倾向于与身高成比例
        expected_weight = min_weight + (max_weight - min_weight) * height_ratio
        std_weight = (max_weight - min_weight) / 8

        weight = np.random.normal(expected_weight, std_weight)
        weight = np.clip(weight, min_weight * 0.9, max_weight * 1.1)

        return round(weight, 1)

    def _calculate_bmi_status(self, weight: float, height: float, age_months: int) -> str:
        """
        计算BMI并判断营养状况
        基于WHO和中国儿童生长标准
        """
        height_m = height / 100
        bmi = weight / (height_m ** 2)

        # 基于年龄的BMI标准（简化版）
        if age_months < 48:  # 3-4岁
            if bmi < 14:
                return "偏瘦"
            elif bmi < 17:
                return "正常"
            elif bmi < 18.5:
                return "超重"
            else:
                return "肥胖"
        elif age_months < 60:  # 4-5岁
            if bmi < 13.5:
                return "偏瘦"
            elif bmi < 16.5:
                return "正常"
            elif bmi < 18:
                return "超重"
            else:
                return "肥胖"
        else:  # 5-6岁
            if bmi < 13:
                return "偏瘦"
            elif bmi < 16:
                return "正常"
            elif bmi < 17.5:
                return "超重"
            else:
                return "肥胖"

    def _generate_development_scores(self, age_months: int, gender: str) -> Dict[str, float]:
        """
        生成五大领域发展评分
        基于《3-6岁儿童学习与发展指南》的发展目标
        """
        age_group = self._get_age_group(age_months)

        # 基础分数：大部分儿童在中等偏上水平
        base_scores = {
            DevelopmentDomain.HEALTH.value: np.random.normal(3.8, 0.5),
            DevelopmentDomain.LANGUAGE.value: np.random.normal(3.7, 0.6),
            DevelopmentDomain.SOCIAL.value: np.random.normal(3.6, 0.6),
            DevelopmentDomain.SCIENCE.value: np.random.normal(3.5, 0.7),
            DevelopmentDomain.ART.value: np.random.normal(3.4, 0.7)
        }

        # 性别差异（基于发展心理学研究）
        if gender == 'female':
            base_scores[DevelopmentDomain.LANGUAGE.value] += 0.1
            base_scores[DevelopmentDomain.ART.value] += 0.1
        else:
            base_scores[DevelopmentDomain.HEALTH.value] += 0.1
            base_scores[DevelopmentDomain.SCIENCE.value] += 0.05

        # 年龄调整（大龄儿童分数略高）
        age_factor = (age_months - 36) / 36  # 0-1之间
        for domain in base_scores:
            base_scores[domain] += age_factor * 0.3

        # 确保分数在合理范围内（1-5分制）
        for domain in base_scores:
            base_scores[domain] = np.clip(base_scores[domain], 1.0, 5.0)
            base_scores[domain] = round(base_scores[domain], 1)

        return base_scores

    def _generate_dq_scores(self, age_months: int) -> Dict[str, float]:
        """
        生成五大能区的发育商(DQ)分数
        基于WS/T 580-2017标准
        """
        # 大部分儿童DQ在80-110之间（中等水平）
        mean_dq = 95
        std_dq = 15

        dq_scores = {}
        for area in DevelopmentArea:
            # 生成各能区DQ，允许有一定差异
            dq = np.random.normal(mean_dq, std_dq)
            dq = np.clip(dq, 50, 150)
            dq_scores[area.value] = round(dq, 1)

        # 添加一些相关性：语言和适应能力通常相关
        correlation = np.random.uniform(0.3, 0.7)
        dq_scores[DevelopmentArea.ADAPTIVE.value] = round(
            dq_scores[DevelopmentArea.LANGUAGE.value] * correlation +
            dq_scores[DevelopmentArea.ADAPTIVE.value] * (1 - correlation), 1
        )

        # 计算总DQ
        total_dq = sum(dq_scores.values()) / len(dq_scores)
        dq_scores['总发育商'] = round(total_dq, 1)

        return dq_scores

    def _get_dq_level(self, dq_score: float) -> str:
        """根据DQ分数获取发育等级"""
        for level, (min_score, max_score) in self.dq_standards.items():
            if min_score <= dq_score <= max_score:
                return level
        return "中等"

    def generate_student(self, student_id: int, class_name: str = None) -> Dict:
        """
        生成单个学生数据
        完全基于政策标准，具有良好的科学性和泛化性
        """
        # 基本信息
        age_months = self._generate_age_months()
        gender = self._generate_gender()

        # 生理指标
        height = self._generate_height(age_months, gender)
        weight = self._generate_weight(age_months, gender, height)
        bmi_status = self._calculate_bmi_status(weight, height, age_months)

        # 发展评分
        development_scores = self._generate_development_scores(age_months, gender)
        dq_scores = self._generate_dq_scores(age_months)
        dq_level = self._get_dq_level(dq_scores['总发育商'])

        # 生成姓名
        surnames = ['张', '李', '王', '刘', '陈', '杨', '黄', '赵', '吴', '周']
        male_names = ['浩然', '子轩', '宇航', '梓豪', '子涵', '博文', '天佑', '俊熙']
        female_names = ['梓涵', '雨涵', '欣怡', '梦琪', '诗涵', '若曦', '一诺', '依诺']

        surname = random.choice(surnames)
        given_name = random.choice(male_names if gender == 'male' else female_names)
        name = f"{surname}{given_name}"

        # 年龄格式化
        years = age_months // 12
        months = age_months % 12
        age_str = f"{years}岁{months}月" if months > 0 else f"{years}岁"

        # 构建学生数据
        student = {
            'id': student_id,
            'name': name,
            'gender': gender,
            'age_original': age_str,
            'age_month': age_months,
            'height': height,
            'weight': weight,
            'bmi_status': bmi_status,
            'class': class_name or f"中{(student_id-1)//30+1}班",

            # 五大领域评分（3-6岁指南）
            'health_score': development_scores[DevelopmentDomain.HEALTH.value],
            'language_score': development_scores[DevelopmentDomain.LANGUAGE.value],
            'social_score': development_scores[DevelopmentDomain.SOCIAL.value],
            'science_score': development_scores[DevelopmentDomain.SCIENCE.value],
            'art_score': development_scores[DevelopmentDomain.ART.value],

            # 五大能区DQ（WS/T 580-2017）
            'dq_gross_motor': dq_scores[DevelopmentArea.GROSS_MOTOR.value],
            'dq_fine_motor': dq_scores[DevelopmentArea.FINE_MOTOR.value],
            'dq_language': dq_scores[DevelopmentArea.LANGUAGE.value],
            'dq_adaptive': dq_scores[DevelopmentArea.ADAPTIVE.value],
            'dq_social': dq_scores[DevelopmentArea.SOCIAL.value],
            'dq_total': dq_scores['总发育商'],
            'dq_level': dq_level,

            # 元数据
            'source': '政策标准数据生成器',
            'policy_basis': '《3-6岁儿童学习与发展指南》+ WS/T 580-2017',
            'generated_timestamp': datetime.now().isoformat()
        }

        return student

    def generate_batch(self, count: int = 100, class_names: List[str] = None) -> Dict:
        """
        批量生成学生数据
        """
        print("=" * 80)
        print(f"🎯 基于政策标准的数据生成器")
        print(f"📚 政策依据：")
        print(f"   - 《3-6岁儿童学习与发展指南》（教育部2012年）")
        print(f"   - 《0岁～6岁儿童发育行为评估量表》（WS/T 580-2017）")
        print(f"🎲 生成数量：{count} 条")
        print("=" * 80)
        print()

        students = []

        # 如果没有指定班级，自动生成
        if not class_names:
            num_classes = max(1, count // 25)  # 每班约25人
            class_names = []
            for i in range(num_classes):
                if i < num_classes // 3:
                    class_names.append(f"小{i+1}班")
                elif i < 2 * num_classes // 3:
                    class_names.append(f"中{i-num_classes//3+1}班")
                else:
                    class_names.append(f"大{i-2*num_classes//3+1}班")

        # 生成学生数据
        students_per_class = count // len(class_names)
        student_id = 1

        for class_name in class_names:
            class_count = students_per_class
            if class_name == class_names[-1]:
                class_count = count - len(students)

            print(f"生成 {class_name}: ", end='', flush=True)
            for i in range(class_count):
                student = self.generate_student(student_id, class_name)
                students.append(student)
                student_id += 1

                if (i + 1) % 10 == 0:
                    print(f"{i+1}...", end='', flush=True)

            print(f" ✅ {class_count}名")

        # 生成统计信息
        df = pd.DataFrame(students)

        # 年龄分布统计
        age_dist = {
            '3-4岁': len(df[(df['age_month'] >= 36) & (df['age_month'] < 48)]),
            '4-5岁': len(df[(df['age_month'] >= 48) & (df['age_month'] < 60)]),
            '5-6岁': len(df[(df['age_month'] >= 60) & (df['age_month'] <= 72)])
        }

        # DQ等级分布
        dq_dist = df['dq_level'].value_counts().to_dict()

        stats = {
            'total_students': len(students),
            'classes': class_names,
            'gender_distribution': {
                'male': len(df[df['gender'] == 'male']),
                'female': len(df[df['gender'] == 'female'])
            },
            'age_distribution': age_dist,
            'height_stats': {
                'mean': round(df['height'].mean(), 1),
                'min': round(df['height'].min(), 1),
                'max': round(df['height'].max(), 1)
            },
            'weight_stats': {
                'mean': round(df['weight'].mean(), 1),
                'min': round(df['weight'].min(), 1),
                'max': round(df['weight'].max(), 1)
            },
            'bmi_status_distribution': df['bmi_status'].value_counts().to_dict(),
            'dq_level_distribution': dq_dist,
            'mean_dq': round(df['dq_total'].mean(), 1)
        }

        print()
        print("=" * 80)
        print("📊 生成数据统计")
        print("=" * 80)
        print(f"总人数: {stats['total_students']}")
        print(f"性别分布: 男{stats['gender_distribution']['male']}名, "
              f"女{stats['gender_distribution']['female']}名")
        print(f"年龄分布: {age_dist}")
        print(f"身高范围: {stats['height_stats']['min']}-{stats['height_stats']['max']}cm, "
              f"平均{stats['height_stats']['mean']}cm")
        print(f"体重范围: {stats['weight_stats']['min']}-{stats['weight_stats']['max']}kg, "
              f"平均{stats['weight_stats']['mean']}kg")
        print(f"BMI状况: {stats['bmi_status_distribution']}")
        print(f"DQ等级分布: {dq_dist}")
        print(f"平均发育商: {stats['mean_dq']}")

        # 构建输出数据
        output = {
            'meta': {
                'source': '基于政策标准的智能数据生成器',
                'policy_basis': [
                    '《3-6岁儿童学习与发展指南》（教育部2012年）',
                    '《0岁～6岁儿童发育行为评估量表》（WS/T 580-2017）'
                ],
                'generation_method': '基于国家政策标准的科学数据分布',
                'generated_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_students': stats['total_students'],
                'statistics': stats
            },
            'students': students
        }

        return output

    def save_to_file(self, data: Dict, output_path: str):
        """保存生成的数据到文件"""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        file_size = output_file.stat().st_size / 1024
        print(f"\n💾 数据已保存")
        print(f"   文件: {output_path}")
        print(f"   大小: {file_size:.1f} KB")
        print("=" * 80)


def main():
    """
    主函数 - 演示基于政策标准的数据生成器
    """
    # 创建数据生成器
    generator = PolicyBasedDataGenerator()

    # 生成200条模拟数据
    generated_data = generator.generate_batch(
        count=200,
        class_names=['小1班', '小2班', '中1班', '中2班', '大1班', '大2班']
    )

    # 保存到文件
    output_path = '/workspace/backend/data/generated/policy_based_mock_data.json'
    generator.save_to_file(generated_data, output_path)

    print("\n✅ 基于政策标准的数据生成器运行成功！")
    print(f"   ⭐ 完全基于国家政策标准")
    print(f"   ⭐ 不依赖单一幼儿园数据")
    print(f"   ⭐ 具有良好的泛化性和科学性")
    print(f"   生成了{generated_data['meta']['total_students']}条高质量模拟数据")


if __name__ == '__main__':
    main()