"""
搜索功能
实现各种搜索策略
"""

from typing import List, Dict, Optional, Any
from ..storage import VectorDatabase
from ..vectorizer import EmbeddingService


class Searcher:
    """搜索器基类"""

    def __init__(self,
                 vector_db: VectorDatabase,
                 embedding_service: EmbeddingService):
        """
        初始化搜索器

        Args:
            vector_db: 向量数据库
            embedding_service: 向量化服务
        """
        self.vector_db = vector_db
        self.embedding_service = embedding_service

    def search(self,
              query: str,
              k: int = 5,
              filter_dict: Optional[Dict] = None) -> List[Dict]:
        """
        基础搜索

        Args:
            query: 查询文本
            k: 返回结果数
            filter_dict: 过滤条件

        Returns:
            搜索结果列表
        """
        # 向量化查询
        query_embedding = self.embedding_service.vectorize_text(query)

        # 搜索
        results = self.vector_db.search(
            query_embedding=query_embedding.tolist(),
            k=k,
            filter_dict=filter_dict
        )

        return results


class HybridSearcher(Searcher):
    """混合搜索器（结合多种策略）"""

    def search(self,
              query: str,
              k: int = 5,
              filter_dict: Optional[Dict] = None,
              search_type: str = "similarity") -> List[Dict]:
        """
        混合搜索

        Args:
            query: 查询文本
            k: 返回结果数
            filter_dict: 过滤条件
            search_type: 搜索类型（similarity/keyword/hybrid）

        Returns:
            搜索结果列表
        """
        if search_type == "similarity":
            # 语义相似度搜索
            return super().search(query, k, filter_dict)

        elif search_type == "keyword":
            # 关键词搜索（简单实现）
            return self._keyword_search(query, k, filter_dict)

        elif search_type == "hybrid":
            # 混合搜索
            similarity_results = super().search(query, k * 2, filter_dict)
            keyword_results = self._keyword_search(query, k * 2, filter_dict)

            # 合并结果
            return self._merge_results(similarity_results, keyword_results, k)

        else:
            raise ValueError(f"不支持的搜索类型: {search_type}")

    def _keyword_search(self,
                       query: str,
                       k: int,
                       filter_dict: Optional[Dict]) -> List[Dict]:
        """关键词搜索（简单实现）"""
        # 这里只是一个示例，实际应该使用更复杂的关键词匹配
        results = self.vector_db.search(
            query=query,
            k=k,
            filter_dict=filter_dict
        )
        return results

    def _merge_results(self,
                      results1: List[Dict],
                      results2: List[Dict],
                      k: int) -> List[Dict]:
        """合并搜索结果"""
        # 简单的合并策略：按分数排序
        all_results = results1 + results2

        # 去重
        seen = set()
        unique_results = []
        for result in all_results:
            content_hash = hash(result['content'])
            if content_hash not in seen:
                seen.add(content_hash)
                unique_results.append(result)

        # 按分数排序
        unique_results.sort(key=lambda x: x.get('score', 0), reverse=True)

        return unique_results[:k]


class MultiLevelSearcher(Searcher):
    """多级搜索器（支持政策级别优先级）"""

    def search(self,
              query: str,
              k: int = 5,
              levels: Optional[List[str]] = None) -> List[Dict]:
        """
        多级搜索

        Args:
            query: 查询文本
            k: 返回结果数
            levels: 优先级列表（如['national', 'provincial', 'municipal']）

        Returns:
            搜索结果列表
        """
        if not levels:
            # 默认优先级
            levels = ['national', 'provincial', 'municipal']

        all_results = []

        # 按优先级搜索
        for level in levels:
            filter_dict = {'level': level}
            results = super().search(query, k, filter_dict)
            all_results.extend(results)

            # 如果已经有足够的结果，可以提前返回
            if len(all_results) >= k:
                break

        return all_results[:k]