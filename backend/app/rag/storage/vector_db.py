"""
向量数据库操作
封装ChromaDB的操作
"""

import os
from typing import List, Dict, Optional, Any
from langchain_community.vectorstores import Chroma
import chromadb


class VectorDatabase:
    """向量数据库封装类"""

    def __init__(self,
                 collection_name: str = "documents",
                 persist_directory: str = "/workspace/backend/data/chroma_db",
                 embedding_function: Any = None):
        """
        初始化向量数据库

        Args:
            collection_name: 集合名称
            persist_directory: 持久化目录
            embedding_function: 向量化函数
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory

        # 创建持久化目录
        os.makedirs(persist_directory, exist_ok=True)

        # 初始化Chroma
        if embedding_function is None:
            raise ValueError("必须提供embedding_function")

        self.vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embedding_function,
            persist_directory=persist_directory
        )

    def add_documents(self, documents: List[Dict], embeddings: Optional[List] = None):
        """
        添加文档到数据库

        Args:
            documents: 文档列表
            embeddings: 预计算的向量（可选）
        """
        # 转换为Chroma需要的格式
        texts = [doc.get('content', '') for doc in documents]
        metadatas = [doc.get('metadata', {}) for doc in documents]

        if embeddings:
            # 使用预计算的向量
            self.vector_store.add_texts(
                texts=texts,
                metadatas=metadatas,
                embeddings=embeddings
            )
        else:
            # 让Chroma自动计算向量
            self.vector_store.add_texts(
                texts=texts,
                metadatas=metadatas
            )

    def search(self,
              query: str = None,
              query_embedding: Optional[List[float]] = None,
              k: int = 5,
              filter_dict: Optional[Dict] = None) -> List[Dict]:
        """
        搜索相似文档

        Args:
            query: 查询文本
            query_embedding: 查询向量（如果提供则忽略query）
            k: 返回结果数
            filter_dict: 元数据过滤条件

        Returns:
            搜索结果列表
        """
        if query_embedding is not None:
            # 使用预计算的向量搜索
            results = self.vector_store.similarity_search_by_vector_with_relevance_scores(
                embedding=query_embedding,
                k=k,
                filter=filter_dict
            )
        elif query is not None:
            # 使用文本搜索
            results = self.vector_store.similarity_search_with_relevance_scores(
                query=query,
                k=k,
                filter=filter_dict
            )
        else:
            raise ValueError("必须提供query或query_embedding")

        # 格式化结果
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                'content': doc.page_content,
                'metadata': doc.metadata,
                'score': score
            })

        return formatted_results

    def delete_collection(self):
        """删除集合"""
        self.vector_store.delete_collection()

    def get_collection_stats(self) -> Dict:
        """获取集合统计信息"""
        count = self.vector_store._collection.count()
        return {
            'collection_name': self.collection_name,
            'document_count': count,
            'persist_directory': self.persist_directory
        }

    def update_document(self, doc_id: str, document: Dict):
        """更新文档（需要先删除再添加）"""
        # ChromaDB不支持直接更新，需要先删除再添加
        self.delete_document(doc_id)
        self.add_documents([document])

    def delete_document(self, doc_id: str):
        """删除文档"""
        self.vector_store._collection.delete(ids=[doc_id])

    def clear(self):
        """清空数据库"""
        self.vector_store._collection.delete()
        print(f"✅ 已清空集合: {self.collection_name}")