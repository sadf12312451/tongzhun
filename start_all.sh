#!/bin/bash

# 智慧幼教AI评估系统 - 一键启动脚本
echo "=========================================="
echo "  智慧幼教AI评估系统 - 启动所有服务"
echo "=========================================="

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 1. 启动 MySQL 数据库
echo -e "\n${YELLOW}[1/3] 启动 MySQL 数据库...${NC}"
if pgrep -x "mysqld" > /dev/null; then
    echo -e "${GREEN}✓ MySQL 已经在运行${NC}"
else
    mysqld_safe --user=mysql &
    sleep 3
    if pgrep -x "mysqld" > /dev/null; then
        echo -e "${GREEN}✓ MySQL 启动成功${NC}"
    else
        echo -e "${RED}✗ MySQL 启动失败${NC}"
        exit 1
    fi
fi

# 2. 启动后端服务
echo -e "\n${YELLOW}[2/3] 启动后端 FastAPI 服务...${NC}"
cd /workspace/backend
if lsof -i:8000 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 后端服务已经在运行 (端口 8000)${NC}"
else
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
    echo "等待后端服务启动..."
    sleep 5
    if curl -s http://localhost:8000/health > /dev/null; then
        echo -e "${GREEN}✓ 后端服务启动成功${NC}"
        echo "  访问 API 文档: http://localhost:8000/docs"
    else
        echo -e "${RED}✗ 后端服务启动失败，请检查日志: /tmp/backend.log${NC}"
    fi
fi

# 3. 启动前端服务
echo -e "\n${YELLOW}[3/3] 启动前端 Vue 服务...${NC}"
cd /workspace/frontend

# 检查是否需要安装依赖
if [ ! -d "node_modules" ]; then
    echo "检测到缺少依赖，正在安装..."
    npm install
fi

if lsof -i:5173 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 前端服务已经在运行 (端口 5173)${NC}"
else
    npm run dev > /tmp/frontend.log 2>&1 &
    echo "等待前端服务启动..."
    sleep 5
    if lsof -i:5173 > /dev/null 2>&1; then
        echo -e "${GREEN}✓ 前端服务启动成功${NC}"
        echo "  访问前端界面: http://localhost:5173"
    else
        echo -e "${RED}✗ 前端服务启动失败，请检查日志: /tmp/frontend.log${NC}"
    fi
fi

# 显示服务状态
echo -e "\n=========================================="
echo -e "${GREEN}所有服务启动完成！${NC}"
echo -e "=========================================="
echo ""
echo "访问地址："
echo "  • 前端界面: http://localhost:5173"
echo "  • API 文档: http://localhost:8000/docs"
echo "  • 健康检查: http://localhost:8000/health"
echo ""
echo "默认账号："
echo "  • 用户名: admin"
echo "  • 密码: admin123"
echo ""
echo "查看日志："
echo "  • 后端日志: tail -f /tmp/backend.log"
echo "  • 前端日志: tail -f /tmp/frontend.log"
echo ""
echo "停止服务："
echo "  • 停止所有: ./stop_all.sh"
echo "=========================================="