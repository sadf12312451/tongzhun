"""
向量化基类
定义向量化服务的接口规范
"""

from abc import ABC, abstractmethod
from typing import List, Optional
import numpy as np


class BaseVectorizer(ABC):
    """向量化服务基类"""

    @abstractmethod
    def vectorize_text(self, text: str) -> np.ndarray:
        """
        向量化单个文本

        Args:
            text: 输入文本

        Returns:
            向量数组
        """
        pass

    @abstractmethod
    def vectorize_texts(self, texts: List[str]) -> List[np.ndarray]:
        """
        批量向量化文本

        Args:
            texts: 文本列表

        Returns:
            向量数组列表
        """
        pass

    @abstractmethod
    def get_dimension(self) -> int:
        """获取向量维度"""
        pass

    @abstractmethod
    def get_model_info(self) -> dict:
        """获取模型信息"""
        pass

    def compute_similarity(self,
                         vector1: np.ndarray,
                         vector2: np.ndarray) -> float:
        """
        计算两个向量的相似度

        Args:
            vector1: 第一个向量
            vector2: 第二个向量

        Returns:
            余弦相似度（0-1）
        """
        # 归一化
        norm1 = vector1 / np.linalg.norm(vector1)
        norm2 = vector2 / np.linalg.norm(vector2)

        # 余弦相似度
        similarity = np.dot(norm1, norm2)
        return float(similarity)

    def find_most_similar(self,
                         query_vector: np.ndarray,
                         document_vectors: List[np.ndarray],
                         k: int = 5) -> List[tuple]:
        """
        找出最相似的文档

        Args:
            query_vector: 查询向量
            document_vectors: 文档向量列表
            k: 返回数量

        Returns:
            [(索引, 相似度), ...]
        """
        similarities = []
        for i, doc_vector in enumerate(document_vectors):
            sim = self.compute_similarity(query_vector, doc_vector)
            similarities.append((i, sim))

        # 按相似度排序
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:k]