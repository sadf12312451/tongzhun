/**
 * 观察记录数据适配器
 * 将后端数据格式转换为前端期望的格式
 */

/**
 * 格式化时间
 * @param {String} time 时间字符串 "HH:MM:SS"
 * @returns {String} 格式化的时间 "HH:MM"
 */
function formatTime(time) {
  if (!time) return ''
  if (time.includes(':')) {
    return time.split(':').slice(0, 2).join(':')
  }
  return time
}

/**
 * 格式化日期为相对时间
 * @param {String} dateStr 日期字符串
 * @returns {String} 相对时间描述
 */
function formatRelativeDate(dateStr) {
  if (!dateStr) return ''

  const date = new Date(dateStr)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)

  const recordDate = new Date(date.getFullYear(), date.getMonth(), date.getDate())

  if (recordDate.getTime() === today.getTime()) {
    return '今天'
  } else if (recordDate.getTime() === yesterday.getTime()) {
    return '昨天'
  } else {
    const diff = Math.floor((today - recordDate) / (1000 * 60 * 60 * 24))
    if (diff < 7) {
      return `${diff}天前`
    } else if (diff < 30) {
      return `${Math.floor(diff / 7)}周前`
    } else {
      return `${Math.floor(diff / 30)}个月前`
    }
  }
}

/**
 * 获取API基础URL（与request.js保持一致）
 * @returns {String} API基础URL
 */
function getBaseURL() {
  const isCloudStudio = window.location.hostname.includes('cloudstudio')

  if (isCloudStudio) {
    // CloudStudio 环境：使用相同的主机名但不同端口
    const hostname = window.location.hostname.replace('--5173', '--8000').replace('--5174', '--8000')
    return `https://${hostname}`
  } else {
    // 本地开发环境
    return 'http://localhost:8000'
  }
}

/**
 * 处理媒体URL，确保包含完整的服务器地址
 * @param {Array} mediaUrls 媒体URL数组
 * @returns {Array} 处理后的媒体数组
 */
function processMediaUrls(mediaUrls) {
  if (!mediaUrls || !Array.isArray(mediaUrls)) return []

  const baseURL = getBaseURL()

  return mediaUrls.map(media => {
    if (typeof media === 'string') {
      // 如果是字符串，转换为对象格式
      return {
        type: 'image',
        url: media.startsWith('http') ? media : `${baseURL}${media}`
      }
    } else if (media && typeof media === 'object') {
      // 如果是对象，处理URL
      return {
        ...media,
        url: media.url && !media.url.startsWith('http')
          ? `${baseURL}${media.url}`
          : media.url
      }
    }
    return media
  })
}

/**
 * 适配单个观察记录
 * @param {Object} backendRecord 后端返回的记录数据
 * @returns {Object} 前端格式的记录数据
 */
export function adaptRecord(backendRecord) {
  if (!backendRecord) return null

  return {
    id: backendRecord.id,
    type: backendRecord.record_type,  // 后端: record_type -> 前端: type
    title: backendRecord.title || '观察记录',
    time: formatTime(backendRecord.observation_time),
    date: backendRecord.observation_date,
    relativeDate: formatRelativeDate(backendRecord.observation_date),
    childId: backendRecord.child_id,
    childName: backendRecord.child_name || '未知',
    category: backendRecord.category || '日常观察',
    content: backendRecord.content,
    location: backendRecord.location,
    domain: backendRecord.domain,

    // 媒体文件转换 - 处理URL以包含完整的服务器地址
    media: processMediaUrls(backendRecord.media_urls),

    // 标签
    tags: backendRecord.tags || [],

    // AI分析
    aiAnalysis: backendRecord.ai_analysis,

    // 社交互动
    likes: backendRecord.likes_count || 0,
    comments: backendRecord.comments_count || 0,
    liked: backendRecord.liked || false,

    // 其他
    isPublic: backendRecord.is_public,
    observerId: backendRecord.observer_id,
    observerName: backendRecord.observer_name || '未知',
    createdAt: backendRecord.created_at,
    updatedAt: backendRecord.updated_at
  }
}

/**
 * 适配记录列表
 * @param {Array} backendRecords 后端返回的记录列表
 * @returns {Array} 前端格式的记录列表
 */
export function adaptRecords(backendRecords) {
  if (!Array.isArray(backendRecords)) return []
  return backendRecords.map(adaptRecord)
}

/**
 * 按日期分组记录
 * @param {Array} records 记录列表
 * @returns {Array} 分组后的记录
 */
export function groupRecordsByDate(records) {
  if (!Array.isArray(records)) return []

  const groups = {}

  records.forEach(record => {
    const dateKey = record.relativeDate || '其他'
    if (!groups[dateKey]) {
      groups[dateKey] = []
    }
    groups[dateKey].push(record)
  })

  // 转换为数组格式，并排序
  const dateOrder = ['今天', '昨天']
  const result = []

  // 先添加今天和昨天
  dateOrder.forEach(date => {
    if (groups[date]) {
      result.push({
        date,
        records: groups[date]
      })
    }
  })

  // 添加其他日期
  Object.keys(groups).forEach(date => {
    if (!dateOrder.includes(date)) {
      result.push({
        date,
        records: groups[date]
      })
    }
  })

  return result
}

/**
 * 准备创建记录的表单数据
 * @param {Object} recordData 记录数据
 * @returns {FormData} 表单数据
 */
export function prepareRecordFormData(recordData) {
  const formData = new FormData()

  // 基础字段
  formData.append('child_id', recordData.childId)
  formData.append('record_type', recordData.type || 'daily')
  formData.append('title', recordData.title || '')
  formData.append('content', recordData.content)
  formData.append('category', recordData.category || '')
  formData.append('observation_date', recordData.date || new Date().toISOString().split('T')[0])

  if (recordData.time) {
    formData.append('observation_time', recordData.time)
  }

  if (recordData.location) {
    formData.append('location', recordData.location)
  }

  if (recordData.domain) {
    formData.append('domain', recordData.domain)
  }

  // JSON字段
  if (recordData.tags && recordData.tags.length > 0) {
    formData.append('tags', JSON.stringify(recordData.tags))
  }

  if (recordData.mediaUrls && recordData.mediaUrls.length > 0) {
    formData.append('media_urls', JSON.stringify(recordData.mediaUrls))
  }

  formData.append('is_public', recordData.isPublic !== false)

  // 文件（如果有）
  if (recordData.files && recordData.files.length > 0) {
    recordData.files.forEach((file, index) => {
      formData.append(`file_${index}`, file)
    })
  }

  return formData
}

/**
 * 获取记录类型的图标配置
 * @param {String} type 记录类型
 * @returns {Object} 图标配置
 */
export function getRecordTypeConfig(type) {
  const configs = {
    milestone: {
      icon: 'Trophy',
      color: 'text-yellow-600',
      bgColor: 'bg-yellow-100',
      label: '里程碑'
    },
    daily: {
      icon: 'Calendar',
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
      label: '日常记录'
    },
    health: {
      icon: 'Heart',
      color: 'text-red-600',
      bgColor: 'bg-red-100',
      label: '健康记录'
    },
    skill: {
      icon: 'Star',
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
      label: '技能发展'
    },
    behavior: {
      icon: 'FileText',
      color: 'text-green-600',
      bgColor: 'bg-green-100',
      label: '行为观察'
    },
    photo: {
      icon: 'Camera',
      color: 'text-indigo-600',
      bgColor: 'bg-indigo-100',
      label: '照片记录'
    },
    video: {
      icon: 'Video',
      color: 'text-pink-600',
      bgColor: 'bg-pink-100',
      label: '视频记录'
    }
  }

  return configs[type] || configs.daily
}

export default {
  adaptRecord,
  adaptRecords,
  groupRecordsByDate,
  prepareRecordFormData,
  getRecordTypeConfig
}