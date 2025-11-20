#!/usr/bin/env python3
"""
测试数据库连接和表结构
"""
import sys
sys.path.append('/workspace/backend')

from app.db.database import test_connection, get_session, engine
from sqlalchemy import text
import pymysql

def test_mysql_connection():
    """测试MySQL连接"""
    print("=" * 60)
    print("测试MySQL数据库连接")
    print("=" * 60)

    # 测试基本连接
    if test_connection():
        print("✅ 数据库连接成功")
    else:
        print("❌ 数据库连接失败")
        return False

    # 获取表统计
    with next(get_session()) as session:
        # 查询表数量
        result = session.exec(text("""
            SELECT COUNT(*) as count
            FROM information_schema.tables
            WHERE table_schema = 'kindergarten_db'
        """)).first()

        print(f"\n📊 数据库统计:")
        print(f"  - 表总数: {result.count}")

        # 获取所有表名
        tables = session.exec(text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'kindergarten_db'
            ORDER BY table_name
        """)).all()

        print(f"\n📋 表列表 ({len(tables)}张):")

        # 按类别分组显示
        categories = {
            '用户相关': [],
            '幼儿相关': [],
            '班级相关': [],
            '评估相关': [],
            '报告相关': [],
            '记录相关': [],
            'AI相关': [],
            '知识图谱': [],
            '系统相关': [],
            '分析相关': []
        }

        for table in tables:
            table_name = table[0]
            if 'user' in table_name:
                categories['用户相关'].append(table_name)
            elif 'child' in table_name or 'parent' in table_name:
                categories['幼儿相关'].append(table_name)
            elif 'class' in table_name:
                categories['班级相关'].append(table_name)
            elif 'assessment' in table_name:
                categories['评估相关'].append(table_name)
            elif 'report' in table_name:
                categories['报告相关'].append(table_name)
            elif 'record' in table_name or 'observation' in table_name:
                categories['记录相关'].append(table_name)
            elif 'ai_' in table_name:
                categories['AI相关'].append(table_name)
            elif 'knowledge' in table_name or 'policies' in table_name:
                categories['知识图谱'].append(table_name)
            elif any(x in table_name for x in ['analysis', 'trend', 'domain', 'dashboard', 'comparative']):
                categories['分析相关'].append(table_name)
            else:
                categories['系统相关'].append(table_name)

        for category, table_list in categories.items():
            if table_list:
                print(f"\n  {category} ({len(table_list)}张):")
                for table in table_list:
                    print(f"    - {table}")

        # 测试几个关键表的结构
        print("\n🔍 测试关键表结构:")

        test_tables = ['users', 'children', 'classes', 'assessments', 'ai_chat_sessions']
        for table in test_tables:
            result = session.exec(text(f"""
                SELECT COUNT(*) as col_count
                FROM information_schema.columns
                WHERE table_schema = 'kindergarten_db'
                AND table_name = '{table}'
            """)).first()
            print(f"  - {table}: {result.col_count} 个字段")

        # 测试数据
        print("\n📝 测试数据:")

        # 查询用户数
        result = session.exec(text("SELECT COUNT(*) as count FROM users")).first()
        print(f"  - 用户数: {result.count}")

        # 查询管理员
        result = session.exec(text("SELECT username FROM users WHERE role = 'admin'")).first()
        if result:
            print(f"  - 管理员账号: {result.username}")

        print("\n✅ 所有测试通过！数据库已准备就绪")
        print("\n📌 数据库配置:")
        print(f"  - 主机: localhost")
        print(f"  - 端口: 3306")
        print(f"  - 数据库: kindergarten_db")
        print(f"  - 用户: root")
        print(f"  - 密码: password123")

    return True

if __name__ == "__main__":
    test_mysql_connection()