"""
文本分割器
将长文本分割成适合向量化的块
"""

from typing import List, Dict, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter


class TextSplitter:
    """文本分割器基类"""

    def split(self, text: str, metadata: Dict = None) -> List[Dict]:
        """分割文本"""
        raise NotImplementedError


class ChineseTextSplitter(TextSplitter):
    """中文文本分割器"""

    def __init__(self,
                 chunk_size: int = 800,
                 chunk_overlap: int = 200,
                 separators: Optional[List[str]] = None):
        """
        初始化中文文本分割器

        Args:
            chunk_size: 分块大小
            chunk_overlap: 重叠大小
            separators: 分隔符列表
        """
        if separators is None:
            # 中文优化的分隔符
            separators = ["。\n\n", "。\n", "。", "；", "\n", " "]

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators,
            length_function=len
        )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        分割文本

        Args:
            text: 输入文本
            metadata: 元数据

        Returns:
            分割后的文档列表
        """
        if not text:
            return []

        # 分割文本
        chunks = self.splitter.split_text(text)

        # 添加元数据
        documents = []
        for i, chunk in enumerate(chunks):
            doc = {
                'content': chunk,
                'metadata': {
                    'chunk_id': i,
                    'total_chunks': len(chunks),
                    'chunk_size': self.chunk_size,
                    'chunk_overlap': self.chunk_overlap,
                    **(metadata or {})
                }
            }
            documents.append(doc)

        return documents


class SmartTextSplitter(ChineseTextSplitter):
    """智能文本分割器（根据向量模型自动调整）"""

    @classmethod
    def from_model_dimension(cls, dimension: int) -> 'SmartTextSplitter':
        """
        根据模型维度创建分割器

        Args:
            dimension: 向量维度

        Returns:
            文本分割器实例
        """
        if dimension >= 768:
            # 高维模型使用更大的块
            chunk_size = 800
            chunk_overlap = 200
        elif dimension >= 512:
            # 中等模型
            chunk_size = 600
            chunk_overlap = 150
        else:
            # 低维模型
            chunk_size = 400
            chunk_overlap = 100

        return cls(chunk_size=chunk_size, chunk_overlap=chunk_overlap)


class DocumentSplitter:
    """文档分割器（处理文档列表）"""

    def __init__(self, text_splitter: Optional[TextSplitter] = None):
        """
        初始化文档分割器

        Args:
            text_splitter: 文本分割器实例
        """
        self.text_splitter = text_splitter or ChineseTextSplitter()

    def split_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        分割文档列表

        Args:
            documents: 文档列表

        Returns:
            分割后的文档列表
        """
        all_chunks = []

        for doc in documents:
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})

            # 分割文档
            chunks = self.text_splitter.split(content, metadata)
            all_chunks.extend(chunks)

        return all_chunks