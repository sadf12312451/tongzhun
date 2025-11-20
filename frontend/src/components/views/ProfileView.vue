<template>
  <div class="profile-container">
    <!-- 个人信息卡片 -->
    <div class="profile-card">
      <div class="profile-bg"></div>
      <div class="profile-content">
        <div class="profile-header">
          <div class="avatar-section">
            <div class="avatar">{{ userInfo.avatar }}</div>
            <button class="avatar-edit" @click="alert('头像上传功能开发中...')">
              <Camera class="w-4 h-4" />
            </button>
          </div>
          <div class="user-info">
            <h2 class="user-name">{{ userInfo.name }}</h2>
            <p class="user-role">{{ userInfo.role }}</p>
            <p class="user-id">工号: {{ userInfo.id }}</p>
          </div>
          <button class="edit-btn" @click="showEditProfile = true">
            <Edit class="w-4 h-4" />
            编辑
          </button>
        </div>

        <div class="profile-stats">
          <template v-if="userRole === 'teacher'">
            <div class="stat-item">
              <p class="stat-value">{{ userStats.workDays }}</p>
              <p class="stat-label">工作天数</p>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <p class="stat-value">{{ userStats.assessments }}</p>
              <p class="stat-label">评估次数</p>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <p class="stat-value">{{ userStats.reports }}</p>
              <p class="stat-label">生成报告</p>
            </div>
          </template>
          <template v-else>
            <div class="stat-item">
              <p class="stat-value">{{ userStats.childAge }}</p>
              <p class="stat-label">孩子年龄</p>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <p class="stat-value">{{ userStats.recordDays }}</p>
              <p class="stat-label">记录天数</p>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <p class="stat-value">{{ userStats.photos }}</p>
              <p class="stat-label">成长照片</p>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 功能菜单 -->
    <div class="menu-section">
      <div class="menu-group">
        <h3 class="menu-title">{{ userRole === 'teacher' ? '工作管理' : '宝贝信息' }}</h3>
        <button
          v-for="item in workMenus"
          :key="item.id"
          @click="handleMenuClick(item)"
          class="menu-item"
        >
          <div class="menu-icon" :style="{backgroundColor: item.bgColor}">
            <component :is="item.icon" class="w-5 h-5" :style="{color: item.color}" />
          </div>
          <span class="menu-label">{{ item.label }}</span>
          <div class="menu-right">
            <span v-if="item.badge" class="menu-badge">{{ item.badge }}</span>
            <ChevronRight class="w-4 h-4 text-gray-400" />
          </div>
        </button>
      </div>

      <div class="menu-group">
        <h3 class="menu-title">{{ userRole === 'teacher' ? '数据与报表' : '成长数据' }}</h3>
        <button
          v-for="item in dataMenus"
          :key="item.id"
          @click="handleMenuClick(item)"
          class="menu-item"
        >
          <div class="menu-icon" :style="{backgroundColor: item.bgColor}">
            <component :is="item.icon" class="w-5 h-5" :style="{color: item.color}" />
          </div>
          <span class="menu-label">{{ item.label }}</span>
          <ChevronRight class="w-4 h-4 text-gray-400" />
        </button>
      </div>

      <div class="menu-group">
        <h3 class="menu-title">设置</h3>
        <button
          v-for="item in settingMenus"
          :key="item.id"
          @click="handleMenuClick(item)"
          class="menu-item"
        >
          <div class="menu-icon" :style="{backgroundColor: item.bgColor}">
            <component :is="item.icon" class="w-5 h-5" :style="{color: item.color}" />
          </div>
          <span class="menu-label">{{ item.label }}</span>
          <ChevronRight class="w-4 h-4 text-gray-400" />
        </button>
      </div>
    </div>

    <!-- 快速统计 -->
    <div class="quick-stats">
      <h3 class="section-title">
        <TrendingUp class="w-5 h-5 text-purple-600" />
        {{ userRole === 'teacher' ? '本月统计' : '宝贝发展' }}
      </h3>
      <div class="stats-grid" v-if="userRole === 'teacher'">
        <div class="stat-card">
          <div class="stat-header">
            <Calendar class="w-4 h-4 text-blue-600" />
            <span class="stat-name">出勤率</span>
          </div>
          <p class="stat-num">98.5%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>2.1%</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <Target class="w-4 h-4 text-green-600" />
            <span class="stat-name">完成率</span>
          </div>
          <p class="stat-num">92.3%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>5.2%</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <Award class="w-4 h-4 text-purple-600" />
            <span class="stat-name">优秀率</span>
          </div>
          <p class="stat-num">85.6%</p>
          <div class="stat-change down">
            <ArrowDown class="w-3 h-3" />
            <span>1.3%</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <Heart class="w-4 h-4 text-red-600" />
            <span class="stat-name">满意度</span>
          </div>
          <p class="stat-num">96.8%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>3.5%</span>
          </div>
        </div>
      </div>

      <!-- 家长统计 -->
      <div class="stats-grid" v-else>
        <div class="stat-card">
          <div class="stat-header">
            <Heart class="w-4 h-4 text-green-600" />
            <span class="stat-name">健康成长</span>
          </div>
          <p class="stat-num">95%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>良好</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <BookOpen class="w-4 h-4 text-blue-600" />
            <span class="stat-name">语言表达</span>
          </div>
          <p class="stat-num">88%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>进步中</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <Users class="w-4 h-4 text-orange-600" />
            <span class="stat-name">社交能力</span>
          </div>
          <p class="stat-num">82%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>提升中</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-header">
            <Sparkles class="w-4 h-4 text-purple-600" />
            <span class="stat-name">学习兴趣</span>
          </div>
          <p class="stat-num">92%</p>
          <div class="stat-change up">
            <ArrowUp class="w-3 h-3" />
            <span>浓厚</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 退出登录 -->
    <div class="logout-section">
      <button @click="handleLogout" class="logout-btn">
        <LogOut class="w-4 h-4" />
        退出登录
      </button>
    </div>

    <!-- 账号安全弹窗 -->
    <Transition name="modal">
      <div v-if="showSecuritySettings" class="modal-overlay" @click.self="showSecuritySettings = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">账号安全</h3>
            <button @click="showSecuritySettings = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="security-section">
              <h4 class="section-subtitle">修改密码</h4>
              <div class="form-group">
                <label>当前密码</label>
                <input type="password" placeholder="请输入当前密码" class="form-input" />
              </div>
              <div class="form-group">
                <label>新密码</label>
                <input type="password" placeholder="请输入新密码" class="form-input" />
              </div>
              <div class="form-group">
                <label>确认新密码</label>
                <input type="password" placeholder="请再次输入新密码" class="form-input" />
              </div>
              <button class="submit-btn">确认修改</button>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 关于我们弹窗 -->
    <Transition name="modal">
      <div v-if="showAboutUs" class="modal-overlay" @click.self="showAboutUs = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">关于我们</h3>
            <button @click="showAboutUs = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="about-section">
              <div class="app-logo">
                <Brain class="w-16 h-16 text-purple-600" />
              </div>
              <h2 class="app-name">智慧幼教AI评估系统</h2>
              <p class="app-version">版本 1.0.0</p>
              <p class="app-desc">
                基于国家标准的幼儿发展评估系统，运用AI技术为教师和家长提供专业的幼儿成长评估和指导服务。
              </p>
              <div class="team-info">
                <p>© 2025 智慧幼教团队</p>
                <p>技术支持：AI创新实验室</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 帮助与反馈弹窗 -->
    <Transition name="modal">
      <div v-if="showHelpFeedback" class="modal-overlay" @click.self="showHelpFeedback = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">帮助与反馈</h3>
            <button @click="showHelpFeedback = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="help-section">
              <h4 class="section-subtitle">常见问题</h4>
              <div class="faq-list">
                <div class="faq-item">
                  <h5>如何进行幼儿评估？</h5>
                  <p>点击首页的快速评估按钮，选择幼儿后填写评估项即可。</p>
                </div>
                <div class="faq-item">
                  <h5>如何查看历史报告？</h5>
                  <p>在报告页面可以查看所有历史评估报告。</p>
                </div>
              </div>

              <h4 class="section-subtitle mt-6">意见反馈</h4>
              <textarea
                placeholder="请输入您的意见或建议..."
                class="feedback-textarea"
                rows="4"
              ></textarea>
              <button class="submit-btn">提交反馈</button>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 系统设置弹窗 -->
    <Transition name="modal">
      <div v-if="showSystemSettings" class="modal-overlay" @click.self="showSystemSettings = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">系统设置</h3>
            <button @click="showSystemSettings = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="settings-section">
              <div class="setting-item">
                <label class="setting-label">主题颜色</label>
                <div class="color-options">
                  <button class="color-btn purple active"></button>
                  <button class="color-btn blue"></button>
                  <button class="color-btn green"></button>
                  <button class="color-btn orange"></button>
                </div>
              </div>
              <div class="setting-item">
                <label class="setting-label">字体大小</label>
                <select class="form-select">
                  <option>小</option>
                  <option selected>标准</option>
                  <option>大</option>
                </select>
              </div>
              <div class="setting-item">
                <label class="setting-label">自动保存</label>
                <label class="switch">
                  <input type="checkbox" checked />
                  <span class="slider"></span>
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 消息通知设置弹窗 -->
    <Transition name="modal">
      <div v-if="showNotificationSettings" class="modal-overlay" @click.self="showNotificationSettings = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">消息通知设置</h3>
            <button @click="showNotificationSettings = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="notification-section">
              <div class="notification-item">
                <div>
                  <h4>评估提醒</h4>
                  <p class="text-sm text-gray-500">接收评估任务提醒</p>
                </div>
                <label class="switch">
                  <input type="checkbox" checked />
                  <span class="slider"></span>
                </label>
              </div>
              <div class="notification-item">
                <div>
                  <h4>报告通知</h4>
                  <p class="text-sm text-gray-500">报告生成完成通知</p>
                </div>
                <label class="switch">
                  <input type="checkbox" checked />
                  <span class="slider"></span>
                </label>
              </div>
              <div class="notification-item">
                <div>
                  <h4>系统消息</h4>
                  <p class="text-sm text-gray-500">接收系统更新和公告</p>
                </div>
                <label class="switch">
                  <input type="checkbox" />
                  <span class="slider"></span>
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 个人信息编辑弹窗 -->
    <Transition name="modal">
      <div v-if="showEditProfile" class="modal-overlay" @click.self="showEditProfile = false">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">编辑个人信息</h3>
            <button @click="showEditProfile = false" class="modal-close">
              <X class="w-5 h-5" />
            </button>
          </div>
          <div class="modal-body">
            <div class="edit-profile-section">
              <div class="form-group">
                <label>姓名</label>
                <input type="text" :value="userInfo.name" placeholder="请输入姓名" class="form-input" />
              </div>
              <div class="form-group">
                <label>手机号</label>
                <input type="tel" placeholder="请输入手机号" class="form-input" />
              </div>
              <div class="form-group">
                <label>邮箱</label>
                <input type="email" placeholder="请输入邮箱" class="form-input" />
              </div>
              <div class="form-group" v-if="userRole === 'teacher'">
                <label>班级</label>
                <select class="form-select">
                  <option>大班1班</option>
                  <option>大班2班</option>
                  <option>中班1班</option>
                  <option>小班1班</option>
                </select>
              </div>
              <button class="submit-btn">保存修改</button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { logout } from '@/api/auth'
import {
  Camera, Edit, ChevronRight, Calendar, ClipboardCheck,
  FileText, Users, BarChart3, Download, Settings, Bell,
  HelpCircle, Shield, LogOut, TrendingUp, Target, Award,
  Heart, ArrowUp, ArrowDown, BookOpen, MessageSquare, Sparkles, X
} from 'lucide-vue-next'

// 路由
const router = useRouter()

// Props
const props = defineProps({
  userRole: {
    type: String,
    default: 'teacher'
  }
})

// 事件
const emit = defineEmits(['switchView'])

// 用户信息（根据角色区分）
const userInfo = computed(() => {
  if (props.userRole === 'teacher') {
    return {
      avatar: '王',
      name: '王老师',
      role: '大班1班 · 主班教师',
      id: 'T20231001'
    }
  } else {
    return {
      avatar: '李',
      name: '李先生',
      role: '小明的爸爸',
      id: 'P20231002'
    }
  }
})

// 用户统计（根据角色区分）
const userStats = computed(() => {
  if (props.userRole === 'teacher') {
    return {
      workDays: 186,
      assessments: 526,
      reports: 89
    }
  } else {
    return {
      childAge: '4岁8个月',
      recordDays: 126,
      photos: 289
    }
  }
})

// 工作菜单（根据角色区分）
const workMenus = computed(() => {
  if (props.userRole === 'teacher') {
    return [
      {
        id: 1,
        icon: ClipboardCheck,
        label: '我的评估',
        badge: '12',
        bgColor: '#EBF5FF',
        color: '#3B82F6'
      },
      {
        id: 2,
        icon: FileText,
        label: '我的报告',
        bgColor: '#F0FDF4',
        color: '#10B981'
      },
      {
        id: 3,
        icon: Users,
        label: '我的班级',
        bgColor: '#FEF3C7',
        color: '#F59E0B'
      },
      {
        id: 4,
        icon: BookOpen,
        label: '教学资源',
        bgColor: '#F3E8FF',
        color: '#9333EA'
      }
    ]
  } else {
    // 家长菜单
    return [
      {
        id: 1,
        icon: Users,
        label: '孩子信息',
        bgColor: '#EBF5FF',
        color: '#3B82F6'
      },
      {
        id: 2,
        icon: Camera,
        label: '成长记录',
        badge: '新',
        bgColor: '#F0FDF4',
        color: '#10B981'
      },
      {
        id: 3,
        icon: FileText,
        label: '成长报告',
        bgColor: '#FEF3C7',
        color: '#F59E0B'
      },
      {
        id: 4,
        icon: Heart,
        label: '健康档案',
        bgColor: '#FEE2E2',
        color: '#EF4444'
      }
    ]
  }
})

// 数据菜单（根据角色区分）
const dataMenus = computed(() => {
  if (props.userRole === 'teacher') {
    return [
      {
        id: 1,
        icon: BarChart3,
        label: '数据统计',
        bgColor: '#FEE2E2',
        color: '#EF4444'
      },
      {
        id: 2,
        icon: Download,
        label: '数据导出',
        bgColor: '#DBEAFE',
        color: '#3B82F6'
      }
    ]
  } else {
    // 家长数据菜单
    return [
      {
        id: 1,
        icon: TrendingUp,
        label: '发展趋势',
        bgColor: '#FEE2E2',
        color: '#EF4444'
      },
      {
        id: 2,
        icon: Award,
        label: '成长勋章',
        bgColor: '#FEF3C7',
        color: '#F59E0B'
      }
    ]
  }
})

// 设置菜单
const settingMenus = ref([
  {
    id: 1,
    icon: Bell,
    label: '消息通知',
    bgColor: '#FEF3C7',
    color: '#F59E0B'
  },
  {
    id: 2,
    icon: Shield,
    label: '账号安全',
    bgColor: '#DCFCE7',
    color: '#22C55E'
  },
  {
    id: 3,
    icon: Settings,
    label: '系统设置',
    bgColor: '#E9D5FF',
    color: '#A855F7'
  },
  {
    id: 4,
    icon: HelpCircle,
    label: '帮助与反馈',
    bgColor: '#FED7AA',
    color: '#FB923C'
  },
  {
    id: 5,
    icon: MessageSquare,
    label: '关于我们',
    bgColor: '#CBD5E1',
    color: '#64748B'
  }
])

// 弹窗状态
const showEditProfile = ref(false)
const showNotificationSettings = ref(false)
const showSecuritySettings = ref(false)
const showSystemSettings = ref(false)
const showHelpFeedback = ref(false)
const showAboutUs = ref(false)
const showResourceModal = ref(false)
const showHealthRecord = ref(false)
const showAchievements = ref(false)
const showDataExport = ref(false)

// 方法
const handleMenuClick = (item) => {
  // 教师端功能
  if (props.userRole === 'teacher') {
    switch(item.label) {
      case '我的评估':
        emit('switchView', 'children')
        break
      case '我的报告':
        emit('switchView', 'reports')
        break
      case '我的班级':
        emit('switchView', 'children')
        break
      case '教学资源':
        showResourceModal.value = true
        break
      case '数据统计':
        emit('switchView', 'analysis')
        break
      case '数据导出':
        showDataExport.value = true
        break
    }
  } else {
    // 家长端功能
    switch(item.label) {
      case '孩子信息':
        emit('switchView', 'children')
        break
      case '成长记录':
        emit('switchView', 'records')
        break
      case '成长报告':
        emit('switchView', 'reports')
        break
      case '健康档案':
        showHealthRecord.value = true
        break
      case '发展趋势':
        emit('switchView', 'analysis')
        break
      case '成长勋章':
        showAchievements.value = true
        break
    }
  }

  // 通用设置功能
  switch(item.label) {
    case '消息通知':
      showNotificationSettings.value = true
      break
    case '账号安全':
      showSecuritySettings.value = true
      break
    case '系统设置':
      showSystemSettings.value = true
      break
    case '帮助与反馈':
      showHelpFeedback.value = true
      break
    case '关于我们':
      showAboutUs.value = true
      break
  }
}

const handleLogout = async () => {
  // 确认退出
  const confirmLogout = confirm('确定要退出登录吗？')
  if (!confirmLogout) return

  try {
    // 调用退出登录 API
    await logout()
  } catch (error) {
    console.error('退出登录失败:', error)
  } finally {
    // 无论成功与否，都清除本地存储并跳转到登录页
    // 清除本地存储的认证信息
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('userInfo')
    localStorage.removeItem('userRole')

    // 跳转到登录页
    router.push('/login')

    console.log('已退出登录')
  }
}
</script>

<style scoped>
.profile-container {
  @apply px-3 sm:px-4 lg:px-6 py-4 max-w-7xl mx-auto pb-20;
}

/* 个人信息卡片 */
.profile-card {
  @apply relative mb-6 rounded-2xl overflow-hidden;
}

.profile-bg {
  @apply absolute inset-0 bg-gradient-to-br from-purple-500 via-purple-600 to-pink-500;
}

.profile-content {
  @apply relative p-4 sm:p-6 text-white;
}

.profile-header {
  @apply flex items-start space-x-4 mb-6;
}

.avatar-section {
  @apply relative;
}

.avatar {
  @apply w-16 h-16 sm:w-20 sm:h-20 bg-white/30 backdrop-blur-sm rounded-2xl;
  @apply flex items-center justify-center text-white font-bold text-xl sm:text-2xl;
}

.avatar-edit {
  @apply absolute bottom-0 right-0 w-7 h-7 bg-white/20 backdrop-blur-sm rounded-full;
  @apply flex items-center justify-center border border-white/30;
}

.user-info {
  @apply flex-1;
}

.user-name {
  @apply text-xl sm:text-2xl font-bold mb-1;
}

.user-role {
  @apply text-sm text-purple-100 mb-1;
}

.user-id {
  @apply text-xs text-purple-200;
}

.edit-btn {
  @apply px-3 py-1.5 bg-white/20 backdrop-blur-sm rounded-lg text-sm;
  @apply flex items-center space-x-1 hover:bg-white/30 transition-colors;
}

.profile-stats {
  @apply flex items-center justify-around py-4 border-t border-white/20;
}

.stat-item {
  @apply text-center;
}

.stat-value {
  @apply text-xl sm:text-2xl font-bold;
}

.stat-label {
  @apply text-xs text-purple-100 mt-1;
}

.stat-divider {
  @apply w-px h-10 bg-white/20;
}

/* 功能菜单 */
.menu-section {
  @apply space-y-4 mb-6;
}

.menu-group {
  @apply bg-white rounded-xl shadow-sm border border-gray-100;
}

.menu-title {
  @apply px-4 py-3 text-sm font-semibold text-gray-500 border-b border-gray-100;
}

.menu-item {
  @apply w-full px-4 py-3 flex items-center space-x-3 hover:bg-gray-50 transition-colors;
  @apply border-b border-gray-50 last:border-0;
}

.menu-icon {
  @apply w-10 h-10 rounded-lg flex items-center justify-center;
}

.menu-label {
  @apply flex-1 text-left text-gray-900 font-medium text-sm;
}

.menu-right {
  @apply flex items-center space-x-2;
}

.menu-badge {
  @apply px-2 py-0.5 bg-red-500 text-white text-xs rounded-full;
}

/* ��速统计 */
.quick-stats {
  @apply mb-6;
}

.section-title {
  @apply text-lg font-semibold text-gray-900 mb-3 flex items-center space-x-2;
}

.stats-grid {
  @apply grid grid-cols-2 sm:grid-cols-4 gap-3;
}

.stat-card {
  @apply bg-white rounded-xl p-4 shadow-sm border border-gray-100;
}

.stat-header {
  @apply flex items-center space-x-2 mb-2;
}

.stat-name {
  @apply text-xs text-gray-500;
}

.stat-num {
  @apply text-xl font-bold text-gray-900 mb-1;
}

.stat-change {
  @apply flex items-center space-x-1 text-xs;
}

.stat-change.up {
  @apply text-green-600;
}

.stat-change.down {
  @apply text-red-600;
}

/* 退出登录 */
.logout-section {
  @apply mt-8;
}

.logout-btn {
  @apply w-full px-4 py-3 bg-red-50 text-red-600 rounded-xl font-medium;
  @apply flex items-center justify-center space-x-2 hover:bg-red-100 transition-colors;
}

/* 响应式 */
@media (max-width: 640px) {
  .profile-header {
    @apply flex-col items-center text-center space-x-0 space-y-3;
  }

  .user-info {
    @apply text-center;
  }

  .stats-grid {
    @apply grid-cols-2 gap-2;
  }
}

/* 弹窗样式 */
.modal-overlay {
  @apply fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4;
}

.modal-content {
  @apply bg-white rounded-2xl max-w-md w-full max-h-[80vh] overflow-hidden;
}

.modal-header {
  @apply flex items-center justify-between p-5 border-b border-gray-100;
}

.modal-title {
  @apply text-lg font-semibold text-gray-900;
}

.modal-close {
  @apply p-1 text-gray-400 hover:text-gray-600;
}

.modal-body {
  @apply p-5 overflow-y-auto max-h-[60vh];
}

/* 表单样式 */
.form-group {
  @apply mb-4;
}

.form-group label {
  @apply block text-sm font-medium text-gray-700 mb-2;
}

.form-input {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.form-select {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.submit-btn {
  @apply w-full py-2 bg-purple-600 text-white rounded-lg font-medium hover:bg-purple-700 transition-colors;
}

/* 关于我们样式 */
.about-section {
  @apply text-center;
}

.app-logo {
  @apply mx-auto mb-4;
}

.app-name {
  @apply text-xl font-bold text-gray-900 mb-2;
}

.app-version {
  @apply text-sm text-gray-500 mb-4;
}

.app-desc {
  @apply text-sm text-gray-600 mb-6 leading-relaxed;
}

.team-info {
  @apply text-xs text-gray-500 space-y-1;
}

/* 帮助反馈样式 */
.section-subtitle {
  @apply text-sm font-semibold text-gray-700 mb-3;
}

.faq-list {
  @apply space-y-3;
}

.faq-item {
  @apply pb-3 border-b border-gray-100 last:border-0;
}

.faq-item h5 {
  @apply font-medium text-gray-900 mb-1;
}

.faq-item p {
  @apply text-sm text-gray-600;
}

.feedback-textarea {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg resize-none;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500;
}

/* 系统设置样式 */
.settings-section {
  @apply space-y-4;
}

.setting-item {
  @apply flex items-center justify-between py-3 border-b border-gray-100 last:border-0;
}

.setting-label {
  @apply text-sm font-medium text-gray-700;
}

.color-options {
  @apply flex space-x-2;
}

.color-btn {
  @apply w-8 h-8 rounded-full border-2 border-transparent;
}

.color-btn.active {
  @apply border-gray-400;
}

.color-btn.purple {
  @apply bg-purple-500;
}

.color-btn.blue {
  @apply bg-blue-500;
}

.color-btn.green {
  @apply bg-green-500;
}

.color-btn.orange {
  @apply bg-orange-500;
}

/* 开关样式 */
.switch {
  @apply relative inline-block w-12 h-6;
}

.switch input {
  @apply opacity-0 w-0 h-0;
}

.slider {
  @apply absolute cursor-pointer inset-0 bg-gray-300 rounded-full transition-all;
}

.slider:before {
  content: "";
  @apply absolute h-5 w-5 left-0.5 bottom-0.5 bg-white rounded-full transition-all;
}

input:checked + .slider {
  @apply bg-purple-600;
}

input:checked + .slider:before {
  transform: translateX(24px);
}

/* 通知设置样式 */
.notification-section {
  @apply space-y-4;
}

.notification-item {
  @apply flex items-center justify-between py-3 border-b border-gray-100 last:border-0;
}

/* 动画 */
.modal-enter-active, .modal-leave-active {
  @apply transition-opacity duration-300;
}

.modal-enter-from, .modal-leave-to {
  @apply opacity-0;
}

.modal-enter-active .modal-content,
.modal-leave-active .modal-content {
  @apply transition-transform duration-300;
}

.modal-enter-from .modal-content {
  @apply scale-95;
}

.modal-leave-to .modal-content {
  @apply scale-95;
}
</style>
