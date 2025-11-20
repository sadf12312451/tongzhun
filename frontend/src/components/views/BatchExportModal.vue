<template>
  <div v-if="visible" class="batch-export-modal">
    <div class="modal-backdrop" @click="handleCancel"></div>
    <div class="modal-content">
      <div class="modal-header">
        <h3 class="modal-title">批量导出报告</h3>
        <button @click="handleCancel" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- 导出选项 -->
      <div class="export-options">
        <div class="option-group">
          <label class="option-label">导出格式</label>
          <div class="format-options">
            <button
              v-for="fmt in formats"
              :key="fmt.value"
              @click="selectedFormat = fmt.value"
              :class="['format-btn', { active: selectedFormat === fmt.value }]"
            >
              <component :is="fmt.icon" class="w-4 h-4" />
              {{ fmt.label }}
            </button>
          </div>
        </div>

        <div class="option-group">
          <label class="option-label">导出方式</label>
          <div class="method-options">
            <label class="method-option">
              <input
                type="radio"
                v-model="exportMethod"
                value="individual"
              />
              <span>分别下载（每个报告一个文件）</span>
            </label>
            <label class="method-option">
              <input
                type="radio"
                v-model="exportMethod"
                value="zip"
                disabled
              />
              <span>打包下载（ZIP压缩包）<span class="coming-soon">即将推出</span></span>
            </label>
          </div>
        </div>

        <div class="option-group">
          <label class="option-label">并发控制</label>
          <div class="concurrency-control">
            <span class="control-label">同时下载数：</span>
            <select v-model.number="concurrency" class="control-select">
              <option :value="1">1（最稳定）</option>
              <option :value="2">2（推荐）</option>
              <option :value="3">3（较快）</option>
              <option :value="5">5（最快）</option>
            </select>
          </div>
        </div>
      </div>

      <!-- 进度显示 -->
      <div v-if="isExporting" class="export-progress">
        <div class="progress-header">
          <span class="progress-title">导出进度</span>
          <span class="progress-stats">
            {{ completedCount }} / {{ totalCount }} 完成
          </span>
        </div>

        <!-- 总进度条 -->
        <div class="progress-bar-wrapper">
          <div class="progress-bar">
            <div
              class="progress-fill"
              :style="{ width: progressPercentage + '%' }"
            ></div>
          </div>
          <span class="progress-percent">{{ progressPercentage }}%</span>
        </div>

        <!-- 当前处理的报告列表 -->
        <div class="processing-list">
          <div
            v-for="item in exportItems"
            :key="item.id"
            class="processing-item"
            :class="{
              completed: item.status === 'completed',
              failed: item.status === 'failed',
              processing: item.status === 'processing'
            }"
          >
            <div class="item-icon">
              <Loader2 v-if="item.status === 'processing'" class="w-4 h-4 animate-spin" />
              <CheckCircle v-else-if="item.status === 'completed'" class="w-4 h-4" />
              <XCircle v-else-if="item.status === 'failed'" class="w-4 h-4" />
              <Circle v-else class="w-4 h-4" />
            </div>
            <span class="item-name">{{ item.name }}</span>
            <span class="item-status">
              {{ getStatusText(item.status) }}
            </span>
          </div>
        </div>

        <!-- 错误统计 -->
        <div v-if="failedCount > 0" class="error-summary">
          <AlertCircle class="w-4 h-4" />
          <span>{{ failedCount }} 个报告导出失败</span>
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="modal-footer">
        <button
          v-if="!isExporting"
          @click="handleCancel"
          class="btn-secondary"
        >
          取消
        </button>
        <button
          v-if="!isExporting"
          @click="startExport"
          class="btn-primary"
          :disabled="reports.length === 0"
        >
          开始导出（{{ reports.length }} 份）
        </button>
        <button
          v-if="isExporting && !isCompleted"
          @click="handleStop"
          class="btn-danger"
        >
          停止导出
        </button>
        <button
          v-if="isCompleted"
          @click="handleClose"
          class="btn-primary"
        >
          完成
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import {
  X, FileText, FileCode, FileJson, Loader2,
  CheckCircle, XCircle, Circle, AlertCircle
} from 'lucide-vue-next'
import { reportsAPI } from '@/api/reports'
import { downloadFile, getMimeType } from '@/utils/reportAdapter'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  reports: {
    type: Array,
    default: () => []
  }
})

// Emits
const emit = defineEmits(['close'])

// 状态
const selectedFormat = ref('html')
const exportMethod = ref('individual')
const concurrency = ref(2)
const isExporting = ref(false)
const isCompleted = ref(false)
const shouldStop = ref(false)

// 导出项目列表
const exportItems = ref([])
const completedCount = ref(0)
const failedCount = ref(0)

// 格式选项
const formats = [
  { value: 'html', label: 'HTML', icon: FileText },
  { value: 'markdown', label: 'Markdown', icon: FileCode },
  { value: 'json', label: 'JSON', icon: FileJson }
]

// 计算属性
const totalCount = computed(() => exportItems.value.length)
const progressPercentage = computed(() => {
  if (totalCount.value === 0) return 0
  return Math.round((completedCount.value / totalCount.value) * 100)
})

// 监听 visible 变化，重置状态
watch(() => props.visible, (newVal) => {
  if (newVal) {
    // 初始化导出项目列表
    exportItems.value = props.reports.map(report => ({
      id: report.id,
      name: report.title || `报告 ${report.id}`,
      status: 'pending' // pending | processing | completed | failed
    }))
    completedCount.value = 0
    failedCount.value = 0
    isCompleted.value = false
    shouldStop.value = false
  }
})

// 获取状态文本
const getStatusText = (status) => {
  const texts = {
    pending: '等待中',
    processing: '导出中...',
    completed: '已完成',
    failed: '失败'
  }
  return texts[status] || status
}

// 开始导出
const startExport = async () => {
  isExporting.value = true
  shouldStop.value = false

  // 创建任务队列
  const queue = [...exportItems.value]
  const activeDownloads = []

  // 处理单个报告导出
  const processReport = async (item) => {
    if (shouldStop.value) return

    // 更新状态为处理中
    item.status = 'processing'

    try {
      // 调用导出 API
      const result = await reportsAPI.exportReport(
        props.reports.find(r => r.id === item.id).id,
        selectedFormat.value
      )

      if (shouldStop.value) return

      // 下载文件
      if (result.content) {
        const mimeType = getMimeType(result.format)
        downloadFile(result.content, result.filename, mimeType)

        item.status = 'completed'
        completedCount.value++
      } else {
        throw new Error('导出内容为空')
      }
    } catch (error) {
      console.error(`导出报告 ${item.id} 失败:`, error)
      item.status = 'failed'
      failedCount.value++
      completedCount.value++
    }
  }

  // 并发处理队列
  const processQueue = async () => {
    while (queue.length > 0 && !shouldStop.value) {
      // 等待有空闲的下载槽位
      while (activeDownloads.length >= concurrency.value && !shouldStop.value) {
        await new Promise(resolve => setTimeout(resolve, 100))
      }

      if (shouldStop.value) break

      // 取出下一个任务
      const item = queue.shift()
      if (!item) break

      // 启动下载任务
      const downloadPromise = processReport(item).finally(() => {
        // 从活动下载列表中移除
        const index = activeDownloads.indexOf(downloadPromise)
        if (index > -1) {
          activeDownloads.splice(index, 1)
        }
      })

      activeDownloads.push(downloadPromise)
    }

    // 等待所有活动下载完成
    await Promise.all(activeDownloads)
  }

  // 开始处理
  await processQueue()

  // 标记完成
  isCompleted.value = true

  // 显示结果
  if (!shouldStop.value) {
    const successCount = completedCount.value - failedCount.value
    alert(`批量导出完成！\n成功: ${successCount} 份\n失败: ${failedCount.value} 份`)
  }
}

// 停止导出
const handleStop = () => {
  shouldStop.value = true
  alert('正在停止导出...')
}

// 取消
const handleCancel = () => {
  if (isExporting.value && !isCompleted.value) {
    if (!confirm('导出正在进行中，确定要取消吗？')) {
      return
    }
    shouldStop.value = true
  }
  emit('close')
}

// 关闭
const handleClose = () => {
  emit('close')
}
</script>

<style scoped>
.batch-export-modal {
  @apply fixed inset-0 z-50 flex items-center justify-center;
}

.modal-backdrop {
  @apply absolute inset-0 bg-black bg-opacity-50;
}

.modal-content {
  @apply relative bg-white rounded-xl shadow-2xl max-w-2xl w-full mx-4 max-h-[85vh] overflow-hidden flex flex-col;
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

/* 导出选项 */
.export-options {
  @apply p-6 space-y-4 border-b border-gray-200;
}

.option-group {
  @apply space-y-2;
}

.option-label {
  @apply block text-sm font-medium text-gray-700;
}

.format-options {
  @apply flex gap-2;
}

.format-btn {
  @apply px-4 py-2 border border-gray-300 rounded-lg transition-all;
  @apply hover:bg-gray-50 flex items-center gap-2;
}

.format-btn.active {
  @apply border-purple-500 bg-purple-50 text-purple-600;
}

.method-options {
  @apply space-y-2;
}

.method-option {
  @apply flex items-center gap-2 cursor-pointer;
}

.method-option input[type="radio"] {
  @apply w-4 h-4 text-purple-600;
}

.coming-soon {
  @apply ml-2 text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded;
}

.concurrency-control {
  @apply flex items-center gap-2;
}

.control-label {
  @apply text-sm text-gray-600;
}

.control-select {
  @apply px-3 py-1 border border-gray-300 rounded-lg text-sm;
}

/* 进度显示 */
.export-progress {
  @apply p-6 space-y-4;
}

.progress-header {
  @apply flex items-center justify-between;
}

.progress-title {
  @apply font-medium text-gray-900;
}

.progress-stats {
  @apply text-sm text-gray-600;
}

.progress-bar-wrapper {
  @apply flex items-center gap-3;
}

.progress-bar {
  @apply flex-1 h-2 bg-gray-200 rounded-full overflow-hidden;
}

.progress-fill {
  @apply h-full bg-gradient-to-r from-purple-500 to-purple-600 transition-all duration-300;
}

.progress-percent {
  @apply text-sm font-medium text-gray-700 w-12 text-right;
}

/* 处理列表 */
.processing-list {
  @apply max-h-48 overflow-y-auto space-y-1 p-2 bg-gray-50 rounded-lg;
}

.processing-item {
  @apply flex items-center gap-2 px-3 py-2 rounded-lg transition-all;
}

.processing-item.completed {
  @apply bg-green-50;
}

.processing-item.failed {
  @apply bg-red-50;
}

.processing-item.processing {
  @apply bg-blue-50;
}

.item-icon {
  @apply flex-shrink-0;
}

.item-icon svg {
  @apply text-gray-400;
}

.processing-item.completed .item-icon svg {
  @apply text-green-500;
}

.processing-item.failed .item-icon svg {
  @apply text-red-500;
}

.processing-item.processing .item-icon svg {
  @apply text-blue-500;
}

.item-name {
  @apply flex-1 text-sm text-gray-700 truncate;
}

.item-status {
  @apply text-xs text-gray-500;
}

.error-summary {
  @apply flex items-center gap-2 p-3 bg-red-50 text-red-700 rounded-lg;
}

/* 底部按钮 */
.modal-footer {
  @apply flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200 bg-gray-50;
}

.btn-primary {
  @apply px-5 py-2 bg-purple-600 text-white hover:bg-purple-700 rounded-lg transition-colors font-medium;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
}

.btn-secondary {
  @apply px-5 py-2 text-gray-600 hover:bg-gray-200 rounded-lg transition-colors font-medium;
}

.btn-danger {
  @apply px-5 py-2 bg-red-600 text-white hover:bg-red-700 rounded-lg transition-colors font-medium;
}

/* 动画 */
@keyframes spin {
  to { transform: rotate(360deg); }
}

.animate-spin {
  animation: spin 1s linear infinite;
}
</style>