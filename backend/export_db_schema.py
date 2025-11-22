"""
导出 MySQL 数据库结构为 Markdown 文档（使用 pymysql）
"""
import pymysql
from pathlib import Path
from datetime import datetime


def export_mysql_schema():
    """导出 MySQL 数据库结构"""

    # MySQL 连接配置
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'password123',
        'database': 'kindergarten_ai',
        'charset': 'utf8mb4'
    }

    print(f"📊 正在连接数据库: {db_config['database']}")

    # 连接数据库
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()

    try:
        # 获取所有表
        cursor.execute(
            f"SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA = '{db_config['database']}' ORDER BY TABLE_NAME"
        )
        tables = [row[0] for row in cursor.fetchall()]

        print(f"✅ 找到 {len(tables)} 个表")

        # 生成 Markdown 内容
        md_lines = [
            "# 智慧幼教 AI 评估系统 - 数据库结构文档\n",
            f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
            f"**数据库**: {db_config['database']}\n",
            f"**主机**: {db_config['host']}\n",
            f"**表数量**: {len(tables)}\n",
            "---\n",
            "## 目录\n"
        ]

        # 添加目录
        for i, table_name in enumerate(tables, 1):
            md_lines.append(f"{i}. [{table_name}](#{table_name})")

        md_lines.append("\n---\n")

        # 遍历每个表
        for table_name in tables:
            print(f"📋 处理表: {table_name}")

            md_lines.append(f"\n## {table_name}\n")

            # 获取表的列信息
            cursor.execute(f"""
                SELECT
                    COLUMN_NAME,
                    DATA_TYPE,
                    COLUMN_TYPE,
                    IS_NULLABLE,
                    COLUMN_DEFAULT,
                    COLUMN_KEY,
                    EXTRA,
                    COLUMN_COMMENT
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = '{db_config['database']}' AND TABLE_NAME = '{table_name}'
                ORDER BY ORDINAL_POSITION
            """)
            columns = cursor.fetchall()

            # 获取表注释
            cursor.execute(f"""
                SELECT TABLE_COMMENT
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = '{db_config['database']}' AND TABLE_NAME = '{table_name}'
            """)
            table_comment_row = cursor.fetchone()
            if table_comment_row and table_comment_row[0]:
                md_lines.append(f"**说明**: {table_comment_row[0]}\n")

            # 统计信息
            primary_keys = [col[0] for col in columns if col[5] == 'PRI']
            md_lines.append(f"**列数**: {len(columns)} | **主键**: {', '.join(primary_keys) if primary_keys else '无'}\n")

            # 列信息表格
            md_lines.append("\n### 列信息\n")
            md_lines.append("| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |")
            md_lines.append("|------|------|------|--------|-----|------|------|")

            for col in columns:
                col_name, data_type, col_type, nullable, default, key, extra, comment = col

                # 标记主键
                col_name_display = f"🔑 {col_name}" if key == 'PRI' else col_name

                # 可空标记
                nullable_mark = '✅' if nullable == 'YES' else '❌'

                # 默认值
                default_val = str(default) if default is not None else ''

                # 键类型
                key_type = key if key else ''

                # 额外信息
                extra_info = extra if extra else ''

                # 注释
                col_comment = comment if comment else ''

                md_lines.append(
                    f"| {col_name_display} | {col_type} | {nullable_mark} | {default_val} | {key_type} | {extra_info} | {col_comment} |"
                )

            # 获取外键信息
            cursor.execute(f"""
                SELECT
                    COLUMN_NAME,
                    REFERENCED_TABLE_NAME,
                    REFERENCED_COLUMN_NAME
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = '{db_config['database']}'
                AND TABLE_NAME = '{table_name}'
                AND REFERENCED_TABLE_NAME IS NOT NULL
            """)
            foreign_keys = cursor.fetchall()

            if foreign_keys:
                md_lines.append("\n### 外键约束\n")
                md_lines.append("| 列名 | 引用表 | 引用列 |")
                md_lines.append("|------|--------|--------|")

                for fk in foreign_keys:
                    col_name, ref_table, ref_col = fk
                    md_lines.append(f"| {col_name} | {ref_table} | {ref_col} |")

            # 获取索引信息
            cursor.execute(f"""
                SELECT
                    INDEX_NAME,
                    GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX),
                    NON_UNIQUE,
                    INDEX_TYPE
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = '{db_config['database']}' AND TABLE_NAME = '{table_name}'
                GROUP BY INDEX_NAME, NON_UNIQUE, INDEX_TYPE
            """)
            indexes = cursor.fetchall()

            if indexes:
                md_lines.append("\n### 索引\n")
                md_lines.append("| 索引名 | 列 | 唯一 | 类型 |")
                md_lines.append("|--------|-----|------|------|")

                for idx in indexes:
                    idx_name, cols, non_unique, idx_type = idx
                    unique_mark = '' if non_unique else '✓'
                    md_lines.append(f"| {idx_name} | {cols} | {unique_mark} | {idx_type} |")

            # 获取建表语句
            cursor.execute(f"SHOW CREATE TABLE {table_name}")
            create_sql_row = cursor.fetchone()
            if create_sql_row and len(create_sql_row) > 1:
                md_lines.append("\n### 建表语句\n")
                md_lines.append("```sql")
                md_lines.append(create_sql_row[1])
                md_lines.append("```\n")

            md_lines.append("\n---\n")

    finally:
        cursor.close()
        conn.close()

    # 写入文件
    output_path = Path(__file__).parent / "DATABASE_SCHEMA.md"
    md_content = '\n'.join(md_lines)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f"\n✅ 数据库结构已导出到: {output_path}")
    print(f"📄 文件大小: {len(md_content)} 字符")

    return output_path


if __name__ == "__main__":
    try:
        output_file = export_mysql_schema()
        print(f"\n🎉 导出成功！")
        print(f"📂 文件路径: {output_file}")
    except Exception as e:
        print(f"\n❌ 导出失败: {e}")
        import traceback
        traceback.print_exc()
