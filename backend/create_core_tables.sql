-- ================================================
-- 智慧幼教AI评估系统 - 核心数据库设计
-- Phase 1: 7张核心表
-- ================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS kindergarten_ai
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kindergarten_ai;

-- ================================================
-- 1. users（用户表）
-- ================================================
CREATE TABLE IF NOT EXISTS `users` (
  `id` VARCHAR(50) NOT NULL COMMENT '用户唯一标识',
  `username` VARCHAR(50) NOT NULL COMMENT '登录用户名',
  `password_hash` VARCHAR(255) NOT NULL COMMENT 'BCrypt加密密码',
  `full_name` VARCHAR(100) NOT NULL COMMENT '真实姓名',
  `role` VARCHAR(20) NOT NULL DEFAULT 'parent' COMMENT '角色：teacher/parent/admin',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号',
  `avatar` VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否激活',
  `last_login` DATETIME DEFAULT NULL COMMENT '最后登录时间',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`),
  UNIQUE KEY `uk_email` (`email`),
  UNIQUE KEY `uk_phone` (`phone`),
  KEY `idx_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 2. classes（班级表）
-- ================================================
CREATE TABLE IF NOT EXISTS `classes` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL COMMENT '班级名称',
  `grade` VARCHAR(50) DEFAULT NULL COMMENT '年级：小班/中班/大班',
  `teacher_id` VARCHAR(50) DEFAULT NULL COMMENT '主班教师ID',
  `capacity` INT UNSIGNED NOT NULL DEFAULT 30 COMMENT '班级容量',
  `current_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当前人数',
  `school_year` VARCHAR(20) DEFAULT NULL COMMENT '学年',
  `classroom_location` VARCHAR(100) DEFAULT NULL COMMENT '教室位置',
  `description` TEXT DEFAULT NULL COMMENT '班级描述',
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_teacher_id` (`teacher_id`),
  KEY `idx_is_active` (`is_active`),
  CONSTRAINT `fk_classes_teacher` FOREIGN KEY (`teacher_id`)
    REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 3. children（幼儿表）
-- ================================================
CREATE TABLE IF NOT EXISTS `children` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(50) NOT NULL COMMENT '姓名',
  `gender` VARCHAR(10) NOT NULL COMMENT '性别：male/female',
  `birth_date` DATE NOT NULL COMMENT '出生日期',
  `age_months` INT UNSIGNED DEFAULT NULL COMMENT '月龄',
  `class_id` INT UNSIGNED DEFAULT NULL COMMENT '班级ID',
  `enrollment_date` DATE DEFAULT NULL COMMENT '入园日期',
  `graduation_date` DATE DEFAULT NULL COMMENT '毕业日期',
  `health_status` VARCHAR(20) NOT NULL DEFAULT 'healthy',
  `development_status` VARCHAR(20) NOT NULL DEFAULT 'normal',
  `avatar` VARCHAR(255) DEFAULT NULL,
  `address` TEXT DEFAULT NULL,
  `notes` TEXT DEFAULT NULL,
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_name` (`name`),
  KEY `idx_class_id` (`class_id`),
  KEY `idx_is_active` (`is_active`),
  CONSTRAINT `fk_children_class` FOREIGN KEY (`class_id`)
    REFERENCES `classes` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 4. assessments（评估记录表）
-- ================================================
CREATE TABLE IF NOT EXISTS `assessments` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID',
  `assessor_id` VARCHAR(50) NOT NULL COMMENT '评估人ID',
  `assessment_date` DATE NOT NULL COMMENT '评估日期',
  `assessment_type` VARCHAR(50) DEFAULT NULL COMMENT '类型：monthly/semester/annual',

  -- 五大领域得分
  `health_score` DECIMAL(3,2) DEFAULT NULL COMMENT '健康得分(1-5)',
  `language_score` DECIMAL(3,2) DEFAULT NULL COMMENT '语言得分(1-5)',
  `social_score` DECIMAL(3,2) DEFAULT NULL COMMENT '社会得分(1-5)',
  `science_score` DECIMAL(3,2) DEFAULT NULL COMMENT '科学得分(1-5)',
  `art_score` DECIMAL(3,2) DEFAULT NULL COMMENT '艺术得分(1-5)',
  `overall_score` DECIMAL(3,2) DEFAULT NULL COMMENT '综合得分',

  -- AI分析结果（JSON格式）
  `prediction_result` JSON DEFAULT NULL COMMENT 'ML预测结果',
  `anomaly_result` JSON DEFAULT NULL COMMENT '异常检测结果',
  `cluster_result` JSON DEFAULT NULL COMMENT '聚类分析结果',
  `recommendations` JSON DEFAULT NULL COMMENT '个性化建议',

  `status` VARCHAR(20) NOT NULL DEFAULT 'completed',
  `notes` TEXT DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_assessor_id` (`assessor_id`),
  KEY `idx_assessment_date` (`assessment_date`),
  CONSTRAINT `fk_assessments_child` FOREIGN KEY (`child_id`)
    REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_assessments_assessor` FOREIGN KEY (`assessor_id`)
    REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 5. reports（评估报告表）
-- ================================================
CREATE TABLE IF NOT EXISTS `reports` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `child_id` INT UNSIGNED NOT NULL,
  `assessment_id` INT UNSIGNED DEFAULT NULL,
  `report_type` VARCHAR(50) NOT NULL DEFAULT 'standard',
  `title` VARCHAR(200) NOT NULL,
  `content` MEDIUMTEXT DEFAULT NULL COMMENT '报告内容HTML/Markdown',
  `file_path` VARCHAR(500) DEFAULT NULL COMMENT '文件路径',
  `format` VARCHAR(20) NOT NULL DEFAULT 'html',
  `status` VARCHAR(20) NOT NULL DEFAULT 'completed',
  `generated_by` VARCHAR(50) NOT NULL DEFAULT 'AI',
  `is_shared` TINYINT(1) NOT NULL DEFAULT 0,
  `share_code` VARCHAR(100) DEFAULT NULL COMMENT '分享码',
  `share_expires_at` DATETIME DEFAULT NULL,
  `view_count` INT UNSIGNED NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_share_code` (`share_code`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_assessment_id` (`assessment_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_reports_child` FOREIGN KEY (`child_id`)
    REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_reports_assessment` FOREIGN KEY (`assessment_id`)
    REFERENCES `assessments` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 6. observation_records（观察记录表）
-- ================================================
CREATE TABLE IF NOT EXISTS `observation_records` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `child_id` INT UNSIGNED NOT NULL,
  `observer_id` VARCHAR(50) NOT NULL COMMENT '观察者ID',
  `record_type` VARCHAR(50) NOT NULL DEFAULT 'daily',
  `title` VARCHAR(200) DEFAULT NULL,
  `content` TEXT NOT NULL COMMENT '记录内容',
  `observation_date` DATE NOT NULL,
  `observation_time` TIME DEFAULT NULL,
  `location` VARCHAR(100) DEFAULT NULL,
  `domain` VARCHAR(50) DEFAULT NULL COMMENT '发展领域',
  `tags` JSON DEFAULT NULL COMMENT '标签数组',
  `is_public` TINYINT(1) NOT NULL DEFAULT 0,
  `media_count` INT UNSIGNED NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_observer_id` (`observer_id`),
  KEY `idx_observation_date` (`observation_date`),
  KEY `idx_domain` (`domain`),
  CONSTRAINT `fk_records_child` FOREIGN KEY (`child_id`)
    REFERENCES `children` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_records_observer` FOREIGN KEY (`observer_id`)
    REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 7. notifications（通知消息表）
-- ================================================
CREATE TABLE IF NOT EXISTS `notifications` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` VARCHAR(50) NOT NULL,
  `type` VARCHAR(50) NOT NULL COMMENT '类型：assessment/report/alert/system',
  `title` VARCHAR(200) NOT NULL,
  `content` TEXT DEFAULT NULL,
  `link` VARCHAR(500) DEFAULT NULL,
  `related_id` INT UNSIGNED DEFAULT NULL COMMENT '关联业务ID',
  `is_read` TINYINT(1) NOT NULL DEFAULT 0,
  `priority` VARCHAR(20) NOT NULL DEFAULT 'normal',
  `expires_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_type` (`type`),
  KEY `idx_is_read` (`is_read`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_notifications_user` FOREIGN KEY (`user_id`)
    REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- 创建初始数据
-- ================================================

-- 创建管理员账户 (密码: admin123)
INSERT INTO `users` (`id`, `username`, `password_hash`, `full_name`, `role`, `email`, `is_active`)
VALUES ('admin', 'admin', '$2b$12$YourHashHere', '系统管理员', 'admin', 'admin@kindergarten.com', 1);

-- 创建测试教师 (密码: teacher123)
INSERT INTO `users` (`id`, `username`, `password_hash`, `full_name`, `role`, `email`, `is_active`)
VALUES ('teacher001', 'teacher001', '$2b$12$YourHashHere', '王老师', 'teacher', 'teacher001@kindergarten.com', 1);

-- 创建测试家长 (密码: parent123)
INSERT INTO `users` (`id`, `username`, `password_hash`, `full_name`, `role`, `email`, `is_active`)
VALUES ('parent001', 'parent001', '$2b$12$YourHashHere', '李妈妈', 'parent', 'parent001@example.com', 1);

-- 创建测试班级
INSERT INTO `classes` (`name`, `grade`, `teacher_id`, `school_year`, `capacity`)
VALUES
  ('小一班', '小班', 'teacher001', '2024-2025', 25),
  ('中一班', '中班', NULL, '2024-2025', 28),
  ('大一班', '大班', NULL, '2024-2025', 30);

-- 创建测试幼儿
INSERT INTO `children` (`name`, `gender`, `birth_date`, `class_id`, `enrollment_date`, `health_status`)
VALUES
  ('小明', 'male', '2020-03-15', 1, '2023-09-01', 'healthy'),
  ('小红', 'female', '2020-06-20', 1, '2023-09-01', 'healthy'),
  ('小刚', 'male', '2019-11-08', 2, '2023-09-01', 'healthy');

-- ================================================
-- 查看创建结果
-- ================================================
SHOW TABLES;