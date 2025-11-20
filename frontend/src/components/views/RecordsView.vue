<template>
  <div class="records-container">
    <!-- 快速记录入口 -->
    <div class="quick-record-section">
      <h2 class="section-title">
        <Camera class="w-5 h-5 text-purple-600" />
        {{ userRole === 'teacher' ? '观察记录' : '成长记录' }}
      </h2>

      <div class="quick-actions">
        <button
          v-for="action in quickRecordActions"
          :key="action.id"
          @click="handleQuickRecord(action)"
          class="quick-action-btn"
        >
          <div :class="['action-icon', action.color]">
            <component :is="action.icon" class="w-6 h-6 text-white" />
          </div>
          <span class="action-text">{{ action.label }}</span>
        </button>
      </div>
    </div>

    <!-- 记录类型筛选 -->
    <div class="filter-section">
      <div class="filter-header">
        <div class="filter-tabs">
          <button
            v-for="type in recordTypes"
            :key="type.key"
            @click="currentType = type.key"
            :class="['filter-tab', { active: currentType === type.key }]"
          >
            {{ type.label }}
            <span v-if="type.count" class="tab-count">{{ type.count }}</span>
          </button>
        </div>

        <!-- 导出按钮 -->
        <div class="export-section">
          <div class="relative">
            <button
              @click="showExportMenu = !showExportMenu"
              :disabled="exporting || records.length === 0"
              class="export-btn"
            >
              <Download v-if="!exporting" class="w-4 h-4" />
              <div v-else class="w-4 h-4 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
              <span>{{ exporting ? '导出中...' : '导出PDF' }}</span>
            </button>

            <!-- 导出菜单 -->
            <Transition name="dropdown">
              <div v-if="showExportMenu && !exporting" class="export-menu">
                <button @click="exportFilteredRecords" class="export-menu-item">
                  <FileDown class="w-4 h-4" />
                  <span>导出当前筛选 ({{ filteredRecordsCount }}条)</span>
                </button>
                <button @click="exportAllRecords" class="export-menu-item">
                  <FileDown class="w-4 h-4" />
                  <span>导出全部记录 ({{ records.length }}条)</span>
                </button>
              </div>
            </Transition>
          </div>
        </div>
      </div>
    </div>

    <!-- 时间线记录 -->
    <div class="timeline-section">
      <div class="timeline">
        <div
          v-for="(group, index) in groupedRecords"
          :key="index"
          class="timeline-group"
        >
          <div class="timeline-date">
            <span class="date-text">{{ group.date }}</span>
          </div>

          <div class="timeline-items">
            <div
              v-for="record in group.records"
              :key="record.id"
              class="timeline-item"
            >
              <!-- 时间线节点 -->
              <div class="timeline-node" :class="`type-${record.type}`">
                <component :is="getRecordIcon(record.type)" class="w-3 h-3 text-white" />
              </div>

              <!-- 记录卡片 -->
              <div class="record-card">
                <div class="record-header">
                  <div class="record-info">
                    <h3 class="record-title">{{ record.title }}</h3>
                    <div class="record-meta">
                      <span class="meta-item">
                        <Clock class="w-3 h-3" />
                        {{ record.time }}
                      </span>
                      <span class="meta-item" v-if="userRole === 'teacher'">
                        <User class="w-3 h-3" />
                        {{ record.childName }}
                      </span>
                      <span class="meta-item">
                        <Tag class="w-3 h-3" />
                        {{ record.category }}
                      </span>
                    </div>
                  </div>
                  <div class="relative">
                    <button @click="toggleRecordMenu(record.id)" class="record-menu-btn">
                      <MoreVertical class="w-4 h-4" />
                    </button>
                    <!-- 下拉菜单 -->
                    <div v-if="activeMenuId === record.id" class="record-menu">
                      <button @click="editRecord(record)" class="menu-item">
                        <Edit2 class="w-4 h-4" />
                        <span>编辑</span>
                      </button>
                      <button @click="exportSingleRecord(record)" class="menu-item">
                        <Download class="w-4 h-4" />
                        <span>导出PDF</span>
                      </button>
                      <button @click="deleteRecord(record)" class="menu-item text-red-600 hover:bg-red-50">
                        <Trash2 class="w-4 h-4" />
                        <span>删除</span>
                      </button>
                    </div>
                  </div>
                </div>

                <div class="record-content">
                  <p class="record-text">{{ record.content }}</p>

                  <!-- 媒体内容 -->
                  <div v-if="record.media && record.media.length > 0" class="record-media">
                    <div class="media-grid">
                      <div
                        v-for="(item, idx) in record.media.slice(0, 4)"
                        :key="idx"
                        class="media-item"
                        @click="viewMedia(item, record, idx)"
                      >
                        <img
                          v-if="item.type === 'image'"
                          :src="item.url"
                          :alt="`图片${idx + 1}`"
                          class="media-img"
                        />
                        <div v-else-if="item.type === 'video'" class="media-video">
                          <Play class="w-8 h-8 text-white" />
                        </div>
                        <div v-else-if="item.type === 'audio'" class="media-audio">
                          <Mic class="w-6 h-6 text-purple-600" />
                        </div>
                      </div>
                      <div
                        v-if="record.media.length > 4"
                        class="media-more"
                        @click="viewMedia(record.media[0], record, 0)"
                      >
                        +{{ record.media.length - 4 }}
                      </div>
                    </div>
                  </div>

                  <!-- 标签 -->
                  <div v-if="record.tags && record.tags.length > 0" class="record-tags">
                    <span
                      v-for="tag in record.tags"
                      :key="tag"
                      class="tag"
                    >
                      #{{ tag }}
                    </span>
                  </div>

                  <!-- AI分析（教师端） -->
                  <div v-if="record.aiAnalysis && userRole === 'teacher'" class="ai-analysis">
                    <div class="analysis-header">
                      <Brain class="w-4 h-4 text-purple-600" />
                      <span class="analysis-title">AI分析</span>
                    </div>
                    <p class="analysis-text">{{ record.aiAnalysis }}</p>
                  </div>
                </div>

                <!-- 互动区域 -->
                <div class="record-footer">
                  <button class="footer-btn" @click="likeRecord(record)">
                    <Heart :class="['w-4 h-4', record.liked ? 'text-red-500 fill-red-500' : 'text-gray-400']" />
                    <span>{{ record.likes || 0 }}</span>
                  </button>
                  <button class="footer-btn" @click="commentRecord(record)">
                    <MessageCircle class="w-4 h-4 text-gray-400" />
                    <span>{{ record.comments || 0 }}</span>
                  </button>
                  <button class="footer-btn" @click="shareRecord(record)">
                    <Share2 class="w-4 h-4 text-gray-400" />
                    <span>分享</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 悬浮添加按钮 -->
    <button @click="showPhotoRecord = true" class="floating-add-btn">
      <Plus class="w-6 h-6" />
    </button>

    <!-- 拍照记录页面 -->
    <Transition name="slide">
      <PhotoRecordPage
        v-if="showPhotoRecord"
        :user-role="userRole"
        :is-mobile="isMobile"
        :record-type="recordType"
        @back="handlePhotoRecordBack"
      />
    </Transition>

    <!-- 图片预览组件 -->
    <ImagePreview
      :visible="showImagePreview"
      :images="previewImages"
      :initial-index="previewInitialIndex"
      @close="closeImagePreview"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  Camera, Mic, FileText, Clock, User, Tag,
  MoreVertical, Heart, MessageCircle, Share2, Plus,
  Brain, Calendar, Play, Star, Trophy, Book, Edit2, Trash2,
  Download, FileDown
} from 'lucide-vue-next'
import PhotoRecordPage from '@/components/PhotoRecordPage.vue'
import ImagePreview from '@/components/ImagePreview.vue'
import recordsAPI from '@/api/records'
import { adaptRecords, groupRecordsByDate } from '@/utils/recordsAdapter'
import { exportRecordToPDF, exportRecordsToPDF } from '@/utils/pdfExportEnhanced'

// Props
const props = defineProps({
  userRole: {
    type: String,
    default: 'parent'
  },
  isMobile: {
    type: Boolean,
    default: false
  }
})

// 状态
const currentType = ref('all')
const showPhotoRecord = ref(false) // 控制拍照记录页面显示
const recordType = ref('') // 记录当前选择的记录类型
const activeMenuId = ref(null) // 当前打开的菜单ID

// 图片预览相关状态
const showImagePreview = ref(false)
const previewImages = ref([])
const previewInitialIndex = ref(0)

// 导出相关状态
const showExportMenu = ref(false)
const exporting = ref(false)

// 快速记录操作
const quickRecordActions = computed(() => {
  if (props.userRole === 'teacher') {
    return [
      { id: 1, icon: Camera, label: '拍照观察', color: 'bg-blue-500' },
      { id: 2, icon: FileText, label: '文字记录', color: 'bg-green-500' },
      { id: 3, icon: Mic, label: '语音记录', color: 'bg-purple-500' },
      { id: 4, icon: Star, label: '表现评价', color: 'bg-orange-500' }
    ]
  } else {
    return [
      { id: 1, icon: Camera, label: '拍照记录', color: 'bg-blue-500' },
      { id: 2, icon: Trophy, label: '里程碑', color: 'bg-yellow-500' },
      { id: 3, icon: Book, label: '成长日记', color: 'bg-green-500' },
      { id: 4, icon: Mic, label: '语音记录', color: 'bg-purple-500' }
    ]
  }
})

// 记录类型
const recordTypes = ref([
  { key: 'all', label: '全部', count: 0 },
  { key: 'milestone', label: '里程碑', count: 0 },
  { key: 'daily', label: '日常', count: 0 },
  { key: 'health', label: '健康', count: 0 },
  { key: 'skill', label: '技能', count: 0 }
])

// 记录数据
const records = ref([])
const loading = ref(false)

// 按日期分组的记录
const groupedRecords = computed(() => {
  let filteredRecords = records.value

  if (currentType.value !== 'all') {
    filteredRecords = records.value.filter(r => r.type === currentType.value)
  }

  return groupRecordsByDate(filteredRecords)
})

// 当前筛选的记录数量
const filteredRecordsCount = computed(() => {
  if (currentType.value === 'all') {
    return records.value.length
  }
  return records.value.filter(r => r.type === currentType.value).length
})

// 加载记录数据
const loadRecords = async () => {
  loading.value = true
  try {
    const response = await recordsAPI.getRecords({
      limit: 50
    })

    // response 被 request.js 包装成了 { code, data, message }
    const recordsList = response.data || []
    records.value = adaptRecords(recordsList)

    // 更新统计
    updateRecordCounts()

    console.log(`✅ 加载了 ${records.value.length} 条观察记录`)
  } catch (error) {
    console.error('❌ 加载观察记录失败:', error)
    // 使用默认数据
    records.value = getMockRecords()
  } finally {
    loading.value = false
  }
}

// 更新记录统计
const updateRecordCounts = () => {
  const counts = {
    all: records.value.length,
    milestone: 0,
    daily: 0,
    health: 0,
    skill: 0
  }

  records.value.forEach(record => {
    if (counts[record.type] !== undefined) {
      counts[record.type]++
    }
  })

  recordTypes.value.forEach(type => {
    type.count = counts[type.key] || 0
  })
}

// 获取模拟数据（降级方案）
const getMockRecords = () => {
  const adaptedRecords = [
  {
    id: 1,
    type: 'milestone',
    title: '第一次独立穿衣服',
    time: '09:30',
    childName: '小明',
    category: '生活自理',
    content: '今天早上小明第一次完全独立穿好了衣服，包括扣扣子和拉拉链，虽然花了比较长时间，但是完成得很好！',
    media: [
      { type: 'image', url: '/api/placeholder/150/150' },
      { type: 'image', url: '/api/placeholder/150/150' }
    ],
    tags: ['独立性', '生活技能', '成长里程碑'],
    aiAnalysis: '显示出良好的精细动作发展和独立性提升，建议继续鼓励自主完成日常任务',
    likes: 5,
    comments: 2,
    liked: true
  },
  {
    id: 2,
    type: 'daily',
    title: '户外活动观察',
    time: '14:30',
    childName: '小红',
    category: '社交互动',
    content: '在户外活动时主动邀请其他小朋友一起玩游戏，表现出良好的社交主动性和合作精神',
    media: [
      { type: 'video', url: '/api/video/1' }
    ],
    tags: ['社交能力', '户外活动'],
    likes: 3,
    comments: 1
  },
  {
    id: 3,
    type: 'health',
    title: '午餐记录',
    time: '12:00',
    childName: '小刚',
    category: '饮食健康',
    content: '今天午餐吃得很好，蔬菜都吃完了，比之前有进步',
    tags: ['饮食', '健康'],
    likes: 2
  }
  ]
  return adaptedRecords
}

// 方法
const getRecordIcon = (type) => {
  const icons = {
    milestone: Trophy,
    daily: Calendar,
    health: Heart,
    skill: Star
  }
  return icons[type] || FileText
}

const handleQuickRecord = (action) => {
  recordType.value = action.label // 记录当前选择的记录类型
  showPhotoRecord.value = true // 打开拍照记录页面
}

// 切换菜单显示
const toggleRecordMenu = (recordId) => {
  activeMenuId.value = activeMenuId.value === recordId ? null : recordId
}

// 编辑记录
const editRecord = (record) => {
  activeMenuId.value = null
  console.log('编辑记录:', record.id)
  // TODO: 实现编辑功能
}

// 删除记录
const deleteRecord = async (record) => {
  activeMenuId.value = null

  if (!confirm(`确定要删除"${record.title}"吗？`)) {
    return
  }

  try {
    await recordsAPI.deleteRecord(record.id)
    alert('删除成功')
    // 重新加载记录列表
    loadRecords()
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败，请重试')
  }
}

const viewMedia = (item, record, index) => {
  if (item.type === 'image') {
    // 收集记录中的所有图片
    const images = record.media
      .filter(m => m.type === 'image')
      .map(m => m.url)

    // 设置预览参数
    previewImages.value = images
    previewInitialIndex.value = index
    showImagePreview.value = true
  } else {
    // 处理视频或音频
    console.log('查看媒体:', item)
  }
}

const closeImagePreview = () => {
  showImagePreview.value = false
}

const likeRecord = (record) => {
  record.liked = !record.liked
  record.likes = (record.likes || 0) + (record.liked ? 1 : -1)
}

const commentRecord = (record) => {
  console.log('评论记录:', record.id)
}

const shareRecord = (record) => {
  console.log('分享记录:', record.id)
}

// 处理拍照记录页面返回
const handlePhotoRecordBack = (saved = false) => {
  showPhotoRecord.value = false
  // 如果保存了新记录，刷新列表
  if (saved) {
    loadRecords()
  }
}

// 导出单条记录
const exportSingleRecord = async (record) => {
  try {
    exporting.value = true
    await exportRecordToPDF(record)
    alert('记录导出成功！')
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请重试')
  } finally {
    exporting.value = false
  }
}

// 导出当前筛选的所有记录
const exportFilteredRecords = async () => {
  try {
    exporting.value = true

    // 获取当前筛选的记录
    let filteredRecords = records.value
    if (currentType.value !== 'all') {
      filteredRecords = records.value.filter(r => r.type === currentType.value)
    }

    if (filteredRecords.length === 0) {
      alert('没有可导出的记录')
      return
    }

    // 导出选项
    const options = {
      title: '观察记录汇总报告',
      dateRange: `${new Date().toLocaleDateString('zh-CN')}`,
      childName: props.userRole === 'parent' ? filteredRecords[0]?.childName : ''
    }

    await exportRecordsToPDF(filteredRecords, options)
    alert(`成功导出 ${filteredRecords.length} 条记录！`)
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请重试')
  } finally {
    exporting.value = false
    showExportMenu.value = false
  }
}

// 导出所有记录
const exportAllRecords = async () => {
  try {
    exporting.value = true

    if (records.value.length === 0) {
      alert('没有可导出的记录')
      return
    }

    const options = {
      title: '观察记录完整报告',
      dateRange: `${new Date().toLocaleDateString('zh-CN')}`,
      childName: props.userRole === 'parent' ? records.value[0]?.childName : '全部学生'
    }

    await exportRecordsToPDF(records.value, options)
    alert(`成功导出 ${records.value.length} 条记录！`)
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请重试')
  } finally {
    exporting.value = false
    showExportMenu.value = false
  }
}

// 页面挂载时加载数据
onMounted(() => {
  loadRecords()

  // 点击外部关闭菜单
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.record-menu-btn') && !e.target.closest('.record-menu')) {
      activeMenuId.value = null
    }

    if (!e.target.closest('.export-btn') && !e.target.closest('.export-menu')) {
      showExportMenu.value = false
    }
  })
})
</script>

<style scoped>
.records-container {
  @apply px-3 sm:px-4 lg:px-6 py-4 max-w-7xl mx-auto pb-20;
}

/* 快速记录 */
.quick-record-section {
  @apply mb-6;
}

.section-title {
  @apply text-lg font-semibold text-gray-900 mb-3 flex items-center space-x-2;
}

.quick-actions {
  @apply grid grid-cols-4 gap-3;
}

.quick-action-btn {
  @apply flex flex-col items-center space-y-2;
}

.action-icon {
  @apply w-14 h-14 sm:w-16 sm:h-16 rounded-2xl flex items-center justify-center;
  @apply shadow-md active:scale-95 transition-transform;
}

.action-text {
  @apply text-xs sm:text-sm text-gray-600;
}

/* 筛选 */
.filter-section {
  @apply mb-6;
}

.filter-header {
  @apply flex items-center justify-between flex-wrap gap-3;
}

.filter-tabs {
  @apply flex space-x-2 overflow-x-auto pb-2;
  scrollbar-width: none;
}

.filter-tabs::-webkit-scrollbar {
  display: none;
}

.filter-tab {
  @apply px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg whitespace-nowrap;
  @apply text-xs sm:text-sm text-gray-600 hover:bg-gray-100;
  @apply flex items-center space-x-1 flex-shrink-0;
}

.filter-tab.active {
  @apply bg-purple-50 text-purple-600 font-medium;
}

.tab-count {
  @apply px-1.5 py-0.5 bg-purple-100 text-purple-600 text-xs rounded-full;
}

/* 导出按钮 */
.export-section {
  @apply flex items-center gap-2;
}

.export-btn {
  @apply px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white;
  @apply rounded-lg font-medium flex items-center gap-2 text-sm;
  @apply hover:from-purple-600 hover:to-pink-600 transition-all;
  @apply disabled:opacity-50 disabled:cursor-not-allowed;
  @apply shadow-md hover:shadow-lg;
}

.export-menu {
  @apply absolute right-0 mt-2 w-64 bg-white rounded-lg shadow-xl border border-gray-200 z-20;
  @apply py-2 overflow-hidden;
}

.export-menu-item {
  @apply w-full px-4 py-2.5 text-left text-sm text-gray-700 hover:bg-gray-50;
  @apply flex items-center gap-3 transition-colors;
}

.export-menu-item:hover {
  @apply bg-gradient-to-r from-purple-50 to-pink-50 text-purple-700;
}

/* 下拉动画 */
.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* 时间线 */
.timeline-section {
  @apply relative;
}

.timeline-group {
  @apply mb-6;
}

.timeline-date {
  @apply mb-3;
}

.date-text {
  @apply text-sm font-semibold text-gray-500 bg-gray-100 px-3 py-1 rounded-full inline-block;
}

.timeline-items {
  @apply relative pl-8 sm:pl-10;
}

.timeline-items::before {
  content: '';
  @apply absolute left-3 sm:left-4 top-0 bottom-0 w-0.5 bg-gray-200;
}

.timeline-item {
  @apply relative mb-4;
}

.timeline-node {
  @apply absolute -left-8 sm:-left-10 w-6 h-6 sm:w-7 sm:h-7 rounded-full;
  @apply flex items-center justify-center bg-white border-2;
  @apply shadow-sm;
}

.type-milestone {
  @apply border-yellow-400 bg-yellow-50;
}

.type-daily {
  @apply border-blue-400 bg-blue-50;
}

.type-health {
  @apply border-green-400 bg-green-50;
}

.type-skill {
  @apply border-purple-400 bg-purple-50;
}

/* 记录卡片 */
.record-card {
  @apply bg-white rounded-xl shadow-sm border border-gray-100 p-4;
}

.record-header {
  @apply flex items-start justify-between mb-3;
}

.record-info {
  @apply flex-1;
}

.record-title {
  @apply font-semibold text-gray-900 text-sm sm:text-base mb-1;
}

.record-meta {
  @apply flex items-center space-x-2 sm:space-x-3 text-xs text-gray-500;
}

.meta-item {
  @apply flex items-center space-x-0.5 sm:space-x-1;
}

.record-menu-btn {
  @apply p-1 text-gray-400 hover:bg-gray-50 rounded;
}

/* 记录菜单 */
.record-menu {
  @apply absolute right-0 mt-2 w-36 bg-white rounded-lg shadow-lg border border-gray-200 z-10;
  @apply py-1;
}

.menu-item {
  @apply w-full px-3 py-2 text-left text-sm text-gray-700 hover:bg-gray-50;
  @apply flex items-center space-x-2 transition-colors;
}

.record-content {
  @apply space-y-3;
}

.record-text {
  @apply text-sm text-gray-700 leading-relaxed;
}

/* 媒体 */
.record-media {
  @apply mt-3;
}

.media-grid {
  @apply grid grid-cols-4 gap-2;
}

.media-item {
  @apply relative aspect-square rounded-lg overflow-hidden bg-gray-100 cursor-pointer;
  @apply transition-all hover:scale-105 hover:shadow-lg;
}

.media-img {
  @apply w-full h-full object-cover;
}

.media-video, .media-audio {
  @apply w-full h-full flex items-center justify-center;
}

.media-video {
  @apply bg-black/80;
}

.media-audio {
  @apply bg-purple-50;
}

.media-more {
  @apply aspect-square bg-gray-100 rounded-lg flex items-center justify-center;
  @apply text-gray-600 font-semibold;
}

/* 标签 */
.record-tags {
  @apply flex flex-wrap gap-2;
}

.tag {
  @apply px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full;
}

/* AI分析 */
.ai-analysis {
  @apply p-3 bg-purple-50 rounded-lg;
}

.analysis-header {
  @apply flex items-center space-x-2 mb-2;
}

.analysis-title {
  @apply text-xs font-medium text-purple-600;
}

.analysis-text {
  @apply text-xs text-gray-700;
}

/* 互动区域 */
.record-footer {
  @apply flex items-center space-x-4 mt-4 pt-3 border-t border-gray-100;
}

.footer-btn {
  @apply flex items-center space-x-1 text-xs sm:text-sm text-gray-500;
  @apply hover:text-gray-700 transition-colors;
}

/* 悬浮按钮 */
.floating-add-btn {
  @apply fixed bottom-20 right-4 w-14 h-14 bg-gradient-to-br from-purple-500 to-pink-500;
  @apply rounded-full shadow-lg flex items-center justify-center text-white;
  @apply active:scale-95 transition-transform z-30;
}

/* 响应式 */
@media (max-width: 640px) {
  .quick-actions {
    @apply grid-cols-4 gap-2;
  }

  .action-icon {
    @apply w-12 h-12;
  }

  .action-text {
    @apply text-[10px];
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
