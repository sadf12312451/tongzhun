"""
文档注册表
管理所有已处理的文档元数据
"""

import os
import json
import hashlib
from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict


class DocumentStatus(Enum):
    """文档状态"""
    PENDING = "pending"      # 待处理
    PROCESSING = "processing" # 处理中
    INDEXED = "indexed"      # 已索引
    FAILED = "failed"        # 处理失败
    DELETED = "deleted"      # 已删除


@dataclass
class DocumentRecord:
    """文档记录"""
    id: str
    name: str
    path: str
    type: str
    size: int
    status: DocumentStatus
    chunks: int = 0
    dimension: int = 0
    model_used: str = ""
    processed_date: str = ""
    metadata: Dict = None

    def to_dict(self) -> Dict:
        """转换为字典"""
        data = asdict(self)
        data['status'] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'DocumentRecord':
        """从字典创建"""
        data['status'] = DocumentStatus(data['status'])
        return cls(**data)


class DocumentRegistry:
    """文档注册表"""

    def __init__(self, registry_path: str = "/workspace/backend/data/document_registry.json"):
        """
        初始化注册表

        Args:
            registry_path: 注册表文件路径
        """
        self.registry_path = registry_path
        self.documents: Dict[str, DocumentRecord] = {}

        # 确保目录存在
        os.makedirs(os.path.dirname(registry_path), exist_ok=True)

        # 加载已有注册表
        self._load()

    def _load(self):
        """从文件加载注册表"""
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for doc_id, doc_data in data.items():
                        self.documents[doc_id] = DocumentRecord.from_dict(doc_data)
                print(f"✅ 加载了 {len(self.documents)} 个文档记录")
            except Exception as e:
                print(f"⚠️ 加载注册表失败: {e}")
                self.documents = {}

    def _save(self):
        """保存注册表到文件"""
        try:
            data = {}
            for doc_id, doc in self.documents.items():
                data[doc_id] = doc.to_dict()

            with open(self.registry_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ 保存注册表失败: {e}")

    def register(self, file_path: str, metadata: Dict = None) -> str:
        """
        注册新文档

        Args:
            file_path: 文件路径
            metadata: 元数据

        Returns:
            文档ID
        """
        # 生成文档ID
        doc_id = self._generate_doc_id(file_path)

        # 检查是否已存在
        if doc_id in self.documents:
            print(f"⚠️ 文档已注册: {doc_id}")
            return doc_id

        # 获取文件信息
        file_stat = os.stat(file_path)
        file_type = os.path.splitext(file_path)[1]

        # 创建文档记录
        record = DocumentRecord(
            id=doc_id,
            name=os.path.basename(file_path),
            path=file_path,
            type=file_type,
            size=file_stat.st_size,
            status=DocumentStatus.PENDING,
            metadata=metadata or {}
        )

        # 注册文档
        self.documents[doc_id] = record
        self._save()

        print(f"✅ 注册文档: {record.name} (ID: {doc_id})")
        return doc_id

    def update_status(self, doc_id: str, status: DocumentStatus, **kwargs):
        """
        更新文档状态

        Args:
            doc_id: 文档ID
            status: 新状态
            **kwargs: 其他要更新的字段
        """
        if doc_id not in self.documents:
            print(f"⚠️ 文档不存在: {doc_id}")
            return

        record = self.documents[doc_id]
        record.status = status

        # 更新其他字段
        for key, value in kwargs.items():
            if hasattr(record, key):
                setattr(record, key, value)

        # 更新处理时间
        if status == DocumentStatus.INDEXED:
            record.processed_date = datetime.now().isoformat()

        self._save()

    def get_document(self, doc_id: str) -> Optional[DocumentRecord]:
        """获取文档记录"""
        return self.documents.get(doc_id)

    def list_documents(self,
                      status: Optional[DocumentStatus] = None,
                      type: Optional[str] = None) -> List[DocumentRecord]:
        """
        列出文档

        Args:
            status: 筛选状态
            type: 筛选类型

        Returns:
            文档列表
        """
        results = []
        for doc in self.documents.values():
            if status and doc.status != status:
                continue
            if type and doc.type != type:
                continue
            results.append(doc)

        return results

    def delete(self, doc_id: str):
        """删除文档记录"""
        if doc_id in self.documents:
            self.documents[doc_id].status = DocumentStatus.DELETED
            self._save()
            print(f"✅ 删除文档记录: {doc_id}")

    def _generate_doc_id(self, file_path: str) -> str:
        """生成文档ID"""
        # 使用文件路径和大小生成唯一ID
        content = f"{file_path}_{os.path.getsize(file_path)}"
        return hashlib.md5(content.encode()).hexdigest()[:12].upper()

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = {
            'total': len(self.documents),
            'indexed': 0,
            'pending': 0,
            'failed': 0,
            'deleted': 0
        }

        for doc in self.documents.values():
            if doc.status == DocumentStatus.INDEXED:
                stats['indexed'] += 1
            elif doc.status == DocumentStatus.PENDING:
                stats['pending'] += 1
            elif doc.status == DocumentStatus.FAILED:
                stats['failed'] += 1
            elif doc.status == DocumentStatus.DELETED:
                stats['deleted'] += 1

        return stats