#!/usr/bin/env python
"""
更新数据库表结构：添加观察记录的新字段
"""
import sys
sys.path.append('.')

from app.db.database import engine
from sqlmodel import Session, text

def update_observation_records_table():
    """为observation_records表添加新字段"""

    with Session(engine) as session:
        try:
            # MySQL版本的添加字段语句（不支持IF NOT EXISTS）
            alter_statements = [
                # 添加分类字段
                ("category", "ALTER TABLE observation_records ADD COLUMN category VARCHAR(50)"),

                # 添加AI分析字段
                ("ai_analysis", "ALTER TABLE observation_records ADD COLUMN ai_analysis TEXT"),

                # 添加点赞数
                ("likes_count", "ALTER TABLE observation_records ADD COLUMN likes_count INT DEFAULT 0"),

                # 添加评论数
                ("comments_count", "ALTER TABLE observation_records ADD COLUMN comments_count INT DEFAULT 0"),

                # 添加媒体URLs JSON字段
                ("media_urls", "ALTER TABLE observation_records ADD COLUMN media_urls JSON")
            ]

            for column_name, statement in alter_statements:
                try:
                    # 先检查字段是否存在
                    check_sql = text(f"""
                        SELECT COUNT(*)
                        FROM information_schema.columns
                        WHERE table_schema = DATABASE()
                        AND table_name = 'observation_records'
                        AND column_name = '{column_name}'
                    """)
                    exists = session.exec(check_sql).first()[0] > 0

                    if not exists:
                        session.exec(text(statement))
                        print(f"✅ 添加字段成功: {column_name}")
                    else:
                        print(f"⚠️ 字段已存在: {column_name}")

                except Exception as e:
                    print(f"❌ 添加字段失败 {column_name}: {e}")

            session.commit()
            print("\n✅ 数据库表结构更新成功！")

            # 验证新字段
            result = session.exec(text("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name = 'observation_records'
                AND column_name IN ('category', 'ai_analysis', 'likes_count', 'comments_count', 'media_urls')
                ORDER BY column_name
            """)).all()

            print("\n新增字段验证:")
            for col_name, data_type in result:
                print(f"  - {col_name}: {data_type}")

        except Exception as e:
            print(f"❌ 更新失败: {e}")
            session.rollback()

if __name__ == "__main__":
    print("=" * 60)
    print("开始更新observation_records表结构...")
    print("=" * 60)
    update_observation_records_table()