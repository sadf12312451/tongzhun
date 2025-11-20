/**
 * 改进版PDF导出工具
 * 支持中文和图片导出
 */

import jsPDF from 'jspdf'
import html2canvas from 'html2canvas'
import autoTable from 'jspdf-autotable'

// 添加自定义字体（Base64编码的字体文件）
const addChineseFont = (pdf) => {
  // 使用默认字体，后续可以添加自定义中文字体
  pdf.setFont('helvetica')
}

/**
 * 创建观察记录的HTML内容
 * @param {Object} record 记录数据
 * @returns {String} HTML字符串
 */
const createRecordHTML = (record) => {
  return `
    <div style="font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif; padding: 20px; max-width: 800px; margin: 0 auto;">
      <h1 style="text-align: center; color: #2c3e50; margin-bottom: 30px; font-size: 24px;">观察记录</h1>

      <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
        <h3 style="color: #34495e; margin-bottom: 10px; font-size: 18px;">${record.title || '观察记录'}</h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; color: #555; font-size: 14px;">
          <div><strong>学生姓名：</strong>${record.childName || '未知'}</div>
          <div><strong>记录时间：</strong>${record.date} ${record.time || ''}</div>
          <div><strong>记录类型：</strong>${record.category || '日常观察'}</div>
          <div><strong>记录人：</strong>${record.observerName || '未知'}</div>
        </div>
      </div>

      <div style="margin-bottom: 20px;">
        <h4 style="color: #2c3e50; margin-bottom: 10px; font-size: 16px;">观察内容</h4>
        <div style="background: white; padding: 15px; border-left: 3px solid #3498db; line-height: 1.8; font-size: 14px;">
          ${record.content || '无内容'}
        </div>
      </div>

      ${record.tags && record.tags.length > 0 ? `
        <div style="margin-bottom: 20px;">
          <h4 style="color: #2c3e50; margin-bottom: 10px; font-size: 16px;">标签</h4>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            ${record.tags.map(tag => `
              <span style="background: #3498db; color: white; padding: 4px 12px; border-radius: 15px; font-size: 12px;">
                #${tag}
              </span>
            `).join('')}
          </div>
        </div>
      ` : ''}

      ${record.aiAnalysis ? `
        <div style="margin-bottom: 20px;">
          <h4 style="color: #2c3e50; margin-bottom: 10px; font-size: 16px;">AI智能分析</h4>
          <div style="background: #e8f4fd; padding: 15px; border-radius: 8px; border-left: 4px solid #3498db; font-size: 14px; line-height: 1.6;">
            ${record.aiAnalysis}
          </div>
        </div>
      ` : ''}

      <div style="text-align: center; margin-top: 40px; padding-top: 20px; border-top: 1px solid #ecf0f1; color: #95a5a6; font-size: 12px;">
        <p>生成时间：${new Date().toLocaleString('zh-CN')}</p>
        <p>© 2024 智慧幼教AI评估系统</p>
      </div>
    </div>
  `
}

/**
 * 使用HTML转Canvas方式导出PDF（更好的中文支持）
 * @param {Object} record 观察记录数据
 */
export async function exportRecordToPDF(record) {
  try {
    // 创建临时容器
    const container = document.createElement('div')
    container.style.position = 'absolute'
    container.style.left = '-9999px'
    container.style.top = '-9999px'
    container.style.width = '800px'
    container.innerHTML = createRecordHTML(record)
    document.body.appendChild(container)

    // 转换为canvas
    const canvas = await html2canvas(container, {
      scale: 2,
      useCORS: true,
      backgroundColor: '#ffffff',
      logging: false,
      windowWidth: 800,
      windowHeight: container.scrollHeight
    })

    // 移除临时容器
    document.body.removeChild(container)

    // 创建PDF
    const pdf = new jsPDF({
      orientation: 'portrait',
      unit: 'mm',
      format: 'a4'
    })

    // 计算尺寸
    const imgWidth = 190 // PDF内容宽度（留边距）
    const imgHeight = (canvas.height * imgWidth) / canvas.width
    const pageHeight = 277 // A4纸内容高度（留边距）
    const margin = 10

    // 转换为图片
    const imgData = canvas.toDataURL('image/jpeg', 0.95)

    // 添加到PDF
    let position = margin
    let leftHeight = imgHeight

    // 分页处理
    if (leftHeight < pageHeight) {
      // 单页
      pdf.addImage(imgData, 'JPEG', margin, position, imgWidth, imgHeight)
    } else {
      // 多页
      while (leftHeight > 0) {
        pdf.addImage(imgData, 'JPEG', margin, position, imgWidth, imgHeight)
        leftHeight -= pageHeight
        position -= pageHeight

        if (leftHeight > 0) {
          pdf.addPage()
          position = margin
        }
      }
    }

    // 生成文件名
    const fileName = `观察记录_${record.childName}_${record.date}.pdf`

    // 保存PDF
    pdf.save(fileName)

    return true
  } catch (error) {
    console.error('导出PDF失败:', error)
    throw error
  }
}

/**
 * 批量导出观察记录为PDF（改进版）
 * @param {Array} records 观察记录列表
 * @param {Object} options 导出选项
 */
export async function exportRecordsToPDF(records, options = {}) {
  try {
    const {
      title = '观察记录汇总',
      dateRange = '',
      childName = ''
    } = options

    // 创建HTML内容
    const html = `
      <div style="font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif; padding: 20px; max-width: 800px; margin: 0 auto;">
        <h1 style="text-align: center; color: #2c3e50; margin-bottom: 20px; font-size: 28px;">${title}</h1>

        <div style="text-align: center; color: #7f8c8d; margin-bottom: 40px; font-size: 14px;">
          ${childName ? `<p>学生：${childName}</p>` : ''}
          ${dateRange ? `<p>时间范围：${dateRange}</p>` : ''}
          <p>记录数量：${records.length} 条</p>
          <p>生成时间：${new Date().toLocaleDateString('zh-CN')}</p>
        </div>

        ${records.map((record, index) => `
          <div style="background: #f9f9f9; padding: 20px; margin-bottom: 30px; border-radius: 8px; page-break-inside: avoid;">
            <h3 style="color: #2c3e50; margin-bottom: 15px; font-size: 18px;">
              记录 ${index + 1}：${record.title || '观察记录'}
            </h3>

            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 15px; color: #555; font-size: 13px;">
              <div><strong>学生姓名：</strong>${record.childName || '未知'}</div>
              <div><strong>记录时间：</strong>${record.date} ${record.time || ''}</div>
              <div><strong>记录类型：</strong>${record.category || '日常观察'}</div>
              <div><strong>记录人：</strong>${record.observerName || '未知'}</div>
            </div>

            <div style="background: white; padding: 15px; border-left: 3px solid #3498db; margin-bottom: 15px; font-size: 14px; line-height: 1.8;">
              ${record.content || '无内容'}
            </div>

            ${record.tags && record.tags.length > 0 ? `
              <div style="margin-bottom: 10px;">
                <strong style="color: #34495e; font-size: 13px;">标签：</strong>
                ${record.tags.map(tag => `
                  <span style="background: #3498db; color: white; padding: 2px 8px; border-radius: 10px; font-size: 11px; margin-left: 5px;">
                    #${tag}
                  </span>
                `).join('')}
              </div>
            ` : ''}

            ${record.aiAnalysis ? `
              <div style="background: #e8f4fd; padding: 12px; border-radius: 6px; margin-top: 10px; font-size: 13px;">
                <strong style="color: #2980b9;">AI分析：</strong>
                ${record.aiAnalysis}
              </div>
            ` : ''}
          </div>
        `).join('')}

        <div style="text-align: center; margin-top: 50px; padding-top: 20px; border-top: 1px solid #ecf0f1; color: #95a5a6; font-size: 12px;">
          <p>© 2024 智慧幼教AI评估系统</p>
        </div>
      </div>
    `

    // 创建临时容器
    const container = document.createElement('div')
    container.style.position = 'absolute'
    container.style.left = '-9999px'
    container.style.top = '-9999px'
    container.style.width = '800px'
    container.innerHTML = html
    document.body.appendChild(container)

    // 转换为canvas
    const canvas = await html2canvas(container, {
      scale: 2,
      useCORS: true,
      backgroundColor: '#ffffff',
      logging: false,
      windowWidth: 800,
      windowHeight: container.scrollHeight
    })

    // 移除临时容器
    document.body.removeChild(container)

    // 创建PDF
    const pdf = new jsPDF({
      orientation: 'portrait',
      unit: 'mm',
      format: 'a4'
    })

    // 计算尺寸
    const imgWidth = 190
    const imgHeight = (canvas.height * imgWidth) / canvas.width
    const pageHeight = 277
    const margin = 10

    // 转换为图片
    const imgData = canvas.toDataURL('image/jpeg', 0.95)

    // 添加到PDF（分页处理）
    let position = margin
    let leftHeight = imgHeight

    if (leftHeight < pageHeight) {
      pdf.addImage(imgData, 'JPEG', margin, position, imgWidth, imgHeight)
    } else {
      while (leftHeight > 0) {
        pdf.addImage(imgData, 'JPEG', margin, position, imgWidth, imgHeight)
        leftHeight -= pageHeight
        position -= pageHeight

        if (leftHeight > 0) {
          pdf.addPage()
          position = margin
        }
      }
    }

    // 添加页码
    const pageCount = pdf.internal.getNumberOfPages()
    for (let i = 1; i <= pageCount; i++) {
      pdf.setPage(i)
      pdf.setFontSize(10)
      pdf.setTextColor(150)
      pdf.text(
        `第 ${i} / ${pageCount} 页`,
        105,
        290,
        { align: 'center' }
      )
    }

    // 生成文件名
    const fileName = `观察记录汇总_${childName || '全部'}_${new Date().toISOString().split('T')[0]}.pdf`

    // 保存PDF
    pdf.save(fileName)

    return true
  } catch (error) {
    console.error('批量导出PDF失败:', error)
    throw error
  }
}

/**
 * 导出为表格形式的PDF
 * @param {Array} records 记录列表
 * @param {Object} options 导出选项
 */
export async function exportRecordsAsTable(records, options = {}) {
  const pdf = new jsPDF({
    orientation: 'landscape',
    unit: 'mm',
    format: 'a4'
  })

  // 添加标题
  pdf.setFontSize(20)
  pdf.text('观察记录汇总表', 148, 20, { align: 'center' })

  // 准备表格数据
  const tableData = records.map((record, index) => [
    index + 1,
    record.childName || '未知',
    record.date,
    record.category || '日常观察',
    (record.content || '').substring(0, 50) + '...',
    (record.tags || []).join(', ')
  ])

  // 使用autoTable插件生成表格
  autoTable(pdf, {
    head: [['序号', '学生姓名', '记录日期', '记录类型', '观察内容摘要', '标签']],
    body: tableData,
    startY: 30,
    theme: 'striped',
    headStyles: {
      fillColor: [52, 73, 94],
      textColor: 255,
      fontSize: 11
    },
    bodyStyles: {
      fontSize: 10
    },
    columnStyles: {
      0: { cellWidth: 15 },
      1: { cellWidth: 30 },
      2: { cellWidth: 30 },
      3: { cellWidth: 30 },
      4: { cellWidth: 100 },
      5: { cellWidth: 40 }
    },
    margin: { top: 30 },
    didDrawPage: (data) => {
      // 添加页脚
      pdf.setFontSize(10)
      pdf.text(
        `第 ${data.pageNumber} 页`,
        148,
        200,
        { align: 'center' }
      )
    }
  })

  // 生成文件名
  const fileName = `观察记录表格_${new Date().toISOString().split('T')[0]}.pdf`

  // 保存PDF
  pdf.save(fileName)
}

export default {
  exportRecordToPDF,
  exportRecordsToPDF,
  exportRecordsAsTable
}