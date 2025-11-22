#!/usr/bin/env python3
"""
检查健康记录表结构
"""
import pymysql

# 数据库连接配置
connection = pymysql.connect(
    host='localhost',
    user='root',
    password='password123',
    database='kindergarten_ai',
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        # 检查表是否存在
        cursor.execute("SHOW TABLES LIKE 'child_health_records'")
        if cursor.fetchone():
            print("✅ child_health_records 表存在")

            # 获取表结构
            cursor.execute("DESCRIBE child_health_records")
            columns = cursor.fetchall()

            print("\n当前表结构：")
            print("-" * 60)
            for col in columns:
                print(f"{col[0]:<25} {col[1]:<20} {col[2]}")

            # 检查缺少的字段
            existing_columns = [col[0] for col in columns]
            required_columns = [
                'head_circumference', 'chest_circumference', 'vision_status',
                'hearing_notes', 'sleep_hours', 'diet_notes', 'exercise_minutes'
            ]

            missing_columns = [col for col in required_columns if col not in existing_columns]

            if missing_columns:
                print(f"\n⚠️ 缺少以下字段: {', '.join(missing_columns)}")
                print("\n正在添加缺失的字段...")

                # 添加缺失的字段
                alter_statements = []

                if 'head_circumference' not in existing_columns:
                    alter_statements.append("ADD COLUMN `head_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '头围（厘米）'")

                if 'chest_circumference' not in existing_columns:
                    alter_statements.append("ADD COLUMN `chest_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '胸围（厘米）'")

                if 'vision_status' not in existing_columns:
                    alter_statements.append("ADD COLUMN `vision_status` VARCHAR(20) DEFAULT NULL COMMENT '视力状态'")

                if 'hearing_notes' not in existing_columns:
                    alter_statements.append("ADD COLUMN `hearing_notes` TEXT DEFAULT NULL COMMENT '听力备注'")

                if 'sleep_hours' not in existing_columns:
                    alter_statements.append("ADD COLUMN `sleep_hours` DECIMAL(3,1) DEFAULT NULL COMMENT '日均睡眠时长（小时）'")

                if 'diet_notes' not in existing_columns:
                    alter_statements.append("ADD COLUMN `diet_notes` TEXT DEFAULT NULL COMMENT '饮食备注'")

                if 'exercise_minutes' not in existing_columns:
                    alter_statements.append("ADD COLUMN `exercise_minutes` INT DEFAULT NULL COMMENT '日均运动时长（分钟）'")

                if alter_statements:
                    alter_sql = f"ALTER TABLE `child_health_records` {', '.join(alter_statements)}"
                    print(f"\n执行SQL: {alter_sql[:100]}...")
                    cursor.execute(alter_sql)
                    connection.commit()
                    print("✅ 字段添加成功！")
            else:
                print("\n✅ 所有必需字段都已存在")

        else:
            print("❌ child_health_records 表不存在")
            print("\n正在创建表...")

            create_sql = """
            CREATE TABLE `child_health_records` (
              `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
              `child_id` INT UNSIGNED NOT NULL,
              `record_date` DATE NOT NULL,
              `height` DECIMAL(5,2) DEFAULT NULL,
              `weight` DECIMAL(5,2) DEFAULT NULL,
              `bmi` DECIMAL(4,2) DEFAULT NULL,
              `head_circumference` DECIMAL(5,2) DEFAULT NULL,
              `chest_circumference` DECIMAL(5,2) DEFAULT NULL,
              `vision_left` VARCHAR(10) DEFAULT NULL,
              `vision_right` VARCHAR(10) DEFAULT NULL,
              `vision_status` VARCHAR(20) DEFAULT NULL,
              `hearing_status` VARCHAR(20) DEFAULT NULL,
              `hearing_notes` TEXT DEFAULT NULL,
              `blood_type` VARCHAR(10) DEFAULT NULL,
              `allergies` TEXT DEFAULT NULL,
              `medical_history` TEXT DEFAULT NULL,
              `vaccinations` JSON DEFAULT NULL,
              `special_needs` TEXT DEFAULT NULL,
              `doctor_notes` TEXT DEFAULT NULL,
              `sleep_hours` DECIMAL(3,1) DEFAULT NULL,
              `diet_notes` TEXT DEFAULT NULL,
              `exercise_minutes` INT DEFAULT NULL,
              `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
              `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
              PRIMARY KEY (`id`),
              KEY `idx_child_id` (`child_id`),
              KEY `idx_record_date` (`record_date`),
              CONSTRAINT `fk_health_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
            cursor.execute(create_sql)
            connection.commit()
            print("✅ 表创建成功！")

finally:
    connection.close()

print("\n✅ 数据库更新完成，现在可以正常使用健康记录功能了！")