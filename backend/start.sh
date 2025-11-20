#!/bin/bash

# 启动 FastAPI 后端服务

echo "🚀 启动智慧幼教 AI 评估系统后端..."

# 进入后端目录
cd /workspace/backend

# 设置 Python 路径
export PYTHONPATH=/workspace/backend:$PYTHONPATH

# 检查端口占用
PORT=8000
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️ 端口 $PORT 已被占用，正在终止旧进程..."
    kill $(lsof -t -i:$PORT)
    sleep 2
fi

# 启动服务
echo "📦 后端服务启动中..."
echo "📍 API 地址: http://localhost:$PORT"
echo "📚 API 文档: http://localhost:$PORT/docs"
echo "📊 ReDoc: http://localhost:$PORT/redoc"
echo ""
echo "按 Ctrl+C 停止服务"
echo "-" x 50

# 使用 uvicorn 启动
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload