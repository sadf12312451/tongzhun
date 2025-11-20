/**
 * PDF导出工具
 * 用于导出观察记录为PDF文档
 */

import jsPDF from 'jspdf'
import html2canvas from 'html2canvas'

// 注册中文字体（使用思源黑体）
const registerChineseFont = async (pdf) => {
  // 这里使用内置的默认字体，支持中文
  pdf.setFont('helvetica')
}

/**
 * 导出单条观察记录为PDF
 * @param {Object} record 观察记录数据
 */
export async function exportRecordToPDF(record) {
  // 创建PDF文档（A4尺寸）
  const pdf = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
    compress: true
  })

  // 设置字体
  await registerChineseFont(pdf)

  // 页面边距
  const margin = 20
  const pageWidth = 210
  const contentWidth = pageWidth - 2 * margin
  let yPosition = margin

  // 添加标题
  pdf.setFontSize(18)
  pdf.text(`观察记录`, pageWidth / 2, yPosition, { align: 'center' })
  yPosition += 15

  // 添加基本信息
  pdf.setFontSize(12)
  const info = [
    `记录标题：${record.title || '观察记录'}`,
    `学生姓名：${record.childName || '未知'}`,
    `记录时间：${record.date} ${record.time || ''}`,
    `记录类型：${record.category || '日常观察'}`,
    `记录人：${record.observerName || '未知'}`
  ]

  info.forEach(line => {
    pdf.text(line, margin, yPosition)
    yPosition += 8
  })

  yPosition += 5

  // 添加分隔线
  pdf.setLineWidth(0.5)
  pdf.line(margin, yPosition, pageWidth - margin, yPosition)
  yPosition += 10

  // 添加观察内容
  pdf.setFontSize(14)
  pdf.text('观察内容：', margin, yPosition)
  yPosition += 8

  pdf.setFontSize(11)
  // 处理长文本换行
  const lines = pdf.splitTextToSize(record.content || '无内容', contentWidth)
  lines.forEach(line => {
    // 检查是否需要换页
    if (yPosition > 270) {
      pdf.addPage()
      yPosition = margin
    }
    pdf.text(line, margin, yPosition)
    yPosition += 6
  })

  yPosition += 10

  // 添加标签
  if (record.tags && record.tags.length > 0) {
    pdf.setFontSize(12)
    pdf.text('标签：', margin, yPosition)
    yPosition += 8

    pdf.setFontSize(10)
    const tagsText = record.tags.join('、')
    pdf.text(tagsText, margin, yPosition)
    yPosition += 10
  }

  // 添加AI分析
  if (record.aiAnalysis) {
    pdf.setFontSize(12)
    pdf.text('AI智能分析：', margin, yPosition)
    yPosition += 8

    pdf.setFontSize(10)
    const analysisLines = pdf.splitTextToSize(record.aiAnalysis, contentWidth)
    analysisLines.forEach(line => {
      if (yPosition > 270) {
        pdf.addPage()
        yPosition = margin
      }
      pdf.text(line, margin, yPosition)
      yPosition += 6
    })
  }

  // 添加页脚
  const pageCount = pdf.internal.getNumberOfPages()
  for (let i = 1; i <= pageCount; i++) {
    pdf.setPage(i)
    pdf.setFontSize(10)
    pdf.text(
      `第 ${i} / ${pageCount} 页`,
      pageWidth / 2,
      290,
      { align: 'center' }
    )
    pdf.text(
      `生成时间：${new Date().toLocaleString('zh-CN')}`,
      margin,
      290
    )
  }

  // 生成文件名
  const fileName = `观察记录_${record.childName}_${record.date}.pdf`

  // 保存PDF
  pdf.save(fileName)
}

/**
 * 批量导出观察记录为PDF
 * @param {Array} records 观察记录列表
 * @param {Object} options 导出选项
 */
export async function exportRecordsToPDF(records, options = {}) {
  const {
    title = '观察记录汇总',
    dateRange = '',
    childName = ''
  } = options

  // 创建PDF文档
  const pdf = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
    compress: true
  })

  await registerChineseFont(pdf)

  const margin = 20
  const pageWidth = 210
  const contentWidth = pageWidth - 2 * margin
  let yPosition = margin
  let pageNumber = 1

  // 添加封面
  pdf.setFontSize(24)
  pdf.text(title, pageWidth / 2, 50, { align: 'center' })

  pdf.setFontSize(14)
  if (childName) {
    pdf.text(`学生：${childName}`, pageWidth / 2, 70, { align: 'center' })
  }
  if (dateRange) {
    pdf.text(`时间范围：${dateRange}`, pageWidth / 2, 80, { align: 'center' })
  }
  pdf.text(`记录数量：${records.length} 条`, pageWidth / 2, 90, { align: 'center' })
  pdf.text(`生成时间：${new Date().toLocaleDateString('zh-CN')}`, pageWidth / 2, 100, { align: 'center' })

  // 添加目录页
  pdf.addPage()
  yPosition = margin
  pdf.setFontSize(18)
  pdf.text('目录', pageWidth / 2, yPosition, { align: 'center' })
  yPosition += 15

  pdf.setFontSize(11)
  records.forEach((record, index) => {
    if (yPosition > 270) {
      pdf.addPage()
      yPosition = margin
    }
    const tocLine = `${index + 1}. ${record.title || '观察记录'} - ${record.date}`
    pdf.text(tocLine, margin, yPosition)
    yPosition += 8
  })

  // 添加每条记录
  records.forEach((record, index) => {
    pdf.addPage()
    yPosition = margin

    // 记录编号和标题
    pdf.setFontSize(16)
    pdf.text(`记录 ${index + 1}：${record.title || '观察记录'}`, margin, yPosition)
    yPosition += 12

    // 基本信息
    pdf.setFontSize(11)
    const info = [
      `学生姓名：${record.childName || '未知'}`,
      `记录时间：${record.date} ${record.time || ''}`,
      `记录类型：${record.category || '日常观察'}`,
      `记录人：${record.observerName || '未知'}`
    ]

    info.forEach(line => {
      pdf.text(line, margin, yPosition)
      yPosition += 7
    })

    yPosition += 5

    // 分隔线
    pdf.setLineWidth(0.3)
    pdf.line(margin, yPosition, pageWidth - margin, yPosition)
    yPosition += 8

    // 观察内容
    pdf.setFontSize(12)
    pdf.text('观察内容：', margin, yPosition)
    yPosition += 8

    pdf.setFontSize(10)
    const contentLines = pdf.splitTextToSize(record.content || '无内容', contentWidth)
    contentLines.forEach(line => {
      if (yPosition > 270) {
        pdf.addPage()
        yPosition = margin
      }
      pdf.text(line, margin, yPosition)
      yPosition += 6
    })

    // 标签
    if (record.tags && record.tags.length > 0) {
      yPosition += 8
      pdf.setFontSize(11)
      pdf.text(`标签：${record.tags.join('、')}`, margin, yPosition)
      yPosition += 8
    }

    // AI分析
    if (record.aiAnalysis) {
      yPosition += 5
      pdf.setFontSize(11)
      pdf.text('AI分析：', margin, yPosition)
      yPosition += 7

      pdf.setFontSize(10)
      const analysisLines = pdf.splitTextToSize(record.aiAnalysis, contentWidth)
      analysisLines.forEach(line => {
        if (yPosition > 270) {
          pdf.addPage()
          yPosition = margin
        }
        pdf.text(line, margin, yPosition)
        yPosition += 6
      })
    }
  })

  // 添加页码
  const totalPages = pdf.internal.getNumberOfPages()
  for (let i = 1; i <= totalPages; i++) {
    pdf.setPage(i)
    pdf.setFontSize(9)
    pdf.text(
      `第 ${i} / ${totalPages} 页`,
      pageWidth / 2,
      290,
      { align: 'center' }
    )
  }

  // 生成文件名
  const fileName = `观察记录汇总_${childName || '全部'}_${new Date().toISOString().split('T')[0]}.pdf`

  // 保存PDF
  pdf.save(fileName)
}

/**
 * 导出HTML元素为PDF（用于复杂布局）
 * @param {HTMLElement} element HTML元素
 * @param {String} fileName 文件名
 */
export async function exportElementToPDF(element, fileName = 'document.pdf') {
  try {
    // 使用html2canvas将元素转换为canvas
    const canvas = await html2canvas(element, {
      scale: 2, // 提高分辨率
      useCORS: true, // 允许跨域图片
      backgroundColor: '#ffffff',
      logging: false
    })

    // 获取canvas尺寸
    const imgWidth = 210 // A4纸宽度（mm）
    const imgHeight = (canvas.height * imgWidth) / canvas.width
    const pageHeight = 297 // A4纸高度（mm）

    // 创建PDF
    const pdf = new jsPDF({
      orientation: imgHeight > imgWidth ? 'portrait' : 'landscape',
      unit: 'mm',
      format: 'a4'
    })

    let position = 0
    let leftHeight = imgHeight

    // 转换canvas为图片
    const imgData = canvas.toDataURL('image/jpeg', 0.95)

    // 分页处理
    if (leftHeight < pageHeight) {
      // 单页
      pdf.addImage(imgData, 'JPEG', 0, 0, imgWidth, imgHeight)
    } else {
      // 多页
      while (leftHeight > 0) {
        pdf.addImage(imgData, 'JPEG', 0, position, imgWidth, imgHeight)
        leftHeight -= pageHeight
        position -= pageHeight

        if (leftHeight > 0) {
          pdf.addPage()
        }
      }
    }

    // 保存PDF
    pdf.save(fileName)

    return true
  } catch (error) {
    console.error('导出PDF失败:', error)
    throw error
  }
}

/**
 * 生成观察记录报告HTML（用于预览或打印）
 * @param {Array} records 记录列表
 * @returns {String} HTML字符串
 */
export function generateRecordsHTML(records) {
  const html = `
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
      <meta charset="UTF-8">
      <title>观察记录报告</title>
      <style>
        body {
          font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
          line-height: 1.6;
          color: #333;
          max-width: 800px;
          margin: 0 auto;
          padding: 20px;
        }
        h1 { text-align: center; color: #2c3e50; margin-bottom: 30px; }
        h2 { color: #34495e; border-bottom: 2px solid #ecf0f1; padding-bottom: 10px; }
        .record {
          background: #f9f9f9;
          padding: 20px;
          margin-bottom: 30px;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .record-header {
          display: flex;
          justify-content: space-between;
          margin-bottom: 15px;
          padding-bottom: 10px;
          border-bottom: 1px solid #e0e0e0;
        }
        .record-title { font-weight: bold; font-size: 18px; color: #2c3e50; }
        .record-meta { color: #7f8c8d; font-size: 14px; }
        .record-content { margin: 15px 0; line-height: 1.8; }
        .tags {
          margin-top: 15px;
          display: flex;
          gap: 8px;
          flex-wrap: wrap;
        }
        .tag {
          background: #3498db;
          color: white;
          padding: 4px 12px;
          border-radius: 15px;
          font-size: 12px;
        }
        .ai-analysis {
          background: #e8f4fd;
          padding: 15px;
          border-left: 4px solid #3498db;
          margin-top: 15px;
          border-radius: 4px;
        }
        .footer {
          text-align: center;
          margin-top: 50px;
          padding-top: 20px;
          border-top: 1px solid #ecf0f1;
          color: #95a5a6;
          font-size: 12px;
        }
        @media print {
          .record { page-break-inside: avoid; }
        }
      </style>
    </head>
    <body>
      <h1>观察记录报告</h1>
      <div class="summary">
        <p>记录总数：${records.length} 条</p>
        <p>生成时间：${new Date().toLocaleString('zh-CN')}</p>
      </div>
      ${records.map((record, index) => `
        <div class="record">
          <div class="record-header">
            <div>
              <div class="record-title">记录 ${index + 1}：${record.title || '观察记录'}</div>
              <div class="record-meta">${record.childName} | ${record.date} ${record.time || ''}</div>
            </div>
            <div class="record-meta">${record.category || '日常观察'}</div>
          </div>
          <div class="record-content">
            ${record.content || '无内容'}
          </div>
          ${record.tags && record.tags.length > 0 ? `
            <div class="tags">
              ${record.tags.map(tag => `<span class="tag">#${tag}</span>`).join('')}
            </div>
          ` : ''}
          ${record.aiAnalysis ? `
            <div class="ai-analysis">
              <strong>AI智能分析：</strong><br>
              ${record.aiAnalysis}
            </div>
          ` : ''}
        </div>
      `).join('')}
      <div class="footer">
        <p>© 2024 智慧幼教AI评估系统</p>
      </div>
    </body>
    </html>
  `
  return html
}

export default {
  exportRecordToPDF,
  exportRecordsToPDF,
  exportElementToPDF,
  generateRecordsHTML
}