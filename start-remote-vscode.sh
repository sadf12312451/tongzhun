#!/bin/bash

echo "🚀 启动远程 VSCode 访问..."

# 检查认证令牌
echo "📋 检查 cpolar 认证..."
if [ -f "/root/.cpolar/cpolar.yml" ]; then
    echo "✅ 认证令牌已配置"
    cat /root/.cpolar/cpolar.yml
else
    echo "❌ 请先配置认证令牌:"
    echo "cpolar authtoken YOUR_TOKEN_HERE"
    exit 1
fi

# 检查 VSCode 服务状态
echo "🔍 检查 VSCode 服务..."
if netstat -tln | grep -q :65210; then
    echo "✅ VSCode 服务正在端口 65210 运行"
else
    echo "❌ VSCode 服务未运行"
    echo "💡 提示: Cloud Studio 环境已提供 VSCode 服务"
fi

# 启动 cpolar 隧道
echo "🌐 启动 cpolar 隧道..."
cpolar http 65210 --region cn &
CPOLAR_PID=$!

echo "⏳ 等待隧道建立..."
sleep 10

# 检查隧道状态
echo "📊 隧道状态:"
if ps -p $CPOLAR_PID > /dev/null; then
    echo "✅ cpolar 隧道正在运行 (PID: $CPOLAR_PID)"
    echo "🔗 请访问 cpolar 控制台查看隧道地址:"
    echo "   https://dashboard.cpolar.com/status"
    echo ""
    echo "📋 使用说明:"
    echo "1. 访问 cpolar 控制台获取隧道地址"
    echo "2. 使用该地址远程访问 VSCode"
    echo "3. 无需密码，直接访问"
    echo ""
    echo "💡 提示: 免费版隧道24小时有效"
else
    echo "❌ cpolar 隧道启动失败"
    echo "💡 请检查认证令牌是否正确"
fi

echo ""
echo "🛑 停止隧道命令:"
echo "pkill -f cpolar"