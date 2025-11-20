import request from '@/utils/request'

// 班级管理 API
export const classesAPI = {
  // 获取班级列表
  getClasses(params) {
    return request({
      url: '/api/classes',
      method: 'get',
      params
    })
  },

  // 获取班级详情
  getClass(id) {
    return request({
      url: `/api/classes/${id}`,
      method: 'get'
    })
  },

  // 创建班级
  createClass(data) {
    return request({
      url: '/api/classes',
      method: 'post',
      data
    })
  },

  // 更新班级
  updateClass(id, data) {
    return request({
      url: `/api/classes/${id}`,
      method: 'patch',
      data
    })
  },

  // 删除班级
  deleteClass(id) {
    return request({
      url: `/api/classes/${id}`,
      method: 'delete'
    })
  },

  // 获取班级学生
  getClassStudents(id) {
    return request({
      url: `/api/classes/${id}/students`,
      method: 'get'
    })
  }
}