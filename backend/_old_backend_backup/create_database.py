"""
创建数据库表结构
"""

import sqlite3
from datetime import datetime
import hashlib

def create_tables():
    """创建所有需要的数据表"""

    conn = sqlite3.connect('/workspace/backend/kindergarten.db')
    cursor = conn.cursor()

    # 启用外键约束
    cursor.execute('PRAGMA foreign_keys = ON')

    # 检查现有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = [row[0] for row in cursor.fetchall()]
    print("现有表：", existing_tables)

    # 创建用户表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        email TEXT,
        real_name TEXT,
        role TEXT CHECK(role IN ('admin', 'teacher', 'parent')),
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 创建教师表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE,
        teacher_id TEXT UNIQUE,
        title TEXT,
        class TEXT,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    ''')

    # 创建家长表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE,
        parent_id TEXT UNIQUE,
        relation TEXT,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    ''')

    # 创建幼儿表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS children (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id TEXT UNIQUE,
        name TEXT NOT NULL,
        gender TEXT CHECK(gender IN ('male', 'female')),
        birth_date DATE,
        age_months INTEGER,
        class TEXT,
        admission_date DATE,
        health_status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 创建家长-幼儿关联表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS parent_children (
        parent_id INTEGER,
        child_id INTEGER,
        PRIMARY KEY (parent_id, child_id),
        FOREIGN KEY (parent_id) REFERENCES parents(id) ON DELETE CASCADE,
        FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE
    )
    ''')

    # 创建评估表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS assessments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id INTEGER NOT NULL,
        teacher_id INTEGER NOT NULL,
        assessment_type TEXT,
        assessment_date DATE,
        total_score REAL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
    )
    ''')

    # 创建成长记录表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS growth_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id INTEGER NOT NULL,
        teacher_id INTEGER,
        record_type TEXT,
        title TEXT,
        content TEXT,
        images TEXT,
        record_date DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
    )
    ''')

    # 创建报告表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id INTEGER NOT NULL,
        assessment_id INTEGER,
        report_type TEXT,
        title TEXT,
        content TEXT,
        file_path TEXT,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
        FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE SET NULL
    )
    ''')

    # 提交更改
    conn.commit()

    # 再次检查表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\n创建后的表（共{len(tables)}个）：")
    for table in tables:
        print(f"  - {table}")

    # 创建测试数据
    create_test_data(conn)

    conn.close()
    print("\n数据表创建完成！")

def create_test_data(conn):
    """创建测试数据"""
    cursor = conn.cursor()

    # 检查是否已有数据
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        print("\n数据库已有数据，跳过创建测试数据")
        return

    print("\n创建测试数据...")

    # 创建教师账号
    teachers = [
        ('teacher1', '王老师', 'teacher1@test.com', '大班1班'),
        ('teacher2', '李老师', 'teacher2@test.com', '中班2班'),
        ('teacher3', '张老师', 'teacher3@test.com', '小班3班'),
    ]

    for username, real_name, email, class_name in teachers:
        password_hash = hashlib.sha256('123456'.encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, real_name, role)
            VALUES (?, ?, ?, ?, 'teacher')
        ''', (username, password_hash, email, real_name))

        user_id = cursor.lastrowid
        teacher_id = f"T{user_id:05d}"
        cursor.execute('''
            INSERT INTO teachers (user_id, teacher_id, class, title)
            VALUES (?, ?, ?, ?)
        ''', (user_id, teacher_id, class_name, '主班教师'))

    # 创建家长账号
    parents = [
        ('parent1', '李妈妈', 'parent1@test.com', '妈妈'),
        ('parent2', '张爸爸', 'parent2@test.com', '爸爸'),
        ('parent3', '王奶奶', 'parent3@test.com', '奶奶'),
    ]

    for username, real_name, email, relation in parents:
        password_hash = hashlib.sha256('123456'.encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, real_name, role)
            VALUES (?, ?, ?, ?, 'parent')
        ''', (username, password_hash, email, real_name))

        user_id = cursor.lastrowid
        parent_id = f"P{user_id:05d}"
        cursor.execute('''
            INSERT INTO parents (user_id, parent_id, relation)
            VALUES (?, ?, ?)
        ''', (user_id, parent_id, relation))

    # 创建幼儿数据
    children_data = [
        ('C001', '小明', 'male', '2020-03-15', '大班1班'),
        ('C002', '小红', 'female', '2020-05-20', '大班1班'),
        ('C003', '小刚', 'male', '2020-01-10', '大班1班'),
        ('C004', '小花', 'female', '2021-02-25', '中班2班'),
        ('C005', '小强', 'male', '2021-04-18', '中班2班'),
    ]

    for child_id, name, gender, birth_date, class_name in children_data:
        # 计算月龄
        birth = datetime.strptime(birth_date, '%Y-%m-%d')
        now = datetime.now()
        age_months = (now.year - birth.year) * 12 + (now.month - birth.month)

        cursor.execute('''
            INSERT INTO children (child_id, name, gender, birth_date, age_months, class, admission_date)
            VALUES (?, ?, ?, ?, ?, ?, DATE('now', '-1 year'))
        ''', (child_id, name, gender, birth_date, age_months, class_name))

    # 关联家长和孩子
    cursor.execute("SELECT id FROM parents WHERE parent_id = 'P00004'")
    parent1_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM children WHERE child_id = 'C001'")
    child1_id = cursor.fetchone()[0]
    cursor.execute('''
        INSERT INTO parent_children (parent_id, child_id)
        VALUES (?, ?)
    ''', (parent1_id, child1_id))

    # 创建一些评估记录
    cursor.execute("SELECT id FROM teachers WHERE teacher_id = 'T00001'")
    teacher1_id = cursor.fetchone()[0]

    for i in range(1, 4):
        cursor.execute("SELECT id FROM children WHERE child_id = ?", (f'C00{i}',))
        child_id = cursor.fetchone()[0]

        cursor.execute('''
            INSERT INTO assessments (child_id, teacher_id, assessment_type, assessment_date, total_score, status)
            VALUES (?, ?, ?, DATE('now', ?), ?, ?)
        ''', (child_id, teacher1_id, '月度评估', f'-{i} days', 85 + i * 2, 'completed'))

    # 创建一些成长记录
    cursor.execute('''
        INSERT INTO growth_records (child_id, teacher_id, record_type, title, content, record_date)
        VALUES (?, ?, ?, ?, ?, DATE('now'))
    ''', (child1_id, teacher1_id, 'milestone', '第一次独立完成拼图',
          '今天小明独立完成了30片的拼图，专注力和空间认知能力有明显提升'))

    conn.commit()
    print("测试数据创建完成！")

    # 显示创建的账号
    print("\n测试账号：")
    print("教师账号：teacher1, teacher2, teacher3")
    print("家长账号：parent1, parent2, parent3")
    print("密码统一为：123456")

if __name__ == '__main__':
    create_tables()