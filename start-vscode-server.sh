#!/bin/bash

# 启动 VSCode Server
echo "🚀 启动 VSCode Server..."

# 检查是否已安装 code-server
if ! command -v code-server &> /dev/null; then
    echo "📥 安装 code-server..."
    curl -fsSL https://code-server.dev/install.sh | sh
fi

# 创建配置目录
mkdir -p ~/.config/code-server

# 创建 code-server 配置
cat > ~/.config/code-server/config.yaml << 'EOF'
bind-addr: 0.0.0.0:3000
auth: password
password: vscode123
cert: false
EOF

# 启动 code-server
code-server --bind-addr 0.0.0.0:3000 --auth password --password vscode123 &

# 等待服务启动
sleep 3

echo "✅ VSCode Server 已启动在端口 3000"
echo "🔑 访问密码: vscode123"
echo "🌐 本地访问: http://localhost:3000"