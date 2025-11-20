"""
模型配置管理
定义所有可用的向量化模型
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class ModelConfig:
    """模型配置"""
    name: str
    dimension: int
    description: str
    language: str
    size: str
    recommended: bool
    max_seq_length: int = 512


class ModelLibrary:
    """模型库 - 管理所有可用的向量模型"""

    # 预定义的模型配置
    MODELS = {
        # ========== 中文专用模型 ==========
        "bge-large-zh": ModelConfig(
            name="BAAI/bge-large-zh-v1.5",
            dimension=1024,
            description="中文SOTA模型（最高精度）",
            language="zh",
            size="1.3GB",
            recommended=True,
            max_seq_length=512
        ),
        "bge-base-zh": ModelConfig(
            name="BAAI/bge-base-zh-v1.5",
            dimension=768,
            description="中文平衡模型（推荐）",
            language="zh",
            size="400MB",
            recommended=True,
            max_seq_length=512
        ),
        "bge-small-zh": ModelConfig(
            name="BAAI/bge-small-zh-v1.5",
            dimension=512,
            description="中文轻量模型（快速）",
            language="zh",
            size="95MB",
            recommended=False,
            max_seq_length=512
        ),

        # ========== 多语言模型 ==========
        "e5-large": ModelConfig(
            name="intfloat/multilingual-e5-large",
            dimension=1024,
            description="E5大型多语言模型",
            language="multi",
            size="2.2GB",
            recommended=False,
            max_seq_length=512
        ),
        "miniLM": ModelConfig(
            name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            dimension=384,
            description="轻量多语言模型",
            language="multi",
            size="470MB",
            recommended=False,
            max_seq_length=128
        ),

        # ========== 其他中文模型 ==========
        "text2vec": ModelConfig(
            name="shibing624/text2vec-base-chinese",
            dimension=768,
            description="Text2Vec中文模型",
            language="zh",
            size="400MB",
            recommended=False,
            max_seq_length=512
        ),
        "m3e": ModelConfig(
            name="moka-ai/m3e-base",
            dimension=768,
            description="M3E中文模型",
            language="zh",
            size="400MB",
            recommended=False,
            max_seq_length=512
        )
    }

    @classmethod
    def get_model(cls, name: str) -> ModelConfig:
        """获取模型配置"""
        if name in cls.MODELS:
            return cls.MODELS[name]
        # 支持自定义模型
        return ModelConfig(
            name=name,
            dimension=0,  # 需要动态检测
            description="自定义模型",
            language="unknown",
            size="unknown",
            recommended=False
        )

    @classmethod
    def list_models(cls) -> Dict[str, ModelConfig]:
        """列出所有模型"""
        return cls.MODELS

    @classmethod
    def get_recommended_model(cls, device: str = "cpu") -> str:
        """根据硬件推荐模型"""
        if device == "cuda":
            # GPU推荐大模型
            return "bge-large-zh"
        else:
            # CPU推荐平衡模型
            return "bge-base-zh"