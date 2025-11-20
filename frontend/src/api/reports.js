/**
 * 报告管理 API
 * 对接后端报告生成、查询、导出、分享功能
 */

import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// 创建axios实例
const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 60000, // 报告生成可能需要较长时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器：添加token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器：统一错误处理
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    console.error('API Error:', message)
    return Promise.reject(new Error(message))
  }
)

export const reportsAPI = {
  /**
   * 获取报告列表
   * @param {Object} params - 查询参数
   * @param {number} params.assessment_id - 评估ID（可选）
   * @param {string} params.report_type - 报告类型（可选）
   * @param {string} params.start_date - 开始日期（可选）
   * @param {string} params.end_date - 结束日期（可选）
   * @param {number} params.skip - 跳过数量
   * @param {number} params.limit - 返回数量
   */
  async getReports(params = {}) {
    const defaultParams = {
      skip: 0,
      limit: 50,
      ...params
    }
    return await apiClient.get('/api/reports', { params: defaultParams })
  },

  /**
   * 获取报告生成状态
   * @param {number} reportId - 报告ID
   */
  async getReportStatus(reportId) {
    return await apiClient.get(`/api/reports/${reportId}/status`)
  },

  /**
   * 获取报告详情
   * @param {number} reportId - 报告ID
   */
  async getReportDetail(reportId) {
    return await apiClient.get(`/api/reports/${reportId}`)
  },

  /**
   * 生成报告
   * @param {Object} reportData - 报告数据
   * @param {number} reportData.assessment_id - 评估ID（必需）
   * @param {string} reportData.report_type - 报告类型（comprehensive/development/comparison/intervention）
   * @param {string} reportData.format - 格式（html/pdf/markdown/json）
   * @param {Object} options - 生成选项
   * @param {boolean} options.use_llm - 是否使用LLM分析（默认true）
   * @param {string} options.observation_period - 观察记录时间范围（1week/1month/3months，默认1month）
   */
  async createReport(reportData, options = {}) {
    const {
      use_llm = true,
      observation_period = '1month'
    } = options

    return await apiClient.post('/api/reports', reportData, {
      params: {
        use_llm,
        observation_period
      }
    })
  },

  /**
   * 导出报告
   * @param {number} reportId - 报告ID
   * @param {string} format - 导出格式（html/pdf/docx/markdown/json）
   */
  async exportReport(reportId, format = 'html') {
    return await apiClient.post(`/api/reports/${reportId}/export`, null, {
      params: { format }
    })
  },

  /**
   * 分享报告
   * @param {number} reportId - 报告ID
   * @param {number} expiresHours - 有效期（小时）
   */
  async shareReport(reportId, expiresHours = 72) {
    return await apiClient.post(`/api/reports/${reportId}/share`, null, {
      params: { expires_hours: expiresHours }
    })
  },

  /**
   * 通过分享码访问报告（无需登录）
   * @param {string} shareCode - 分享码
   */
  async getSharedReport(shareCode) {
    return await apiClient.get(`/api/reports/shared/${shareCode}`)
  },

  /**
   * 删除报告（需要管理员权限）
   * @param {number} reportId - 报告ID
   */
  async deleteReport(reportId) {
    return await apiClient.delete(`/api/reports/${reportId}`)
  },

  /**
   * 获取报告统计
   * @param {Object} params - 查询参数
   */
  async getStatistics(params = {}) {
    return await apiClient.get('/api/reports/statistics/overview', { params })
  }
}

export default reportsAPI
