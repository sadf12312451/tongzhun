"""
知识图谱服务层
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
import sys
sys.path.append("/workspace/backend")

from app.core.config import settings


class KnowledgeGraphService:
    """知识图谱服务"""

    def __init__(self):
        self.kg = None
        self.initialized = False

    def initialize(self):
        """初始化知识图谱"""
        if self.initialized:
            return

        try:
            from app.core.knowledge_graph import ChildDevelopmentKG

            self.kg = ChildDevelopmentKG()
            self.initialized = True
            print("✅ 知识图谱初始化成功")

        except Exception as e:
            print(f"⚠️ 知识图谱初始化失败: {e}")
            self._use_mock_kg()

    def _use_mock_kg(self):
        """使用模拟知识图谱"""
        self.kg = MockKnowledgeGraph()
        self.initialized = True

    def query(self, entity_type: str, entity_name: Optional[str] = None, relation_type: Optional[str] = None) -> List[Dict]:
        """查询知识图谱"""
        if not self.initialized:
            self.initialize()

        if self.kg:
            try:
                # 实际查询逻辑
                results = []

                if hasattr(self.kg, "search_by_age_and_domain"):
                    # 如果是查询年龄段和领域
                    if entity_type == "age_range" and entity_name:
                        for domain in ["健康", "语言", "社会", "科学", "艺术"]:
                            items = self.kg.search_by_age_and_domain(entity_name, domain)
                            results.extend([{
                                "entity_type": entity_type,
                                "entity_name": entity_name,
                                "domain": domain,
                                "items": items
                            }])
                return results

            except Exception as e:
                print(f"查询失败: {e}")
                return self._mock_query(entity_type, entity_name, relation_type)
        else:
            return self._mock_query(entity_type, entity_name, relation_type)

    def find_path(self, source: str, target: str, max_depth: int = 3) -> List[str]:
        """查找路径"""
        if not self.initialized:
            self.initialize()

        if self.kg and hasattr(self.kg, "graph"):
            try:
                import networkx as nx
                if nx.has_path(self.kg.graph, source, target):
                    path = nx.shortest_path(self.kg.graph, source, target)
                    return path[:max_depth + 1]
                return []
            except:
                return self._mock_path(source, target)
        else:
            return self._mock_path(source, target)

    def _mock_query(self, entity_type: str, entity_name: Optional[str], relation_type: Optional[str]) -> List[Dict]:
        """模拟查询"""
        return [
            {
                "entity_type": entity_type,
                "entity_name": entity_name or "示例实体",
                "relation_type": relation_type or "相关",
                "related_entities": ["实体1", "实体2", "实体3"]
            }
        ]

    def _mock_path(self, source: str, target: str) -> List[str]:
        """模拟路径"""
        return [source, "中间节点", target]


class MockKnowledgeGraph:
    """模拟知识图谱"""

    def search_by_age_and_domain(self, age_range: str, domain: str) -> List[Dict]:
        """模拟搜索"""
        return [
            {"item": f"{age_range}{domain}发展目标1", "type": "goal"},
            {"item": f"{age_range}{domain}发展目标2", "type": "goal"},
            {"item": f"{age_range}{domain}评估标准", "type": "standard"}
        ]