<template>
  <div v-if="visible && child" class="child-detail-modal">
    <div class="modal-backdrop" @click="handleClose"></div>
    <div class="modal-content">
      <!-- 头部 -->
      <div class="modal-header">
        <h3 class="modal-title">幼儿详细信息</h3>
        <button @click="handleClose" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- 内容 -->
      <div class="modal-body">
        <!-- 基本信息卡片 -->
        <div class="info-card">
          <div class="card-header">
            <User class="w-5 h-5 text-purple-600" />
            <h4 class="card-title">基本信息</h4>
          </div>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">姓名</span>
              <span class="info-value">{{ child.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">性别</span>
              <span class="info-value">{{ child.gender === 'male' ? '男' : '女' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">出生日期</span>
              <span class="info-value">{{ formatDate(child.birth_date) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">年龄</span>
              <span class="info-value">{{ child.age || calculateAge(child.birth_date) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">班级</span>
              <span class="info-value">{{ child.class_name || '未分配' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">入园日期</span>
              <span class="info-value">{{ formatDate(child.enrollment_date) || '未记录' }}</span>
            </div>
          </div>
        </div>

        <!-- 健康与发展状态 -->
        <div class="info-card">
          <div class="card-header">
            <Heart class="w-5 h-5 text-red-500" />
            <h4 class="card-title">健康与发展</h4>
          </div>
          <div class="status-grid">
            <div class="status-item">
              <span class="status-label">健康状态</span>
              <span :class="['status-badge', getHealthClass(child.health_status)]">
                {{ getHealthLabel(child.health_status) }}
              </span>
            </div>
            <div class="status-item">
              <span class="status-label">发展状态</span>
              <span :class="['status-badge', getDevelopmentClass(child.development_status)]">
                {{ getDevelopmentLabel(child.development_status) }}
              </span>
            </div>
          </div>

          <!-- 健康档案数据 -->
          <div v-if="healthRecord" class="health-record-section">
            <div class="health-record-title">体检数据</div>
            <div class="health-record-grid">
              <div class="health-record-item">
                <span class="health-record-label">身高</span>
                <span class="health-record-value">{{ healthRecord.height || '--' }} cm</span>
              </div>
              <div class="health-record-item">
                <span class="health-record-label">体重</span>
                <span class="health-record-value">{{ healthRecord.weight || '--' }} kg</span>
              </div>
              <div class="health-record-item">
                <span class="health-record-label">BMI</span>
                <span class="health-record-value">{{ healthRecord.bmi || '--' }}</span>
              </div>
              <div class="health-record-item" v-if="healthRecord.blood_type">
                <span class="health-record-label">血型</span>
                <span class="health-record-value">{{ healthRecord.blood_type }}型</span>
              </div>
              <div class="health-record-item" v-if="healthRecord.vision_left || healthRecord.vision_right">
                <span class="health-record-label">视力</span>
                <span class="health-record-value">
                  左{{ healthRecord.vision_left || '--' }} / 右{{ healthRecord.vision_right || '--' }}
                </span>
              </div>
              <div class="health-record-item" v-if="healthRecord.record_date">
                <span class="health-record-label">记录日期</span>
                <span class="health-record-value">{{ formatDate(healthRecord.record_date) }}</span>
              </div>
            </div>
            <div v-if="healthRecord.allergies" class="health-record-allergies">
              <span class="health-record-label">过敏史：</span>
              <span class="health-record-value">{{ healthRecord.allergies }}</span>
            </div>
          </div>
          <div v-else class="no-health-record">
            <span class="text-gray-400 text-sm">暂无体检数据</span>
          </div>
        </div>

        <!-- 最新评估数据 -->
        <div class="info-card" v-if="latestAssessment">
          <div class="card-header">
            <TrendingUp class="w-5 h-5 text-green-600" />
            <h4 class="card-title">最新评估</h4>
            <span class="assessment-date">{{ formatDate(latestAssessment.assessment_date) }}</span>
          </div>
          <div class="assessment-scores">
            <div class="score-item">
              <span class="score-label">健康</span>
              <div class="score-bar">
                <div class="score-fill" :style="{width: (latestAssessment.health_score * 20) + '%'}"></div>
              </div>
              <span class="score-value">{{ latestAssessment.health_score || 0 }}/5</span>
            </div>
            <div class="score-item">
              <span class="score-label">语言</span>
              <div class="score-bar">
                <div class="score-fill" :style="{width: (latestAssessment.language_score * 20) + '%'}"></div>
              </div>
              <span class="score-value">{{ latestAssessment.language_score || 0 }}/5</span>
            </div>
            <div class="score-item">
              <span class="score-label">社会</span>
              <div class="score-bar">
                <div class="score-fill" :style="{width: (latestAssessment.social_score * 20) + '%'}"></div>
              </div>
              <span class="score-value">{{ latestAssessment.social_score || 0 }}/5</span>
            </div>
            <div class="score-item">
              <span class="score-label">科学</span>
              <div class="score-bar">
                <div class="score-fill" :style="{width: (latestAssessment.science_score * 20) + '%'}"></div>
              </div>
              <span class="score-value">{{ latestAssessment.science_score || 0 }}/5</span>
            </div>
            <div class="score-item">
              <span class="score-label">艺术</span>
              <div class="score-bar">
                <div class="score-fill" :style="{width: (latestAssessment.art_score * 20) + '%'}"></div>
              </div>
              <span class="score-value">{{ latestAssessment.art_score || 0 }}/5</span>
            </div>
          </div>
          <div class="overall-score">
            <span class="overall-label">综合评分：</span>
            <span class="overall-value">{{ latestAssessment.overall_score || 0 }}</span>
          </div>
        </div>

        <!-- 联系信息 -->
        <div class="info-card">
          <div class="card-header">
            <MapPin class="w-5 h-5 text-blue-600" />
            <h4 class="card-title">联系信息</h4>
          </div>
          <div class="contact-info">
            <div class="contact-item">
              <span class="contact-label">家庭住址</span>
              <span class="contact-value">{{ child.address || '未填写' }}</span>
            </div>
          </div>
        </div>

        <!-- 备注 -->
        <div class="info-card" v-if="child.notes">
          <div class="card-header">
            <FileText class="w-5 h-5 text-orange-600" />
            <h4 class="card-title">备注信息</h4>
          </div>
          <p class="notes-content">{{ child.notes }}</p>
        </div>

        <!-- 历史记录 -->
        <div class="info-card">
          <div class="card-header">
            <History class="w-5 h-5 text-purple-600" />
            <h4 class="card-title">历史记录</h4>
          </div>
          <div class="history-stats">
            <div class="stat-item">
              <span class="stat-number">{{ assessmentCount }}</span>
              <span class="stat-label">评估次数</span>
            </div>
            <div class="stat-item">
              <span class="stat-number">{{ reportCount }}</span>
              <span class="stat-label">生成报告</span>
            </div>
            <div class="stat-item">
              <span class="stat-number">{{ daysSinceEnrollment }}</span>
              <span class="stat-label">在园天数</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部操作 -->
      <div class="modal-footer">
        <button @click="handleEdit" class="btn-action">
          <Edit class="w-4 h-4" />
          编辑档案
        </button>
        <button @click="handleAssess" class="btn-action primary">
          <ClipboardCheck class="w-4 h-4" />
          创建评估
        </button>
        <button @click="handleReport" class="btn-action success" :disabled="!latestAssessment">
          <FileText class="w-4 h-4" />
          生成报告
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import {
  X, User, Heart, TrendingUp, MapPin, FileText, History,
  Edit, ClipboardCheck
} from 'lucide-vue-next'
import { childrenAPI, assessmentAPI } from '@/api/children'
import { reportsAPI } from '@/api/reports'
import request from '@/utils/request'
import { useRouter } from 'vue-router'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  childId: {
    type: [Number, String],
    required: true
  }
})

// Emits
const emit = defineEmits(['close', 'edit', 'assess', 'report'])

// Router
const router = useRouter()

// 状态
const child = ref(null)
const latestAssessment = ref(null)
const healthRecord = ref(null)
const assessmentCount = ref(0)
const reportCount = ref(0)

// 计算属性
const daysSinceEnrollment = computed(() => {
  if (!child.value?.enrollment_date) return 0
  const enrollDate = new Date(child.value.enrollment_date)
  const today = new Date()
  const diffTime = Math.abs(today - enrollDate)
  return Math.ceil(diffTime / (1000 * 60 * 60 * 24))
})

// 监听
watch(() => props.visible, async (newVal) => {
  if (newVal && props.childId) {
    await loadChildDetail()
  }
})

// 方法
const loadChildDetail = async () => {
  try {
    // 获取儿童详情
    const childResp = await childrenAPI.getChild(props.childId)
    child.value = childResp.data

    // 获取最新评估
    try {
      const assessResp = await assessmentAPI.getLatestAssessment(props.childId)
      if (assessResp.data && assessResp.data.length > 0) {
        latestAssessment.value = assessResp.data[0]
      }
    } catch (error) {
      console.log('暂无评估记录')
      latestAssessment.value = null
    }

    // 获取最新健康记录
    try {
      const healthResp = await request({
        url: `/api/health-records/child/${props.childId}/latest`,
        method: 'get'
      })
      healthRecord.value = healthResp.data
      console.log('加载健康记录成功:', healthResp.data)
    } catch (error) {
      console.log('暂无健康记录')
      healthRecord.value = null
    }

    // TODO: 获取统计数据（评估次数、报告数量等）
    assessmentCount.value = latestAssessment.value ? 1 : 0
    reportCount.value = 0

  } catch (error) {
    console.error('加载儿童详情失败:', error)
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const calculateAge = (birthDate) => {
  if (!birthDate) return '未知'
  const birth = new Date(birthDate)
  const today = new Date()

  let years = today.getFullYear() - birth.getFullYear()
  let months = today.getMonth() - birth.getMonth()

  if (months < 0) {
    years--
    months += 12
  }

  if (today.getDate() < birth.getDate()) {
    months--
    if (months < 0) {
      years--
      months += 12
    }
  }

  return `${years}岁${months}个月`
}

const getHealthClass = (status) => {
  const classes = {
    'healthy': 'badge-green',
    'attention': 'badge-yellow',
    'special': 'badge-red'
  }
  return classes[status] || 'badge-gray'
}

const getHealthLabel = (status) => {
  const labels = {
    'healthy': '健康',
    'attention': '需关注',
    'special': '特殊关照'
  }
  return labels[status] || '未知'
}

const getDevelopmentClass = (status) => {
  const classes = {
    'excellent': 'badge-green',
    'normal': 'badge-blue',
    'attention': 'badge-yellow'
  }
  return classes[status] || 'badge-gray'
}

const getDevelopmentLabel = (status) => {
  const labels = {
    'excellent': '优秀',
    'normal': '正常',
    'attention': '需关注'
  }
  return labels[status] || '未知'
}

const handleClose = () => {
  emit('close')
}

const handleEdit = () => {
  emit('edit', child.value)
}

const handleAssess = () => {
  emit('assess', child.value)
  router.push(`/assessment/new?child_id=${child.value.id}`)
  handleClose()
}

const handleReport = async () => {
  if (!latestAssessment.value) {
    alert('请先创建评估')
    return
  }

  if (!confirm(`确定要为 ${child.value.name} 生成AI智能报告吗？`)) {
    return
  }

  try {
    const response = await reportsAPI.createReport({
      assessment_id: latestAssessment.value.id,
      report_type: 'intelligent',
      format: 'html'
    })

    alert('报告生成成功！')
    emit('report', response.data)
    // 不跳转，只关闭弹窗，保持在当前页面
    handleClose()
  } catch (error) {
    console.error('生成报告失败:', error)
    alert('生成报告失败，请重试')
  }
}
</script>

<style scoped>
.child-detail-modal {
  @apply fixed inset-0 z-50 flex items-center justify-center p-4;
}

.modal-backdrop {
  @apply absolute inset-0 bg-black bg-opacity-50;
}

.modal-content {
  @apply relative bg-white rounded-xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-hidden flex flex-col;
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
  @apply flex-1 overflow-y-auto px-6 py-4 space-y-4;
}

/* 信息卡片 */
.info-card {
  @apply bg-gray-50 rounded-lg p-4;
}

.card-header {
  @apply flex items-center gap-2 mb-3 pb-2 border-b border-gray-200;
}

.card-title {
  @apply text-sm font-semibold text-gray-700 flex-1;
}

.assessment-date {
  @apply text-xs text-gray-500;
}

/* 信息网格 */
.info-grid {
  @apply grid grid-cols-2 md:grid-cols-3 gap-3;
}

.info-item {
  @apply space-y-1;
}

.info-label {
  @apply block text-xs text-gray-500;
}

.info-value {
  @apply block text-sm font-medium text-gray-900;
}

/* 状态 */
.status-grid {
  @apply flex gap-4;
}

.status-item {
  @apply flex-1 space-y-1;
}

.status-label {
  @apply block text-xs text-gray-500;
}

.status-badge {
  @apply inline-block px-2 py-1 rounded-full text-xs font-medium;
}

.badge-green {
  @apply bg-green-100 text-green-700;
}

.badge-blue {
  @apply bg-blue-100 text-blue-700;
}

.badge-yellow {
  @apply bg-yellow-100 text-yellow-700;
}

.badge-red {
  @apply bg-red-100 text-red-700;
}

.badge-gray {
  @apply bg-gray-100 text-gray-700;
}

/* 评估分数 */
.assessment-scores {
  @apply space-y-3;
}

.score-item {
  @apply flex items-center gap-3;
}

.score-label {
  @apply text-xs text-gray-600 w-12;
}

.score-bar {
  @apply flex-1 h-2 bg-gray-200 rounded-full overflow-hidden;
}

.score-fill {
  @apply h-full bg-gradient-to-r from-purple-400 to-purple-600 transition-all;
}

.score-value {
  @apply text-xs font-medium text-gray-700 w-10 text-right;
}

.overall-score {
  @apply mt-3 pt-3 border-t border-gray-200 flex items-center justify-center gap-2;
}

.overall-label {
  @apply text-sm text-gray-600;
}

.overall-value {
  @apply text-2xl font-bold text-purple-600;
}

/* 健康记录 */
.health-record-section {
  @apply mt-4 pt-3 border-t border-gray-200;
}

.health-record-title {
  @apply text-xs font-semibold text-gray-600 mb-2;
}

.health-record-grid {
  @apply grid grid-cols-2 md:grid-cols-3 gap-3;
}

.health-record-item {
  @apply space-y-1;
}

.health-record-label {
  @apply text-xs text-gray-500;
}

.health-record-value {
  @apply text-sm font-medium text-gray-900;
}

.health-record-allergies {
  @apply mt-3 pt-2 border-t border-gray-100 text-sm;
}

.no-health-record {
  @apply mt-3 pt-3 border-t border-gray-200 text-center py-2;
}

/* 联系信息 */
.contact-info {
  @apply space-y-2;
}

.contact-item {
  @apply space-y-1;
}

.contact-label {
  @apply block text-xs text-gray-500;
}

.contact-value {
  @apply block text-sm text-gray-900;
}

/* 备注 */
.notes-content {
  @apply text-sm text-gray-700 whitespace-pre-wrap;
}

/* 历史统计 */
.history-stats {
  @apply grid grid-cols-3 gap-4 text-center;
}

.stat-item {
  @apply space-y-1;
}

.stat-number {
  @apply block text-2xl font-bold text-gray-900;
}

.stat-label {
  @apply block text-xs text-gray-500;
}

/* 底部操作 */
.modal-footer {
  @apply flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200 bg-gray-50;
}

.btn-action {
  @apply px-4 py-2 rounded-lg font-medium transition-colors flex items-center gap-2;
  @apply bg-gray-100 text-gray-700 hover:bg-gray-200;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
}

.btn-action.primary {
  @apply bg-purple-600 text-white hover:bg-purple-700;
}

.btn-action.success {
  @apply bg-green-600 text-white hover:bg-green-700;
}
</style>