# 数据库设计文档 (MySQL)

**数据库**: kindergarten_ai
**版本**: 1.0
**字符集**: utf8mb4
**排序规则**: utf8mb4_unicode_ci
**引擎**: InnoDB

---

## Phase 1: 核心表（7张）- P0优先级

### 1. users（用户表）

```sql
CREATE TABLE `users` (
  `id` VARCHAR(50) NOT NULL COMMENT '用户唯一标识，使用UUID或自定义ID',
  `username` VARCHAR(50) NOT NULL COMMENT '登录用户名，用于认证',
  `password_hash` VARCHAR(255) NOT NULL COMMENT 'BCrypt加密后的密码哈希值',
  `full_name` VARCHAR(100) NOT NULL COMMENT '用户真实姓名',
  `role` VARCHAR(20) NOT NULL DEFAULT 'parent' COMMENT '用户角色：teacher-教师, parent-家长, admin-管理员',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱地址，用于找回密码和通知',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号码，格式如：13800138000',
  `avatar` VARCHAR(255) DEFAULT NULL COMMENT '头像URL或文件路径',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账号是否激活：1-激活, 0-禁用',
  `last_login` DATETIME DEFAULT NULL COMMENT '最后登录时间',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '账号创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '信息最后更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`),
  UNIQUE KEY `uk_email` (`email`),
  UNIQUE KEY `uk_phone` (`phone`),
  KEY `idx_role` (`role`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户基础信息表，存储系统所有用户（教师、家长、管理员）的核心数据';
```

### 2. classes（班级表）

```sql
CREATE TABLE `classes` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '班级ID，自增主键',
  `name` VARCHAR(100) NOT NULL COMMENT '班级名称，如：小一班、大三班',
  `grade` VARCHAR(50) DEFAULT NULL COMMENT '年级/班型：小班(3-4岁)、中班(4-5岁)、大班(5-6岁)',
  `teacher_id` VARCHAR(50) DEFAULT NULL COMMENT '主班教师ID，关联users表',
  `capacity` INT UNSIGNED NOT NULL DEFAULT 30 COMMENT '班级容量，最大可容纳幼儿数',
  `current_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当前在册幼儿数量',
  `school_year` VARCHAR(20) DEFAULT NULL COMMENT '学年，如：2024-2025',
  `classroom_location` VARCHAR(100) DEFAULT NULL COMMENT '教室位置，如：一楼东侧201',
  `description` TEXT DEFAULT NULL COMMENT '班级描述、特色说明',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '班级是否有效：1-在用, 0-已结束',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '班级创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '信息最后更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_teacher_id` (`teacher_id`),
  KEY `idx_grade` (`grade`),
  KEY `idx_is_active` (`is_active`),
  KEY `idx_school_year` (`school_year`),
  CONSTRAINT `fk_classes_teacher` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='班级信息表，管理幼儿园的班级基础数据';
```

### 3. children（幼儿表）

```sql
CREATE TABLE `children` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '幼儿ID，自增主键',
  `name` VARCHAR(50) NOT NULL COMMENT '幼儿姓名',
  `gender` VARCHAR(10) NOT NULL COMMENT '性别：male-男, female-女',
  `birth_date` DATE NOT NULL COMMENT '出生日期，用于计算月龄',
  `age_months` INT UNSIGNED DEFAULT NULL COMMENT '月龄，由birth_date自动计算，3岁10个月=46个月',
  `class_id` INT UNSIGNED DEFAULT NULL COMMENT '所在班级ID，关联classes表',
  `enrollment_date` DATE DEFAULT NULL COMMENT '入园日期',
  `graduation_date` DATE DEFAULT NULL COMMENT '毕业/离园日期',
  `health_status` VARCHAR(20) NOT NULL DEFAULT 'healthy' COMMENT '健康状态：healthy-健康, attention-需关注, special-特殊',
  `development_status` VARCHAR(20) NOT NULL DEFAULT 'normal' COMMENT '发展状态：excellent-优秀, normal-正常, attention-需关注',
  `avatar` VARCHAR(255) DEFAULT NULL COMMENT '头像URL或文件路径',
  `id_card` VARCHAR(20) DEFAULT NULL COMMENT '身份证号码（仅存储加密后的值）',
  `address` TEXT DEFAULT NULL COMMENT '家庭住址',
  `notes` TEXT DEFAULT NULL COMMENT '备注信息，如特殊情况说明',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否在园：1-在园, 0-已离园',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '信息最后更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_name` (`name`),
  KEY `idx_gender` (`gender`),
  KEY `idx_class_id` (`class_id`),
  KEY `idx_birth_date` (`birth_date`),
  KEY `idx_is_active` (`is_active`),
  KEY `idx_age_months` (`age_months`),
  CONSTRAINT `fk_children_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿基础信息表，存储所有在园及历史幼儿的基本数据';
```

### 4. assessments（评估记录表）

```sql
CREATE TABLE `assessments` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评估记录ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `assessor_id` VARCHAR(50) NOT NULL COMMENT '评估人ID（教师），关联users表',
  `assessment_date` DATE NOT NULL COMMENT '评估日期',
  `assessment_type` VARCHAR(50) DEFAULT NULL COMMENT '评估类型：monthly-月度, semester-学期, annual-年度, special-专项',

  -- 五大领域得分（基于WS/T 580-2017标准）
  `health_score` DECIMAL(3,2) DEFAULT NULL COMMENT '健康领域得分，范围1.0-5.0',
  `language_score` DECIMAL(3,2) DEFAULT NULL COMMENT '语言领域得分，范围1.0-5.0',
  `social_score` DECIMAL(3,2) DEFAULT NULL COMMENT '社会领域得分，范围1.0-5.0',
  `science_score` DECIMAL(3,2) DEFAULT NULL COMMENT '科学领域得分，范围1.0-5.0',
  `art_score` DECIMAL(3,2) DEFAULT NULL COMMENT '艺术领域得分，范围1.0-5.0',
  `overall_score` DECIMAL(3,2) DEFAULT NULL COMMENT '综合得分，五大领域的平均分',

  -- AI分析结果（JSON格式存储）
  `prediction_result` JSON DEFAULT NULL COMMENT 'ML预测结果，包含未来发展趋势预测数据',
  `anomaly_result` JSON DEFAULT NULL COMMENT '异常检测结果，标记发展异常的领域和程度',
  `cluster_result` JSON DEFAULT NULL COMMENT '聚类分析结果，幼儿所属发展模式（如均衡型、语言优势型）',
  `recommendations` JSON DEFAULT NULL COMMENT '个性化推荐建议，基于评估结果生成的发展建议',

  `status` VARCHAR(20) NOT NULL DEFAULT 'completed' COMMENT '评估状态：draft-草稿, completed-已完成, reviewed-已审核',
  `notes` TEXT DEFAULT NULL COMMENT '评估备注，记录特殊情况和观察',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评估记录创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_assessor_id` (`assessor_id`),
  KEY `idx_assessment_date` (`assessment_date`),
  KEY `idx_assessment_type` (`assessment_type`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_assessments_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_assessments_assessor` FOREIGN KEY (`assessor_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿发展评估记录表，存储基于政策标准的五大领域评估数据及AI分析结果';
```

### 5. reports（评估报告表）

```sql
CREATE TABLE `reports` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '报告ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `assessment_id` INT UNSIGNED DEFAULT NULL COMMENT '关联的评估记录ID，可为NULL表示综合报告',
  `report_type` VARCHAR(50) NOT NULL DEFAULT 'standard' COMMENT '报告类型：standard-标准报告, intelligent-AI智能报告, custom-自定义',
  `title` VARCHAR(200) NOT NULL COMMENT '报告标题',
  `content` MEDIUMTEXT DEFAULT NULL COMMENT '报告内容，HTML或Markdown格式',
  `file_path` VARCHAR(500) DEFAULT NULL COMMENT '报告文件存储路径，如PDF文件路径',
  `format` VARCHAR(20) NOT NULL DEFAULT 'html' COMMENT '报告格式：html, pdf, markdown, json',
  `status` VARCHAR(20) NOT NULL DEFAULT 'completed' COMMENT '报告状态：generating-生成中, completed-已完成, failed-生成失败',
  `generated_by` VARCHAR(50) NOT NULL DEFAULT 'AI' COMMENT '生成方式：AI-AI生成, manual-人工, template-模板',
  `is_shared` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已分享：1-已分享, 0-未分享',
  `share_code` VARCHAR(100) DEFAULT NULL COMMENT '分享码，用于家长访问报告',
  `share_expires_at` DATETIME DEFAULT NULL COMMENT '分享链接过期时间',
  `view_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '报告查看次数',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '报告生成时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '报告最后更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_share_code` (`share_code`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_assessment_id` (`assessment_id`),
  KEY `idx_report_type` (`report_type`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_reports_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_reports_assessment` FOREIGN KEY (`assessment_id`) REFERENCES `assessments` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评估报告表，存储AI生成的幼儿发展评估报告及分享信息';
```

### 6. observation_records（观察记录表）

```sql
CREATE TABLE `observation_records` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '观察记录ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `observer_id` VARCHAR(50) NOT NULL COMMENT '观察者ID（教师），关联users表',
  `record_type` VARCHAR(50) NOT NULL DEFAULT 'daily' COMMENT '记录类型：daily-日常观察, photo-照片记录, video-视频记录, behavior-行为记录',
  `title` VARCHAR(200) DEFAULT NULL COMMENT '记录标题',
  `content` TEXT NOT NULL COMMENT '观察记录内容详情',
  `observation_date` DATE NOT NULL COMMENT '观察日期',
  `observation_time` TIME DEFAULT NULL COMMENT '观察时间（具体时刻）',
  `location` VARCHAR(100) DEFAULT NULL COMMENT '观察地点，如：教室、户外活动区',
  `domain` VARCHAR(50) DEFAULT NULL COMMENT '相关发展领域：健康、语言、社会、科学、艺术',
  `tags` JSON DEFAULT NULL COMMENT '标签数组，如：["合作", "创造力", "语言表达"]',
  `is_public` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否公开：1-家长可见, 0-仅教师可见',
  `like_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '点赞数量',
  `comment_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '评论数量',
  `media_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '关联媒体文件数量（照片/视频）',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_observer_id` (`observer_id`),
  KEY `idx_observation_date` (`observation_date`),
  KEY `idx_record_type` (`record_type`),
  KEY `idx_domain` (`domain`),
  KEY `idx_is_public` (`is_public`),
  CONSTRAINT `fk_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_records_observer` FOREIGN KEY (`observer_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='观察记录表，教师记录幼儿日常表现、行为和发展情况';
```

### 7. notifications（通知消息表）

```sql
CREATE TABLE `notifications` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '通知ID，自增主键',
  `user_id` VARCHAR(50) NOT NULL COMMENT '接收用户ID，关联users表',
  `type` VARCHAR(50) NOT NULL COMMENT '通知类型：assessment-评估, report-报告, alert-预警, system-系统, message-消息',
  `title` VARCHAR(200) NOT NULL COMMENT '通知标题',
  `content` TEXT DEFAULT NULL COMMENT '通知内容详情',
  `link` VARCHAR(500) DEFAULT NULL COMMENT '相关链接，点击通知后跳转的URL',
  `related_id` INT UNSIGNED DEFAULT NULL COMMENT '关联业务ID，如assessment_id或report_id',
  `is_read` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已读：1-已读, 0-未读',
  `priority` VARCHAR(20) NOT NULL DEFAULT 'normal' COMMENT '优先级：high-高, normal-普通, low-低',
  `expires_at` DATETIME DEFAULT NULL COMMENT '通知过期时间，过期后自动清理',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '通知创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_type` (`type`),
  KEY `idx_is_read` (`is_read`),
  KEY `idx_priority` (`priority`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_expires_at` (`expires_at`),
  CONSTRAINT `fk_notifications_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统通知表，推送评估结果、报告生成、预警信息等通知给用户';
```

---

## Phase 2: 扩展表（15张）- P1优先级

### 8. user_settings（用户设置表）

```sql
CREATE TABLE `user_settings` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '设置ID，自增主键',
  `user_id` VARCHAR(50) NOT NULL COMMENT '用户ID，关联users表',
  `notification_enabled` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用通知：1-启用, 0-禁用',
  `notification_email` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否接收邮件通知',
  `notification_sms` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否接收短信通知',
  `notification_push` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否接收推送通知',
  `theme` VARCHAR(20) NOT NULL DEFAULT 'light' COMMENT '界面主题：light-明亮, dark-暗黑, auto-自动',
  `language` VARCHAR(20) NOT NULL DEFAULT 'zh-CN' COMMENT '界面语言：zh-CN, en-US',
  `font_size` VARCHAR(20) NOT NULL DEFAULT 'medium' COMMENT '字体大小：small, medium, large',
  `auto_save` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否自动保存草稿',
  `privacy_settings` JSON DEFAULT NULL COMMENT '隐私设置JSON，如数据可见范围',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '设置创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '设置最后更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_id` (`user_id`),
  CONSTRAINT `fk_user_settings_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户个性化设置表，存储用户偏好和界面配置';
```

### 9. user_sessions（用户会话表）

```sql
CREATE TABLE `user_sessions` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话ID，自增主键',
  `user_id` VARCHAR(50) NOT NULL COMMENT '用户ID，关联users表',
  `session_token` VARCHAR(255) NOT NULL COMMENT '会话令牌，JWT或随机生成的token',
  `device_type` VARCHAR(50) DEFAULT NULL COMMENT '设备类型：mobile-手机, tablet-平板, desktop-桌面',
  `device_id` VARCHAR(100) DEFAULT NULL COMMENT '设备唯一标识',
  `ip_address` VARCHAR(50) DEFAULT NULL COMMENT '登录IP地址',
  `user_agent` TEXT DEFAULT NULL COMMENT '用户代理字符串（浏览器信息）',
  `last_activity` DATETIME NOT NULL COMMENT '最后活动时间',
  `expires_at` DATETIME NOT NULL COMMENT '会话过期时间',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '会话创建时间（登录时间）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_session_token` (`session_token`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_expires_at` (`expires_at`),
  KEY `idx_last_activity` (`last_activity`),
  CONSTRAINT `fk_user_sessions_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户会话表，管理用户登录状态和设备信息';
```

### 10. user_class_relations（用户班级关系表）

```sql
CREATE TABLE `user_class_relations` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关系ID，自增主键',
  `user_id` VARCHAR(50) NOT NULL COMMENT '用户ID（教师或家长），关联users表',
  `class_id` INT UNSIGNED NOT NULL COMMENT '班级ID，关联classes表',
  `role_in_class` VARCHAR(50) NOT NULL COMMENT '班级中角色：main_teacher-主班, assistant_teacher-配班, parent-家长',
  `join_date` DATE NOT NULL COMMENT '加入班级日期',
  `leave_date` DATE DEFAULT NULL COMMENT '离开班级日期',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '关系是否有效：1-有效, 0-已失效',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_class_id` (`class_id`),
  KEY `idx_role_in_class` (`role_in_class`),
  KEY `idx_is_active` (`is_active`),
  CONSTRAINT `fk_user_class_relations_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_user_class_relations_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户班级关系表，记录教师和家长与班级的关联关系';
```

### 11. child_development_scores（幼儿发展得分历史表）

```sql
CREATE TABLE `child_development_scores` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '得分记录ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `assessment_id` INT UNSIGNED DEFAULT NULL COMMENT '关联的评估记录ID',
  `assessment_date` DATE NOT NULL COMMENT '评估日期',
  `health_score` DECIMAL(3,2) DEFAULT NULL COMMENT '健康领域得分',
  `language_score` DECIMAL(3,2) DEFAULT NULL COMMENT '语言领域得分',
  `social_score` DECIMAL(3,2) DEFAULT NULL COMMENT '社会领域得分',
  `science_score` DECIMAL(3,2) DEFAULT NULL COMMENT '科学领域得分',
  `art_score` DECIMAL(3,2) DEFAULT NULL COMMENT '艺术领域得分',
  `overall_score` DECIMAL(3,2) DEFAULT NULL COMMENT '综合得分',
  `percentile_rank` DECIMAL(5,2) DEFAULT NULL COMMENT '百分位排名，与同龄幼儿对比',
  `status` VARCHAR(20) DEFAULT NULL COMMENT '评估结论：excellent-优秀, good-良好, normal-正常, attention-需关注',
  `assessor_id` VARCHAR(50) DEFAULT NULL COMMENT '评估人ID，关联users表',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_assessment_id` (`assessment_id`),
  KEY `idx_assessment_date` (`assessment_date`),
  CONSTRAINT `fk_dev_scores_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_dev_scores_assessment` FOREIGN KEY (`assessment_id`) REFERENCES `assessments` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿发展得分历史表，记录每次评估的详细得分，用于趋势分析';
```

### 12. child_health_records（幼儿健康档案表）

```sql
CREATE TABLE `child_health_records` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '健康记录ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `record_date` DATE NOT NULL COMMENT '记录日期',
  `height` DECIMAL(5,2) DEFAULT NULL COMMENT '身高（厘米）',
  `weight` DECIMAL(5,2) DEFAULT NULL COMMENT '体重（千克）',
  `bmi` DECIMAL(4,2) DEFAULT NULL COMMENT 'BMI指数，自动计算',
  `vision_left` VARCHAR(10) DEFAULT NULL COMMENT '左眼视力，如：5.0',
  `vision_right` VARCHAR(10) DEFAULT NULL COMMENT '右眼视力',
  `hearing_status` VARCHAR(20) DEFAULT NULL COMMENT '听力状态：normal-正常, attention-需关注',
  `blood_type` VARCHAR(10) DEFAULT NULL COMMENT '血型：A, B, AB, O',
  `allergies` TEXT DEFAULT NULL COMMENT '过敏史，如：海鲜过敏、花粉过敏',
  `medical_history` TEXT DEFAULT NULL COMMENT '病史记录',
  `vaccinations` JSON DEFAULT NULL COMMENT '疫苗接种记录JSON',
  `special_needs` TEXT DEFAULT NULL COMMENT '特殊需求说明',
  `doctor_notes` TEXT DEFAULT NULL COMMENT '医生备注',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_record_date` (`record_date`),
  CONSTRAINT `fk_health_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿健康档案表，记录体检、疫苗、过敏等健康信息';
```

### 13. parent_child_relations（家长幼儿关系表）

```sql
CREATE TABLE `parent_child_relations` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关系ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `parent_id` VARCHAR(50) DEFAULT NULL COMMENT '家长用户ID，关联users表，可为NULL表示未注册用户',
  `parent_name` VARCHAR(50) NOT NULL COMMENT '家长姓名',
  `parent_phone` VARCHAR(20) NOT NULL COMMENT '家长手机号',
  `relationship` VARCHAR(20) NOT NULL COMMENT '关系：father-父亲, mother-母亲, grandfather-爷爷/外公, grandmother-奶奶/外婆, other-其他',
  `is_primary` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否主要联系人：1-是, 0-否',
  `is_emergency` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否紧急联系人',
  `occupation` VARCHAR(100) DEFAULT NULL COMMENT '职业',
  `work_unit` VARCHAR(200) DEFAULT NULL COMMENT '工作单位',
  `can_pickup` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否有接送权限',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_parent_id` (`parent_id`),
  KEY `idx_parent_phone` (`parent_phone`),
  KEY `idx_is_primary` (`is_primary`),
  CONSTRAINT `fk_parent_child_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_parent_child_parent` FOREIGN KEY (`parent_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='家长幼儿关系表，记录家长与幼儿的亲属关系和联系方式';
```

### 14. record_media（观察记录媒体表）

```sql
CREATE TABLE `record_media` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '媒体ID，自增主键',
  `record_id` INT UNSIGNED NOT NULL COMMENT '观察记录ID，关联observation_records表',
  `media_type` VARCHAR(20) NOT NULL COMMENT '媒体类型：photo-照片, video-视频, audio-音频',
  `file_url` VARCHAR(500) NOT NULL COMMENT '文件存储URL或路径',
  `file_name` VARCHAR(255) NOT NULL COMMENT '原始文件名',
  `file_size` INT UNSIGNED DEFAULT NULL COMMENT '文件大小（字节）',
  `mime_type` VARCHAR(100) DEFAULT NULL COMMENT 'MIME类型，如：image/jpeg',
  `duration` INT UNSIGNED DEFAULT NULL COMMENT '时长（秒），仅视频/音频',
  `thumbnail_url` VARCHAR(500) DEFAULT NULL COMMENT '缩略图URL',
  `width` INT UNSIGNED DEFAULT NULL COMMENT '图片/视频宽度（像素）',
  `height` INT UNSIGNED DEFAULT NULL COMMENT '图片/视频高度（像素）',
  `display_order` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '显示顺序',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
  PRIMARY KEY (`id`),
  KEY `idx_record_id` (`record_id`),
  KEY `idx_media_type` (`media_type`),
  CONSTRAINT `fk_record_media_record` FOREIGN KEY (`record_id`) REFERENCES `observation_records` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='观察记录媒体文件表，存储照片、视频等附件信息';
```

### 15. record_comments（观察记录评论表）

```sql
CREATE TABLE `record_comments` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评论ID，自增主键',
  `record_id` INT UNSIGNED NOT NULL COMMENT '观察记录ID，关联observation_records表',
  `user_id` VARCHAR(50) NOT NULL COMMENT '评论用户ID，关联users表',
  `content` TEXT NOT NULL COMMENT '评论内容',
  `parent_comment_id` INT UNSIGNED DEFAULT NULL COMMENT '父评论ID，用于回复评论',
  `is_deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已删除：1-已删除, 0-正常',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评论时间',
  PRIMARY KEY (`id`),
  KEY `idx_record_id` (`record_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_parent_comment_id` (`parent_comment_id`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_record_comments_record` FOREIGN KEY (`record_id`) REFERENCES `observation_records` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_record_comments_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_record_comments_parent` FOREIGN KEY (`parent_comment_id`) REFERENCES `record_comments` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='观察记录评论表，教师和家长可对记录进行评论互动';
```

### 16. record_likes（观察记录点赞表）

```sql
CREATE TABLE `record_likes` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '点赞ID，自增主键',
  `record_id` INT UNSIGNED NOT NULL COMMENT '观察记录ID，关联observation_records表',
  `user_id` VARCHAR(50) NOT NULL COMMENT '点赞用户ID，关联users表',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '点赞时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_record_user` (`record_id`, `user_id`) COMMENT '同一用户对同一记录只能点赞一次',
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `fk_record_likes_record` FOREIGN KEY (`record_id`) REFERENCES `observation_records` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_record_likes_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='观察记录点赞表，记录用户对观察记录的点赞行为';
```

### 17. report_shares（报告分享记录表）

```sql
CREATE TABLE `report_shares` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '分享记录ID，自增主键',
  `report_id` INT UNSIGNED NOT NULL COMMENT '报告ID，关联reports表',
  `share_code` VARCHAR(100) NOT NULL COMMENT '分享码，唯一标识',
  `share_url` VARCHAR(500) NOT NULL COMMENT '分享链接URL',
  `shared_by` VARCHAR(50) NOT NULL COMMENT '分享人ID，关联users表',
  `shared_to` VARCHAR(100) DEFAULT NULL COMMENT '分享目标（手机号或邮箱）',
  `access_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '访问次数',
  `last_access_at` DATETIME DEFAULT NULL COMMENT '最后访问时间',
  `expires_at` DATETIME NOT NULL COMMENT '分享链接过期时间',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '分享是否有效：1-有效, 0-已失效',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '分享创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_share_code` (`share_code`),
  KEY `idx_report_id` (`report_id`),
  KEY `idx_shared_by` (`shared_by`),
  KEY `idx_expires_at` (`expires_at`),
  CONSTRAINT `fk_report_shares_report` FOREIGN KEY (`report_id`) REFERENCES `reports` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_report_shares_user` FOREIGN KEY (`shared_by`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='报告分享记录表，管理报告的分享链接和访问统计';
```

### 18. class_statistics（班级统计表）

```sql
CREATE TABLE `class_statistics` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '统计ID，自增主键',
  `class_id` INT UNSIGNED NOT NULL COMMENT '班级ID，关联classes表',
  `stat_date` DATE NOT NULL COMMENT '统计日期',
  `total_children` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '在册幼儿总数',
  `present_children` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当日出勤人数',
  `attendance_rate` DECIMAL(5,2) DEFAULT NULL COMMENT '出勤率（百分比）',
  `avg_health_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级平均健康得分',
  `avg_language_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级平均语言得分',
  `avg_social_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级平均社会得分',
  `avg_science_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级平均科学得分',
  `avg_art_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级平均艺术得分',
  `avg_overall_score` DECIMAL(3,2) DEFAULT NULL COMMENT '班级综合平均分',
  `assessment_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当月评估次数',
  `observation_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当月观察记录数',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '统计生成时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_class_date` (`class_id`, `stat_date`) COMMENT '每个班级每天只有一条统计记录',
  KEY `idx_stat_date` (`stat_date`),
  CONSTRAINT `fk_class_statistics_class` FOREIGN KEY (`class_id`) REFERENCES `classes` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='班级统计表，每日汇总班级的出勤、评估、发展得分等数据';
```

### 19. domain_analysis（领域分析表）

```sql
CREATE TABLE `domain_analysis` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '分析ID，自增主键',
  `entity_type` VARCHAR(20) NOT NULL COMMENT '实体类型：child-幼儿, class-班级',
  `entity_id` INT UNSIGNED NOT NULL COMMENT '实体ID（child_id或class_id）',
  `domain` VARCHAR(50) NOT NULL COMMENT '发展领域：健康、语言、社会、科学、艺术',
  `analysis_date` DATE NOT NULL COMMENT '分析日期',
  `current_score` DECIMAL(3,2) DEFAULT NULL COMMENT '当前得分',
  `previous_score` DECIMAL(3,2) DEFAULT NULL COMMENT '上次得分',
  `score_change` DECIMAL(3,2) DEFAULT NULL COMMENT '得分变化',
  `percentile_rank` DECIMAL(5,2) DEFAULT NULL COMMENT '百分位排名',
  `trend` VARCHAR(20) DEFAULT NULL COMMENT '发展趋势：rising-上升, stable-稳定, declining-下降',
  `strengths` JSON DEFAULT NULL COMMENT '优势项JSON数组',
  `weaknesses` JSON DEFAULT NULL COMMENT '薄弱项JSON数组',
  `recommendations` JSON DEFAULT NULL COMMENT '改进建议JSON数组',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '分析生成时间',
  PRIMARY KEY (`id`),
  KEY `idx_entity` (`entity_type`, `entity_id`),
  KEY `idx_domain` (`domain`),
  KEY `idx_analysis_date` (`analysis_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='领域分析表，针对五大发展领域进行深度分析和趋势跟踪';
```

### 20. ai_chat_sessions（AI聊天会话表）

```sql
CREATE TABLE `ai_chat_sessions` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话ID，自增主键',
  `session_id` VARCHAR(100) NOT NULL COMMENT '会话唯一标识，UUID',
  `user_id` VARCHAR(50) NOT NULL COMMENT '用户ID，关联users表',
  `context_type` VARCHAR(50) DEFAULT NULL COMMENT '会话上下文类型：general-通用, child_report-幼儿报告, policy_qa-政策问答',
  `context_id` INT UNSIGNED DEFAULT NULL COMMENT '上下文关联ID，如child_id',
  `status` VARCHAR(20) NOT NULL DEFAULT 'active' COMMENT '会话状态：active-活跃, ended-已结束',
  `message_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '消息数量',
  `metadata` JSON DEFAULT NULL COMMENT '会话元数据JSON',
  `start_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '会话开始时间',
  `end_time` DATETIME DEFAULT NULL COMMENT '会话结束时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_session_id` (`session_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_start_time` (`start_time`),
  CONSTRAINT `fk_ai_chat_sessions_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI聊天会话表，管理用户与AI助手的对话会话';
```

### 21. ai_chat_messages（AI聊天消息表）

```sql
CREATE TABLE `ai_chat_messages` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息ID，自增主键',
  `session_id` VARCHAR(100) NOT NULL COMMENT '会话ID，关联ai_chat_sessions表',
  `message_id` VARCHAR(100) NOT NULL COMMENT '消息唯一标识，UUID',
  `role` VARCHAR(20) NOT NULL COMMENT '角色：user-用户, assistant-AI助手, system-系统',
  `content` TEXT NOT NULL COMMENT '消息内容',
  `resources` JSON DEFAULT NULL COMMENT '相关资源JSON，如政策文档链接',
  `attachments` JSON DEFAULT NULL COMMENT '附件信息JSON',
  `parent_message_id` VARCHAR(100) DEFAULT NULL COMMENT '父消息ID，用于重新生成',
  `tokens_used` INT UNSIGNED DEFAULT NULL COMMENT 'AI调用消耗的token数',
  `confidence_score` DECIMAL(3,2) DEFAULT NULL COMMENT 'AI回答置信度（0.00-1.00）',
  `processing_time` INT UNSIGNED DEFAULT NULL COMMENT 'AI处理耗时（毫秒）',
  `is_liked` TINYINT(1) DEFAULT NULL COMMENT '用户反馈：1-赞, 0-踩, NULL-未反馈',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '消息创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_message_id` (`message_id`),
  KEY `idx_session_id` (`session_id`),
  KEY `idx_role` (`role`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_ai_chat_messages_session` FOREIGN KEY (`session_id`) REFERENCES `ai_chat_sessions` (`session_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI聊天消息表，存储对话的每条消息及AI响应详情';
```

### 22. ai_insights（AI洞察表）

```sql
CREATE TABLE `ai_insights` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '洞察ID，自增主键',
  `insight_type` VARCHAR(50) NOT NULL COMMENT '洞察类型：analysis-分析, prediction-预测, alert-预警, suggestion-建议',
  `entity_type` VARCHAR(20) NOT NULL COMMENT '实体类型：child-幼儿, class-班级, general-全局',
  `entity_id` INT UNSIGNED DEFAULT NULL COMMENT '实体ID',
  `title` VARCHAR(200) NOT NULL COMMENT '洞察标题',
  `content` TEXT NOT NULL COMMENT '洞察内容详情',
  `data_basis` JSON DEFAULT NULL COMMENT '数据依据JSON，洞察基于的数据来源',
  `suggestions` JSON DEFAULT NULL COMMENT '建议列表JSON',
  `priority` VARCHAR(20) NOT NULL DEFAULT 'medium' COMMENT '优先级：high-高, medium-中, low-低',
  `confidence_score` DECIMAL(3,2) DEFAULT NULL COMMENT 'AI置信度（0.00-1.00）',
  `is_read` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已读',
  `is_actioned` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已采取行动',
  `valid_until` DATETIME DEFAULT NULL COMMENT '洞察有效期',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '洞察生成时间',
  PRIMARY KEY (`id`),
  KEY `idx_entity` (`entity_type`, `entity_id`),
  KEY `idx_insight_type` (`insight_type`),
  KEY `idx_priority` (`priority`),
  KEY `idx_is_read` (`is_read`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI洞察表，存储AI系统生成的分析洞察、预警和建议';
```

---

## 初始化SQL脚本

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS `kindergarten_ai`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `kindergarten_ai`;

-- 按顺序执行上述所有CREATE TABLE语句
-- ...（将上述所有表按顺序复制到此处）

-- 创建初始管理员账户
INSERT INTO `users` (`id`, `username`, `password_hash`, `full_name`, `role`, `is_active`)
VALUES
  ('admin_001', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU7hqgvR5D3i', '系统管理员', 'admin', 1);
-- 密码: admin123

-- 创建初始测试班级
INSERT INTO `classes` (`name`, `grade`, `school_year`, `is_active`)
VALUES
  ('小一班', '小班', '2024-2025', 1),
  ('中一班', '中班', '2024-2025', 1),
  ('大一班', '大班', '2024-2025', 1);
```

---

## 索引优化建议

### 复合索引
```sql
-- 优化常见查询场景
ALTER TABLE `assessments` ADD INDEX `idx_child_date` (`child_id`, `assessment_date`);
ALTER TABLE `observation_records` ADD INDEX `idx_child_date` (`child_id`, `observation_date`);
ALTER TABLE `notifications` ADD INDEX `idx_user_read` (`user_id`, `is_read`);
ALTER TABLE `reports` ADD INDEX `idx_child_type` (`child_id`, `report_type`);
```

### 全文索引（用于内容搜索）
```sql
-- 为需要全文搜索的字段添加全文索引
ALTER TABLE `observation_records` ADD FULLTEXT INDEX `ft_content` (`content`);
ALTER TABLE `reports` ADD FULLTEXT INDEX `ft_content` (`content`);
```

---

## 数据库配置建议

### my.cnf 配置
```ini
[mysqld]
# 字符集设置
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci

# InnoDB设置
innodb_buffer_pool_size=256M
innodb_log_file_size=64M
innodb_flush_log_at_trx_commit=2

# 连接设置
max_connections=200
max_allowed_packet=64M

# 查询缓存（MySQL 5.7）
# query_cache_size=32M
# query_cache_type=1

# 慢查询日志
slow_query_log=1
long_query_time=2
```

---

**文档版本**: 1.0
**最后更新**: 2025-11-10
**数据库引擎**: MySQL 5.7+ / MySQL 8.0+
**预计表数量**: Phase 1: 7张, Phase 2: 15张, 总计: 22张
