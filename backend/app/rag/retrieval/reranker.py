"""
重排序功能
对搜索结果进行重新排序以提高相关性
"""

from typing import List, Dict, Optional
import numpy as np


class Reranker:
    """重排序器基类"""

    def rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        重排序

        Args:
            query: 查询文本
            results: 初始搜索结果

        Returns:
            重排序后的结果
        """
        raise NotImplementedError


class ScoreReranker(Reranker):
    """基于分数的重排序器"""

    def rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        基于分数重排序（简单排序）

        Args:
            query: 查询文本
            results: 初始搜索结果

        Returns:
            重排序后的结果
        """
        # 按分数降序排序
        sorted_results = sorted(
            results,
            key=lambda x: x.get('score', 0),
            reverse=True
        )
        return sorted_results


class MetadataReranker(Reranker):
    """基于元数据的重排序器"""

    def __init__(self, priority_fields: Dict[str, Dict] = None):
        """
        初始化

        Args:
            priority_fields: 优先级字段配置
                例如：{'level': {'national': 1, 'provincial': 2}}
        """
        self.priority_fields = priority_fields or {
            'level': {
                'national': 1,
                'provincial': 2,
                'municipal': 3,
                'district': 4
            },
            'year': 'desc'  # 按年份降序
        }

    def rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        基于元数据重排序

        Args:
            query: 查询文本
            results: 初始搜索结果

        Returns:
            重排序后的结果
        """
        # 计算每个结果的优先级分数
        for result in results:
            priority_score = self._calculate_priority(result.get('metadata', {}))
            result['priority_score'] = priority_score

        # 综合分数和优先级排序
        sorted_results = sorted(
            results,
            key=lambda x: (
                -x.get('priority_score', 0),  # 优先级高的在前
                -x.get('score', 0)  # 相关度高的在前
            )
        )

        return sorted_results

    def _calculate_priority(self, metadata: Dict) -> float:
        """计算优先级分数"""
        score = 0.0

        for field, config in self.priority_fields.items():
            if field in metadata:
                value = metadata[field]

                if isinstance(config, dict):
                    # 映射配置
                    score += config.get(value, 0)
                elif config == 'desc':
                    # 降序（值越大分数越高）
                    try:
                        score += float(value) / 10000
                    except:
                        pass
                elif config == 'asc':
                    # 升序（值越小分数越高）
                    try:
                        score += 1.0 / (float(value) + 1)
                    except:
                        pass

        return score


class CrossEncoderReranker(Reranker):
    """交叉编码器重排序器（更精确但更慢）"""

    def __init__(self, model_name: str = None):
        """
        初始化交叉编码器

        Args:
            model_name: 重排序模型名称
        """
        # 这里只是示例，实际需要加载专门的重排序模型
        self.model_name = model_name or "BAAI/bge-reranker-base"

    def rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        使用交叉编码器重排序

        Args:
            query: 查询文本
            results: 初始搜索结果

        Returns:
            重排序后的结果
        """
        # 这里应该使用专门的重排序模型
        # 暂时使用简单的实现
        return ScoreReranker().rerank(query, results)


class CombinedReranker(Reranker):
    """组合重排序器"""

    def __init__(self, rerankers: List[Reranker] = None):
        """
        初始化组合重排序器

        Args:
            rerankers: 重排序器列表
        """
        if rerankers is None:
            rerankers = [
                ScoreReranker(),
                MetadataReranker()
            ]
        self.rerankers = rerankers

    def rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """
        组合多个重排序器

        Args:
            query: 查询文本
            results: 初始搜索结果

        Returns:
            重排序后的结果
        """
        # 依次应用所有重排序器
        current_results = results
        for reranker in self.rerankers:
            current_results = reranker.rerank(query, current_results)

        return current_results