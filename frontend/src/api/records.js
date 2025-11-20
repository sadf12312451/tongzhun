import request from '@/utils/request'

// 观察记录API
export const recordsAPI = {
  /**
   * 获取观察记录列表
   * @param {Object} params 查询参数
   * @returns {Promise}
   */
  getRecords(params = {}) {
    return request({
      url: '/api/records',
      method: 'get',
      params: {
        child_id: params.childId,
        record_type: params.recordType,
        start_date: params.startDate,
        end_date: params.endDate,
        is_public: params.isPublic,
        skip: params.skip || 0,
        limit: params.limit || 20
      }
    })
  },

  /**
   * 获取单个观察记录详情
   * @param {Number} recordId 记录ID
   * @returns {Promise}
   */
  getRecord(recordId) {
    return request({
      url: `/api/records/${recordId}`,
      method: 'get'
    })
  },

  /**
   * 创建观察记录
   * @param {FormData} formData 包含记录数据和文件的表单
   * @returns {Promise}
   */
  createRecord(formData) {
    return request({
      url: '/api/records',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 更新观察记录
   * @param {Number} recordId 记录ID
   * @param {Object} recordData 更新数据
   * @returns {Promise}
   */
  updateRecord(recordId, recordData) {
    return request({
      url: `/api/records/${recordId}`,
      method: 'put',
      data: recordData
    })
  },

  /**
   * 删除观察记录
   * @param {Number} recordId 记录ID
   * @returns {Promise}
   */
  deleteRecord(recordId) {
    return request({
      url: `/api/records/${recordId}`,
      method: 'delete'
    })
  },

  /**
   * 上传媒体文件
   * @param {File} file 文件对象
   * @returns {Promise}
   */
  uploadMedia(file) {
    const formData = new FormData()
    formData.append('file', file)

    return request({
      url: '/api/records/upload',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 点赞/取消点赞
   * @param {Number} recordId 记录ID
   * @returns {Promise}
   */
  toggleLike(recordId) {
    return request({
      url: `/api/records/${recordId}/like`,
      method: 'post'
    })
  },

  /**
   * 获取统计数据
   * @param {Object} params 查询参数
   * @returns {Promise}
   */
  getStatistics(params = {}) {
    return request({
      url: '/api/records/statistics/overview',
      method: 'get',
      params: {
        child_id: params.childId
      }
    })
  }
}

export default recordsAPI