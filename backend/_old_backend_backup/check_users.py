import sqlite3

conn = sqlite3.connect('/workspace/backend/kindergarten.db')
cursor = conn.cursor()

cursor.execute("SELECT username, role FROM users LIMIT 10")
users = cursor.fetchall()

print("数据库中的用户：")
for user in users:
    print(f"  用户名: {user[0]}, 角色: {user[1]}")

conn.close()