# AI相关数据表优化方案

## 原始设计问题
前端汇总中包含11张AI相关表，存在以下问题：
- 表结构过于复杂，增加维护成本
- 部分功能重复，可以合并
- 知识库应使用向量数据库，不需要关系型表
- 某些数据可以作为JSON字段存储

## 精简后的AI表结构（11张→5张）

### ✅ 核心保留表（5张）

#### 1. ai_chat_sessions（聊天会话表）
```sql
CREATE TABLE ai_chat_sessions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    context_type VARCHAR(50),           -- 会话上下文类型
    status VARCHAR(20) DEFAULT 'active', -- active/ended
    message_count INTEGER DEFAULT 0,
    metadata JSON,                      -- 存储额外信息
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user_session (user_id, status)
);
```

#### 2. ai_chat_messages（聊天消息表）
```sql
CREATE TABLE ai_chat_messages (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100) NOT NULL,
    message_id VARCHAR(100) UNIQUE NOT NULL,
    role ENUM('user', 'assistant', 'system') NOT NULL,
    content TEXT NOT NULL,
    -- 将resources和attachments合并为JSON字段
    resources JSON,                     -- 相关资源链接
    attachments JSON,                   -- 附件信息
    parent_message_id VARCHAR(100),     -- 用于重新生成
    tokens_used INTEGER,
    confidence_score DECIMAL(3,2),
    processing_time INTEGER,             -- 毫秒
    is_liked BOOLEAN DEFAULT NULL,      -- 用户反馈（简化）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES ai_chat_sessions(session_id),
    INDEX idx_session_messages (session_id, created_at)
);
```

#### 3. ai_chat_feedback（用户反馈表）
```sql
CREATE TABLE ai_chat_feedback (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    message_id VARCHAR(100) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    feedback_type ENUM('helpful', 'not_helpful', 'report') NOT NULL,
    feedback_content TEXT,
    reason VARCHAR(200),
    is_processed BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (message_id) REFERENCES ai_chat_messages(message_id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE KEY unique_user_message_feedback (user_id, message_id, feedback_type)
);
```

#### 4. ai_insights（AI洞察表）- 合并原来的多个洞察表
```sql
CREATE TABLE ai_insights (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    insight_type VARCHAR(50) NOT NULL,   -- analysis/knowledge/prediction
    entity_type VARCHAR(50),            -- class/child/general
    entity_id INTEGER,                  -- 关联的实体ID
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    data_basis JSON,                    -- 数据依据
    suggestions JSON,                   -- 建议列表
    priority ENUM('high', 'medium', 'low') DEFAULT 'medium',
    confidence_score DECIMAL(3,2),
    is_read BOOLEAN DEFAULT false,
    is_actioned BOOLEAN DEFAULT false,
    valid_until TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity_insights (entity_type, entity_id, created_at),
    INDEX idx_unread_insights (is_read, priority)
);
```

#### 5. ai_usage_statistics（使用统计表）
```sql
CREATE TABLE ai_usage_statistics (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    stat_date DATE NOT NULL,
    -- 基础统计
    total_messages INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    total_sessions INTEGER DEFAULT 0,
    -- 高级统计
    avg_response_time INTEGER,          -- 毫秒
    satisfaction_rate DECIMAL(3,2),     -- 满意度
    most_asked_category VARCHAR(50),
    -- AI功能使用统计
    voice_to_text_count INTEGER DEFAULT 0,
    image_analysis_count INTEGER DEFAULT 0,
    report_generation_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE KEY unique_user_date (user_id, stat_date)
);
```

### ❌ 删除或替代的表（6张）

#### 1. ~~ai_knowledge_base~~ → 使用ChromaDB向量数据库
```python
# 使用现有的ChromaDB实现
# backend/app/rag/storage/chroma_storage.py
# 知识库数据存储在向量数据库中，支持语义搜索
```

#### 2. ~~ai_analysis_results~~ → 存储在相关业务表中
```sql
-- 例如：在assessments表中添加字段
ALTER TABLE assessments ADD COLUMN ai_analysis JSON;
-- 或在reports表中添加
ALTER TABLE reports ADD COLUMN ai_insights JSON;
```

#### 3. ~~ai_knowledge_insights~~ → 合并到ai_insights表

#### 4. ~~ai_chat_resources~~ → 作为messages表的JSON字段

#### 5. ~~ai_chat_attachments~~ → 作为messages表的JSON字段

#### 6. ~~ai_quick_questions~~ → 使用配置文件或缓存
```python
# backend/app/config/quick_questions.py
QUICK_QUESTIONS = {
    "teacher": [
        {"id": 1, "text": "3-4岁幼儿语言发展标准是什么？", "category": "development"},
        {"id": 2, "text": "如何培养孩子的社交能力？", "category": "social"},
        # ...
    ],
    "parent": [
        {"id": 1, "text": "孩子注意力不集中怎么办？", "category": "behavior"},
        # ...
    ]
}

# 使用Redis缓存热门问题
# 动态统计使用频率
```

## 优化后的好处

### 1. 简化维护
- 从11张表减少到5张核心表
- 减少60%的表数量
- 降低数据库复杂度

### 2. 提升性能
- 减少JOIN操作
- JSON字段灵活存储
- 利用向量数据库优势

### 3. 更好的扩展性
- JSON字段便于添加新属性
- 向量数据库支持语义搜索
- 配置文件易于更新

## 实施建议

### 第一步：创建核心表
```sql
-- 1. 创建5张核心AI表
CREATE DATABASE IF NOT EXISTS kindergarten;
USE kindergarten;

-- 执行上述5个CREATE TABLE语句
```

### 第二步：配置向量数据库
```python
# 使用现有的ChromaDB配置
# backend/app/rag/storage/chroma_storage.py
# 已经实现，无需额外开发
```

### 第三步：实现快速问题缓存
```python
# backend/app/services/cache_service.py
import redis
from app.config.quick_questions import QUICK_QUESTIONS

class QuickQuestionCache:
    def __init__(self):
        self.redis_client = redis.Redis(
            host='localhost',
            port=6379,
            decode_responses=True
        )

    def get_questions(self, role: str, limit: int = 6):
        """获取推荐问题"""
        # 从配置获取基础问题
        questions = QUICK_QUESTIONS.get(role, [])[:limit]

        # 从Redis获取热门问题
        hot_questions = self.redis_client.zrevrange(
            f"hot_questions:{role}",
            0,
            limit-1,
            withscores=True
        )

        return questions

    def increment_usage(self, role: str, question_id: int):
        """增加问题使用次数"""
        self.redis_client.zincrby(
            f"hot_questions:{role}",
            1,
            question_id
        )
```

## 数据迁移策略

如果已有旧表数据，使用以下迁移策略：

```python
# backend/scripts/migrate_ai_tables.py
def migrate_ai_data():
    """迁移AI相关数据到新表结构"""

    # 1. 迁移会话和消息
    # 保持session_id和message_id不变

    # 2. 合并resources到messages的JSON字段
    # UPDATE ai_chat_messages
    # SET resources = (SELECT JSON from old_resources_table)

    # 3. 合并多个insights表
    # INSERT INTO ai_insights SELECT ... FROM old_insights_tables

    # 4. 迁移统计数据
    # 直接复制或重新计算

    print("Migration completed")
```

## API调整建议

基于精简后的表结构，API也可以相应简化：

### 保留的API
- POST /api/ai/chat - 对话（使用sessions和messages表）
- GET /api/ai/chat/history - 历史（查询messages表）
- POST /api/ai/chat/feedback - 反馈（写入feedback表）
- GET /api/ai/insights - 获取洞察（查询insights表）
- GET /api/ai/statistics - 使用统计（查询statistics表）

### 简化的API
- ~~GET /api/ai/chat/suggestions~~ → 从配置/缓存获取
- ~~POST /api/ai/chat/upload~~ → 使用通用上传接口
- ~~GET /api/ai/knowledge/search~~ → 直接使用RAG系统

## 总结

通过精简AI相关表：
1. **减少复杂度**: 11张表→5张表
2. **提升性能**: 减少JOIN，利用JSON和缓存
3. **保持功能**: 所有核心功能仍然支持
4. **更易维护**: 清晰的表结构和职责划分
5. **更好扩展**: JSON字段和向量数据库提供灵活性

这种设计更符合实际需求，避免过度设计，同时保证系统的可扩展性。