# 前端API和数据表汇总（去重合并版）

## 一、API端点汇总

### 1.1 认证相关 (5个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/auth/login | POST | 用户登录 | LoginView |
| /api/auth/logout | POST | 用户退出 | ProfileView |
| /api/auth/me | GET | 获取当前用户信息 | ResponsiveLayout |
| /api/auth/refresh | POST | 刷新令牌 | LoginView |
| /api/auth/forgot-password | POST | 忘记密码 | LoginView |

### 1.2 用户管理 (8个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/user/profile | GET | 获取用户资料 | ProfileView |
| /api/user/profile | PUT | 更新用户资料 | ProfileView |
| /api/user/settings | GET | 获取用户设置 | ProfileView |
| /api/user/settings | PUT | 更新用户设置 | ProfileView |
| /api/user/statistics | GET | 获取用户统计 | ProfileView, HomeView |
| /api/user/change-password | POST | 修改密码 | ProfileView |
| /api/user/upload-avatar | POST | 上传头像 | ProfileView |
| /api/user/switch-role | POST | 切换角色 | ResponsiveLayout |
| /api/user/class | GET | 获取班级信息 | ProfileView |

### 1.3 幼儿管理 (8个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/children | GET | 获取幼儿列表 | PhotoRecordPage, ChildrenView |
| /api/children | POST | 添加幼儿 | ChildrenView |
| /api/children/{id} | GET | 获取幼儿详情 | ChildrenView |
| /api/children/{id} | PUT | 更新幼儿信息 | ChildrenView |
| /api/children/{id} | DELETE | 删除幼儿 | ChildrenView |
| /api/children/search | GET | 搜索幼儿 | ChildrenView |
| /api/children/statistics | GET | 获取幼儿统计 | ChildrenView |
| /api/children/import | POST | 批量导入 | ChildrenView |
| /api/children/export | GET | 导出数据 | ChildrenView |
| /api/children/{id}/quick-assess | POST | 快速评估 | ChildrenView |
| /api/children/{id}/generate-report | POST | 生成报告 | ChildrenView |

### 1.4 班级管理 (1个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/classes | GET | 获取班级列表 | PhotoRecordPage |

### 1.5 评估报告 (7个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/reports | GET | 获取报告列表 | ReportsView |
| /api/reports/{id} | GET | 获取报告详情 | ReportsView |
| /api/reports/{id} | DELETE | 删除报告 | ReportsView |
| /api/reports/ai-generate | POST | AI生成报告 | ReportsView |
| /api/reports/{id}/download | GET | 下载报告 | ReportsView |
| /api/reports/{id}/share | POST | 分享报告 | ReportsView |
| /api/reports/{id}/status | PUT | 更新报告状态 | ReportsView |
| /api/reports/batch-export | POST | 批量导出 | ReportsView |

### 1.6 观察记录 (8个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/records | GET | 获取记录列表 | RecordsView |
| /api/records/create | POST | 创建记录 | PhotoRecordPage, RecordsView |
| /api/records/{id} | DELETE | 删除记录 | RecordsView |
| /api/records/{id}/like | POST | 点赞记录 | RecordsView |
| /api/records/{id}/like | DELETE | 取消点赞 | RecordsView |
| /api/records/{id}/comment | POST | 发表评论 | RecordsView |
| /api/records/{id}/comments | GET | 获取评论 | RecordsView |
| /api/records/{id}/share | POST | 分享记录 | RecordsView |
| /api/records/statistics | GET | 获取记录统计 | RecordsView |
| /api/records/templates | GET | 获取记录模板 | PhotoRecordPage |

### 1.7 数据分析 (8个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/analysis/class-stats | GET | 班级统计数据 | AnalysisView |
| /api/analysis/child-stats | GET | 幼儿统计数据 | AnalysisView |
| /api/analysis/trends | GET | 发展趋势 | AnalysisView |
| /api/analysis/ability-distribution | GET | 能力分布 | AnalysisView |
| /api/analysis/domain-comparison | GET | 领域对比 | AnalysisView |
| /api/analysis/ai-insights | GET | AI洞察 | AnalysisView |
| /api/analysis/class-ranking | GET | 班级排名 | AnalysisView |
| /api/analysis/export | POST | 导出分析 | AnalysisView |

### 1.8 知识图谱 (8个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/knowledge-graph | GET | 获取知识图谱 | KnowledgeGraphView |
| /api/knowledge-graph/search | GET | 搜索知识点 | KnowledgeGraphView |
| /api/knowledge-graph/entity/{id} | GET | 获取实体详情 | KnowledgeGraphView |
| /api/knowledge-graph/hierarchy | GET | 获取层级数据 | KnowledgeGraphView |
| /api/knowledge-graph/ai-insights | GET | 获取AI洞察 | KnowledgeGraphView |
| /api/knowledge-graph/export | POST | 导出图谱 | KnowledgeGraphView |
| /api/knowledge-graph/policies | GET | 获取政策原文 | KnowledgeGraphView |
| /api/knowledge-graph/recommendations | GET | 获取推荐内容 | KnowledgeGraphView |

### 1.9 AI功能 (11个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/ai/chat | POST | AI对话 | AIChatView |
| /api/ai/chat/history | GET | 获取聊天历史 | AIChatView |
| /api/ai/chat/suggestions | GET | 获取快速问题 | AIChatView |
| /api/ai/chat/feedback | POST | 消息反馈 | AIChatView |
| /api/ai/chat/regenerate | POST | 重新生成 | AIChatView |
| /api/ai/chat/session | POST | 创建会话 | AIChatView |
| /api/ai/chat/session/end | POST | 结束会话 | AIChatView |
| /api/ai/chat/upload | POST | 上传文件 | AIChatView |
| /api/ai/voice-to-text | POST | 语音转文字 | PhotoRecordPage, AIChatView |
| /api/ai/analyze-record | POST | AI分析记录 | PhotoRecordPage |
| /api/ai/knowledge/search | GET | 搜索知识库 | AIChatView |

### 1.10 通用功能 (6个)

| API端点 | 方法 | 功能说明 | 使用组件 |
|---------|------|----------|----------|
| /api/dashboard/overview | GET | 仪表盘概览 | HomeView |
| /api/notifications | GET | 获取通知 | ResponsiveLayout |
| /api/upload/image | POST | 上传图片 | PhotoRecordPage |
| /api/feedback | POST | 提交反馈 | ProfileView |
| /api/resources | GET | 获取教学资源 | ProfileView |

## 二、数据表汇总

### 2.1 用户相关表 (8张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| users | 用户基础信息 | id, username, password_hash, full_name, role, email, phone, avatar |
| user_settings | 用户设置 | user_id, notification_*, theme, font_size, auto_save |
| user_roles | 用户角色关系 | user_id, role_type, is_active, class_id, child_id |
| user_tokens | 令牌管理 | user_id, token_type, token_hash, expires_at |
| user_sessions | 会话管理 | user_id, session_token, device_type, last_activity |
| user_statistics | 用户统计 | user_id, stat_date, work_days, assessments_count |
| user_class_relations | 用户班级关系 | user_id, class_id, role_in_class |
| user_dashboard_settings | 仪表盘设置 | user_id, show_*, dashboard_layout |

### 2.2 幼儿相关表 (7张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| children | 幼儿基础信息 | id, name, gender, birth_date, age_months, class_id |
| child_development_scores | 发展得分 | child_id, assessment_date, *_score, overall_score |
| child_development_trends | 发展趋势 | child_id, record_date, *_score, height, weight |
| child_health_records | 健康记录 | child_id, height, weight, vision_*, allergies |
| child_emergency_contacts | 紧急联系人 | child_id, contact_name, contact_phone, relationship |
| child_attendance | 考勤记录 | child_id, attendance_date, check_in_time, status |
| parent_child_relations | 家长关系 | child_id, parent_id, relationship, is_primary |

### 2.3 班级相关表 (2张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| classes | 班级信息 | id, name, grade, teacher_id, capacity, school_year |
| class_statistics | 班级统计 | class_id, stat_date, total_children, avg_score |

### 2.4 评估相关表 (4张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| assessments | 评估记录 | id, child_id, assessor_id, assessment_type, status |
| assessment_domains | 评估领域得分 | assessment_id, domain_name, score, level |
| assessment_items | 评估项目明细 | assessment_id, item_code, result, score |
| assessment_standards | 评估标准 | standard_code, domain, age_range, evaluation_method |

### 2.5 报告相关表 (7张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| reports | 报告主表 | id, child_id, report_type, title, status, content |
| report_domains | 报告领域数据 | report_id, domain_name, score, trend, analysis |
| report_items | 报告项目 | report_id, domain, item_code, result, score |
| report_templates | 报告模板 | name, type, structure, domains, is_default |
| report_shares | 报告分享 | report_id, share_code, share_url, expires_at |
| report_generation_tasks | AI生成任务 | task_id, child_id, status, progress |
| report_statistics | 报告统计 | report_id, overall_score, percentile_rank |

### 2.6 观察记录相关表 (9张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| observation_records | 观察记录主表 | id, child_id, observer_id, record_type, content |
| record_media | 记录媒体 | record_id, media_type, url, file_size, duration |
| record_interactions | 记录互动 | record_id, user_id, interaction_type |
| record_comments | 记录评论 | record_id, user_id, content, parent_comment_id |
| record_shares | 记录分享 | record_id, shared_by, share_type, share_url |
| record_categories | 记录分类 | name, type, icon, color, display_order |
| record_tags | 记录标签 | name, usage_count, category, is_recommended |
| record_tag_relations | 标签关联 | record_id, tag_id |
| record_templates | 记录模板 | name, content, category, placeholders |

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


### 2.8 知识图谱相关表 (6张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| knowledge_entities | 知识实体 | entity_type, entity_name, domain, age_range |
| knowledge_relations | 知识关系 | from_entity_id, to_entity_id, relation_type |
| knowledge_indicators | 知识指标 | indicator_code, domain, measurement_method |
| knowledge_graph_stats | 图谱统计 | total_entities, total_relations, accuracy_rate |
| knowledge_search_logs | 搜索日志 | keyword, domain_filter, result_count |
| policies | 政策文档 | policy_code, policy_name, content, status |

### 2.9 系统相关表 (11张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| notifications | 通知消息 | user_id, type, title, content, is_read |
| activity_logs | 活动日志 | user_id, action_type, target_id, ip_address |
| login_logs | 登录日志 | user_id, login_type, status, ip_address |
| feedback | 用户反馈 | user_id, type, content, status, response |
| teaching_resources | 教学资源 | title, type, file_url, download_count |
| tasks | 任务管理 | user_id, child_id, task_type, status |
| attention_alerts | 关注提醒 | child_id, alert_type, alert_level |
| quick_actions_log | 快捷操作日志 | user_id, action_type, executed_at |
| growth_milestones | 成长里程碑 | child_id, milestone_type, achieved_date |
| uploaded_files | 上传文件 | user_id, file_type, file_path, purpose |
| import_logs | 导入日志 | import_type, success_count, failed_count |

### 2.10 分析相关表 (6张)

| 表名 | 功能说明 | 主要字段 |
|------|----------|----------|
| domain_analysis | 领域分析 | entity_id, domain, current_score, percentile_rank |
| analysis_cache | 分析缓存 | cache_key, result_data, expires_at |
| trend_predictions | 趋势预测 | entity_id, predicted_value, confidence_interval |
| comparative_analysis | 对比分析 | base_entity_id, compare_entity_id, key_differences |
| dashboard_cache | 仪表盘缓存 | user_id, cache_data, expires_at |
| dashboard_insights | 数据洞察 | user_id, metric_name, metric_value, trend |

## 三、统计汇总

### 3.1 总体统计
- **API端点总数**: 76个
  - GET: 38个
  - POST: 30个
  - PUT: 4个
  - DELETE: 4个
- **数据表总数**: 64张
- **涉及组件**: 11个前端Vue组件

### 3.2 共享资源
**多组件使用的API**:
- GET /api/children (PhotoRecordPage, ChildrenView)
- POST /api/ai/voice-to-text (PhotoRecordPage, AIChatView)
- POST /api/records/create (PhotoRecordPage, RecordsView)

**多组件使用的数据表**:
- users表 (ResponsiveLayout, LoginView, ProfileView)
- classes表 (ResponsiveLayout, PhotoRecordPage, ChildrenView)
- children表 (PhotoRecordPage, ChildrenView)
- observation_records表 (PhotoRecordPage, RecordsView)
- record_media表 (PhotoRecordPage, RecordsView)

## 四、开发优先级建议

### 高优先级（核心功能）
1. 认证相关API (5个)
2. 用户管理基础API (4个)
3. 幼儿管理CRUD (5个)
4. 观察记录创建和查看 (4个)

### 中优先级（业务功能）
1. 评估报告功能 (7个)
2. 班级管理 (1个)
3. 数据分析基础 (4个)
4. 通知系统 (1个)

### 低优先级（增强功能）
1. AI对话功能 (11个)
2. 知识图谱 (8个)
3. 高级分析 (4个)
4. 批量操作和导出 (4个)

## 五、注意事项

1. **数据一致性**: users、children、classes是核心表，被多个组件引用
2. **权限控制**: 所有API需要实现基于角色的访问控制(teacher/parent)
3. **性能优化**: 列表类API需要支持分页、筛选、排序
4. **缓存策略**: 统计和分析类API建议实现缓存机制
5. **事务处理**: 涉及多表操作的API需要事务支持