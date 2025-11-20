"""
最小化配置文件 - 仅保留AI核心功能所需的配置
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """应用设置"""
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )

    # 基础配置
    APP_NAME: str = "智慧幼教AI评估系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # API配置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "智慧幼教AI系统"

    # CORS配置
    BACKEND_CORS_ORIGINS: list[str] = ["*"]

    # LLM配置（用于AI报告生成）
    DEEPSEEK_API_KEY: Optional[str] = os.getenv("DEEPSEEK_API_KEY")
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")

    # 文件路径配置
    UPLOAD_DIR: str = "uploads"
    DATA_DIR: str = "data"
    MODEL_DIR: str = "app/ml/saved_models"
    REPORT_DIR: str = "reports"  # 报告存储目录

    # RAG配置
    CHROMA_PERSIST_DIR: str = "data/chroma_db"
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"

    # RAG 服务配置（用于报告生成）
    RAG_MODEL_NAME: str = "BAAI/bge-large-zh-v1.5"
    RAG_PERSIST_DIR: str = "data/chroma_db"
    RAG_FORCE_CPU: bool = True  # 强制使用 CPU（云环境可能没有 GPU）

    # 知识图谱配置
    KG_ENTITIES_PATH: str = "data/knowledge_graph/entities.json"
    KG_RELATIONS_PATH: str = "data/knowledge_graph/relations.json"
    KG_ASSESSMENTS_PATH: str = "data/knowledge_graph/assessment_items.json"

    # ML模型配置
    ML_MODEL_PATH: str = "app/ml/saved_models"
    ML_PRETRAINED_PATH: str = "app/ml/pretrained"
    MODEL_VERSION: str = "v1.0"  # 添加模型版本配置

    # 真实数据路径
    REAL_DATA_PATH: str = "data/real_data/processed_children.json"

    # 其他配置
    LOG_LEVEL: str = "INFO"
    TIMEZONE: str = "Asia/Shanghai"

# 创建全局设置实例
settings = Settings()

# 创建必要的目录
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.DATA_DIR, exist_ok=True)
os.makedirs(settings.MODEL_DIR, exist_ok=True)
os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
os.makedirs(settings.REPORT_DIR, exist_ok=True)