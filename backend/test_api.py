"""
测试API服务
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth

# 创建FastAPI应用
app = FastAPI(
    title="智慧幼教AI评估系统API",
    description="核心功能API - Phase 1",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)

# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Kindergarten AI API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)