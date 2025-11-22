"""
创建健康记录表的SQL脚本
"""

-- 如果表不存在则创建
CREATE TABLE IF NOT EXISTS `child_health_records` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '健康记录ID，自增主键',
  `child_id` INT UNSIGNED NOT NULL COMMENT '幼儿ID，关联children表',
  `record_date` DATE NOT NULL COMMENT '记录日期',
  `height` DECIMAL(5,2) DEFAULT NULL COMMENT '身高（厘米）',
  `weight` DECIMAL(5,2) DEFAULT NULL COMMENT '体重（千克）',
  `bmi` DECIMAL(4,2) DEFAULT NULL COMMENT 'BMI指数，自动计算',
  `head_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '头围（厘米）',
  `chest_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '胸围（厘米）',
  `vision_left` VARCHAR(10) DEFAULT NULL COMMENT '左眼视力，如：5.0',
  `vision_right` VARCHAR(10) DEFAULT NULL COMMENT '右眼视力',
  `vision_status` VARCHAR(20) DEFAULT NULL COMMENT '视力状态',
  `hearing_status` VARCHAR(20) DEFAULT NULL COMMENT '听力状态：normal-正常, attention-需关注',
  `hearing_notes` TEXT DEFAULT NULL COMMENT '听力备注',
  `blood_type` VARCHAR(10) DEFAULT NULL COMMENT '血型：A, B, AB, O',
  `allergies` TEXT DEFAULT NULL COMMENT '过敏史，如：海鲜过敏、花粉过敏',
  `medical_history` TEXT DEFAULT NULL COMMENT '病史记录',
  `vaccinations` JSON DEFAULT NULL COMMENT '疫苗接种记录JSON',
  `special_needs` TEXT DEFAULT NULL COMMENT '特殊需求说明',
  `doctor_notes` TEXT DEFAULT NULL COMMENT '医生备注',
  `sleep_hours` DECIMAL(3,1) DEFAULT NULL COMMENT '日均睡眠时长（小时）',
  `diet_notes` TEXT DEFAULT NULL COMMENT '饮食备注',
  `exercise_minutes` INT DEFAULT NULL COMMENT '日均运动时长（分钟）',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_child_id` (`child_id`),
  KEY `idx_record_date` (`record_date`),
  CONSTRAINT `fk_health_records_child` FOREIGN KEY (`child_id`) REFERENCES `children` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='幼儿健康档案表，记录体检、疫苗、过敏等健康信息';