<template>
  <div v-if="visible" class="add-child-modal">
    <div class="modal-backdrop" @click="handleCancel"></div>
    <div class="modal-content">
      <div class="modal-header">
        <h3 class="modal-title">添加幼儿档案</h3>
        <button @click="handleCancel" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <form @submit.prevent="handleSubmit" class="modal-body">
        <!-- 基本信息 -->
        <div class="form-section">
          <h4 class="section-title">基本信息</h4>

          <div class="form-grid">
            <div class="form-group">
              <label class="form-label required">姓名</label>
              <input
                v-model="formData.name"
                type="text"
                class="form-input"
                placeholder="请输入姓名"
                required
                maxlength="50"
              />
            </div>

            <div class="form-group">
              <label class="form-label required">性别</label>
              <select v-model="formData.gender" class="form-select" required>
                <option value="">请选择</option>
                <option value="male">男</option>
                <option value="female">女</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label required">出生日期</label>
              <input
                v-model="formData.birth_date"
                type="date"
                class="form-input"
                required
                :max="maxBirthDate"
                :min="minBirthDate"
              />
              <span v-if="calculatedAge" class="form-hint">
                年龄：{{ calculatedAge }}
              </span>
            </div>

            <div class="form-group">
              <label class="form-label">所在班级</label>
              <select v-model="formData.class_id" class="form-select">
                <option :value="null">暂不分配</option>
                <option v-for="cls in classes" :key="cls.id" :value="cls.id">
                  {{ cls.name }} ({{ cls.current_count || 0 }}/{{ cls.capacity || 30 }}人)
                </option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">入园日期</label>
              <input
                v-model="formData.enrollment_date"
                type="date"
                class="form-input"
                :max="today"
              />
            </div>

            <div class="form-group">
              <label class="form-label">家庭住址</label>
              <input
                v-model="formData.address"
                type="text"
                class="form-input"
                placeholder="请输入家庭住址"
                maxlength="200"
              />
            </div>
          </div>
        </div>

        <!-- 状态信息 -->
        <div class="form-section">
          <h4 class="section-title">状态信息</h4>

          <div class="form-grid">
            <div class="form-group">
              <label class="form-label">健康状态</label>
              <select v-model="formData.health_status" class="form-select">
                <option value="healthy">健康</option>
                <option value="attention">需关注</option>
                <option value="special">特殊关照</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">发展状态</label>
              <select v-model="formData.development_status" class="form-select">
                <option value="excellent">优秀</option>
                <option value="normal">正常</option>
                <option value="attention">需关注</option>
              </select>
            </div>
          </div>
        </div>

        <!-- 备注信息 -->
        <div class="form-section">
          <h4 class="section-title">备注信息</h4>

          <div class="form-group">
            <label class="form-label">备注</label>
            <textarea
              v-model="formData.notes"
              class="form-textarea"
              placeholder="请输入备注信息（如过敏史、特殊需求等）"
              rows="3"
              maxlength="500"
            ></textarea>
            <span class="char-count">{{ formData.notes?.length || 0 }}/500</span>
          </div>
        </div>

        <!-- 错误提示 -->
        <div v-if="errorMessage" class="error-message">
          <AlertCircle class="w-4 h-4" />
          {{ errorMessage }}
        </div>
      </form>

      <!-- 底部按钮 -->
      <div class="modal-footer">
        <button @click="handleCancel" class="btn-cancel" :disabled="loading">
          取消
        </button>
        <button @click="handleSubmit" class="btn-submit" :disabled="loading">
          <Loader2 v-if="loading" class="w-4 h-4 animate-spin" />
          <span v-else>确认添加</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { X, AlertCircle, Loader2 } from 'lucide-vue-next'
import { childrenAPI } from '@/api/children'
import { classesAPI } from '@/api/classes'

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
const loading = ref(false)
const errorMessage = ref('')
const classes = ref([])

// 表单数据
const formData = ref({
  name: '',
  gender: '',
  birth_date: '',
  class_id: null,
  enrollment_date: '',
  graduation_date: null,
  health_status: 'healthy',
  development_status: 'normal',
  avatar: null,
  address: '',
  notes: '',
  is_active: true
})

// 计算属性
const today = computed(() => {
  return new Date().toISOString().split('T')[0]
})

const maxBirthDate = computed(() => {
  // 最小年龄2岁
  const date = new Date()
  date.setFullYear(date.getFullYear() - 2)
  return date.toISOString().split('T')[0]
})

const minBirthDate = computed(() => {
  // 最大年龄7岁
  const date = new Date()
  date.setFullYear(date.getFullYear() - 7)
  return date.toISOString().split('T')[0]
})

const calculatedAge = computed(() => {
  if (!formData.value.birth_date) return ''

  const birthDate = new Date(formData.value.birth_date)
  const today = new Date()

  const years = today.getFullYear() - birthDate.getFullYear()
  const months = today.getMonth() - birthDate.getMonth()

  let ageYears = years
  let ageMonths = months

  if (months < 0) {
    ageYears--
    ageMonths += 12
  }

  if (today.getDate() < birthDate.getDate()) {
    ageMonths--
    if (ageMonths < 0) {
      ageYears--
      ageMonths += 12
    }
  }

  return `${ageYears}岁${ageMonths}个月`
})

// 监听visible变化，重置表单
watch(() => props.visible, (newVal) => {
  if (newVal) {
    resetForm()
    loadClasses()
  }
})

// 方法
const resetForm = () => {
  formData.value = {
    name: '',
    gender: '',
    birth_date: '',
    class_id: null,
    enrollment_date: today.value, // 默认今天入园
    graduation_date: null,
    health_status: 'healthy',
    development_status: 'normal',
    avatar: null,
    address: '',
    notes: '',
    is_active: true
  }
  errorMessage.value = ''
}

const loadClasses = async () => {
  try {
    const response = await classesAPI.getClasses({ is_active: true })
    // 修复：从 response.data.items 获取班级列表
    classes.value = response.data?.items || []
    console.log('✅ 加载班级列表成功:', classes.value.length, '个班级')
    console.log('班级数据示例:', classes.value[0])
  } catch (error) {
    console.error('❌ 加载班级列表失败:', error)
    classes.value = []
  }
}

const handleSubmit = async () => {
  // 验证必填字段
  if (!formData.value.name || !formData.value.gender || !formData.value.birth_date) {
    errorMessage.value = '请填写所有必填字段'
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    // 准备提交数据
    const submitData = {
      ...formData.value,
      // 确保class_id是数字或null
      class_id: formData.value.class_id ? Number(formData.value.class_id) : null
    }

    // 调用API创建儿童
    const response = await childrenAPI.createChild(submitData)

    console.log('✅ 创建儿童成功:', response.data)

    // 触发成功事件
    emit('success', response.data)

    // 关闭弹窗
    emit('close')

    // 显示成功提示
    alert(`成功添加幼儿档案：${response.data.name}`)

  } catch (error) {
    console.error('❌ 创建儿童失败:', error)
    errorMessage.value = error.response?.data?.message || error.message || '添加失败，请重试'
  } finally {
    loading.value = false
  }
}

const handleCancel = () => {
  if (loading.value) return
  emit('close')
}
</script>

<style scoped>
.add-child-modal {
  @apply fixed inset-0 z-50 flex items-center justify-center p-4;
}

.modal-backdrop {
  @apply absolute inset-0 bg-black bg-opacity-50;
}

.modal-content {
  @apply relative bg-white rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-hidden flex flex-col;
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

.modal-body {
  @apply flex-1 overflow-y-auto px-6 py-4;
}

/* 表单部分 */
.form-section {
  @apply mb-6;
}

.section-title {
  @apply text-sm font-semibold text-gray-700 mb-3 pb-2 border-b border-gray-100;
}

.form-grid {
  @apply grid grid-cols-1 md:grid-cols-2 gap-4;
}

.form-group {
  @apply space-y-1;
}

.form-label {
  @apply block text-sm font-medium text-gray-700;
}

.form-label.required::after {
  content: ' *';
  @apply text-red-500;
}

.form-input,
.form-select,
.form-textarea {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg text-sm;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent;
  @apply transition-colors;
}

.form-select {
  @apply bg-white;
}

.form-textarea {
  @apply resize-none;
}

.form-hint {
  @apply text-xs text-gray-500 mt-1 block;
}

.char-count {
  @apply text-xs text-gray-400 float-right mt-1;
}

/* 错误提示 */
.error-message {
  @apply flex items-center gap-2 p-3 bg-red-50 text-red-700 rounded-lg text-sm;
}

/* 底部按钮 */
.modal-footer {
  @apply flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200 bg-gray-50;
}

.btn-cancel {
  @apply px-5 py-2 text-gray-600 hover:bg-gray-200 rounded-lg transition-colors font-medium;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
}

.btn-submit {
  @apply px-5 py-2 bg-purple-600 text-white hover:bg-purple-700 rounded-lg transition-colors font-medium;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
  @apply flex items-center gap-2;
}

/* 动画 */
@keyframes spin {
  to { transform: rotate(360deg); }
}

.animate-spin {
  animation: spin 1s linear infinite;
}
</style>