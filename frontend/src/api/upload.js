import api from './index'

// 文件上传相关 API
export const uploadApi = {
  // 上传 Excel 文件
  uploadExcel(file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/upload/excel', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  // 上传文本评价
  uploadText(data) {
    return api.post('/upload/text', data)
  },

  // 批量导入数据
  batchImport(file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/upload/batch', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
}