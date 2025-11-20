#!/bin/bash

echo "================================"
echo "MySQL远程连接配置脚本"
echo "================================"

# 1. 修改MySQL配置允许远程连接
echo "📝 步骤1: 修改MySQL配置文件..."
sudo sed -i 's/bind-address.*=.*127.0.0.1/bind-address = 0.0.0.0/' /etc/mysql/mysql.conf.d/mysqld.cnf

# 2. 启动MySQL
echo "🚀 步骤2: 启动MySQL服务..."
sudo service mysql start
sleep 2

# 3. 设置root密码和远程访问权限
echo "🔐 步骤3: 配置root用户..."
MYSQL_PWD="kindergarten2024"

sudo mysql -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '${MYSQL_PWD}';" 2>/dev/null || \
sudo mysql -e "CREATE USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '${MYSQL_PWD}';"

sudo mysql -e "CREATE USER IF NOT EXISTS 'root'@'%' IDENTIFIED WITH mysql_native_password BY '${MYSQL_PWD}';"
sudo mysql -e "GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;"
sudo mysql -e "FLUSH PRIVILEGES;"

# 4. 创建数据库
echo "💾 步骤4: 创建数据库..."
sudo mysql -uroot -p${MYSQL_PWD} -e "CREATE DATABASE IF NOT EXISTS kindergarten_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 5. 重启MySQL
echo "🔄 步骤5: 重启MySQL..."
sudo service mysql restart
sleep 2

# 6. 检查状态
echo ""
echo "================================"
echo "✅ MySQL配置完成！"
echo "================================"
echo ""
echo "📊 连接信息:"
echo "   主机: localhost (通过Cloud Studio端口转发访问)"
echo "   端口: 3306"
echo "   用户名: root"
echo "   密码: ${MYSQL_PWD}"
echo "   数据库: kindergarten_ai"
echo ""
echo "🔧 下一步操作:"
echo "   1. 在Cloud Studio底部找到【端口】或【PORTS】标签"
echo "   2. 点击【添加端口】或【转发端口】"
echo "   3. 输入端口号: 3306"
echo "   4. Cloud Studio会生成一个公网URL"
echo "   5. 使用该URL和上述密码连接MySQL"
echo ""
echo "================================"

sudo service mysql status
