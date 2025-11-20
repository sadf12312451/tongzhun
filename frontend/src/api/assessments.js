/**
 * 评估管理 API
 * 对接后端评估功能
 */

import request from '@/utils/request'

export const assessmentsAPI = {
  /**
   * 获取评估列表
   * @param {Object} params - 查询参数
   */
  getAssessments(params = {}) {
    return request({
      url: '/api/assessments',
      method: 'get',
      params
    })
  },

  /**
   * 获取评估详情
   * @param {number} id - 评估ID
   */
  getAssessmentDetail(id) {
    return request({
      url: `/api/assessments/${id}`,
      method: 'get'
    })
  },

  /**
   * 创建评估
   * @param {Object} data - 评估数据
   */
  createAssessment(data) {
    return request({
      url: '/api/assessments',
      method: 'post',
      data
    })
  },

  /**
   * 批量获取最新评估
   * @param {Array<number>} childIds - 儿童ID数组
   */
  getLatestAssessmentsBatch(childIds) {
    return request({
      url: '/api/assessments/batch/latest',
      method: 'post',
      data: childIds
    })
  },

  /**
   * 更新评估
   * @param {number} id - 评估ID
   * @param {Object} data - 更新数据
   */
  updateAssessment(id, data) {
    return request({
      url: `/api/assessments/${id}`,
      method: 'put',
      data
    })
  },

  /**
   * 删除评估
   * @param {number} id - 评估ID
   */
  deleteAssessment(id) {
    return request({
      url: `/api/assessments/${id}`,
      method: 'delete'
    })
  }
}

export default assessmentsAPI