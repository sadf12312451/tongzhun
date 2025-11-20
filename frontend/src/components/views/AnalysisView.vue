<template>
  <div class="analysis-container">
    <!-- 教师端：班级数据概览 -->
    <div class="stats-overview" v-if="userRole === 'teacher'">
      <h2 class="section-title">
        <BarChart3 class="w-5 h-5 text-purple-600" />
        班级数据概览
      </h2>

      <div class="stats-grid">
        <div class="stat-card gradient-blue">
          <div class="stat-icon">
            <Users class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ stats.totalChildren }}</p>
            <p class="stat-label">班级人数</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+2 本月</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-green">
          <div class="stat-icon">
            <Target class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ stats.avgScore }}%</p>
            <p class="stat-label">平均达标率</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+5.2%</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-purple">
          <div class="stat-icon">
            <FileText class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ stats.totalReports }}</p>
            <p class="stat-label">本月报告</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+12</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-orange">
          <div class="stat-icon">
            <Activity class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ stats.assessmentRate }}%</p>
            <p class="stat-label">评估完成率</p>
            <div class="stat-trend down">
              <TrendingDown class="w-3 h-3" />
              <span>-3%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 家长端：孩子数据概览 -->
    <div class="stats-overview" v-else>
      <h2 class="section-title">
        <BarChart3 class="w-5 h-5 text-purple-600" />
        {{ childName }}的成长数据
      </h2>

      <div class="stats-grid">
        <div class="stat-card gradient-blue">
          <div class="stat-icon">
            <Star class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ childStats.overallScore }}%</p>
            <p class="stat-label">综合发展</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+8%</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-green">
          <div class="stat-icon">
            <Heart class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ childStats.healthScore }}%</p>
            <p class="stat-label">健康发展</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+5%</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-purple">
          <div class="stat-icon">
            <MessageCircle class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ childStats.languageScore }}%</p>
            <p class="stat-label">语言发展</p>
            <div class="stat-trend up">
              <TrendingUp class="w-3 h-3" />
              <span>+10%</span>
            </div>
          </div>
        </div>

        <div class="stat-card gradient-orange">
          <div class="stat-icon">
            <Users class="w-6 h-6 text-white" />
          </div>
          <div class="stat-content">
            <p class="stat-value">{{ childStats.socialScore }}%</p>
            <p class="stat-label">社会交往</p>
            <div class="stat-trend stable">
              <Activity class="w-3 h-3" />
              <span>持平</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 发展趋势图表 -->
    <div class="chart-section">
      <div class="chart-header">
        <h3 class="chart-title">{{ userRole === 'teacher' ? '班级发展趋势' : '成长曲线' }}</h3>
        <div class="chart-controls">
          <button
            v-for="period in periods"
            :key="period"
            @click="currentPeriod = period"
            :class="['period-btn', { active: currentPeriod === period }]"
          >
            {{ period }}
          </button>
        </div>
      </div>
      <div ref="trendChart" class="chart-container"></div>
    </div>

    <!-- 能力分布雷达图 -->
    <div class="chart-section">
      <div class="chart-header">
        <h3 class="chart-title">能力分布</h3>
        <select v-if="userRole === 'teacher'" v-model="selectedChild" class="child-select">
          <option value="all">全班平均</option>
          <option value="1">小明</option>
          <option value="2">小红</option>
          <option value="3">小刚</option>
        </select>
      </div>
      <div ref="radarChart" class="chart-container"></div>
    </div>

    <!-- 领域对比 -->
    <div class="domain-comparison">
      <h3 class="section-title">
        <BarChart class="w-5 h-5 text-purple-600" />
        领域对比分析
      </h3>

      <div class="domain-list">
        <div v-for="domain in domains" :key="domain.name" class="domain-item">
          <div class="domain-header">
            <div class="domain-info">
              <component :is="domain.icon" class="domain-icon" :style="{color: domain.color}" />
              <span class="domain-name">{{ domain.name }}</span>
            </div>
            <span class="domain-score" :style="{color: domain.color}">{{ domain.score }}%</span>
          </div>
          <div class="domain-progress">
            <div class="progress-bar">
              <div
                class="progress-fill"
                :style="{width: domain.score + '%', background: domain.color}"
              ></div>
            </div>
          </div>
          <div class="domain-details">
            <span class="detail-item">
              最高: {{ domain.max }}%
            </span>
            <span class="detail-item">
              最低: {{ domain.min }}%
            </span>
            <span class="detail-item">
              中位数: {{ domain.median }}%
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- AI洞察 -->
    <div class="ai-insights-section">
      <h3 class="section-title">
        <Brain class="w-5 h-5 text-purple-600" />
        AI 智能洞察
      </h3>

      <div class="insights-list">
        <div v-for="insight in aiInsights" :key="insight.id" class="insight-card">
          <div class="insight-icon" :class="insight.type">
            <component :is="insight.icon" class="w-5 h-5" />
          </div>
          <div class="insight-content">
            <h4 class="insight-title">{{ insight.title }}</h4>
            <p class="insight-text">{{ insight.content }}</p>
            <div class="insight-action">
              <button class="action-btn">{{ insight.action }}</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  BarChart3, BarChart, Users, Target, FileText, Activity,
  TrendingUp, TrendingDown, Brain, Heart, Book, Palette,
  Lightbulb, AlertCircle, CheckCircle, Star, MessageCircle
} from 'lucide-vue-next'

// Props
const props = defineProps({
  userRole: {
    type: String,
    default: 'teacher'
  }
})

// 状态
const currentPeriod = ref('本月')
const selectedChild = ref('all')
const trendChart = ref(null)
const radarChart = ref(null)

// 统计数据
const stats = ref({
  totalChildren: 28,
  avgScore: 85.6,
  totalReports: 42,
  assessmentRate: 92
})

// 家长端数据
const childName = ref('小明')
const childStats = ref({
  overallScore: 92,
  healthScore: 95,
  languageScore: 88,
  socialScore: 90
})

// 时间周期
const periods = ['本周', '本月', '本学期', '本年']

// 领域数据
const domains = ref([
  {
    name: '健康领域',
    icon: Heart,
    color: '#10B981',
    score: 88,
    max: 95,
    min: 72,
    median: 85
  },
  {
    name: '语言领域',
    icon: Book,
    color: '#3B82F6',
    score: 82,
    max: 92,
    min: 68,
    median: 80
  },
  {
    name: '社会领域',
    icon: Users,
    color: '#F59E0B',
    score: 79,
    max: 90,
    min: 65,
    median: 78
  },
  {
    name: '科学领域',
    icon: Lightbulb,
    color: '#8B5CF6',
    score: 85,
    max: 93,
    min: 70,
    median: 83
  },
  {
    name: '艺术领域',
    icon: Palette,
    color: '#EC4899',
    score: 90,
    max: 96,
    min: 78,
    median: 88
  }
])

// AI洞察
const aiInsights = ref([
  {
    id: 1,
    type: 'success',
    icon: CheckCircle,
    title: '整体发展良好',
    content: '班级整体发展水平超过同龄平均值12%，其中艺术领域表现尤为突出',
    action: '查看详情'
  },
  {
    id: 2,
    type: 'warning',
    icon: AlertCircle,
    title: '社会能力需要关注',
    content: '3名幼儿的社会交往能力低于预期，建议增加小组合作活动',
    action: '查看名单'
  },
  {
    id: 3,
    type: 'info',
    icon: Lightbulb,
    title: '发展建议',
    content: '基于近期数据分析，建议加强语言表达训练，可提升整体沟通能力',
    action: '查看方案'
  }
])

// 初始化图表
const initCharts = () => {
  // 趋势图
  if (trendChart.value) {
    const trendChartInstance = echarts.init(trendChart.value)
    const trendOption = {
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['健康', '语言', '社会', '科学', '艺术']
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: ['1月', '2月', '3月', '4月', '5月', '6月']
      },
      yAxis: {
        type: 'value',
        max: 100
      },
      series: [
        {
          name: '健康',
          type: 'line',
          smooth: true,
          data: [82, 84, 85, 87, 88, 88],
          itemStyle: { color: '#10B981' }
        },
        {
          name: '语言',
          type: 'line',
          smooth: true,
          data: [78, 79, 80, 81, 82, 82],
          itemStyle: { color: '#3B82F6' }
        },
        {
          name: '社会',
          type: 'line',
          smooth: true,
          data: [75, 76, 77, 78, 79, 79],
          itemStyle: { color: '#F59E0B' }
        },
        {
          name: '科学',
          type: 'line',
          smooth: true,
          data: [80, 82, 83, 84, 85, 85],
          itemStyle: { color: '#8B5CF6' }
        },
        {
          name: '艺术',
          type: 'line',
          smooth: true,
          data: [85, 87, 88, 89, 90, 90],
          itemStyle: { color: '#EC4899' }
        }
      ]
    }
    trendChartInstance.setOption(trendOption)

    // 响应式
    window.addEventListener('resize', () => {
      trendChartInstance.resize()
    })
  }

  // 雷达图
  if (radarChart.value) {
    const radarChartInstance = echarts.init(radarChart.value)
    const radarOption = {
      tooltip: {},
      radar: {
        indicator: [
          { name: '健康', max: 100 },
          { name: '语言', max: 100 },
          { name: '社会', max: 100 },
          { name: '科学', max: 100 },
          { name: '艺术', max: 100 }
        ]
      },
      series: [{
        type: 'radar',
        data: [
          {
            value: [88, 82, 79, 85, 90],
            name: '班级平均',
            areaStyle: {
              color: 'rgba(147, 51, 234, 0.2)'
            },
            lineStyle: {
              color: '#9333EA'
            }
          }
        ]
      }]
    }
    radarChartInstance.setOption(radarOption)

    // 响应式
    window.addEventListener('resize', () => {
      radarChartInstance.resize()
    })
  }
}

onMounted(() => {
  nextTick(() => {
    initCharts()
  })
})
</script>

<style scoped>
.analysis-container {
  @apply px-3 sm:px-4 lg:px-6 py-4 max-w-7xl mx-auto;
}

/* 统计概览 */
.stats-overview {
  @apply mb-6;
}

.section-title {
  @apply text-lg font-semibold text-gray-900 mb-3 flex items-center space-x-2;
}

.stats-grid {
  @apply grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4;
}

.stat-card {
  @apply rounded-xl p-4 text-white relative overflow-hidden;
}

.gradient-blue {
  @apply bg-gradient-to-br from-blue-500 to-blue-600;
}

.gradient-green {
  @apply bg-gradient-to-br from-green-500 to-green-600;
}

.gradient-purple {
  @apply bg-gradient-to-br from-purple-500 to-purple-600;
}

.gradient-orange {
  @apply bg-gradient-to-br from-orange-500 to-orange-600;
}

.stat-icon {
  @apply w-10 h-10 bg-white/20 rounded-lg flex items-center justify-center mb-3;
}

.stat-content {
  @apply relative z-10;
}

.stat-value {
  @apply text-2xl font-bold;
}

.stat-label {
  @apply text-xs opacity-90 mt-1;
}

.stat-trend {
  @apply flex items-center space-x-1 text-xs mt-2 opacity-90;
}

.stat-trend.up {
  @apply text-green-100;
}

.stat-trend.down {
  @apply text-red-100;
}

/* 图表 */
.chart-section {
  @apply bg-white rounded-xl shadow-sm border border-gray-100 p-4 mb-6;
}

.chart-header {
  @apply flex items-center justify-between mb-4;
}

.chart-title {
  @apply text-base font-semibold text-gray-900;
}

.chart-controls {
  @apply flex space-x-2;
}

.period-btn {
  @apply px-3 py-1 text-xs text-gray-600 rounded-lg hover:bg-gray-100;
}

.period-btn.active {
  @apply bg-purple-50 text-purple-600 font-medium;
}

.child-select {
  @apply px-3 py-1 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.chart-container {
  @apply h-64 sm:h-80;
}

/* 领域对比 */
.domain-comparison {
  @apply mb-6;
}

.domain-list {
  @apply bg-white rounded-xl shadow-sm border border-gray-100 p-4 space-y-4;
}

.domain-item {
  @apply space-y-2;
}

.domain-header {
  @apply flex items-center justify-between;
}

.domain-info {
  @apply flex items-center space-x-2;
}

.domain-icon {
  @apply w-5 h-5;
}

.domain-name {
  @apply text-sm font-medium text-gray-900;
}

.domain-score {
  @apply text-lg font-bold;
}

.domain-progress {
  @apply w-full;
}

.progress-bar {
  @apply h-2 bg-gray-100 rounded-full overflow-hidden;
}

.progress-fill {
  @apply h-full rounded-full transition-all duration-300;
}

.domain-details {
  @apply flex space-x-4 text-xs text-gray-500;
}

.detail-item {
  @apply flex items-center;
}

/* AI洞察 */
.ai-insights-section {
  @apply mb-6;
}

.insights-list {
  @apply space-y-3;
}

.insight-card {
  @apply bg-white rounded-xl shadow-sm border border-gray-100 p-4 flex space-x-3;
}

.insight-icon {
  @apply w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0;
}

.insight-icon.success {
  @apply bg-green-100 text-green-600;
}

.insight-icon.warning {
  @apply bg-orange-100 text-orange-600;
}

.insight-icon.info {
  @apply bg-blue-100 text-blue-600;
}

.insight-content {
  @apply flex-1;
}

.insight-title {
  @apply font-semibold text-gray-900 text-sm mb-1;
}

.insight-text {
  @apply text-xs text-gray-600 mb-2;
}

.insight-action {
  @apply mt-2;
}

.action-btn {
  @apply px-3 py-1 bg-purple-50 text-purple-600 text-xs rounded-lg font-medium hover:bg-purple-100;
}

/* 响应式 */
@media (max-width: 640px) {
  .stats-grid {
    @apply grid-cols-2 gap-2;
  }

  .stat-card {
    @apply p-3;
  }

  .stat-value {
    @apply text-xl;
  }
}
</style>
