<template>
  <div class="reports-container">
    <!-- AI报告生成卡片 -->
    <div class="ai-report-card">
      <div class="ai-card-bg"></div>
      <div class="ai-card-content">
        <div class="ai-header">
          <div class="ai-icon">
            <Brain class="w-6 h-6 sm:w-8 sm:h-8 text-white" />
          </div>
          <div class="ai-info">
            <h2 class="ai-title">AI 智能报告生成</h2>
            <p class="ai-desc">基于国家标准，RAG系统智能分析</p>
          </div>
        </div>
        <div class="ai-stats">
          <div class="ai-stat">
            <span class="ai-stat-value">97.4%</span>
            <span class="ai-stat-label">准确率</span>
          </div>
          <div class="ai-stat">
            <span class="ai-stat-value">218</span>
            <span class="ai-stat-label">真实数据</span>
          </div>
          <div class="ai-stat">
            <span class="ai-stat-value">2分钟</span>
            <span class="ai-stat-label">生成速度</span>
          </div>
        </div>
        <button @click="openStudentSelector" class="ai-generate-btn">
          <Sparkles class="w-4 h-4 sm:w-5 sm:h-5" />
          一键生成智能报告
        </button>
      </div>
    </div>

    <!-- 学生选择弹窗 -->
    <div v-if="showStudentSelector" class="student-selector-modal">
      <div class="modal-backdrop" @click="closeStudentSelector"></div>
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">选择学生生成报告</h3>
          <button @click="closeStudentSelector" class="close-btn">
            <X class="w-5 h-5" />
          </button>
        </div>

        <!-- 选择模式切换 -->
        <div class="mode-selector">
          <button
            @click="selectionMode = 'single'"
            :class="['mode-btn', { active: selectionMode === 'single' }]"
          >
            <User class="w-4 h-4" />
            单选模式
          </button>
          <button
            @click="selectionMode = 'multiple'"
            :class="['mode-btn', { active: selectionMode === 'multiple' }]"
          >
            <Users class="w-4 h-4" />
            多选模式
          </button>
        </div>

        <!-- 搜索栏 -->
        <div class="search-section">
          <div class="search-bar">
            <Search class="w-5 h-5 text-gray-400" />
            <input
              v-model="studentSearchQuery"
              type="text"
              placeholder="搜索学生姓名..."
              class="search-input"
            />
          </div>
        </div>

        <!-- 班级筛选 -->
        <div class="class-tabs">
          <button
            v-for="cls in availableClasses"
            :key="cls"
            @click="selectedClassFilter = cls"
            :class="['class-tab', { active: selectedClassFilter === cls }]"
          >
            {{ cls }}
          </button>
        </div>

        <!-- 学生列表 -->
        <div class="students-grid">
          <div
            v-for="student in filteredStudentsForSelection"
            :key="student.id"
            @click="toggleStudentSelection(student)"
            :class="['student-card', {
              selected: isStudentSelected(student.id),
              'single-mode': selectionMode === 'single'
            }]"
          >
            <!-- 多选模式显示复选框 -->
            <div v-if="selectionMode === 'multiple'" class="checkbox-wrapper">
              <Check v-if="isStudentSelected(student.id)" class="w-4 h-4 text-white" />
            </div>

            <div class="student-avatar" :style="{ backgroundColor: getAvatarColor(student.id) }">
              {{ student.name.charAt(0) }}
            </div>
            <p class="student-name">{{ student.name }}</p>
            <p class="student-info">{{ student.age_month }}个月 · {{ student.className || '未分班' }}</p>

            <!-- 显示最新评估信息 -->
            <p v-if="student.latestAssessment" class="assessment-info">
              评估ID: {{ student.latestAssessment.id }}
            </p>
            <p v-else class="assessment-info no-assessment">
              暂无评估
            </p>
          </div>
        </div>

        <!-- 已选择的学生列表（多选模式） -->
        <div v-if="selectionMode === 'multiple' && selectedStudents.length > 0" class="selected-list">
          <p class="selected-count">已选择 {{ selectedStudents.length }} 名学生</p>
          <div class="selected-chips">
            <div
              v-for="student in selectedStudents"
              :key="student.id"
              class="selected-chip"
            >
              <span>{{ student.name }}</span>
              <button @click="removeFromSelection(student)" class="remove-chip-btn">
                <X class="w-3 h-3" />
              </button>
            </div>
          </div>
        </div>

        <!-- 底部操作按钮 -->
        <div class="modal-footer">
          <button @click="closeStudentSelector" class="cancel-btn">
            取消
          </button>
          <button
            @click="confirmStudentSelection"
            :disabled="selectedStudents.length === 0"
            class="confirm-btn"
          >
            {{ selectionMode === 'single' ? '生成报告' : `批量生成 (${selectedStudents.length})` }}
          </button>
        </div>
      </div>
    </div>

    <!-- 快速筛选 -->
    <div class="filter-section">
      <div class="filter-tabs">
        <button
          v-for="tab in reportTabs"
          :key="tab.key"
          @click="activeTab = tab.key"
          :class="['filter-tab', { active: activeTab === tab.key }]"
        >
          <span>{{ tab.label }}</span>
          <span v-if="tab.count" class="tab-count">{{ tab.count }}</span>
        </button>
      </div>

      <div class="filter-actions">
        <!-- 学生筛选按钮 -->
        <div class="student-filter-wrapper">
          <button @click="showStudentFilter = !showStudentFilter" class="filter-btn">
            <User class="w-4 h-4" />
            <span class="hidden sm:inline">{{ selectedStudentForFilter ? selectedStudentForFilter.name : '全部学生' }}</span>
            <ChevronDown class="w-3 h-3 ml-1" />
          </button>

          <!-- 学生筛选下拉列表 -->
          <div v-if="showStudentFilter" class="student-filter-dropdown">
            <div class="dropdown-header">
              <input
                v-model="studentFilterSearch"
                type="text"
                placeholder="搜索学生..."
                class="dropdown-search"
                @click.stop
              />
            </div>
            <div class="dropdown-list">
              <button
                @click="selectStudentForFilter(null)"
                :class="['dropdown-item', { active: !selectedStudentForFilter }]"
              >
                全部学生
              </button>
              <button
                v-for="student in filteredStudentsForFilter"
                :key="student.id"
                @click="selectStudentForFilter(student)"
                :class="['dropdown-item', { active: selectedStudentForFilter?.id === student.id }]"
              >
                <span class="student-mini-avatar" :style="{ backgroundColor: getAvatarColor(student.id) }">
                  {{ student.name.charAt(0) }}
                </span>
                {{ student.name }}
                <span class="student-mini-info">{{ student.className || '未分班' }}</span>
              </button>
            </div>
          </div>
        </div>

        <button @click="showDatePicker = true" class="filter-btn">
          <Calendar class="w-4 h-4" />
          <span class="hidden sm:inline">{{ dateRange }}</span>
        </button>
        <button @click="handleBatchExport" class="filter-btn primary">
          <Download class="w-4 h-4" />
          <span class="hidden sm:inline">批量</span>导出
        </button>
      </div>
    </div>

    <!-- 报告列表 -->
    <div class="reports-grid">
      <div
        v-for="report in filteredReports"
        :key="report.id"
        class="report-card"
      >
        <!-- 报告状态标签 -->
        <div class="report-status" :class="`status-${report.status}`">
          {{ getStatusLabel(report.status) }}
          <span v-if="report.isProcessing" class="processing-spinner">⏳</span>
        </div>

        <!-- 报告头部 -->
        <div class="report-header">
          <div class="report-avatar">
            {{ report.childName.slice(0, 1) }}
          </div>
          <div class="report-info">
            <h3 class="report-title">{{ report.childName }} - {{ report.type }}</h3>
            <div class="report-meta">
              <span class="meta-item">
                <Clock class="w-3 h-3" />
                {{ report.date }}
              </span>
              <span class="meta-item">
                <User class="w-3 h-3" />
                {{ report.evaluator }}
              </span>
            </div>
          </div>
        </div>

        <!-- 报告内容预览 -->
        <div class="report-preview">
          <div class="preview-grid">
            <div class="preview-item" v-for="domain in report.domains.slice(0, 3)" :key="domain.name">
              <span class="domain-name">{{ domain.name }}</span>
              <div class="domain-score">
                <div class="score-bar">
                  <div class="score-fill" :style="{width: domain.score + '%'}"></div>
                </div>
                <span class="score-text">{{ domain.score }}%</span>
              </div>
            </div>
          </div>

          <!-- AI洞察 -->
          <div class="ai-insights" v-if="report.aiInsights">
            <div class="insight-tag">
              <Zap class="w-3 h-3" />
              AI洞察
            </div>
            <p class="insight-text">{{ report.aiInsights }}</p>
          </div>
        </div>

        <!-- 报告操作 -->
        <div class="report-actions">
          <button @click="viewReport(report)" class="report-btn view">
            <Eye class="w-4 h-4" />
            <span class="btn-text">查看</span>
          </button>
          <button @click="downloadReport(report)" class="report-btn download">
            <FileDown class="w-4 h-4" />
            <span class="btn-text">下载</span>
          </button>
          <button @click="shareReport(report)" class="report-btn share">
            <Share2 class="w-4 h-4" />
            <span class="btn-text hidden sm:inline">分享</span>
          </button>
          <button @click="deleteReport(report)" class="report-btn delete">
            <Trash2 class="w-4 h-4" />
            <span class="btn-text hidden sm:inline">删除</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="filteredReports.length === 0" class="empty-state">
      <FileText class="w-12 h-12 sm:w-16 sm:h-16 text-gray-300 mx-auto mb-4" />
      <p class="text-gray-500 text-sm sm:text-base">暂无报告</p>
      <button @click="generateAIReport" class="mt-4 btn-primary">
        创建第一份报告
      </button>
    </div>

    <!-- 批量导出弹窗 -->
    <BatchExportModal
      v-if="showBatchExport"
      :visible="showBatchExport"
      :reports="selectedReportsForExport"
      @close="showBatchExport = false"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  FileText, Brain, Sparkles, Calendar, Download, Clock,
  User, Eye, FileDown, Share2, Zap, X, Users, Search, Check,
  ChevronDown, Trash2
} from 'lucide-vue-next'
import { reportsAPI } from '@/api/reports'
import { adaptReportsFromBackend, downloadFile, getMimeType } from '@/utils/reportAdapter'
import { childrenAPI } from '@/api/children'
import { assessmentsAPI } from '@/api/assessments'
import BatchExportModal from './BatchExportModal.vue'

// Props
const props = defineProps({
  userRole: {
    type: String,
    default: 'teacher'
  },
  isMobile: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['switchView'])

// 状态
const activeTab = ref('all')
const dateRange = ref('最近30天')
const showDatePicker = ref(false)
const loading = ref(false)
const reports = ref([])
const generating = ref(false)

// 批量导出相关
const showBatchExport = ref(false)
const selectedReportsForExport = ref([])

// 学生选择相关状态
const showStudentSelector = ref(false)
const selectionMode = ref('single')  // 'single' 或 'multiple'
const selectedStudents = ref([])
const allStudents = ref([])
const studentSearchQuery = ref('')
const selectedClassFilter = ref('全部')
const loadingStudents = ref(false)

// 学生筛选相关状态（用于筛选报告）
const showStudentFilter = ref(false)
const selectedStudentForFilter = ref(null)
const studentFilterSearch = ref('')

// 报告标签页
const reportTabs = computed(() => {
  const allCount = reports.value.length
  const aiCount = reports.value.filter(r => r.evaluator === 'AI系统').length

  return [
    { key: 'all', label: '全部', count: allCount },
    { key: 'ai', label: 'AI', count: aiCount },
    { key: 'comprehensive', label: '综合', count: reports.value.filter(r => r.type.includes('综合')).length },
    { key: 'development', label: '发展', count: reports.value.filter(r => r.type.includes('发展')).length }
  ]
})

// 计算属性
const filteredReports = computed(() => {
  let filtered = reports.value

  // 家长只能看自己孩子的报告（需要后端支持parent_id）
  // if (props.userRole === 'parent') {
  //   filtered = filtered.filter(report => report.childName === '小明')
  // }

  // 按学生筛选
  if (selectedStudentForFilter.value) {
    filtered = filtered.filter(report => report.childName === selectedStudentForFilter.value.name)
  }

  if (activeTab.value === 'all') {
    return filtered
  }

  // 根据标签筛选
  if (activeTab.value === 'ai') {
    return filtered.filter(report => report.evaluator === 'AI系统')
  }

  // 其他筛选
  const typeMap = {
    'comprehensive': '综合',
    'development': '发展',
    'comparison': '对比',
    'intervention': '干预'
  }

  const keyword = typeMap[activeTab.value]
  if (keyword) {
    return filtered.filter(report => report.type.includes(keyword))
  }

  return filtered
})

// 学生选择相关计算属性
const availableClasses = computed(() => {
  const classes = new Set(['全部'])
  allStudents.value.forEach(student => {
    if (student.className) {
      classes.add(student.className)
    }
  })
  return Array.from(classes)
})

const filteredStudentsForSelection = computed(() => {
  let filtered = allStudents.value

  // 按班级筛选
  if (selectedClassFilter.value !== '全部') {
    filtered = filtered.filter(s => s.className === selectedClassFilter.value)
  }

  // 按姓名搜索
  if (studentSearchQuery.value) {
    const query = studentSearchQuery.value.toLowerCase()
    filtered = filtered.filter(s => s.name.toLowerCase().includes(query))
  }

  return filtered
})

// 用于报告筛选的学生列表计算属性
const filteredStudentsForFilter = computed(() => {
  let filtered = allStudents.value

  // 按姓名搜索
  if (studentFilterSearch.value) {
    const query = studentFilterSearch.value.toLowerCase()
    filtered = filtered.filter(s => s.name.toLowerCase().includes(query))
  }

  return filtered
})

// 加载报告列表
const loadReports = async () => {
  loading.value = true
  try {
    const backendReports = await reportsAPI.getReports({
      skip: 0,
      limit: 50
    })

    // 转换数据格式
    reports.value = adaptReportsFromBackend(backendReports)

    console.log('✅ 报告列表加载成功:', reports.value.length, '条')
  } catch (error) {
    console.error('❌ 加载报告失败:', error)
    // 显示错误提示（可以集成UI组件库的消息提示）
    alert('加载报告失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 方法
const getStatusLabel = (status) => {
  const labels = {
    completed: '已完成',
    generating: '生成中',
    failed: '失败',
    draft: '草稿',
    processing: '生成中', // 兼容旧版
    pending: '待处理'
  }
  return labels[status] || status
}

// 获取头像颜色
const getAvatarColor = (id) => {
  const colors = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
    '#FFEAA7', '#DDA0DD', '#98D8C8', '#FDA7DF'
  ]
  return colors[id % colors.length]
}

// 选择学生进行筛选
const selectStudentForFilter = (student) => {
  selectedStudentForFilter.value = student
  showStudentFilter.value = false
  studentFilterSearch.value = ''
}

// 打开学生选择器
const openStudentSelector = () => {
  showStudentSelector.value = true
  selectedStudents.value = []
  selectionMode.value = 'single'
  loadAllStudents()
}

// 关闭学生选择器
const closeStudentSelector = () => {
  showStudentSelector.value = false
  selectedStudents.value = []
  studentSearchQuery.value = ''
  selectedClassFilter.value = '全部'
}

// 加载所有学生
const loadAllStudents = async () => {
  loadingStudents.value = true
  try {
    // 获取所有学生
    const response = await childrenAPI.getChildren({ limit: 100 })
    const students = response.data?.items || []

    // 获取每个学生的最新评估（批量获取）
    const childIds = students.map(s => s.id)
    if (childIds.length > 0) {
      const assessments = await assessmentsAPI.getLatestAssessmentsBatch(childIds)

      // 合并评估数据到学生信息中
      students.forEach(student => {
        student.latestAssessment = assessments.data?.[student.id] || null
        student.className = student.class_name || '未分班'  // 适配字段名
      })
    }

    allStudents.value = students
    console.log('✅ 加载学生数据成功:', allStudents.value.length, '名')
  } catch (error) {
    console.error('❌ 加载学生失败:', error)
    alert('加载学生数据失败: ' + error.message)
  } finally {
    loadingStudents.value = false
  }
}

// 切换学生选择
const toggleStudentSelection = (student) => {
  if (selectionMode.value === 'single') {
    // 单选模式：直接替换
    selectedStudents.value = [student]
  } else {
    // 多选模式：切换选中状态
    const index = selectedStudents.value.findIndex(s => s.id === student.id)
    if (index > -1) {
      selectedStudents.value.splice(index, 1)
    } else {
      selectedStudents.value.push(student)
    }
  }
}

// 检查学生是否被选中
const isStudentSelected = (studentId) => {
  return selectedStudents.value.some(s => s.id === studentId)
}

// 从选中列表移除
const removeFromSelection = (student) => {
  const index = selectedStudents.value.findIndex(s => s.id === student.id)
  if (index > -1) {
    selectedStudents.value.splice(index, 1)
  }
}

// 确认学生选择并生成报告
const confirmStudentSelection = async () => {
  if (selectedStudents.value.length === 0) {
    alert('请选择至少一个学生')
    return
  }

  generating.value = true
  const successCount = ref(0)
  const failCount = ref(0)
  const processingReports = []  // 存储处理中的报告ID

  try {
    for (const student of selectedStudents.value) {
      // 检查是否有评估记录
      if (!student.latestAssessment) {
        console.warn(`⚠️ ${student.name} 没有评估记录，跳过`)
        failCount.value++
        continue
      }

      try {
        // 生成报告（立即返回，后台处理）
        const report = await reportsAPI.createReport(
          {
            assessment_id: student.latestAssessment.id,
            report_type: 'intelligent',
            format: 'html',
            title: `${student.name} - AI智能评估报告`
          },
          {
            use_llm: true,
            observation_period: '1month'
          }
        )

        console.log(`📋 ${student.name} 的报告已提交生成，ID: ${report.id}`)
        processingReports.push({
          id: report.id,
          studentName: student.name
        })
        successCount.value++

        // 多选模式下，延迟一下避免请求过快
        if (selectionMode.value === 'multiple' && selectedStudents.value.length > 1) {
          await new Promise(resolve => setTimeout(resolve, 200))
        }
      } catch (error) {
        console.error(`❌ ${student.name} 报告生成失败:`, error)
        failCount.value++
      }
    }

    // 显示初步结果
    if (selectionMode.value === 'single') {
      if (successCount.value > 0) {
        alert('报告已提交生成，正在处理中...\n您可以在报告列表中查看生成进度')
      } else {
        alert('报告生成失败，请检查该学生是否有评估记录')
      }
    } else {
      alert(`批量提交完成！\n成功: ${successCount.value} 份\n失败: ${failCount.value} 份\n\n报告正在后台生成中...`)
    }

    // 开始轮询检查报告状态（如果有处理中的报告）
    if (processingReports.length > 0) {
      checkReportsStatus(processingReports)
    }

    // 刷新报告列表
    await loadReports()

    // 关闭选择器
    closeStudentSelector()
  } catch (error) {
    console.error('❌ 生成报告失败:', error)
    alert('生成报告失败: ' + error.message)
  } finally {
    generating.value = false
  }
}

// 轮询检查报告状态
const checkReportsStatus = async (reportsList) => {
  const checkInterval = 3000  // 3秒检查一次
  const maxChecks = 20  // 最多检查20次（1分钟）
  let checkCount = 0

  const intervalId = setInterval(async () => {
    checkCount++

    try {
      let allCompleted = true
      let hasCompleted = false

      for (const report of reportsList) {
        // 检查报告状态
        const status = await reportsAPI.getReportStatus(report.id)

        if (status.data?.status === 'completed') {
          console.log(`✅ ${report.studentName} 的报告已生成完成`)
          hasCompleted = true
        } else if (status.data?.status === 'generating') {
          allCompleted = false
        } else if (status.data?.status === 'failed') {
          console.warn(`⚠️ ${report.studentName} 的报告生成失败`)
        }
      }

      // 如果有完成的报告，刷新列表
      if (hasCompleted) {
        await loadReports()
      }

      // 所有报告完成或超过最大检查次数，停止轮询
      if (allCompleted || checkCount >= maxChecks) {
        clearInterval(intervalId)
        if (allCompleted) {
          console.log('🎉 所有报告已生成完成')
        } else if (checkCount >= maxChecks) {
          console.warn('⚠️ 部分报告仍在生成中，请稍后刷新查看')
        }
      }
    } catch (error) {
      console.error('检查报告状态失败:', error)
      clearInterval(intervalId)
    }
  }, checkInterval)
}

// 生成AI报告
const generateAIReport = async () => {
  // 直接打开学生选择器
  openStudentSelector()
}

// 查看报告
const viewReport = async (report) => {
  try {
    // 方案1：直接导出并在新窗口打开HTML报告
    const result = await reportsAPI.exportReport(report.id, 'html')

    if (result.content) {
      // 创建一个新窗口并写入HTML内容
      const newWindow = window.open('', '_blank')
      if (newWindow) {
        newWindow.document.write(result.content)
        newWindow.document.close()
      } else {
        alert('请允许弹出窗口以查看报告')
      }
    } else {
      alert('报告内容为空')
    }
  } catch (error) {
    console.error('查看报告失败:', error)
    alert('查看报告失败: ' + error.message)
  }
}

// 下载报告
const downloadReport = async (report) => {
  try {
    // 让用户选择导出格式
    const format = prompt(
      '请选择导出格式：\n1 - HTML（网页格式，可在浏览器打开）\n2 - PDF（可打印文档）\n3 - Word（可编辑文档）\n4 - Markdown（文本格式）\n5 - JSON（数据格式）\n\n请输入数字（1-5），默认为HTML:',
      '1'
    )

    if (!format) return // 用户取消

    // 格式映射
    const formatMap = {
      '1': 'html',
      '2': 'pdf',
      '3': 'docx',
      '4': 'markdown',
      '5': 'json'
    }

    const selectedFormat = formatMap[format] || 'html'

    // 调用导出API
    const result = await reportsAPI.exportReport(report.id, selectedFormat)

    console.log('导出结果:', result)

    // 下载文件
    if (result.content) {
      // 处理特殊格式
      let processedContent = result.content
      let actualMimeType = getMimeType(result.format)

      // 如果是JSON格式，格式化内容
      if (result.format === 'json') {
        try {
          // 尝试解析并格式化JSON
          const jsonObj = typeof result.content === 'string'
            ? JSON.parse(result.content)
            : result.content
          processedContent = JSON.stringify(jsonObj, null, 2)
        } catch (e) {
          console.warn('JSON格式化失败，使用原始内容', e)
        }
      }

      // 对于PDF和Word格式，内容可能是base64编码
      if (result.format === 'pdf' || result.format === 'docx') {
        // 检查是否需要base64解码
        if (result.encoding === 'base64') {
          // 解码base64
          const binaryString = atob(processedContent)
          const bytes = new Uint8Array(binaryString.length)
          for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i)
          }
          const blob = new Blob([bytes], { type: actualMimeType })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = result.filename
          document.body.appendChild(a)
          a.click()
          document.body.removeChild(a)
          URL.revokeObjectURL(url)
        } else {
          // 使用原有的下载方法
          downloadFile(processedContent, result.filename, actualMimeType)
        }
      } else {
        // 文本格式使用原有的下载方法
        downloadFile(processedContent, result.filename, actualMimeType)
      }

      console.log('✅ 报告下载成功:', result.filename)
      alert(`报告已下载：${result.filename}`)
    } else {
      alert('导出失败：没有返回内容')
    }
  } catch (error) {
    console.error('❌ 下载报告失败:', error)
    alert('下载报告失败: ' + error.message)
  }
}

// 分享报告
const shareReport = async (report) => {
  try {
    const result = await reportsAPI.shareReport(report.id, 72)

    // 构建完整URL
    const shareUrl = `${window.location.origin}${result.share_url}`

    // 复制到剪贴板
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(shareUrl)
      alert(`分享链接已复制到剪贴板！\n\n链接：${shareUrl}\n有效期：${result.expires_in_hours}小时`)
    } else {
      // 降级方案：显示链接
      prompt('分享链接（请手动复制）:', shareUrl)
    }

    console.log('✅ 分享链接生成成功:', result)
  } catch (error) {
    console.error('❌ 分享报告失败:', error)
    alert('分享报告失败: ' + error.message)
  }
}

// 删除报告
const deleteReport = async (report) => {
  // 确认删除
  const confirmed = confirm(`确定要删除报告「${report.childName} - ${report.type}」吗？\n\n此操作不可撤销！`)
  if (!confirmed) return

  try {
    await reportsAPI.deleteReport(report.id)

    // 从列表中移除
    const index = reports.value.findIndex(r => r.id === report.id)
    if (index > -1) {
      reports.value.splice(index, 1)
    }

    console.log('✅ 报告删除成功:', report.id)
    alert('报告已删除')
  } catch (error) {
    console.error('❌ 删除报告失败:', error)
    // 检查是否是权限问题
    if (error.message.includes('管理员') || error.message.includes('403')) {
      alert('删除失败：需要管理员权限')
    } else {
      alert('删除报告失败: ' + error.message)
    }
  }
}

// 批量导出
const handleBatchExport = async () => {
  if (filteredReports.value.length === 0) {
    alert('没有可导出的报告')
    return
  }

  // 只导出已完成的报告
  const completedReports = filteredReports.value.filter(r => r.status === 'completed')

  if (completedReports.length === 0) {
    alert('没有已完成的报告可供导出')
    return
  }

  // 显示批量导出弹窗
  selectedReportsForExport.value = completedReports
  showBatchExport.value = true
}

onMounted(() => {
  // 加载报告数据
  loadReports()
  // 加载学生数据（用于筛选）
  loadAllStudents()

  // 点击外部关闭下拉框
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.student-filter-wrapper')) {
      showStudentFilter.value = false
    }
  })
})
</script>

<style scoped>
.reports-container {
  @apply px-3 sm:px-4 lg:px-6 py-4 max-w-7xl mx-auto;
}

/* AI报告卡片 */
.ai-report-card {
  @apply relative mb-4 sm:mb-6 rounded-xl sm:rounded-2xl overflow-hidden;
}

.ai-card-bg {
  @apply absolute inset-0 bg-gradient-to-br from-purple-500 via-purple-600 to-pink-500;
}

.ai-card-content {
  @apply relative p-4 sm:p-6 text-white;
}

.ai-header {
  @apply flex items-center space-x-3 sm:space-x-4 mb-3 sm:mb-4;
}

.ai-icon {
  @apply w-10 h-10 sm:w-14 sm:h-14 bg-white/20 backdrop-blur-sm rounded-lg sm:rounded-xl;
  @apply flex items-center justify-center flex-shrink-0;
}

.ai-info {
  @apply flex-1 min-w-0;
}

.ai-title {
  @apply text-base sm:text-xl font-bold mb-0.5 sm:mb-1;
}

.ai-desc {
  @apply text-xs sm:text-sm text-purple-100 line-clamp-2;
}

.ai-stats {
  @apply grid grid-cols-3 gap-2 sm:gap-4 mb-4 sm:mb-6 py-3 sm:py-4 border-t border-white/20;
}

.ai-stat {
  @apply text-center;
}

.ai-stat-value {
  @apply block text-lg sm:text-2xl font-bold;
}

.ai-stat-label {
  @apply text-[10px] sm:text-xs text-purple-100 mt-0.5 sm:mt-1;
}

.ai-generate-btn {
  @apply w-full py-2.5 sm:py-3 bg-white text-purple-600 rounded-lg sm:rounded-xl font-medium sm:font-semibold text-sm sm:text-base;
  @apply hover:bg-purple-50 active:scale-[0.98] transition-all;
  @apply flex items-center justify-center space-x-1.5 sm:space-x-2;
}

/* 筛选区域 */
.filter-section {
  @apply flex flex-col sm:flex-row sm:items-center sm:justify-between mb-4 sm:mb-6;
  @apply space-y-3 sm:space-y-0;
}

.filter-tabs {
  @apply flex space-x-1.5 sm:space-x-2 overflow-x-auto;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.filter-tabs::-webkit-scrollbar {
  display: none;
}

.filter-tab {
  @apply px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg whitespace-nowrap transition-all;
  @apply text-xs sm:text-sm text-gray-600 hover:bg-gray-100;
  @apply flex items-center space-x-1 flex-shrink-0;
}

.filter-tab.active {
  @apply bg-purple-50 text-purple-600 font-medium;
}

.tab-count {
  @apply px-1.5 py-0.5 bg-purple-100 text-purple-600 text-xs rounded-full;
}

.filter-actions {
  @apply flex space-x-2 sm:space-x-3;
}

.filter-btn {
  @apply px-3 sm:px-4 py-1.5 sm:py-2 bg-white border border-gray-200 rounded-lg;
  @apply hover:bg-gray-50 transition-colors;
  @apply flex items-center justify-center space-x-1 sm:space-x-2 text-xs sm:text-sm font-medium;
  @apply flex-1 sm:flex-initial;
}

.filter-btn.primary {
  @apply bg-purple-600 text-white border-purple-600;
  @apply hover:bg-purple-700;
}

/* 报告网格 */
.reports-grid {
  @apply grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3 sm:gap-4;
}

.report-card {
  @apply relative bg-white rounded-lg sm:rounded-xl shadow-sm border border-gray-100;
  @apply hover:shadow-md transition-shadow;
}

.report-status {
  @apply absolute top-3 right-3 sm:top-4 sm:right-4;
  @apply px-1.5 sm:px-2 py-0.5 sm:py-1 text-[10px] sm:text-xs rounded-full font-medium;
}

.status-completed {
  @apply bg-green-100 text-green-700;
}

.status-draft {
  @apply bg-gray-100 text-gray-700;
}

.status-generating {
  @apply bg-yellow-100 text-yellow-700;
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.status-failed {
  @apply bg-red-100 text-red-700;
}

.status-processing {
  @apply bg-yellow-100 text-yellow-700;
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.processing-spinner {
  animation: spin 1s linear infinite;
  display: inline-block;
  margin-left: 4px;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 报告头部 */
.report-header {
  @apply flex items-start space-x-2.5 sm:space-x-3 p-3 sm:p-4 pb-0;
}

.report-avatar {
  @apply w-10 h-10 sm:w-12 sm:h-12 bg-gradient-to-br from-purple-400 to-purple-600;
  @apply rounded-full flex items-center justify-center text-white font-bold text-sm sm:text-base;
  @apply flex-shrink-0;
}

.report-info {
  @apply flex-1 min-w-0;
}

.report-title {
  @apply font-semibold text-gray-900 text-sm sm:text-base mb-1 line-clamp-1;
}

.report-meta {
  @apply flex items-center space-x-2 sm:space-x-3 text-xs text-gray-500;
}

.meta-item {
  @apply flex items-center space-x-0.5 sm:space-x-1;
}

/* 报告预览 */
.report-preview {
  @apply p-3 sm:p-4;
}

.preview-grid {
  @apply space-y-1.5 sm:space-y-2 mb-3 sm:mb-4;
}

.preview-item {
  @apply flex items-center justify-between;
}

.domain-name {
  @apply text-xs sm:text-sm text-gray-600 w-8 sm:w-12 flex-shrink-0;
}

.domain-score {
  @apply flex-1 flex items-center space-x-1.5 sm:space-x-2 ml-2 sm:ml-3;
}

.score-bar {
  @apply flex-1 h-1.5 sm:h-2 bg-gray-100 rounded-full overflow-hidden;
}

.score-fill {
  @apply h-full bg-gradient-to-r from-purple-400 to-purple-600;
  @apply transition-all duration-300;
}

.score-text {
  @apply text-xs sm:text-sm font-medium text-gray-700 w-8 sm:w-10 text-right flex-shrink-0;
}

/* AI洞察 */
.ai-insights {
  @apply p-2.5 sm:p-3 bg-purple-50 rounded-lg;
}

.insight-tag {
  @apply inline-flex items-center space-x-1 text-xs text-purple-600 font-medium mb-1.5 sm:mb-2;
}

.insight-text {
  @apply text-xs sm:text-sm text-gray-700 leading-relaxed line-clamp-2;
}

/* 报告操作 */
.report-actions {
  @apply flex space-x-1.5 sm:space-x-2 p-3 sm:p-4 pt-0;
}

.report-btn {
  @apply flex-1 px-2 sm:px-3 py-1.5 sm:py-2 rounded-lg text-xs sm:text-sm font-medium;
  @apply flex items-center justify-center space-x-1;
  @apply transition-all active:scale-95;
}

.btn-text {
  @apply hidden sm:inline;
}

.report-btn.view {
  @apply bg-purple-50 text-purple-600 hover:bg-purple-100;
}

.report-btn.download {
  @apply bg-gray-50 text-gray-600 hover:bg-gray-100;
}

.report-btn.share {
  @apply bg-gray-50 text-gray-600 hover:bg-gray-100;
}

.report-btn.delete {
  @apply bg-red-50 text-red-600 hover:bg-red-100;
}

/* 空状态 */
.empty-state {
  @apply text-center py-8 sm:py-12;
}

.btn-primary {
  @apply px-3 sm:px-4 py-1.5 sm:py-2 bg-purple-600 text-white rounded-lg font-medium text-sm;
  @apply hover:bg-purple-700 transition-colors;
}

/* 学生筛选样式 */
.student-filter-wrapper {
  @apply relative;
}

.student-filter-dropdown {
  @apply absolute top-full mt-2 left-0 bg-white rounded-lg shadow-lg border border-gray-200;
  @apply z-50 min-w-[200px] max-w-[300px];
}

.dropdown-header {
  @apply p-3 border-b border-gray-100;
}

.dropdown-search {
  @apply w-full px-3 py-2 bg-gray-50 rounded-lg text-sm;
  @apply outline-none focus:bg-gray-100 transition-colors;
}

.dropdown-list {
  @apply max-h-[300px] overflow-y-auto;
}

.dropdown-item {
  @apply w-full px-3 py-2 text-left text-sm hover:bg-gray-50 transition-colors;
  @apply flex items-center gap-2;
}

.dropdown-item.active {
  @apply bg-purple-50 text-purple-600 font-medium;
}

.student-mini-avatar {
  @apply w-6 h-6 rounded-full text-white text-xs font-bold;
  @apply flex items-center justify-center flex-shrink-0;
}

.student-mini-info {
  @apply text-xs text-gray-500 ml-auto;
}

/* 小屏幕特殊处理 */
@media (max-width: 350px) {
  .report-btn.share {
    @apply hidden;
  }

  .ai-stat-label {
    @apply text-[9px];
  }
}

/* 学生选择弹窗样式 */
.student-selector-modal {
  @apply fixed inset-0 z-50 flex items-center justify-center;
}

.modal-backdrop {
  @apply absolute inset-0 bg-black bg-opacity-50;
}

.modal-content {
  @apply relative bg-white rounded-xl shadow-2xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden flex flex-col;
}

.modal-header {
  @apply flex items-center justify-between px-6 py-4 border-b border-gray-200;
}

.modal-title {
  @apply text-xl font-bold text-gray-900;
}

.close-btn {
  @apply p-2 hover:bg-gray-100 rounded-lg transition-colors;
}

/* 选择模式切换 */
.mode-selector {
  @apply flex items-center gap-2 px-6 py-3 bg-gray-50;
}

.mode-btn {
  @apply flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-gray-600 transition-all;
  @apply hover:bg-white hover:shadow-sm;
}

.mode-btn.active {
  @apply bg-white shadow-md text-purple-600;
}

/* 搜索栏 */
.search-section {
  @apply px-6 py-3;
}

.search-bar {
  @apply flex items-center gap-2 px-4 py-2 bg-gray-100 rounded-lg;
}

.search-input {
  @apply flex-1 bg-transparent outline-none text-gray-700;
}

/* 班级筛选 */
.class-tabs {
  @apply flex items-center gap-2 px-6 pb-3 overflow-x-auto;
}

.class-tab {
  @apply px-3 py-1.5 rounded-lg text-sm font-medium text-gray-600 transition-all;
  @apply hover:bg-gray-100;
}

.class-tab.active {
  @apply bg-purple-100 text-purple-600;
}

/* 学生网格 */
.students-grid {
  @apply grid grid-cols-3 sm:grid-cols-4 md:grid-cols-5 lg:grid-cols-6 gap-3 p-6 overflow-y-auto;
  max-height: 400px;
}

.student-card {
  @apply relative p-4 rounded-lg border-2 border-gray-200 hover:border-purple-300 cursor-pointer transition-all;
  @apply hover:shadow-md;
}

.student-card.selected {
  @apply border-purple-500 bg-purple-50;
}

.student-card.single-mode:hover {
  @apply border-purple-400;
}

/* 复选框 */
.checkbox-wrapper {
  @apply absolute top-2 right-2 w-5 h-5 rounded border-2 border-gray-300 bg-white;
  @apply flex items-center justify-center;
}

.student-card.selected .checkbox-wrapper {
  @apply border-purple-500 bg-purple-500;
}

/* 学生头像 */
.student-avatar {
  @apply w-12 h-12 rounded-full flex items-center justify-center text-white font-bold mx-auto mb-2;
}

.student-name {
  @apply text-sm font-medium text-gray-900 text-center;
}

.student-info {
  @apply text-xs text-gray-500 text-center;
}

.assessment-info {
  @apply text-xs text-center mt-1;
  @apply text-green-600;
}

.assessment-info.no-assessment {
  @apply text-gray-400;
}

/* 已选择列表 */
.selected-list {
  @apply px-6 pb-3 border-t border-gray-200;
}

.selected-count {
  @apply text-sm font-medium text-gray-700 mb-2;
}

.selected-chips {
  @apply flex flex-wrap gap-2;
}

.selected-chip {
  @apply flex items-center gap-1 px-3 py-1.5 bg-purple-100 text-purple-700 rounded-full text-sm;
}

.remove-chip-btn {
  @apply p-0.5 hover:bg-purple-200 rounded-full transition-colors;
}

/* 底部操作 */
.modal-footer {
  @apply flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200 bg-gray-50;
}

.cancel-btn {
  @apply px-5 py-2 text-gray-600 hover:bg-gray-200 rounded-lg transition-colors font-medium;
}

.confirm-btn {
  @apply px-5 py-2 bg-purple-600 text-white hover:bg-purple-700 rounded-lg transition-colors font-medium;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
}
</style>
