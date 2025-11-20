import request from '@/utils/request'

// 知识图谱API
export const knowledgeGraphAPI = {
  /**
   * 获取知识图谱统计信息
   * @returns {Promise}
   */
  getStats() {
    return request({
      url: '/api/knowledge-graph/stats',
      method: 'get'
    })
  },

  /**
   * 获取知识图谱结构
   * @param {Number} limit 限制节点数量
   * @returns {Promise}
   */
  getStructure(limit = 100) {
    return request({
      url: '/api/knowledge-graph/structure',
      method: 'get',
      params: { limit }
    })
  },

  /**
   * 获取年龄分组数据
   * @returns {Promise}
   */
  getAgeGroups() {
    return request({
      url: '/api/knowledge-graph/age-groups',
      method: 'get'
    })
  },

  /**
   * 搜索知识图谱
   * @param {String} query 搜索关键词
   * @param {String} typeFilter 类型过滤
   * @returns {Promise}
   */
  search(query, typeFilter = null) {
    return request({
      url: '/api/knowledge-graph/search',
      method: 'get',
      params: {
        query,
        type_filter: typeFilter
      }
    })
  },

  /**
   * 获取AI分析洞察
   * @returns {Promise}
   */
  getInsights() {
    return request({
      url: '/api/knowledge-graph/insights',
      method: 'get'
    })
  },

  /**
   * 获取层级结构数据（旭日图）
   * @returns {Promise}
   */
  getHierarchy() {
    return request({
      url: '/api/knowledge-graph/hierarchy',
      method: 'get'
    })
  },

  /**
   * 获取3D网络数据
   * @param {Number} limit 节点数量限制
   * @returns {Promise}
   */
  getNetwork3D(limit = 150) {
    return request({
      url: '/api/knowledge-graph/network-3d',
      method: 'get',
      params: { limit }
    })
  },

  /**
   * 获取评估项详情
   * @param {String} itemId 评估项ID
   * @returns {Promise}
   */
  getItemDetail(itemId) {
    return request({
      url: `/api/knowledge-graph/item-detail/${itemId}`,
      method: 'get'
    })
  }
}

export default knowledgeGraphAPI