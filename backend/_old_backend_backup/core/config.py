"""
应用配置
"""

from typing import List
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """应用配置类"""

    # 基础配置
    APP_NAME: str = "智慧幼教 AI 评估系统"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # 数据库配置
    # MySQL配置格式: mysql+pymysql://用户名:密码@主机:端口/数据库名
    DATABASE_URL: str = "mysql+pymysql://root:password123@localhost:3306/kindergarten_db?charset=utf8mb4"
    # SQLite配置（备用）: DATABASE_URL: str = "sqlite:///./kindergarten.db"
    DB_ECHO: bool = False  # 是否打印 SQL 语句
    DB_POOL_SIZE: int = 5  # 连接池大小
    DB_MAX_OVERFLOW: int = 10  # 连接池最大溢出
    DB_POOL_RECYCLE: int = 3600  # 连接回收时间（秒）

    # 文件存储配置
    UPLOAD_DIR: str = "/workspace/backend/uploads"
    REPORT_DIR: str = "/workspace/backend/reports"
    TEMP_DIR: str = "/workspace/backend/temp"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    # 安全配置
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS 配置
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",  # 添加5174端口
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",  # 添加5174端口
        "https://*.cloudstudio.club",  # 允许 CloudStudio 域名
        "*"  # 开发环境允许所有源
    ]

    # ML 模型配置
    MODEL_DIR: str = "/workspace/backend/app/ml/saved_models"
    MODEL_VERSION: str = "v1.0"

    # RAG 系统配置
    RAG_PERSIST_DIR: str = "/workspace/backend/data/rag_unified"
    RAG_MODEL_NAME: str = "auto"
    RAG_FORCE_CPU: bool = False

    # 知识图谱配置
    KG_DATA_DIR: str = "/workspace/backend/data/knowledge_graph"

    # LLM 配置（可选）
    LLM_PROVIDER: str = "deepseek"  # deepseek, qwen, openai
    DEEPSEEK_API_KEY: str = ""
    QWEN_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # 分页配置
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"

    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()