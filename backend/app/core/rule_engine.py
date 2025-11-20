"""
规则引擎 - 基于政策标准的智能评估规则引擎
实现评分计算、政策匹配、异常检测等功能
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from .knowledge_graph import KnowledgeGraph, Domain, DQLevel, PolicyReference


@dataclass
class AssessmentResult:
    """单个测查项目的评估结果"""
    item_id: int
    passed: bool
    score: float
    policy_reference: str


@dataclass
class DomainScore:
    """能区评分结果"""
    domain: str
    domain_id: str
    mental_age: float  # 智龄（月）
    dq: float  # 发育商
    passed_items: List[int]
    failed_items: List[int]
    total_items: int
    policy_basis: str


@dataclass
class OverallAssessment:
    """整体评估结果"""
    child_id: str
    child_name: str
    actual_age: float  # 实际月龄
    test_date: str

    # 五大能区评分
    gross_motor: DomainScore
    fine_motor: DomainScore
    language: DomainScore
    adaptive: DomainScore
    social: DomainScore

    # 总体评分
    total_mental_age: float
    total_dq: float
    dq_level: str
    dq_level_info: Dict

    # 政策依据
    policy_references: List[PolicyReference]

    # 建议和预警
    recommendations: List[str]
    warnings: List[str]


class RuleEngine:
    """规则引擎类"""

    def __init__(self):
        self.kg = KnowledgeGraph()

    def calculate_domain_score(
        self,
        age_month: int,
        domain: str,
        passed_items: List[int],
        all_items: List[int]
    ) -> DomainScore:
        """计算单个能区的评分

        Args:
            age_month: 儿童实际月龄
            domain: 能区名称
            passed_items: 通过的项目ID列表
            all_items: 该能区所有项目ID列表

        Returns:
            DomainScore对象
        """
        # 获取评分规则
        scoring_rule = self.kg.get_scoring_rule(age_month)
        if not scoring_rule:
            raise ValueError(f"未找到月龄 {age_month} 的评分规则")

        # 计算智龄（通过的项目累加分数）
        mental_age = 0.0

        # 获取该能区在该月龄的所有项目
        domain_items = self.kg.get_items_by_age_and_domain(age_month, domain)
        items_count = len(domain_items)

        # 计算每个通过项目的得分
        for item_id in passed_items:
            if item_id in all_items:
                item_index = all_items.index(item_id)
                score = self.kg.calculate_score_for_item(age_month, items_count, item_index)
                mental_age += score

        # 计算发育商 DQ = (智龄 / 实际年龄) × 100
        dq = (mental_age / age_month) * 100 if age_month > 0 else 0

        # 失败的项目
        failed_items = [item_id for item_id in all_items if item_id not in passed_items]

        # 政策依据
        domain_info = self.kg.get_domain_info(domain)
        policy_basis = domain_info.get("policy_basis", "WS/T 580-2017") if domain_info else "WS/T 580-2017"

        return DomainScore(
            domain=domain,
            domain_id=domain_info.get("id", "") if domain_info else "",
            mental_age=mental_age,
            dq=dq,
            passed_items=passed_items,
            failed_items=failed_items,
            total_items=len(all_items),
            policy_basis=policy_basis
        )

    def calculate_overall_assessment(
        self,
        child_id: str,
        child_name: str,
        actual_age: float,
        test_date: str,
        assessment_results: Dict[str, Dict]
    ) -> OverallAssessment:
        """计算整体评估结果

        Args:
            child_id: 儿童ID
            child_name: 儿童姓名
            actual_age: 实际月龄
            test_date: 测试日期
            assessment_results: 各能区的评估结果
                格式: {
                    "大运动": {"passed": [1, 2], "all": [1, 2]},
                    ...
                }

        Returns:
            OverallAssessment对象
        """
        age_month = int(actual_age)

        # 计算五大能区评分
        domain_scores = {}
        for domain_name in ["大运动", "精细动作", "语言", "适应能力", "社会行为"]:
            if domain_name in assessment_results:
                result = assessment_results[domain_name]
                domain_score = self.calculate_domain_score(
                    age_month,
                    domain_name,
                    result.get("passed", []),
                    result.get("all", [])
                )
                domain_scores[domain_name] = domain_score

        # 计算总智龄（五个能区智龄之和 / 5）
        total_mental_age = sum(score.mental_age for score in domain_scores.values()) / 5.0

        # 计算总发育商
        total_dq = (total_mental_age / actual_age) * 100 if actual_age > 0 else 0

        # 获取DQ等级信息
        dq_level_info = self.kg.get_dq_level(total_dq)
        dq_level = dq_level_info["level"]

        # 生成政策依据列表
        policy_references = [
            self.kg.get_policy_reference_for_dq(total_dq)
        ]

        # 为每个能区添加政策依据
        for domain_name, domain_score in domain_scores.items():
            policy_references.append(
                PolicyReference(
                    standard="WS/T 580-2017",
                    section=f"第2.1节 能区定义 - {domain_name}",
                    content=f"{domain_name}能区智龄: {domain_score.mental_age:.1f}月, DQ: {domain_score.dq:.1f}",
                    source_document="《0岁～6岁儿童发育行为评估量表》"
                )
            )

        # 生成建议和预警
        recommendations, warnings = self._generate_recommendations_and_warnings(
            total_dq,
            dq_level_info,
            domain_scores,
            age_month
        )

        return OverallAssessment(
            child_id=child_id,
            child_name=child_name,
            actual_age=actual_age,
            test_date=test_date,
            gross_motor=domain_scores.get("大运动"),
            fine_motor=domain_scores.get("精细动作"),
            language=domain_scores.get("语言"),
            adaptive=domain_scores.get("适应能力"),
            social=domain_scores.get("社会行为"),
            total_mental_age=total_mental_age,
            total_dq=total_dq,
            dq_level=dq_level,
            dq_level_info=dq_level_info,
            policy_references=policy_references,
            recommendations=recommendations,
            warnings=warnings
        )

    def _generate_recommendations_and_warnings(
        self,
        total_dq: float,
        dq_level_info: Dict,
        domain_scores: Dict[str, DomainScore],
        age_month: int
    ) -> Tuple[List[str], List[str]]:
        """生成个性化建议和预警信息

        Args:
            total_dq: 总发育商
            dq_level_info: DQ等级信息
            domain_scores: 各能区评分
            age_month: 儿童月龄

        Returns:
            (recommendations, warnings) 建议列表和预警列表
        """
        recommendations = []
        warnings = []

        # 基于DQ等级的建议
        recommendations.append(dq_level_info.get("recommendation", ""))

        # 检查各能区发展不平衡
        dq_values = [score.dq for score in domain_scores.values()]
        if len(dq_values) > 0:
            max_dq = max(dq_values)
            min_dq = min(dq_values)

            # 如果能区间DQ差异超过20，提示发展不均衡
            if max_dq - min_dq > 20:
                warnings.append(f"⚠️ 各能区发展不均衡：最高DQ {max_dq:.1f}，最低DQ {min_dq:.1f}，差异 {max_dq - min_dq:.1f}")

                # 找出最弱的能区
                weak_domains = [
                    name for name, score in domain_scores.items()
                    if score.dq < 80
                ]
                if weak_domains:
                    recommendations.append(
                        f"建议重点关注以下能区的发展：{', '.join(weak_domains)}"
                    )

        # 基于DQ等级的预警
        if total_dq < 70:
            warnings.append("🚨 严重预警：儿童发育行为水平显著低于同龄标准，建议立即就医进行专业评估")
        elif 70 <= total_dq < 80:
            warnings.append("⚠️ 中度预警：儿童发育行为水平略低于同龄标准，建议进行针对性干预并定期复查")

        # 检查失败项目中是否有需要特别关注的项目（标记*的）
        attention_items = self.kg.get_attention_items()
        attention_item_ids = {item.item_id for item in attention_items}

        failed_attention_items = []
        for domain_name, domain_score in domain_scores.items():
            for item_id in domain_score.failed_items:
                if item_id in attention_item_ids:
                    item = next((i for i in attention_items if i.item_id == item_id), None)
                    if item:
                        failed_attention_items.append(f"{item.domain}: {item.description}")

        if failed_attention_items:
            warnings.append(
                f"⚠️ 以下需要特别关注的测查项目未通过：\n" +
                "\n".join([f"  • {item}" for item in failed_attention_items])
            )

        return recommendations, warnings

    def match_policy_for_score(
        self,
        domain: str,
        dq: float,
        age_month: int
    ) -> List[str]:
        """为特定能区的评分匹配政策条款

        Args:
            domain: 能区名称
            dq: 该能区的发育商
            age_month: 儿童月龄

        Returns:
            匹配的政策条款列表
        """
        policies = []

        # 获取该能区的基本政策定义
        domain_info = self.kg.get_domain_info(domain)
        if domain_info:
            policies.append(
                f"【能区定义】{domain}：{domain_info['description']} "
                f"(依据：{domain_info['policy_basis']})"
            )

        # 根据DQ等级获取政策依据
        dq_level_info = self.kg.get_dq_level(dq)
        policies.append(
            f"【评定等级】{dq_level_info['level']}（DQ={dq:.1f}）：{dq_level_info['interpretation']} "
            f"(依据：{dq_level_info['policy_basis']})"
        )

        # 获取该月龄该能区的测查项目作为政策依据
        items = self.kg.get_items_by_age_and_domain(age_month, domain)
        if items:
            policies.append(
                f"【测查标准】{age_month}月龄{domain}能区包含{len(items)}个测查项目，"
                f"详见 {items[0].policy_reference}"
            )

        return policies

    def export_assessment_report(self, assessment: OverallAssessment) -> Dict:
        """导出完整的评估报告（包含政策依据标注）

        Args:
            assessment: 整体评估结果

        Returns:
            包含所有信息和政策依据的报告字典
        """
        report = {
            "basic_info": {
                "child_id": assessment.child_id,
                "child_name": assessment.child_name,
                "actual_age": assessment.actual_age,
                "test_date": assessment.test_date
            },
            "overall_score": {
                "total_mental_age": round(assessment.total_mental_age, 1),
                "total_dq": round(assessment.total_dq, 1),
                "dq_level": assessment.dq_level,
                "interpretation": assessment.dq_level_info.get("interpretation", ""),
                "color": assessment.dq_level_info.get("color", ""),
                "policy_basis": assessment.dq_level_info.get("policy_basis", "")
            },
            "domain_scores": {},
            "policy_references": [],
            "recommendations": assessment.recommendations,
            "warnings": assessment.warnings
        }

        # 添加各能区评分
        domain_names = ["大运动", "精细动作", "语言", "适应能力", "社会行为"]
        domain_attrs = ["gross_motor", "fine_motor", "language", "adaptive", "social"]

        for domain_name, attr_name in zip(domain_names, domain_attrs):
            domain_score = getattr(assessment, attr_name)
            if domain_score:
                # 获取该能区的政策匹配
                policies = self.match_policy_for_score(
                    domain_name,
                    domain_score.dq,
                    int(assessment.actual_age)
                )

                report["domain_scores"][domain_name] = {
                    "mental_age": round(domain_score.mental_age, 1),
                    "dq": round(domain_score.dq, 1),
                    "passed_count": len(domain_score.passed_items),
                    "total_count": domain_score.total_items,
                    "pass_rate": round(len(domain_score.passed_items) / domain_score.total_items * 100, 1) if domain_score.total_items > 0 else 0,
                    "policy_basis": domain_score.policy_basis,
                    "policy_matches": policies
                }

        # 添加政策依据
        for ref in assessment.policy_references:
            report["policy_references"].append({
                "standard": ref.standard,
                "section": ref.section,
                "content": ref.content,
                "source": ref.source_document
            })

        return report


# 单例模式
_rule_engine_instance = None

def get_rule_engine() -> RuleEngine:
    """获取规则引擎单例"""
    global _rule_engine_instance
    if _rule_engine_instance is None:
        _rule_engine_instance = RuleEngine()
    return _rule_engine_instance


if __name__ == "__main__":
    # 测试代码
    engine = RuleEngine()
    print("规则引擎初始化成功！")

    # 模拟评估数据
    test_assessment_results = {
        "大运动": {"passed": [1, 2], "all": [1, 2]},
        "精细动作": {"passed": [3, 4], "all": [3, 4]},
        "语言": {"passed": [7], "all": [7, 8]},
        "适应能力": {"passed": [5, 6], "all": [5, 6]},
        "社会行为": {"passed": [9, 10], "all": [9, 10]}
    }

    # 计算评估结果
    assessment = engine.calculate_overall_assessment(
        child_id="TEST001",
        child_name="测试儿童",
        actual_age=1.0,
        test_date="2025-11-06",
        assessment_results=test_assessment_results
    )

    print(f"\n评估结果:")
    print(f"总智龄: {assessment.total_mental_age:.1f}月")
    print(f"总发育商: {assessment.total_dq:.1f}")
    print(f"发育商等级: {assessment.dq_level}")
    print(f"\n建议:")
    for rec in assessment.recommendations:
        print(f"  • {rec}")
    if assessment.warnings:
        print(f"\n预警:")
        for warn in assessment.warnings:
            print(f"  {warn}")

    # 导出报告
    report = engine.export_assessment_report(assessment)
    print(f"\n生成报告成功，包含 {len(report['policy_references'])} 条政策依据")
