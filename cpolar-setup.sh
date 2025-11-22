#!/bin/bash

# cpolar 设置脚本
echo "🚀 设置 cpolar 内网穿透..."

# 1. 登录 cpolar
cpolar authtoken

# 2. 启动 VSCode Server
bash /workspace/start-vscode-server.sh

# 3. 启动 cpolar 隧道
echo "🌐 启动 cpolar 隧道..."
cpolar start-all --config /workspace/cpolar-config.yml

echo "✅ cpolar 设置完成！"
echo "📋 下一步操作："
echo "1. 访问 https://dashboard.cpolar.com/ 获取 authtoken"
echo "2. 编辑 /workspace/cpolar-config.yml 文件，填入您的 authtoken"
echo "3. 运行: cpolar authtoken YOUR_TOKEN_HERE"
echo "4. 运行: cpolar start-all --config /workspace/cpolar-config.yml"
echo "5. 访问 cpolar 控制台查看隧道地址"