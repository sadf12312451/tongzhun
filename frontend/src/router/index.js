import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '@/components/LoginView.vue'
import ResponsiveLayout from '@/components/ResponsiveLayout.vue'
import Home from '../views/home/Home.vue'

const routes = [
  {
    path: '/',
    redirect: '/login'  // 改为直接进入应用，跳过登录
  },
  // 暂时注释掉登录路由
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { title: '登录 - 智慧幼教AI评估系统', requiresAuth: false }
  },
  {
    path: '/app',
    name: 'App',
    component: ResponsiveLayout,
    meta: { title: '智慧幼教AI评估系统', requiresAuth: false }  // 改为不需要登录
  },
  // 旧版路由（暂时保留）
  {
    path: '/old-home',
    name: 'OldHome',
    component: Home,
    meta: { title: '智慧幼教AI评估系统' }
  },
  {
    path: '/children',
    name: 'Children',
    component: () => import('../views/children/Children.vue'),
    meta: { title: '幼儿管理', requiresAuth: true }
  },
  {
    path: '/assessment',
    name: 'Assessment',
    component: () => import('../views/assessment/Assessment.vue'),
    meta: { title: '发展评估', requiresAuth: true }
  },
  {
    path: '/assessment/:id',
    name: 'AssessmentDetail',
    component: () => import('../components/views/AssessmentView.vue'),
    meta: { title: '评估详情', requiresAuth: false }
  },
  {
    path: '/report',
    name: 'Report',
    component: () => import('../views/report/Report.vue'),
    meta: { title: '报告生成', requiresAuth: true }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: () => import('../views/analysis/Analysis.vue'),
    meta: { title: '数据分析', requiresAuth: true }
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title || '智慧幼教AI评估系统'

  const token = localStorage.getItem('token')

  // 添加清理检查，防止token清除不彻底
  if (!token) {
    // 确保清除所有认证信息
    localStorage.removeItem('userInfo')
    localStorage.removeItem('refreshToken')
  }

  if (to.meta.requiresAuth && !token) {
    // 需要登录但没有token，跳转到登录页
    next('/login')
  } else if (to.path === '/login' && token) {
    // 已登录用户访问登录页，跳转到应用首页
    // 添加额外检查，确保token有效
    next('/app')
  } else {
    next()
  }
})

export default router