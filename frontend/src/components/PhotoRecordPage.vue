<template>
  <div class="record-page">
    <!-- 顶部导航栏 -->
    <div class="top-nav">
      <button @click="handleBack" class="back-btn">
        <ArrowLeft class="w-5 h-5" />
        返回
      </button>
      <h1 class="page-title">
        {{ userRole === 'parent' ? '成长记录' : (currentStep === 'select' ? '选择学生' : (props.recordType || '添加记录')) }}
      </h1>
      <div class="nav-space"></div>
    </div>

    <!-- 步骤指示器 (仅教师端显示) -->
    <div class="step-indicator" v-if="!isMobile && userRole === 'teacher'">
      <div class="step" :class="{ active: currentStep === 'select', completed: currentStep === 'edit' }">
        <div class="step-number">1</div>
        <span class="step-label">选择学生</span>
      </div>
      <div class="step-line" :class="{ active: currentStep === 'edit' }"></div>
      <div class="step" :class="{ active: currentStep === 'edit' }">
        <div class="step-number">2</div>
        <span class="step-label">添加记录</span>
      </div>
    </div>

    <!-- 内容区域 -->
    <div class="content-area">
      <!-- 加载状态 -->
      <div v-if="loading && userRole === 'parent'" class="loading-section">
        <Loader class="w-8 h-8 animate-spin text-purple-600" />
        <p class="loading-text">加载中...</p>
      </div>

      <!-- 步骤1：选择学生 -->
      <div v-if="currentStep === 'select'" class="select-student-section">
        <!-- 搜索栏 -->
        <div class="search-section">
          <div class="search-bar">
            <Search class="w-5 h-5 text-gray-400" />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="搜索学生姓名..."
              class="search-input"
            />
          </div>
        </div>

        <!-- 班级选择 -->
        <div class="class-tabs">
          <button
            v-for="cls in classes"
            :key="cls"
            @click="selectedClass = cls"
            :class="['class-tab', { active: selectedClass === cls }]"
          >
            {{ cls }}
          </button>
        </div>

        <!-- 学生列表 -->
        <div class="students-grid">
          <div
            v-for="student in filteredStudents"
            :key="student.id"
            @click="selectStudent(student)"
            class="student-card"
          >
            <div class="student-avatar" :style="{ backgroundColor: getAvatarColor(student.id) }">
              {{ student.name.charAt(0) }}
            </div>
            <p class="student-name">{{ student.name }}</p>
            <p class="student-info">{{ student.age }}</p>
          </div>
        </div>
      </div>

      <!-- 步骤2：编辑记录 -->
      <div v-else-if="currentStep === 'edit' && selectedStudent" class="edit-record-section">
        <!-- 学生信息条 -->
        <div class="selected-student-bar">
          <div class="student-info-display">
            <div class="student-avatar-small" :style="{ backgroundColor: getAvatarColor(selectedStudent.id) }">
              {{ selectedStudent.name.charAt(0) }}
            </div>
            <div>
              <p class="student-name-small">{{ selectedStudent.name }}</p>
              <p class="student-class-small">{{ selectedStudent.class }} · {{ selectedStudent.age }}</p>
            </div>
          </div>
          <!-- 教师端才显示换一个按钮 -->
          <button v-if="userRole === 'teacher'" @click="changeStudent" class="change-btn">
            <RefreshCw class="w-4 h-4" />
            换一个
          </button>
        </div>

        <!-- 记录类型选择 -->
        <div class="record-type-section">
          <label class="section-label">记录类型</label>
          <div class="type-buttons">
            <button
              v-for="type in recordTypes"
              :key="type.value"
              @click="selectedType = type.value"
              :class="['type-btn', { active: selectedType === type.value }]"
            >
              <component :is="type.icon" class="w-4 h-4" />
              {{ type.label }}
            </button>
          </div>
        </div>

        <!-- 文字记录 -->
        <div class="text-record-section">
          <label class="section-label">观察记录</label>
          <textarea
            v-model="recordText"
            placeholder="记录孩子的表现、行为、进步等..."
            class="text-area"
            rows="6"
          />
          <div class="text-tools">
            <button @click="showTemplates = true" class="tool-btn">
              <FileText class="w-4 h-4" />
              使用模板
            </button>
            <button @click="startVoice" class="tool-btn">
              <Mic class="w-4 h-4" />
              语音输入
            </button>
            <span class="char-count">{{ recordText.length }} / 500</span>
          </div>
        </div>

        <!-- 图片上传 -->
        <div class="image-upload-section">
          <label class="section-label">添加照片</label>
          <div class="image-grid">
            <div
              v-for="(image, index) in uploadedImages"
              :key="index"
              class="image-item"
            >
              <img :src="image.url" :alt="`照片${index + 1}`" class="image-preview" />
              <button @click="removeImage(index)" class="remove-image-btn">
                <X class="w-4 h-4" />
              </button>
            </div>
            <label v-if="uploadedImages.length < 9" class="upload-box">
              <input
                type="file"
                multiple
                accept="image/*"
                @change="handleImageUpload"
                class="hidden"
              />
              <Camera class="w-8 h-8 text-gray-400" />
              <span class="upload-text">添加照片</span>
              <span class="upload-hint">最多9张</span>
            </label>
          </div>
        </div>

        <!-- AI 分析 -->
        <div class="ai-analysis-section">
          <div class="ai-header">
            <div class="ai-title">
              <Brain class="w-5 h-5 text-purple-600" />
              <span>AI 智能分析</span>
            </div>
            <button @click="runAnalysis" class="analyze-btn">
              <Sparkles class="w-4 h-4" />
              开始分析
            </button>
          </div>
          <div v-if="aiAnalysis" class="ai-results">
            <div class="ai-result-item">
              <span class="result-label">发展领域：</span>
              <span class="result-value">{{ aiAnalysis.domain }}</span>
            </div>
            <div class="ai-result-item">
              <span class="result-label">能力评估：</span>
              <span class="result-value">{{ aiAnalysis.assessment }}</span>
            </div>
            <div class="ai-result-item">
              <span class="result-label">建议标签：</span>
              <div class="ai-tags">
                <span v-for="tag in aiAnalysis.tags" :key="tag" class="ai-tag">{{ tag }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 保存按钮 -->
        <div class="save-section">
          <button @click="saveRecord" class="save-btn" :disabled="saving">
            <Save v-if="!saving" class="w-5 h-5" />
            <Loader v-else class="w-5 h-5 animate-spin" />
            {{ saving ? '保存中...' : '保存记录' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 模板选择弹窗 -->
    <Transition name="modal">
      <div v-if="showTemplates" class="modal-overlay" @click.self="showTemplates = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">选择记录模板</h3>
            <button @click="showTemplates = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="template-list">
            <div
              v-for="template in templates"
              :key="template.id"
              @click="useTemplate(template)"
              class="template-item"
            >
              <h4 class="template-name">{{ template.name }}</h4>
              <p class="template-preview">{{ template.content }}</p>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  ArrowLeft, Search, Camera, X, FileText, Mic, Brain, Sparkles,
  Save, Heart, Star, Zap, Target, RefreshCw, Loader
} from 'lucide-vue-next'
import recordsAPI from '@/api/records'
import { childrenAPI } from '@/api/children'

const props = defineProps({
  userRole: {
    type: String,
    default: 'teacher'
  },
  isMobile: {
    type: Boolean,
    default: false
  },
  recordType: {
    type: String,
    default: '拍照记录'
  }
})

const emit = defineEmits(['back'])

// 步骤控制 - 家长直接进入编辑，教师需要先选择
const currentStep = ref(props.userRole === 'parent' ? 'edit' : 'select')

// 学生选择相关
const searchQuery = ref('')
const selectedClass = ref('全部')
const selectedStudent = ref(null)
const loading = ref(true) // 加载状态

// 班级和学生数据
const classes = ref(['全部', '大班', '中班', '小班'])
const students = ref([])
const allStudents = ref([]) // 保存所有学生数据

// 加载真实的幼儿数据
const loadChildren = async () => {
  loading.value = true
  try {
    const response = await childrenAPI.getChildren({ limit: 100 })
    const childrenList = response.data?.items || []

    // 转换为组件需要的格式
    allStudents.value = childrenList.map(child => ({
      id: child.id,
      name: child.name,
      age: formatAge(child.age_months),
      class: child.class_name || '未分班',
      gender: child.gender || 'unknown'
    }))

    students.value = allStudents.value

    // 如果是家长，设置为自己的孩子（这里简化处理，选第一个）
    if (props.userRole === 'parent' && allStudents.value.length > 0) {
      selectedStudent.value = allStudents.value[0]
    }
  } catch (error) {
    console.error('加载幼儿数据失败:', error)
    // 使用默认数据
    loadMockStudents()
  } finally {
    loading.value = false
  }
}

// 格式化年龄
const formatAge = (ageMonths) => {
  if (!ageMonths) return '未知'
  const years = Math.floor(ageMonths / 12)
  const months = ageMonths % 12
  return `${years}岁${months}个月`
}

// 加载模拟数据（备用）
const loadMockStudents = () => {
  allStudents.value = [
    { id: 1, name: '小明', age: '5岁3个月', class: '大班1班', gender: 'male' },
    { id: 2, name: '小红', age: '5岁6个月', class: '大班1班', gender: 'female' },
    { id: 3, name: '小刚', age: '5岁1个月', class: '大班1班', gender: 'male' },
    { id: 4, name: '小花', age: '5岁4个月', class: '大班1班', gender: 'female' },
    { id: 5, name: '小强', age: '5岁2个月', class: '大班1班', gender: 'male' },
    { id: 6, name: '小美', age: '5岁5个月', class: '大班1班', gender: 'female' }
  ]
  students.value = allStudents.value

  if (props.userRole === 'parent' && allStudents.value.length > 0) {
    selectedStudent.value = allStudents.value[0]
  }
  loading.value = false
}

// 记录编辑相关
const selectedType = ref('daily')
const recordText = ref('')
const uploadedImages = ref([])
const showTemplates = ref(false)
const aiAnalysis = ref(null)
const saving = ref(false)

// 记录类型 - 根据角色不同显示不同选项
const recordTypes = computed(() => {
  if (props.userRole === 'parent') {
    return [
      { value: 'daily', label: '日常记录', icon: Heart },
      { value: 'milestone', label: '成长里程碑', icon: Star },
      { value: 'activity', label: '活动瞬间', icon: Camera },
      { value: 'achievement', label: '小小成就', icon: Target }
    ]
  } else {
    return [
      { value: 'daily', label: '日常观察', icon: Heart },
      { value: 'milestone', label: '重要进步', icon: Star },
      { value: 'activity', label: '活动表现', icon: Zap },
      { value: 'social', label: '社交互动', icon: Target }
    ]
  }
})

// 模板数据
const templates = ref([
  {
    id: 1,
    name: '日常表现模板',
    content: '今天在{活动}中，表现{表现情况}，能够{具体能力}，与同伴{互动情况}。'
  },
  {
    id: 2,
    name: '学习进步模板',
    content: '{孩子姓名}在{学习领域}方面有了明显进步，能够独立完成{任务内容}，理解能力{评价}。'
  },
  {
    id: 3,
    name: '社交发展模板',
    content: '在与小朋友的互动中，{孩子姓名}表现出{社交特点}，能够主动{社交行为}，情绪{情绪状态}。'
  }
])

// 计算属性
const filteredStudents = computed(() => {
  let filtered = allStudents.value

  // 按班级筛选（改进的逻辑）
  if (selectedClass.value && selectedClass.value !== '全部') {
    filtered = filtered.filter(student => {
      if (!student.class) return false
      return student.class.includes(selectedClass.value)
    })
  }

  // 按搜索词筛选
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(student =>
      student.name.toLowerCase().includes(query)
    )
  }

  return filtered
})

// 方法
const getAvatarColor = (id) => {
  const colors = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A',
    '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1F2'
  ]
  return colors[id % colors.length]
}

const selectStudent = (student) => {
  selectedStudent.value = student
  currentStep.value = 'edit'
}

const changeStudent = () => {
  currentStep.value = 'select'
}

const handleBack = () => {
  // 家长端直接返回
  if (props.userRole === 'parent') {
    emit('back')
    return
  }

  // 教师端根据步骤处理
  if (currentStep.value === 'edit') {
    currentStep.value = 'select'
  } else {
    emit('back')
  }
}

const handleImageUpload = async (event) => {
  const files = Array.from(event.target.files)
  const remaining = 9 - uploadedImages.value.length
  const toUpload = files.slice(0, remaining)

  // 上传每个图片文件
  for (const file of toUpload) {
    try {
      // 直接显示本地预览
      const reader = new FileReader()
      reader.onload = async (e) => {
        const imageData = {
          url: e.target.result,
          name: file.name,
          file: file  // 保存文件对象，用于后续上传
        }
        uploadedImages.value.push(imageData)
      }
      reader.readAsDataURL(file)
    } catch (error) {
      console.error('处理图片失败:', error)
    }
  }
}

const removeImage = (index) => {
  uploadedImages.value.splice(index, 1)
}

const useTemplate = (template) => {
  recordText.value = template.content
  showTemplates.value = false
}

const startVoice = () => {
  alert('语音输入功能开发中...')
}

const runAnalysis = () => {
  // 模拟AI分析
  setTimeout(() => {
    aiAnalysis.value = {
      domain: '语言表达、社交互动',
      assessment: '发展良好，符合年龄特征',
      tags: ['语言流畅', '主动交流', '情绪稳定', '专注力好']
    }
  }, 1000)
}

const saveRecord = async () => {
  if (!recordText.value.trim() && uploadedImages.value.length === 0) {
    alert('请添加记录内容或照片')
    return
  }

  saving.value = true

  try {
    // 先上传图片
    const mediaUrls = []
    for (const img of uploadedImages.value) {
      if (img.file) {
        try {
          const uploadRes = await recordsAPI.uploadMedia(img.file)
          if (uploadRes.data) {
            mediaUrls.push(uploadRes.data)
          }
        } catch (err) {
          console.error('上传图片失败:', err)
        }
      }
    }

    // 准备记录数据
    const formData = new FormData()
    formData.append('child_id', selectedStudent.value.id)
    formData.append('record_type', selectedType.value)
    formData.append('title', `${selectedStudent.value.name}的${getTypeLabel(selectedType.value)}`)
    formData.append('content', recordText.value || '照片记录')
    formData.append('category', getTypeLabel(selectedType.value))
    formData.append('observation_date', new Date().toISOString().split('T')[0])
    formData.append('observation_time', new Date().toTimeString().split(' ')[0])
    formData.append('is_public', 'true')

    // 添加标签
    const tags = aiAnalysis.value?.tags || []
    if (tags.length > 0) {
      formData.append('tags', JSON.stringify(tags))
    }

    // 添加媒体URLs
    if (mediaUrls.length > 0) {
      formData.append('media_urls', JSON.stringify(mediaUrls))
    }

    // 添加AI分析
    if (aiAnalysis.value) {
      formData.append('ai_analysis', JSON.stringify(aiAnalysis.value))
    }

    // 保存记录
    const response = await recordsAPI.createRecord(formData)

    if (response.data) {
      alert('记录保存成功！')
      emit('back', true)  // 传递true表示已保存
    }
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

// 获取类型标签
const getTypeLabel = (type) => {
  const labels = {
    daily: '日常记录',
    milestone: '成长里程碑',
    health: '健康记录',
    skill: '技能发展'
  }
  return labels[type] || '观察记录'
}

// 页面初始化
onMounted(() => {
  loadChildren()
})
</script>

<style scoped>
.record-page {
  @apply fixed inset-0 bg-gray-50 z-50 overflow-y-auto;
}

/* 顶部导航 */
.top-nav {
  @apply bg-white shadow-sm px-4 py-3 flex items-center justify-between;
  @apply sticky top-0 z-20;
}

.back-btn {
  @apply flex items-center gap-2 text-gray-600 hover:text-gray-900;
  @apply px-3 py-2 rounded-lg hover:bg-gray-100 transition-colors;
}

.page-title {
  @apply text-lg font-semibold text-gray-900;
}

.nav-space {
  @apply w-20;
}

/* 步骤指示器 */
.step-indicator {
  @apply flex items-center justify-center py-8 px-4;
}

.step {
  @apply flex flex-col items-center;
}

.step-number {
  @apply w-10 h-10 rounded-full border-2 border-gray-300 bg-white;
  @apply flex items-center justify-center font-semibold text-gray-400;
  @apply transition-all duration-300;
}

.step.active .step-number {
  @apply border-purple-600 bg-purple-600 text-white;
}

.step.completed .step-number {
  @apply border-green-500 bg-green-500 text-white;
}

.step-label {
  @apply text-sm text-gray-600 mt-2;
}

.step.active .step-label {
  @apply text-purple-600 font-medium;
}

.step-line {
  @apply w-24 h-0.5 bg-gray-300 mx-4;
  @apply transition-all duration-300;
}

.step-line.active {
  @apply bg-purple-600;
}

/* 内容区域 */
.content-area {
  @apply max-w-4xl mx-auto px-4 pb-8;
}

/* 加载状态 */
.loading-section {
  @apply flex flex-col items-center justify-center py-20;
}

.loading-text {
  @apply mt-4 text-gray-500 text-sm;
}

/* 选择学生部分 */
.select-student-section {
  @apply space-y-6;
}

.search-section {
  @apply bg-white rounded-xl p-4;
}

.search-bar {
  @apply relative;
}

.search-bar svg {
  @apply absolute left-3 top-1/2 transform -translate-y-1/2;
}

.search-input {
  @apply w-full pl-10 pr-4 py-3 border rounded-lg;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent;
}

.class-tabs {
  @apply flex gap-2 overflow-x-auto pb-2;
}

.class-tab {
  @apply px-4 py-2 rounded-lg font-medium text-gray-600 bg-white;
  @apply hover:bg-purple-50 transition-colors whitespace-nowrap;
}

.class-tab.active {
  @apply bg-purple-600 text-white;
}

.students-grid {
  @apply grid grid-cols-2 md:grid-cols-4 gap-4;
}

.student-card {
  @apply bg-white rounded-xl p-4 cursor-pointer;
  @apply hover:shadow-md hover:scale-105 transition-all;
  @apply flex flex-col items-center;
}

.student-avatar {
  @apply w-16 h-16 rounded-full flex items-center justify-center;
  @apply text-white font-bold text-xl mb-3;
}

.student-name {
  @apply font-medium text-gray-900;
}

.student-info {
  @apply text-xs text-gray-500 mt-1;
}

/* 编辑记录部分 */
.edit-record-section {
  @apply space-y-6;
}

.selected-student-bar {
  @apply bg-white rounded-xl p-4 flex items-center justify-between;
}

.student-info-display {
  @apply flex items-center gap-3;
}

.student-avatar-small {
  @apply w-12 h-12 rounded-full flex items-center justify-center;
  @apply text-white font-bold;
}

.student-name-small {
  @apply font-semibold text-gray-900;
}

.student-class-small {
  @apply text-sm text-gray-500;
}

.change-btn {
  @apply px-3 py-1.5 text-sm text-purple-600 hover:bg-purple-50;
  @apply rounded-lg flex items-center gap-1 transition-colors;
}

/* 记录类型 */
.record-type-section {
  @apply bg-white rounded-xl p-4;
}

.section-label {
  @apply text-sm font-medium text-gray-700 mb-3 block;
}

.type-buttons {
  @apply flex flex-wrap gap-2;
}

.type-btn {
  @apply px-4 py-2 rounded-lg border flex items-center gap-2;
  @apply text-sm font-medium text-gray-600 border-gray-200;
  @apply hover:bg-purple-50 hover:border-purple-300 transition-all;
}

.type-btn.active {
  @apply bg-purple-600 text-white border-purple-600;
}

/* 文字记录 */
.text-record-section {
  @apply bg-white rounded-xl p-4;
}

.text-area {
  @apply w-full p-3 border rounded-lg resize-none;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.text-tools {
  @apply flex items-center justify-between mt-3;
}

.tool-btn {
  @apply px-3 py-1.5 text-sm text-gray-600 hover:bg-gray-100;
  @apply rounded-lg flex items-center gap-2 transition-colors;
}

.char-count {
  @apply text-xs text-gray-400;
}

/* 图片上传 */
.image-upload-section {
  @apply bg-white rounded-xl p-4;
}

.image-grid {
  @apply grid grid-cols-3 gap-3;
}

.image-item {
  @apply relative aspect-square rounded-lg overflow-hidden;
}

.image-preview {
  @apply w-full h-full object-cover;
}

.remove-image-btn {
  @apply absolute top-2 right-2 p-1.5 bg-black/50 text-white rounded-full;
  @apply hover:bg-black/70 transition-colors;
}

.upload-box {
  @apply aspect-square border-2 border-dashed border-gray-300 rounded-lg;
  @apply flex flex-col items-center justify-center cursor-pointer;
  @apply hover:border-purple-400 hover:bg-purple-50 transition-all;
}

.upload-text {
  @apply text-sm text-gray-600 mt-2;
}

.upload-hint {
  @apply text-xs text-gray-400;
}

/* AI分析 */
.ai-analysis-section {
  @apply bg-white rounded-xl p-4;
}

.ai-header {
  @apply flex items-center justify-between mb-4;
}

.ai-title {
  @apply flex items-center gap-2 font-medium text-gray-900;
}

.analyze-btn {
  @apply px-3 py-1.5 bg-purple-100 text-purple-700 rounded-lg;
  @apply hover:bg-purple-200 text-sm font-medium flex items-center gap-2;
  @apply transition-colors;
}

.ai-results {
  @apply bg-purple-50 rounded-lg p-4 space-y-2;
}

.ai-result-item {
  @apply flex items-start gap-2;
}

.result-label {
  @apply text-sm font-medium text-gray-700;
}

.result-value {
  @apply text-sm text-gray-900;
}

.ai-tags {
  @apply flex flex-wrap gap-2;
}

.ai-tag {
  @apply px-2 py-1 bg-purple-100 text-purple-700 rounded text-xs;
}

/* 保存按钮 */
.save-section {
  @apply flex justify-center pt-4;
}

.save-btn {
  @apply px-6 py-3 bg-purple-600 text-white rounded-lg font-medium;
  @apply hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed;
  @apply flex items-center gap-2 transition-colors;
}

/* 模板弹窗 */
.modal-overlay {
  @apply fixed inset-0 bg-black/50 backdrop-blur-sm z-50;
  @apply flex items-center justify-center p-4;
}

.modal-content {
  @apply bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[80vh];
  @apply flex flex-col overflow-hidden;
}

.modal-header {
  @apply flex items-center justify-between p-6 border-b;
}

.modal-title {
  @apply text-xl font-semibold text-gray-900;
}

.modal-close {
  @apply p-2 hover:bg-gray-100 rounded-lg transition-colors;
}

.template-list {
  @apply p-6 space-y-3 overflow-y-auto;
}

.template-item {
  @apply p-4 bg-gray-50 rounded-lg cursor-pointer;
  @apply hover:bg-purple-50 transition-colors;
}

.template-name {
  @apply font-medium text-gray-900 mb-2;
}

.template-preview {
  @apply text-sm text-gray-600;
}

/* 过渡动画 */
.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-from {
  opacity: 0;
}

.modal-enter-to,
.modal-leave-to {
  opacity: 1;
}

.modal-enter-from .modal-content,
.modal-leave-from .modal-content {
  transform: scale(0.9);
}

.modal-enter-to .modal-content,
.modal-leave-to .modal-content {
  transform: scale(1);
}
</style>