-- 添加缺失的字段到 child_health_records 表
ALTER TABLE `child_health_records`
ADD COLUMN IF NOT EXISTS `head_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '头围（厘米）' AFTER `bmi`,
ADD COLUMN IF NOT EXISTS `chest_circumference` DECIMAL(5,2) DEFAULT NULL COMMENT '胸围（厘米）' AFTER `head_circumference`,
ADD COLUMN IF NOT EXISTS `vision_status` VARCHAR(20) DEFAULT NULL COMMENT '视力状态' AFTER `vision_right`,
ADD COLUMN IF NOT EXISTS `hearing_notes` TEXT DEFAULT NULL COMMENT '听力备注' AFTER `hearing_status`,
ADD COLUMN IF NOT EXISTS `sleep_hours` DECIMAL(3,1) DEFAULT NULL COMMENT '日均睡眠时长（小时）' AFTER `doctor_notes`,
ADD COLUMN IF NOT EXISTS `diet_notes` TEXT DEFAULT NULL COMMENT '饮食备注' AFTER `sleep_hours`,
ADD COLUMN IF NOT EXISTS `exercise_minutes` INT DEFAULT NULL COMMENT '日均运动时长（分钟）' AFTER `diet_notes`;