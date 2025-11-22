# cpolar 内网穿透 - VSCode 远程连接指南

## 🚀 快速开始

### 1. 注册 cpolar 账号
访问 [cpolar官网](https://www.cpolar.com/) 注册账号

### 2. 获取认证令牌 (authtoken)
1. 登录 cpolar 控制台: https://dashboard.cpolar.com/
2. 在左侧菜单点击 "认证"
3. 复制您的 authtoken

### 3. 配置 cpolar
```bash
# 设置认证令牌
cpolar authtoken YOUR_AUTH_TOKEN_HERE

# 启动 VSCode Server
bash /workspace/start-vscode-server.sh

# 启动 cpolar 隧道
cpolar start-all --config /workspace/cpolar-config.yml
```

### 4. 获取远程访问地址
```bash
# 查看隧道状态
cpolar status

# 或访问控制台查看隧道地址
cpolar dashboard
```

## 📋 文件说明

- `cpolar-config.yml` - cpolar 配置文件
- `start-vscode-server.sh` - 启动 VSCode Server 脚本
- `cpolar-setup.sh` - 完整设置脚本

## 🔧 手动配置步骤

### 方法一：使用脚本（推荐）
```bash
./cpolar-setup.sh
```

### 方法二：分步配置
```bash
# 1. 设置认证令牌
cpolar authtoken 您的令牌

# 2. 启动 VSCode Server
code-server --bind-addr 0.0.0.0:3000 --auth password --password vscode123 &

# 3. 启动隧道
cpolar http 3000 --region cn
```

## 🌐 远程访问

启动成功后，您将获得类似这样的访问地址：
- `https://xxxxx.cpolar.cn` (临时地址，24小时有效)
- `https://vscode-remote.cpolar.cn` (自定义域名，需要付费)

## 🔑 登录信息

- **VSCode 访问地址**: 您的 cpolar 隧道地址
- **用户名**: 无需用户名
- **密码**: `vscode123`

## ⚡ 常用命令

```bash
# 查看状态
cpolar status

# 启动服务
cpolar start-all

# 停止服务
cpolar stop-all

# 查看日志
cpolar logs

# 打开控制台
cpolar dashboard
```

## 🔒 安全建议

1. 定期更改 VSCode 访问密码
2. 使用复杂密码
3. 不使用时关闭隧道
4. 监控访问日志

## ❓ 常见问题

**Q: 连接失败怎么办？**
A: 检查防火墙设置，确保端口3000可访问

**Q: 如何更改访问密码？**
A: 编辑 `~/.config/code-server/config.yaml` 文件中的 password 字段

**Q: 隧道地址失效了？**
A: 免费版隧道24小时失效，重启 cpolar 获取新地址