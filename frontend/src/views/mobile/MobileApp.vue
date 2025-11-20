<template>
  <div class="max-w-md mx-auto bg-white min-h-screen relative">
    <!-- 主内容区域 -->
    <div class="min-h-screen">
      <component :is="currentView" />
    </div>

    <!-- 底部导航栏 -->
    <div class="fixed bottom-0 left-0 right-0 max-w-md mx-auto bg-white border-t border-gray-200 shadow-lg">
      <div class="grid grid-cols-5 h-16">
        <button
          v-for="tab in bottomTabs"
          :key="tab.key"
          @click="activeTab = tab.key"
          :class="[
            'flex flex-col items-center justify-center space-y-1 transition-colors',
            activeTab === tab.key ? 'text-purple-600' : 'text-gray-400'
          ]"
        >
          <component :is="tab.icon" class="w-5 h-5" />
          <span class="text-[10px] font-medium">{{ tab.label }}</span>
        </button>
      </div>
    </div>

    <!-- 悬浮添加按钮 -->
    <button
      v-if="activeTab === 'home' && userRole === 'teacher'"
      @click="showQuickAdd = true"
      class="fixed bottom-20 right-4 w-14 h-14 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full shadow-lg flex items-center justify-center text-white active:scale-95 transition-transform"
    >
      <Plus class="w-7 h-7" />
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  Home, Users, FileText, User, Plus, Brain,
  Share2, Camera, BarChart3
} from 'lucide-vue-next'
import HomeView from './views/HomeView.vue'
import ChildrenView from './views/ChildrenView.vue'
import ReportsView from './views/ReportsView.vue'
import KnowledgeGraphView from './views/KnowledgeGraphView.vue'
import ProfileView from './views/ProfileView.vue'

// 用户角色 (teacher/parent)
const userRole = ref('teacher')
const activeTab = ref('home')
const showQuickAdd = ref(false)

// 根据角色动态调整底部导航
const bottomTabs = computed(() => {
  if (userRole.value === 'teacher') {
    return [
      { key: 'home', label: '首页', icon: Home },
      { key: 'children', label: '幼儿', icon: Users },
      { key: 'knowledge', label: '知识图谱', icon: Share2 },
      { key: 'reports', label: '报告', icon: FileText },
      { key: 'profile', label: '我的', icon: User }
    ]
  } else {
    return [
      { key: 'home', label: '首页', icon: Home },
      { key: 'records', label: '记录', icon: Camera },
      { key: 'knowledge', label: '成长标准', icon: Brain },
      { key: 'reports', label: '报告', icon: BarChart3 },
      { key: 'profile', label: '我的', icon: User }
    ]
  }
})

// 动态组件映射
const currentView = computed(() => {
  const viewMap = {
    home: HomeView,
    children: ChildrenView,
    reports: ReportsView,
    knowledge: KnowledgeGraphView,
    profile: ProfileView,
    records: HomeView // 暂时复用，后续创建独立组件
  }
  return viewMap[activeTab.value] || HomeView
})

onMounted(() => {
  // 从本地存储获取用户角色
  const storedRole = localStorage.getItem('userRole')
  if (storedRole) {
    userRole.value = storedRole
  }
})
</script>

<style>
/* 移动端适配 */
@media (max-width: 768px) {
  .max-w-md {
    max-width: 100%;
  }
}

/* 防止iOS橡皮筋效果 */
body {
  position: fixed;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* 美化滚动条 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style>