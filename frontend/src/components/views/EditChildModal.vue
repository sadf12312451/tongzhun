<template>
  <div v-if="visible" class="edit-child-modal">
    <div class="modal-backdrop" @click="handleCancel"></div>
    <div class="modal-content">
      <div class="modal-header">
        <h3 class="modal-title">编辑幼儿档案</h3>
        <button @click="handleCancel" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <form @submit.prevent="handleSubmit" class="modal-body">
        <!-- 标签页切换 -->
        <div class="tab-header">
          <button
            type="button"
            @click="activeTab = 'basic'"
            :class="['tab-btn', { active: activeTab === 'basic' }]"
          >
            <User class="w-4 h-4" />
            基本信息
          </button>
          <button
            type="button"
            @click="activeTab = 'health'"
            :class="['tab-btn', { active: activeTab === 'health' }]"
          >
            <Heart class="w-4 h-4" />
            健康档案
          </button>
        </div>

        <!-- 基本信息标签页 -->
        <div v-show="activeTab === 'basic'" class="tab-content">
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
        </div>

        <!-- 健康档案标签页 -->
        <div v-show="activeTab === 'health'" class="tab-content">
          <div class="form-section">
            <h4 class="section-title">体格测量</h4>

            <div class="form-grid">
              <div class="form-group">
                <label class="form-label">身高 (cm)</label>
                <input
                  v-model.number="healthData.height"
                  type="number"
                  class="form-input"
                  placeholder="例如: 105.5"
                  step="0.1"
                  min="50"
                  max="150"
                />
              </div>

              <div class="form-group">
                <label class="form-label">体重 (kg)</label>
                <input
                  v-model.number="healthData.weight"
                  type="number"
                  class="form-input"
                  placeholder="例如: 18.5"
                  step="0.1"
                  min="5"
                  max="50"
                />
              </div>

              <div class="form-group">
                <label class="form-label">BMI</label>
                <input
                  :value="calculatedBMI"
                  type="text"
                  class="form-input bg-gray-100"
                  readonly
                />
                <span class="form-hint">{{ bmiStatus }}</span>
              </div>

              <div class="form-group">
                <label class="form-label">头围 (cm)</label>
                <input
                  v-model.number="healthData.head_circumference"
                  type="number"
                  class="form-input"
                  placeholder="例如: 50.5"
                  step="0.1"
                  min="30"
                  max="60"
                />
              </div>
            </div>
          </div>

          <div class="form-section">
            <h4 class="section-title">视力与听力</h4>

            <div class="form-grid">
              <div class="form-group">
                <label class="form-label">左眼视力</label>
                <input
                  v-model.number="healthData.vision_left"
                  type="number"
                  class="form-input"
                  placeholder="例如: 1.0"
                  step="0.1"
                  min="0"
                  max="2"
                />
              </div>

              <div class="form-group">
                <label class="form-label">右眼视力</label>
                <input
                  v-model.number="healthData.vision_right"
                  type="number"
                  class="form-input"
                  placeholder="例如: 1.0"
                  step="0.1"
                  min="0"
                  max="2"
                />
              </div>

              <div class="form-group">
                <label class="form-label">左耳听力</label>
                <select v-model="healthData.hearing_left" class="form-select">
                  <option value="">未检查</option>
                  <option value="normal">正常</option>
                  <option value="mild">轻度异常</option>
                  <option value="moderate">中度异常</option>
                  <option value="severe">重度异常</option>
                </select>
              </div>

              <div class="form-group">
                <label class="form-label">右耳听力</label>
                <select v-model="healthData.hearing_right" class="form-select">
                  <option value="">未检查</option>
                  <option value="normal">正常</option>
                  <option value="mild">轻度异常</option>
                  <option value="moderate">中度异常</option>
                  <option value="severe">重度异常</option>
                </select>
              </div>
            </div>
          </div>

          <div class="form-section">
            <h4 class="section-title">血型与过敏</h4>

            <div class="form-grid">
              <div class="form-group">
                <label class="form-label">血型</label>
                <select v-model="healthData.blood_type" class="form-select">
                  <option value="">未知</option>
                  <option value="A">A型</option>
                  <option value="B">B型</option>
                  <option value="AB">AB型</option>
                  <option value="O">O型</option>
                </select>
              </div>

              <div class="form-group">
                <label class="form-label">记录日期</label>
                <input
                  v-model="healthData.record_date"
                  type="date"
                  class="form-input"
                  :max="today"
                />
              </div>
            </div>

            <div class="form-group mt-4">
              <label class="form-label">过敏史</label>
              <textarea
                v-model="healthData.allergies"
                class="form-textarea"
                placeholder="请描述过敏情况，如：花粉过敏、海鲜过敏等"
                rows="2"
                maxlength="500"
              ></textarea>
            </div>

            <div class="form-group">
              <label class="form-label">健康备注</label>
              <textarea
                v-model="healthData.notes"
                class="form-textarea"
                placeholder="其他健康相关备注"
                rows="2"
                maxlength="500"
              ></textarea>
            </div>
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
          <span v-else>保存修改</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { X, AlertCircle, Loader2, User, Heart } from 'lucide-vue-next'
import { childrenAPI } from '@/api/children'
import { classesAPI } from '@/api/classes'
import request from '@/utils/request'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  childId: {
    type: [Number, String],
    default: null
  }
})

// Emits
const emit = defineEmits(['close', 'success'])

// 状态
const loading = ref(false)
const errorMessage = ref('')
const classes = ref([])
const activeTab = ref('basic')

// 基本信息表单数据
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

// 健康档案数据
const healthData = ref({
  record_date: '',
  height: null,
  weight: null,
  head_circumference: null,
  vision_left: null,
  vision_right: null,
  hearing_left: '',
  hearing_right: '',
  blood_type: '',
  allergies: '',
  notes: ''
})

// 计算属性
const today = computed(() => {
  return new Date().toISOString().split('T')[0]
})

const maxBirthDate = computed(() => {
  const date = new Date()
  date.setFullYear(date.getFullYear() - 2)
  return date.toISOString().split('T')[0]
})

const minBirthDate = computed(() => {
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

const calculatedBMI = computed(() => {
  if (!healthData.value.height || !healthData.value.weight) return '--'
  const heightM = healthData.value.height / 100
  const bmi = healthData.value.weight / (heightM * heightM)
  return bmi.toFixed(1)
})

const bmiStatus = computed(() => {
  const bmi = parseFloat(calculatedBMI.value)
  if (isNaN(bmi)) return ''
  if (bmi < 14) return '偏瘦'
  if (bmi < 17) return '正常'
  if (bmi < 19) return '偏胖'
  return '肥胖'
})

// 监听visible变化
watch(() => props.visible, async (newVal) => {
  if (newVal) {
    activeTab.value = 'basic'
    errorMessage.value = ''
    await loadClasses()
    if (props.childId) {
      await loadChildData()
    }
  }
})

// 方法
const loadClasses = async () => {
  try {
    const response = await classesAPI.getClasses({ is_active: true })
    classes.value = response.data?.items || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
    classes.value = []
  }
}

const loadChildData = async () => {
  try {
    // 加载基本信息
    const childResp = await childrenAPI.getChild(props.childId)
    const childData = childResp.data

    formData.value = {
      name: childData.name || '',
      gender: childData.gender || '',
      birth_date: childData.birth_date || '',
      class_id: childData.class_id || null,
      enrollment_date: childData.enrollment_date || '',
      graduation_date: childData.graduation_date || null,
      health_status: childData.health_status || 'healthy',
      development_status: childData.development_status || 'normal',
      avatar: childData.avatar || null,
      address: childData.address || '',
      notes: childData.notes || '',
      is_active: childData.is_active !== false
    }

    // 加载最新健康记录
    try {
      const healthResp = await request({
        url: `/api/health-records/child/${props.childId}/latest`,
        method: 'get'
      })

      if (healthResp.data) {
        healthData.value = {
          record_date: healthResp.data.record_date || today.value,
          height: healthResp.data.height || null,
          weight: healthResp.data.weight || null,
          head_circumference: healthResp.data.head_circumference || null,
          vision_left: healthResp.data.vision_left || null,
          vision_right: healthResp.data.vision_right || null,
          hearing_left: healthResp.data.hearing_left || '',
          hearing_right: healthResp.data.hearing_right || '',
          blood_type: healthResp.data.blood_type || '',
          allergies: healthResp.data.allergies || '',
          notes: healthResp.data.notes || ''
        }
      } else {
        resetHealthData()
      }
    } catch (error) {
      console.log('暂无健康记录')
      resetHealthData()
    }

    console.log('加载幼儿数据成功')
  } catch (error) {
    console.error('加载幼儿数据失败:', error)
    errorMessage.value = '加载数据失败，请重试'
  }
}

const resetHealthData = () => {
  healthData.value = {
    record_date: today.value,
    height: null,
    weight: null,
    head_circumference: null,
    vision_left: null,
    vision_right: null,
    hearing_left: '',
    hearing_right: '',
    blood_type: '',
    allergies: '',
    notes: ''
  }
}

const handleSubmit = async () => {
  // 验证必填字段
  if (!formData.value.name || !formData.value.gender || !formData.value.birth_date) {
    errorMessage.value = '请填写所有必填字段'
    activeTab.value = 'basic'
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    // 1. 更新基本信息
    const submitData = {
      ...formData.value,
      class_id: formData.value.class_id ? Number(formData.value.class_id) : null
    }

    await childrenAPI.updateChild(props.childId, submitData)
    console.log('更新基本信息成功')

    // 2. 保存健康记录（如果有数据）
    const hasHealthData = healthData.value.height || healthData.value.weight ||
      healthData.value.vision_left || healthData.value.vision_right ||
      healthData.value.blood_type || healthData.value.allergies

    if (hasHealthData) {
      const healthSubmitData = {
        child_id: props.childId,
        record_date: healthData.value.record_date || today.value,
        height: healthData.value.height || null,
        weight: healthData.value.weight || null,
        bmi: calculatedBMI.value !== '--' ? parseFloat(calculatedBMI.value) : null,
        head_circumference: healthData.value.head_circumference || null,
        vision_left: healthData.value.vision_left || null,
        vision_right: healthData.value.vision_right || null,
        hearing_left: healthData.value.hearing_left || null,
        hearing_right: healthData.value.hearing_right || null,
        blood_type: healthData.value.blood_type || null,
        allergies: healthData.value.allergies || null,
        notes: healthData.value.notes || null
      }

      await request({
        url: '/api/health-records',
        method: 'post',
        data: healthSubmitData
      })
      console.log('保存健康记录成功')
    }

    // 触发成功事件
    emit('success', { id: props.childId, ...submitData })

    // 关闭弹窗
    emit('close')

    // 显示成功提示
    alert(`成功更新幼儿档案：${formData.value.name}`)

  } catch (error) {
    console.error('更新失败:', error)
    errorMessage.value = error.response?.data?.message || error.message || '更新失败，请重试'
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
.edit-child-modal {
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

/* 标签页 */
.tab-header {
  @apply flex gap-2 mb-4 pb-3 border-b border-gray-200;
}

.tab-btn {
  @apply px-4 py-2 rounded-lg flex items-center gap-2 text-sm font-medium transition-colors;
  @apply text-gray-600 hover:bg-gray-100;
}

.tab-btn.active {
  @apply bg-purple-100 text-purple-700;
}

.tab-content {
  @apply space-y-4;
}

/* 表单部分 */
.form-section {
  @apply mb-4;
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
  @apply flex items-center gap-2 p-3 bg-red-50 text-red-700 rounded-lg text-sm mt-4;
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
