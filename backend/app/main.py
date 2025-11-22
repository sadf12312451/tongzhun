"""
智慧幼教AI评估系统 - 完整版
集成AI功能和业务管理功能
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
from pathlib import Path

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("启动智慧幼教AI评估系统 - 完整版")

    # 创建必要的目录
    directories = ["uploads", "data", "app/ml/saved_models", "reports"]
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)

    # 初始化AI组件（可选）
    try:
        # 初始化知识图谱
        from app.core.knowledge_graph import KnowledgeGraph
        kg = KnowledgeGraph()
        # KnowledgeGraph 在 __init__ 中自动加载数据
        items_count = len(kg.assessment_items)
        logger.info(f"知识图谱加载成功: {items_count} 个评估项")
    except Exception as e:
        logger.warning(f"知识图谱加载失败（非关键）: {e}")

    try:
        # 初始化RAG系统
        from app.rag import create_rag_system
        rag = create_rag_system()
        logger.info("RAG系统初始化成功")
    except Exception as e:
        logger.warning(f"RAG系统初始化失败（非关键）: {e}")

    try:
        # 检查ML模型
        import os
        model_path = "app/ml/saved_models"
        if os.path.exists(model_path):
            models = os.listdir(model_path)
            logger.info(f"发现 {len(models)} 个ML模型")
    except Exception as e:
        logger.warning(f"ML模型检查失败（非关键）: {e}")

    yield

    logger.info("关闭智慧幼教AI评估系统")

# 创建FastAPI应用
app = FastAPI(
    title="智慧幼教AI评估系统",
    description="集成AI功能和业务管理的完整幼教评估平台",
    version="2.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 自定义异常处理器，确保CORS头
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def custom_exception_handler(request: Request, exc: Exception):
    """自定义异常处理器，确保CORS头总是存在"""
    logger.error(f"未处理的异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

# 挂载静态文件目录（用于访问上传的文件）
UPLOAD_DIR = Path("/workspace/backend/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# 导入并注册路由
# 1. 业务管理路由
try:
    from app.api import auth
    app.include_router(auth.router, tags=["认证"])
    logger.info("认证路由注册成功")
except Exception as e:
    logger.error(f"认证路由注册失败: {e}")

# 幼儿管理路由
try:
    from app.api import children
    app.include_router(children.router, tags=["幼儿管理"])
    logger.info("幼儿管理路由注册成功")
except Exception as e:
    logger.error(f"幼儿管理路由注册失败: {e}")

# 班级管理路由
try:
    from app.api import classes
    app.include_router(classes.router, tags=["班级管理"])
    logger.info("班级管理路由注册成功")
except Exception as e:
    logger.error(f"班级管理路由注册失败: {e}")

# 评估管理路由
try:
    from app.api import assessments
    app.include_router(assessments.router, tags=["评估管理"])
    logger.info("评估管理路由注册成功")
except Exception as e:
    logger.error(f"评估管理路由注册失败: {e}")

# 报告生成路由
try:
    from app.api import reports
    app.include_router(reports.router, tags=["报告管理"])
    logger.info("报告生成路由注册成功")
except Exception as e:
    logger.error(f"报告生成路由注册失败: {e}")

# AI评估分析路由
try:
    from app.api import ai_analysis
    app.include_router(ai_analysis.router, tags=["AI评估分析"])
    logger.info("AI评估分析路由注册成功")
except Exception as e:
    logger.error(f"AI评估分析路由注册失败: {e}")

# 批量导入路由
try:
    from app.api import batch_import
    app.include_router(batch_import.router, tags=["批量导入"])
    logger.info("批量导入路由注册成功")
except Exception as e:
    logger.error(f"批量导入路由注册失败: {e}")

# 观察记录路由
try:
    from app.api import observations
    app.include_router(observations.router, tags=["观察记录"])
    logger.info("观察记录路由注册成功")
except Exception as e:
    logger.error(f"观察记录路由注册失败: {e}")

# 健康记录路由
try:
    from app.api import health_records
    app.include_router(health_records.router, tags=["健康记录"])
    logger.info("健康记录路由注册成功")
except Exception as e:
    logger.error(f"健康记录路由注册失败: {e}")

# 知识图谱路由
try:
    from app.api import knowledge_graph
    app.include_router(knowledge_graph.router, tags=["知识图谱"])
    logger.info("知识图谱路由注册成功")
except Exception as e:
    logger.error(f"知识图谱路由注册失败: {e}")

# 2. AI核心路由
try:
    from app.api import analysis, search, chat
    app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["AI分析"])
    app.include_router(search.router, prefix="/api/v1/search", tags=["政策检索"])
    app.include_router(chat.router, tags=["AI聊天"])  # chat路由已包含/api/chat前缀
    logger.info("AI核心路由注册成功")
except Exception as e:
    logger.warning(f"AI路由注册失败（非关键）: {e}")

# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "Kindergarten AI System",
        "version": "2.0.0",
        "features": [
            "用户认证",
            "班级管理",
            "幼儿管理",
            "评估系统",
            "报告生成",
            "知识图谱",
            "RAG检索",
            "ML预测"
        ]
    }

# API文档首页
@app.get("/")
async def root():
    """API文档首页"""
    return {
        "message": "智慧幼教AI评估系统 - 完整版API",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "健康检查": "/health",
            "认证": "/api/auth",
            "幼儿管理": "/api/children",
            "班级管理": "/api/classes",
            "评估管理": "/api/assessments",
            "报告生成": "/api/reports",
            "健康记录": "/api/health-records",
            "AI分析": "/api/v1/analysis",
            "政策检索": "/api/v1/search"
        },
        "features": {
            "数据库": "MySQL 7张核心表",
            "认证": "JWT Token认证",
            "知识图谱": "298个实体, 819条关系",
            "RAG系统": "BAAI/bge-large-zh-v1.5嵌入",
            "ML模型": "4个预训练模型",
            "真实数据": "218条验证记录"
        }
    }

# 测试端点 - 展示AI能力
@app.get("/api/v1/demo")
async def demo_ai_capabilities():
    """演示AI核心能力"""
    results = {}

    try:
        # 演示知识图谱
        from app.core.knowledge_graph import KnowledgeGraph
        kg = KnowledgeGraph()
        # KnowledgeGraph 在 __init__ 中自动加载数据
        results["knowledge_graph"] = {
            "status": "ready",
            "stats": {
                "assessment_items": len(kg.assessment_items),
                "domains": len(kg.domains),
                "dq_levels": len(kg.dq_levels),
                "scoring_rules": len(kg.scoring_rules)
            }
        }
    except Exception as e:
        results["knowledge_graph"] = {"status": "error", "message": str(e)}

    try:
        # 演示RAG
        from app.rag import create_rag_system
        rag = create_rag_system()
        search_result = rag.search("4岁幼儿语言发展", k=1)
        results["rag_system"] = {
            "status": "ready",
            "sample_search": search_result[0] if search_result else None
        }
    except Exception as e:
        results["rag_system"] = {"status": "error", "message": str(e)}

    try:
        # 检查ML模型
        import os
        model_path = "app/ml/saved_models"
        models = os.listdir(model_path) if os.path.exists(model_path) else []
        results["ml_models"] = {
            "status": "ready",
            "available_models": models
        }
    except Exception as e:
        results["ml_models"] = {"status": "error", "message": str(e)}

    return {
        "message": "AI核心功能演示",
        "capabilities": results
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )