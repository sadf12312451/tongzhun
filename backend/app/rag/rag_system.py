"""
统一的RAG系统
整合所有模块，提供完整的RAG功能
"""

import os
from typing import List, Dict, Optional
from pathlib import Path

from .vectorizer import EmbeddingService, get_embedding_service
from .document import DocumentProcessorFactory, DocumentSplitter, SmartTextSplitter
from .storage import VectorDatabase, DocumentRegistry, DocumentStatus
from .retrieval import MultiLevelSearcher, CombinedReranker


class UnifiedRAGSystem:
    """
    统一的RAG系统
    整合向量化、文档处理、存储和检索功能
    """

    def __init__(self,
                 model_name: str = "auto",
                 persist_dir: str = "/workspace/backend/data/rag_unified",
                 force_cpu: bool = False,
                 verbose: bool = True):
        """
        初始化RAG系统

        Args:
            model_name: 向量化模型名称
            persist_dir: 数据持久化目录
            force_cpu: 强制使用CPU
            verbose: 是否打印详细信息
        """
        self.persist_dir = persist_dir
        self.verbose = verbose

        # 创建持久化目录
        os.makedirs(persist_dir, exist_ok=True)

        # 初始化各个模块
        self._init_vectorizer(model_name, force_cpu)
        self._init_document_processor()
        self._init_storage()
        self._init_retrieval()

        if self.verbose:
            self._print_system_info()

    def _init_vectorizer(self, model_name: str, force_cpu: bool):
        """初始化向量化服务"""
        device = "cpu" if force_cpu else "auto"
        self.vectorizer = EmbeddingService(model_name=model_name, device=device)
        self.dimension = self.vectorizer.get_dimension()

    def _init_document_processor(self):
        """初始化文档处理器"""
        # 根据向量维度自动选择分割策略
        self.text_splitter = SmartTextSplitter.from_model_dimension(self.dimension)
        self.doc_splitter = DocumentSplitter(self.text_splitter)

    def _init_storage(self):
        """初始化存储模块"""
        # 文档注册表
        registry_path = os.path.join(self.persist_dir, "registry.json")
        self.registry = DocumentRegistry(registry_path)

        # 向量数据库
        vector_db_path = os.path.join(self.persist_dir, "chroma_db")

        # 创建一个兼容的嵌入函数
        class EmbeddingFunction:
            def __init__(self, vectorizer):
                self.vectorizer = vectorizer

            def embed_documents(self, texts):
                return self.vectorizer.vectorize_texts(texts)

            def embed_query(self, text):
                return self.vectorizer.vectorize_text(text).tolist()

        embedding_function = EmbeddingFunction(self.vectorizer)

        self.vector_db = VectorDatabase(
            collection_name=f"docs_{self.dimension}d",
            persist_directory=vector_db_path,
            embedding_function=embedding_function
        )

    def _init_retrieval(self):
        """初始化检索模块"""
        self.searcher = MultiLevelSearcher(self.vector_db, self.vectorizer)
        self.reranker = CombinedReranker()

    def _print_system_info(self):
        """打印系统信息"""
        print("\n" + "=" * 60)
        print("🚀 统一RAG系统 (模块化架构)")
        print("=" * 60)

        # 向量化信息
        model_info = self.vectorizer.get_model_info()
        print(f"\n📊 向量化模块:")
        print(f"  模型: {model_info['name']}")
        print(f"  维度: {model_info['dimension']}")
        print(f"  设备: {model_info['device']}")

        # 文档处理信息
        print(f"\n📄 文档处理模块:")
        print(f"  分块大小: {self.text_splitter.chunk_size}")
        print(f"  重叠大小: {self.text_splitter.chunk_overlap}")

        # 存储信息
        db_stats = self.vector_db.get_collection_stats()
        reg_stats = self.registry.get_statistics()
        print(f"\n💾 存储模块:")
        print(f"  向量数据库: {db_stats['document_count']} 个文档")
        print(f"  注册表: {reg_stats['total']} 条记录")

        print("=" * 60 + "\n")

    # ==================== 文档管理 ====================

    def add_document(self,
                    file_path: str,
                    metadata: Dict = None,
                    skip_if_exists: bool = True) -> bool:
        """
        添加文档到RAG系统

        Args:
            file_path: 文档路径
            metadata: 元数据
            skip_if_exists: 如果已存在是否跳过

        Returns:
            是否成功
        """
        # 注册文档
        doc_id = self.registry.register(file_path, metadata)
        doc_record = self.registry.get_document(doc_id)

        # 检查是否已处理
        if skip_if_exists and doc_record.status == DocumentStatus.INDEXED:
            if self.verbose:
                print(f"⏭️ 文档已索引，跳过: {doc_record.name}")
            return True

        try:
            # 更新状态为处理中
            self.registry.update_status(doc_id, DocumentStatus.PROCESSING)

            # 1. 处理文档
            processor = DocumentProcessorFactory.get_processor(file_path)
            raw_documents = processor.process(file_path, metadata)

            if not raw_documents:
                raise ValueError("文档处理失败，无内容")

            # 2. 分割文档
            chunks = self.doc_splitter.split_documents(raw_documents)

            if self.verbose:
                print(f"📄 处理文档: {os.path.basename(file_path)}")
                print(f"   生成 {len(chunks)} 个文本块")

            # 3. 向量化
            texts = [chunk['content'] for chunk in chunks]
            vectors = self.vectorizer.vectorize_texts(texts)

            # 4. 存储到向量数据库
            self.vector_db.add_documents(chunks, vectors)

            # 更新状态为已索引
            self.registry.update_status(
                doc_id,
                DocumentStatus.INDEXED,
                chunks=len(chunks),
                dimension=self.dimension,
                model_used=self.vectorizer.model_name
            )

            if self.verbose:
                print(f"✅ 成功索引文档: {os.path.basename(file_path)}")

            return True

        except Exception as e:
            # 更新状态为失败
            self.registry.update_status(doc_id, DocumentStatus.FAILED)
            print(f"❌ 处理文档失败: {e}")
            return False

    def add_documents(self, file_paths: List[str], metadata: Dict = None):
        """批量添加文档"""
        success_count = 0
        for file_path in file_paths:
            if self.add_document(file_path, metadata):
                success_count += 1

        if self.verbose:
            print(f"\n📊 批量处理完成: {success_count}/{len(file_paths)} 成功")

    # ==================== 搜索功能 ====================

    def search(self,
              query: str,
              k: int = 5,
              filter_dict: Optional[Dict] = None,
              rerank: bool = True) -> List[Dict]:
        """
        搜索相关文档

        Args:
            query: 查询文本
            k: 返回结果数
            filter_dict: 过滤条件
            rerank: 是否重排序

        Returns:
            搜索结果列表
        """
        # 搜索
        results = self.searcher.search(query, k * 2 if rerank else k, filter_dict)

        # 重排序
        if rerank and results:
            results = self.reranker.rerank(query, results)
            results = results[:k]

        return results

    def search_by_level(self, query: str, k: int = 5) -> List[Dict]:
        """按政策级别搜索"""
        return self.searcher.search(query, k)

    # ==================== 系统管理 ====================

    def get_statistics(self) -> Dict:
        """获取系统统计信息"""
        return {
            'vectorizer': self.vectorizer.get_model_info(),
            'vector_db': self.vector_db.get_collection_stats(),
            'registry': self.registry.get_statistics()
        }

    def clear_database(self):
        """清空数据库"""
        if input("⚠️ 确定要清空所有数据吗？(yes/no): ").lower() == 'yes':
            self.vector_db.clear()
            print("✅ 数据库已清空")

    def list_documents(self, status: Optional[DocumentStatus] = None) -> List:
        """列出文档"""
        return self.registry.list_documents(status)

    # ==================== 默认政策文档 ====================

    def load_default_policies(self):
        """加载默认的政策文档"""
        default_docs = [
            {
                'path': '/workspace/doc/3-6岁指南.pdf',
                'metadata': {
                    'doc_name': '3-6岁儿童学习与发展指南',
                    'level': 'national',
                    'publisher': '教育部',
                    'year': '2012'
                }
            },
            {
                'path': '/workspace/doc/0-6岁儿童发育行为评估表.pdf',
                'metadata': {
                    'doc_name': '0-6岁儿童发育行为评估量表',
                    'level': 'national',
                    'publisher': '卫健委',
                    'year': '2017'
                }
            }
        ]

        for doc in default_docs:
            if os.path.exists(doc['path']):
                self.add_document(doc['path'], doc['metadata'])


# ==================== 便捷函数 ====================

def create_rag_system(model_name: str = "auto", **kwargs) -> UnifiedRAGSystem:
    """创建RAG系统的便捷函数"""
    return UnifiedRAGSystem(model_name=model_name, **kwargs)


def demo():
    """演示RAG系统功能"""
    print("🎯 模块化RAG系统演示\n")

    # 创建系统
    rag = create_rag_system()

    # 加载默认政策
    print("\n📚 加载默认政策文档...")
    rag.load_default_policies()

    # 测试搜索
    print("\n🔍 测试搜索功能:")
    queries = [
        "4岁儿童语言发展标准",
        "社交能力评估方法",
        "健康领域发展目标"
    ]

    for query in queries:
        print(f"\n查询: {query}")
        results = rag.search(query, k=3)

        for i, result in enumerate(results, 1):
            print(f"  结果{i}:")
            print(f"    内容: {result['content'][:100]}...")
            print(f"    分数: {result.get('score', 0):.3f}")

    # 显示统计
    print("\n📊 系统统计:")
    stats = rag.get_statistics()
    print(f"  向量模型: {stats['vectorizer']['name']}")
    print(f"  文档总数: {stats['vector_db']['document_count']}")
    print(f"  注册文档: {stats['registry']['total']}")

    print("\n✅ 演示完成!")


if __name__ == "__main__":
    demo()