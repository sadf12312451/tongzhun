<template>
  <div class="assessment-container">
    <!-- 头部信息 -->
    <div class="assessment-header">
      <div class="header-info">
        <h1 class="page-title">幼儿发展评估</h1>
        <div class="child-info" v-if="currentChild">
          <span class="child-name">{{ currentChild.name }}</span>
          <span class="child-age">{{ currentChild.age }}</span>
          <span class="assessment-date">评估日期：{{ assessmentDate }}</span>
        </div>
      </div>
      <div class="header-actions">
        <button @click="saveAssessment" class="btn-save" :disabled="saving">
          <Save class="w-4 h-4" />
          {{ saving ? '保存中...' : '保存评估' }}
        </button>
        <button @click="submitAssessment" class="btn-submit" :disabled="saving">
          <Send class="w-4 h-4" />
          {{ saving ? '提交中...' : '提交评估' }}
        </button>
      </div>
    </div>

    <!-- 评估维度 -->
    <div class="assessment-dimensions">
      <div
        v-for="dimension in dimensions"
        :key="dimension.key"
        class="dimension-card"
      >
        <div class="dimension-header">
          <component :is="dimension.icon" class="dimension-icon" />
          <h3 class="dimension-title">{{ dimension.name }}</h3>
          <span class="dimension-score">{{ scores[dimension.key] || 0 }}/5</span>
        </div>

        <div class="dimension-content">
          <p class="dimension-desc">{{ dimension.description }}</p>

          <!-- 评分滑块 -->
          <div class="score-slider">
            <input
              type="range"
              v-model.number="scores[dimension.key]"
              min="0"
              max="5"
              step="0.1"
              class="slider"
            />
            <div class="score-labels">
              <span>0</span>
              <span>1</span>
              <span>2</span>
              <span>3</span>
              <span>4</span>
              <span>5</span>
            </div>
          </div>

          <!-- 评估要点 -->
          <div class="evaluation-points">
            <h4 class="points-title">评估要点：</h4>
            <ul class="points-list">
              <li v-for="point in dimension.points" :key="point" class="point-item">
                {{ point }}
              </li>
            </ul>
          </div>

          <!-- 备注 -->
          <div class="dimension-notes">
            <label class="notes-label">备注：</label>
            <div class="notes-input-group">
              <textarea
                v-model="notes[dimension.key]"
                class="notes-input"
                :placeholder="`请输入${dimension.name}相关的观察记录...`"
                rows="3"
              ></textarea>
              <!-- AI分析按钮 -->
              <button
                @click="analyzeSingleDimension(dimension.key)"
                :disabled="!notes[dimension.key] || aiAnalyzing[dimension.key] || loading || !currentChild"
                class="ai-analyze-btn"
                title="基于输入内容进行AI分析"
              >
                <Sparkles class="w-4 h-4" />
                {{ aiAnalyzing[dimension.key] ? '分析中...' : 'AI分析' }}
              </button>
            </div>
            <!-- AI建议显示 -->
            <div v-if="aiSuggestions[dimension.key]" class="ai-suggestion">
              <div class="suggestion-header">
                <Lightbulb class="w-4 h-4 text-yellow-500" />
                <span class="suggestion-title">AI建议</span>
              </div>
              <div class="suggestion-content">
                <span class="suggestion-score">建议评分：{{ aiSuggestions[dimension.key].score }}/5</span>
                <p class="suggestion-reason">{{ aiSuggestions[dimension.key].reason }}</p>
                <button
                  @click="applySuggestion(dimension.key)"
                  class="apply-btn"
                >
                  采用建议
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 总体评价 -->
    <div class="overall-assessment">
      <h2 class="section-title">总体评价</h2>

      <!-- AI整体分析 -->
      <div class="ai-overall-analysis">
        <h3 class="analysis-title">
          <Sparkles class="w-4 h-4 text-purple-500" />
          AI智能分析
        </h3>
        <div class="analysis-controls">
          <select v-model="analysisPeriod" class="period-select">
            <option value="1week">最近一周</option>
            <option value="1month">最近一月</option>
            <option value="3months">最近三月</option>
          </select>
          <button
            @click="analyzeOverallFromRecords"
            :disabled="aiAnalyzingOverall || loading || !currentChild"
            class="analyze-overall-btn"
          >
            <BarChart class="w-4 h-4" />
            {{ aiAnalyzingOverall ? '分析中...' : '基于日常记录分析' }}
          </button>
        </div>

        <!-- 整体AI建议 -->
        <div v-if="overallAISuggestion" class="overall-ai-suggestion">
          <div class="suggestion-summary">
            <p>基于{{ overallAISuggestion.recordsCount }}条日常记录分析：</p>
            <div class="suggested-scores">
              <div v-for="(score, key) in overallAISuggestion.scores" :key="key" class="score-item">
                <span class="score-label">{{ getDimensionName(key) }}：</span>
                <span class="score-value">{{ score }}/5</span>
              </div>
            </div>
            <p class="analysis-note">{{ overallAISuggestion.summary }}</p>
            <button @click="applyAllSuggestions" class="apply-all-btn">
              应用所有建议评分
            </button>
          </div>
        </div>
      </div>

      <div class="overall-score">
        <span class="score-label">综合得分：</span>
        <span class="score-value">{{ overallScore }}</span>
        <span class="score-level" :class="scoreLevel.class">{{ scoreLevel.text }}</span>
      </div>
      <textarea
        v-model="overallNotes"
        class="overall-notes"
        placeholder="请输入总体评价和建议..."
        rows="5"
      ></textarea>
    </div>

    <!-- 底部操作 -->
    <div class="assessment-footer">
      <button @click="goBack" class="btn-cancel">
        返回
      </button>
      <button @click="generateReport" class="btn-report" :disabled="!assessmentId">
        <FileText class="w-4 h-4" />
        生成报告
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Heart, MessageSquare, Users, Microscope, Palette,
  Save, Send, FileText, Sparkles, Lightbulb, BarChart
} from 'lucide-vue-next'
import { childrenAPI, assessmentAPI } from '@/api/children'
import { reportsAPI } from '@/api/reports'

// Router
const route = useRoute()
const router = useRouter()

// 状态
const assessmentId = ref(route.params.id || null)
const currentChild = ref(null)
const assessmentDate = ref(new Date().toISOString().split('T')[0])
const saving = ref(false)
const loading = ref(true) // 添加加载状态
const overallNotes = ref('')

// 评分数据（初始化为合理的默认值）
const scores = ref({
  health: 3,
  language: 3,
  social: 3,
  science: 3,
  art: 3
})

// 备注数据
const notes = ref({
  health: '',
  language: '',
  social: '',
  science: '',
  art: ''
})

// AI分析相关状态
const aiAnalyzing = ref({
  health: false,
  language: false,
  social: false,
  science: false,
  art: false
})
const aiAnalyzingOverall = ref(false)
const aiSuggestions = ref({})
const overallAISuggestion = ref(null)
const analysisPeriod = ref('1month')

// 评估维度配置
const dimensions = [
  {
    key: 'health',
    name: '健康',
    icon: Heart,
    description: '评估幼儿的���体健康、运动能力和生活习惯',
    points: [
      '身高体重发育是否正常',
      '大运动和精细动作能力',
      '饮食和睡眠习惯',
      '个人卫生习惯'
    ]
  },
  {
    key: 'language',
    name: '语言',
    icon: MessageSquare,
    description: '评估幼儿的语言理解和表达能力',
    points: [
      '词汇量和语言理解',
      '口语表达清晰度',
      '句子组织能力',
      '倾听和交流能力'
    ]
  },
  {
    key: 'social',
    name: '社会',
    icon: Users,
    description: '评估幼儿的社会交往和情感发展',
    points: [
      '与同伴的互动',
      '情绪管理能力',
      '规则意识和遵守',
      '独立性和自理能力'
    ]
  },
  {
    key: 'science',
    name: '科学',
    icon: Microscope,
    description: '评估幼儿的科学探索和认知能力',
    points: [
      '观察和探索兴趣',
      '逻辑思维能力',
      '数学概念理解',
      '问题解决能力'
    ]
  },
  {
    key: 'art',
    name: '艺术',
    icon: Palette,
    description: '评估幼儿的艺术感知和创造能力',
    points: [
      '音乐节奏感',
      '美术创作能力',
      '想象力和创造力',
      '审美感知能力'
    ]
  }
]

// 计算属性
const overallScore = computed(() => {
  const total = Object.values(scores.value).reduce((sum, score) => sum + score, 0)
  return (total / 5).toFixed(1)
})

const scoreLevel = computed(() => {
  const score = parseFloat(overallScore.value)
  if (score >= 4.5) {
    return { text: '优秀', class: 'level-excellent' }
  } else if (score >= 3.5) {
    return { text: '良好', class: 'level-good' }
  } else if (score >= 2.5) {
    return { text: '正常', class: 'level-normal' }
  } else {
    return { text: '需关注', class: 'level-attention' }
  }
})

// 方法
const loadAssessment = async () => {
  loading.value = true

  if (!assessmentId.value) {
    // 如果没有评估ID，可能是新建评估
    const childId = route.query.child_id
    if (childId) {
      try {
        const response = await childrenAPI.getChild(childId)
        currentChild.value = response.data
      } catch (error) {
        console.error('获取儿童信息失败:', error)
      }
    }
    loading.value = false
    return
  }

  try {
    // 加载现有评估
    console.log('加载评估:', assessmentId.value)

    // 获取评估详情
    const assessResp = await fetch(`/api/assessments/${assessmentId.value}`, {
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      }
    })

    if (assessResp.ok) {
      const assessment = await assessResp.json()

      // 设置评估数据（null时使用默认值3）
      scores.value.health = assessment.health_score ?? 3
      scores.value.language = assessment.language_score ?? 3
      scores.value.social = assessment.social_score ?? 3
      scores.value.science = assessment.science_score ?? 3
      scores.value.art = assessment.art_score ?? 3
      if (assessment.notes) overallNotes.value = assessment.notes
      if (assessment.assessment_date) assessmentDate.value = assessment.assessment_date

      // 获取对应的幼儿信息
      if (assessment.child_id) {
        const childResp = await childrenAPI.getChild(assessment.child_id)
        currentChild.value = childResp.data
        console.log('加载幼儿信息成功:', currentChild.value.name)
      }
    }
  } catch (error) {
    console.error('加载评估失败:', error)
  } finally {
    loading.value = false
  }
}

const saveAssessment = async () => {
  saving.value = true
  try {
    const assessmentData = {
      child_id: currentChild.value?.id || parseInt(route.query.child_id),
      assessment_date: assessmentDate.value,
      health_score: scores.value.health,
      language_score: scores.value.language,
      social_score: scores.value.social,
      science_score: scores.value.science,
      art_score: scores.value.art,
      overall_score: parseFloat(overallScore.value),
      notes: overallNotes.value,
      status: 'DRAFT'  // 保存为草稿
    }

    if (assessmentId.value) {
      // 更新现有评估
      const response = await assessmentAPI.updateAssessment(assessmentId.value, assessmentData)
      console.log('更新评估成功:', response.data)
      alert('评估已保存')
    } else {
      // 创建新评估
      const response = await assessmentAPI.createAssessment(assessmentData)
      assessmentId.value = response.data.id
      console.log('创建评估成功:', response.data)
      alert('评估已保存')
    }
  } catch (error) {
    console.error('保存评估失败:', error)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

const submitAssessment = async () => {
  saving.value = true
  try {
    const assessmentData = {
      child_id: currentChild.value?.id || parseInt(route.query.child_id),
      assessment_date: assessmentDate.value,
      health_score: scores.value.health,
      language_score: scores.value.language,
      social_score: scores.value.social,
      science_score: scores.value.science,
      art_score: scores.value.art,
      overall_score: parseFloat(overallScore.value),
      notes: overallNotes.value,
      status: 'COMPLETED'  // 提交时设置为已完成
    }

    if (assessmentId.value) {
      // 更新现有评估为已完成
      const response = await assessmentAPI.updateAssessment(assessmentId.value, assessmentData)
      console.log('提交评估成功:', response.data)
    } else {
      // 创建新评估并设置为已完成
      const response = await assessmentAPI.createAssessment(assessmentData)
      assessmentId.value = response.data.id
      console.log('创建并提交评估成功:', response.data)
    }

    alert('评估已提交')

    // 跳转回主页，并强制刷新
    router.push('/app').then(() => {
      // 发送事件通知刷新数据
      window.dispatchEvent(new Event('refresh-children-data'))
    })
  } catch (error) {
    console.error('提交评估失败:', error)
    alert('提交失败，请重试')
  } finally {
    saving.value = false
  }
}

const generateReport = async () => {
  if (!assessmentId.value) {
    alert('请先保存评估')
    return
  }

  if (!confirm('确定要生成AI智能报告吗？')) {
    return
  }

  try {
    const response = await reportsAPI.createReport({
      assessment_id: assessmentId.value,
      report_type: 'intelligent',
      format: 'html'
    })

    console.log('生成报告成功:', response.data)
    alert('报告生成成功！')
    router.push('/app')  // 跳转回主页
  } catch (error) {
    console.error('生成报告失败:', error)
    alert('生成报告失败，请重试')
  }
}

// AI分析方法
const analyzeSingleDimension = async (dimension) => {
  const content = notes.value[dimension]
  if (!content) return

  aiAnalyzing.value[dimension] = true

  try {
    // 确保有有效的child_id
    let childId = currentChild.value?.id
    if (!childId && route.query.child_id) {
      childId = parseInt(route.query.child_id)
    }

    if (!childId || isNaN(childId)) {
      console.error('无效的幼儿ID')
      alert('请先选择幼儿')
      return
    }

    // 调用AI分析API
    const requestData = {
      child_id: childId,
      dimension: dimension,
      content: content
    }

    // 只有在有效的月龄时才添加
    if (currentChild.value?.age_months) {
      requestData.age_months = currentChild.value.age_months
    }

    const response = await fetch('/api/ai/analyze-dimension', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const error = await response.text()
      console.error('API错误:', error)
      throw new Error('AI分析请求失败')
    }

    const data = await response.json()

    // 保存AI建议
    aiSuggestions.value[dimension] = {
      score: data.suggested_score,
      reason: data.reason
    }
  } catch (error) {
    console.error('AI分析失败:', error)
    alert('AI分析失败，请重试')
  } finally {
    aiAnalyzing.value[dimension] = false
  }
}

const applySuggestion = (dimension) => {
  if (aiSuggestions.value[dimension]) {
    scores.value[dimension] = aiSuggestions.value[dimension].score
  }
}

const analyzeOverallFromRecords = async () => {
  aiAnalyzingOverall.value = true

  try {
    // 确保有有效的child_id
    let childId = currentChild.value?.id
    if (!childId && route.query.child_id) {
      childId = parseInt(route.query.child_id)
    }

    if (!childId || isNaN(childId)) {
      console.error('无效的幼儿ID')
      alert('请先选择幼儿')
      return
    }

    // 调用基于日常记录的整体分析API
    const response = await fetch('/api/ai/analyze-from-records', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify({
        child_id: childId,
        period: analysisPeriod.value
      })
    })

    if (!response.ok) {
      const error = await response.text()
      console.error('API错误:', error)
      throw new Error('整体分析请求失败')
    }

    const data = await response.json()

    // 保存整体AI建议
    overallAISuggestion.value = {
      scores: data.scores,
      recordsCount: data.records_count,
      summary: data.summary
    }
  } catch (error) {
    console.error('整体AI分析失败:', error)
    alert('AI分析失败，请重试')
  } finally {
    aiAnalyzingOverall.value = false
  }
}

const applyAllSuggestions = () => {
  if (overallAISuggestion.value && overallAISuggestion.value.scores) {
    Object.keys(overallAISuggestion.value.scores).forEach(key => {
      scores.value[key] = overallAISuggestion.value.scores[key]
    })
  }
}

const getDimensionName = (key) => {
  const dimensionMap = {
    health: '健康',
    language: '语言',
    social: '社会',
    science: '科学',
    art: '艺术'
  }
  return dimensionMap[key] || key
}

const goBack = () => {
  router.back()
}

// 生命周期
onMounted(() => {
  loadAssessment()
})
</script>

<style scoped>
.assessment-container {
  @apply max-w-6xl mx-auto px-4 py-6;
}

/* 头部 */
.assessment-header {
  @apply bg-white rounded-lg shadow-sm p-6 mb-6;
  @apply flex items-center justify-between;
}

.header-info {
  @apply space-y-2;
}

.page-title {
  @apply text-2xl font-bold text-gray-900;
}

.child-info {
  @apply flex items-center gap-4 text-sm text-gray-600;
}

.child-name {
  @apply font-semibold text-gray-800;
}

.header-actions {
  @apply flex gap-3;
}

.btn-save,
.btn-submit {
  @apply px-4 py-2 rounded-lg font-medium transition-colors;
  @apply flex items-center gap-2;
}

.btn-save {
  @apply bg-gray-100 text-gray-700 hover:bg-gray-200;
}

.btn-submit {
  @apply bg-purple-600 text-white hover:bg-purple-700;
}

/* 评估维度 */
.assessment-dimensions {
  @apply grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6;
}

.dimension-card {
  @apply bg-white rounded-lg shadow-sm p-6;
}

.dimension-header {
  @apply flex items-center gap-3 mb-4 pb-3 border-b;
}

.dimension-icon {
  @apply w-6 h-6 text-purple-600;
}

.dimension-title {
  @apply flex-1 text-lg font-semibold text-gray-800;
}

.dimension-score {
  @apply text-xl font-bold text-purple-600;
}

.dimension-desc {
  @apply text-sm text-gray-600 mb-4;
}

/* 评分滑块 */
.score-slider {
  @apply mb-4;
}

.slider {
  @apply w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer;
}

.slider::-webkit-slider-thumb {
  @apply appearance-none w-4 h-4 bg-purple-600 rounded-full cursor-pointer;
}

.score-labels {
  @apply flex justify-between mt-1 text-xs text-gray-500;
}

/* 评估要点 */
.evaluation-points {
  @apply mb-4;
}

.points-title {
  @apply text-sm font-medium text-gray-700 mb-2;
}

.points-list {
  @apply list-disc list-inside space-y-1;
}

.point-item {
  @apply text-sm text-gray-600;
}

/* 备注 */
.dimension-notes {
  @apply space-y-2;
}

.notes-label {
  @apply block text-sm font-medium text-gray-700;
}

.notes-input,
.overall-notes {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg text-sm;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent;
  @apply resize-none;
}

/* AI分析相关样式 */
.notes-input-group {
  @apply relative;
}

.ai-analyze-btn {
  @apply mt-2 px-3 py-1.5 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-lg;
  @apply text-sm font-medium flex items-center gap-1.5 hover:from-purple-600 hover:to-pink-600;
  @apply transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed;
}

.ai-suggestion {
  @apply mt-3 p-3 bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg border border-purple-200;
}

.suggestion-header {
  @apply flex items-center gap-2 mb-2;
}

.suggestion-title {
  @apply font-medium text-gray-700;
}

.suggestion-content {
  @apply space-y-2;
}

.suggestion-score {
  @apply font-semibold text-purple-600;
}

.suggestion-reason {
  @apply text-sm text-gray-600 mt-1;
}

.apply-btn {
  @apply mt-2 px-3 py-1 bg-purple-100 text-purple-700 rounded-md text-sm font-medium;
  @apply hover:bg-purple-200 transition-colors;
}

/* AI整体分析样式 */
.ai-overall-analysis {
  @apply mb-6 p-4 bg-gray-50 rounded-lg;
}

.analysis-title {
  @apply text-base font-semibold text-gray-700 mb-3 flex items-center gap-2;
}

.analysis-controls {
  @apply flex gap-3 mb-4;
}

.period-select {
  @apply px-3 py-2 border border-gray-300 rounded-lg text-sm;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.analyze-overall-btn {
  @apply px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-500 text-white rounded-lg;
  @apply text-sm font-medium flex items-center gap-2 hover:from-blue-600 hover:to-purple-600;
  @apply transition-all disabled:opacity-50 disabled:cursor-not-allowed;
}

.overall-ai-suggestion {
  @apply p-4 bg-white rounded-lg border border-purple-200;
}

.suggestion-summary p {
  @apply text-sm text-gray-600 mb-3;
}

.suggested-scores {
  @apply grid grid-cols-2 gap-3 mb-3;
}

.suggested-scores .score-item {
  @apply flex justify-between;
}

.suggested-scores .score-value {
  @apply font-semibold text-purple-600;
}

.analysis-note {
  @apply text-sm text-gray-600 italic mb-3;
}

.apply-all-btn {
  @apply px-4 py-2 bg-purple-600 text-white rounded-lg text-sm font-medium;
  @apply hover:bg-purple-700 transition-colors;
}

/* 总体评价 */
.overall-assessment {
  @apply bg-white rounded-lg shadow-sm p-6 mb-6;
}

.section-title {
  @apply text-lg font-semibold text-gray-800 mb-4;
}

.overall-score {
  @apply flex items-center gap-4 mb-4 p-4 bg-gray-50 rounded-lg;
}

.score-label {
  @apply text-gray-600;
}

.score-value {
  @apply text-3xl font-bold text-purple-600;
}

.score-level {
  @apply px-3 py-1 rounded-full text-sm font-medium;
}

.level-excellent {
  @apply bg-green-100 text-green-700;
}

.level-good {
  @apply bg-blue-100 text-blue-700;
}

.level-normal {
  @apply bg-yellow-100 text-yellow-700;
}

.level-attention {
  @apply bg-red-100 text-red-700;
}

/* 底部操作 */
.assessment-footer {
  @apply flex items-center justify-between;
}

.btn-cancel {
  @apply px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors;
}

.btn-report {
  @apply px-4 py-2 bg-green-600 text-white hover:bg-green-700 rounded-lg transition-colors;
  @apply flex items-center gap-2 font-medium;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
}
</style>