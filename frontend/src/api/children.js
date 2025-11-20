import request from '@/utils/request'

// 幼儿管理相关 API
export const childrenAPI = {
  /**
   * 获取幼儿列表
   * @param {Object} params 查询参数
   * @returns {Promise}
   */
  getChildren(params = {}) {
    return request({
      url: '/api/children',
      method: 'get',
      params: {
        skip: params.skip || 0,
        limit: params.limit || 20,
        name: params.name,
        class_id: params.classId,
        gender: params.gender,
        health_status: params.healthStatus,
        development_status: params.developmentStatus,
        is_active: params.isActive !== undefined ? params.isActive : true
      }
    })
  },

  /**
   * 获取单个幼儿详情
   * @param {Number} childId 幼儿ID
   * @returns {Promise}
   */
  getChild(childId) {
    return request({
      url: `/api/children/${childId}`,
      method: 'get'
    })
  },

  /**
   * 创建幼儿档案
   * @param {Object} childData 幼儿数据
   * @returns {Promise}
   */
  createChild(childData) {
    return request({
      url: '/api/children',
      method: 'post',
      data: childData
    })
  },

  /**
   * 更新幼儿信息
   * @param {Number} childId 幼儿ID
   * @param {Object} childData 更新数据
   * @returns {Promise}
   */
  updateChild(childId, childData) {
    return request({
      url: `/api/children/${childId}`,
      method: 'put',
      data: childData
    })
  },

  /**
   * 删除幼儿档案
   * @param {Number} childId 幼儿ID
   * @param {Boolean} permanent 是否永久删除
   * @returns {Promise}
   */
  deleteChild(childId, permanent = false) {
    return request({
      url: `/api/children/${childId}`,
      method: 'delete',
      params: { permanent }
    })
  },

  /**
   * 获取统计概览
   * @returns {Promise}
   */
  getStats() {
    return request({
      url: '/api/children/stats/overview',
      method: 'get'
    })
  }
}

// 评估管理API - 用于获取幼儿的评估数据
export const assessmentAPI = {
  /**
   * 创建评估记录
   * @param {Object} assessmentData 评估数据
   * @returns {Promise}
   */
  createAssessment(assessmentData) {
    return request({
      url: '/api/assessments',
      method: 'post',
      data: assessmentData
    })
  },

  /**
   * 更新评估记录
   * @param {Number} assessmentId 评估ID
   * @param {Object} assessmentData 评估数据
   * @returns {Promise}
   */
  updateAssessment(assessmentId, assessmentData) {
    return request({
      url: `/api/assessments/${assessmentId}`,
      method: 'put',
      data: assessmentData
    })
  },

  /**
   * 获取幼儿的最新评估
   * @param {Number} childId 幼儿ID
   * @returns {Promise}
   */
  getLatestAssessment(childId) {
    return request({
      url: '/api/assessments',
      method: 'get',
      params: {
        child_id: childId,
        limit: 1,
        skip: 0
      }
    })
  },

  /**
   * 批量获取多个幼儿的最新评估
   * @param {Array<Number>} childIds 幼儿ID数组
   * @returns {Promise} 返回 {childId: assessment} 的映射
   */
  batchGetLatestAssessments(childIds) {
    return request({
      url: '/api/assessments/batch/latest',
      method: 'post',
      data: childIds
    })
  }
}

// 批量导入和班级管理API
export const batchAPI = {
  /**
   * 上传文件
   * @param {FormData} formData 文件表单数据
   * @returns {Promise}
   */
  uploadFile(formData) {
    return request({
      url: '/api/batch/upload',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * AI解析文件
   * @param {Object} data 包含file_path和file_type
   * @returns {Promise}
   */
  parseWithAI(data) {
    return request({
      url: '/api/batch/parse-with-ai',
      method: 'post',
      data
    })
  },

  /**
   * 批量导入幼儿
   * @param {Object} data 包含children数组和auto_create_class标志
   * @returns {Promise}
   */
  batchImportChildren(data) {
    return request({
      url: '/api/batch/import-children',
      method: 'post',
      data
    })
  },

  /**
   * 获取班级列表
   * @returns {Promise}
   */
  getClasses() {
    return request({
      url: '/api/batch/classes',
      method: 'get'
    })
  },

  /**
   * 创建班级
   * @param {Object} classData 班级数据
   * @returns {Promise}
   */
  createClass(classData) {
    return request({
      url: '/api/batch/create-class',
      method: 'post',
      data: classData
    })
  },

  /**
   * 删除班级
   * @param {Number} classId 班级ID
   * @param {Boolean} force 是否强制删除
   * @returns {Promise}
   */
  deleteClass(classId, force = false) {
    return request({
      url: `/api/batch/class/${classId}`,
      method: 'delete',
      params: { force }
    })
  },

  /**
   * 班级迁移
   * @param {Object} data 迁移数据
   * @returns {Promise}
   */
  migrateClass(data) {
    return request({
      url: '/api/batch/migrate-class',
      method: 'post',
      data
    })
  },

  /**
   * 获取班级学生列表
   * @param {String} className 班级名称
   * @returns {Promise}
   */
  getClassStudents(className) {
    return request({
      url: '/api/batch/class-students',
      method: 'get',
      params: { class_name: className }
    })
  }
}

// 兼容旧的导出名称
export const childrenApi = childrenAPI

// 导出所有API
export const uploadFile = batchAPI.uploadFile
export const parseWithAI = batchAPI.parseWithAI
export const batchImportChildren = batchAPI.batchImportChildren
export const getClasses = batchAPI.getClasses
export const createClass = batchAPI.createClass
export const deleteClassApi = batchAPI.deleteClass
export const migrateClass = batchAPI.migrateClass
export const getClassStudents = batchAPI.getClassStudents

export default {
  childrenAPI,
  assessmentAPI,
  batchAPI
}