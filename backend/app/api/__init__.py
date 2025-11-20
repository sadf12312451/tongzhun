"""
API 路由包 - AI核心功能
"""

# 只保留AI相关的API路由
from app.api.analysis import router as analysis_router
from app.api.search import router as search_router

__all__ = [
    "analysis_router",
    "search_router"
]