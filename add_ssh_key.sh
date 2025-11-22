#!/bin/bash
# 在服务器上执行此脚本，添加本地SSH公钥
# 用法: bash add_ssh_key.sh

echo "============================================"
echo "  添加 SSH 公钥到服务器"
echo "============================================"

# 本地机器的公钥
PUBKEY="ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDBFYG07xM8uH4PsL91WE2qSMOgOY6GxFsnxkoBrV5p7tFcjiqIKbq672OusHNwh6YMGYyUJU8N8UmMCN1yZ0ekUwBkRNI/K6Aog2B2sjne7KzriRqYATjCgZopnQ6Zf0Yi9qqAsqmgSfe4qchaBixVjRsDsCJw+bDH5K+lZ+2znqNOA4rhza5cXi6kIDGDpdqxHQp7oE7lkqQpGrblZl2RMDg6wrjxd2ynF71zZHCJyeVkcA1pmAsanYQjWj2ekcutfOGDV+TiW4fy5FzjViwy8PpAlaRqAgYCti7fy2He52KTTPGyof+IgpSv1LzcHFRtGIM4IWD0oMoP8QMR4EtEvS0w+gz+YkRixAg9DQOEVhL7dbg+fY1xNrvw9dB44FFgcwT+baDEhID7arnU6TUg06l9lQTzIyVXTTZq5vvjuwZepjZsmTSQrfScqZJGIieiGE2wOUgELyn/kZu82e+gaIouvDR9QNkqf2Vrwf6iSTMVK4/96CmWBz5dBxTZbsI2XoNt7q6ymw2VXJOM39mFbVjjuEnQ56O4UVxGcjEbonErTitvuS2PW8kowzRb1aMR8jlz++o3PLxHVqkZ7sFONV0eks+5BuG0mfbHNLweYCt1pLetwREqcoml/pXwkyTh1LlckwMIJtVs8w3O6ZbYB3EfjlbFm+sDQ/OQ641g4w== admin@xiaohu"

# 创建 .ssh 目录
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# 检查是否已存在
if grep -q "admin@xiaohu" ~/.ssh/authorized_keys 2>/dev/null; then
    echo "⚠️  公钥已存在，无需重复添加"
else
    echo "$PUBKEY" >> ~/.ssh/authorized_keys
    echo "✅ 公钥添加成功"
fi

# 设置权限
chmod 600 ~/.ssh/authorized_keys

echo ""
echo "当前授权密钥数量: $(wc -l < ~/.ssh/authorized_keys)"
echo "============================================"
echo "✅ 配置完成！本地机器现在可以免密登录了"
echo "============================================"
