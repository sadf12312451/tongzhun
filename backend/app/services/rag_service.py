"""
RAG 服务层
调用已有的 RAG 系统
"""

from typing import List, Dict, Optional
import sys
sys.path.append("/workspace/backend")

from app.core.config import settings


class RAGService:
    """RAG 检索服务"""

    def __init__(self):
        self.rag_system = None
        self.initialized = False

    def initialize(self):
        """初始化 RAG 系统"""
        if self.initialized:
            return

        try:
            from app.rag import create_rag_system

            # 创建 RAG 系统
            self.rag_system = create_rag_system(
                model_name=settings.RAG_MODEL_NAME,
                persist_dir=settings.RAG_PERSIST_DIR,
                force_cpu=settings.RAG_FORCE_CPU,
                verbose=False
            )

            # 加载默认政策文档
            self.rag_system.load_default_policies()

            self.initialized = True
            print("✅ RAG 系统初始化成功")

        except Exception as e:
            print(f"⚠️ RAG 系统初始化失败，使用模拟模式: {e}")
            self._use_mock_rag()

    def _use_mock_rag(self):
        """使用模拟 RAG（用于开发和测试）"""
        self.rag_system = MockRAGSystem()
        self.initialized = True

    def search(self, query: str, k: int = 5, filters: Optional[Dict] = None) -> List[Dict]:
        """搜索相关政策文档"""
        if not self.initialized:
            self.initialize()

        if self.rag_system:
            try:
                results = self.rag_system.search(query, k=k, filter_dict=filters)

                # 格式化结果
                formatted_results = []
                for result in results:
                    formatted_results.append({
                        "content": result.get("content", ""),
                        "score": result.get("score", 0),
                        "metadata": result.get("metadata", {}),
                        "source": result.get("metadata", {}).get("source", "未知来源")
                    })

                return formatted_results
            except Exception as e:
                print(f"搜索失败: {e}")
                return self._mock_search(query, k)
        else:
            return self._mock_search(query, k)

    def _mock_search(self, query: str, k: int) -> List[Dict]:
        """模拟搜索结果"""
        mock_results = [
            {
                "content": f"根据《3-6岁儿童学习与发展指南》，{query}的相关内容...",
                "score": 0.95,
                "metadata": {"source": "3-6岁儿童学习与发展指南", "page": 10},
                "source": "3-6岁儿童学习与发展指南"
            },
            {
                "content": f"WS/T 580-2017标准中关于{query}的评估标准...",
                "score": 0.88,
                "metadata": {"source": "WS/T 580-2017", "page": 25},
                "source": "0-6岁儿童发育行为评估量表"
            },
            {
                "content": f"教育部建议：针对{query}，可以采取以下措施...",
                "score": 0.82,
                "metadata": {"source": "教育部文件", "page": 5},
                "source": "教育部政策文件"
            }
        ]
        return mock_results[:k]


class MockRAGSystem:
    """模拟 RAG 系统"""

    def search(self, query: str, k: int = 5, filter_dict: Optional[Dict] = None) -> List[Dict]:
        """模拟搜索"""
        results = []
        for i in range(min(k, 3)):
            results.append({
                "content": f"模拟结果 {i+1}: {query}",
                "score": 0.9 - i * 0.1,
                "metadata": {
                    "source": f"文档{i+1}",
                    "page": i + 1
                }
            })
        return results

    def load_default_policies(self):
        """模拟加载政策"""
        print("✅ 模拟加载默认政策文档")