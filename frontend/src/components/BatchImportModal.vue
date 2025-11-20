<template>
  <div v-if="visible" class="modal-overlay" @click.self="handleClose">
    <div class="modal-container">
      <!-- 标题栏 -->
      <div class="modal-header">
        <div class="header-left">
          <Upload class="w-5 h-5 text-blue-500" />
          <h2 class="modal-title">批量导入幼儿信息</h2>
        </div>
        <button @click="handleClose" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- 步骤指示器 -->
      <div class="steps-indicator">
        <div class="step" :class="{ active: currentStep >= 1, complete: currentStep > 1 }">
          <div class="step-number">1</div>
          <div class="step-text">上传文件</div>
        </div>
        <div class="step-line" :class="{ active: currentStep > 1 }"></div>
        <div class="step" :class="{ active: currentStep >= 2, complete: currentStep > 2 }">
          <div class="step-number">2</div>
          <div class="step-text">AI解析</div>
        </div>
        <div class="step-line" :class="{ active: currentStep > 2 }"></div>
        <div class="step" :class="{ active: currentStep >= 3 }">
          <div class="step-number">3</div>
          <div class="step-text">确认导入</div>
        </div>
      </div>

      <!-- 内容区域 -->
      <div class="modal-body">
        <!-- 步骤1: 文件上传 -->
        <div v-if="currentStep === 1" class="upload-section">
          <div
            class="upload-area"
            :class="{ dragover: isDragOver }"
            @dragover.prevent="isDragOver = true"
            @dragleave.prevent="isDragOver = false"
            @drop.prevent="handleDrop"
          >
            <input
              ref="fileInput"
              type="file"
              accept=".xlsx,.xls,.csv"
              @change="handleFileSelect"
              style="display: none"
            />

            <FileUp class="upload-icon" />
            <p class="upload-text">拖拽文件到这里，或者点击选择文件</p>
            <p class="upload-hint">支持 Excel (.xlsx, .xls) 和 CSV 文件</p>
            <button @click="selectFile" class="select-btn">
              <FolderOpen class="w-4 h-4" />
              选择文件
            </button>
          </div>

          <!-- 文件模板下载 -->
          <div class="template-download">
            <FileText class="w-4 h-4 text-gray-400" />
            <span class="template-text">需要模板？</span>
            <button @click="downloadTemplate" class="template-link">
              下载导入模板
            </button>
          </div>
        </div>

        <!-- 步骤2: AI解析中 -->
        <div v-if="currentStep === 2" class="parsing-section">
          <div class="parsing-animation">
            <Sparkles class="parsing-icon" />
            <div class="parsing-progress">
              <div class="progress-bar">
                <div class="progress-fill" :style="{ width: parseProgress + '%' }"></div>
              </div>
              <p class="parsing-text">{{ parseMessage }}</p>
            </div>
          </div>

          <!-- 解析日志 -->
          <div class="parse-log">
            <div v-for="(log, index) in parseLogs" :key="index" class="log-item">
              <CheckCircle v-if="log.type === 'success'" class="w-4 h-4 text-green-500" />
              <AlertCircle v-if="log.type === 'warning'" class="w-4 h-4 text-yellow-500" />
              <XCircle v-if="log.type === 'error'" class="w-4 h-4 text-red-500" />
              <span class="log-text">{{ log.message }}</span>
            </div>
          </div>
        </div>

        <!-- 步骤3: 数据预览和确认 -->
        <div v-if="currentStep === 3" class="preview-section">
          <!-- 统计信息 -->
          <div class="preview-stats">
            <div class="stat-item success">
              <CheckCircle class="w-5 h-5" />
              <span class="stat-label">成功解析</span>
              <span class="stat-value">{{ validCount }}</span>
            </div>
            <div v-if="warningCount > 0" class="stat-item warning">
              <AlertCircle class="w-5 h-5" />
              <span class="stat-label">需要确认</span>
              <span class="stat-value">{{ warningCount }}</span>
            </div>
            <div v-if="errorCount > 0" class="stat-item error">
              <XCircle class="w-5 h-5" />
              <span class="stat-label">解析失败</span>
              <span class="stat-value">{{ errorCount }}</span>
            </div>
          </div>

          <!-- 数据表格 -->
          <div class="preview-table-container">
            <table class="preview-table">
              <thead>
                <tr>
                  <th class="th-checkbox">
                    <input
                      type="checkbox"
                      v-model="selectAll"
                      @change="toggleSelectAll"
                      :disabled="parsedData.length === 0"
                    />
                  </th>
                  <th>姓名</th>
                  <th>性别</th>
                  <th>出生日期</th>
                  <th>年龄</th>
                  <th>班级</th>
                  <th>状态</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(row, index) in parsedData"
                  :key="index"
                  :class="{ 'row-warning': row.hasWarning, 'row-error': row.hasError }"
                >
                  <td class="td-checkbox">
                    <input
                      type="checkbox"
                      v-model="row.selected"
                      :disabled="row.hasError"
                    />
                  </td>
                  <td>
                    <input
                      v-model="row.name"
                      class="editable-input"
                      :class="{ 'input-error': !row.name }"
                    />
                  </td>
                  <td>
                    <select v-model="row.gender" class="editable-select">
                      <option value="男">男</option>
                      <option value="女">女</option>
                    </select>
                  </td>
                  <td>
                    <input
                      v-model="row.birthDate"
                      type="date"
                      class="editable-input"
                      :class="{ 'input-error': !row.birthDate }"
                    />
                  </td>
                  <td>{{ calculateAge(row.birthDate) }}</td>
                  <td>
                    <input
                      v-model="row.className"
                      class="editable-input"
                    />
                  </td>
                  <td>
                    <span v-if="!row.hasError && !row.hasWarning" class="status-badge success">
                      正常
                    </span>
                    <span v-else-if="row.hasWarning" class="status-badge warning">
                      需确认
                    </span>
                    <span v-else class="status-badge error">
                      错误
                    </span>
                  </td>
                  <td>
                    <button
                      @click="removeRow(index)"
                      class="remove-btn"
                      title="删除此行"
                    >
                      <Trash2 class="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- 问题提示 -->
          <div v-if="validationErrors.length > 0" class="validation-errors">
            <h4 class="error-title">
              <AlertTriangle class="w-4 h-4 text-yellow-500" />
              发现以下问题需要处理：
            </h4>
            <ul class="error-list">
              <li v-for="(error, index) in validationErrors" :key="index" class="error-item">
                {{ error }}
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="modal-footer">
        <div class="footer-left">
          <span v-if="selectedFile" class="file-info">
            <FileText class="w-4 h-4" />
            {{ selectedFile.name }}
            <span class="file-size">({{ formatFileSize(selectedFile.size) }})</span>
          </span>
        </div>
        <div class="footer-buttons">
          <button v-if="currentStep > 1" @click="previousStep" class="btn-secondary">
            上一步
          </button>
          <button @click="handleClose" class="btn-cancel">
            取消
          </button>
          <button
            v-if="currentStep === 1 && selectedFile"
            @click="startParsing"
            class="btn-primary"
          >
            开始解析
          </button>
          <button
            v-if="currentStep === 3"
            @click="confirmImport"
            :disabled="!hasSelectedRows || importing"
            class="btn-primary"
          >
            <Check class="w-4 h-4" />
            {{ importing ? '导入中...' : `确认导入 (${selectedCount}条)` }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import {
  X, Upload, FileUp, FolderOpen, FileText, Sparkles,
  CheckCircle, AlertCircle, XCircle, Check, Trash2,
  AlertTriangle
} from 'lucide-vue-next'
import { uploadFile, parseWithAI, batchImportChildren } from '@/api/children'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['close', 'success'])

// 状态
const currentStep = ref(1)
const isDragOver = ref(false)
const selectedFile = ref(null)
const fileInput = ref(null)
const parseProgress = ref(0)
const parseMessage = ref('准备开始解析...')
const parseLogs = ref([])
const parsedData = ref([])
const selectAll = ref(true)
const importing = ref(false)
const validationErrors = ref([])

// 计算属性
const validCount = computed(() =>
  parsedData.value.filter(row => !row.hasError && !row.hasWarning).length
)

const warningCount = computed(() =>
  parsedData.value.filter(row => row.hasWarning).length
)

const errorCount = computed(() =>
  parsedData.value.filter(row => row.hasError).length
)

const selectedCount = computed(() =>
  parsedData.value.filter(row => row.selected && !row.hasError).length
)

const hasSelectedRows = computed(() => selectedCount.value > 0)

// 方法
const handleClose = () => {
  if (importing.value) {
    if (!confirm('正在导入数据，确定要关闭吗？')) {
      return
    }
  }
  resetModal()
  emit('close')
}

const resetModal = () => {
  currentStep.value = 1
  selectedFile.value = null
  parseProgress.value = 0
  parseLogs.value = []
  parsedData.value = []
  validationErrors.value = []
  importing.value = false
}

const selectFile = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    validateAndSetFile(file)
  }
}

const handleDrop = (event) => {
  isDragOver.value = false
  const file = event.dataTransfer.files[0]
  if (file) {
    validateAndSetFile(file)
  }
}

const validateAndSetFile = (file) => {
  // 验证文件类型
  const validTypes = [
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.ms-excel',
    'text/csv'
  ]

  if (!validTypes.includes(file.type) &&
      !file.name.match(/\.(xlsx|xls|csv)$/i)) {
    alert('请上传 Excel 或 CSV 文件')
    return
  }

  // 验证文件大小（最大10MB）
  if (file.size > 10 * 1024 * 1024) {
    alert('文件大小不能超过10MB')
    return
  }

  selectedFile.value = file
}

const formatFileSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const downloadTemplate = async () => {
  try {
    // 获取token
    const token = localStorage.getItem('token')

    // 使用正确的后端URL
    const isCloudStudio = window.location.hostname.includes('cloudstudio')
    const baseURL = isCloudStudio
      ? `https://${window.location.hostname.replace('--5173', '--8000').replace('--5174', '--8000')}`
      : 'http://localhost:8000'

    // 调用后端API下载模板
    const response = await fetch(`${baseURL}/api/batch/template`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    if (!response.ok) {
      throw new Error('下载模板失败')
    }

    // 获取文件内容
    const blob = await response.blob()

    // 创建下载链接
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = '幼儿信息导入模板.xlsx'
    link.click()

    // 释放资源
    URL.revokeObjectURL(url)
    console.log('✅ 模板下载成功')
  } catch (error) {
    console.error('下载模板失败:', error)
    alert('下载模板失败，请重试')
  }
}

const startParsing = async () => {
  if (!selectedFile.value) return

  currentStep.value = 2
  parseProgress.value = 0
  parseLogs.value = []

  try {
    // 步骤1: 上传文件
    parseLogs.value.push({
      type: 'success',
      message: '文件上传成功'
    })
    parseProgress.value = 20
    parseMessage.value = '正在上传文件...'

    const formData = new FormData()
    formData.append('file', selectedFile.value)

    const uploadResult = await uploadFile(formData)

    // 步骤2: AI解析
    parseProgress.value = 40
    parseMessage.value = 'AI正在智能解析文件内容...'
    parseLogs.value.push({
      type: 'success',
      message: 'AI开始解析文件'
    })

    const parseResult = await parseWithAI({
      file_path: uploadResult.data.file_path,
      file_type: selectedFile.value.name.split('.').pop()
    })

    parseProgress.value = 80

    // 处理解析结果
    if (parseResult.data && parseResult.data.children) {
      const children = parseResult.data.children
      parsedData.value = children.map(child => ({
        ...child,
        selected: !child.hasError,
        hasWarning: child.warnings && child.warnings.length > 0,
        hasError: child.errors && child.errors.length > 0
      }))

      parseLogs.value.push({
        type: 'success',
        message: `成功解析 ${children.length} 条记录`
      })

      // 收集验证错误
      const errors = []
      children.forEach((child, index) => {
        if (child.errors) {
          child.errors.forEach(err => {
            errors.push(`第${index + 1}行: ${err}`)
          })
        }
        if (child.warnings) {
          child.warnings.forEach(warn => {
            parseLogs.value.push({
              type: 'warning',
              message: `第${index + 1}行: ${warn}`
            })
          })
        }
      })
      validationErrors.value = errors
    }

    parseProgress.value = 100
    parseMessage.value = '解析完成'

    // 延迟进入下一步
    setTimeout(() => {
      currentStep.value = 3
    }, 500)

  } catch (error) {
    console.error('解析失败:', error)
    parseLogs.value.push({
      type: 'error',
      message: error.response?.data?.detail || '解析失败，请检查文件格式'
    })
    parseMessage.value = '解析失败'
  }
}

const calculateAge = (birthDate) => {
  if (!birthDate) return '-'
  const birth = new Date(birthDate)
  const now = new Date()
  const ageInMonths = (now.getFullYear() - birth.getFullYear()) * 12 +
                      (now.getMonth() - birth.getMonth())
  const years = Math.floor(ageInMonths / 12)
  const months = ageInMonths % 12
  return `${years}岁${months}月`
}

const toggleSelectAll = () => {
  parsedData.value.forEach(row => {
    if (!row.hasError) {
      row.selected = selectAll.value
    }
  })
}

const removeRow = (index) => {
  parsedData.value.splice(index, 1)
}

const previousStep = () => {
  if (currentStep.value > 1) {
    currentStep.value--
  }
}

const confirmImport = async () => {
  const selectedChildren = parsedData.value.filter(row => row.selected && !row.hasError)

  if (selectedChildren.length === 0) {
    alert('请选择要导入的数据')
    return
  }

  importing.value = true

  try {
    const result = await batchImportChildren({
      children: selectedChildren.map(child => ({
        name: child.name,
        gender: child.gender,
        birth_date: child.birthDate,
        class_name: child.className,
        contact_name: child.contactName,
        contact_phone: child.contactPhone,
        address: child.address
      }))
    })

    alert(`成功导入 ${result.data.success_count} 条记录`)
    emit('success', result.data)
    handleClose()

  } catch (error) {
    console.error('导入失败:', error)
    alert(error.response?.data?.detail || '导入失败，请重试')
  } finally {
    importing.value = false
  }
}

// 监听visible变化
watch(() => props.visible, (newVal) => {
  if (!newVal) {
    resetModal()
  }
})
</script>

<style scoped>
/* 模态框基础样式 */
.modal-overlay {
  @apply fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50;
}

.modal-container {
  @apply bg-white rounded-lg w-full max-w-6xl max-h-[90vh] flex flex-col;
}

.modal-header {
  @apply flex items-center justify-between p-6 border-b;
}

.header-left {
  @apply flex items-center gap-3;
}

.modal-title {
  @apply text-xl font-semibold;
}

.close-btn {
  @apply p-1 hover:bg-gray-100 rounded transition-colors;
}

/* 步骤指示器 */
.steps-indicator {
  @apply flex items-center justify-center py-6 px-8;
}

.step {
  @apply flex flex-col items-center relative;
}

.step-number {
  @apply w-10 h-10 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center font-semibold transition-all;
}

.step.active .step-number {
  @apply bg-blue-500 text-white;
}

.step.complete .step-number {
  @apply bg-green-500 text-white;
}

.step-text {
  @apply mt-2 text-sm text-gray-600;
}

.step.active .step-text {
  @apply text-gray-900 font-medium;
}

.step-line {
  @apply w-24 h-0.5 bg-gray-300 mx-4;
}

.step-line.active {
  @apply bg-blue-500;
}

/* 内容区域 */
.modal-body {
  @apply flex-1 overflow-y-auto p-6;
}

/* 上传区域 */
.upload-section {
  @apply space-y-6;
}

.upload-area {
  @apply border-2 border-dashed border-gray-300 rounded-lg p-12 text-center transition-all;
}

.upload-area:hover,
.upload-area.dragover {
  @apply border-blue-400 bg-blue-50;
}

.upload-icon {
  @apply w-16 h-16 mx-auto text-gray-400 mb-4;
}

.upload-text {
  @apply text-gray-700 font-medium mb-2;
}

.upload-hint {
  @apply text-sm text-gray-500 mb-6;
}

.select-btn {
  @apply inline-flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors;
}

.template-download {
  @apply flex items-center justify-center gap-2 text-sm text-gray-600;
}

.template-link {
  @apply text-blue-500 hover:underline;
}

/* 解析进度 */
.parsing-section {
  @apply space-y-6;
}

.parsing-animation {
  @apply text-center;
}

.parsing-icon {
  @apply w-16 h-16 mx-auto text-blue-500 animate-pulse mb-4;
}

.progress-bar {
  @apply w-full h-2 bg-gray-200 rounded-full overflow-hidden;
}

.progress-fill {
  @apply h-full bg-blue-500 transition-all duration-500;
}

.parsing-text {
  @apply mt-4 text-gray-700;
}

.parse-log {
  @apply mt-6 space-y-2 max-h-60 overflow-y-auto;
}

.log-item {
  @apply flex items-center gap-2 text-sm;
}

/* 预览区域 */
.preview-section {
  @apply space-y-6;
}

.preview-stats {
  @apply flex gap-4;
}

.stat-item {
  @apply flex items-center gap-2 px-4 py-2 rounded-lg;
}

.stat-item.success {
  @apply bg-green-50 text-green-700;
}

.stat-item.warning {
  @apply bg-yellow-50 text-yellow-700;
}

.stat-item.error {
  @apply bg-red-50 text-red-700;
}

.stat-label {
  @apply text-sm;
}

.stat-value {
  @apply font-semibold;
}

/* 预览表格 */
.preview-table-container {
  @apply overflow-x-auto;
}

.preview-table {
  @apply w-full border-collapse;
}

.preview-table th {
  @apply bg-gray-50 text-left px-4 py-3 text-sm font-medium text-gray-700 border-b;
}

.preview-table td {
  @apply px-4 py-3 text-sm border-b;
}

.th-checkbox,
.td-checkbox {
  @apply w-12;
}

.editable-input {
  @apply w-full px-2 py-1 border rounded focus:border-blue-500 focus:outline-none;
}

.input-error {
  @apply border-red-500 bg-red-50;
}

.editable-select {
  @apply w-full px-2 py-1 border rounded focus:border-blue-500 focus:outline-none;
}

.row-warning {
  @apply bg-yellow-50;
}

.row-error {
  @apply bg-red-50;
}

.status-badge {
  @apply px-2 py-1 text-xs rounded-full;
}

.status-badge.success {
  @apply bg-green-100 text-green-700;
}

.status-badge.warning {
  @apply bg-yellow-100 text-yellow-700;
}

.status-badge.error {
  @apply bg-red-100 text-red-700;
}

.remove-btn {
  @apply p-1 text-gray-400 hover:text-red-500 transition-colors;
}

/* 验证错误 */
.validation-errors {
  @apply mt-4 p-4 bg-yellow-50 rounded-lg;
}

.error-title {
  @apply flex items-center gap-2 font-medium text-gray-900 mb-2;
}

.error-list {
  @apply list-disc list-inside space-y-1 text-sm text-gray-700;
}

/* 底部按钮 */
.modal-footer {
  @apply flex items-center justify-between p-6 border-t;
}

.footer-left {
  @apply flex items-center gap-2;
}

.file-info {
  @apply flex items-center gap-2 text-sm text-gray-600;
}

.file-size {
  @apply text-gray-500;
}

.footer-buttons {
  @apply flex gap-3;
}

.btn-primary {
  @apply px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2;
}

.btn-primary:disabled {
  @apply bg-gray-300 cursor-not-allowed;
}

.btn-secondary {
  @apply px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors;
}

.btn-cancel {
  @apply px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors;
}
</style>