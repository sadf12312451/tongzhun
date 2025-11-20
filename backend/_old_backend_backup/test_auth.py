#!/usr/bin/env python3
"""
测试认证系统是否正常工作
"""
import sys
sys.path.append('/workspace/backend')

from app.db.database import get_session
from app.models.user import User
from sqlalchemy import text
import bcrypt

def create_test_user():
    """创建测试用户（如果不存在）"""
    print("=" * 60)
    print("创建测试用户")
    print("=" * 60)

    db = next(get_session())

    # 检查管理员用户是否存在
    admin = db.query(User).filter(User.id == "admin").first()

    if admin:
        print("✅ 管理员用户已存在")

        # 更新密码为 bcrypt 格式
        password = "admin123"
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        admin.password_hash = password_hash
        admin.email = "admin@example.com"
        admin.phone = "13800000000"
        db.add(admin)
        db.commit()
        print(f"   更新密码为: {password}")
    else:
        print("❌ 管理员用户不存在，创建新用户...")

        # 创建管理员用户
        password = "admin123"
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        admin = User(
            id="admin",
            username="admin",
            password_hash=password_hash,
            full_name="系统管理员",
            role="admin",
            email="admin@example.com",
            phone="13800000000"
        )
        db.add(admin)
        db.commit()
        print(f"✅ 创建管理员用户: admin/{password}")

    # 创建测试教师
    teacher = db.query(User).filter(User.username == "teacher001").first()
    if not teacher:
        password = "teacher123"
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        teacher = User(
            id="teacher001",
            username="teacher001",
            password_hash=password_hash,
            full_name="张老师",
            role="teacher",
            email="teacher001@example.com",
            phone="13800000001"
        )
        db.add(teacher)

        # 创建班级关系
        db.execute(text("""
            INSERT IGNORE INTO user_class_relations (user_id, class_id, role_in_class, join_date, is_active)
            VALUES ('teacher001', 1, 'main_teacher', CURDATE(), true)
        """))

        db.commit()
        print(f"✅ 创建教师用户: teacher001/{password}")
    else:
        print("✅ 教师用户已存在")

    # 创建测试家长
    parent = db.query(User).filter(User.username == "parent001").first()
    if not parent:
        password = "parent123"
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        parent = User(
            id="parent001",
            username="parent001",
            password_hash=password_hash,
            full_name="李家长",
            role="parent",
            email="parent001@example.com",
            phone="13800000002"
        )
        db.add(parent)

        # 创建孩子关系
        db.execute(text("""
            INSERT IGNORE INTO parent_child_relations (child_id, parent_id, parent_name, parent_phone, relationship, is_primary)
            VALUES (1, 'parent001', '李家长', '13800000002', 'father', true)
        """))

        db.commit()
        print(f"✅ 创建家长用户: parent001/{password}")
    else:
        print("✅ 家长用户已存在")

    # 创建测试数据
    print("\n📊 创建测试数据...")

    # 创建测试班级（如果不存在）
    result = db.execute(text("SELECT COUNT(*) FROM classes")).fetchone()
    if result[0] == 0:
        db.execute(text("""
            INSERT INTO classes (name, grade, teacher_id, capacity, current_count, school_year, semester, is_active)
            VALUES ('小一班', '小班', 'teacher001', 30, 25, '2024', 'autumn', true)
        """))
        print("✅ 创建测试班级: 小一班")

    # 创建测试幼儿（如果不存在）
    result = db.execute(text("SELECT COUNT(*) FROM children")).fetchone()
    if result[0] == 0:
        db.execute(text("""
            INSERT INTO children (name, gender, birth_date, class_id, health_status, development_status, is_active)
            VALUES
                ('小明', 'male', '2020-03-15', 1, 'healthy', 'normal', true),
                ('小红', 'female', '2020-06-20', 1, 'healthy', 'excellent', true)
        """))
        print("✅ 创建测试幼儿: 小明、小红")

    db.commit()
    db.close()

    print("\n✅ 测试用户创建完成！")
    print("\n📝 测试账号:")
    print("   管理员: admin/admin123")
    print("   教师: teacher001/teacher123")
    print("   家长: parent001/parent123")

def test_login():
    """测试登录功能"""
    print("\n" + "=" * 60)
    print("测试登录功能")
    print("=" * 60)

    import requests

    # 测试API是否可访问
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ 后端服务运行正常")
        else:
            print("❌ 后端服务响应异常")
            return
    except:
        print("❌ 无法连接到后端服务，请确保服务已启动")
        print("   运行: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return

    # 测试登录
    login_data = {
        "username": "admin",
        "password": "admin123"
    }

    response = requests.post("http://localhost:8000/api/auth/login", json=login_data)

    if response.status_code == 200:
        data = response.json()
        print("✅ 登录成功!")
        print(f"   用户: {data['data']['user']['full_name']}")
        print(f"   角色: {data['data']['user']['role']}")
        print(f"   Token: {data['data']['token'][:20]}...")
    else:
        print(f"❌ 登录失败: {response.json()}")

def test_auth_endpoints():
    """测试所有认证端点"""
    print("\n" + "=" * 60)
    print("测试认证端点")
    print("=" * 60)

    db = next(get_session())

    # 测试数据库连接
    try:
        result = db.execute(text("SELECT 1")).fetchone()
        print("✅ 数据库连接正常")
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return

    # 检查用户表
    result = db.execute(text("SELECT COUNT(*) FROM users")).fetchone()
    print(f"✅ 用户表包含 {result[0]} 条记录")

    # 检查相关表
    tables = [
        "user_settings",
        "user_sessions",
        "user_statistics",
        "user_class_relations",
        "parent_child_relations",
        "classes",
        "children"
    ]

    for table in tables:
        result = db.execute(text(f"SELECT COUNT(*) FROM {table}")).fetchone()
        print(f"   - {table}: {result[0]} 条记录")

    db.close()

if __name__ == "__main__":
    print("🚀 开始测试认证系统...")

    # 创建测试用户
    create_test_user()

    # 测试数据库
    test_auth_endpoints()

    # 测试登录（需要后端服务运行）
    test_login()

    print("\n✅ 测试完成！")