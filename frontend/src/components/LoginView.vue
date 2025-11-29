<template>
  <div class="login-container">
    <div class="login-card">
      <!-- Logo 和标题 -->
      <div class="login-header">
        <div class="logo">
          <Sparkles class="logo-icon" />
        </div>
        <h1 class="title">智慧幼教 AI 评估系统</h1>
        <p class="subtitle">基于国家政策标准 · AI 智能评估</p>
      </div>

      <!-- 角色选择 -->
      <div class="role-selector">
        <button
          v-for="role in roles"
          :key="role.value"
          @click="selectedRole = role.value"
          :class="['role-btn', { active: selectedRole === role.value }]"
        >
          <component :is="role.icon" class="role-icon" />
          <span>{{ role.label }}</span>
        </button>
      </div>

      <!-- 登录表单 -->
      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <div class="input-wrapper">
            <User class="input-icon" />
            <input
              v-model="loginForm.username"
              type="text"
              placeholder="请输入账号"
              class="input-field"
              required
            />
          </div>
        </div>

        <div class="form-group">
          <div class="input-wrapper">
            <Lock class="input-icon" />
            <input
              v-model="loginForm.password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请输入密码"
              class="input-field"
              required
            />
            <button
              type="button"
              @click="showPassword = !showPassword"
              class="toggle-password"
            >
              <component :is="showPassword ? EyeOff : Eye" class="w-5 h-5" />
            </button>
          </div>
        </div>

        <div class="form-options">
          <label class="remember-me">
            <input type="checkbox" v-model="rememberMe" />
            <span>记住我</span>
          </label>
          <button type="button" class="forgot-password">
            忘记密码？
          </button>
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="login-btn"
        >
          <Loader2 v-if="loading" class="loading-icon" />
          <span>{{ loading ? '登录中...' : '登 录' }}</span>
        </button>
      </form>

      <!-- 测试账号提示 -->
      <div class="test-accounts">
        <p class="test-title">测试账号</p>
        <div class="test-list">
          <div class="test-item">
            <span class="test-role">教师：</span>
            <code @click="fillTestAccount('test_teacher', '123456')">
              test_teacher / 123456
            </code>
          </div>
          <div class="test-item">
            <span class="test-role">家长：</span>
            <code @click="fillTestAccount('parent001', 'parent123')">
              parent001 / parent123
            </code>
          </div>
          <div class="test-item">
            <span class="test-role">管理员：</span>
            <code @click="fillTestAccount('admin', 'admin123')">
              admin / admin123
            </code>
          </div>
        </div>
      </div>

      <!-- 底部信息 -->
      <div class="login-footer">
        <p class="stats-info">
          <span>298 实体</span>
          <span class="dot">·</span>
          <span>819 关系</span>
          <span class="dot">·</span>
          <span>97.4% 准确率</span>
        </p>
      </div>
    </div>

    <!-- 装饰元素 -->
    <div class="decoration decoration-1"></div>
    <div class="decoration decoration-2"></div>
    <div class="decoration decoration-3"></div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  Sparkles, User, Lock, Eye, EyeOff,
  Loader2, GraduationCap, Users
} from 'lucide-vue-next'
import { login } from '@/api/auth'

const router = useRouter()

// 角色选项
const roles = [
  { value: 'teacher', label: '教师端', icon: GraduationCap },
  { value: 'parent', label: '家长端', icon: Users }
]

// 表单数据
const selectedRole = ref('teacher')
const loginForm = reactive({
  username: '',
  password: ''
})
const showPassword = ref(false)
const rememberMe = ref(false)
const loading = ref(false)

// 填充测试账号
const fillTestAccount = (username, password) => {
  loginForm.username = username
  loginForm.password = password
  // 根据账号类型自动选择角色
  if (username.includes('parent')) {
    selectedRole.value = 'parent'
  } else {
    selectedRole.value = 'teacher'  // 教师和管理员都选教师端
  }
}

// 处理登录
const handleLogin = async () => {
  if (loading.value) return

  loading.value = true
  try {
    // 调用登录API
    const res = await login({
      username: loginForm.username,
      password: loginForm.password,
      role: selectedRole.value
    })

    if (res.code === 200) {
      // 保存token和用户信息
      localStorage.setItem('token', res.data.token)
      localStorage.setItem('refreshToken', res.data.refresh_token)
      localStorage.setItem('userInfo', JSON.stringify(res.data.user))
      localStorage.setItem('userRole', res.data.user.role)

      // 如果选择记住我，保存用户名
      if (rememberMe.value) {
        localStorage.setItem('rememberedUsername', loginForm.username)
      } else {
        localStorage.removeItem('rememberedUsername')
      }

      // 显示成功提示
      console.log('登录成功:', res.data.user.full_name)

      // 跳转到首页
      setTimeout(() => {
        router.push('/app')
      }, 500)
    }
  } catch (error) {
    console.error('登录失败:', error)
    alert(error.response?.data?.detail || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}

// 页面加载时检查记住的用户名
onMounted(() => {
  const rememberedUsername = localStorage.getItem('rememberedUsername')
  if (rememberedUsername) {
    loginForm.username = rememberedUsername
    rememberMe.value = true
  }

  // 如果已登录，直接跳转
  const token = localStorage.getItem('token')
  if (token) {
    router.push('/app')
  }
})
</script>

<style scoped>
.login-container {
  @apply min-h-screen flex items-center justify-center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

.login-card {
  @apply bg-white rounded-2xl shadow-2xl p-8 sm:p-10 w-full max-w-md mx-4;
  position: relative;
  z-index: 10;
}

.login-header {
  @apply text-center mb-8;
}

.logo {
  @apply w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl;
  @apply flex items-center justify-center mx-auto mb-4;
}

.logo-icon {
  @apply w-8 h-8 text-white;
}

.title {
  @apply text-2xl font-bold text-gray-800 mb-2;
}

.subtitle {
  @apply text-sm text-gray-500;
}

.role-selector {
  @apply grid grid-cols-2 gap-3 mb-6;
}

.role-btn {
  @apply flex flex-col items-center justify-center p-4 rounded-xl;
  @apply border-2 border-gray-200 transition-all cursor-pointer;
  @apply hover:border-purple-400;
}

.role-btn.active {
  @apply border-purple-500 bg-purple-50;
}

.role-btn.active .role-icon {
  @apply text-purple-600;
}

.role-icon {
  @apply w-6 h-6 text-gray-400 mb-1;
}

.login-form {
  @apply space-y-4;
}

.form-group {
  @apply relative;
}

.input-wrapper {
  @apply relative;
}

.input-icon {
  @apply absolute left-3 top-1/2 transform -translate-y-1/2;
  @apply w-5 h-5 text-gray-400;
}

.input-field {
  @apply w-full pl-10 pr-4 py-3 rounded-lg border border-gray-300;
  @apply focus:outline-none focus:border-purple-500 focus:ring-2 focus:ring-purple-200;
  @apply transition-all;
}

.toggle-password {
  @apply absolute right-3 top-1/2 transform -translate-y-1/2;
  @apply text-gray-400 hover:text-gray-600 transition-colors;
}

.form-options {
  @apply flex items-center justify-between mb-6;
}

.remember-me {
  @apply flex items-center gap-2 cursor-pointer;
  @apply text-sm text-gray-600;
}

.remember-me input {
  @apply cursor-pointer;
}

.forgot-password {
  @apply text-sm text-purple-600 hover:text-purple-700 transition-colors;
}

.login-btn {
  @apply w-full py-3 rounded-lg font-medium;
  @apply bg-gradient-to-r from-purple-600 to-pink-600;
  @apply text-white hover:from-purple-700 hover:to-pink-700;
  @apply transition-all transform hover:scale-[1.02];
  @apply flex items-center justify-center gap-2;
  @apply disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none;
}

.loading-icon {
  @apply w-5 h-5 animate-spin;
}

.test-accounts {
  @apply mt-6 pt-6 border-t border-gray-200;
}

.test-title {
  @apply text-xs text-gray-500 mb-2;
}

.test-list {
  @apply space-y-1;
}

.test-item {
  @apply text-xs text-gray-600;
}

.test-role {
  @apply text-gray-500;
}

.test-item code {
  @apply bg-gray-100 px-2 py-1 rounded cursor-pointer;
  @apply hover:bg-purple-100 hover:text-purple-700 transition-colors;
}

.login-footer {
  @apply mt-8 text-center;
}

.stats-info {
  @apply text-xs text-gray-400 flex items-center justify-center gap-2;
}

.dot {
  @apply text-gray-300;
}

/* 装饰元素 */
.decoration {
  @apply absolute rounded-full opacity-10;
  background: white;
}

.decoration-1 {
  width: 200px;
  height: 200px;
  top: -100px;
  left: -100px;
}

.decoration-2 {
  width: 300px;
  height: 300px;
  bottom: -150px;
  right: -150px;
}

.decoration-3 {
  width: 150px;
  height: 150px;
  top: 50%;
  right: -75px;
}

/* 响应式优化 */
@media (max-width: 640px) {
  .login-card {
    @apply p-6;
  }

  .title {
    @apply text-xl;
  }

  .role-btn {
    @apply p-3;
  }
}
</style>