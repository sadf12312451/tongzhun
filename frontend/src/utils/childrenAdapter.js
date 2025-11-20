/**
 * 幼儿数据适配器
 * 将后端返回的数据格式转换为前端UI需要的格式
 */

/**
 * 将月龄转换为年龄显示格式
 * @param {Number} ageMonths 月龄
 * @returns {String} 年龄显示格式，如"5岁3个月"
 */
export function formatAge(ageMonths) {
  if (!ageMonths && ageMonths !== 0) return '未知'

  const years = Math.floor(ageMonths / 12)
  const months = ageMonths % 12

  if (years === 0) {
    return `${months}个月`
  } else if (months === 0) {
    return `${years}岁`
  } else {
    return `${years}岁${months}个月`
  }
}

/**
 * 将后端的development_status映射为前端的status
 * @param {String} developmentStatus 后端的发展状态
 * @returns {String} 前端的状态
 */
export function mapStatus(developmentStatus) {
  const statusMap = {
    'excellent': 'excellent',  // 优秀
    'normal': 'normal',        // 正常
    'attention': 'attention'   // 需要关注
  }
  return statusMap[developmentStatus] || 'normal'
}

/**
 * 格式化时间显示
 * @param {String} dateString ISO日期字符串
 * @returns {String} 相对时间，如"2天前"、"今天"
 */
export function formatRelativeTime(dateString) {
  if (!dateString) return '从未'

  const date = new Date(dateString)
  const now = new Date()
  const diffTime = now - date
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))

  if (diffDays === 0) {
    return '今天'
  } else if (diffDays === 1) {
    return '昨天'
  } else if (diffDays < 7) {
    return `${diffDays}天前`
  } else if (diffDays < 30) {
    const weeks = Math.floor(diffDays / 7)
    return `${weeks}周前`
  } else if (diffDays < 365) {
    const months = Math.floor(diffDays / 30)
    return `${months}个月前`
  } else {
    return '超过1年'
  }
}

/**
 * 将评估分数转换为百分比
 * @param {Number} score 5分制分数
 * @returns {Number} 百分比分数
 */
export function scoreToPercentage(score) {
  if (!score && score !== 0) return 0
  return Math.round((score / 5.0) * 100)
}

/**
 * 适配单个幼儿数据
 * @param {Object} backendChild 后端返回的幼儿数据
 * @param {Object} assessment 可选的评估数据
 * @returns {Object} 前端格式的幼儿数据
 */
export function adaptChild(backendChild, assessment = null) {
  if (!backendChild) return null

  // 基础数据转换
  const child = {
    id: backendChild.id,
    name: backendChild.name || '未知',
    age: formatAge(backendChild.age_months),
    status: mapStatus(backendChild.development_status),
    gender: backendChild.gender === 'male' ? '男' : '女',
    className: backendChild.class_name || '未分班',
    classId: backendChild.class_id,
    isActive: backendChild.is_active !== false,

    // 默认值
    lastAssessed: '从未',
    health: 0,
    language: 0,
    social: 0,
    science: 0,
    art: 0,
    parent: backendChild.guardian_name || '未登记',  // 如果后端有监护人字段

    // 原始数据（供详情页使用）
    raw: backendChild
  }

  // 如果有评估数据，更新相关字段
  if (assessment && assessment.assessment_date) {
    child.lastAssessed = formatRelativeTime(assessment.assessment_date)
    child.health = scoreToPercentage(assessment.health_score)
    child.language = scoreToPercentage(assessment.language_score)
    child.social = scoreToPercentage(assessment.social_score)
    child.science = scoreToPercentage(assessment.science_score)
    child.art = scoreToPercentage(assessment.art_score)
    child.assessmentId = assessment.id
  }

  return child
}

/**
 * 适配幼儿列表数据
 * @param {Array} backendChildren 后端返回的幼儿列表
 * @param {Object} assessmentsMap 评估数据映射 {childId: assessment}
 * @returns {Array} 前端格式的幼儿列表
 */
export function adaptChildren(backendChildren, assessmentsMap = {}) {
  if (!Array.isArray(backendChildren)) return []

  return backendChildren.map(child => {
    const assessment = assessmentsMap[child.id] || null
    return adaptChild(child, assessment)
  }).filter(Boolean)
}

/**
 * 适配统计数据
 * @param {Object} backendStats 后端返回的统计数据
 * @returns {Object} 前端格式的统计数据
 */
export function adaptStats(backendStats) {
  if (!backendStats) {
    return {
      total: 0,
      excellent: 0,
      attention: 0,
      todayAssessed: 0
    }
  }

  // 计算优秀率（excellent）
  const excellentCount = backendStats.development_status?.excellent || 0
  const total = backendStats.total || 1  // 避免除零
  const excellentRate = Math.round((excellentCount / total) * 100)

  // 需关注人数（attention）
  const attentionCount = backendStats.development_status?.attention || 0

  return {
    total: backendStats.total || 0,
    excellent: excellentRate,
    attention: attentionCount,
    todayAssessed: backendStats.today_assessed || 0,  // 需要后端支持

    // 额外的统计信息
    gender: backendStats.gender || {},
    healthStatus: backendStats.health_status || {},
    developmentStatus: backendStats.development_status || {},
    byClass: backendStats.by_class || []
  }
}

/**
 * 适配筛选状态数据
 * @param {Object} stats 统计数据
 * @returns {Array} 筛选标签数组
 */
export function adaptFilterStatus(stats) {
  const total = stats.total || 0
  const devStatus = stats.development_status || {}  // 修正：使用下划线形式

  return [
    {
      key: 'all',
      label: '全部',
      count: total
    },
    {
      key: 'excellent',
      label: '优秀',
      count: devStatus.excellent || 0
    },
    {
      key: 'normal',
      label: '正常',
      count: devStatus.normal || 0
    },
    {
      key: 'attention',
      label: '关注',
      count: devStatus.attention || 0
    }
  ]
}

export default {
  formatAge,
  mapStatus,
  formatRelativeTime,
  scoreToPercentage,
  adaptChild,
  adaptChildren,
  adaptStats,
  adaptFilterStatus
}