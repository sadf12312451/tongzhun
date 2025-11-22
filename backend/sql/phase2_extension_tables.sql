-- ============================================
-- Phase 2: 扩展表 SQL 脚本（13张表）
-- 数据库: kindergarten_ai
-- 版本: 1.0
-- 创建时间: 2025-11-21
-- 说明: 仅包含扩展表，需要先创建Phase 1核心表
-- ============================================

USE `kindergarten_ai`;

-- ============================================
-- 1. user_settings（用户设置表）
-- ============================================
CREATE TABLE IF NOT EXISTS `user_settings` (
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

-- ============================================
-- 2. user_sessions（用户会话表）
-- ============================================
CREATE TABLE IF NOT EXISTS `user_sessions` (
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

-- ============================================
-- 3. user_class_relations（用户班级关系表）
-- ============================================
CREATE TABLE IF NOT EXISTS `user_class_relations` (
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

-- ============================================
-- 4. child_development_scores（幼儿发展得分历史表）
-- ============================================
CREATE TABLE IF NOT EXISTS `child_development_scores` (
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

-- ============================================
-- 5. child_health_records（幼儿健康档案表）
-- ============================================
CREATE TABLE IF NOT EXISTS `child_health_records` (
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

-- ============================================
-- 6. parent_child_relations（家长幼儿关系表）
-- ============================================
CREATE TABLE IF NOT EXISTS `parent_child_relations` (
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

-- ============================================
-- 7. record_media（观察记录媒体表）
-- ============================================
CREATE TABLE IF NOT EXISTS `record_media` (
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

-- ============================================
-- 8. report_shares（报告分享记录表）
-- ============================================
CREATE TABLE IF NOT EXISTS `report_shares` (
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

-- ============================================
-- 9. class_statistics（班级统计表）
-- ============================================
CREATE TABLE IF NOT EXISTS `class_statistics` (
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

-- ============================================
-- 10. domain_analysis（领域分析表）
-- ============================================
CREATE TABLE IF NOT EXISTS `domain_analysis` (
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

-- ============================================
-- 11. ai_chat_sessions（AI聊天会话表）
-- ============================================
CREATE TABLE IF NOT EXISTS `ai_chat_sessions` (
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

-- ============================================
-- 12. ai_chat_messages（AI聊天消息表）
-- ============================================
CREATE TABLE IF NOT EXISTS `ai_chat_messages` (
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
  `model_used` VARCHAR(50) DEFAULT NULL COMMENT '使用的AI模型：deepseek-chat, deepseek-reasoner',
  `is_liked` TINYINT(1) DEFAULT NULL COMMENT '用户反馈：1-赞, 0-踩, NULL-未反馈',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '消息创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_message_id` (`message_id`),
  KEY `idx_session_id` (`session_id`),
  KEY `idx_role` (`role`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_ai_chat_messages_session` FOREIGN KEY (`session_id`) REFERENCES `ai_chat_sessions` (`session_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI聊天消息表，存储对话的每条消息及AI响应详情';

-- ============================================
-- 13. ai_insights（AI洞察表）
-- ============================================
CREATE TABLE IF NOT EXISTS `ai_insights` (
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

-- ============================================
-- 索引优化
-- ============================================

-- 复合索引优化常见查询
ALTER TABLE `child_development_scores` ADD INDEX `idx_child_date` (`child_id`, `assessment_date`);
ALTER TABLE `child_health_records` ADD INDEX `idx_child_date` (`child_id`, `record_date`);
ALTER TABLE `ai_chat_messages` ADD INDEX `idx_session_created` (`session_id`, `created_at`);

-- ============================================
-- 完成提示
-- ============================================
SELECT '✅ Phase 2 扩展表（13张）创建完成！' AS message;
SELECT COUNT(*) AS total_tables FROM information_schema.tables WHERE table_schema = 'kindergarten_ai';
