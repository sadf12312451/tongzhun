"""
数据库迁移脚本 - 扩展支持所有前端功能
迁移现有数据并创建新表结构
"""

import sqlite3
from datetime import datetime, timedelta
import json
import hashlib
import random
from typing import List, Dict, Any

class DatabaseMigration:
    def __init__(self, db_path: str = 'kindergarten.db'):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        # 暂时禁用外键约束，最后再启用
        self.conn.execute('PRAGMA foreign_keys = OFF')

    def backup_existing_data(self):
        """备份现有数据"""
        print("📦 备份现有数据...")

        # 备份 children 表数据
        self.cursor.execute("SELECT * FROM children")
        self.existing_children = self.cursor.fetchall()

        # 备份 assessments 表数据
        self.cursor.execute("SELECT * FROM assessments")
        self.existing_assessments = self.cursor.fetchall()

        # 备份 reports 表数据
        self.cursor.execute("SELECT * FROM reports")
        self.existing_reports = self.cursor.fetchall()

        print(f"  ✓ 备份了 {len(self.existing_children)} 个幼儿记录")
        print(f"  ✓ 备份了 {len(self.existing_assessments)} 个评估记录")
        print(f"  ✓ 备份了 {len(self.existing_reports)} 个报告记录")

    def create_user_tables(self):
        """创建用户相关表"""
        print("\n👤 创建用户相关表...")

        # 用户表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(50) PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(100),
                role VARCHAR(20) NOT NULL CHECK(role IN ('teacher', 'parent', 'admin')),
                avatar_url VARCHAR(255),
                status VARCHAR(20) DEFAULT 'active' CHECK(status IN ('active', 'inactive')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 班级表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(50) NOT NULL,
                grade VARCHAR(20),
                academic_year VARCHAR(20),
                status VARCHAR(20) DEFAULT 'active' CHECK(status IN ('active', 'inactive')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 教师信息表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id VARCHAR(50) UNIQUE,
                employee_id VARCHAR(50) UNIQUE,
                class_id INTEGER,
                position VARCHAR(50),
                work_start_date DATE,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (class_id) REFERENCES classes(id)
            )
        ''')

        # 家长信息表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS parents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id VARCHAR(50) UNIQUE,
                relationship VARCHAR(20),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        print("  ✓ 创建了 users 表")
        print("  ✓ 创建了 classes 表")
        print("  ✓ 创建了 teachers 表")
        print("  ✓ 创建了 parents 表")

    def migrate_children_table(self):
        """迁移并扩展幼儿表"""
        print("\n👶 迁移幼儿相关表...")

        # 重命名旧表
        self.cursor.execute("ALTER TABLE children RENAME TO children_old")

        # 创建新的幼儿表
        self.cursor.execute('''
            CREATE TABLE children (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(50) NOT NULL,
                gender VARCHAR(10) NOT NULL CHECK(gender IN ('male', 'female')),
                birth_date DATE NOT NULL,
                age_months INTEGER,
                class_id INTEGER,
                enrollment_date DATE,
                status VARCHAR(20) DEFAULT 'active' CHECK(status IN ('active', 'graduated', 'transferred')),
                photo_url VARCHAR(255),
                height FLOAT,
                weight FLOAT,
                parent_phone VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (class_id) REFERENCES classes(id)
            )
        ''')

        # 创建家长-幼儿关系表
        self.cursor.execute('''
            CREATE TABLE parent_child (
                parent_id INTEGER,
                child_id INTEGER,
                is_primary BOOLEAN DEFAULT 0,
                PRIMARY KEY (parent_id, child_id),
                FOREIGN KEY (parent_id) REFERENCES parents(id),
                FOREIGN KEY (child_id) REFERENCES children(id)
            )
        ''')

        print("  ✓ 创建了新的 children 表")
        print("  ✓ 创建了 parent_child 关系表")

    def migrate_assessment_tables(self):
        """迁移并扩展评估表"""
        print("\n📊 迁移评估相关表...")

        # 重命名旧表
        self.cursor.execute("ALTER TABLE assessments RENAME TO assessments_old")

        # 创建新的评估表
        self.cursor.execute('''
            CREATE TABLE assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                child_id INTEGER NOT NULL,
                evaluator_id VARCHAR(50),
                assessment_date DATE DEFAULT CURRENT_DATE,
                assessment_type VARCHAR(20) NOT NULL CHECK(assessment_type IN ('monthly', 'quarterly', 'special')),
                status VARCHAR(20) DEFAULT 'draft' CHECK(status IN ('draft', 'completed')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id),
                FOREIGN KEY (evaluator_id) REFERENCES users(id)
            )
        ''')

        # 创建评估详情表
        self.cursor.execute('''
            CREATE TABLE assessment_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assessment_id INTEGER NOT NULL,
                domain VARCHAR(20) NOT NULL CHECK(domain IN ('health', 'language', 'social', 'science', 'art')),
                score DECIMAL(5,2) NOT NULL,
                level VARCHAR(20) CHECK(level IN ('excellent', 'good', 'normal', 'attention')),
                observation TEXT,
                suggestions TEXT,
                FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
                UNIQUE(assessment_id, domain)
            )
        ''')

        # 创建评估标准表
        self.cursor.execute('''
            CREATE TABLE assessment_criteria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain VARCHAR(20) NOT NULL,
                age_group VARCHAR(20) NOT NULL,
                criterion_name VARCHAR(100) NOT NULL,
                criterion_description TEXT,
                max_score INTEGER DEFAULT 100,
                policy_reference VARCHAR(255)
            )
        ''')

        print("  ✓ 创建了新的 assessments 表")
        print("  ✓ 创建了 assessment_details 表")
        print("  ✓ 创建了 assessment_criteria 表")

    def migrate_report_tables(self):
        """迁移并扩展报告表"""
        print("\n📄 迁移报告相关表...")

        # 重命名旧表
        self.cursor.execute("ALTER TABLE reports RENAME TO reports_old")

        # 创建新的报告表
        self.cursor.execute('''
            CREATE TABLE reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_no VARCHAR(50) UNIQUE,
                child_id INTEGER NOT NULL,
                report_type VARCHAR(20) NOT NULL CHECK(report_type IN ('monthly', 'quarterly', 'yearly', 'ai_generated')),
                title VARCHAR(200) NOT NULL,
                content JSON,
                ai_insights TEXT,
                ai_model VARCHAR(50),
                accuracy_score DECIMAL(5,2),
                evaluator_id VARCHAR(50),
                status VARCHAR(20) DEFAULT 'draft' CHECK(status IN ('draft', 'completed', 'published')),
                file_path VARCHAR(255),
                published_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id),
                FOREIGN KEY (evaluator_id) REFERENCES users(id)
            )
        ''')

        # 创建报告附件表
        self.cursor.execute('''
            CREATE TABLE report_attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                file_type VARCHAR(20) NOT NULL CHECK(file_type IN ('pdf', 'word', 'image')),
                file_url VARCHAR(255) NOT NULL,
                file_size INTEGER,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE
            )
        ''')

        print("  ✓ 创建了新的 reports 表")
        print("  ✓ 创建了 report_attachments 表")

    def create_growth_record_tables(self):
        """创建成长记录相关表"""
        print("\n📈 创建成长记录相关表...")

        # 成长记录表
        self.cursor.execute('''
            CREATE TABLE growth_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                child_id INTEGER NOT NULL,
                recorder_id VARCHAR(50) NOT NULL,
                record_type VARCHAR(20) NOT NULL CHECK(record_type IN ('milestone', 'daily', 'health', 'skill')),
                title VARCHAR(200) NOT NULL,
                content TEXT NOT NULL,
                category VARCHAR(50),
                record_date DATE NOT NULL,
                is_public BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id),
                FOREIGN KEY (recorder_id) REFERENCES users(id)
            )
        ''')

        # 记录媒体表
        self.cursor.execute('''
            CREATE TABLE record_media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                media_type VARCHAR(20) NOT NULL CHECK(media_type IN ('image', 'video', 'audio')),
                media_url VARCHAR(255) NOT NULL,
                thumbnail_url VARCHAR(255),
                file_size INTEGER,
                duration INTEGER,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (record_id) REFERENCES growth_records(id) ON DELETE CASCADE
            )
        ''')

        # 记录标签表
        self.cursor.execute('''
            CREATE TABLE record_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                tag_name VARCHAR(50) NOT NULL,
                FOREIGN KEY (record_id) REFERENCES growth_records(id) ON DELETE CASCADE,
                UNIQUE(record_id, tag_name)
            )
        ''')

        # 记录互动表
        self.cursor.execute('''
            CREATE TABLE record_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                user_id VARCHAR(50) NOT NULL,
                interaction_type VARCHAR(20) NOT NULL CHECK(interaction_type IN ('like', 'comment')),
                comment_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (record_id) REFERENCES growth_records(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        print("  ✓ 创建了 growth_records 表")
        print("  ✓ 创建了 record_media 表")
        print("  ✓ 创建了 record_tags 表")
        print("  ✓ 创建了 record_interactions 表")

    def create_knowledge_graph_tables(self):
        """创建知识图谱相关表"""
        print("\n🔗 创建知识图谱相关表...")

        # 知识图谱实体表
        self.cursor.execute('''
            CREATE TABLE kg_entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_name VARCHAR(100) NOT NULL,
                entity_type VARCHAR(50) NOT NULL,
                description TEXT,
                properties JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 知识图谱关系表
        self.cursor.execute('''
            CREATE TABLE kg_relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_entity_id INTEGER NOT NULL,
                target_entity_id INTEGER NOT NULL,
                relationship_type VARCHAR(50) NOT NULL,
                properties JSON,
                weight DECIMAL(3,2) DEFAULT 1.0,
                FOREIGN KEY (source_entity_id) REFERENCES kg_entities(id),
                FOREIGN KEY (target_entity_id) REFERENCES kg_entities(id)
            )
        ''')

        # 政策文档表
        self.cursor.execute('''
            CREATE TABLE policy_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_name VARCHAR(200) NOT NULL,
                doc_type VARCHAR(50),
                doc_url VARCHAR(255),
                summary TEXT,
                vector_data JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        print("  ✓ 创建了 kg_entities 表")
        print("  ✓ 创建了 kg_relationships 表")
        print("  ✓ 创建了 policy_documents 表")

    def create_statistics_table(self):
        """创建统计数据表"""
        print("\n📊 创建统计数据表...")

        self.cursor.execute('''
            CREATE TABLE daily_statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stat_date DATE NOT NULL,
                class_id INTEGER,
                child_id INTEGER,
                attendance_rate DECIMAL(5,2),
                assessment_count INTEGER,
                record_count INTEGER,
                avg_health_score DECIMAL(5,2),
                avg_language_score DECIMAL(5,2),
                avg_social_score DECIMAL(5,2),
                avg_science_score DECIMAL(5,2),
                avg_art_score DECIMAL(5,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(stat_date, class_id, child_id)
            )
        ''')

        print("  ✓ 创建了 daily_statistics 表")

    def create_ml_tables(self):
        """创建机器学习相关表"""
        print("\n🤖 创建机器学习相关表...")

        # ML预测结果表
        self.cursor.execute('''
            CREATE TABLE ml_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                child_id INTEGER NOT NULL,
                model_type VARCHAR(50) NOT NULL,
                prediction_data JSON NOT NULL,
                confidence DECIMAL(5,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id)
            )
        ''')

        # ML异常检测表
        self.cursor.execute('''
            CREATE TABLE ml_anomalies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                child_id INTEGER NOT NULL,
                anomaly_type VARCHAR(50) NOT NULL,
                severity VARCHAR(20) CHECK(severity IN ('low', 'medium', 'high')),
                description TEXT,
                suggestions JSON,
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id)
            )
        ''')

        print("  ✓ 创建了 ml_predictions 表")
        print("  ✓ 创建了 ml_anomalies 表")

    def migrate_existing_data(self):
        """迁移现有数据到新表"""
        print("\n🔄 迁移现有数据...")

        # 1. 先创建班级
        classes = ['小班一班', '小班二班', '中班一班', '中班二班', '大班一班', '大班二班']
        class_mapping = {}
        for class_name in classes:
            grade = '小班' if '小班' in class_name else '中班' if '中班' in class_name else '大班'
            self.cursor.execute('''
                INSERT INTO classes (name, grade, academic_year)
                VALUES (?, ?, ?)
            ''', (class_name, grade, '2024-2025'))
            class_mapping[class_name] = self.cursor.lastrowid

        # 2. 创建默认用户（教师和家长）
        # 创建教师用户
        teacher_users = [
            ('T001', 'teacher001', '王老师', '13800138001', 'teacher'),
            ('T002', 'teacher002', '李老师', '13800138002', 'teacher'),
            ('T003', 'teacher003', '张老师', '13800138003', 'teacher'),
        ]

        for user_id, username, full_name, phone, role in teacher_users:
            password_hash = hashlib.sha256('password123'.encode()).hexdigest()
            self.cursor.execute('''
                INSERT INTO users (id, username, password_hash, full_name, phone, role)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, username, password_hash, full_name, phone, role))

            # 添加到teachers表
            self.cursor.execute('''
                INSERT INTO teachers (user_id, employee_id, class_id, position)
                VALUES (?, ?, ?, ?)
            ''', (user_id, user_id, list(class_mapping.values())[0], '主班教师'))

        # 3. 迁移children表数据
        for child in self.existing_children:
            # child: (name, gender, age_month, height, weight, class_name, parent_phone, id, created_at, updated_at)
            birth_date = (datetime.now() - timedelta(days=child[2]*30)).strftime('%Y-%m-%d')
            class_id = class_mapping.get(child[5]) if child[5] else class_mapping.get('中班一班')

            self.cursor.execute('''
                INSERT INTO children (id, name, gender, birth_date, age_months, class_id,
                                    enrollment_date, height, weight, parent_phone, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (child[7], child[0], child[1], birth_date, child[2], class_id,
                  '2024-09-01', child[3], child[4], child[6], child[8], child[9]))

        # 4. 为每个幼儿创建家长用户
        for child in self.existing_children:
            parent_id = f"P{child[7]:03d}"
            username = f"parent{child[7]:03d}"
            full_name = f"{child[0]}的家长"
            password_hash = hashlib.sha256('password123'.encode()).hexdigest()

            self.cursor.execute('''
                INSERT INTO users (id, username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (parent_id, username, password_hash, full_name, 'parent'))

            # 添加到parents表
            self.cursor.execute('''
                INSERT INTO parents (user_id, relationship)
                VALUES (?, ?)
            ''', (parent_id, '父亲'))
            parent_db_id = self.cursor.lastrowid

            # 创建parent_child关系
            self.cursor.execute('''
                INSERT INTO parent_child (parent_id, child_id, is_primary)
                VALUES (?, ?, ?)
            ''', (parent_db_id, child[7], 1))

        # 5. 迁移assessments表数据
        for assessment in self.existing_assessments:
            # assessment: (child_id, health_score, language_score, social_score, science_score, art_score,
            #             dq_score, assessment_type, evaluator, notes, id, created_at, ...)
            self.cursor.execute('''
                INSERT INTO assessments (id, child_id, evaluator_id, assessment_type, status, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (assessment[10], assessment[0], 'T001', assessment[7], 'completed',
                  assessment[9], assessment[11]))

            # 迁移评估详情
            domains = [
                ('health', assessment[1] * 20),  # 转换为0-100分数
                ('language', assessment[2] * 20),
                ('social', assessment[3] * 20),
                ('science', assessment[4] * 20),
                ('art', assessment[5] * 20)
            ]

            for domain, score in domains:
                level = 'excellent' if score >= 90 else 'good' if score >= 75 else 'normal' if score >= 60 else 'attention'
                self.cursor.execute('''
                    INSERT INTO assessment_details (assessment_id, domain, score, level)
                    VALUES (?, ?, ?, ?)
                ''', (assessment[10], domain, score, level))

        # 6. 迁移reports表数据
        for report in self.existing_reports:
            # report: (child_id, assessment_id, report_type, format, title, content, summary, id, file_path, created_at)
            report_no = f"R{datetime.now().strftime('%Y%m%d')}{report[7]:04d}"
            self.cursor.execute('''
                INSERT INTO reports (id, report_no, child_id, report_type, title,
                                   content, file_path, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (report[7], report_no, report[0], 'ai_generated' if 'intelligent' in report[2] else report[2],
                  report[4], report[5], report[8], 'completed', report[9]))

        print(f"  ✓ 迁移了 {len(self.existing_children)} 个幼儿记录")
        print(f"  ✓ 迁移了 {len(self.existing_assessments)} 个评估记录")
        print(f"  ✓ 迁移了 {len(self.existing_reports)} 个报告记录")
        print(f"  ✓ 创建了 {len(teacher_users)} 个教师账户")
        print(f"  ✓ 创建了 {len(self.existing_children)} 个家长账户")

    def add_sample_data(self):
        """添加示例数据"""
        print("\n📝 添加示例数据...")

        # 添加一些成长记录
        growth_records = [
            (1, 'T001', 'milestone', '第一次独立穿衣服', '今天早上小明第一次完全独立穿好了衣服，包括扣扣子和拉拉链', '生活自理', '2024-11-08'),
            (1, 'P001', 'daily', '今天很开心', '在家里主动帮妈妈收拾玩具，表现很棒', '生活习惯', '2024-11-07'),
            (2, 'T001', 'skill', '数字认知进步', '能够准确认识1-20的数字，并能进行简单的加减法', '认知发展', '2024-11-06'),
        ]

        for record in growth_records:
            self.cursor.execute('''
                INSERT INTO growth_records (child_id, recorder_id, record_type, title, content, category, record_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', record)

            # 添加标签
            tags = ['成长记录', '重要里程碑'] if record[2] == 'milestone' else ['日常观察']
            record_id = self.cursor.lastrowid
            for tag in tags:
                self.cursor.execute('''
                    INSERT INTO record_tags (record_id, tag_name)
                    VALUES (?, ?)
                ''', (record_id, tag))

        # 添加知识图谱数据
        entities = [
            ('健康领域', 'domain', '幼儿身体健康和动作发展'),
            ('语言领域', 'domain', '幼儿语言学习与沟通'),
            ('社会领域', 'domain', '幼儿社会性发展'),
            ('科学领域', 'domain', '幼儿科学认知与探索'),
            ('艺术领域', 'domain', '幼儿艺术感知与创造'),
            ('3-4岁', 'age_group', '小班年龄段'),
            ('4-5岁', 'age_group', '中班年龄段'),
            ('5-6岁', 'age_group', '大班年龄段'),
        ]

        entity_ids = {}
        for name, etype, desc in entities:
            self.cursor.execute('''
                INSERT INTO kg_entities (entity_name, entity_type, description)
                VALUES (?, ?, ?)
            ''', (name, etype, desc))
            entity_ids[name] = self.cursor.lastrowid

        # 添加关系
        relationships = [
            ('3-4岁', '健康领域', '适用于', 0.9),
            ('3-4岁', '语言领域', '适用于', 0.9),
            ('4-5岁', '健康领域', '适用于', 1.0),
            ('4-5岁', '语言领域', '适用于', 1.0),
        ]

        for source, target, rel_type, weight in relationships:
            if source in entity_ids and target in entity_ids:
                self.cursor.execute('''
                    INSERT INTO kg_relationships (source_entity_id, target_entity_id, relationship_type, weight)
                    VALUES (?, ?, ?, ?)
                ''', (entity_ids[source], entity_ids[target], rel_type, weight))

        # 添加政策文档
        policies = [
            ('3-6岁儿童学习与发展指南', '国家标准', '教育部颁布的幼儿发展指导文件'),
            ('0-6岁儿童发育行为评估表', '行业标准', 'WS/T 580-2017 标准'),
        ]

        for doc_name, doc_type, summary in policies:
            self.cursor.execute('''
                INSERT INTO policy_documents (doc_name, doc_type, summary)
                VALUES (?, ?, ?)
            ''', (doc_name, doc_type, summary))

        # 添加统计数据
        today = datetime.now().strftime('%Y-%m-%d')
        for child_id in range(1, 4):
            self.cursor.execute('''
                INSERT OR IGNORE INTO daily_statistics
                (stat_date, child_id, attendance_rate, assessment_count, record_count,
                 avg_health_score, avg_language_score, avg_social_score, avg_science_score, avg_art_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (today, child_id, 95.5, 2, 3, 85, 82, 78, 88, 90))

        print("  ✓ 添加了成长记录示例")
        print("  ✓ 添加了知识图谱实体和关系")
        print("  ✓ 添加了政策文档记录")
        print("  ✓ 添加了今日统计数据")

    def cleanup_old_tables(self):
        """清理旧表"""
        print("\n🗑️ 清理旧表...")

        self.cursor.execute("DROP TABLE IF EXISTS children_old")
        self.cursor.execute("DROP TABLE IF EXISTS assessments_old")
        self.cursor.execute("DROP TABLE IF EXISTS reports_old")

        print("  ✓ 清理完成")

    def create_indexes(self):
        """创建索引优化查询性能"""
        print("\n🚀 创建索引...")

        indexes = [
            "CREATE INDEX idx_children_class ON children(class_id)",
            "CREATE INDEX idx_assessments_child ON assessments(child_id)",
            "CREATE INDEX idx_assessments_date ON assessments(assessment_date)",
            "CREATE INDEX idx_reports_child ON reports(child_id)",
            "CREATE INDEX idx_growth_records_child ON growth_records(child_id)",
            "CREATE INDEX idx_growth_records_date ON growth_records(record_date)",
            "CREATE INDEX idx_parent_child_child ON parent_child(child_id)",
            "CREATE INDEX idx_parent_child_parent ON parent_child(parent_id)",
            "CREATE INDEX idx_daily_statistics_date ON daily_statistics(stat_date)",
        ]

        for index in indexes:
            try:
                self.cursor.execute(index)
                print(f"  ✓ {index.split('CREATE INDEX ')[1].split(' ON')[0]}")
            except sqlite3.OperationalError:
                pass  # 索引已存在

    def run_migration(self):
        """执行完整迁移"""
        print("\n" + "="*60)
        print("🚀 开始数据库迁移")
        print("="*60)

        try:
            # 备份现有数据
            self.backup_existing_data()

            # 创建新表
            self.create_user_tables()
            self.migrate_children_table()
            self.migrate_assessment_tables()
            self.migrate_report_tables()
            self.create_growth_record_tables()
            self.create_knowledge_graph_tables()
            self.create_statistics_table()
            self.create_ml_tables()

            # 迁移数据
            self.migrate_existing_data()

            # 添加示例数据
            self.add_sample_data()

            # 清理旧表
            self.cleanup_old_tables()

            # 创建索引
            self.create_indexes()

            # 重新启用外键约束
            self.conn.execute('PRAGMA foreign_keys = ON')

            # 提交事务
            self.conn.commit()

            print("\n" + "="*60)
            print("✅ 数据库迁移成功完成！")
            print("="*60)

            # 打印统计信息
            self.print_statistics()

        except Exception as e:
            print(f"\n❌ 迁移失败: {e}")
            self.conn.rollback()
            raise
        finally:
            self.conn.close()

    def print_statistics(self):
        """打印迁移后的统计信息"""
        print("\n📊 数据库统计:")

        tables = [
            'users', 'classes', 'teachers', 'parents', 'children',
            'assessments', 'assessment_details', 'reports',
            'growth_records', 'kg_entities', 'kg_relationships'
        ]

        for table in tables:
            self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = self.cursor.fetchone()[0]
            print(f"  • {table:20} : {count:5} 条记录")

        print("\n👤 用户账号信息:")
        print("  • 教师账号: teacher001, teacher002, teacher003")
        print("  • 家长账号: parent001, parent002, parent003, ...")
        print("  • 默认密码: password123")


if __name__ == "__main__":
    migration = DatabaseMigration()
    migration.run_migration()