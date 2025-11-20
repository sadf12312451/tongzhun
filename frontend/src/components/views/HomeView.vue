<template>
  <div class="home-container">
    <!-- 顶部个人信息卡片 -->
    <div class="hero-section">
      <div class="hero-bg"></div>
      <div class="hero-content">
        <div class="user-welcome">
          <div class="user-avatar">{{ userAvatar }}</div>
          <div class="user-info">
            <h1 class="welcome-text">{{ greeting }}，{{ userName }}！</h1>
            <p class="user-desc">{{ userDescription }}</p>
          </div>
        </div>

        <!-- 今日概览 -->
        <div class="today-overview">
          <div class="overview-header">
            <Calendar class="w-4 h-4 text-purple-200" />
            <span class="text-sm text-purple-200">{{ todayDate }}</span>
          </div>
          <div class="overview-stats">
            <div class="stat-item">
              <p class="stat-num">{{ stats.pending }}</p>
              <p class="stat-label">待处理</p>
            </div>
            <div class="stat-item border-x border-purple-300/30">
              <p class="stat-num">{{ stats.completed }}</p>
              <p class="stat-label">已完成</p>
            </div>
            <div class="stat-item">
              <p class="stat-num">{{ stats.attention }}</p>
              <p class="stat-label">需关注</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 快捷操作 -->
    <div class="quick-actions-section">
      <h3 class="section-title">
        <Sparkles class="w-4 h-4 text-purple-500" />
        快捷操作
      </h3>
      <div class="actions-grid">
        <button
          v-for="action in quickActions"
          :key="action.id"
          @click="handleAction(action)"
          class="action-card"
        >
          <div :class="['action-icon', action.color]">
            <component :is="action.icon" class="w-6 h-6 text-white" />
          </div>
          <span class="action-label">{{ action.label }}</span>
        </button>
      </div>
    </div>

    <!-- AI 功能展示 -->
    <div class="ai-feature" v-if="userRole === 'teacher'">
      <div class="ai-card">
        <div class="ai-header">
          <div class="ai-icon">
            <Brain class="w-8 h-8 text-white" />
          </div>
          <div class="ai-text">
            <h3 class="ai-title">AI 智能评估助手</h3>
            <p class="ai-desc">基于国家标准的智能评估，准确率97.4%</p>
          </div>
        </div>
        <div class="ai-actions">
          <button class="ai-btn primary" @click="startAIAssessment">
            <Zap class="w-4 h-4" />
            快速评估
          </button>
          <button class="ai-btn secondary" @click="viewAIReport">
            <FileText class="w-4 h-4" />
            生成报告
          </button>
        </div>
      </div>
    </div>

    <!-- 教师端：待办任务 -->
    <div class="tasks-section" v-if="userRole === 'teacher'">
      <div class="section-header">
        <h3 class="section-title">
          <Clock class="w-5 h-5 text-blue-500" />
          今日待办
        </h3>
        <button class="see-all-btn" @click="viewAllTasks">查看全部</button>
      </div>
      <div class="tasks-list">
        <div v-for="task in todayTasks" :key="task.id" class="task-item">
          <div class="task-content">
            <div class="task-meta">
              <span class="task-child">{{ task.child_name }}</span>
              <span class="task-time">{{ task.time }}</span>
            </div>
            <p class="task-desc">{{ task.task }}</p>
          </div>
          <button class="task-status" :class="{ completed: task.completed }">
            <CheckCircle v-if="task.completed" class="w-5 h-5" />
            <Circle v-else class="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>

    <!-- 家长端：孩子成长记录 -->
    <div class="growth-section" v-if="userRole === 'parent'">
      <div class="section-header">
        <h3 class="section-title">
          <TrendingUp class="w-5 h-5 text-green-500" />
          成长记录
        </h3>
        <button class="see-all-btn" @click="viewAllRecords">查看全部</button>
      </div>
      <div class="growth-timeline">
        <div v-for="record in growthRecords" :key="record.id" class="growth-item">
          <div class="growth-dot" :class="record.type"></div>
          <div class="growth-content">
            <div class="growth-header">
              <span class="growth-title">{{ record.title }}</span>
              <span class="growth-date">{{ record.date }}</span>
            </div>
            <p class="growth-desc">{{ record.description }}</p>
            <div v-if="record.images" class="growth-images">
              <img
                v-for="(img, idx) in record.images"
                :key="idx"
                :src="img"
                :alt="`记录${idx + 1}`"
                class="growth-img"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 数据洞察 -->
    <div class="insights-section">
      <div class="section-header">
        <h3 class="section-title">
          <BarChart3 class="w-5 h-5 text-purple-500" />
          数据洞察
        </h3>
      </div>
      <div class="insights-grid">
        <div v-for="(insight, index) in insightsData" :key="index" class="insight-card">
          <div :class="['insight-icon', index === 0 ? 'bg-blue-100' : index === 1 ? 'bg-green-100' : 'bg-purple-100']">
            <component :is="index === 0 ? Users : index === 1 ? Target : Activity"
                      :class="['w-5 h-5', index === 0 ? 'text-blue-600' : index === 1 ? 'text-green-600' : 'text-purple-600']" />
          </div>
          <div class="insight-content">
            <p class="insight-value">{{ insight.value }}</p>
            <p class="insight-label">{{ insight.label }}</p>
          </div>
          <div :class="['insight-trend', insight.trend]">
            <component :is="insight.trend === 'up' ? ArrowUp : insight.trend === 'down' ? ArrowDown : null"
                      v-if="insight.trend !== 'stable'"
                      class="w-4 h-4" />
            <span>{{ insight.trend_value }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 需要关注的幼儿（教师端） -->
    <div class="attention-section" v-if="userRole === 'teacher' && attentionChildren.length > 0">
      <div class="section-header">
        <h3 class="section-title">
          <AlertCircle class="w-5 h-5 text-orange-500" />
          需要关注
        </h3>
      </div>
      <div v-for="child in attentionChildren" :key="child.id" class="attention-card">
        <div class="attention-avatar">{{ child.avatar }}</div>
        <div class="attention-content">
          <h4 class="attention-name">{{ child.name }}</h4>
          <p class="attention-desc">{{ child.description }}</p>
        </div>
        <button class="attention-action">
          <ArrowRight class="w-5 h-5" />
        </button>
      </div>
    </div>

    <!-- 拍照记录页面 -->
    <Transition name="slide">
      <PhotoRecordPage
        v-if="showRecordPage"
        :user-role="userRole"
        :is-mobile="isMobile"
        @back="showRecordPage = false"
      />
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
// 移除API导入，使用模拟数据
// import { getDashboardOverview } from '@/api/dashboard'
import PhotoRecordPage from '@/components/PhotoRecordPage.vue'
import {
  Sparkles, Clock, CheckCircle, Circle, AlertCircle, Brain,
  Camera, Share2, FileText, Calendar, Zap, TrendingUp, BarChart3,
  Users, Target, Activity, ArrowUp, ArrowDown, ArrowRight,
  BookOpen, MessageCircle
} from 'lucide-vue-next'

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

// Router
const router = useRouter()
const emit = defineEmits(['switchView'])

// 使用模拟数据初始化
const userName = ref('王老师')
const userAvatar = ref('王')
const userDescription = ref('大班1班 · 28名幼儿')
const stats = ref({
  pending: 5,
  completed: 12,
  attention: 3
})

// 模拟今日任务数据
const todayTasks = ref([
  {
    id: 1,
    child_name: '小明',
    time: '09:00',
    type: '发展评估',
    status: 'pending'
  },
  {
    id: 2,
    child_name: '小红',
    time: '10:30',
    type: '健康检查',
    status: 'completed'
  },
  {
    id: 3,
    child_name: '小刚',
    time: '14:00',
    type: '行为观察',
    status: 'pending'
  }
])

// 模拟成长记录数据
const growthRecords = ref([
  {
    id: 1,
    title: '今日表现优秀',
    time: '今天 14:30',
    content: '小明今天在美术课上表现特别好，画了一幅漂亮的春天景色画'
  },
  {
    id: 2,
    title: '语言能力进步',
    time: '昨天 16:00',
    content: '小明能够完整地背诵古诗《春晓》，发音清晰准确'
  }
])

// 模拟数据洞察
const insightsData = ref([
  {
    id: 1,
    icon: TrendingUp,
    title: '班级整体进步',
    value: '15%',
    trend: 'up',
    color: 'text-green-500'
  },
  {
    id: 2,
    icon: Users,
    title: '出勤率',
    value: '96%',
    trend: 'stable',
    color: 'text-blue-500'
  },
  {
    id: 3,
    icon: Target,
    title: '评估完成率',
    value: '78%',
    trend: 'up',
    color: 'text-purple-500'
  }
])

// 模拟需要关注的幼儿
const attentionChildren = ref([
  {
    id: 1,
    name: '小华',
    reason: '连续3天情绪低落',
    avatar: '华'
  },
  {
    id: 2,
    name: '小丽',
    reason: '语言发展需要额外关注',
    avatar: '丽'
  }
])

const loading = ref(false)

// 拍照记录相关
const showRecordPage = ref(false)

// 计算属性
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return '早上好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const todayDate = new Date().toLocaleDateString('zh-CN', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
  weekday: 'long'
})

// 快捷操作
const quickActions = computed(() => {
  if (props.userRole === 'teacher') {
    return [
      { id: 1, icon: Camera, label: '拍照记录', color: 'bg-gradient-to-br from-blue-400 to-blue-600' },
      { id: 2, icon: Share2, label: '知识图谱', color: 'bg-gradient-to-br from-purple-400 to-purple-600' },
      { id: 3, icon: BarChart3, label: '数据分析', color: 'bg-gradient-to-br from-green-400 to-green-600' },
      { id: 4, icon: MessageCircle, label: 'AI问答', color: 'bg-gradient-to-br from-orange-400 to-orange-600' }
    ]
  } else {
    return [
      { id: 1, icon: Camera, label: '拍照记录', color: 'bg-gradient-to-br from-blue-400 to-blue-600' },
      { id: 2, icon: BookOpen, label: '成长日记', color: 'bg-gradient-to-br from-purple-400 to-purple-600' },
      { id: 3, icon: FileText, label: '查看报告', color: 'bg-gradient-to-br from-green-400 to-green-600' },
      { id: 4, icon: TrendingUp, label: '成长曲线', color: 'bg-gradient-to-br from-orange-400 to-orange-600' }
    ]
  }
})

// 方法
const handleAction = (action) => {
  switch(action.label) {
    case '拍照记录':
      // 打开拍照记录页面
      showRecordPage.value = true
      break
    case '知识图谱':
      // 跳转到知识图谱页面
      emit('switchView', 'knowledge')
      break
    case '数据分析':
      // 跳转到数据分析页面
      emit('switchView', 'analysis')
      break
    case 'AI问答':
      // 跳转到AI聊天页面
      emit('switchView', 'chat')
      break
    case '成长日记':
      // 家长端 - 跳转到记录页面
      emit('switchView', 'records')
      break
    case '查看报告':
      // 跳转到报告页面
      emit('switchView', 'reports')
      break
    case '成长曲线':
      // 跳转到数据分析页面
      emit('switchView', 'analysis')
      break
    default:
      console.log('执行操作:', action.label)
  }
}

const startAIAssessment = () => {
  // 跳转到评估页面
  emit('switchView', 'children')
}

const viewAIReport = () => {
  // 跳转到报告页面
  emit('switchView', 'reports')
}

const viewAllTasks = () => {
  // 跳转到任务列表
  alert('任务列表功能开发中...')
}

const viewAllRecords = () => {
  // 跳转到记录页面
  emit('switchView', 'records')
}

// 模拟加载仪表盘数据
const loadDashboardData = async () => {
  loading.value = true

  // 模拟异步加载效果
  setTimeout(() => {
    // 根据角色设置不同的模拟数据
    if (props.userRole === 'parent') {
      userName.value = '李妈妈'
      userAvatar.value = '李'
      userDescription.value = '小明的妈妈 · 大班1班'

      stats.value = {
        pending: 2,
        completed: 8,
        attention: 1
      }
    }

    console.log('模拟数据加载完成')
    loading.value = false
  }, 500)
}

onMounted(() => {
  // 加载模拟数据
  loadDashboardData()
})
</script>

<style scoped>
.home-container {
  @apply pb-4 lg:pb-8;
}

/* Hero 区域 */
.hero-section {
  @apply relative mb-6;
}

.hero-bg {
  @apply absolute inset-0 bg-gradient-to-br from-purple-500 via-purple-600 to-pink-500;
  @apply lg:rounded-2xl;
}

.hero-content {
  @apply relative px-4 lg:px-6 py-6 lg:py-8 text-white;
}

.user-welcome {
  @apply flex items-center space-x-4 mb-6;
}

.user-avatar {
  @apply w-14 h-14 lg:w-16 lg:h-16 bg-white/30 backdrop-blur-sm rounded-full;
  @apply flex items-center justify-center text-white font-bold text-xl;
}

.user-info {
  @apply flex-1;
}

.welcome-text {
  @apply text-xl lg:text-2xl font-bold;
}

.user-desc {
  @apply text-sm text-purple-100 mt-1;
}

.today-overview {
  @apply bg-white/20 backdrop-blur-md rounded-xl p-4;
}

.overview-header {
  @apply flex items-center space-x-2 mb-3;
}

.overview-stats {
  @apply grid grid-cols-3 gap-4;
}

.stat-item {
  @apply text-center;
}

.stat-num {
  @apply text-2xl font-bold;
}

.stat-label {
  @apply text-xs text-purple-100 mt-1;
}

/* 快捷操作 */
.quick-actions-section {
  @apply px-4 lg:px-6 mb-6;
}

.section-title {
  @apply text-base font-semibold text-gray-900 mb-3 flex items-center space-x-2;
}

.actions-grid {
  @apply grid grid-cols-4 gap-3;
}

.action-card {
  @apply flex flex-col items-center space-y-2;
}

.action-icon {
  @apply w-14 h-14 lg:w-16 lg:h-16 rounded-2xl flex items-center justify-center;
  @apply shadow-md active:scale-95 transition-transform;
}

.action-label {
  @apply text-xs text-gray-600;
}

/* AI 功能卡片 */
.ai-feature {
  @apply px-4 lg:px-6 mb-6;
}

.ai-card {
  @apply bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl p-4 lg:p-6;
}

.ai-header {
  @apply flex items-center space-x-4 mb-4;
}

.ai-icon {
  @apply w-12 h-12 bg-white/30 backdrop-blur-sm rounded-xl;
  @apply flex items-center justify-center;
}

.ai-text {
  @apply flex-1 text-white;
}

.ai-title {
  @apply text-lg font-bold;
}

.ai-desc {
  @apply text-sm text-purple-100 mt-1;
}

.ai-actions {
  @apply flex space-x-3;
}

.ai-btn {
  @apply flex-1 flex items-center justify-center space-x-2 py-3 rounded-lg font-medium;
  @apply transition-colors;
}

.ai-btn.primary {
  @apply bg-white text-purple-600 hover:bg-purple-50;
}

.ai-btn.secondary {
  @apply bg-white/20 text-white hover:bg-white/30;
}

/* 任务列表 */
.tasks-section, .growth-section {
  @apply px-4 lg:px-6 mb-6;
}

.section-header {
  @apply flex items-center justify-between mb-3;
}

.see-all-btn {
  @apply text-sm text-purple-600 hover:text-purple-700;
}

.tasks-list {
  @apply space-y-3;
}

.task-item {
  @apply bg-white rounded-xl p-4 shadow-sm border border-gray-100;
  @apply flex items-center justify-between;
}

.task-content {
  @apply flex-1;
}

.task-meta {
  @apply flex items-center space-x-2 text-sm mb-1;
}

.task-child {
  @apply font-semibold text-gray-900;
}

.task-time {
  @apply text-gray-500;
}

.task-desc {
  @apply text-sm text-gray-600;
}

.task-status {
  @apply text-gray-300 ml-3;
}

.task-status.completed {
  @apply text-green-500;
}

/* 成长记录 */
.growth-timeline {
  @apply space-y-3;
}

.growth-item {
  @apply bg-white rounded-xl p-4 shadow-sm border border-gray-100;
  @apply flex space-x-3;
}

.growth-dot {
  @apply w-2 h-2 rounded-full mt-2 flex-shrink-0;
}

.growth-dot.milestone {
  @apply bg-purple-500;
}

.growth-dot.daily {
  @apply bg-blue-500;
}

.growth-content {
  @apply flex-1;
}

.growth-header {
  @apply flex items-start justify-between mb-2;
}

.growth-title {
  @apply font-medium text-gray-900;
}

.growth-date {
  @apply text-xs text-gray-500;
}

.growth-desc {
  @apply text-sm text-gray-600 mb-2;
}

.growth-images {
  @apply flex space-x-2;
}

.growth-img {
  @apply w-16 h-16 rounded-lg object-cover;
}

/* 数据洞察 */
.insights-section {
  @apply px-4 lg:px-6 mb-6;
}

.insights-grid {
  @apply grid grid-cols-1 lg:grid-cols-3 gap-4;
}

.insight-card {
  @apply bg-white rounded-xl p-4 shadow-sm border border-gray-100;
  @apply flex items-center space-x-3;
}

.insight-icon {
  @apply w-12 h-12 rounded-lg flex items-center justify-center;
}

.insight-content {
  @apply flex-1;
}

.insight-value {
  @apply text-2xl font-bold text-gray-900;
}

.insight-label {
  @apply text-sm text-gray-500 mt-1;
}

.insight-trend {
  @apply flex items-center space-x-1 text-sm;
}

.insight-trend.up {
  @apply text-green-600;
}

.insight-trend.down {
  @apply text-red-600;
}

/* 关注卡片 */
.attention-section {
  @apply px-4 lg:px-6 mb-6;
}

.attention-card {
  @apply bg-gradient-to-br from-orange-50 to-red-50 rounded-xl p-4;
  @apply border border-orange-100 flex items-center space-x-3;
}

.attention-avatar {
  @apply w-12 h-12 bg-gradient-to-br from-orange-400 to-red-400;
  @apply rounded-full flex items-center justify-center text-white font-bold;
}

.attention-content {
  @apply flex-1;
}

.attention-name {
  @apply font-semibold text-gray-900;
}

.attention-desc {
  @apply text-sm text-gray-600 mt-1;
}

.attention-action {
  @apply text-gray-400 hover:text-gray-600;
}

/* 响应式 */
@media (max-width: 640px) {
  .actions-grid {
    @apply grid-cols-4 gap-2;
  }

  .action-icon {
    @apply w-12 h-12;
  }

  .action-label {
    @apply text-[10px];
  }

  .insight-card {
    @apply p-3;
  }

  .insight-value {
    @apply text-xl;
  }
}

/* 记录页面过渡动画 */
.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease;
}

.slide-enter-from {
  transform: translateX(100%);
}

.slide-enter-to {
  transform: translateX(0);
}

.slide-leave-from {
  transform: translateX(0);
}

.slide-leave-to {
  transform: translateX(100%);
}
</style>