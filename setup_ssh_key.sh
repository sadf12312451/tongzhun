#!/bin/bash
# SSH密钥自动配置脚本
# 用于将本地公钥添加到远程服务器

# 远程服务器配置
REMOTE_HOST="1.tcp.cpolar.io"
REMOTE_PORT="10824"
REMOTE_USER="root"

# 本地公钥路径
LOCAL_PUBKEY="$HOME/.ssh/id_rsa.pub"

echo "============================================"
echo "  SSH 密钥自动配置脚本"
echo "============================================"
echo ""
echo "远程服务器: $REMOTE_USER@$REMOTE_HOST:$REMOTE_PORT"
echo ""

# 检查本地公钥是否存在
if [ ! -f "$LOCAL_PUBKEY" ]; then
    echo "❌ 本地公钥不存在，正在生成..."
    ssh-keygen -t rsa -b 4096 -f "$HOME/.ssh/id_rsa" -N "" -q
    echo "✅ 密钥生成成功"
fi

echo "📋 本地公钥:"
cat "$LOCAL_PUBKEY"
echo ""

# 读取公钥内容
PUBKEY_CONTENT=$(cat "$LOCAL_PUBKEY")

echo "============================================"
echo "正在连接远程服务器..."
echo "请输入密码: 33622hy"
echo "============================================"
echo ""

# 使用SSH连接并配置公钥
ssh -o StrictHostKeyChecking=no -p "$REMOTE_PORT" "$REMOTE_USER@$REMOTE_HOST" << EOF
    mkdir -p ~/.ssh
    chmod 700 ~/.ssh
    echo "$PUBKEY_CONTENT" >> ~/.ssh/authorized_keys
    chmod 600 ~/.ssh/authorized_keys
    # 去重（防止重复添加）
    sort -u ~/.ssh/authorized_keys -o ~/.ssh/authorized_keys
    echo ""
    echo "✅ SSH密钥配置成功！"
    echo "当前授权密钥数量: \$(wc -l < ~/.ssh/authorized_keys)"
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================"
    echo "✅ 配置完成！"
    echo ""
    echo "现在可以免密登录了，测试命令："
    echo "  ssh -p $REMOTE_PORT $REMOTE_USER@$REMOTE_HOST"
    echo "============================================"
else
    echo ""
    echo "============================================"
    echo "❌ 配置失败，请检查网络连接和密码"
    echo "============================================"
fi
