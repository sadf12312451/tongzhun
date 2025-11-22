<template>
  <div class="children-container">
    <!-- 搜索和筛选栏 -->
    <div class="search-section">
      <div class="search-box">
        <Search class="search-icon" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索幼儿姓名..."
          class="search-input"
          @input="handleSearch"
        />
      </div>

      <div class="filter-buttons">
        <button
          v-for="status in statusFilters"
          :key="status.key"
          @click="currentFilter = status.key"
          :class="['filter-btn', { active: currentFilter === status.key }]"
        >
          {{ status.label }}
          <span class="filter-count">{{ status.count }}</span>
        </button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon bg-blue-100">
          <Users class="w-4 h-4 sm:w-5 sm:h-5 text-blue-600" />
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.total }}</p>
          <p class="stat-label">总人数</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon bg-green-100">
          <TrendingUp class="w-4 h-4 sm:w-5 sm:h-5 text-green-600" />
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.excellent }}%</p>
          <p class="stat-label">优秀率</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon bg-orange-100">
          <AlertCircle class="w-4 h-4 sm:w-5 sm:h-5 text-orange-600" />
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.attention }}</p>
          <p class="stat-label">需关注</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon bg-purple-100">
          <Calendar class="w-4 h-4 sm:w-5 sm:h-5 text-purple-600" />
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.todayAssessed }}</p>
          <p class="stat-label">今日评估</p>
        </div>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="action-buttons">
      <button @click="showAddChild = true" class="btn-primary">
        <Plus class="w-4 h-4" />
        <span class="hidden sm:inline">添加幼儿</span>
        <span class="sm:hidden">添加</span>
      </button>
      <button @click="handleBatchImport" class="btn-secondary">
        <Upload class="w-4 h-4" />
        <span class="hidden sm:inline">批量导入</span>
        <span class="sm:hidden">导入</span>
      </button>
      <button @click="handleClassManagement" class="btn-secondary">
        <School class="w-4 h-4" />
        <span class="hidden sm:inline">班级管理</span>
        <span class="sm:hidden">班级</span>
      </button>
      <button @click="handleExport" class="btn-secondary">
        <Download class="w-4 h-4" />
        <span class="hidden sm:inline">导出数据</span>
        <span class="sm:hidden">导出</span>
      </button>
    </div>

    <!-- 幼儿列表 -->
    <div class="children-list">
      <div
        v-for="child in filteredChildren"
        :key="child.id"
        @click="viewChildDetail(child)"
        class="child-card"
      >
        <div class="child-header">
          <div class="child-avatar" :class="getStatusClass(child.status)">
            {{ child.name.slice(0, 1) }}
          </div>
          <div class="child-info">
            <div class="child-main">
              <h3 class="child-name">{{ child.name }}</h3>
              <span class="child-badge" :class="getStatusClass(child.status)">
                {{ getStatusLabel(child.status) }}
              </span>
            </div>
            <div class="child-meta">
              <span class="meta-item">
                <User class="w-3 h-3" />
                {{ child.age }}
              </span>
              <span class="meta-item">
                <Calendar class="w-3 h-3" />
                {{ child.lastAssessed }}
              </span>
            </div>
          </div>
        </div>

        <!-- 健康数据展示 -->
        <div v-if="child.latest_health_summary" class="health-info">
          <div class="health-data-row">
            <span class="health-label">身高:</span>
            <span class="health-value">{{ child.latest_health_summary.height || '--' }}cm</span>
            <span class="health-label">体重:</span>
            <span class="health-value">{{ child.latest_health_summary.weight || '--' }}kg</span>
            <span class="health-label">BMI:</span>
            <span class="health-value">{{ child.latest_health_summary.bmi || '--' }}</span>
          </div>
        </div>

        <div class="child-stats">
          <div class="progress-item">
            <span class="progress-label">健康</span>
            <div class="progress-bar">
              <div class="progress-fill" :style="{width: child.health + '%'}"></div>
            </div>
            <span class="progress-value">{{ child.health }}%</span>
          </div>
          <div class="progress-item">
            <span class="progress-label">语言</span>
            <div class="progress-bar">
              <div class="progress-fill" :style="{width: child.language + '%'}"></div>
            </div>
            <span class="progress-value">{{ child.language }}%</span>
          </div>
          <div class="progress-item">
            <span class="progress-label">社会</span>
            <div class="progress-bar">
              <div class="progress-fill" :style="{width: child.social + '%'}"></div>
            </div>
            <span class="progress-value">{{ child.social }}%</span>
          </div>
        </div>

        <div class="child-actions">
          <button @click.stop="quickAssess(child)" class="action-btn">
            <ClipboardCheck class="w-4 h-4" />
            <span class="hidden sm:inline ml-1">快速评估</span>
          </button>
          <button @click.stop="generateReport(child)" class="action-btn">
            <FileText class="w-4 h-4" />
            <span class="hidden sm:inline ml-1">生成报告</span>
          </button>
          <ActionMenu
            :menu-items="getMenuItems(child)"
            @action="(action) => handleMenuAction(action, child)"
          />
        </div>
      </div>
    </div>

    <!-- 加载更多 -->
    <div v-if="hasMore" class="load-more">
      <button @click="loadMore" class="load-more-btn">
        加载更多
      </button>
    </div>

    <!-- 添加儿童弹窗 -->
    <AddChildModal
      :visible="showAddChild"
      @close="showAddChild = false"
      @success="handleAddSuccess"
    />

    <!-- 儿童详情弹窗 -->
    <ChildDetailModal
      :visible="showChildDetail"
      :child-id="selectedChildId"
      @close="showChildDetail = false"
      @edit="handleEditChild"
      @assess="quickAssess"
      @report="generateReport"
    />

    <!-- 编辑儿童弹窗 -->
    <EditChildModal
      :visible="showEditChild"
      :child-id="editChildId"
      @close="showEditChild = false"
      @success="handleEditSuccess"
    />

    <!-- 批量导入弹窗 -->
    <BatchImportModal
      :visible="showBatchImport"
      @close="showBatchImport = false"
      @success="handleImportSuccess"
    />

    <!-- 班级管理弹窗 -->
    <ClassManagementModal
      :visible="showClassManagement"
      @close="showClassManagement = false"
      @refresh="loadChildren"
    />

    <!-- 删除确认对话框 -->
    <ConfirmDialog
      :visible="showDeleteDialog"
      :title="deleteDialogConfig.title"
      :message="deleteDialogConfig.message"
      :type="deleteDialogConfig.type"
      :show-options="deleteDialogConfig.showOptions"
      confirm-text="确认"
      cancel-text="取消"
      @confirm="confirmDelete"
      @cancel="cancelDelete"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import {
  Users, Search, Plus, Upload, Download, TrendingUp,
  AlertCircle, Calendar, User, ClipboardCheck, FileText,
  MoreVertical, School, Edit3, Eye, History, FileDown, Trash2, LogOut
} from 'lucide-vue-next'
import { useRouter } from 'vue-router'
import { childrenAPI, assessmentAPI } from '@/api/children'
import { reportsAPI } from '@/api/reports'
import {
  adaptChildren,
  adaptStats,
  adaptFilterStatus
} from '@/utils/childrenAdapter'
import AddChildModal from './AddChildModal.vue'
import ChildDetailModal from './ChildDetailModal.vue'
import EditChildModal from './EditChildModal.vue'
import BatchImportModal from '../BatchImportModal.vue'
import ClassManagementModal from '../ClassManagementModal.vue'
import ConfirmDialog from '../ConfirmDialog.vue'
import ActionMenu from '../ActionMenu.vue'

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

// Emits
const emit = defineEmits(['switchView'])

// Router
const router = useRouter()

// 状态
const searchQuery = ref('')
const currentFilter = ref('all')
const showAddChild = ref(false)
const showChildDetail = ref(false)
const showEditChild = ref(false)
const showBatchImport = ref(false)
const showClassManagement = ref(false)
const selectedChildId = ref(null)
const editChildId = ref(null)
const children = ref([])
const hasMore = ref(true)
const loading = ref(false)
const page = ref(0)
const pageSize = ref(20)

// 删除确认对话框状态
const showDeleteDialog = ref(false)
const deleteDialogConfig = ref({
  child: null,
  title: '',
  message: '',
  type: 'warning',
  showOptions: false
})

// 统计数据
const stats = ref({
  total: 0,
  excellent: 0,
  attention: 0,
  todayAssessed: 0
})

// 筛选选项
const statusFilters = ref([
  { key: 'all', label: '全部', count: 0 },
  { key: 'excellent', label: '优秀', count: 0 },
  { key: 'normal', label: '正常', count: 0 },
  { key: 'attention', label: '关注', count: 0 }
])

// 计算属性
const filteredChildren = computed(() => {
  let result = [...children.value]

  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(child =>
      child.name.toLowerCase().includes(query) ||
      child.parent.toLowerCase().includes(query)
    )
  }

  // 状态过滤
  if (currentFilter.value !== 'all') {
    result = result.filter(child => child.status === currentFilter.value)
  }

  return result
})

// 方法
const loadChildren = async () => {
  loading.value = true
  try {
    // 1. 获取幼儿列表
    const response = await childrenAPI.getChildren({
      skip: page.value * pageSize.value,
      limit: pageSize.value,
      name: searchQuery.value || undefined
    })

    // response 被 request.js 包装成了 { code, data, message }
    const childrenList = response.data?.items || []

    // 2. 批量获取所有幼儿的最新评估（单次请求）
    let assessmentsMap = {}
    if (childrenList.length > 0) {
      const childIds = childrenList.map(child => child.id)
      console.log(`📊 批量获取 ${childIds.length} 个幼儿的评估数据...`)

      try {
        const batchResponse = await assessmentAPI.batchGetLatestAssessments(childIds)
        // response 被包装成 { code, data, message }，data 就是我们的映射对象
        assessmentsMap = batchResponse.data || {}
        console.log(`✅ 批量获取评估成功，返回 ${Object.keys(assessmentsMap).length} 条数据`)
      } catch (error) {
        console.error('批量获取评估失败:', error)
        // 如果批量API失败，回退到单个请求（保持兼容性）
        console.log('⚠️ 回退到单个请求模式')
        const assessmentPromises = childrenList.map(child =>
          assessmentAPI.getLatestAssessment(child.id)
            .then(res => ({ childId: child.id, assessment: res.data?.[0] || null }))
            .catch(() => ({ childId: child.id, assessment: null }))
        )
        const assessmentResults = await Promise.all(assessmentPromises)
        assessmentResults.forEach(result => {
          if (result.assessment) {
            assessmentsMap[result.childId] = result.assessment
          }
        })
      }
    }

    // 3. 适配数据
    const adaptedChildren = adaptChildren(childrenList, assessmentsMap)

    if (page.value === 0) {
      children.value = adaptedChildren
    } else {
      children.value.push(...adaptedChildren)
    }

    // 5. 更新分页状态
    hasMore.value = response.total > (page.value + 1) * pageSize.value

    console.log('✅ 加载幼儿数据成功:', adaptedChildren.length, '条')
  } catch (error) {
    console.error('❌ 加载幼儿数据失败:', error)
    // 使用模拟数据作为降级方案
    children.value = getMockChildren()
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  try {
    const statsData = await childrenAPI.getStats()
    // response 被 request.js 包装成了 { code, data, message }
    stats.value = adaptStats(statsData.data)
    statusFilters.value = adaptFilterStatus(statsData.data)

    console.log('✅ 加载统计数据成功')
  } catch (error) {
    console.error('❌ 加载统计数据失败:', error)
    // 使用默认值
  }
}

const handleSearch = () => {
  // 重置分页并重新加载
  page.value = 0
  loadChildren()
}

const getStatusClass = (status) => {
  const classes = {
    excellent: 'status-excellent',
    normal: 'status-normal',
    attention: 'status-attention'
  }
  return classes[status] || ''
}

const getStatusLabel = (status) => {
  const labels = {
    excellent: '优秀',
    normal: '正常',
    attention: '需关注'
  }
  return labels[status] || ''
}

const viewChildDetail = (child) => {
  console.log('查看详情:', child.name)
  selectedChildId.value = child.id
  showChildDetail.value = true
}

const handleEdit = (child) => {
  console.log('编辑儿童:', child.name)
  alert('编辑功能开发中...')
}

const quickAssess = async (child) => {
  console.log('快速评估:', child.name)

  // 关闭详情弹窗（如果开着的话）
  showChildDetail.value = false

  // 确认操作
  if (!confirm(`确定要为 ${child.name} 创建新的评估吗？`)) {
    return
  }

  try {
    // 准备评估数据，包含健康参数
    const assessmentData = {
      child_id: child.id,
      assessment_type: 'monthly', // 月度评估
      assessment_date: new Date().toISOString().split('T')[0],
      notes: `快速评估 - ${child.name}`,
      // 传入健康参数
      health_data: child.latest_health_summary || null
    }

    // 创建评估记录
    const response = await assessmentAPI.createAssessment(assessmentData)

    console.log('✅ 创建评估成功:', response.data)

    // 如果有健康数据，存储到 sessionStorage 供评估页面使用
    if (child.latest_health_summary) {
      sessionStorage.setItem('healthData', JSON.stringify({
        child_id: child.id,
        ...child.latest_health_summary
      }))
    }

    // 跳转到评估页面
    router.push(`/assessment/${response.data.id}`)

  } catch (error) {
    console.error('❌ 创建评估失败:', error)
    alert('创建评估失败，请重试')
  }
}

const generateReport = async (child, assessmentData = null) => {
  console.log('生成报告:', child.name)

  // 关闭详情弹窗（如果开着的话）
  showChildDetail.value = false

  // 如果传入了评估数据，使用它；否则使用 child 对象中的 assessmentId
  const assessmentId = assessmentData?.id || child.assessmentId

  if (!assessmentId) {
    alert('该幼儿还没有评估记录，请先进行评估')
    return
  }

  // 确认操作
  if (!confirm(`确定要为 ${child.name} 生成AI智能报告吗？`)) {
    return
  }

  try {
    // 准备报告生成数据，包含健康参数
    const reportData = {
      assessment_id: assessmentId,
      report_type: 'intelligent',
      format: 'html',
      // 传入健康参数用于报告生成
      health_data: child.latest_health_summary || null
    }

    // 生成报告
    const response = await reportsAPI.createReport(reportData)

    console.log('✅ 生成报告成功:', response.data)

    // 如果有健康数据，也存储供报告查看使用
    if (child.latest_health_summary) {
      sessionStorage.setItem('reportHealthData', JSON.stringify({
        child_id: child.id,
        report_id: response.data.id,
        ...child.latest_health_summary
      }))
    }

    alert(`报告生成成功！报告ID: ${response.data.id}`)

    // 不跳转，保持在当前页面

  } catch (error) {
    console.error('❌ 生成报告失败:', error)
    alert('生成报告失败，请重试')
  }
}

// 获取菜单项配置
const getMenuItems = (child) => {
  // const userRole = localStorage.getItem('userRole') || 'teacher'  // 不再检查权限
  const menuItems = [
    {
      icon: Eye,
      label: '查看详情',
      action: 'view'
    },
    {
      icon: Edit3,
      label: '编辑档案',
      action: 'edit'
    },
    {
      icon: History,
      label: '历史评估',
      action: 'history'
    },
    {
      icon: FileDown,
      label: '导出数据',
      action: 'export'
    },
    { divider: true },
    {
      icon: LogOut,
      label: '标记离园',
      action: 'soft-delete'
    },
    {
      icon: Trash2,
      label: '永久删除',
      action: 'delete',
      danger: true
    }
  ]

  return menuItems
}

// 处理菜单操作
const handleMenuAction = async (action, child) => {
  switch (action) {
    case 'view':
      viewChildDetail(child)
      break
    case 'edit':
      handleEditChild(child)
      break
    case 'history':
      router.push(`/assessments?child_id=${child.id}`)
      break
    case 'export':
      handleExportChild(child)
      break
    case 'soft-delete':
      await handleDeleteChild(child, 'soft')
      break
    case 'delete':
      await handleDeleteChild(child, 'permanent')
      break
    default:
      console.log('未知操作:', action)
  }
}

// 删除旧的showChildMenu方法（已被替换）
// const showChildMenu = async (child) => { ... }

const handleAddSuccess = (newChild) => {
  console.log('✅ 添加儿童成功:', newChild)
  // 重新加载数据
  page.value = 0
  loadChildren()
  loadStats()
}

// 删除幼儿档案
const handleDeleteChild = async (child, deleteType = null) => {
  // 如果没有指定删除类型，显示选项对话框
  if (deleteType === null) {
    deleteDialogConfig.value = {
      child: child,
      title: '选择删除方式',
      message: `请选择如何处理 ${child.name} 的档案：`,
      type: 'warning',
      showOptions: true
    }
    showDeleteDialog.value = true
    return
  }

  // 根据删除类型显示确认对话框
  // 'soft' 或 'soft-delete' 都表示软删除
  const permanent = deleteType === 'permanent'
  deleteDialogConfig.value = {
    child: child,
    title: permanent ? '确认永久删除' : '确认标记离园',
    message: permanent
      ? `确定要永久删除 ${child.name} 的档案吗？\n⚠️ 此操作不可恢复！所有相关数据将被永久删除。`
      : `确定要将 ${child.name} 标记为离园吗？\n档案将被保留，可以在需要时恢复。`,
    type: permanent ? 'danger' : 'warning',
    showOptions: false,
    permanent: permanent
  }
  showDeleteDialog.value = true
}

// 确认删除操作
const confirmDelete = async (option) => {
  const config = deleteDialogConfig.value
  const child = config.child

  if (!child) {
    showDeleteDialog.value = false
    return
  }

  // 如果是选项模式，根据选择重新调用
  if (config.showOptions) {
    showDeleteDialog.value = false
    await handleDeleteChild(child, option)
    return
  }

  // 执行删除操作
  const permanent = config.permanent || false

  try {
    // 调用删除API
    const response = await childrenAPI.deleteChild(child.id, permanent)

    // 显示成功消息
    const successMessage = permanent
      ? `${child.name} 的档案已永久删除`
      : `${child.name} 已标记为离园`

    // 关闭对话框
    showDeleteDialog.value = false

    // 显示成功提示（可以用更好的提示组件替代）
    alert(successMessage)

    // 重新加载数据
    page.value = 0
    await loadChildren()
    await loadStats()

    console.log('✅ 删除成功:', response)
  } catch (error) {
    console.error('❌ 删除失败:', error)

    // 根据错误类型显示不同消息
    let errorMessage = '操作失败，请重试'
    if (error.response?.status === 403) {
      errorMessage = '您没有删除权限，此操作仅限管理员执行。\n如需删除幼儿档案，请联系管理员。'
    } else if (error.response?.data?.detail) {
      errorMessage = error.response.data.detail
    }

    // 关闭对话框
    showDeleteDialog.value = false

    alert(errorMessage)
  }
}

// 取消删除操作
const cancelDelete = () => {
  showDeleteDialog.value = false
  deleteDialogConfig.value = {
    child: null,
    title: '',
    message: '',
    type: 'warning',
    showOptions: false
  }
}

// 编辑幼儿档案
const handleEditChild = (child) => {
  console.log('编辑儿童:', child.name)
  editChildId.value = child.id
  showEditChild.value = true
  // 如果是从详情弹窗打开，关闭详情弹窗
  showChildDetail.value = false
}

// 编辑成功回调
const handleEditSuccess = (updatedChild) => {
  console.log('编辑成功:', updatedChild)
  // 重新加载数据
  page.value = 0
  loadChildren()
  loadStats()
}

// 导出幼儿数据
const handleExportChild = async (child) => {
  console.log('导出幼儿数据:', child.name)

  const formats = ['Excel表格', 'PDF文档', 'JSON数据']
  const formatChoice = prompt(`请选择导出格式：\n${formats.map((f, i) => `${i+1}. ${f}`).join('\n')}`)

  if (!formatChoice || formatChoice < '1' || formatChoice > '3') {
    return
  }

  try {
    // TODO: 实现导出API调用
    alert(`正在开发中：导出 ${child.name} 的${formats[parseInt(formatChoice) - 1]}`)

    // 临时实现：导出JSON格式的基本信息
    if (formatChoice === '3') {
      const childData = await childrenAPI.getChild(child.id)
      const jsonStr = JSON.stringify(childData.data, null, 2)
      const blob = new Blob([jsonStr], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${child.name}_档案_${new Date().toISOString().split('T')[0]}.json`
      a.click()
      URL.revokeObjectURL(url)
      console.log('✅ 导出JSON成功')
    }
  } catch (error) {
    console.error('❌ 导出失败:', error)
    alert('导出失败，请重试')
  }
}

const handleBatchImport = () => {
  console.log('打开批量导入')
  showBatchImport.value = true
}

const handleExport = () => {
  console.log('导出数据')
  alert('导出功能开发中...')
}

const handleClassManagement = () => {
  console.log('打开班级管理')
  showClassManagement.value = true
}

const handleImportSuccess = (result) => {
  console.log('✅ 批量导入成功:', result)
  // 重新加载数据
  page.value = 0
  loadChildren()
  loadStats()
}

const loadMore = () => {
  console.log('加载更多')
  page.value++
  loadChildren()
}

// 模拟数据降级方案
const getMockChildren = () => {
  return [
    {
      id: 1,
      name: '小明',
      age: '5岁3个月',
      status: 'attention',
      lastAssessed: '2天前',
      health: 85,
      language: 75,
      social: 65,
      parent: '张女士'
    },
    {
      id: 2,
      name: '小红',
      age: '4岁8个月',
      status: 'excellent',
      lastAssessed: '今天',
      health: 95,
      language: 92,
      social: 90,
      parent: '李先生'
    },
    {
      id: 3,
      name: '小刚',
      age: '5岁1个月',
      status: 'normal',
      lastAssessed: '1周前',
      health: 88,
      language: 85,
      social: 82,
      parent: '王女士'
    }
  ]
}

// 生命周期
// 监听刷新事件处理函数（需要在组件外定义，以便清理）
const handleRefresh = () => {
  console.log('📋 收到刷新数据事件，重新加载数据...')
  page.value = 0
  loadChildren()
  loadStats()
}

// 监听打开添加幼儿弹窗的事件
const handleOpenAddChildModal = () => {
  console.log('📝 收到打开添加幼儿弹窗事件')
  showAddChild.value = true
}

onMounted(() => {
  // 加载统计数据
  loadStats()
  // 加载幼儿列表
  loadChildren()

  // 监听刷新事件
  window.addEventListener('refresh-children-data', handleRefresh)
  // 监听打开添加幼儿弹窗事件
  window.addEventListener('open-add-child-modal', handleOpenAddChildModal)
})

// 清理事件监听
onUnmounted(() => {
  window.removeEventListener('refresh-children-data', handleRefresh)
  window.removeEventListener('open-add-child-modal', handleOpenAddChildModal)
})
</script>

<style scoped>
.children-container {
  @apply px-3 sm:px-4 lg:px-6 py-4 max-w-7xl mx-auto;
}

/* 搜索栏 */
.search-section {
  @apply mb-4 sm:mb-6;
}

.search-box {
  @apply relative mb-3;
}

.search-icon {
  @apply absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 sm:w-5 sm:h-5 text-gray-400;
}

.search-input {
  @apply w-full pl-9 sm:pl-10 pr-3 sm:pr-4 py-2 sm:py-3;
  @apply bg-white border border-gray-200 rounded-lg text-sm sm:text-base;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent;
}

.filter-buttons {
  @apply flex space-x-2 overflow-x-auto pb-2 -mx-1 px-1;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.filter-buttons::-webkit-scrollbar {
  display: none;
}

.filter-btn {
  @apply px-3 sm:px-4 py-1.5 sm:py-2 bg-white border border-gray-200 rounded-lg whitespace-nowrap;
  @apply hover:bg-gray-50 transition-colors text-xs sm:text-sm;
  @apply flex-shrink-0;
}

.filter-btn.active {
  @apply bg-purple-50 border-purple-300 text-purple-600;
}

.filter-count {
  @apply ml-1 sm:ml-2 px-1.5 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full;
}

/* 统计卡片 */
.stats-cards {
  @apply grid grid-cols-2 lg:grid-cols-4 gap-2 sm:gap-3 lg:gap-4 mb-4 sm:mb-6;
}

.stat-card {
  @apply bg-white rounded-lg sm:rounded-xl p-3 sm:p-4 shadow-sm border border-gray-100;
  @apply flex items-center space-x-2 sm:space-x-3;
}

.stat-icon {
  @apply w-10 h-10 sm:w-12 sm:h-12 rounded-lg flex items-center justify-center flex-shrink-0;
}

.stat-info {
  @apply flex-1 min-w-0;
}

.stat-value {
  @apply text-base sm:text-xl font-bold text-gray-900;
}

.stat-label {
  @apply text-xs sm:text-sm text-gray-500;
}

/* 操作按钮 */
.action-buttons {
  @apply flex gap-2 sm:gap-3 mb-4 sm:mb-6;
}

.btn-primary {
  @apply px-3 sm:px-4 py-2 bg-purple-600 text-white rounded-lg font-medium text-xs sm:text-sm;
  @apply hover:bg-purple-700 active:scale-95 transition-all;
  @apply flex items-center justify-center space-x-1 sm:space-x-2;
  @apply flex-1 sm:flex-initial;
}

.btn-secondary {
  @apply px-3 sm:px-4 py-2 bg-white border border-gray-200 text-gray-700 rounded-lg font-medium text-xs sm:text-sm;
  @apply hover:bg-gray-50 active:scale-95 transition-all;
  @apply flex items-center justify-center space-x-1 sm:space-x-2;
  @apply flex-1 sm:flex-initial;
}

/* 幼儿列表 */
.children-list {
  @apply space-y-3 sm:space-y-4;
}

.child-card {
  @apply bg-white rounded-lg sm:rounded-xl p-3 sm:p-4 lg:p-5 shadow-sm border border-gray-100;
  @apply hover:shadow-md transition-shadow cursor-pointer;
}

.child-header {
  @apply flex items-start space-x-3 mb-3 sm:mb-4;
}

.child-avatar {
  @apply w-10 h-10 sm:w-12 sm:h-12 rounded-full flex items-center justify-center;
  @apply text-white font-bold text-base sm:text-lg flex-shrink-0;
}

.status-excellent {
  @apply bg-gradient-to-br from-green-400 to-green-600;
}

.status-normal {
  @apply bg-gradient-to-br from-blue-400 to-blue-600;
}

.status-attention {
  @apply bg-gradient-to-br from-orange-400 to-red-400;
}

.child-info {
  @apply flex-1 min-w-0;
}

.child-main {
  @apply flex items-center space-x-2 mb-1;
}

.child-name {
  @apply font-semibold text-gray-900 text-sm sm:text-base truncate;
}

.child-badge {
  @apply px-1.5 sm:px-2 py-0.5 text-xs rounded-full text-white flex-shrink-0;
}

.child-meta {
  @apply flex items-center space-x-2 sm:space-x-3 text-xs sm:text-sm text-gray-500;
}

.meta-item {
  @apply flex items-center space-x-1;
}

/* 健康数据样式 */
.health-info {
  @apply mb-3 p-2 bg-blue-50 rounded-lg;
}

.health-data-row {
  @apply flex items-center space-x-3 text-xs sm:text-sm;
}

.health-label {
  @apply text-gray-600 font-medium;
}

.health-value {
  @apply text-gray-900 font-semibold;
}

/* 进度条 */
.child-stats {
  @apply space-y-1.5 sm:space-y-2 mb-3 sm:mb-4;
}

.progress-item {
  @apply flex items-center space-x-2;
}

.progress-label {
  @apply text-xs sm:text-sm text-gray-600 w-8 sm:w-10 flex-shrink-0;
}

.progress-bar {
  @apply flex-1 h-1.5 sm:h-2 bg-gray-100 rounded-full overflow-hidden;
}

.progress-fill {
  @apply h-full bg-gradient-to-r from-purple-400 to-purple-600 rounded-full;
  @apply transition-all duration-300;
}

.progress-value {
  @apply text-xs sm:text-sm text-gray-700 font-medium w-9 sm:w-10 text-right flex-shrink-0;
}

/* 操作按钮 */
.child-actions {
  @apply flex space-x-2;
}

.action-btn {
  @apply flex-1 px-2 sm:px-3 py-1.5 sm:py-2 bg-gray-50 text-gray-600 rounded-lg text-xs sm:text-sm;
  @apply hover:bg-gray-100 active:scale-95 transition-all;
  @apply flex items-center justify-center;
}

/* 加载更多 */
.load-more {
  @apply text-center mt-4 sm:mt-6;
}

.load-more-btn {
  @apply px-4 sm:px-6 py-2 text-purple-600 hover:bg-purple-50 rounded-lg transition-colors text-sm;
}

/* 响应式特殊处理 */
@media (max-width: 350px) {
  .filter-count {
    @apply hidden;
  }
  
  .child-badge {
    @apply text-[10px] px-1;
  }
}
</style>
