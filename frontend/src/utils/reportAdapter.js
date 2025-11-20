/**
 * 报告数据适配器
 * 将后端返回的数据格式转换为前端UI需要的格式
 */

/**
 * 转换单个报告数据
 * @param {Object} backendReport - 后端返回的报告对象
 * @returns {Object} 前端UI格式的报告对象
 */
export function adaptReportFromBackend(backendReport) {
  if (!backendReport) return null

  // content 现在是 JSON 字符串，需要解析
  let content = {}
  try {
    if (typeof backendReport.content === 'string') {
      content = JSON.parse(backendReport.content)
    } else {
      content = backendReport.content || {}
    }
  } catch (error) {
    console.error('解析报告内容失败:', error)
    content = {}
  }

  const scores = content.assessment_scores || {}
  const childInfo = content.child_info || {}
  const aiAnalysis = content.ai_analysis || {}

  // 转换分数：5分制 → 100分制
  const toPercentage = (score) => {
    if (score === null || score === undefined) return 0
    return Math.round((score / 5.0) * 100)
  }

  // 构建领域分数数组
  const domains = [
    { name: '健康', score: toPercentage(scores.health || 0) },
    { name: '语言', score: toPercentage(scores.language || 0) },
    { name: '社会', score: toPercentage(scores.social || 0) },
    { name: '科学', score: toPercentage(scores.science || 0) },
    { name: '艺术', score: toPercentage(scores.art || 0) }
  ]

  // 提取AI洞察
  let aiInsights = ''
  if (aiAnalysis.overall_evaluation) {
    aiInsights = aiAnalysis.overall_evaluation
  } else if (aiAnalysis.strengths && aiAnalysis.strengths.length > 0) {
    aiInsights = `优势领域：${aiAnalysis.strengths.join('、')}`
  }

  // 限制洞察长度
  if (aiInsights.length > 50) {
    aiInsights = aiInsights.substring(0, 47) + '...'
  }

  return {
    id: backendReport.id,
    childName: childInfo.name || '未知',
    type: getReportTypeLabel(backendReport.report_type),
    status: backendReport.status || 'completed',
    date: formatDate(backendReport.created_at),  // 修正：使用 created_at
    evaluator: getEvaluatorName(backendReport.generated_by, content),
    domains: domains,
    aiInsights: aiInsights || '暂无AI分析',
    // 额外信息（用于详情查看）
    rawContent: content,
    assessmentId: backendReport.assessment_id,
    format: backendReport.format,
    filePath: backendReport.file_path,
    isProcessing: backendReport.status === 'generating' || backendReport.status === 'processing'  // 兼容两种状态
  }
}

/**
 * 转换报告列表
 * @param {Array} backendReports - 后端返回的报告数组
 * @returns {Array} 前端UI格式的报告数组
 */
export function adaptReportsFromBackend(backendReports) {
  if (!Array.isArray(backendReports)) return []
  return backendReports.map(adaptReportFromBackend).filter(Boolean)
}

/**
 * 获取报告类型标签
 * @param {string} type - 后端报告类型枚举
 * @returns {string} 中文标签
 */
function getReportTypeLabel(type) {
  // 如果是字符串，直接使用
  if (typeof type === 'string') {
    const labels = {
      'comprehensive': '综合评估报告',
      'development': '发展趋势报告',
      'comparison': '同龄对比报告',
      'intervention': '干预建议报告',
      'standard': '标准评估报告',
      'intelligent': 'AI智能分析报告',
      'custom': '自定义报告'
    }
    return labels[type] || type
  }

  // 如果是对象（可能是后端返回的枚举对象），取其值
  if (type && typeof type === 'object' && type.value) {
    return getReportTypeLabel(type.value)
  }

  return '评估报告'
}

/**
 * 获取评估者名称
 * @param {string} generatedBy - 生成者用户ID
 * @param {Object} content - 报告内容
 * @returns {string} 评估者名称
 */
function getEvaluatorName(generatedBy, content) {
  // 如果有AI分析，显示AI系统
  if (content.ai_analysis && Object.keys(content.ai_analysis).length > 0) {
    return 'AI系统'
  }

  // 否则返回用户ID（后续可以通过用户API获取真实姓名）
  return generatedBy || '系统'
}

/**
 * 格式化日期
 * @param {string} isoDate - ISO格式日期字符串
 * @returns {string} 格式化后的日期（MM-DD）
 */
function formatDate(isoDate) {
  if (!isoDate) return '--'

  try {
    const date = new Date(isoDate)
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    return `${month}-${day}`
  } catch (error) {
    console.error('日期格式化失败:', error)
    return '--'
  }
}

/**
 * 格式化完整日期时间
 * @param {string} isoDate - ISO格式日期字符串
 * @returns {string} 格式化后的日期时间（YYYY-MM-DD HH:mm:ss）
 */
export function formatDateTime(isoDate) {
  if (!isoDate) return '--'

  try {
    const date = new Date(isoDate)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
  } catch (error) {
    console.error('日期时间格式化失败:', error)
    return '--'
  }
}

/**
 * 准备后端创建报告的数据
 * @param {Object} formData - 前端表单数据
 * @returns {Object} 后端API需要的数据格式
 */
export function prepareReportForBackend(formData) {
  return {
    assessment_id: formData.assessmentId,
    report_type: formData.reportType || 'comprehensive',
    format: formData.format || 'html'
  }
}

/**
 * 下载文件
 * @param {string} content - 文件内容
 * @param {string} filename - 文件名
 * @param {string} mimeType - MIME类型
 */
export function downloadFile(content, filename, mimeType = 'text/html') {
  try {
    const blob = new Blob([content], { type: mimeType })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (error) {
    console.error('文件下载失败:', error)
    throw new Error('文件下载失败')
  }
}

/**
 * 获取MIME类型
 * @param {string} format - 文件格式
 * @returns {string} MIME类型
 */
export function getMimeType(format) {
  const mimeTypes = {
    'html': 'text/html',
    'markdown': 'text/markdown',
    'json': 'application/json',
    'pdf': 'application/pdf',
    'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'doc': 'application/msword',
    'txt': 'text/plain'
  }
  return mimeTypes[format] || 'text/plain'
}

export default {
  adaptReportFromBackend,
  adaptReportsFromBackend,
  prepareReportForBackend,
  downloadFile,
  getMimeType,
  formatDateTime
}
