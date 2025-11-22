"""
向量化实现
基于HuggingFace的向量化服务
"""

import warnings
# 抑制 LangChain 弃用警告（非致命，仅提示升级到 langchain-huggingface）
warnings.filterwarnings('ignore', category=DeprecationWarning, message='.*HuggingFaceEmbeddings.*')

import torch
import numpy as np
from typing import List, Dict, Optional

from .base import BaseVectorizer
from .models import ModelLibrary, ModelConfig


class EmbeddingService(BaseVectorizer):
    """
    向量化服务实现类
    使用HuggingFace模型进行文本向量化
    """

    def __init__(self,
                 model_name: str = "auto",
                 device: str = "auto",
                 cache_dir: str = None,
                 batch_size: int = None):
        """
        初始化向量化服务

        Args:
            model_name: 模型名称或"auto"自动选择
            device: 设备类型（"cuda"/"cpu"/"auto"）
            cache_dir: 模型缓存目录
            batch_size: 批处理大小
        """
        self.cache_dir = cache_dir
        self._init_device(device)
        self._init_model(model_name)
        self._init_batch_size(batch_size)
        self._init_embeddings()

    def _init_device(self, device: str):
        """初始化设备"""
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        # 获取设备信息
        self.device_info = {
            "type": self.device,
            "cuda_available": torch.cuda.is_available()
        }

        if self.device == "cuda" and torch.cuda.is_available():
            self.device_info.update({
                "gpu_name": torch.cuda.get_device_name(0),
                "gpu_memory_gb": torch.cuda.get_device_properties(0).total_memory / 1024**3
            })

    def _init_model(self, model_name: str):
        """初始化模型配置"""
        if model_name == "auto":
            model_name = ModelLibrary.get_recommended_model(self.device)

        self.model_config = ModelLibrary.get_model(model_name)
        self.model_name = self.model_config.name
        self.dimension = self.model_config.dimension

    def _init_batch_size(self, batch_size: Optional[int]):
        """初始化批处理大小"""
        if batch_size:
            self.batch_size = batch_size
        elif self.device == "cuda":
            # GPU根据显存自动调整
            memory_gb = self.device_info.get("gpu_memory_gb", 8)
            if memory_gb >= 40:  # A800/A100
                self.batch_size = 128
            elif memory_gb >= 24:  # 3090/4090
                self.batch_size = 64
            elif memory_gb >= 8:
                self.batch_size = 32
            else:
                self.batch_size = 16
        else:
            # CPU默认批处理大小
            self.batch_size = 8

    def _init_embeddings(self):
        """初始化嵌入模型"""
        # 延迟导入，避免不必要的依赖
        from langchain_community.embeddings import HuggingFaceEmbeddings
        import os

        # 明确禁用代理（避免代理连接错误）
        os.environ.pop('HTTP_PROXY', None)
        os.environ.pop('HTTPS_PROXY', None)
        os.environ.pop('http_proxy', None)
        os.environ.pop('https_proxy', None)
        os.environ.pop('ALL_PROXY', None)
        os.environ.pop('all_proxy', None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'

        # 设置环境变量，使用本地缓存优先
        if self.cache_dir:
            os.environ['TRANSFORMERS_CACHE'] = self.cache_dir
            os.environ['HF_HOME'] = self.cache_dir

        # 尝试使用本地缓存，避免连接 HuggingFace
        os.environ['HF_HUB_OFFLINE'] = '1'  # 强制离线模式

        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.model_name,
                cache_folder=self.cache_dir,
                model_kwargs={"device": self.device},
                encode_kwargs={
                    "normalize_embeddings": True,
                    "batch_size": self.batch_size
                }
            )
            print(f"✅ 离线模式成功加载模型: {self.model_name}")
        except Exception as e:
            # 如果离线模式失败，尝试在线下载
            print(f"⚠️ 离线模式失败: {str(e)[:200]}")
            print(f"📥 尝试在线下载模型 {self.model_name}...")

            os.environ['HF_HUB_OFFLINE'] = '0'  # 允许在线下载

            try:
                self.embeddings = HuggingFaceEmbeddings(
                    model_name=self.model_name,
                    cache_folder=self.cache_dir,
                    model_kwargs={"device": self.device},
                    encode_kwargs={
                        "normalize_embeddings": True,
                        "batch_size": self.batch_size
                    }
                )
                print(f"✅ 在线模式成功下载模型: {self.model_name}")
            except Exception as e2:
                # 如果还是失败，抛出详细错误
                error_msg = (
                    f"无法初始化嵌入模型 {self.model_name}。\n"
                    f"离线错误: {str(e)[:100]}\n"
                    f"在线错误: {str(e2)[:100]}\n"
                    f"建议:\n"
                    f"1. 检查模型是否已缓存到 {self.cache_dir}\n"
                    f"2. 检查网络连接\n"
                    f"3. 尝试使用其他模型（如 sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2）"
                )
                print(f"❌ {error_msg}")
                raise Exception(error_msg)

        # 如果维度未知，动态检测
        if self.dimension == 0:
            test_vector = self.vectorize_text("test")
            self.dimension = len(test_vector)
            self.model_config.dimension = self.dimension

    def vectorize_text(self, text: str) -> np.ndarray:
        """向量化单个文本"""
        if not text:
            raise ValueError("输入文本不能为空")

        # 截断超长文本
        if len(text) > self.model_config.max_seq_length * 2:
            text = text[:self.model_config.max_seq_length * 2]

        return np.array(self.embeddings.embed_query(text))

    def vectorize_texts(self, texts: List[str]) -> List[np.ndarray]:
        """批量向量化文本"""
        if not texts:
            return []

        # 过滤空文本
        valid_texts = [t for t in texts if t and t.strip()]

        if not valid_texts:
            return []

        # 截断超长文本
        processed_texts = []
        for text in valid_texts:
            if len(text) > self.model_config.max_seq_length * 2:
                text = text[:self.model_config.max_seq_length * 2]
            processed_texts.append(text)

        # 批量向量化
        embeddings = self.embeddings.embed_documents(processed_texts)
        return [np.array(emb) for emb in embeddings]

    def get_dimension(self) -> int:
        """获取向量维度"""
        return self.dimension

    def get_model_info(self) -> Dict:
        """获取模型信息"""
        return {
            "name": self.model_name,
            "dimension": self.dimension,
            "description": self.model_config.description,
            "language": self.model_config.language,
            "size": self.model_config.size,
            "device": self.device,
            "batch_size": self.batch_size
        }

    def switch_model(self, model_name: str) -> bool:
        """切换模型"""
        try:
            self._init_model(model_name)
            self._init_embeddings()
            return True
        except Exception as e:
            print(f"切换模型失败: {e}")
            return False

    def warm_up(self):
        """预热模型"""
        _ = self.vectorize_text("warm up")


# 便捷函数
_global_service = None


def get_embedding_service(model_name: str = "auto", reset: bool = False) -> EmbeddingService:
    """获取全局向量化服务（单例模式）"""
    global _global_service

    if _global_service is None or reset:
        _global_service = EmbeddingService(model_name)

    return _global_service