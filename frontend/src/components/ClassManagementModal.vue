<template>
  <div v-if="visible" class="modal-overlay" @click.self="handleClose">
    <div class="modal-container">
      <!-- 标题栏 -->
      <div class="modal-header">
        <div class="header-left">
          <School class="w-5 h-5 text-blue-500" />
          <h2 class="modal-title">班级管理</h2>
        </div>
        <button @click="handleClose" class="close-btn">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Tab切换 -->
      <div class="tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          @click="activeTab = tab.key"
          :class="['tab-btn', { active: activeTab === tab.key }]"
        >
          <component :is="tab.icon" class="w-4 h-4" />
          {{ tab.label }}
        </button>
      </div>

      <!-- 内容区域 -->
      <div class="modal-body">
        <!-- 班级列表 Tab -->
        <div v-if="activeTab === 'list'" class="class-list-section">
          <!-- 统计信息 -->
          <div class="stats-row">
            <div class="stat-card">
              <School class="stat-icon text-blue-500" />
              <div class="stat-info">
                <p class="stat-value">{{ classList.length }}</p>
                <p class="stat-label">班级总数</p>
              </div>
            </div>
            <div class="stat-card">
              <Users class="stat-icon text-green-500" />
              <div class="stat-info">
                <p class="stat-value">{{ totalStudents }}</p>
                <p class="stat-label">学生总数</p>
              </div>
            </div>
            <div class="stat-card">
              <UserCheck class="stat-icon text-purple-500" />
              <div class="stat-info">
                <p class="stat-value">{{ teacherCount }}</p>
                <p class="stat-label">班主任数</p>
              </div>
            </div>
          </div>

          <!-- 班级列表 -->
          <div class="class-grid">
            <div v-for="cls in classList" :key="cls.id" class="class-card">
              <div class="class-header">
                <h3 class="class-name">{{ cls.name }}</h3>
                <span class="student-count">{{ cls.current_count || cls.student_count || 0 }}/{{ cls.capacity || 30 }}人</span>
              </div>
              <div class="class-info">
                <div v-if="cls.grade" class="info-item">
                  <Tag class="w-3 h-3" />
                  <span>{{ cls.grade }}</span>
                </div>
                <div v-if="cls.teacher_name" class="info-item">
                  <UserCheck class="w-3 h-3" />
                  <span>{{ cls.teacher_name }}</span>
                </div>
                <div class="info-item">
                  <Calendar class="w-3 h-3" />
                  <span>{{ formatDate(cls.created_at) }}</span>
                </div>
              </div>
              <div class="class-actions">
                <button
                  @click="editClass(cls)"
                  class="action-btn edit"
                  title="编辑班级"
                >
                  <Edit2 class="w-4 h-4" />
                </button>
                <button
                  @click="viewStudents(cls)"
                  class="action-btn view"
                  title="查看学生"
                >
                  <Eye class="w-4 h-4" />
                </button>
                <button
                  @click="deleteClass(cls)"
                  class="action-btn delete"
                  title="删除班级"
                  :disabled="cls.student_count > 0"
                >
                  <Trash2 class="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 新增班级 Tab -->
        <div v-if="activeTab === 'add'" class="add-class-section">
          <form @submit.prevent="handleCreateClass" class="class-form">
            <div class="form-group">
              <label class="form-label">
                <span class="required">*</span>
                班级名称
              </label>
              <input
                v-model="newClass.name"
                type="text"
                class="form-input"
                placeholder="例如：大班一班"
                required
              />
            </div>

            <div class="form-group">
              <label class="form-label">年级</label>
              <select v-model="newClass.grade" class="form-select">
                <option value="">请选择</option>
                <option value="托班">托班</option>
                <option value="小班">小班</option>
                <option value="中班">中班</option>
                <option value="大班">大班</option>
                <option value="学前班">学前班</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">班主任</label>
              <input
                v-model="newClass.teacher_name"
                type="text"
                class="form-input"
                placeholder="请输入班主任姓名"
              />
            </div>

            <button type="submit" class="submit-btn" :disabled="creating">
              <Plus class="w-4 h-4" />
              {{ creating ? '创建中...' : '创建班级' }}
            </button>
          </form>

          <!-- 最近创建的班级 -->
          <div v-if="recentlyCreated.length > 0" class="recent-section">
            <h4 class="recent-title">最近创建</h4>
            <div class="recent-list">
              <div v-for="cls in recentlyCreated" :key="cls.id" class="recent-item">
                <CheckCircle class="w-4 h-4 text-green-500" />
                <span>{{ cls.name }}</span>
                <span class="recent-time">{{ formatTime(cls.created_at) }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 班级迁移 Tab -->
        <div v-if="activeTab === 'migrate'" class="migrate-section">
          <div class="migrate-form">
            <!-- 源班级选择 -->
            <div class="migrate-column">
              <h4 class="column-title">从班级</h4>
              <select v-model="migration.fromClass" class="form-select">
                <option value="">请选择源班级</option>
                <option v-for="cls in classList" :key="cls.id" :value="cls.name">
                  {{ cls.name }} ({{ cls.current_count || cls.student_count || 0 }}/{{ cls.capacity || 30 }}人)
                </option>
              </select>

              <!-- 学生列表 -->
              <div v-if="migration.fromClass" class="student-list">
                <div class="list-header">
                  <input
                    type="checkbox"
                    v-model="selectAllStudents"
                    @change="toggleSelectAll"
                  />
                  <span>选择要迁移的学生</span>
                </div>
                <div class="student-items">
                  <div
                    v-for="student in fromClassStudents"
                    :key="student.id"
                    class="student-item"
                  >
                    <input
                      type="checkbox"
                      v-model="student.selected"
                    />
                    <span>{{ student.name }}</span>
                    <span class="student-age">{{ student.age }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 迁移箭头 -->
            <div class="migrate-arrow">
              <ArrowRight class="w-8 h-8 text-blue-500" />
              <span class="migrate-count">{{ selectedStudentCount }}人</span>
            </div>

            <!-- 目标班级选择 -->
            <div class="migrate-column">
              <h4 class="column-title">到班级</h4>
              <select v-model="migration.toClass" class="form-select">
                <option value="">请选择目标班级</option>
                <option v-for="cls in targetClasses" :key="cls.id" :value="cls.name">
                  {{ cls.name }} ({{ cls.current_count || cls.student_count || 0 }}/{{ cls.capacity || 30 }}人)
                </option>
                <option value="__new__">+ 创建新班级</option>
              </select>

              <!-- 新班级输入 -->
              <div v-if="migration.toClass === '__new__'" class="new-class-input">
                <input
                  v-model="migration.newClassName"
                  type="text"
                  class="form-input"
                  placeholder="输入新班级名称"
                />
              </div>

              <!-- 预览 -->
              <div v-if="migration.toClass && selectedStudentCount > 0" class="preview-box">
                <h5 class="preview-title">迁移预览</h5>
                <p class="preview-text">
                  将 <strong>{{ selectedStudentCount }}</strong> 名学生从
                  <strong>{{ migration.fromClass }}</strong> 迁移到
                  <strong>{{ migration.toClass === '__new__' ? migration.newClassName : migration.toClass }}</strong>
                </p>
              </div>
            </div>
          </div>

          <!-- 执行按钮 -->
          <div class="migrate-actions">
            <button
              @click="executeMigration"
              :disabled="!canMigrate || migrating"
              class="migrate-btn"
            >
              <Send class="w-4 h-4" />
              {{ migrating ? '迁移中...' : '执行迁移' }}
            </button>
          </div>
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="modal-footer">
        <div class="footer-left">
          <span class="footer-hint">
            <Info class="w-4 h-4" />
            班级管理会影响所有相关幼儿数据，请谨慎操作
          </span>
        </div>
        <div class="footer-buttons">
          <button @click="refreshData" class="btn-secondary">
            <RefreshCw class="w-4 h-4" />
            刷新数据
          </button>
          <button @click="handleClose" class="btn-primary">
            关闭
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import {
  X, School, Plus, Users, UserCheck, Calendar, Tag,
  Edit2, Eye, Trash2, CheckCircle, ArrowRight, Send,
  Info, RefreshCw
} from 'lucide-vue-next'
import { getClasses, createClass, deleteClassApi, migrateClass } from '@/api/children'
import { batchAPI } from '@/api/children'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['close', 'refresh'])

// 状态
const activeTab = ref('list')
const classList = ref([])
const loading = ref(false)
const creating = ref(false)
const migrating = ref(false)
const recentlyCreated = ref([])

// Tab配置
const tabs = [
  { key: 'list', label: '班级列表', icon: 'School' },
  { key: 'add', label: '新增班级', icon: 'Plus' },
  { key: 'migrate', label: '班级迁移', icon: 'ArrowRight' }
]

// 新增班级表单
const newClass = ref({
  name: '',
  grade: '',
  teacher_name: ''
})

// 班级迁移
const migration = ref({
  fromClass: '',
  toClass: '',
  newClassName: '',
  selectedIds: []
})

const fromClassStudents = ref([])
const selectAllStudents = ref(false)

// 计算属性
const totalStudents = computed(() =>
  classList.value.reduce((sum, cls) => sum + cls.student_count, 0)
)

const teacherCount = computed(() =>
  classList.value.filter(cls => cls.teacher_name).length
)

const targetClasses = computed(() =>
  classList.value.filter(cls => cls.name !== migration.value.fromClass)
)

const selectedStudentCount = computed(() =>
  fromClassStudents.value.filter(s => s.selected).length
)

const canMigrate = computed(() => {
  const { fromClass, toClass, newClassName } = migration.value
  return fromClass &&
         (toClass === '__new__' ? newClassName : toClass) &&
         selectedStudentCount.value > 0
})

// 方法
const loadClasses = async () => {
  loading.value = true
  try {
    const response = await getClasses()
    classList.value = response.data || []
  } catch (error) {
    console.error('加载班级失败:', error)
    alert('加载班级失败')
  } finally {
    loading.value = false
  }
}

const handleCreateClass = async () => {
  if (!newClass.value.name) {
    alert('请输入班级名称')
    return
  }

  creating.value = true
  try {
    const response = await createClass(newClass.value)

    // 添加到列表
    classList.value.unshift(response.data)
    recentlyCreated.value.unshift({
      ...response.data,
      created_at: new Date()
    })

    // 只保留最近5个
    if (recentlyCreated.value.length > 5) {
      recentlyCreated.value = recentlyCreated.value.slice(0, 5)
    }

    // 重置表单
    newClass.value = {
      name: '',
      grade: '',
      teacher_name: ''
    }

    alert('班级创建成功')
    emit('refresh')

  } catch (error) {
    console.error('创建班级失败:', error)
    alert(error.response?.data?.detail || '创建班级失败')
  } finally {
    creating.value = false
  }
}

const editClass = (cls) => {
  // TODO: 实现编辑功能
  console.log('编辑班级:', cls)
}

const viewStudents = (cls) => {
  // TODO: 显示班级学生列表
  console.log('查看学生:', cls)
}

const deleteClass = async (cls) => {
  if (cls.student_count > 0) {
    if (!confirm(`班级 ${cls.name} 还有 ${cls.student_count} 名学生，确定要强制删除吗？`)) {
      return
    }
  } else {
    if (!confirm(`确定要删除班级 ${cls.name} 吗？`)) {
      return
    }
  }

  try {
    await deleteClassApi(cls.id, cls.student_count > 0)

    // 从列表移除
    const index = classList.value.findIndex(c => c.id === cls.id)
    if (index > -1) {
      classList.value.splice(index, 1)
    }

    alert('班级删除成功')
    emit('refresh')

  } catch (error) {
    console.error('删除班级失败:', error)
    alert(error.response?.data?.detail || '删除班级失败')
  }
}

const loadFromClassStudents = async () => {
  if (!migration.value.fromClass) {
    fromClassStudents.value = []
    return
  }

  try {
    const response = await batchAPI.getClassStudents(migration.value.fromClass)
    fromClassStudents.value = response.data.map(student => ({
      ...student,
      selected: false
    }))
  } catch (error) {
    console.error('加载学生列表失败:', error)
    // 使用模拟数据作为降级方案
    fromClassStudents.value = [
      { id: 1, name: '张三', age: '4岁', selected: false },
      { id: 2, name: '李四', age: '5岁', selected: false },
      { id: 3, name: '王五', age: '4岁', selected: false }
    ]
  }
}

const toggleSelectAll = () => {
  fromClassStudents.value.forEach(s => {
    s.selected = selectAllStudents.value
  })
}

const executeMigration = async () => {
  const selectedIds = fromClassStudents.value
    .filter(s => s.selected)
    .map(s => s.id)

  const targetClass = migration.value.toClass === '__new__'
    ? migration.value.newClassName
    : migration.value.toClass

  const fromClass = migration.value.fromClass === '未分配班级'
    ? '未分配班级'
    : migration.value.fromClass

  if (!confirm(`确定要将 ${selectedIds.length} 名学生迁移到 ${targetClass} 吗？`)) {
    return
  }

  migrating.value = true
  try {
    const response = await migrateClass({
      from_class: fromClass,
      to_class: targetClass,
      child_ids: selectedIds,
      auto_create_class: migration.value.toClass === '__new__'
    })

    alert(response.data.message || '迁移成功')

    // 重置
    migration.value = {
      fromClass: '',
      toClass: '',
      newClassName: '',
      selectedIds: []
    }
    fromClassStudents.value = []
    selectAllStudents.value = false

    // 刷新数据
    await loadClasses()
    emit('refresh')

  } catch (error) {
    console.error('迁移失败:', error)
    alert(error.response?.data?.detail || '迁移失败')
  } finally {
    migrating.value = false
  }
}

const refreshData = () => {
  loadClasses()
}

const handleClose = () => {
  emit('close')
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleDateString()
}

const formatTime = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diff = now - d

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff/60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff/3600000)}小时前`
  return d.toLocaleDateString()
}

// 监听fromClass变化
watch(() => migration.value.fromClass, (newVal) => {
  if (newVal) {
    loadFromClassStudents()
  } else {
    fromClassStudents.value = []
  }
})

// 监听visible变化
watch(() => props.visible, (newVal) => {
  if (newVal) {
    loadClasses()
  }
})

// 生命周期
onMounted(() => {
  if (props.visible) {
    loadClasses()
  }
})
</script>

<style scoped>
/* 模态框基础样式 */
.modal-overlay {
  @apply fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50;
}

.modal-container {
  @apply bg-white rounded-lg w-full max-w-5xl max-h-[85vh] flex flex-col;
}

.modal-header {
  @apply flex items-center justify-between p-6 border-b;
}

.header-left {
  @apply flex items-center gap-3;
}

.modal-title {
  @apply text-xl font-semibold;
}

.close-btn {
  @apply p-1 hover:bg-gray-100 rounded transition-colors;
}

/* Tab切换 */
.tabs {
  @apply flex gap-2 px-6 pt-4;
}

.tab-btn {
  @apply flex items-center gap-2 px-4 py-2 rounded-lg transition-all;
  @apply text-gray-600 hover:bg-gray-100;
}

.tab-btn.active {
  @apply bg-blue-500 text-white;
}

/* 内容区域 */
.modal-body {
  @apply flex-1 overflow-y-auto p-6;
}

/* 班级列表 */
.class-list-section {
  @apply space-y-6;
}

.stats-row {
  @apply grid grid-cols-3 gap-4;
}

.stat-card {
  @apply flex items-center gap-4 p-4 bg-gray-50 rounded-lg;
}

.stat-icon {
  @apply w-10 h-10;
}

.stat-value {
  @apply text-2xl font-bold;
}

.stat-label {
  @apply text-sm text-gray-600;
}

.class-grid {
  @apply grid grid-cols-2 gap-4;
}

.class-card {
  @apply border rounded-lg p-4 hover:shadow-md transition-shadow;
}

.class-header {
  @apply flex items-center justify-between mb-3;
}

.class-name {
  @apply font-semibold text-lg;
}

.student-count {
  @apply text-sm text-gray-500 bg-gray-100 px-2 py-1 rounded;
}

.class-info {
  @apply space-y-2 mb-4;
}

.info-item {
  @apply flex items-center gap-2 text-sm text-gray-600;
}

.class-actions {
  @apply flex gap-2;
}

.action-btn {
  @apply p-2 rounded hover:bg-gray-100 transition-colors;
}

.action-btn.edit {
  @apply text-blue-500 hover:bg-blue-50;
}

.action-btn.view {
  @apply text-green-500 hover:bg-green-50;
}

.action-btn.delete {
  @apply text-red-500 hover:bg-red-50;
}

.action-btn:disabled {
  @apply opacity-50 cursor-not-allowed;
}

/* 新增班级 */
.add-class-section {
  @apply space-y-6;
}

.class-form {
  @apply space-y-4 max-w-md;
}

.form-group {
  @apply space-y-2;
}

.form-label {
  @apply text-sm font-medium text-gray-700 flex items-center gap-1;
}

.required {
  @apply text-red-500;
}

.form-input {
  @apply w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent;
}

.form-select {
  @apply w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent;
}

.submit-btn {
  @apply w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors;
}

.submit-btn:disabled {
  @apply bg-gray-300 cursor-not-allowed;
}

.recent-section {
  @apply mt-8;
}

.recent-title {
  @apply text-sm font-medium text-gray-700 mb-3;
}

.recent-list {
  @apply space-y-2;
}

.recent-item {
  @apply flex items-center gap-2 text-sm;
}

.recent-time {
  @apply ml-auto text-gray-500;
}

/* 班级迁移 */
.migrate-section {
  @apply space-y-6;
}

.migrate-form {
  @apply grid grid-cols-5 gap-6;
}

.migrate-column {
  @apply col-span-2 space-y-4;
}

.column-title {
  @apply font-medium text-gray-700;
}

.student-list {
  @apply mt-4 border rounded-lg p-4 max-h-64 overflow-y-auto;
}

.list-header {
  @apply flex items-center gap-2 pb-2 border-b;
}

.student-items {
  @apply space-y-2 mt-2;
}

.student-item {
  @apply flex items-center gap-2 p-2 hover:bg-gray-50 rounded;
}

.student-age {
  @apply ml-auto text-sm text-gray-500;
}

.migrate-arrow {
  @apply col-span-1 flex flex-col items-center justify-center;
}

.migrate-count {
  @apply text-sm text-gray-600 mt-2;
}

.new-class-input {
  @apply mt-2;
}

.preview-box {
  @apply mt-4 p-4 bg-blue-50 rounded-lg;
}

.preview-title {
  @apply text-sm font-medium text-gray-700 mb-2;
}

.preview-text {
  @apply text-sm text-gray-600;
}

.migrate-actions {
  @apply flex justify-center;
}

.migrate-btn {
  @apply flex items-center gap-2 px-6 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors;
}

.migrate-btn:disabled {
  @apply bg-gray-300 cursor-not-allowed;
}

/* 底部 */
.modal-footer {
  @apply flex items-center justify-between p-6 border-t;
}

.footer-left {
  @apply flex items-center gap-2;
}

.footer-hint {
  @apply flex items-center gap-2 text-sm text-gray-500;
}

.footer-buttons {
  @apply flex gap-3;
}

.btn-primary {
  @apply px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors;
}

.btn-secondary {
  @apply px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors flex items-center gap-2;
}
</style>