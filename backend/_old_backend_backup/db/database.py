"""
数据库配置和连接
支持 MySQL 和 SQLite 两种数据库
"""

from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# 判断数据库类型
is_sqlite = settings.DATABASE_URL.startswith("sqlite")
is_mysql = settings.DATABASE_URL.startswith("mysql")

# 创建数据库引擎
if is_sqlite:
    # SQLite 配置
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},  # SQLite 特定配置
        echo=settings.DB_ECHO
    )
    logger.info("Using SQLite database")
else:
    # MySQL 配置
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DB_ECHO,
        pool_size=settings.DB_POOL_SIZE,  # 连接池大小
        max_overflow=settings.DB_MAX_OVERFLOW,  # 最大溢出连接数
        pool_recycle=settings.DB_POOL_RECYCLE,  # 连接回收时间
        pool_pre_ping=True,  # 连接前检查连接是否有效
        poolclass=QueuePool  # 使用队列池
    )
    logger.info(f"Using MySQL database at {settings.DATABASE_URL.split('@')[1].split('/')[0]}")


def init_db():
    """初始化数据库，创建所有表"""
    # 导入所有模型以确保它们被注册
    from app.models import child, assessment, report  # noqa

    # 注意：由于已经使用SQL脚本创建了表，这里不需要再创建
    # 如果需要使用ORM创建表，取消下面的注释
    # SQLModel.metadata.create_all(engine)

    logger.info("Database initialized")


def get_session():
    """获取数据库会话"""
    with Session(engine) as session:
        yield session


def get_db():
    """获取数据库会话（别名）"""
    return get_session()


def test_connection():
    """测试数据库连接"""
    try:
        with Session(engine) as session:
            # 测试查询
            if is_mysql:
                from sqlalchemy import text
                result = session.exec(text("SELECT VERSION()")).first()
                logger.info(f"MySQL version: {result[0]}")
            else:
                from sqlalchemy import text
                result = session.exec(text("SELECT sqlite_version()")).first()
                logger.info(f"SQLite version: {result[0]}")
            return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


# 数据库事务装饰器
def transactional(func):
    """事务装饰器，自动处理事务提交和回滚"""
    def wrapper(*args, **kwargs):
        session = next(get_session())
        try:
            result = func(*args, session=session, **kwargs)
            session.commit()
            return result
        except Exception as e:
            session.rollback()
            logger.error(f"Transaction failed: {e}")
            raise
        finally:
            session.close()
    return wrapper


# 导出常用对象
__all__ = [
    'engine',
    'get_session',
    'get_db',
    'init_db',
    'test_connection',
    'transactional'
]