import request from '@/utils/request'
import axios from 'axios'

/**
 * 创建专门用于聊天API的axios实例（更长的超时时间）
 */
const createChatRequest = () => {
  // 判断是否在 CloudStudio 环境
  const isCloudStudio = window.location.hostname.includes('cloudstudio')

  // 根据环境设置不同的 baseURL
  const getBaseURL = () => {
    if (isCloudStudio) {
      // CloudStudio 环境：使用相同的主机名但不同端口
      const hostname = window.location.hostname.replace('--5173', '--8000').replace('--5174', '--8000')
      return `https://${hostname}`
    } else {
      // 本地开发环境
      return 'http://localhost:8000'
    }
  }

  // 创建专门的axios实例，设置更长的超时时间（120秒）
  const chatRequest = axios.create({
    baseURL: getBaseURL(),
    timeout: 120000  // 120秒超时，适合AI模型调用
  })

  // 请求拦截器（添加token）
  chatRequest.interceptors.request.use(
    config => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers['Authorization'] = `Bearer ${token}`
      }
      console.log('🤖 AI聊天API请求开始，超时设置：120秒')
      return config
    },
    error => {
      console.error('聊天请求错误:', error)
      return Promise.reject(error)
    }
  )

  // 响应拦截器
  chatRequest.interceptors.response.use(
    response => {
      const res = response.data
      console.log('✅ AI聊天API响应成功')

      // 如果已经是统一格式（有 code 字段），直接返回
      if (res.code !== undefined) {
        if (res.code !== 200) {
          console.error('聊天响应错误:', res.message)
          if (res.code === 401) {
            localStorage.removeItem('token')
            localStorage.removeItem('userInfo')
            window.location.href = '/login'
          }
          return Promise.reject(new Error(res.message || 'Error'))
        }
        return res
      }

      // 其他响应，包装成统一格式
      return {
        code: 200,
        data: res,
        message: 'success'
      }
    },
    error => {
      // 特别处理超时错误
      if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
        console.error('⏱️ AI聊天API超时（120秒）')
        return Promise.reject(new Error('AI响应超时，请稍后重试'))
      }

      console.error('聊天响应错误:', error)

      if (error.response?.status === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        window.location.href = '/login'
      }

      return Promise.reject(error)
    }
  )

  return chatRequest
}

// 创建聊天专用的请求实例
const chatRequest = createChatRequest()

/**
 * AI聊天相关API
 */
export const chatAPI = {
  /**
   * 发送消息（使用长超时的聊天请求实例）
   * @param {string} message - 用户消息
   * @param {string} sessionId - 会话ID（可选）
   * @returns {Promise} AI回复
   */
  sendMessage(message, sessionId = null) {
    return chatRequest({
      url: '/api/chat/send',
      method: 'post',
      data: {
        message,
        session_id: sessionId
      }
    })
  },

  /**
   * 获取聊天历史
   * @param {string} sessionId - 会话ID（可选）
   * @param {number} limit - 返回数量限制
   * @returns {Promise} 聊天历史
   */
  getHistory(sessionId = null, limit = 20) {
    return request({
      url: '/api/chat/history',
      method: 'get',
      params: {
        session_id: sessionId,
        limit
      }
    })
  },

  /**
   * 清除会话
   * @param {string} sessionId - 会话ID（可选）
   * @returns {Promise}
   */
  clearSession(sessionId = null) {
    return request({
      url: '/api/chat/clear',
      method: 'post',
      data: {
        session_id: sessionId
      }
    })
  },

  /**
   * 获取快速问题
   * @param {string} category - 问题分类（可选）
   * @returns {Promise} 快速问题列表
   */
  getQuickQuestions(category = null) {
    return request({
      url: '/api/chat/quick-questions',
      method: 'get',
      params: category ? { category } : {}
    })
  },

  /**
   * RAG政策搜索
   * @param {string} query - 搜索查询
   * @param {number} k - 返回数量
   * @param {number} ageMonth - 月龄（可选）
   * @param {string} domain - 发展领域（可选）
   * @returns {Promise} 搜索结果
   */
  searchPolicy(query, k = 5, ageMonth = null, domain = null) {
    return request({
      url: '/api/v1/search/policy',
      method: 'get',
      params: {
        query,
        k,
        age_month: ageMonth,
        domain
      }
    })
  },

  /**
   * 获取发展标准
   * @param {string} ageRange - 年龄段
   * @param {string} domain - 发展领域
   * @returns {Promise} 发展标准
   */
  getDevelopmentStandards(ageRange, domain) {
    return request({
      url: `/api/v1/search/standards/${ageRange}/${domain}`,
      method: 'get'
    })
  }
}

/**
 * AI分析相关API（用于更深度的分析）
 */
export const aiAnalysisAPI = {
  /**
   * 分析单个维度（使用长超时的聊天请求实例）
   * @param {number} childId - 幼儿ID
   * @param {string} dimension - 维度名称
   * @param {string} content - 观察内容
   * @param {number} ageMonths - 月龄（可选）
   * @returns {Promise} 分析结果
   */
  analyzeDimension(childId, dimension, content, ageMonths = null) {
    return chatRequest({
      url: '/api/ai/analyze-dimension',
      method: 'post',
      data: {
        child_id: childId,
        dimension,
        content,
        age_months: ageMonths
      }
    })
  },

  /**
   * 基于日常记录分析（使用长超时的聊天请求实例）
   * @param {number} childId - 幼儿ID
   * @param {string} period - 时间段
   * @returns {Promise} 综合分析结果
   */
  analyzeFromRecords(childId, period = '1month') {
    return chatRequest({
      url: '/api/ai/analyze-from-records',
      method: 'post',
      data: {
        child_id: childId,
        period
      }
    })
  }
}

// 导出所有API
export default {
  chatAPI,
  aiAnalysisAPI
}