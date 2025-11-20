<template>
  <Transition name="dialog">
    <div v-if="visible" class="dialog-overlay" @click.self="handleCancel">
      <div class="dialog-container">
        <!-- 图标 -->
        <div :class="['dialog-icon', iconClass]">
          <AlertTriangle v-if="type === 'warning'" class="w-6 h-6" />
          <Trash2 v-if="type === 'danger'" class="w-6 h-6" />
          <Info v-if="type === 'info'" class="w-6 h-6" />
          <CheckCircle v-if="type === 'success'" class="w-6 h-6" />
        </div>

        <!-- 标题 -->
        <h3 class="dialog-title">{{ title }}</h3>

        <!-- 消息内容 -->
        <div class="dialog-message">
          <p v-for="(line, index) in messageLines" :key="index" :class="{ 'warning-text': line.includes('⚠️') }">
            {{ line }}
          </p>
        </div>

        <!-- 额外选项（如软删除/永久删除选择） -->
        <div v-if="showOptions" class="dialog-options">
          <label class="option-item">
            <input
              type="radio"
              v-model="selectedOption"
              value="soft"
              class="option-radio"
            />
            <div class="option-content">
              <span class="option-title">标记为离园（推荐）</span>
              <span class="option-desc">档案将被保留，可以随时恢复</span>
            </div>
          </label>
          <label class="option-item">
            <input
              type="radio"
              v-model="selectedOption"
              value="permanent"
              class="option-radio"
            />
            <div class="option-content">
              <span class="option-title">永久删除</span>
              <span class="option-desc">⚠️ 不可恢复，所有数据将被永久删除</span>
            </div>
          </label>
        </div>

        <!-- 按钮 -->
        <div class="dialog-actions">
          <button @click="handleCancel" class="btn-cancel">
            {{ cancelText }}
          </button>
          <button @click="handleConfirm" :class="['btn-confirm', confirmButtonClass]">
            {{ confirmText }}
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue'
import { AlertTriangle, Trash2, Info, CheckCircle } from 'lucide-vue-next'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    required: true
  },
  title: {
    type: String,
    default: '确认操作'
  },
  message: {
    type: String,
    default: '确定要执行此操作吗？'
  },
  type: {
    type: String,
    default: 'warning', // warning, danger, info, success
    validator: (value) => ['warning', 'danger', 'info', 'success'].includes(value)
  },
  confirmText: {
    type: String,
    default: '确认'
  },
  cancelText: {
    type: String,
    default: '取消'
  },
  showOptions: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['confirm', 'cancel'])

// 状态
const selectedOption = ref('soft')

// 计算属性
const messageLines = computed(() => {
  return props.message.split('\n').filter(line => line.trim())
})

const iconClass = computed(() => {
  const classes = {
    warning: 'icon-warning',
    danger: 'icon-danger',
    info: 'icon-info',
    success: 'icon-success'
  }
  return classes[props.type] || 'icon-warning'
})

const confirmButtonClass = computed(() => {
  const classes = {
    warning: 'btn-warning',
    danger: 'btn-danger',
    info: 'btn-info',
    success: 'btn-success'
  }
  return classes[props.type] || 'btn-warning'
})

// 方法
const handleConfirm = () => {
  emit('confirm', props.showOptions ? selectedOption.value : true)
  selectedOption.value = 'soft' // 重置选项
}

const handleCancel = () => {
  emit('cancel')
  selectedOption.value = 'soft' // 重置选项
}
</script>

<style scoped>
/* 过渡动画 */
.dialog-enter-active, .dialog-leave-active {
  transition: all 0.3s ease;
}

.dialog-enter-from, .dialog-leave-to {
  opacity: 0;
}

.dialog-enter-from .dialog-container,
.dialog-leave-to .dialog-container {
  transform: scale(0.9);
}

/* 遮罩层 */
.dialog-overlay {
  @apply fixed inset-0 bg-black bg-opacity-50 z-50;
  @apply flex items-center justify-center p-4;
}

/* 对话框容器 */
.dialog-container {
  @apply bg-white rounded-xl shadow-xl;
  @apply w-full max-w-md;
  @apply p-6 space-y-4;
  @apply transform transition-all;
}

/* 图标 */
.dialog-icon {
  @apply w-12 h-12 rounded-full mx-auto;
  @apply flex items-center justify-center;
}

.icon-warning {
  @apply bg-orange-100 text-orange-600;
}

.icon-danger {
  @apply bg-red-100 text-red-600;
}

.icon-info {
  @apply bg-blue-100 text-blue-600;
}

.icon-success {
  @apply bg-green-100 text-green-600;
}

/* 标题 */
.dialog-title {
  @apply text-lg font-semibold text-gray-900 text-center;
}

/* 消息 */
.dialog-message {
  @apply text-sm text-gray-600 text-center space-y-1;
}

.warning-text {
  @apply text-red-600 font-medium;
}

/* 选项 */
.dialog-options {
  @apply space-y-2 border-t border-b border-gray-100 py-3;
}

.option-item {
  @apply flex items-start space-x-3 p-2 rounded-lg cursor-pointer;
  @apply hover:bg-gray-50 transition-colors;
}

.option-radio {
  @apply mt-1;
}

.option-content {
  @apply flex-1 space-y-0.5;
}

.option-title {
  @apply block text-sm font-medium text-gray-900;
}

.option-desc {
  @apply block text-xs text-gray-500;
}

/* 按钮 */
.dialog-actions {
  @apply flex space-x-3;
}

.btn-cancel {
  @apply flex-1 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg;
  @apply hover:bg-gray-200 active:scale-95 transition-all;
  @apply font-medium text-sm;
}

.btn-confirm {
  @apply flex-1 px-4 py-2 text-white rounded-lg;
  @apply hover:opacity-90 active:scale-95 transition-all;
  @apply font-medium text-sm;
}

.btn-warning {
  @apply bg-orange-600;
}

.btn-danger {
  @apply bg-red-600;
}

.btn-info {
  @apply bg-blue-600;
}

.btn-success {
  @apply bg-green-600;
}

/* 响应式 */
@media (max-width: 640px) {
  .dialog-container {
    @apply max-w-xs;
  }
}
</style>