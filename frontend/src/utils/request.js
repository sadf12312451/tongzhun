import axios from 'axios'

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

// 防止重复跳转的标志
let isRedirecting = false

// 创建axios实例
const request = axios.create({
  baseURL: getBaseURL(),
  timeout: 30000
})

console.log('API BaseURL:', request.defaults.baseURL)

// 请求拦截器
request.interceptors.request.use(
  config => {
    // 从localStorage获取token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    const res = response.data

    // FastAPI 直接返回 JSON，需要包装成统一格式
    // 如果响应中有 access_token（登录接口），则转换格式
    if (res.access_token) {
      return {
        code: 200,
        data: {
          token: res.access_token,
          refresh_token: res.refresh_token || null,
          user: res.user
        },
        message: 'success'
      }
    }

    // 如果已经是统一格式（有 code 字段），直接返回
    if (res.code !== undefined) {
      if (res.code !== 200) {
        console.error('响应错误:', res.message)
        if (res.code === 401 && !isRedirecting) {
          isRedirecting = true

          // 立即清除所有认证信息
          localStorage.removeItem('token')
          localStorage.removeItem('userInfo')
          localStorage.removeItem('refreshToken')

          // 使用 replace 而不是 href，避免历史记录问题
          // 添加一个小延迟确保localStorage清除完成
          setTimeout(() => {
            window.location.replace('/login')
          }, 100)
        }
        return Promise.reject(new Error(res.message || 'Error'))
      }
      return res
    }

    // 其他 FastAPI 响应，包装成统一格式
    return {
      code: 200,
      data: res,
      message: 'success'
    }
  },
  error => {
    console.error('响应错误:', error)

    if (error.response?.status === 401 && !isRedirecting) {
      isRedirecting = true
      console.log('检测到401错误，正在清除认证信息并跳转...')

      // 立即清除所有认证信息
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      localStorage.removeItem('refreshToken')

      // 确认清除成功
      console.log('Token清除后检查:', localStorage.getItem('token'))

      // 使用 replace 而不是 href，避免历史记录问题
      // 添加一个小延迟确保localStorage清除完成
      setTimeout(() => {
        window.location.replace('/login')
      }, 100)
    }

    return Promise.reject(error)
  }
)

export default request