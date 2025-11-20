import request from '@/utils/request'

// 认证相关API

/**
 * 用户登录
 * @param {Object} data - 登录信息
 * @returns {Promise}
 */
export const login = (data) => {
  return request.post('/api/auth/login', data)
}

/**
 * 用户登出
 * @returns {Promise}
 */
export const logout = () => {
  return request.post('/api/auth/logout')
}

/**
 * 获取当前用户信息
 * @returns {Promise}
 */
export const getCurrentUser = () => {
  return request.get('/api/auth/current-user')
}

/**
 * 刷新token
 * @param {String} refreshToken
 * @returns {Promise}
 */
export const refreshToken = (refreshToken) => {
  return request.post('/api/auth/refresh', { refresh_token: refreshToken })
}

/**
 * 修改密码
 * @param {Object} data - { old_password, new_password }
 * @returns {Promise}
 */
export const changePassword = (data) => {
  return request.put('/api/auth/change-password', data)
}