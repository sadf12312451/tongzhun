import request from '@/utils/request'
import axios from 'axios'

// 防止重复跳转的标志
let isRedirecting = false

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
          if (res.code === 401 && !isRedirecting) {
            isRedirecting = true

            // 立即清除所有认证信息
            localStorage.removeItem('token')
            localStorage.removeItem('userInfo')
            localStorage.removeItem('refreshToken')

            // 使用 replace 而不是 href，避免历史记录问题
            setTimeout(() => {
              window.location.replace('/login')
            }, 100)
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

      if (error.response?.status === 401 && !isRedirecting) {
        isRedirecting = true

        // 立即清除所有认证信息
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        localStorage.removeItem('refreshToken')

        // 使用 replace 而不是 href，避免历史记录问题
        setTimeout(() => {
          window.location.replace('/login')
        }, 100)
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
   * 流式发送消息（推荐使用）
   * @param {string} message - 用户消息
   * @param {string} sessionId - 会话ID（可选）
   * @param {Object} callbacks - 回调函数集合
   * @param {Function} callbacks.onStart - 开始回调
   * @param {Function} callbacks.onContent - 内容片段回调
   * @param {Function} callbacks.onDone - 完成回调
   * @param {Function} callbacks.onError - 错误回调
   * @returns {Promise<void>}
   */
  async sendMessageStream(message, sessionId = null, callbacks = {}) {
    const { onStart, onContent, onDone, onError } = callbacks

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

    const baseURL = getBaseURL()
    const token = localStorage.getItem('token')

    try {
      console.log('📡 开始流式请求...')
      const response = await fetch(`${baseURL}/api/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : ''
        },
        body: JSON.stringify({
          message,
          session_id: sessionId
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      console.log('📡 响应已接收，开始读取流...')
      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      let buffer = ''
      let chunkCount = 0

      while (true) {
        const { done, value } = await reader.read()

        if (done) {
          console.log('📡 流式读取完成，共', chunkCount, '个chunk')
          break
        }

        chunkCount++
        // 解码数据块
        const chunk = decoder.decode(value, { stream: true })
        // console.log(`📡 原始chunk #${chunkCount}:`, chunk.substring(0, 100))  // 注释掉日志

        buffer += chunk

        // 按行分割处理SSE事件
        const lines = buffer.split('\n')
        buffer = lines.pop() || '' // 保留未完整的行

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const jsonStr = line.slice(6)
              const data = JSON.parse(jsonStr)

              // console.log('📨 SSE事件:', data.type, data.text ? `(${data.text.length}字符)` : '')  // 注释掉日志

              switch (data.type) {
                case 'start':
                  if (onStart) onStart(data)
                  break

                case 'content':
                  if (onContent) {
                    // console.log('✍️ 调用onContent:', data.text)  // 注释掉日志
                    onContent(data.text)
                  }
                  break

                case 'done':
                  if (onDone) onDone(data)
                  break

                case 'error':
                  if (onError) onError(data.message)
                  break

                default:
                  // 忽略其他类型的事件
                  break
              }
            } catch (e) {
              console.error('解析SSE数据失败:', e, line)
            }
          }
        }
      }
    } catch (error) {
      console.error('流式请求失败:', error)
      if (onError) {
        onError(error.message || '网络连接出现问题，请稍后重试')
      }
      throw error
    }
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