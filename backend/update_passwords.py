#!/usr/bin/env python3
"""
生成密码哈希并更新用户表
"""
import bcrypt
import pymysql

# 生成密码哈希
def generate_password_hash(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

# 连接数据库
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='password123',
    database='kindergarten_ai'
)
cursor = conn.cursor()

# 更新用户密码
users = [
    ('admin', 'admin123'),
    ('teacher001', 'teacher123'),
    ('parent001', 'parent123')
]

for username, password in users:
    password_hash = generate_password_hash(password)
    cursor.execute(
        "UPDATE users SET password_hash = %s WHERE username = %s",
        (password_hash, username)
    )
    print(f"✅ 更新用户 {username} 的密码")

conn.commit()
cursor.close()
conn.close()

print("\n✅ 所有用户密码已更新！")
print("\n测试账号:")
print("  管理员: admin/admin123")
print("  教师: teacher001/teacher123")
print("  家长: parent001/parent123")