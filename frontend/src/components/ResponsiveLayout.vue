<template>
  <div class="app-container" :class="{ 'menu-open': showMobileMenu }">
    <!-- PC端侧边栏 -->
    <aside class="sidebar" v-if="!isMobile">
      <div class="sidebar-header">
        <div class="flex items-center space-x-3 mb-6">
          <Brain class="w-10 h-10 text-purple-600" />
          <div>
            <h1 class="text-xl font-bold text-gray-900">智慧幼教AI</h1>
            <p class="text-xs text-gray-500">政策标准数字化评估系统</p>
          </div>
        </div>
        <div class="user-card">
          <div class="avatar">{{ userAvatar }}</div>
          <div class="flex-1">
            <p class="font-semibold text-gray-900">{{ userName }}</p>
            <p class="text-sm text-gray-500">{{ userRoleText }}</p>
          </div>
        </div>
      </div>

      <nav class="sidebar-nav">
        <button
          v-for="item in navigationItems"
          :key="item.key"
          @click="activeView = item.key"
          :class="[
            'nav-item group',
            activeView === item.key ? 'active' : ''
          ]"
        >
          <component :is="item.icon" class="w-5 h-5" />
          <span class="flex-1">{{ item.label }}</span>
          <span v-if="item.badge" class="badge">{{ item.badge }}</span>
        </button>
      </nav>

      <div class="sidebar-footer">
        <button @click="switchRole" class="switch-role-btn">
          <RefreshCw class="w-4 h-4" />
          <span>切换角色</span>
        </button>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <!-- 顶部栏 -->
      <header class="top-header">
        <div class="header-left">
          <button @click="showMobileMenu = true" class="menu-btn" v-if="isMobile">
            <Menu class="w-6 h-6" />
          </button>
          <h2 class="page-title">{{ currentViewTitle }}</h2>
        </div>

        <div class="header-right">
          <button class="icon-btn relative" v-if="!isMobile">
            <Search class="w-5 h-5" />
          </button>
          <button class="icon-btn relative">
            <Bell class="w-5 h-5" />
            <span v-if="hasNotifications" class="notification-dot"></span>
          </button>
          <button @click="switchRole" class="role-switch-btn" v-if="!isMobile">
            {{ userRole === 'teacher' ? '教师' : '家长' }}
          </button>
        </div>
      </header>

      <!-- 内容区域 -->
      <div class="content-area">
        <transition name="fade" mode="out-in">
          <component
            :is="currentComponent"
            :user-role="userRole"
            :is-mobile="isMobile"
            @switchView="handleSwitchView"
          />
        </transition>
      </div>

      <!-- 移动端底部导航 -->
      <nav class="mobile-nav" v-if="isMobile">
        <button
          v-for="item in mobileNavItems"
          :key="item.key"
          @click="activeView = item.key"
          :class="[
            'mobile-nav-item',
            activeView === item.key ? 'active' : ''
          ]"
        >
          <component :is="item.icon" class="w-5 h-5" />
          <span class="text-[10px]">{{ item.label }}</span>
        </button>
      </nav>
    </main>

    <!-- 移动端侧边菜单 -->
    <transition name="slide">
      <div v-if="showMobileMenu && isMobile" class="mobile-menu-overlay" @click="showMobileMenu = false">
        <div class="mobile-menu" @click.stop>
          <div class="menu-header">
            <div class="flex items-center space-x-3">
              <Brain class="w-8 h-8 text-purple-600" />
              <span class="text-lg font-bold">智慧幼教AI</span>
            </div>
            <button @click="showMobileMenu = false">
              <X class="w-6 h-6" />
            </button>
          </div>

          <div class="menu-user">
            <div class="avatar">{{ userAvatar }}</div>
            <div>
              <p class="font-semibold">{{ userName }}</p>
              <p class="text-sm text-gray-500">{{ userRoleText }}</p>
            </div>
          </div>

          <nav class="menu-nav">
            <button
              v-for="item in navigationItems"
              :key="item.key"
              @click="selectMobileNav(item.key)"
              :class="[
                'menu-item',
                activeView === item.key ? 'active' : ''
              ]"
            >
              <component :is="item.icon" class="w-5 h-5" />
              <span>{{ item.label }}</span>
            </button>
          </nav>

          <button @click="switchRole" class="menu-switch-role">
            <RefreshCw class="w-4 h-4" />
            <span>切换为{{ userRole === 'teacher' ? '家长' : '教师' }}端</span>
          </button>
        </div>
      </div>
    </transition>

    <!-- 悬浮操作按钮 -->
    <button
      v-if="showFloatingButton"
      @click="handleQuickAction"
      class="floating-btn"
    >
      <Plus class="w-6 h-6" />
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, shallowRef } from 'vue'
import {
  Home, Users, FileText, User, Plus, Brain, Share2,
  Camera, BarChart3, Bell, Search, Menu, X, RefreshCw,
  BookOpen, Activity, Settings, TrendingUp, MessageSquare
} from 'lucide-vue-next'

// 导入视图组件
import HomeView from './views/HomeView.vue'
import ChildrenView from './views/ChildrenView.vue'
import KnowledgeGraphView from './views/KnowledgeGraphView.vue'
import ReportsView from './views/ReportsView.vue'
import RecordsView from './views/RecordsView.vue'
import AnalysisView from './views/AnalysisView.vue'
import ProfileView from './views/ProfileView.vue'
import AIChatView from './views/AIChatView.vue'

// 状态管理
const userRole = ref('teacher')
const activeView = ref('home')
const showMobileMenu = ref(false)
const hasNotifications = ref(true)
const isMobile = ref(false)

// 用户信息
const userName = computed(() => userRole.value === 'teacher' ? '王老师' : '李妈妈')
const userAvatar = computed(() => userRole.value === 'teacher' ? '王' : '李')
const userRoleText = computed(() => userRole.value === 'teacher' ? '大班教师' : '小明家长')

// 当前视图标题
const currentViewTitle = computed(() => {
  const titles = {
    home: '工作台',
    children: '幼儿管理',
    knowledge: '知识图谱',
    reports: '评估报告',
    records: userRole.value === 'teacher' ? '观察记录' : '成长记录',
    analysis: '数据分析',
    profile: '个人中心',
    chat: 'AI 智能助手'
  }
  return titles[activeView.value] || '首页'
})

// PC端完整导航
const navigationItems = computed(() => {
  const common = [
    { key: 'home', label: '工作台', icon: Home },
    { key: 'knowledge', label: '知识图谱', icon: Share2 },
    { key: 'reports', label: '评估报告', icon: FileText, badge: '3' },
    { key: 'chat', label: 'AI 助手', icon: MessageSquare, badge: 'NEW' }
  ]

  if (userRole.value === 'teacher') {
    return [
      common[0], // 工作台
      { key: 'children', label: '幼儿管理', icon: Users },
      common[1], // 知识图谱
      common[2], // 评估报告
      { key: 'records', label: '观察记录', icon: BookOpen },
      { key: 'analysis', label: '数据分析', icon: TrendingUp },
      common[3], // AI 助手
      { key: 'profile', label: '个人中心', icon: User }
    ]
  } else {
    return [
      common[0], // 工作台
      { key: 'records', label: '成长记录', icon: Camera },
      common[1], // 知识图谱
      common[2], // 评估报告
      { key: 'activity', label: '班级动态', icon: Activity },
      common[3], // AI 助手
      { key: 'profile', label: '个人中心', icon: User }
    ]
  }
})

// 移动端精简导航
const mobileNavItems = computed(() => {
  if (userRole.value === 'teacher') {
    return [
      { key: 'home', label: '首页', icon: Home },
      { key: 'children', label: '幼儿', icon: Users },
      { key: 'chat', label: 'AI', icon: MessageSquare },
      { key: 'reports', label: '报告', icon: FileText },
      { key: 'profile', label: '我的', icon: User }
    ]
  } else {
    return [
      { key: 'home', label: '首页', icon: Home },
      { key: 'records', label: '记录', icon: Camera },
      { key: 'chat', label: 'AI', icon: MessageSquare },
      { key: 'reports', label: '报告', icon: BarChart3 },
      { key: 'profile', label: '我的', icon: User }
    ]
  }
})

// 是否显示悬浮按钮
const showFloatingButton = computed(() => {
  return isMobile.value && (
    activeView.value === 'home' ||
    (activeView.value === 'records' && userRole.value === 'parent') ||
    (activeView.value === 'children' && userRole.value === 'teacher')
  )
})

// 当前组件
const currentComponent = shallowRef(HomeView)

// 监听视图变化
const updateComponent = () => {
  const componentMap = {
    home: HomeView,
    children: ChildrenView,
    knowledge: KnowledgeGraphView,
    reports: ReportsView,
    records: RecordsView,
    analysis: AnalysisView,
    profile: ProfileView,
    chat: AIChatView,
    activity: HomeView // 暂时复用
  }
  currentComponent.value = componentMap[activeView.value] || HomeView
}

// 方法
const selectMobileNav = (key) => {
  activeView.value = key
  showMobileMenu.value = false
  updateComponent()
}

const switchRole = () => {
  userRole.value = userRole.value === 'teacher' ? 'parent' : 'teacher'
  localStorage.setItem('userRole', userRole.value)
  activeView.value = 'home'
  showMobileMenu.value = false
}

const handleQuickAction = () => {
  if (userRole.value === 'teacher') {
    // 在幼儿管理页面时，打开添加幼儿弹窗
    if (activeView.value === 'children') {
      // 触发一个自定义事件，让ChildrenView组件打开添加幼儿弹窗
      window.dispatchEvent(new CustomEvent('open-add-child-modal'))
      console.log('触发添加幼儿弹窗')
    } else {
      console.log('打开快速评估')
    }
  } else {
    console.log('打开快速记录')
  }
}

// 处理视图切换
const handleSwitchView = (viewName) => {
  activeView.value = viewName
  updateComponent()
}

// 响应式检测
const checkMobile = () => {
  isMobile.value = window.innerWidth < 1024
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  updateComponent()

  // 恢复用户角色
  const storedRole = localStorage.getItem('userRole')
  if (storedRole) userRole.value = storedRole
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})

// 监听activeView变化
import { watch } from 'vue'
watch(activeView, updateComponent)
</script>

<style scoped>
.app-container {
  @apply flex h-screen bg-gray-50 overflow-hidden;
}

/* 侧边栏 */
.sidebar {
  @apply w-64 bg-white border-r border-gray-200 flex flex-col shadow-sm;
}

.sidebar-header {
  @apply p-5 border-b border-gray-100;
}

.user-card {
  @apply flex items-center space-x-3 p-3 bg-gray-50 rounded-lg;
}

.avatar {
  @apply w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white font-bold;
}

.sidebar-nav {
  @apply flex-1 p-3 overflow-y-auto;
}

.nav-item {
  @apply w-full flex items-center space-x-3 px-3 py-2.5 mb-1 rounded-lg text-gray-600 hover:bg-gray-50 transition-all duration-200;
}

.nav-item.active {
  @apply bg-gradient-to-r from-purple-50 to-pink-50 text-purple-600 font-medium;
}

.badge {
  @apply px-2 py-0.5 bg-red-500 text-white text-xs rounded-full;
}

.sidebar-footer {
  @apply p-3 border-t border-gray-100;
}

.switch-role-btn {
  @apply w-full flex items-center justify-center space-x-2 px-3 py-2 text-sm text-gray-600 hover:bg-gray-50 rounded-lg transition-colors;
}

/* 主内容区 */
.main-content {
  @apply flex-1 flex flex-col bg-gray-50;
}

.top-header {
  @apply bg-white border-b border-gray-200 px-4 lg:px-6 py-3 flex items-center justify-between;
}

.header-left {
  @apply flex items-center space-x-3;
}

.menu-btn {
  @apply p-2 -ml-2 text-gray-600 lg:hidden;
}

.page-title {
  @apply text-lg font-semibold text-gray-900;
}

.header-right {
  @apply flex items-center space-x-2;
}

.icon-btn {
  @apply p-2 text-gray-600 hover:bg-gray-50 rounded-lg transition-colors;
}

.notification-dot {
  @apply absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full;
}

.role-switch-btn {
  @apply px-3 py-1.5 text-sm bg-purple-50 text-purple-600 rounded-lg font-medium;
}

.content-area {
  @apply flex-1 overflow-y-auto pb-16 lg:pb-0;
}

/* 移动端导航 */
.mobile-nav {
  @apply fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 grid grid-cols-5 h-16 z-20;
}

.mobile-nav-item {
  @apply flex flex-col items-center justify-center space-y-0.5 text-gray-400;
}

.mobile-nav-item.active {
  @apply text-purple-600;
}

/* 移动端菜单 */
.mobile-menu-overlay {
  @apply fixed inset-0 bg-black/50 z-40;
}

.mobile-menu {
  @apply w-72 h-full bg-white shadow-xl;
}

.menu-header {
  @apply flex items-center justify-between p-4 border-b border-gray-100;
}

.menu-user {
  @apply flex items-center space-x-3 p-4 bg-gray-50;
}

.menu-nav {
  @apply p-3;
}

.menu-item {
  @apply w-full flex items-center space-x-3 px-3 py-2.5 mb-1 rounded-lg text-gray-600;
}

.menu-item.active {
  @apply bg-purple-50 text-purple-600;
}

.menu-switch-role {
  @apply flex items-center justify-center space-x-2 mx-3 mt-3 px-3 py-2 border border-gray-200 rounded-lg text-sm text-gray-600;
}

/* 悬浮按钮 */
.floating-btn {
  @apply fixed bottom-20 right-4 w-14 h-14 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full shadow-lg flex items-center justify-center text-white z-30;
  @apply active:scale-95 transition-transform;
}

/* 动画 */
.fade-enter-active, .fade-leave-active {
  @apply transition-opacity duration-200;
}

.fade-enter-from, .fade-leave-to {
  @apply opacity-0;
}

.slide-enter-active, .slide-leave-active {
  @apply transition-transform duration-300;
}

.slide-enter-from, .slide-leave-to {
  @apply -translate-x-full;
}
</style>