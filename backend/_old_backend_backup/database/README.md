# 数据库创建说明

## 📊 数据表统计

已创建完整的SQL脚本：`/workspace/backend/database/create_all_tables.sql`

### 表结构总览
- **总计**: 58张表（AI表优化后）
- **用户相关**: 8张表
- **幼儿相关**: 7张表
- **班级相关**: 2张表
- **评估相关**: 4张表
- **报告相关**: 7张表
- **观察记录**: 9张表
- **AI相关**: 5张表（优化后，原11张）
- **知识图谱**: 6张表
- **系统相关**: 11张表
- **分析相关**: 6张表

## 🚀 执行方法

### 方法1：命令行执行
```bash
# 进入backend目录
cd /workspace/backend

# 使用MySQL执行（需要先安装MySQL）
mysql -u root -p < database/create_all_tables.sql

# 或者指定数据库
mysql -u root -p kindergarten_db < database/create_all_tables.sql
```

### 方法2：使用Python执行
```python
# backend/scripts/init_database.py
import mysql.connector
from pathlib import Path

def init_database():
    # 数据库连接配置
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'your_password'
    }

    # 连接数据库
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()

    # 读取SQL文件
    sql_file = Path('/workspace/backend/database/create_all_tables.sql')
    sql_content = sql_file.read_text(encoding='utf-8')

    # 分割SQL语句并执行
    statements = sql_content.split(';')
    for statement in statements:
        if statement.strip():
            try:
                cursor.execute(statement)
                print(f"执行成功: {statement[:50]}...")
            except Exception as e:
                print(f"执行失败: {e}")

    conn.commit()
    cursor.close()
    conn.close()
    print("数据库初始化完成！")

if __name__ == '__main__':
    init_database()
```

### 方法3：使用SQLAlchemy执行
```python
# backend/app/db/init_db.py
from sqlalchemy import create_engine, text
from pathlib import Path

DATABASE_URL = "mysql+pymysql://root:password@localhost/kindergarten_db"

def init_database():
    engine = create_engine(DATABASE_URL)

    # 读取SQL文件
    sql_file = Path('/workspace/backend/database/create_all_tables.sql')

    with engine.connect() as conn:
        # 执行SQL脚本
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        # 分割并执行每个语句
        for statement in sql_script.split(';'):
            if statement.strip():
                conn.execute(text(statement))
                conn.commit()

    print("数据库表创建完成！")

if __name__ == '__main__':
    init_database()
```

## 📝 注意事项

### 1. 数据库配置
- 默认使用MySQL/MariaDB
- 字符集：utf8mb4
- 排序规则：utf8mb4_unicode_ci
- 引擎：InnoDB

### 2. AI表优化说明
根据之前的优化建议，AI相关表从11张精简到5张：
- ✅ 保留：ai_chat_sessions, ai_chat_messages, ai_chat_feedback, ai_insights, ai_usage_statistics
- ❌ 移除：ai_knowledge_base（使用ChromaDB向量数据库）
- ❌ 移除：ai_quick_questions（使用配置文件）
- ❌ 合并：resources和attachments合并到messages表的JSON字段

### 3. 外键约束
- 所有外键都设置了ON DELETE CASCADE或ON DELETE SET NULL
- 确保数据一致性

### 4. 索引优化
- 为常用查询字段创建索引
- 复合索引用于多字段查询
- UNIQUE约束防止数据重复

### 5. 触发器
- 自动更新班级人数
- 可根据需要添加更多业务触发器

## 🔧 后续步骤

### 1. 验证表结构
```sql
-- 查看所有表
SHOW TABLES;

-- 查看表数量
SELECT COUNT(*) FROM information_schema.tables
WHERE table_schema = 'kindergarten_db';

-- 查看特定表结构
DESCRIBE users;
DESCRIBE children;
DESCRIBE ai_chat_sessions;
```

### 2. 创建测试数据
```sql
-- 创建测试用户
INSERT INTO users (id, username, password_hash, full_name, role)
VALUES
('teacher1', 'teacher1', 'hash_here', '王老师', 'teacher'),
('parent1', 'parent1', 'hash_here', '李家长', 'parent');

-- 创建测试班级
INSERT INTO classes (name, grade, teacher_id)
VALUES
('小一班', '小班', 'teacher1'),
('中二班', '中班', 'teacher1');

-- 创建测试幼儿
INSERT INTO children (name, gender, birth_date, class_id)
VALUES
('小明', 'male', '2020-03-15', 1),
('小红', 'female', '2019-08-20', 1);
```

### 3. 性能优化建议
- 考虑为大表添加分区
- 定期分析和优化索引
- 设置合适的缓存策略
- 监控慢查询并优化

## 📈 迁移策略

如果从旧数据库迁移：

```python
# backend/scripts/migrate_data.py
def migrate_from_old_db():
    """从旧数据库迁移数据"""
    # 1. 备份旧数据
    # 2. 转换数据格式
    # 3. 导入新表
    # 4. 验证数据完整性
    pass
```

## ✅ 完成标志

执行成功后，应该看到：
- 58张表成功创建
- 没有错误信息
- 可以正常查询表结构

## 🆘 常见问题

### Q: 数据库不存在
A: 先创建数据库：
```sql
CREATE DATABASE IF NOT EXISTS kindergarten_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### Q: 权限不足
A: 使用root用户或赋予适当权限：
```sql
GRANT ALL PRIVILEGES ON kindergarten_db.* TO 'your_user'@'localhost';
```

### Q: 字符集问题
A: 确保MySQL配置文件中设置：
```ini
[mysqld]
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci
```

---
*创建时间: 2024-11-10*
*作者: 后端开发团队*