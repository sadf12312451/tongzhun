-- 添加缺失的字段到 child_health_records 表
ALTER TABLE `child_health_records`
ADD COLUMN `head_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '头围（厘米）',
ADD COLUMN `chest_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '胸围（厘米）',
ADD COLUMN `vision_status` VARCHAR(20) DEFAULT NULL COMMENT '视力状态',
ADD COLUMN `hearing_notes` TEXT DEFAULT NULL COMMENT '听力备注',
ADD COLUMN `sleep_hours` DECIMAL(3,1) DEFAULT NULL COMMENT '日均睡眠时长（小时）',
ADD COLUMN `diet_notes` TEXT DEFAULT NULL COMMENT '饮食备注',
ADD COLUMN `exercise_minutes` INT DEFAULT NULL COMMENT '日均运动时长（分钟）',
ADD COLUMN `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间';