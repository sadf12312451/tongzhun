<template>
  <div class="home-container min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <!-- 顶部导航栏 -->
    <nav class="bg-white shadow-lg sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center">
            <span class="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              🎓 智慧幼教 AI 评估系统
            </span>
          </div>
          <div class="flex space-x-4">
            <button class="text-gray-600 hover:text-gray-900">关于我们</button>
            <button class="text-gray-600 hover:text-gray-900">帮助文档</button>
            <button class="btn-primary">登录</button>
          </div>
        </div>
      </div>
    </nav>

    <!-- 主内容区域 -->
    <div class="max-w-7xl mx-auto px-4 py-12">
      <!-- Hero 区域 -->
      <div class="text-center mb-16">
        <h1 class="text-5xl font-bold text-gray-900 mb-4">
          智能化幼儿发展评估平台
        </h1>
        <p class="text-xl text-gray-600 max-w-3xl mx-auto">
          基于国家政策标准，融合人工智能技术，为幼儿教育提供科学、精准、个性化的发展评估解决方案
        </p>
        <div class="mt-8 flex justify-center space-x-4">
          <button @click="showUploadDialog = true" class="btn-primary text-lg px-8 py-3">
            🚀 立即开始评估
          </button>
          <button class="btn-secondary text-lg px-8 py-3">
            📊 查看演示
          </button>
        </div>
      </div>

      <!-- 核心功能卡片 -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
        <div v-for="feature in features" :key="feature.id"
             class="card hover:shadow-xl transition-shadow duration-300 cursor-pointer"
             @click="navigateTo(feature.route)">
          <div class="text-4xl mb-4">{{ feature.icon }}</div>
          <h3 class="text-xl font-bold text-gray-900 mb-2">{{ feature.title }}</h3>
          <p class="text-gray-600">{{ feature.description }}</p>
          <div class="mt-4 flex flex-wrap gap-2">
            <span v-for="tag in feature.tags" :key="tag"
                  class="px-2 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
              {{ tag }}
            </span>
          </div>
        </div>
      </div>

      <!-- 数据统计展示 -->
      <div class="bg-white rounded-2xl shadow-lg p-8 mb-16">
        <h2 class="text-3xl font-bold text-center mb-8">系统数据概览</h2>
        <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div v-for="stat in stats" :key="stat.label" class="text-center">
            <div class="text-4xl font-bold text-primary-600 mb-2">
              <span class="counter">{{ stat.value }}</span>{{ stat.unit }}
            </div>
            <div class="text-gray-600">{{ stat.label }}</div>
          </div>
        </div>
      </div>

      <!-- 技术创新亮点 -->
      <div class="mb-16">
        <h2 class="text-3xl font-bold text-center mb-8">核心创新技术</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div v-for="innovation in innovations" :key="innovation.id"
               class="flex items-start space-x-4 bg-white p-6 rounded-lg shadow">
            <div class="text-3xl">{{ innovation.icon }}</div>
            <div>
              <h3 class="text-xl font-bold mb-2">{{ innovation.title }}</h3>
              <p class="text-gray-600">{{ innovation.description }}</p>
              <div class="mt-2">
                <span class="text-sm text-orange-600 font-semibold">
                  创新等级: {{ '⭐'.repeat(innovation.level) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 快速操作区域 -->
      <div class="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl p-8 text-white">
        <h2 class="text-3xl font-bold mb-6">快速开始</h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <button @click="handleQuickAction('upload')"
                  class="bg-white/20 hover:bg-white/30 p-4 rounded-lg transition-colors">
            <div class="text-2xl mb-2">📤</div>
            <div class="font-semibold">上传数据</div>
            <div class="text-sm opacity-90">Excel批量导入</div>
          </button>
          <button @click="handleQuickAction('text')"
                  class="bg-white/20 hover:bg-white/30 p-4 rounded-lg transition-colors">
            <div class="text-2xl mb-2">✍️</div>
            <div class="font-semibold">文本评价</div>
            <div class="text-sm opacity-90">智能提取评分</div>
          </button>
          <button @click="handleQuickAction('report')"
                  class="bg-white/20 hover:bg-white/30 p-4 rounded-lg transition-colors">
            <div class="text-2xl mb-2">📊</div>
            <div class="font-semibold">生成报告</div>
            <div class="text-sm opacity-90">一键导出报告</div>
          </button>
        </div>
      </div>
    </div>

    <!-- 上传对话框 -->
    <div v-if="showUploadDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl p-8 max-w-2xl w-full mx-4">
        <h2 class="text-2xl font-bold mb-6">选择数据输入方式</h2>
        <div class="grid grid-cols-2 gap-4 mb-6">
          <div class="border-2 border-gray-200 hover:border-primary-500 rounded-lg p-6 cursor-pointer transition-colors">
            <div class="text-3xl mb-2">📁</div>
            <h3 class="font-bold mb-1">Excel 批量上传</h3>
            <p class="text-sm text-gray-600">支持批量导入幼儿数据</p>
          </div>
          <div class="border-2 border-gray-200 hover:border-primary-500 rounded-lg p-6 cursor-pointer transition-colors">
            <div class="text-3xl mb-2">📝</div>
            <h3 class="font-bold mb-1">文本智能提取</h3>
            <p class="text-sm text-gray-600">LLM 自动提取评分</p>
          </div>
        </div>
        <div class="flex justify-end space-x-4">
          <button @click="showUploadDialog = false" class="btn-secondary">取消</button>
          <button class="btn-primary">继续</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const showUploadDialog = ref(false)

// 功能特性数据
const features = ref([
  {
    id: 1,
    icon: '👶',
    title: '幼儿管理',
    description: '全面管理幼儿基本信息，支持批量导入和个体录入，实时追踪成长数据',
    tags: ['信息管理', '批量导入', '成长追踪'],
    route: '/children'
  },
  {
    id: 2,
    icon: '🎯',
    title: '智能评估',
    description: '基于国家政策标准，结合AI技术进行五大领域发展评估，精准定位发展水平',
    tags: ['政策标准', 'AI分析', '五大领域'],
    route: '/assessment'
  },
  {
    id: 3,
    icon: '📈',
    title: '报告生成',
    description: '一键生成专业评估报告，支持PDF、Word等6种格式，包含个性化建议',
    tags: ['多格式', '个性化', '专业报告'],
    route: '/report'
  }
])

// 统计数据
const stats = ref([
  { label: '累计评估', value: '218', unit: '名' },
  { label: '准确率', value: '97.4', unit: '%' },
  { label: '处理速度', value: '41', unit: 'ms' },
  { label: '满意度', value: '4.8', unit: '/5' }
])

// 创新技术
const innovations = ref([
  {
    id: 1,
    icon: '🧠',
    title: '政策知识图谱',
    description: '国内首创，将国家政策标准数字化为知识图谱，298个实体+819条关系',
    level: 3
  },
  {
    id: 2,
    icon: '🔬',
    title: '智能数据生成器',
    description: '基于统计规律生成高质量测试数据，经218名真实幼儿数据验证',
    level: 3
  },
  {
    id: 3,
    icon: '🤖',
    title: 'RAG智能检索',
    description: '本地向量化政策文档，实现智能语义检索和政策匹配',
    level: 2
  },
  {
    id: 4,
    icon: '📊',
    title: '迁移学习架构',
    description: '预训练模型快速适应，仅需50-100条数据即可完成微调',
    level: 2
  }
])

// 导航函数
const navigateTo = (route) => {
  router.push(route)
}

// 快速操作处理
const handleQuickAction = (action) => {
  switch(action) {
    case 'upload':
      showUploadDialog.value = true
      break
    case 'text':
      router.push('/assessment')
      break
    case 'report':
      router.push('/report')
      break
  }
}
</script>

<style scoped>
/* 数字滚动动画 */
@keyframes countUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.counter {
  animation: countUp 1s ease-out;
}

/* 卡片悬停效果 */
.card {
  transition: all 0.3s ease;
}

.card:hover {
  transform: translateY(-5px);
}
</style>