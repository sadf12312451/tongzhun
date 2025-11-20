#!/usr/bin/env python3
"""
测试数据库连接和基本查询
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import bcrypt

# 数据库配置
DATABASE_URL = "mysql+pymysql://root:password123@localhost/kindergarten_ai?charset=utf8mb4"

# 创建数据库引擎
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_connection():
    """测试数据库连接"""
    print("=" * 60)
    print("测试数据库连接")
    print("=" * 60)

    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DATABASE()"))
            db_name = result.fetchone()[0]
            print(f"✅ 成功连接到数据库: {db_name}")

            # 查看所有表
            result = conn.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result]
            print(f"\n📊 数据库表 ({len(tables)}张):")
            for table in tables:
                print(f"   - {table}")

            # 统计每个表的记录数
            print(f"\n📈 数据统计:")
            for table in tables:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.fetchone()[0]
                print(f"   - {table}: {count} 条记录")

    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

    return True

def test_user_login():
    """测试用户登录"""
    print("\n" + "=" * 60)
    print("测试用户登录")
    print("=" * 60)

    test_users = [
        ('admin', 'admin123'),
        ('teacher001', 'teacher123'),
        ('parent001', 'parent123')
    ]

    db = SessionLocal()
    try:
        for username, password in test_users:
            # 查询用户
            result = db.execute(
                text("SELECT id, username, password_hash, role, full_name FROM users WHERE username = :username"),
                {"username": username}
            )
            user = result.fetchone()

            if user:
                # 验证密码
                if bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
                    print(f"✅ {username} ({user.role}) 登录成功 - {user.full_name}")
                else:
                    print(f"❌ {username} 密码验证失败")
            else:
                print(f"❌ 用户 {username} 不存在")

    except Exception as e:
        print(f"❌ 测试失败: {e}")
    finally:
        db.close()

def test_relationships():
    """测试表关系"""
    print("\n" + "=" * 60)
    print("测试表关系")
    print("=" * 60)

    db = SessionLocal()
    try:
        # 测试班级-教师关系
        result = db.execute(text("""
            SELECT c.name as class_name, u.full_name as teacher_name
            FROM classes c
            LEFT JOIN users u ON c.teacher_id = u.id
        """))

        print("\n班级-教师关系:")
        for row in result:
            teacher = row.teacher_name or "未分配"
            print(f"   - {row.class_name}: {teacher}")

        # 测试幼儿-班级关系
        result = db.execute(text("""
            SELECT ch.name as child_name, ch.gender, c.name as class_name
            FROM children ch
            LEFT JOIN classes c ON ch.class_id = c.id
        """))

        print("\n幼儿-班级分配:")
        for row in result:
            print(f"   - {row.child_name} ({row.gender}): {row.class_name}")

    except Exception as e:
        print(f"❌ 测试失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 开始测试数据库...")

    # 测试连接
    if test_connection():
        # 测试登录
        test_user_login()
        # 测试关系
        test_relationships()

    print("\n✅ 测试完成！")