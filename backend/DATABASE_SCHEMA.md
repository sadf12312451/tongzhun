# 智慧幼教 AI 评估系统 - 数据库结构文档

**生成时间**: 2025-11-22 12:45:47
**数据库**: kindergarten_ai
**主机**: localhost

---

## 目录

**表数量**: 20

1. [ai_chat_messages](#ai_chat_messages)
2. [ai_chat_sessions](#ai_chat_sessions)
3. [ai_insights](#ai_insights)
4. [assessments](#assessments)
5. [child_development_scores](#child_development_scores)
6. [child_health_records](#child_health_records)
7. [children](#children)
8. [class_statistics](#class_statistics)
9. [classes](#classes)
10. [domain_analysis](#domain_analysis)
11. [notifications](#notifications)
12. [observation_records](#observation_records)
13. [parent_child_relations](#parent_child_relations)
14. [record_media](#record_media)
15. [report_shares](#report_shares)
16. [reports](#reports)
17. [user_class_relations](#user_class_relations)
18. [user_sessions](#user_sessions)
19. [user_settings](#user_settings)
20. [users](#users)

---

## ai_chat_messages

**说明**: AI聊天消息表，存储对话的每条消息及AI响应详情

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 消息ID，自增主键 |
| session_id | varchar(100) | ❌ |  | MUL |  | 会话ID，关联ai_chat_sessions表 |
| message_id | varchar(100) | ❌ |  | UNI |  | 消息唯一标识，UUID |
| role | varchar(20) | ❌ |  | MUL |  | 角色：user-用户, assistant-AI助手, system-系统 |
| content | text | ❌ |  |  |  | 消息内容 |
| resources | json | ✅ |  |  |  | 相关资源JSON，如政策文档链接 |
| attachments | json | ✅ |  |  |  | 附件信息JSON |
| parent_message_id | varchar(100) | ✅ |  |  |  | 父消息ID，用于重新生成 |
| tokens_used | int unsigned | ✅ |  |  |  | AI调用消耗的token数 |
| confidence_score | decimal(3,2) | ✅ |  |  |  | AI回答置信度（0.00-1.00） |
| processing_time | int unsigned | ✅ |  |  |  | AI处理耗时（毫秒） |
| model_used | varchar(50) | ✅ |  |  |  | 使用的AI模型：deepseek-chat, deepseek-reasoner |
| is_liked | tinyint(1) | ✅ |  |  |  | 用户反馈：1-赞, 0-踩, NULL-未反馈 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP | MUL | DEFAULT_GENERATED | 消息创建时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| session_id | ai_chat_sessions | session_id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_created_at | created_at |  | BTREE |
| idx_role | role |  | BTREE |
| idx_session_created | session_id,created_at |  | BTREE |
| idx_session_id | session_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_message_id | message_id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `ai_chat_messages` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '消息ID，自增主键',\n  `session_id` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话ID，关联ai_chat_sessions表',\n  `message_id` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息唯一标识，UUID',\n  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色：user-用户, assistant-AI助手, system-系统',\n  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息内容',\n  `resources` json DEFAULT NULL COMMENT '相关资源JSON，如政策文档链接',\n  `attachments` json DEFAULT NULL COMMENT '附件信息JSON',\n  `parent_message_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '父消息ID，用于重新生成',\n  `tokens_used` int unsigned DEFAULT NULL COMMENT 'AI调用消耗的token数',\n  `confidence_score` decimal(3,2) DEFAULT NULL COMMENT 'AI回答置信度（0.00-1.00）',\n  `processing_time` int unsigned DEFAULT NULL COMMENT 'AI处理耗时（毫秒）',\n  `model_used` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '使用的AI模型：deepseek-chat, deepseek-reasoner',\n  `is_liked` tinyint(1) DEFAULT NULL COMMENT '用户反馈：1-赞, 0-踩, NULL-未反馈',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '消息创建时间',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_message_id` (`message_id`),\n  KEY `idx_session_id` (`session_id`),\n  KEY `idx_role` (`role`),\n  KEY `idx_created_at` (`created_at`),\n  KEY `idx_session_created` (`session_id`,`created_at`),\n  CONSTRAINT `fk_ai_chat_messages_session` FOREIGN KEY (`session_id`) REFERENCES `ai_chat_sessions` (`session_id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI聊天消息表，存储对话的每条消息及AI响应详情'
```

---

## ai_chat_sessions

**说明**: AI聊天会话表，管理用户与AI助手的对话会话

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 会话ID，自增主键 |
| session_id | varchar(100) | ❌ |  | UNI |  | 会话唯一标识，UUID |
| user_id | varchar(50) | ❌ |  | MUL |  | 用户ID，关联users表 |
| context_type | varchar(50) | ✅ |  |  |  | 会话上下文类型：general-通用, child_report-幼儿报告, policy_qa-政策问答 |
| context_id | int unsigned | ✅ |  |  |  | 上下文关联ID，如child_id |
| status | varchar(20) | ❌ | active | MUL |  | 会话状态：active-活跃, ended-已结束 |
| message_count | int unsigned | ❌ | 0 |  |  | 消息数量 |
| metadata | json | ✅ |  |  |  | 会话元数据JSON |
| start_time | datetime | ❌ | CURRENT_TIMESTAMP | MUL | DEFAULT_GENERATED | 会话开始时间 |
| end_time | datetime | ✅ |  |  |  | 会话结束时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| user_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_start_time | start_time |  | BTREE |
| idx_status | status |  | BTREE |
| idx_user_id | user_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_session_id | session_id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `ai_chat_sessions` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '会话ID，自增主键',\n  `session_id` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话唯一标识，UUID',\n  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID，关联users表',\n  `context_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '会话上下文类型：general-通用, child_report-幼儿报告, policy_qa-政策问答',\n  `context_id` int unsigned DEFAULT NULL COMMENT '上下文关联ID，如child_id',\n  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'active' COMMENT '会话状态：active-活跃, ended-已结束',\n  `message_count` int unsigned NOT NULL DEFAULT '0' COMMENT '消息数量',\n  `metadata` json DEFAULT NULL COMMENT '会话元数据JSON',\n  `start_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '会话开始时间',\n  `end_time` datetime DEFAULT NULL COMMENT '会话结束时间',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_session_id` (`session_id`),\n  KEY `idx_user_id` (`user_id`),\n  KEY `idx_status` (`status`),\n  KEY `idx_start_time` (`start_time`),\n  CONSTRAINT `fk_ai_chat_sessions_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI聊天会话表，管理用户与AI助手的对话会话'
```

---

## ai_insights

**说明**: AI洞察表，存储AI系统生成的分析洞察、预警和建议

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 洞察ID，自增主键 |
| insight_type | varchar(50) | ❌ |  | MUL |  | 洞察类型：analysis-分析, prediction-预测, alert-预警, suggestion-建议 |
| entity_type | varchar(20) | ❌ |  | MUL |  | 实体类型：child-幼儿, class-班级, general-全局 |
| entity_id | int unsigned | ✅ |  |  |  | 实体ID |
| title | varchar(200) | ❌ |  |  |  | 洞察标题 |
| content | text | ❌ |  |  |  | 洞察内容详情 |
| data_basis | json | ✅ |  |  |  | 数据依据JSON，洞察基于的数据来源 |
| suggestions | json | ✅ |  |  |  | 建议列表JSON |
| priority | varchar(20) | ❌ | medium | MUL |  | 优先级：high-高, medium-中, low-低 |
| confidence_score | decimal(3,2) | ✅ |  |  |  | AI置信度（0.00-1.00） |
| is_read | tinyint(1) | ❌ | 0 | MUL |  | 是否已读 |
| is_actioned | tinyint(1) | ❌ | 0 |  |  | 是否已采取行动 |
| valid_until | datetime | ✅ |  |  |  | 洞察有效期 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP | MUL | DEFAULT_GENERATED | 洞察生成时间 |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_created_at | created_at |  | BTREE |
| idx_entity | entity_type,entity_id |  | BTREE |
| idx_insight_type | insight_type |  | BTREE |
| idx_is_read | is_read |  | BTREE |
| idx_priority | priority |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `ai_insights` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '洞察ID，自增主键',\n  `insight_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '洞察类型：analysis-分析, prediction-预测, alert-预警, suggestion-建议',\n  `entity_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '实体类型：child-幼儿, class-班级, general-全局',\n  `entity_id` int unsigned DEFAULT NULL COMMENT '实体ID',\n  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '洞察标题',\n  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '洞察内容详情',\n  `data_basis` json DEFAULT NULL COMMENT '数据依据JSON，洞察基于的数据来源',\n  `suggestions` json DEFAULT NULL COMMENT '建议列表JSON',\n  `priority` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'medium' COMMENT '优先级：high-高, medium-中, low-低',\n  `confidence_score` decimal(3,2) DEFAULT NULL COMMENT 'AI置信度（0.00-1.00）',\n  `is_read` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否已读',\n  `is_actioned` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否已采取行动',\n  `valid_until` datetime DEFAULT NULL COMMENT '洞察有效期',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '洞察生成时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_entity` (`entity_type`,`entity_id`),\n  KEY `idx_insight_type` (`insight_type`),\n  KEY `idx_priority` (`priority`),\n  KEY `idx_is_read` (`is_read`),\n  KEY `idx_created_at` (`created_at`)\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI洞察表，存储AI系统生成的分析洞察、预警和建议'
```

---

## assessments

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| child_id | int unsigned | ❌ |  | MUL |  | ??ID |
| assessor_id | varchar(50) | ❌ |  | MUL |  | ???ID |
| assessment_date | date | ❌ |  | MUL |  | ???? |
| assessment_type | varchar(50) | ✅ |  |  |  | ???monthly/semester/annual |
| health_score | decimal(3,2) | ✅ |  |  |  | ????(1-5) |
| language_score | decimal(3,2) | ✅ |  |  |  | ????(1-5) |
| social_score | decimal(3,2) | ✅ |  |  |  | ????(1-5) |
| science_score | decimal(3,2) | ✅ |  |  |  | ????(1-5) |
| art_score | decimal(3,2) | ✅ |  |  |  | ????(1-5) |
| overall_score | decimal(3,2) | ✅ |  |  |  | ???? |
| prediction_result | json | ✅ |  |  |  | ML???? |
| anomaly_result | json | ✅ |  |  |  | ?????? |
| cluster_result | json | ✅ |  |  |  | ?????? |
| recommendations | json | ✅ |  |  |  | ????? |
| status | varchar(20) | ❌ | completed |  |  |  |
| notes | text | ✅ |  |  |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| assessor_id | users | id |
| child_id | children | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_assessment_date | assessment_date |  | BTREE |
| idx_assessor_id | assessor_id |  | BTREE |
| idx_child_id | child_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `assessments` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `child_id` int unsigned NOT NULL COMMENT '??ID',\n  `assessor_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '???ID',\n  `assessment_date` date NOT NULL COMMENT '????',\n  `assessment_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '???monthly/semester/annual',\n  `health_score` decimal(3,2) DEFAULT NULL COMMENT '????(1-5)',\n  `language_score` decimal(3,2) DEFAULT NULL COMMENT '????(1-5)',\n  `social_score` decimal(3,2) DEFAULT NULL COMMENT '????(1-5)',\n  `science_score` decimal(3,2) DEFAULT NULL COMMENT '????(1-5)',\n  `art_score` decimal(3,2) DEFAULT NULL COMMENT '????(1-5)',\n  `overall_score` decimal(3,2) DEFAULT NULL COMMENT '????',\n  `prediction_result` json DEFAULT NULL COMMENT 'ML????',\n  `anomaly_result` json DEFAULT NULL COMMENT '??????',\n  `cluster_result` json DEFAULT NULL COMMENT '??????',\n  `recommendations` json DEFAULT NULL COMMENT '?????',\n  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'completed',\n  `notes` text COLLATE utf8mb4_unicode_ci,\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_assessor_id` (`assessor_id`),\n  KEY `idx_assessment_date` (`assessment_date`),\n  CONSTRAINT `fk_assessments_assessor` FOREIGN KEY (`assessor_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT,\n  CONSTRAINT `fk_assessments_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## child_development_scores

**说明**: 幼儿发展得分历史表，记录每次评估的详细得分，用于趋势分析

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 得分记录ID，自增主键 |
| child_id | int unsigned | ❌ |  | MUL |  | 幼儿ID，关联children表 |
| assessment_id | int unsigned | ✅ |  | MUL |  | 关联的评估记录ID |
| assessment_date | date | ❌ |  | MUL |  | 评估日期 |
| health_score | decimal(3,2) | ✅ |  |  |  | 健康领域得分 |
| language_score | decimal(3,2) | ✅ |  |  |  | 语言领域得分 |
| social_score | decimal(3,2) | ✅ |  |  |  | 社会领域得分 |
| science_score | decimal(3,2) | ✅ |  |  |  | 科学领域得分 |
| art_score | decimal(3,2) | ✅ |  |  |  | 艺术领域得分 |
| overall_score | decimal(3,2) | ✅ |  |  |  | 综合得分 |
| percentile_rank | decimal(5,2) | ✅ |  |  |  | 百分位排名，与同龄幼儿对比 |
| status | varchar(20) | ✅ |  |  |  | 评估结论：excellent-优秀, good-良好, normal-正常, attention-需关注 |
| assessor_id | varchar(50) | ✅ |  |  |  | 评估人ID，关联users表 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 记录创建时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| assessment_id | assessments | id |
| child_id | children | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_assessment_date | assessment_date |  | BTREE |
| idx_assessment_id | assessment_id |  | BTREE |
| idx_child_date | child_id,assessment_date |  | BTREE |
| idx_child_id | child_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `child_development_scores` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '得分记录ID，自增主键',\n  `child_id` int unsigned NOT NULL COMMENT '幼儿ID，关联children表',\n  `assessment_id` int unsigned DEFAULT NULL COMMENT '关联的评估记录ID',\n  `assessment_date` date NOT NULL COMMENT '评估日期',\n  `health_score` decimal(3,2) DEFAULT NULL COMMENT '健康领域得分',\n  `language_score` decimal(3,2) DEFAULT NULL COMMENT '语言领域得分',\n  `social_score` decimal(3,2) DEFAULT NULL COMMENT '社会领域得分',\n  `science_score` decimal(3,2) DEFAULT NULL COMMENT '科学领域得分',\n  `art_score` decimal(3,2) DEFAULT NULL COMMENT '艺术领域得分',\n  `overall_score` decimal(3,2) DEFAULT NULL COMMENT '综合得分',\n  `percentile_rank` decimal(5,2) DEFAULT NULL COMMENT '百分位排名，与同龄幼儿对比',\n  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '评估结论：excellent-优秀, good-良好, normal-正常, attention-需关注',\n  `assessor_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '评估人ID，关联users表',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_assessment_id` (`assessment_id`),\n  KEY `idx_assessment_date` (`assessment_date`),\n  KEY `idx_child_date` (`child_id`,`assessment_date`),\n  CONSTRAINT `fk_dev_scores_assessment` FOREIGN KEY (`assessment_id`) REFERENCES `assessments` (`id`) ON DELETE SET NULL,\n  CONSTRAINT `fk_dev_scores_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿发展得分历史表，记录每次评估的详细得分，用于趋势分析'
```

---

## child_health_records

**说明**: 幼儿健康档案表，记录体检、疫苗、过敏等健康信息

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 健康记录ID，自增主键 |
| child_id | int unsigned | ❌ |  | MUL |  | 幼儿ID，关联children表 |
| record_date | date | ❌ |  | MUL |  | 记录日期 |
| height | decimal(5,2) | ✅ |  |  |  | 身高（厘米） |
| weight | decimal(5,2) | ✅ |  |  |  | 体重（千克） |
| bmi | decimal(4,2) | ✅ |  |  |  | BMI指数，自动计算 |
| vision_left | varchar(10) | ✅ |  |  |  | 左眼视力，如：5.0 |
| vision_right | varchar(10) | ✅ |  |  |  | 右眼视力 |
| hearing_status | varchar(20) | ✅ |  |  |  | 听力状态：normal-正常, attention-需关注 |
| blood_type | varchar(10) | ✅ |  |  |  | 血型：A, B, AB, O |
| allergies | text | ✅ |  |  |  | 过敏史，如：海鲜过敏、花粉过敏 |
| medical_history | text | ✅ |  |  |  | 病史记录 |
| vaccinations | json | ✅ |  |  |  | 疫苗接种记录JSON |
| special_needs | text | ✅ |  |  |  | 特殊需求说明 |
| doctor_notes | text | ✅ |  |  |  | 医生备注 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 记录创建时间 |
| head_circumference | decimal(5,2) | ✅ |  |  |  | 头围（厘米） |
| chest_circumference | decimal(5,2) | ✅ |  |  |  | 胸围（厘米） |
| vision_status | varchar(20) | ✅ |  |  |  | 视力状态 |
| hearing_notes | text | ✅ |  |  |  | 听力备注 |
| sleep_hours | decimal(3,1) | ✅ |  |  |  | 日均睡眠时长（小时） |
| diet_notes | text | ✅ |  |  |  | 饮食备注 |
| exercise_minutes | int | ✅ |  |  |  | 日均运动时长（分钟） |
| updated_at | datetime | ✅ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP | 更新时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| child_id | children | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_child_date | child_id,record_date |  | BTREE |
| idx_child_id | child_id |  | BTREE |
| idx_record_date | record_date |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `child_health_records` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '健康记录ID，自增主键',\n  `child_id` int unsigned NOT NULL COMMENT '幼儿ID，关联children表',\n  `record_date` date NOT NULL COMMENT '记录日期',\n  `height` decimal(5,2) DEFAULT NULL COMMENT '身高（厘米）',\n  `weight` decimal(5,2) DEFAULT NULL COMMENT '体重（千克）',\n  `bmi` decimal(4,2) DEFAULT NULL COMMENT 'BMI指数，自动计算',\n  `vision_left` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '左眼视力，如：5.0',\n  `vision_right` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '右眼视力',\n  `hearing_status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '听力状态：normal-正常, attention-需关注',\n  `blood_type` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '血型：A, B, AB, O',\n  `allergies` text COLLATE utf8mb4_unicode_ci COMMENT '过敏史，如：海鲜过敏、花粉过敏',\n  `medical_history` text COLLATE utf8mb4_unicode_ci COMMENT '病史记录',\n  `vaccinations` json DEFAULT NULL COMMENT '疫苗接种记录JSON',\n  `special_needs` text COLLATE utf8mb4_unicode_ci COMMENT '特殊需求说明',\n  `doctor_notes` text COLLATE utf8mb4_unicode_ci COMMENT '医生备注',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',\n  `head_circumference` decimal(5,2) DEFAULT NULL COMMENT '头围（厘米）',\n  `chest_circumference` decimal(5,2) DEFAULT NULL COMMENT '胸围（厘米）',\n  `vision_status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '视力状态',\n  `hearing_notes` text COLLATE utf8mb4_unicode_ci COMMENT '听力备注',\n  `sleep_hours` decimal(3,1) DEFAULT NULL COMMENT '日均睡眠时长（小时）',\n  `diet_notes` text COLLATE utf8mb4_unicode_ci COMMENT '饮食备注',\n  `exercise_minutes` int DEFAULT NULL COMMENT '日均运动时长（分钟）',\n  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_record_date` (`record_date`),\n  KEY `idx_child_date` (`child_id`,`record_date`),\n  CONSTRAINT `fk_health_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿健康档案表，记录体检、疫苗、过敏等健康信息'
```

---

## children

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| name | varchar(50) | ❌ |  | MUL |  | ?? |
| gender | varchar(10) | ❌ |  |  |  | ???male/female |
| birth_date | date | ❌ |  |  |  | ???? |
| age_months | int unsigned | ✅ |  |  |  | ?? |
| class_id | int unsigned | ✅ |  | MUL |  | ??ID |
| enrollment_date | date | ✅ |  |  |  | ???? |
| graduation_date | date | ✅ |  |  |  | ???? |
| health_status | varchar(20) | ❌ | healthy |  |  |  |
| development_status | varchar(20) | ❌ | normal |  |  |  |
| avatar | varchar(255) | ✅ |  |  |  |  |
| address | text | ✅ |  |  |  |  |
| notes | text | ✅ |  |  |  |  |
| is_active | tinyint(1) | ❌ | 1 | MUL |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| class_id | classes | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_class_id | class_id |  | BTREE |
| idx_is_active | is_active |  | BTREE |
| idx_name | name |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `children` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '??',\n  `gender` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '???male/female',\n  `birth_date` date NOT NULL COMMENT '????',\n  `age_months` int unsigned DEFAULT NULL COMMENT '??',\n  `class_id` int unsigned DEFAULT NULL COMMENT '??ID',\n  `enrollment_date` date DEFAULT NULL COMMENT '????',\n  `graduation_date` date DEFAULT NULL COMMENT '????',\n  `health_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'healthy',\n  `development_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'normal',\n  `avatar` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,\n  `address` text COLLATE utf8mb4_unicode_ci,\n  `notes` text COLLATE utf8mb4_unicode_ci,\n  `is_active` tinyint(1) NOT NULL DEFAULT '1',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  KEY `idx_name` (`name`),\n  KEY `idx_class_id` (`class_id`),\n  KEY `idx_is_active` (`is_active`),\n  CONSTRAINT `fk_children_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE SET NULL\n) ENGINE=InnoDB AUTO_INCREMENT=417 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## class_statistics

**说明**: 班级统计表，每日汇总班级的出勤、评估、发展得分等数据

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 统计ID，自增主键 |
| class_id | int unsigned | ❌ |  | MUL |  | 班级ID，关联classes表 |
| stat_date | date | ❌ |  | MUL |  | 统计日期 |
| total_children | int unsigned | ❌ | 0 |  |  | 在册幼儿总数 |
| present_children | int unsigned | ❌ | 0 |  |  | 当日出勤人数 |
| attendance_rate | decimal(5,2) | ✅ |  |  |  | 出勤率（百分比） |
| avg_health_score | decimal(3,2) | ✅ |  |  |  | 班级平均健康得分 |
| avg_language_score | decimal(3,2) | ✅ |  |  |  | 班级平均语言得分 |
| avg_social_score | decimal(3,2) | ✅ |  |  |  | 班级平均社会得分 |
| avg_science_score | decimal(3,2) | ✅ |  |  |  | 班级平均科学得分 |
| avg_art_score | decimal(3,2) | ✅ |  |  |  | 班级平均艺术得分 |
| avg_overall_score | decimal(3,2) | ✅ |  |  |  | 班级综合平均分 |
| assessment_count | int unsigned | ❌ | 0 |  |  | 当月评估次数 |
| observation_count | int unsigned | ❌ | 0 |  |  | 当月观察记录数 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 统计生成时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| class_id | classes | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_stat_date | stat_date |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_class_date | class_id,stat_date | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `class_statistics` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '统计ID，自增主键',\n  `class_id` int unsigned NOT NULL COMMENT '班级ID，关联classes表',\n  `stat_date` date NOT NULL COMMENT '统计日期',\n  `total_children` int unsigned NOT NULL DEFAULT '0' COMMENT '在册幼儿总数',\n  `present_children` int unsigned NOT NULL DEFAULT '0' COMMENT '当日出勤人数',\n  `attendance_rate` decimal(5,2) DEFAULT NULL COMMENT '出勤率（百分比）',\n  `avg_health_score` decimal(3,2) DEFAULT NULL COMMENT '班级平均健康得分',\n  `avg_language_score` decimal(3,2) DEFAULT NULL COMMENT '班级平均语言得分',\n  `avg_social_score` decimal(3,2) DEFAULT NULL COMMENT '班级平均社会得分',\n  `avg_science_score` decimal(3,2) DEFAULT NULL COMMENT '班级平均科学得分',\n  `avg_art_score` decimal(3,2) DEFAULT NULL COMMENT '班级平均艺术得分',\n  `avg_overall_score` decimal(3,2) DEFAULT NULL COMMENT '班级综合平均分',\n  `assessment_count` int unsigned NOT NULL DEFAULT '0' COMMENT '当月评估次数',\n  `observation_count` int unsigned NOT NULL DEFAULT '0' COMMENT '当月观察记录数',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '统计生成时间',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_class_date` (`class_id`,`stat_date`) COMMENT '每个班级每天只有一条统计记录',\n  KEY `idx_stat_date` (`stat_date`),\n  CONSTRAINT `fk_class_statistics_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='班级统计表，每日汇总班级的出勤、评估、发展得分等数据'
```

---

## classes

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| name | varchar(100) | ❌ |  |  |  | ???? |
| grade | varchar(50) | ✅ |  |  |  | ?????/??/?? |
| teacher_id | varchar(50) | ✅ |  | MUL |  | ????ID |
| capacity | int unsigned | ❌ | 30 |  |  | ???? |
| current_count | int unsigned | ❌ | 0 |  |  | ???? |
| school_year | varchar(20) | ✅ |  |  |  | ?? |
| classroom_location | varchar(100) | ✅ |  |  |  | ???? |
| description | text | ✅ |  |  |  | ???? |
| is_active | tinyint(1) | ❌ | 1 | MUL |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| teacher_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_is_active | is_active |  | BTREE |
| idx_teacher_id | teacher_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `classes` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '????',\n  `grade` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '?????/??/??',\n  `teacher_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '????ID',\n  `capacity` int unsigned NOT NULL DEFAULT '30' COMMENT '????',\n  `current_count` int unsigned NOT NULL DEFAULT '0' COMMENT '????',\n  `school_year` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '??',\n  `classroom_location` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '????',\n  `description` text COLLATE utf8mb4_unicode_ci COMMENT '????',\n  `is_active` tinyint(1) NOT NULL DEFAULT '1',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  KEY `idx_teacher_id` (`teacher_id`),\n  KEY `idx_is_active` (`is_active`),\n  CONSTRAINT `fk_classes_teacher` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`id`) ON DELETE SET NULL\n) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## domain_analysis

**说明**: 领域分析表，针对五大发展领域进行深度分析和趋势跟踪

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 分析ID，自增主键 |
| entity_type | varchar(20) | ❌ |  | MUL |  | 实体类型：child-幼儿, class-班级 |
| entity_id | int unsigned | ❌ |  |  |  | 实体ID（child_id或class_id） |
| domain | varchar(50) | ❌ |  | MUL |  | 发展领域：健康、语言、社会、科学、艺术 |
| analysis_date | date | ❌ |  | MUL |  | 分析日期 |
| current_score | decimal(3,2) | ✅ |  |  |  | 当前得分 |
| previous_score | decimal(3,2) | ✅ |  |  |  | 上次得分 |
| score_change | decimal(3,2) | ✅ |  |  |  | 得分变化 |
| percentile_rank | decimal(5,2) | ✅ |  |  |  | 百分位排名 |
| trend | varchar(20) | ✅ |  |  |  | 发展趋势：rising-上升, stable-稳定, declining-下降 |
| strengths | json | ✅ |  |  |  | 优势项JSON数组 |
| weaknesses | json | ✅ |  |  |  | 薄弱项JSON数组 |
| recommendations | json | ✅ |  |  |  | 改进建议JSON数组 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 分析生成时间 |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_analysis_date | analysis_date |  | BTREE |
| idx_domain | domain |  | BTREE |
| idx_entity | entity_type,entity_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `domain_analysis` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '分析ID，自增主键',\n  `entity_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '实体类型：child-幼儿, class-班级',\n  `entity_id` int unsigned NOT NULL COMMENT '实体ID（child_id或class_id）',\n  `domain` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '发展领域：健康、语言、社会、科学、艺术',\n  `analysis_date` date NOT NULL COMMENT '分析日期',\n  `current_score` decimal(3,2) DEFAULT NULL COMMENT '当前得分',\n  `previous_score` decimal(3,2) DEFAULT NULL COMMENT '上次得分',\n  `score_change` decimal(3,2) DEFAULT NULL COMMENT '得分变化',\n  `percentile_rank` decimal(5,2) DEFAULT NULL COMMENT '百分位排名',\n  `trend` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '发展趋势：rising-上升, stable-稳定, declining-下降',\n  `strengths` json DEFAULT NULL COMMENT '优势项JSON数组',\n  `weaknesses` json DEFAULT NULL COMMENT '薄弱项JSON数组',\n  `recommendations` json DEFAULT NULL COMMENT '改进建议JSON数组',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '分析生成时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_entity` (`entity_type`,`entity_id`),\n  KEY `idx_domain` (`domain`),\n  KEY `idx_analysis_date` (`analysis_date`)\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='领域分析表，针对五大发展领域进行深度分析和趋势跟踪'
```

---

## notifications

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| user_id | varchar(50) | ❌ |  | MUL |  |  |
| type | varchar(50) | ❌ |  | MUL |  | ???assessment/report/alert/system |
| title | varchar(200) | ❌ |  |  |  |  |
| content | text | ✅ |  |  |  |  |
| link | varchar(500) | ✅ |  |  |  |  |
| related_id | int unsigned | ✅ |  |  |  | ????ID |
| is_read | tinyint(1) | ❌ | 0 | MUL |  |  |
| priority | varchar(20) | ❌ | normal |  |  |  |
| expires_at | datetime | ✅ |  |  |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP | MUL | DEFAULT_GENERATED |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| user_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_created_at | created_at |  | BTREE |
| idx_is_read | is_read |  | BTREE |
| idx_type | type |  | BTREE |
| idx_user_id | user_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `notifications` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,\n  `type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '???assessment/report/alert/system',\n  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,\n  `content` text COLLATE utf8mb4_unicode_ci,\n  `link` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,\n  `related_id` int unsigned DEFAULT NULL COMMENT '????ID',\n  `is_read` tinyint(1) NOT NULL DEFAULT '0',\n  `priority` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'normal',\n  `expires_at` datetime DEFAULT NULL,\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  KEY `idx_user_id` (`user_id`),\n  KEY `idx_type` (`type`),\n  KEY `idx_is_read` (`is_read`),\n  KEY `idx_created_at` (`created_at`),\n  CONSTRAINT `fk_notifications_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## observation_records

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| child_id | int unsigned | ❌ |  | MUL |  |  |
| observer_id | varchar(50) | ❌ |  | MUL |  | ???ID |
| record_type | varchar(50) | ❌ | daily |  |  |  |
| title | varchar(200) | ✅ |  |  |  |  |
| content | text | ❌ |  |  |  | ???? |
| observation_date | date | ❌ |  | MUL |  |  |
| observation_time | time | ✅ |  |  |  |  |
| location | varchar(100) | ✅ |  |  |  |  |
| domain | varchar(50) | ✅ |  | MUL |  | ???? |
| tags | json | ✅ |  |  |  | ???? |
| is_public | tinyint(1) | ❌ | 0 |  |  |  |
| media_count | int unsigned | ❌ | 0 |  |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |
| category | varchar(50) | ✅ |  |  |  |  |
| ai_analysis | text | ✅ |  |  |  |  |
| likes_count | int | ✅ | 0 |  |  |  |
| comments_count | int | ✅ | 0 |  |  |  |
| media_urls | json | ✅ |  |  |  |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| child_id | children | id |
| observer_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_child_id | child_id |  | BTREE |
| idx_domain | domain |  | BTREE |
| idx_observation_date | observation_date |  | BTREE |
| idx_observer_id | observer_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `observation_records` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `child_id` int unsigned NOT NULL,\n  `observer_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '???ID',\n  `record_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'daily',\n  `title` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL,\n  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '????',\n  `observation_date` date NOT NULL,\n  `observation_time` time DEFAULT NULL,\n  `location` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,\n  `domain` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '????',\n  `tags` json DEFAULT NULL COMMENT '????',\n  `is_public` tinyint(1) NOT NULL DEFAULT '0',\n  `media_count` int unsigned NOT NULL DEFAULT '0',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  `category` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,\n  `ai_analysis` text COLLATE utf8mb4_unicode_ci,\n  `likes_count` int DEFAULT '0',\n  `comments_count` int DEFAULT '0',\n  `media_urls` json DEFAULT NULL,\n  PRIMARY KEY (`id`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_observer_id` (`observer_id`),\n  KEY `idx_observation_date` (`observation_date`),\n  KEY `idx_domain` (`domain`),\n  CONSTRAINT `fk_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,\n  CONSTRAINT `fk_records_observer` FOREIGN KEY (`observer_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT\n) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## parent_child_relations

**说明**: 家长幼儿关系表，记录家长与幼儿的亲属关系和联系方式

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 关系ID，自增主键 |
| child_id | int unsigned | ❌ |  | MUL |  | 幼儿ID，关联children表 |
| parent_id | varchar(50) | ✅ |  | MUL |  | 家长用户ID，关联users表，可为NULL表示未注册用户 |
| parent_name | varchar(50) | ❌ |  |  |  | 家长姓名 |
| parent_phone | varchar(20) | ❌ |  | MUL |  | 家长手机号 |
| relationship | varchar(20) | ❌ |  |  |  | 关系：father-父亲, mother-母亲, grandfather-爷爷/外公, grandmother-奶奶/外婆, other-其他 |
| is_primary | tinyint(1) | ❌ | 0 | MUL |  | 是否主要联系人：1-是, 0-否 |
| is_emergency | tinyint(1) | ❌ | 1 |  |  | 是否紧急联系人 |
| occupation | varchar(100) | ✅ |  |  |  | 职业 |
| work_unit | varchar(200) | ✅ |  |  |  | 工作单位 |
| can_pickup | tinyint(1) | ❌ | 1 |  |  | 是否有接送权限 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 记录创建时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| child_id | children | id |
| parent_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_child_id | child_id |  | BTREE |
| idx_is_primary | is_primary |  | BTREE |
| idx_parent_id | parent_id |  | BTREE |
| idx_parent_phone | parent_phone |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `parent_child_relations` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '关系ID，自增主键',\n  `child_id` int unsigned NOT NULL COMMENT '幼儿ID，关联children表',\n  `parent_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '家长用户ID，关联users表，可为NULL表示未注册用户',\n  `parent_name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '家长姓名',\n  `parent_phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '家长手机号',\n  `relationship` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '关系：father-父亲, mother-母亲, grandfather-爷爷/外公, grandmother-奶奶/外婆, other-其他',\n  `is_primary` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否主要联系人：1-是, 0-否',\n  `is_emergency` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否紧急联系人',\n  `occupation` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '职业',\n  `work_unit` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '工作单位',\n  `can_pickup` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否有接送权限',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_parent_id` (`parent_id`),\n  KEY `idx_parent_phone` (`parent_phone`),\n  KEY `idx_is_primary` (`is_primary`),\n  CONSTRAINT `fk_parent_child_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,\n  CONSTRAINT `fk_parent_child_parent` FOREIGN KEY (`parent_id`) REFERENCES `users` (`id`) ON DELETE SET NULL\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='家长幼儿关系表，记录家长与幼儿的亲属关系和联系方式'
```

---

## record_media

**说明**: 观察记录媒体文件表，存储照片、视频等附件信息

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 媒体ID，自增主键 |
| record_id | int unsigned | ❌ |  | MUL |  | 观察记录ID，关联observation_records表 |
| media_type | varchar(20) | ❌ |  | MUL |  | 媒体类型：photo-照片, video-视频, audio-音频 |
| file_url | varchar(500) | ❌ |  |  |  | 文件存储URL或路径 |
| file_name | varchar(255) | ❌ |  |  |  | 原始文件名 |
| file_size | int unsigned | ✅ |  |  |  | 文件大小（字节） |
| mime_type | varchar(100) | ✅ |  |  |  | MIME类型，如：image/jpeg |
| duration | int unsigned | ✅ |  |  |  | 时长（秒），仅视频/音频 |
| thumbnail_url | varchar(500) | ✅ |  |  |  | 缩略图URL |
| width | int unsigned | ✅ |  |  |  | 图片/视频宽度（像素） |
| height | int unsigned | ✅ |  |  |  | 图片/视频高度（像素） |
| display_order | int unsigned | ❌ | 0 |  |  | 显示顺序 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 上传时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| record_id | observation_records | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_media_type | media_type |  | BTREE |
| idx_record_id | record_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `record_media` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '媒体ID，自增主键',\n  `record_id` int unsigned NOT NULL COMMENT '观察记录ID，关联observation_records表',\n  `media_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '媒体类型：photo-照片, video-视频, audio-音频',\n  `file_url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件存储URL或路径',\n  `file_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '原始文件名',\n  `file_size` int unsigned DEFAULT NULL COMMENT '文件大小（字节）',\n  `mime_type` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'MIME类型，如：image/jpeg',\n  `duration` int unsigned DEFAULT NULL COMMENT '时长（秒），仅视频/音频',\n  `thumbnail_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '缩略图URL',\n  `width` int unsigned DEFAULT NULL COMMENT '图片/视频宽度（像素）',\n  `height` int unsigned DEFAULT NULL COMMENT '图片/视频高度（像素）',\n  `display_order` int unsigned NOT NULL DEFAULT '0' COMMENT '显示顺序',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_record_id` (`record_id`),\n  KEY `idx_media_type` (`media_type`),\n  CONSTRAINT `fk_record_media_record` FOREIGN KEY (`record_id`) REFERENCES `observation_records` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='观察记录媒体文件表，存储照片、视频等附件信息'
```

---

## report_shares

**说明**: 报告分享记录表，管理报告的分享链接和访问统计

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 分享记录ID，自增主键 |
| report_id | int unsigned | ❌ |  | MUL |  | 报告ID，关联reports表 |
| share_code | varchar(100) | ❌ |  | UNI |  | 分享码，唯一标识 |
| share_url | varchar(500) | ❌ |  |  |  | 分享链接URL |
| shared_by | varchar(50) | ❌ |  | MUL |  | 分享人ID，关联users表 |
| shared_to | varchar(100) | ✅ |  |  |  | 分享目标（手机号或邮箱） |
| access_count | int unsigned | ❌ | 0 |  |  | 访问次数 |
| last_access_at | datetime | ✅ |  |  |  | 最后访问时间 |
| expires_at | datetime | ❌ |  | MUL |  | 分享链接过期时间 |
| is_active | tinyint(1) | ❌ | 1 |  |  | 分享是否有效：1-有效, 0-已失效 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 分享创建时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| report_id | reports | id |
| shared_by | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_expires_at | expires_at |  | BTREE |
| idx_report_id | report_id |  | BTREE |
| idx_shared_by | shared_by |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_share_code | share_code | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `report_shares` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '分享记录ID，自增主键',\n  `report_id` int unsigned NOT NULL COMMENT '报告ID，关联reports表',\n  `share_code` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分享码，唯一标识',\n  `share_url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分享链接URL',\n  `shared_by` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分享人ID，关联users表',\n  `shared_to` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '分享目标（手机号或邮箱）',\n  `access_count` int unsigned NOT NULL DEFAULT '0' COMMENT '访问次数',\n  `last_access_at` datetime DEFAULT NULL COMMENT '最后访问时间',\n  `expires_at` datetime NOT NULL COMMENT '分享链接过期时间',\n  `is_active` tinyint(1) NOT NULL DEFAULT '1' COMMENT '分享是否有效：1-有效, 0-已失效',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '分享创建时间',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_share_code` (`share_code`),\n  KEY `idx_report_id` (`report_id`),\n  KEY `idx_shared_by` (`shared_by`),\n  KEY `idx_expires_at` (`expires_at`),\n  CONSTRAINT `fk_report_shares_report` FOREIGN KEY (`report_id`) REFERENCES `reports` (`id`) ON DELETE CASCADE,\n  CONSTRAINT `fk_report_shares_user` FOREIGN KEY (`shared_by`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='报告分享记录表，管理报告的分享链接和访问统计'
```

---

## reports

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment |  |
| child_id | int unsigned | ❌ |  | MUL |  |  |
| assessment_id | int unsigned | ✅ |  | MUL |  |  |
| report_type | varchar(50) | ❌ | standard |  |  |  |
| title | varchar(200) | ❌ |  |  |  |  |
| content | mediumtext | ✅ |  |  |  | ????HTML/Markdown |
| file_path | varchar(500) | ✅ |  |  |  | ???? |
| format | varchar(20) | ❌ | html |  |  |  |
| status | varchar(20) | ❌ | completed | MUL |  |  |
| generated_by | varchar(50) | ❌ | AI |  |  |  |
| is_shared | tinyint(1) | ❌ | 0 |  |  |  |
| share_code | varchar(100) | ✅ |  | UNI |  | ??? |
| share_expires_at | datetime | ✅ |  |  |  |  |
| view_count | int unsigned | ❌ | 0 |  |  |  |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| assessment_id | assessments | id |
| child_id | children | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_assessment_id | assessment_id |  | BTREE |
| idx_child_id | child_id |  | BTREE |
| idx_status | status |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_share_code | share_code | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `reports` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT,\n  `child_id` int unsigned NOT NULL,\n  `assessment_id` int unsigned DEFAULT NULL,\n  `report_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'standard',\n  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,\n  `content` mediumtext COLLATE utf8mb4_unicode_ci COMMENT '????HTML/Markdown',\n  `file_path` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '????',\n  `format` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'html',\n  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'completed',\n  `generated_by` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'AI',\n  `is_shared` tinyint(1) NOT NULL DEFAULT '0',\n  `share_code` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '???',\n  `share_expires_at` datetime DEFAULT NULL,\n  `view_count` int unsigned NOT NULL DEFAULT '0',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_share_code` (`share_code`),\n  KEY `idx_child_id` (`child_id`),\n  KEY `idx_assessment_id` (`assessment_id`),\n  KEY `idx_status` (`status`),\n  CONSTRAINT `fk_reports_assessment` FOREIGN KEY (`assessment_id`) REFERENCES `assessments` (`id`) ON DELETE SET NULL,\n  CONSTRAINT `fk_reports_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

## user_class_relations

**说明**: 用户班级关系表，记录教师和家长与班级的关联关系

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 关系ID，自增主键 |
| user_id | varchar(50) | ❌ |  | MUL |  | 用户ID（教师或家长），关联users表 |
| class_id | int unsigned | ❌ |  | MUL |  | 班级ID，关联classes表 |
| role_in_class | varchar(50) | ❌ |  | MUL |  | 班级中角色：main_teacher-主班, assistant_teacher-配班, parent-家长 |
| join_date | date | ❌ |  |  |  | 加入班级日期 |
| leave_date | date | ✅ |  |  |  | 离开班级日期 |
| is_active | tinyint(1) | ❌ | 1 | MUL |  | 关系是否有效：1-有效, 0-已失效 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 记录创建时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| class_id | classes | id |
| user_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_class_id | class_id |  | BTREE |
| idx_is_active | is_active |  | BTREE |
| idx_role_in_class | role_in_class |  | BTREE |
| idx_user_id | user_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `user_class_relations` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '关系ID，自增主键',\n  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID（教师或家长），关联users表',\n  `class_id` int unsigned NOT NULL COMMENT '班级ID，关联classes表',\n  `role_in_class` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '班级中角色：main_teacher-主班, assistant_teacher-配班, parent-家长',\n  `join_date` date NOT NULL COMMENT '加入班级日期',\n  `leave_date` date DEFAULT NULL COMMENT '离开班级日期',\n  `is_active` tinyint(1) NOT NULL DEFAULT '1' COMMENT '关系是否有效：1-有效, 0-已失效',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',\n  PRIMARY KEY (`id`),\n  KEY `idx_user_id` (`user_id`),\n  KEY `idx_class_id` (`class_id`),\n  KEY `idx_role_in_class` (`role_in_class`),\n  KEY `idx_is_active` (`is_active`),\n  CONSTRAINT `fk_user_class_relations_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE CASCADE,\n  CONSTRAINT `fk_user_class_relations_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户班级关系表，记录教师和家长与班级的关联关系'
```

---

## user_sessions

**说明**: 用户会话表，管理用户登录状态和设备信息

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 会话ID，自增主键 |
| user_id | varchar(50) | ❌ |  | MUL |  | 用户ID，关联users表 |
| session_token | varchar(255) | ❌ |  | UNI |  | 会话令牌，JWT或随机生成的token |
| device_type | varchar(50) | ✅ |  |  |  | 设备类型：mobile-手机, tablet-平板, desktop-桌面 |
| device_id | varchar(100) | ✅ |  |  |  | 设备唯一标识 |
| ip_address | varchar(50) | ✅ |  |  |  | 登录IP地址 |
| user_agent | text | ✅ |  |  |  | 用户代理字符串（浏览器信息） |
| last_activity | datetime | ❌ |  | MUL |  | 最后活动时间 |
| expires_at | datetime | ❌ |  | MUL |  | 会话过期时间 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 会话创建时间（登录时间） |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| user_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_expires_at | expires_at |  | BTREE |
| idx_last_activity | last_activity |  | BTREE |
| idx_user_id | user_id |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_session_token | session_token | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `user_sessions` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '会话ID，自增主键',\n  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID，关联users表',\n  `session_token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话令牌，JWT或随机生成的token',\n  `device_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '设备类型：mobile-手机, tablet-平板, desktop-桌面',\n  `device_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '设备唯一标识',\n  `ip_address` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '登录IP地址',\n  `user_agent` text COLLATE utf8mb4_unicode_ci COMMENT '用户代理字符串（浏览器信息）',\n  `last_activity` datetime NOT NULL COMMENT '最后活动时间',\n  `expires_at` datetime NOT NULL COMMENT '会话过期时间',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '会话创建时间（登录时间）',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_session_token` (`session_token`),\n  KEY `idx_user_id` (`user_id`),\n  KEY `idx_expires_at` (`expires_at`),\n  KEY `idx_last_activity` (`last_activity`),\n  CONSTRAINT `fk_user_sessions_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户会话表，管理用户登录状态和设备信息'
```

---

## user_settings

**说明**: 用户个性化设置表，存储用户偏好和界面配置

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | int unsigned | ❌ |  | PRI | auto_increment | 设置ID，自增主键 |
| user_id | varchar(50) | ❌ |  | UNI |  | 用户ID，关联users表 |
| notification_enabled | tinyint(1) | ❌ | 1 |  |  | 是否启用通知：1-启用, 0-禁用 |
| notification_email | tinyint(1) | ❌ | 1 |  |  | 是否接收邮件通知 |
| notification_sms | tinyint(1) | ❌ | 0 |  |  | 是否接收短信通知 |
| notification_push | tinyint(1) | ❌ | 1 |  |  | 是否接收推送通知 |
| theme | varchar(20) | ❌ | light |  |  | 界面主题：light-明亮, dark-暗黑, auto-自动 |
| language | varchar(20) | ❌ | zh-CN |  |  | 界面语言：zh-CN, en-US |
| font_size | varchar(20) | ❌ | medium |  |  | 字体大小：small, medium, large |
| auto_save | tinyint(1) | ❌ | 1 |  |  | 是否自动保存草稿 |
| privacy_settings | json | ✅ |  |  |  | 隐私设置JSON，如数据可见范围 |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED | 设置创建时间 |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP | 设置最后更新时间 |

### 外键约束

| 列名 | 引用表 | 引用列 |
|------|--------|--------|
| user_id | users | id |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| PRIMARY | id | ✓ | BTREE |
| uk_user_id | user_id | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `user_settings` (\n  `id` int unsigned NOT NULL AUTO_INCREMENT COMMENT '设置ID，自增主键',\n  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID，关联users表',\n  `notification_enabled` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否启用通知：1-启用, 0-禁用',\n  `notification_email` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否接收邮件通知',\n  `notification_sms` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否接收短信通知',\n  `notification_push` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否接收推送通知',\n  `theme` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'light' COMMENT '界面主题：light-明亮, dark-暗黑, auto-自动',\n  `language` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'zh-CN' COMMENT '界面语言：zh-CN, en-US',\n  `font_size` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'medium' COMMENT '字体大小：small, medium, large',\n  `auto_save` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否自动保存草稿',\n  `privacy_settings` json DEFAULT NULL COMMENT '隐私设置JSON，如数据可见范围',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '设置创建时间',\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '设置最后更新时间',\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_user_id` (`user_id`),\n  CONSTRAINT `fk_user_settings_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户个性化设置表，存储用户偏好和界面配置'
```

---

## users

### 列信息

| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |
|------|------|------|--------|-----|------|------|
| 🔑 id | varchar(50) | ❌ |  | PRI |  | ?????? |
| username | varchar(50) | ❌ |  | UNI |  | ????? |
| password_hash | varchar(255) | ❌ |  |  |  | BCrypt???? |
| full_name | varchar(100) | ❌ |  |  |  | ???? |
| role | varchar(20) | ❌ | parent | MUL |  | ???teacher/parent/admin |
| email | varchar(100) | ✅ |  | UNI |  | ?? |
| phone | varchar(20) | ✅ |  | UNI |  | ??? |
| avatar | varchar(255) | ✅ |  |  |  | ??URL |
| is_active | tinyint(1) | ❌ | 1 |  |  | ???? |
| last_login | datetime | ✅ |  |  |  | ?????? |
| created_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED |  |
| updated_at | datetime | ❌ | CURRENT_TIMESTAMP |  | DEFAULT_GENERATED on update CURRENT_TIMESTAMP |  |

### 索引

| 索引名 | 列 | 唯一 | 类型 |
|--------|-----|------|------|
| idx_role | role |  | BTREE |
| PRIMARY | id | ✓ | BTREE |
| uk_email | email | ✓ | BTREE |
| uk_phone | phone | ✓ | BTREE |
| uk_username | username | ✓ | BTREE |

### 建表语句

```sql
CREATE TABLE `users` (\n  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '??????',\n  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '?????',\n  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'BCrypt????',\n  `full_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '????',\n  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'parent' COMMENT '???teacher/parent/admin',\n  `email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '??',\n  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '???',\n  `avatar` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '??URL',\n  `is_active` tinyint(1) NOT NULL DEFAULT '1' COMMENT '????',\n  `last_login` datetime DEFAULT NULL COMMENT '??????',\n  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,\n  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n  PRIMARY KEY (`id`),\n  UNIQUE KEY `uk_username` (`username`),\n  UNIQUE KEY `uk_email` (`email`),\n  UNIQUE KEY `uk_phone` (`phone`),\n  KEY `idx_role` (`role`)\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
```

---

