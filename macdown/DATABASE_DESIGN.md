# 数据库设计文档

基于前端需求的完整数据库表结构设计

## 一、用户相关表

### 1. users (用户表)
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('teacher', 'parent', 'admin')),
    email VARCHAR(100),
    phone VARCHAR(20),
    avatar VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. user_settings (用户设置表)
```sql
CREATE TABLE user_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    notification_assessment BOOLEAN DEFAULT true,
    notification_report BOOLEAN DEFAULT true,
    notification_system BOOLEAN DEFAULT false,
    theme VARCHAR(20) DEFAULT 'purple',
    font_size VARCHAR(10) DEFAULT 'standard',
    auto_save BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 二、班级和幼儿相关表

### 3. classes (班级表)
```sql
CREATE TABLE classes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    grade VARCHAR(20) NOT NULL, -- 大班/中班/小班
    teacher_id INTEGER REFERENCES users(id),
    school_year VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4. children (幼儿表)
```sql
CREATE TABLE children (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL CHECK (gender IN ('male', 'female')),
    birth_date DATE NOT NULL,
    age_months INTEGER GENERATED ALWAYS AS (
        EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date)) * 12 +
        EXTRACT(MONTH FROM AGE(CURRENT_DATE, birth_date))
    ) STORED,
    class_id INTEGER REFERENCES classes(id),
    enrollment_date DATE,
    health_status VARCHAR(20) DEFAULT 'healthy',
    notes TEXT,
    avatar VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5. parent_child_relations (家长-幼儿关系表)
```sql
CREATE TABLE parent_child_relations (
    id SERIAL PRIMARY KEY,
    parent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    child_id INTEGER REFERENCES children(id) ON DELETE CASCADE,
    relationship VARCHAR(20) DEFAULT 'parent', -- father/mother/guardian
    is_primary BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(parent_id, child_id)
);
```

## 三、评估相关表

### 6. assessments (评估表)
```sql
CREATE TABLE assessments (
    id SERIAL PRIMARY KEY,
    child_id INTEGER REFERENCES children(id) ON DELETE CASCADE,
    assessor_id INTEGER REFERENCES users(id),
    assessment_type VARCHAR(50) NOT NULL,
    assessment_date DATE DEFAULT CURRENT_DATE,
    status VARCHAR(20) DEFAULT 'draft', -- draft/completed/reviewed
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 7. assessment_domains (评估领域得分表)
```sql
CREATE TABLE assessment_domains (
    id SERIAL PRIMARY KEY,
    assessment_id INTEGER REFERENCES assessments(id) ON DELETE CASCADE,
    domain_name VARCHAR(50) NOT NULL, -- health/language/social/science/art
    score DECIMAL(5,2) NOT NULL CHECK (score >= 0 AND score <= 100),
    level VARCHAR(20), -- excellent/good/average/below_average
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 8. assessment_items (评估项目明细表)
```sql
CREATE TABLE assessment_items (
    id SERIAL PRIMARY KEY,
    assessment_id INTEGER REFERENCES assessments(id) ON DELETE CASCADE,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(200) NOT NULL,
    domain VARCHAR(50) NOT NULL,
    result VARCHAR(20), -- yes/no/partial
    score DECIMAL(5,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 四、报告相关表

### 9. reports (报告表)
```sql
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    child_id INTEGER REFERENCES children(id) ON DELETE CASCADE,
    report_type VARCHAR(50) NOT NULL, -- monthly/semester/annual/ai
    title VARCHAR(200) NOT NULL,
    status VARCHAR(20) DEFAULT 'draft', -- draft/completed/published
    evaluator_id INTEGER REFERENCES users(id),
    evaluator_type VARCHAR(20) DEFAULT 'human', -- human/ai
    report_date DATE DEFAULT CURRENT_DATE,
    content TEXT,
    ai_insights TEXT,
    resources JSON, -- 相关资源链接
    file_path VARCHAR(255), -- 生成的PDF路径
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 10. report_domains (报告领域数据表)
```sql
CREATE TABLE report_domains (
    id SERIAL PRIMARY KEY,
    report_id INTEGER REFERENCES reports(id) ON DELETE CASCADE,
    domain_name VARCHAR(50) NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    trend VARCHAR(10), -- up/down/stable
    analysis TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 五、观察记录相关表

### 11. observation_records (观察记录表)
```sql
CREATE TABLE observation_records (
    id SERIAL PRIMARY KEY,
    child_id INTEGER REFERENCES children(id) ON DELETE CASCADE,
    observer_id INTEGER REFERENCES users(id),
    record_type VARCHAR(50) NOT NULL, -- photo/text/voice/behavior
    title VARCHAR(200),
    content TEXT NOT NULL,
    category VARCHAR(50),
    tags TEXT[], -- PostgreSQL数组类型
    ai_analysis JSON,
    likes_count INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 12. record_media (记录媒体表)
```sql
CREATE TABLE record_media (
    id SERIAL PRIMARY KEY,
    record_id INTEGER REFERENCES observation_records(id) ON DELETE CASCADE,
    media_type VARCHAR(20) NOT NULL, -- image/video/audio
    url VARCHAR(255) NOT NULL,
    filename VARCHAR(255),
    file_size INTEGER,
    duration INTEGER, -- 音视频时长(秒)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 13. record_interactions (记录互动表)
```sql
CREATE TABLE record_interactions (
    id SERIAL PRIMARY KEY,
    record_id INTEGER REFERENCES observation_records(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id),
    interaction_type VARCHAR(20) NOT NULL, -- like/comment/share
    comment_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 六、任务和待办相关表

### 14. tasks (任务表)
```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    child_id INTEGER REFERENCES children(id),
    task_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    due_date DATE,
    priority VARCHAR(20) DEFAULT 'normal', -- high/normal/low
    status VARCHAR(20) DEFAULT 'pending', -- pending/in_progress/completed
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 七、数据分析相关表

### 15. class_statistics (班级统计表)
```sql
CREATE TABLE class_statistics (
    id SERIAL PRIMARY KEY,
    class_id INTEGER REFERENCES classes(id),
    stat_date DATE NOT NULL,
    total_children INTEGER,
    avg_score DECIMAL(5,2),
    excellent_rate DECIMAL(5,2),
    attendance_rate DECIMAL(5,2),
    assessment_completion_rate DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(class_id, stat_date)
);
```

### 16. child_development_trends (幼儿发展趋势表)
```sql
CREATE TABLE child_development_trends (
    id SERIAL PRIMARY KEY,
    child_id INTEGER REFERENCES children(id) ON DELETE CASCADE,
    record_date DATE NOT NULL,
    health_score DECIMAL(5,2),
    language_score DECIMAL(5,2),
    social_score DECIMAL(5,2),
    science_score DECIMAL(5,2),
    art_score DECIMAL(5,2),
    overall_score DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(child_id, record_date)
);
```

## 八、知识图谱相关表

### 17. knowledge_entities (知识实体表)
```sql
CREATE TABLE knowledge_entities (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_name VARCHAR(200) NOT NULL,
    domain VARCHAR(50),
    age_range VARCHAR(50),
    description TEXT,
    source VARCHAR(200), -- 来源标准
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 18. knowledge_relations (知识关系表)
```sql
CREATE TABLE knowledge_relations (
    id SERIAL PRIMARY KEY,
    from_entity_id INTEGER REFERENCES knowledge_entities(id),
    to_entity_id INTEGER REFERENCES knowledge_entities(id),
    relation_type VARCHAR(50) NOT NULL,
    relation_name VARCHAR(100),
    weight DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 九、文件管理表

### 19. uploaded_files (上传文件表)
```sql
CREATE TABLE uploaded_files (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    file_type VARCHAR(20) NOT NULL, -- image/document/video/audio
    original_name VARCHAR(255) NOT NULL,
    stored_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    purpose VARCHAR(50), -- avatar/record/report/import
    related_id INTEGER, -- 关联ID
    related_type VARCHAR(50), -- 关联类型
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 十、系统日志表

### 20. activity_logs (活动日志表)
```sql
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action_type VARCHAR(50) NOT NULL,
    action_description TEXT,
    target_type VARCHAR(50),
    target_id INTEGER,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 十一、AI相关表

### 21. ai_conversations (AI对话记录表)
```sql
CREATE TABLE ai_conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    session_id VARCHAR(100),
    message_type VARCHAR(20) NOT NULL, -- user/assistant
    message TEXT NOT NULL,
    context JSON,
    tokens_used INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 22. ai_analysis_results (AI分析结果表)
```sql
CREATE TABLE ai_analysis_results (
    id SERIAL PRIMARY KEY,
    analysis_type VARCHAR(50) NOT NULL,
    target_type VARCHAR(50),
    target_id INTEGER,
    input_data JSON,
    analysis_result JSON,
    confidence_score DECIMAL(3,2),
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 数据库索引建议

```sql
-- 用户相关索引
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);

-- 幼儿相关索引
CREATE INDEX idx_children_class_id ON children(class_id);
CREATE INDEX idx_children_age_months ON children(age_months);

-- 评估相关索引
CREATE INDEX idx_assessments_child_id ON assessments(child_id);
CREATE INDEX idx_assessments_date ON assessments(assessment_date);

-- 报告相关索引
CREATE INDEX idx_reports_child_id ON reports(child_id);
CREATE INDEX idx_reports_type ON reports(report_type);
CREATE INDEX idx_reports_date ON reports(report_date);

-- 记录相关索引
CREATE INDEX idx_records_child_id ON observation_records(child_id);
CREATE INDEX idx_records_created_at ON observation_records(created_at);

-- 任务相关索引
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
```

## 数据库统计

- **表总数**: 22张
- **核心业务表**: 15张
- **辅助功能表**: 7张

## 注意事项

1. 使用PostgreSQL作为主数据库（支持JSON和数组类型）
2. 所有表都包含created_at时间戳
3. 重要表包含updated_at时间戳
4. 使用外键约束保证数据一致性
5. 敏感数据（如密码）需要加密存储
6. 文件存储使用相对路径，便于迁移