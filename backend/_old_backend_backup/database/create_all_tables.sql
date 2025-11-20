-- =============================================================================
-- 智慧幼教 AI 评估系统 - 完整数据库架构
-- 基于: 前端API和数据表汇总.md
-- 创建时间: 2024-11-10
-- =============================================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS kindergarten_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE kindergarten_db;

-- =============================================================================
-- 1. 用户相关表 (8张)
-- =============================================================================

-- 1.1 用户基础信息表
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(50) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role ENUM('teacher', 'parent', 'admin') NOT NULL DEFAULT 'parent',
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20) UNIQUE,
    avatar VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.2 用户设置表
CREATE TABLE IF NOT EXISTS user_settings (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) UNIQUE NOT NULL,
    notification_enabled BOOLEAN DEFAULT true,
    notification_email BOOLEAN DEFAULT true,
    notification_sms BOOLEAN DEFAULT false,
    notification_push BOOLEAN DEFAULT true,
    theme VARCHAR(20) DEFAULT 'light',
    language VARCHAR(20) DEFAULT 'zh-CN',
    font_size VARCHAR(20) DEFAULT 'medium',
    auto_save BOOLEAN DEFAULT true,
    privacy_settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.3 用户角色表
CREATE TABLE IF NOT EXISTS user_roles (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    role_type ENUM('teacher', 'parent', 'admin') NOT NULL,
    is_active BOOLEAN DEFAULT true,
    class_id INTEGER,
    child_id INTEGER,
    permissions JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_role (user_id, role_type),
    INDEX idx_active_role (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.4 用户令牌表
CREATE TABLE IF NOT EXISTS user_tokens (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    token_type ENUM('access', 'refresh', 'reset_password') NOT NULL,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    is_revoked BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_token_hash (token_hash),
    INDEX idx_expires (expires_at),
    INDEX idx_user_tokens (user_id, token_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.5 用户会话表
CREATE TABLE IF NOT EXISTS user_sessions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    device_type VARCHAR(50),
    device_id VARCHAR(100),
    ip_address VARCHAR(50),
    user_agent TEXT,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_session_token (session_token),
    INDEX idx_user_sessions (user_id),
    INDEX idx_last_activity (last_activity)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.6 用户统计表
CREATE TABLE IF NOT EXISTS user_statistics (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    stat_date DATE NOT NULL,
    login_count INTEGER DEFAULT 0,
    work_days INTEGER DEFAULT 0,
    assessments_count INTEGER DEFAULT 0,
    reports_count INTEGER DEFAULT 0,
    records_count INTEGER DEFAULT 0,
    total_usage_minutes INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_date (user_id, stat_date),
    INDEX idx_stat_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.7 用户班级关系表
CREATE TABLE IF NOT EXISTS user_class_relations (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    class_id INTEGER NOT NULL,
    role_in_class ENUM('main_teacher', 'assistant_teacher', 'parent') NOT NULL,
    join_date DATE NOT NULL,
    leave_date DATE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_class (user_id, class_id),
    INDEX idx_class_members (class_id, is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 1.8 用户仪表盘设置表
CREATE TABLE IF NOT EXISTS user_dashboard_settings (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) UNIQUE NOT NULL,
    show_statistics BOOLEAN DEFAULT true,
    show_recent_activities BOOLEAN DEFAULT true,
    show_alerts BOOLEAN DEFAULT true,
    show_quick_actions BOOLEAN DEFAULT true,
    dashboard_layout JSON,
    widget_settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 2. 幼儿相关表 (7张)
-- =============================================================================

-- 2.1 幼儿基础信息表
CREATE TABLE IF NOT EXISTS children (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    gender ENUM('male', 'female') NOT NULL,
    birth_date DATE NOT NULL,
    age_months INTEGER,  -- 通过应用层计算，不使用生成列
    enrollment_date DATE,
    graduation_date DATE,
    class_id INTEGER,
    health_status VARCHAR(20) DEFAULT 'healthy',
    development_status ENUM('excellent', 'normal', 'attention') DEFAULT 'normal',
    avatar VARCHAR(255),
    id_card VARCHAR(20),
    address TEXT,
    notes TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_class (class_id),
    INDEX idx_active (is_active),
    INDEX idx_age (age_months)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.2 幼儿发展得分表
CREATE TABLE IF NOT EXISTS child_development_scores (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    assessment_date DATE NOT NULL,
    health_score DECIMAL(5,2),
    language_score DECIMAL(5,2),
    social_score DECIMAL(5,2),
    science_score DECIMAL(5,2),
    art_score DECIMAL(5,2),
    overall_score DECIMAL(5,2),
    status VARCHAR(20),
    assessor_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (assessor_id) REFERENCES users(id),
    UNIQUE KEY unique_child_date (child_id, assessment_date),
    INDEX idx_assessment_date (assessment_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.3 幼儿发展趋势表
CREATE TABLE IF NOT EXISTS child_development_trends (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    record_date DATE NOT NULL,
    age_months INTEGER,
    overall_score DECIMAL(5,2),
    health_score DECIMAL(5,2),
    language_score DECIMAL(5,2),
    social_score DECIMAL(5,2),
    science_score DECIMAL(5,2),
    art_score DECIMAL(5,2),
    height DECIMAL(5,2),
    weight DECIMAL(5,2),
    assessment_id INTEGER,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    UNIQUE KEY unique_child_record_date (child_id, record_date),
    INDEX idx_record_date (record_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.4 幼儿健康记录表
CREATE TABLE IF NOT EXISTS child_health_records (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    record_date DATE NOT NULL,
    height DECIMAL(5,2),
    weight DECIMAL(5,2),
    vision_left VARCHAR(10),
    vision_right VARCHAR(10),
    hearing_status VARCHAR(20),
    blood_type VARCHAR(10),
    allergies TEXT,
    medical_history TEXT,
    vaccinations JSON,
    special_needs TEXT,
    doctor_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    INDEX idx_child_health (child_id, record_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.5 幼儿紧急联系人表
CREATE TABLE IF NOT EXISTS child_emergency_contacts (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    contact_name VARCHAR(50) NOT NULL,
    contact_phone VARCHAR(20) NOT NULL,
    relationship VARCHAR(50),
    priority INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT true,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    INDEX idx_child_contacts (child_id, is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.6 幼儿考勤表
CREATE TABLE IF NOT EXISTS child_attendance (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    attendance_date DATE NOT NULL,
    check_in_time TIME,
    check_out_time TIME,
    status ENUM('present', 'absent', 'sick', 'holiday') NOT NULL DEFAULT 'present',
    reason VARCHAR(200),
    temperature_morning DECIMAL(3,1),
    temperature_afternoon DECIMAL(3,1),
    created_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id),
    UNIQUE KEY unique_child_date (child_id, attendance_date),
    INDEX idx_attendance_date (attendance_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.7 家长幼儿关系表
CREATE TABLE IF NOT EXISTS parent_child_relations (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    parent_id VARCHAR(50),
    parent_name VARCHAR(50) NOT NULL,
    parent_phone VARCHAR(20) NOT NULL,
    relationship ENUM('father', 'mother', 'grandfather', 'grandmother', 'other') NOT NULL,
    is_primary BOOLEAN DEFAULT false,
    is_emergency BOOLEAN DEFAULT true,
    occupation VARCHAR(100),
    work_unit VARCHAR(200),
    can_pickup BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_child_parents (child_id),
    INDEX idx_parent_children (parent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 3. 班级相关表 (2张)
-- =============================================================================

-- 3.1 班级信息表
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    grade ENUM('小班', '中班', '大班', '混龄班') NOT NULL,
    teacher_id VARCHAR(50),
    assistant_teacher_ids JSON,
    classroom VARCHAR(50),
    capacity INTEGER,
    current_count INTEGER DEFAULT 0,
    school_year VARCHAR(20),
    semester ENUM('spring', 'autumn') DEFAULT 'autumn',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_active_classes (is_active),
    INDEX idx_teacher (teacher_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3.2 班级统计表
CREATE TABLE IF NOT EXISTS class_statistics (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    class_id INTEGER NOT NULL,
    stat_date DATE NOT NULL,
    period_type ENUM('daily', 'weekly', 'monthly') NOT NULL DEFAULT 'daily',
    total_children INTEGER,
    present_children INTEGER,
    avg_score DECIMAL(5,2),
    health_avg DECIMAL(5,2),
    language_avg DECIMAL(5,2),
    social_avg DECIMAL(5,2),
    science_avg DECIMAL(5,2),
    art_avg DECIMAL(5,2),
    excellent_count INTEGER,
    good_count INTEGER,
    average_count INTEGER,
    below_average_count INTEGER,
    assessment_count INTEGER,
    report_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    UNIQUE KEY unique_class_date_period (class_id, stat_date, period_type),
    INDEX idx_stat_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 4. 评估相关表 (4张)
-- =============================================================================

-- 4.1 评估记录表
CREATE TABLE IF NOT EXISTS assessments (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    assessor_id VARCHAR(50) NOT NULL,
    assessment_type VARCHAR(50) NOT NULL,
    assessment_date DATE NOT NULL,
    age_months INTEGER,
    status ENUM('draft', 'completed', 'reviewed') DEFAULT 'draft',
    overall_score DECIMAL(5,2),
    dq_value DECIMAL(5,2),
    dq_level VARCHAR(20),
    notes TEXT,
    ai_analysis JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (assessor_id) REFERENCES users(id),
    INDEX idx_child_assessments (child_id, assessment_date),
    INDEX idx_assessor (assessor_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4.2 评估领域得分表
CREATE TABLE IF NOT EXISTS assessment_domains (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    assessment_id INTEGER NOT NULL,
    domain_name VARCHAR(50) NOT NULL,
    raw_score DECIMAL(5,2),
    standard_score DECIMAL(5,2),
    percentile_rank INTEGER,
    level VARCHAR(20),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    INDEX idx_assessment_domains (assessment_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4.3 评估项目明细表
CREATE TABLE IF NOT EXISTS assessment_items (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    assessment_id INTEGER NOT NULL,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(200),
    domain VARCHAR(50),
    result ENUM('pass', 'fail', 'partial', 'not_assessed'),
    score DECIMAL(5,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    INDEX idx_assessment_items (assessment_id),
    INDEX idx_item_code (item_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4.4 评估标准表
CREATE TABLE IF NOT EXISTS assessment_standards (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    standard_code VARCHAR(50) UNIQUE NOT NULL,
    domain VARCHAR(50) NOT NULL,
    age_range_start INTEGER,
    age_range_end INTEGER,
    item_name VARCHAR(200),
    evaluation_criteria TEXT,
    scoring_method TEXT,
    reference_values JSON,
    policy_reference VARCHAR(200),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_domain (domain),
    INDEX idx_age_range (age_range_start, age_range_end)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 5. 报告相关表 (7张)
-- =============================================================================

-- 5.1 报告主表
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    report_code VARCHAR(50) UNIQUE NOT NULL,
    child_id INTEGER NOT NULL,
    assessment_id INTEGER,
    report_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    status ENUM('draft', 'pending', 'approved', 'published') DEFAULT 'draft',
    content JSON,
    summary TEXT,
    ai_insights JSON,
    created_by VARCHAR(50),
    approved_by VARCHAR(50),
    published_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(id),
    FOREIGN KEY (approved_by) REFERENCES users(id),
    INDEX idx_child_reports (child_id),
    INDEX idx_status (status),
    INDEX idx_report_date (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.2 报告领域数据表
CREATE TABLE IF NOT EXISTS report_domains (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    report_id INTEGER NOT NULL,
    domain_name VARCHAR(50) NOT NULL,
    score DECIMAL(5,2),
    level VARCHAR(20),
    trend VARCHAR(20),
    analysis TEXT,
    suggestions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
    INDEX idx_report_domains (report_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.3 报告项目表
CREATE TABLE IF NOT EXISTS report_items (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    report_id INTEGER NOT NULL,
    domain VARCHAR(50),
    item_code VARCHAR(50),
    item_name VARCHAR(200),
    result VARCHAR(50),
    score DECIMAL(5,2),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
    INDEX idx_report_items (report_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.4 报告模板表
CREATE TABLE IF NOT EXISTS report_templates (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    template_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50),
    description TEXT,
    structure JSON,
    domains JSON,
    sections JSON,
    is_default BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_template_type (type),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.5 报告分享表
CREATE TABLE IF NOT EXISTS report_shares (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    report_id INTEGER NOT NULL,
    share_code VARCHAR(50) UNIQUE NOT NULL,
    share_url VARCHAR(500),
    shared_by VARCHAR(50),
    share_type ENUM('public', 'private', 'password') DEFAULT 'private',
    password_hash VARCHAR(255),
    view_count INTEGER DEFAULT 0,
    expires_at TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_by) REFERENCES users(id),
    INDEX idx_share_code (share_code),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.6 报告生成任务表
CREATE TABLE IF NOT EXISTS report_generation_tasks (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    task_id VARCHAR(50) UNIQUE NOT NULL,
    child_id INTEGER NOT NULL,
    assessment_id INTEGER,
    requested_by VARCHAR(50),
    task_type VARCHAR(50),
    status ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    result JSON,
    error_message TEXT,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE SET NULL,
    FOREIGN KEY (requested_by) REFERENCES users(id),
    INDEX idx_task_status (status),
    INDEX idx_requested_by (requested_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5.7 报告统计表
CREATE TABLE IF NOT EXISTS report_statistics (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    report_id INTEGER NOT NULL,
    overall_score DECIMAL(5,2),
    percentile_rank INTEGER,
    comparison_data JSON,
    distribution_data JSON,
    trend_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
    UNIQUE KEY unique_report_stats (report_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 6. 观察记录相关表 (9张)
-- =============================================================================

-- 6.1 观察记录主表
CREATE TABLE IF NOT EXISTS observation_records (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_code VARCHAR(50) UNIQUE NOT NULL,
    child_id INTEGER NOT NULL,
    observer_id VARCHAR(50) NOT NULL,
    record_type VARCHAR(50),
    category_id INTEGER,
    title VARCHAR(200),
    content TEXT,
    location VARCHAR(100),
    weather VARCHAR(50),
    participants JSON,
    tags JSON,
    is_public BOOLEAN DEFAULT true,
    view_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (observer_id) REFERENCES users(id),
    INDEX idx_child_records (child_id),
    INDEX idx_observer (observer_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.2 记录媒体表
CREATE TABLE IF NOT EXISTS record_media (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_id INTEGER NOT NULL,
    media_type ENUM('image', 'video', 'audio') NOT NULL,
    url VARCHAR(500) NOT NULL,
    thumbnail_url VARCHAR(500),
    file_name VARCHAR(255),
    file_size INTEGER,
    mime_type VARCHAR(100),
    duration INTEGER,
    width INTEGER,
    height INTEGER,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES observation_records(id) ON DELETE CASCADE,
    INDEX idx_record_media (record_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.3 记录互动表
CREATE TABLE IF NOT EXISTS record_interactions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_id INTEGER NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    interaction_type ENUM('like', 'view', 'share', 'collect') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES observation_records(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE KEY unique_interaction (record_id, user_id, interaction_type),
    INDEX idx_record_interactions (record_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.4 记录评论表
CREATE TABLE IF NOT EXISTS record_comments (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_id INTEGER NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    parent_comment_id INTEGER,
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES observation_records(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (parent_comment_id) REFERENCES record_comments(id) ON DELETE CASCADE,
    INDEX idx_record_comments (record_id),
    INDEX idx_parent_comment (parent_comment_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.5 记录分享表
CREATE TABLE IF NOT EXISTS record_shares (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_id INTEGER NOT NULL,
    shared_by VARCHAR(50) NOT NULL,
    share_type ENUM('wechat', 'link', 'qrcode') NOT NULL,
    share_code VARCHAR(50),
    share_url VARCHAR(500),
    view_count INTEGER DEFAULT 0,
    expires_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES observation_records(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_by) REFERENCES users(id),
    INDEX idx_record_shares (record_id),
    INDEX idx_share_code (share_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.6 记录分类表
CREATE TABLE IF NOT EXISTS record_categories (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    category_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL,
    type VARCHAR(50),
    description TEXT,
    icon VARCHAR(50),
    color VARCHAR(20),
    display_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_active (is_active),
    INDEX idx_display_order (display_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.7 记录标签表
CREATE TABLE IF NOT EXISTS record_tags (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(50),
    usage_count INTEGER DEFAULT 0,
    is_recommended BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_usage (usage_count),
    INDEX idx_recommended (is_recommended)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.8 记录标签关联表
CREATE TABLE IF NOT EXISTS record_tag_relations (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    record_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES observation_records(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES record_tags(id) ON DELETE CASCADE,
    UNIQUE KEY unique_record_tag (record_id, tag_id),
    INDEX idx_record_tags (record_id),
    INDEX idx_tag_records (tag_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6.9 记录模板表
CREATE TABLE IF NOT EXISTS record_templates (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    template_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    content TEXT,
    structure JSON,
    placeholders JSON,
    usage_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 7. AI相关表 (精简后5张，原11张)
-- =============================================================================

-- 7.1 AI聊天会话表
CREATE TABLE IF NOT EXISTS ai_chat_sessions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    context_type VARCHAR(50),
    status ENUM('active', 'ended', 'expired') DEFAULT 'active',
    message_count INTEGER DEFAULT 0,
    metadata JSON,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_sessions (user_id, status),
    INDEX idx_session_id (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7.2 AI聊天消息表
CREATE TABLE IF NOT EXISTS ai_chat_messages (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100) NOT NULL,
    message_id VARCHAR(100) UNIQUE NOT NULL,
    role ENUM('user', 'assistant', 'system') NOT NULL,
    content TEXT NOT NULL,
    resources JSON,                     -- 相关资源链接
    attachments JSON,                   -- 附件信息
    parent_message_id VARCHAR(100),     -- 用于重新生成
    tokens_used INTEGER,
    model_version VARCHAR(50),
    confidence_score DECIMAL(3,2),
    processing_time INTEGER,             -- 毫秒
    is_liked BOOLEAN DEFAULT NULL,      -- 用户反馈
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES ai_chat_sessions(session_id) ON DELETE CASCADE,
    INDEX idx_session_messages (session_id, created_at),
    INDEX idx_message_id (message_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7.3 AI聊天反馈表
CREATE TABLE IF NOT EXISTS ai_chat_feedback (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    message_id VARCHAR(100) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    feedback_type ENUM('helpful', 'not_helpful', 'report') NOT NULL,
    feedback_content TEXT,
    reason VARCHAR(200),
    is_processed BOOLEAN DEFAULT false,
    processed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (message_id) REFERENCES ai_chat_messages(message_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE KEY unique_user_message_feedback (user_id, message_id, feedback_type),
    INDEX idx_unprocessed (is_processed)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7.4 AI洞察表（合并原来的多个洞察表）
CREATE TABLE IF NOT EXISTS ai_insights (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    insight_type VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    data_basis JSON,
    suggestions JSON,
    priority ENUM('high', 'medium', 'low') DEFAULT 'medium',
    confidence_score DECIMAL(3,2),
    is_read BOOLEAN DEFAULT false,
    is_actioned BOOLEAN DEFAULT false,
    valid_until TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity_insights (entity_type, entity_id, created_at),
    INDEX idx_unread_insights (is_read, priority),
    INDEX idx_valid_insights (valid_until)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7.5 AI使用统计表
CREATE TABLE IF NOT EXISTS ai_usage_statistics (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    stat_date DATE NOT NULL,
    total_messages INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    total_sessions INTEGER DEFAULT 0,
    avg_response_time INTEGER,
    satisfaction_rate DECIMAL(3,2),
    most_asked_category VARCHAR(50),
    voice_to_text_count INTEGER DEFAULT 0,
    image_analysis_count INTEGER DEFAULT 0,
    report_generation_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_date (user_id, stat_date),
    INDEX idx_stat_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 8. 知识图谱相关表 (6张)
-- =============================================================================

-- 8.1 知识实体表
CREATE TABLE IF NOT EXISTS knowledge_entities (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    entity_id VARCHAR(50) UNIQUE NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_name VARCHAR(200) NOT NULL,
    domain VARCHAR(50),
    age_range_start INTEGER,
    age_range_end INTEGER,
    description TEXT,
    properties JSON,
    source VARCHAR(200),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_entity_type (entity_type),
    INDEX idx_domain (domain),
    INDEX idx_age_range (age_range_start, age_range_end)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8.2 知识关系表
CREATE TABLE IF NOT EXISTS knowledge_relations (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    from_entity_id VARCHAR(50) NOT NULL,
    to_entity_id VARCHAR(50) NOT NULL,
    relation_type VARCHAR(50) NOT NULL,
    properties JSON,
    weight DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (from_entity_id) REFERENCES knowledge_entities(entity_id) ON DELETE CASCADE,
    FOREIGN KEY (to_entity_id) REFERENCES knowledge_entities(entity_id) ON DELETE CASCADE,
    INDEX idx_from_entity (from_entity_id),
    INDEX idx_to_entity (to_entity_id),
    INDEX idx_relation_type (relation_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8.3 知识指标表
CREATE TABLE IF NOT EXISTS knowledge_indicators (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    indicator_code VARCHAR(50) UNIQUE NOT NULL,
    domain VARCHAR(50) NOT NULL,
    indicator_name VARCHAR(200) NOT NULL,
    description TEXT,
    measurement_method TEXT,
    reference_values JSON,
    unit VARCHAR(50),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_domain (domain),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8.4 知识图谱统计表
CREATE TABLE IF NOT EXISTS knowledge_graph_stats (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    stat_date DATE NOT NULL,
    total_entities INTEGER,
    total_relations INTEGER,
    total_indicators INTEGER,
    entity_distribution JSON,
    relation_distribution JSON,
    coverage_rate DECIMAL(5,2),
    accuracy_rate DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_stat_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8.5 知识搜索日志表
CREATE TABLE IF NOT EXISTS knowledge_search_logs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50),
    search_type VARCHAR(50),
    keyword VARCHAR(200),
    domain_filter VARCHAR(50),
    age_filter VARCHAR(50),
    result_count INTEGER,
    click_results JSON,
    search_time INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_searches (user_id),
    INDEX idx_keyword (keyword),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8.6 政策文档表
CREATE TABLE IF NOT EXISTS policies (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    policy_code VARCHAR(50) UNIQUE NOT NULL,
    policy_name VARCHAR(200) NOT NULL,
    policy_type VARCHAR(50),
    issuing_authority VARCHAR(200),
    issue_date DATE,
    effective_date DATE,
    content TEXT,
    summary TEXT,
    keywords JSON,
    related_entities JSON,
    status ENUM('draft', 'active', 'expired') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_policy_type (policy_type),
    INDEX idx_status (status),
    INDEX idx_effective_date (effective_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 9. 系统相关表 (11张)
-- =============================================================================

-- 9.1 通知消息表
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    priority ENUM('high', 'medium', 'low') DEFAULT 'medium',
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMP NULL,
    related_type VARCHAR(50),
    related_id INTEGER,
    action_url VARCHAR(500),
    expires_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_notifications (user_id, is_read),
    INDEX idx_created_at (created_at),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.2 活动日志表
CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50),
    action_type VARCHAR(50) NOT NULL,
    action_description TEXT,
    target_type VARCHAR(50),
    target_id INTEGER,
    ip_address VARCHAR(50),
    user_agent TEXT,
    request_data JSON,
    response_data JSON,
    duration INTEGER,
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_activities (user_id),
    INDEX idx_action_type (action_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.3 登录日志表
CREATE TABLE IF NOT EXISTS login_logs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50),
    username VARCHAR(50),
    login_type ENUM('password', 'sms', 'wechat', 'auto') NOT NULL,
    status ENUM('success', 'failed') NOT NULL,
    failure_reason VARCHAR(200),
    ip_address VARCHAR(50),
    device_type VARCHAR(50),
    device_id VARCHAR(100),
    location VARCHAR(200),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_logins (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.4 用户反馈表
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    type VARCHAR(50) NOT NULL,
    category VARCHAR(50),
    title VARCHAR(200),
    content TEXT NOT NULL,
    attachments JSON,
    status ENUM('pending', 'processing', 'resolved', 'closed') DEFAULT 'pending',
    priority ENUM('high', 'medium', 'low') DEFAULT 'medium',
    response TEXT,
    responded_by VARCHAR(50),
    responded_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (responded_by) REFERENCES users(id),
    INDEX idx_user_feedback (user_id),
    INDEX idx_status (status),
    INDEX idx_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.5 教学资源表
CREATE TABLE IF NOT EXISTS teaching_resources (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    resource_code VARCHAR(50) UNIQUE NOT NULL,
    title VARCHAR(200) NOT NULL,
    type VARCHAR(50) NOT NULL,
    category VARCHAR(50),
    description TEXT,
    content TEXT,
    file_url VARCHAR(500),
    file_size INTEGER,
    mime_type VARCHAR(100),
    tags JSON,
    age_range_start INTEGER,
    age_range_end INTEGER,
    download_count INTEGER DEFAULT 0,
    view_count INTEGER DEFAULT 0,
    rating DECIMAL(2,1),
    is_public BOOLEAN DEFAULT true,
    created_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id),
    INDEX idx_type (type),
    INDEX idx_category (category),
    INDEX idx_age_range (age_range_start, age_range_end)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.6 任务管理表
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    task_code VARCHAR(50) UNIQUE NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    child_id INTEGER,
    task_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    priority ENUM('urgent', 'high', 'medium', 'low') DEFAULT 'medium',
    status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    due_date DATE,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    INDEX idx_user_tasks (user_id, status),
    INDEX idx_due_date (due_date),
    INDEX idx_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.7 关注提醒表
CREATE TABLE IF NOT EXISTS attention_alerts (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    alert_level ENUM('high', 'medium', 'low') NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    data_basis JSON,
    suggestions TEXT,
    is_resolved BOOLEAN DEFAULT false,
    resolved_by VARCHAR(50),
    resolved_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (resolved_by) REFERENCES users(id),
    INDEX idx_child_alerts (child_id, is_resolved),
    INDEX idx_alert_level (alert_level),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.8 快捷操作日志表
CREATE TABLE IF NOT EXISTS quick_actions_log (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    action_data JSON,
    result VARCHAR(20),
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user_actions (user_id),
    INDEX idx_action_type (action_type),
    INDEX idx_executed_at (executed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.9 成长里程碑表
CREATE TABLE IF NOT EXISTS growth_milestones (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    child_id INTEGER NOT NULL,
    milestone_type VARCHAR(50) NOT NULL,
    milestone_name VARCHAR(200) NOT NULL,
    description TEXT,
    achieved_date DATE,
    age_months INTEGER,
    evidence JSON,
    recorded_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES users(id),
    INDEX idx_child_milestones (child_id),
    INDEX idx_achieved_date (achieved_date),
    INDEX idx_milestone_type (milestone_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.10 文件上传表
CREATE TABLE IF NOT EXISTS uploaded_files (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    file_code VARCHAR(50) UNIQUE NOT NULL,
    user_id VARCHAR(50),
    file_type VARCHAR(50) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    original_name VARCHAR(255),
    file_path VARCHAR(500) NOT NULL,
    file_url VARCHAR(500),
    file_size INTEGER,
    mime_type VARCHAR(100),
    purpose VARCHAR(100),
    related_type VARCHAR(50),
    related_id INTEGER,
    metadata JSON,
    is_temp BOOLEAN DEFAULT false,
    expires_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user_files (user_id),
    INDEX idx_file_type (file_type),
    INDEX idx_created_at (created_at),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9.11 导入日志表
CREATE TABLE IF NOT EXISTS import_logs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    import_code VARCHAR(50) UNIQUE NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    import_type VARCHAR(50) NOT NULL,
    file_name VARCHAR(255),
    file_path VARCHAR(500),
    total_count INTEGER,
    success_count INTEGER,
    failed_count INTEGER,
    error_details JSON,
    import_data JSON,
    status ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending',
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user_imports (user_id),
    INDEX idx_import_type (import_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 10. 分析相关表 (6张)
-- =============================================================================

-- 10.1 领域分析表
CREATE TABLE IF NOT EXISTS domain_analysis (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    analysis_date DATE NOT NULL,
    entity_type VARCHAR(20) NOT NULL,
    entity_id INTEGER NOT NULL,
    domain VARCHAR(50) NOT NULL,
    current_score DECIMAL(5,2),
    previous_score DECIMAL(5,2),
    score_change DECIMAL(5,2),
    percentile_rank INTEGER,
    max_score DECIMAL(5,2),
    min_score DECIMAL(5,2),
    median_score DECIMAL(5,2),
    std_deviation DECIMAL(5,2),
    sample_size INTEGER,
    analysis_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity (entity_type, entity_id),
    INDEX idx_analysis_date (analysis_date),
    INDEX idx_domain (domain)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10.2 分析缓存表
CREATE TABLE IF NOT EXISTS analysis_cache (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    cache_key VARCHAR(255) UNIQUE NOT NULL,
    cache_type VARCHAR(50),
    query_params JSON,
    result_data JSON,
    computation_time INTEGER,
    hit_count INTEGER DEFAULT 0,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cache_key (cache_key),
    INDEX idx_expires (expires_at),
    INDEX idx_cache_type (cache_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10.3 趋势预测表
CREATE TABLE IF NOT EXISTS trend_predictions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    entity_type VARCHAR(20) NOT NULL,
    entity_id INTEGER NOT NULL,
    prediction_date DATE NOT NULL,
    target_date DATE NOT NULL,
    domain VARCHAR(50),
    predicted_value DECIMAL(5,2),
    confidence_interval_lower DECIMAL(5,2),
    confidence_interval_upper DECIMAL(5,2),
    confidence_level DECIMAL(3,2),
    model_version VARCHAR(50),
    accuracy_score DECIMAL(3,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity (entity_type, entity_id),
    INDEX idx_prediction_date (prediction_date),
    INDEX idx_target_date (target_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10.4 对比分析表
CREATE TABLE IF NOT EXISTS comparative_analysis (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    analysis_type VARCHAR(50) NOT NULL,
    base_entity_type VARCHAR(20),
    base_entity_id INTEGER,
    compare_entity_type VARCHAR(20),
    compare_entity_id INTEGER,
    comparison_date DATE,
    comparison_results JSON,
    key_differences JSON,
    recommendations JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_base_entity (base_entity_type, base_entity_id),
    INDEX idx_compare_entity (compare_entity_type, compare_entity_id),
    INDEX idx_comparison_date (comparison_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10.5 仪表盘缓存表
CREATE TABLE IF NOT EXISTS dashboard_cache (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    cache_key VARCHAR(255) NOT NULL,
    cache_data JSON,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_cache (user_id, cache_key),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10.6 数据洞察表
CREATE TABLE IF NOT EXISTS dashboard_insights (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id VARCHAR(50) NOT NULL,
    insight_type VARCHAR(50) NOT NULL,
    metric_name VARCHAR(100),
    metric_value DECIMAL(10,2),
    trend VARCHAR(20),
    comparison_value DECIMAL(10,2),
    comparison_period VARCHAR(50),
    description TEXT,
    suggestions JSON,
    priority ENUM('high', 'medium', 'low') DEFAULT 'medium',
    is_read BOOLEAN DEFAULT false,
    valid_until TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_insights (user_id, is_read),
    INDEX idx_valid_until (valid_until),
    INDEX idx_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================================================
-- 创建基础数据
-- =============================================================================

-- 插入默认管理员用户
INSERT INTO users (id, username, password_hash, full_name, role)
VALUES ('admin', 'admin', '$2b$12$LQy0I0sBRFYPZKLBzcW0U.7kp2RfuYQJnGeAw0iGrJ7FzKUJ9J.5C', '系统管理员', 'admin');

-- 插入记录分类
INSERT INTO record_categories (category_code, name, type, icon, color, display_order) VALUES
('daily', '日常观察', 'observation', 'eye', '#4CAF50', 1),
('activity', '活动记录', 'observation', 'activity', '#2196F3', 2),
('learning', '学习成长', 'observation', 'book', '#FF9800', 3),
('social', '社交互动', 'observation', 'users', '#9C27B0', 4),
('special', '特殊事件', 'observation', 'star', '#F44336', 5);

-- 插入常用标签
INSERT INTO record_tags (name, category, is_recommended) VALUES
('独立完成', 'skill', true),
('团队合作', 'social', true),
('创造力', 'development', true),
('专注力', 'behavior', true),
('情绪管理', 'emotion', true);

-- 插入报告模板
INSERT INTO report_templates (template_code, name, type, is_default) VALUES
('monthly_basic', '月度基础评估报告', 'monthly', true),
('term_comprehensive', '学期综合评估报告', 'term', false),
('annual_development', '年度发展评估报告', 'annual', false);

-- =============================================================================
-- 创建触发器
-- =============================================================================

-- 更新班级人数触发器
DELIMITER $$
CREATE TRIGGER update_class_count
AFTER UPDATE ON children
FOR EACH ROW
BEGIN
    IF OLD.class_id != NEW.class_id THEN
        UPDATE classes SET current_count = (
            SELECT COUNT(*) FROM children
            WHERE class_id = NEW.class_id AND is_active = true
        ) WHERE id = NEW.class_id;

        IF OLD.class_id IS NOT NULL THEN
            UPDATE classes SET current_count = (
                SELECT COUNT(*) FROM children
                WHERE class_id = OLD.class_id AND is_active = true
            ) WHERE id = OLD.class_id;
        END IF;
    END IF;
END$$
DELIMITER ;

-- =============================================================================
-- 授权语句（生产环境需要修改）
-- =============================================================================
-- GRANT ALL PRIVILEGES ON kindergarten_db.* TO 'app_user'@'localhost' IDENTIFIED BY 'secure_password';
-- FLUSH PRIVILEGES;

-- =============================================================================
-- 完成提示
-- =============================================================================
SELECT '数据库创建完成！' AS message,
       (SELECT COUNT(*) FROM information_schema.tables
        WHERE table_schema = 'kindergarten_db') AS total_tables;