"""
政策知识图谱 - 核心模块
基于《0岁～6岁儿童发育行为评估量表》(WS/T 580-2017)构建的知识图谱
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class Domain(str, Enum):
    """五大能区枚举"""
    GROSS_MOTOR = "大运动"
    FINE_MOTOR = "精细动作"
    LANGUAGE = "语言"
    ADAPTIVE = "适应能力"
    SOCIAL = "社会行为"


class DQLevel(str, Enum):
    """发育商等级枚举"""
    EXCELLENT = "优秀"
    GOOD = "良好"
    AVERAGE = "中等"
    BORDERLINE = "临界偏低"
    DELAYED = "智力发育障碍"


@dataclass
class AssessmentItem:
    """测查项目数据类"""
    item_id: int
    age_month: int
    domain: str
    domain_id: str
    description: str
    operation_method: str
    pass_criteria: str
    is_reportable: bool
    requires_attention: bool
    policy_reference: str


@dataclass
class PolicyReference:
    """政策依据数据类"""
    standard: str
    section: str
    content: str
    source_document: str


class KnowledgeGraph:
    """政策知识图谱类"""

    def __init__(self, data_dir: str = "data/knowledge_graph", auto_load: bool = True):
        self.data_dir = Path(data_dir)
        self.schema = {}
        self.assessment_items = []
        self.dq_levels = []
        self.domains = []
        self.scoring_rules = []

        # 默认自动加载数据
        if auto_load:
            self.load_from_files()

    def load_from_files(self):
        """从文件加载知识图谱数据"""
        self.schema = self._load_schema()
        self.assessment_items = self._load_assessment_items()
        self.dq_levels = self.schema.get("dq_levels", [])
        self.domains = self.schema.get("domains", [])
        self.scoring_rules = self.schema.get("scoring_rules", [])

    def _load_schema(self) -> Dict:
        """加载知识图谱schema"""
        schema_path = self.data_dir / "schema.json"
        with open(schema_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _load_assessment_items(self) -> List[AssessmentItem]:
        """加载测查项目数据"""
        # 优先加载完整数据，如果不存在则加载示例数据
        items_path = self.data_dir / "assessment_items.json"
        if not items_path.exists():
            items_path = self.data_dir / "assessment_items_sample.json"

        with open(items_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            items = data.get("assessment_items", [])
            return [AssessmentItem(**item) for item in items]

    def get_items_by_age(self, age_month: int) -> List[AssessmentItem]:
        """根据月龄获取测查项目"""
        return [item for item in self.assessment_items if item.age_month == age_month]

    def get_items_by_domain(self, domain: str) -> List[AssessmentItem]:
        """根据能区获取测查项目"""
        return [item for item in self.assessment_items if item.domain == domain]

    def get_items_by_age_and_domain(self, age_month: int, domain: str) -> List[AssessmentItem]:
        """根据月龄和能区获取测查项目"""
        return [
            item for item in self.assessment_items
            if item.age_month == age_month and item.domain == domain
        ]

    def get_scoring_rule(self, age_month: int) -> Optional[Dict]:
        """根据月龄获取评分规则"""
        for rule in self.scoring_rules:
            age_range = rule["age_range"]
            if "1-12" in age_range and 1 <= age_month <= 12:
                return rule
            elif "15-36" in age_range and 15 <= age_month <= 36:
                return rule
            elif "42-84" in age_range and 42 <= age_month <= 84:
                return rule
        return None

    def calculate_score_for_item(self, age_month: int, items_count: int, item_index: int) -> float:
        """计算单个测查项目的分值

        Args:
            age_month: 儿童月龄
            items_count: 该月龄该能区的项目总数
            item_index: 项目在该能区的索引（0或1）

        Returns:
            该项目的分值
        """
        rule = self.get_scoring_rule(age_month)
        if not rule:
            return 0.0

        score_per_domain = rule["score_per_domain"]

        # 如果只有一个项目，该项目得分等于能区总分
        if items_count == 1:
            return score_per_domain
        # 如果有两个项目，每个项目得分等于能区总分的一半
        elif items_count == 2:
            return score_per_domain / 2.0

        return 0.0

    def get_dq_level(self, dq_score: float) -> Dict:
        """根据发育商分数获取等级信息

        Args:
            dq_score: 发育商分数

        Returns:
            包含等级信息和政策依据的字典
        """
        for level in self.dq_levels:
            min_dq = level.get("min_dq")
            max_dq = level.get("max_dq")

            # 处理开区间
            if min_dq is None and max_dq is not None:
                if dq_score <= max_dq:
                    return level
            elif min_dq is not None and max_dq is None:
                if dq_score >= min_dq:
                    return level
            elif min_dq is not None and max_dq is not None:
                if min_dq <= dq_score <= max_dq:
                    return level

        # 默认返回中等
        return self.dq_levels[2]

    def get_domain_info(self, domain: str) -> Optional[Dict]:
        """获取能区的详细信息"""
        for d in self.domains:
            if d["name"] == domain:
                return d
        return None

    def get_policy_reference_for_dq(self, dq_score: float) -> PolicyReference:
        """获取发育商等级对应的政策依据"""
        level_info = self.get_dq_level(dq_score)

        return PolicyReference(
            standard="WS/T 580-2017",
            section="第5节 发育商参考范围",
            content=f"{level_info['level']}：DQ {level_info.get('min_dq', '﹤')} - {level_info.get('max_dq', '﹥')}",
            source_document="《0岁～6岁儿童发育行为评估量表》"
        )

    def get_attention_items(self) -> List[AssessmentItem]:
        """获取所有需要特别关注的测查项目（标注*的项目）"""
        return [item for item in self.assessment_items if item.requires_attention]

    def get_reportable_items(self) -> List[AssessmentItem]:
        """获取所有可通过询问家长完成的测查项目（标注R的项目）"""
        return [item for item in self.assessment_items if item.is_reportable]

    def get_assessment_standards(self, age_month: int) -> List[Dict]:
        """获取指定月龄的评估标准

        Args:
            age_month: 月龄

        Returns:
            评估标准列表，包含各能区的测查项目
        """
        items = self.get_items_by_age(age_month)

        # 按能区分组
        standards = []
        for item in items:
            standards.append({
                "domain": item.domain,
                "description": item.description,
                "pass_criteria": item.pass_criteria,
                "operation_method": item.operation_method,
                "requires_attention": item.requires_attention
            })

        return standards

    def build_graph_structure(self) -> Dict:
        """构建完整的图结构，用于可视化

        Returns:
            包含nodes和edges的图结构
        """
        nodes = []
        edges = []

        # 添加年龄段节点（按年分组，而不是每个月）
        age_groups = {
            (0, 12): "0-1岁",
            (12, 24): "1-2岁",
            (24, 36): "2-3岁",
            (36, 48): "3-4岁",
            (48, 60): "4-5岁",
            (60, 72): "5-6岁",
            (72, 84): "6-7岁"
        }

        age_nodes_added = set()
        for (min_age, max_age), label in age_groups.items():
            # 检查这个年龄段是否有测查项目
            has_items = any(min_age <= item.age_month < max_age for item in self.assessment_items)
            if has_items:
                node_id = f"age_{min_age}_{max_age}"
                nodes.append({
                    "id": node_id,
                    "type": "age_group",
                    "label": label,
                    "age_range": (min_age, max_age)
                })
                age_nodes_added.add(node_id)

        # 添加能区节点
        for domain in self.domains:
            nodes.append({
                "id": domain["id"],
                "type": "domain",
                "label": domain["name"],
                "description": domain["description"]
            })

        # 添加测查项目节点和关系（只添加部分代表性的项目）
        sample_items = []
        # 每个领域选几个代表性项目
        for domain in self.domains:
            domain_items = [item for item in self.assessment_items if item.domain == domain["name"]]
            # 选择不同年龄段的代表性项目
            sample_items.extend(domain_items[::len(domain_items)//5 + 1][:5])  # 每个领域最多5个

        for item in sample_items:
            item_node = {
                "id": f"item_{item.item_id}",
                "type": "assessment_item",
                "label": item.description[:20] + "..." if len(item.description) > 20 else item.description,
                "item_id": item.item_id,
                "domain": item.domain
            }
            nodes.append(item_node)

            # 找到对应的年龄组
            for (min_age, max_age), _ in age_groups.items():
                if min_age <= item.age_month < max_age:
                    age_node_id = f"age_{min_age}_{max_age}"
                    if age_node_id in age_nodes_added:
                        # 年龄段 → 测查项目
                        edges.append({
                            "source": age_node_id,
                            "target": f"item_{item.item_id}",
                            "type": "applicable_to",
                            "label": "适用于"
                        })
                    break

            # 测查项目 → 能区
            domain_id = next((d["id"] for d in self.domains if d["name"] == item.domain), None)
            if domain_id:
                edges.append({
                    "source": f"item_{item.item_id}",
                    "target": domain_id,
                    "type": "belongs_to",
                    "label": "属于"
                })

        # 添加元数据
        metadata = {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "total_items": len(self.assessment_items),
            "age_range": "0-7岁"
        }

        return {
            "nodes": nodes,
            "edges": edges,
            "metadata": metadata
        }


# 单例模式
_knowledge_graph_instance = None

def get_knowledge_graph() -> KnowledgeGraph:
    """获取知识图谱单例"""
    global _knowledge_graph_instance
    if _knowledge_graph_instance is None:
        _knowledge_graph_instance = KnowledgeGraph()
    return _knowledge_graph_instance


if __name__ == "__main__":
    # 测试代码
    kg = KnowledgeGraph()
    print(f"知识图谱加载成功！")
    print(f"总计 {len(kg.assessment_items)} 个测查项目")
    print(f"需要关注的项目: {len(kg.get_attention_items())} 个")
    print(f"可询问家长的项目: {len(kg.get_reportable_items())} 个")

    # 测试获取1月龄的项目
    items_1m = kg.get_items_by_age(1)
    print(f"\n1月龄测查项目: {len(items_1m)} 个")
    for item in items_1m:
        print(f"  - [{item.domain}] {item.description}")

    # 测试DQ等级判定
    test_scores = [140, 120, 95, 75, 65]
    print("\n发育商等级判定测试:")
    for score in test_scores:
        level = kg.get_dq_level(score)
        print(f"  DQ={score} → {level['level']} ({level['interpretation']})")
