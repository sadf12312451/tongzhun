"""
文档处理器
负责处理各种格式的文档（PDF、TXT等）
"""

import os
from pathlib import Path
from typing import List, Dict, Optional
from PyPDF2 import PdfReader


class DocumentProcessor:
    """文档处理器基类"""

    def process(self, file_path: str, metadata: Dict = None) -> List[Dict]:
        """处理文档的通用接口"""
        raise NotImplementedError


class PDFProcessor(DocumentProcessor):
    """PDF文档处理器"""

    def process(self, file_path: str, metadata: Dict = None) -> List[Dict]:
        """
        处理PDF文档

        Args:
            file_path: PDF文件路径
            metadata: 文档元数据

        Returns:
            文档内容列表
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        documents = []

        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)

            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    doc = {
                        'content': text,
                        'metadata': {
                            'source': file_path,
                            'page': i + 1,
                            'total_pages': total_pages,
                            **(metadata or {})
                        }
                    }
                    documents.append(doc)

            print(f"✅ 成功处理PDF: {os.path.basename(file_path)} ({total_pages}页)")
            return documents

        except Exception as e:
            print(f"❌ 处理PDF失败: {e}")
            return []


class TextProcessor(DocumentProcessor):
    """文本文档处理器"""

    def process(self, file_path: str, metadata: Dict = None) -> List[Dict]:
        """
        处理文本文档

        Args:
            file_path: 文本文件路径
            metadata: 文档元数据

        Returns:
            文档内容列表
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            doc = {
                'content': content,
                'metadata': {
                    'source': file_path,
                    **(metadata or {})
                }
            }

            print(f"✅ 成功处理文本: {os.path.basename(file_path)}")
            return [doc]

        except Exception as e:
            print(f"❌ 处理文本失败: {e}")
            return []


class DocumentProcessorFactory:
    """文档处理器工厂"""

    _processors = {
        '.pdf': PDFProcessor,
        '.txt': TextProcessor,
        '.md': TextProcessor,
    }

    @classmethod
    def get_processor(cls, file_path: str) -> DocumentProcessor:
        """根据文件扩展名获取处理器"""
        ext = Path(file_path).suffix.lower()
        processor_class = cls._processors.get(ext)

        if not processor_class:
            raise ValueError(f"不支持的文件格式: {ext}")

        return processor_class()

    @classmethod
    def process_document(cls, file_path: str, metadata: Dict = None) -> List[Dict]:
        """处理文档的便捷方法"""
        processor = cls.get_processor(file_path)
        return processor.process(file_path, metadata)