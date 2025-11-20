import axios from 'axios'

// 创建 axios 实例
const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 添加 token 如果存在
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response) {
      // 服务器响应了错误状态码
      const { status, data } = error.response
      console.error(`API错误 ${status}:`, data)

      if (status === 401) {
        // 未认证，跳转到登录页
        localStorage.removeItem('token')
        // window.location.href = '/login'
      }

      return Promise.reject(data)
    } else if (error.request) {
      // 请求发出但没有收到响应
      console.error('网络错误:', error.request)
      return Promise.reject({ message: '网络连接失败，请检查网络' })
    } else {
      // 其他错误
      console.error('未知错误:', error.message)
      return Promise.reject({ message: error.message })
    }
  }
)

export default api