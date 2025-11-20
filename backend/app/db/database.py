"""
数据库配置和连接管理
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import Session

# 数据库配置
DATABASE_URL = "mysql+pymysql://root:password123@localhost/kindergarten_ai?charset=utf8mb4"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # 连接池预检
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
    echo=False  # 生产环境设为False
)

# 创建会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session
)

def get_session():
    """获取数据库会话"""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()