<template>
  <div class="knowledge-graph-container">
    <!-- 顶部统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card gradient-purple">
        <div class="stat-icon">
          <Brain class="w-8 h-8 text-white" />
        </div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stats.entities }}</h3>
          <p class="stat-label">核心实体</p>
        </div>
      </div>

      <div class="stat-card gradient-blue">
        <div class="stat-icon">
          <Share2 class="w-8 h-8 text-white" />
        </div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stats.relations }}</h3>
          <p class="stat-label">关系连接</p>
        </div>
      </div>

      <div class="stat-card gradient-green">
        <div class="stat-icon">
          <FileText class="w-8 h-8 text-white" />
        </div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stats.standards }}</h3>
          <p class="stat-label">国家标准</p>
        </div>
      </div>

      <div class="stat-card gradient-orange">
        <div class="stat-icon">
          <Target class="w-8 h-8 text-white" />
        </div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stats.accuracy }}%</h3>
          <p class="stat-label">准确率</p>
        </div>
      </div>
    </div>

    <!-- 知识图谱展示区 -->
    <div class="graph-section">
      <div class="section-header">
        <h2 class="section-title">
          <Sparkles class="w-5 h-5 text-purple-600" />
          政策标准数字化知识图谱
        </h2>
        <div class="view-controls">
          <button
            v-for="view in viewModes"
            :key="view"
            @click="currentView = view"
            :class="['view-btn', { active: currentView === view }]"
          >
            {{ viewLabels[view] }}
          </button>
        </div>
      </div>

      <!-- 新增：图谱模式选择器 -->
      <div v-if="currentView === 'graph'" class="graph-mode-selector">
        <div class="mode-tabs">
          <button
            v-for="mode in graphModes"
            :key="mode.value"
            @click="switchGraphMode(mode.value)"
            :class="['mode-btn', { active: graphMode === mode.value }]">
            <component :is="mode.icon" class="w-4 h-4" />
            {{ mode.label }}
          </button>
        </div>
      </div>

      <!-- 图谱可视化 -->
      <div class="graph-wrapper" v-if="currentView === 'graph'">
        <div v-if="loading" class="loading-overlay">
          <div class="loading-spinner"></div>
          <p>加载中...</p>
        </div>

        <div ref="graphContainer" class="graph-canvas" :data-mode="graphMode"></div>

        <!-- 图例（根据模式显示不同内容） -->
        <div class="graph-legend" v-if="graphMode === 'force'">
          <div class="legend-item" v-for="item in legendItems" :key="item.label">
            <span class="legend-dot" :style="{ background: item.color }"></span>
            <span class="legend-label">{{ item.label }}</span>
          </div>
        </div>

        <!-- 旭日图提示 -->
        <div class="graph-tips" v-if="graphMode === 'sunburst'">
          <Info class="w-4 h-4" />
          <span>点击扇形区域可钻取查看，点击中心返回上级</span>
        </div>

        <!-- 3D图控制提示 -->
        <div class="graph-tips" v-if="graphMode === '3d'">
          <Info class="w-4 h-4" />
          <span>鼠标拖动旋转视图，滚轮缩放，右键平移</span>
        </div>
      </div>

      <!-- 层级视图 -->
      <div class="hierarchy-view" v-else-if="currentView === 'hierarchy'">
        <div class="age-group" v-for="group in ageGroups" :key="group.id">
          <div class="group-header" @click="toggleGroup(group.id)">
            <ChevronRight :class="['chevron', { expanded: expandedGroups.includes(group.id) }]" />
            <span class="group-title">{{ group.name }}</span>
            <span class="group-badge">{{ group.count }}项标准</span>
          </div>

          <transition name="collapse">
            <div v-if="expandedGroups.includes(group.id)" class="group-content">
              <div class="domain-card" v-for="domain in group.domains" :key="domain.name">
                <h4 class="domain-name">{{ domain.name }}</h4>
                <div class="indicators">
                  <div class="indicator" v-for="indicator in domain.indicators" :key="indicator">
                    <CheckCircle class="w-4 h-4 text-green-500" />
                    <span>{{ indicator }}</span>
                  </div>
                </div>
              </div>
            </div>
          </transition>
        </div>
      </div>

      <!-- 搜索视图 -->
      <div class="search-view" v-else-if="currentView === 'search'">
        <div class="search-box">
          <Search class="search-icon" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="搜索全部261个发展评估项..."
            class="search-input"
            @input="handleSearch"
          />
        </div>

        <div v-if="searchStats.total_found > 0" class="search-stats">
          <p class="text-sm text-gray-600">
            在 <span class="font-semibold">{{ searchStats.total_items }}</span> 个评估项中
            找到 <span class="font-semibold text-purple-600">{{ searchStats.total_found }}</span> 条结果，
            显示前 <span class="font-semibold">{{ searchStats.returned }}</span> 条
          </p>
        </div>

        <div class="search-results" v-if="searchResults.length > 0">
          <div
            class="result-card"
            v-for="result in searchResults"
            :key="result.id"
            @click="toggleResultExpand(result.id)"
            :class="{ 'expanded': expandedResults.includes(result.id) }"
          >
            <div class="result-header">
              <span class="result-type">{{ getTypeLabel(result.type) }}</span>
              <span class="result-age">{{ result.ageRange || result.age_text || '' }}</span>
              <ChevronDown v-if="!expandedResults.includes(result.id)" class="expand-icon" />
              <ChevronUp v-else class="expand-icon" />
            </div>
            <h4 class="result-title">{{ result.title }}</h4>
            <p class="result-desc" v-if="result.description">{{ result.description }}</p>
            <p class="result-domain" v-if="result.domain">
              <span class="text-gray-500">领域：</span>{{ result.domain }}
            </p>

            <!-- 展开的详细信息 -->
            <transition name="expand">
              <div v-if="expandedResults.includes(result.id)" class="result-details">
                <div v-if="result.operation_method" class="detail-section">
                  <h5 class="detail-label">
                    <Activity class="w-4 h-4 text-blue-500" />
                    操作过程
                  </h5>
                  <p class="detail-content">{{ result.operation_method }}</p>
                </div>
                <div v-if="result.pass_criteria" class="detail-section">
                  <h5 class="detail-label">
                    <CheckCircle class="w-4 h-4 text-green-500" />
                    通过标准
                  </h5>
                  <p class="detail-content">{{ result.pass_criteria }}</p>
                </div>
                <div v-if="result.policy_reference" class="detail-section">
                  <h5 class="detail-label">
                    <BookOpen class="w-4 h-4 text-purple-500" />
                    政策依据
                  </h5>
                  <p class="detail-content">{{ result.policy_reference }}</p>
                </div>
              </div>
            </transition>

            <div class="result-tags" v-if="result.tags">
              <span class="tag" v-for="tag in result.tags" :key="tag">{{ tag }}</span>
            </div>
          </div>
        </div>

        <div v-else-if="searchQuery" class="no-results">
          <AlertCircle class="w-12 h-12 text-gray-300 mx-auto mb-2" />
          <p class="text-gray-500">未找到相关内容</p>
        </div>
      </div>
    </div>

    <!-- 新增：评估项目详情弹窗 -->
    <el-dialog
      v-model="showItemDetail"
      :title="currentItem?.description"
      width="600px"
      class="item-detail-dialog">

      <div class="detail-content" v-if="currentItem">
        <!-- 基本信息 -->
        <div class="detail-section">
          <h4 class="section-title">
            <FileText class="w-4 h-4" />
            基本信息
          </h4>
          <div class="info-grid">
            <div class="info-item">
              <label>月龄：</label>
              <span>{{ currentItem.age_month }}个月</span>
            </div>
            <div class="info-item">
              <label>领域：</label>
              <span>{{ currentItem.domain }}</span>
            </div>
            <div class="info-item">
              <label>DQ值：</label>
              <span>{{ currentItem.dq_value || '--' }}</span>
            </div>
          </div>
        </div>

        <!-- 操作方法 -->
        <div class="detail-section" v-if="currentItem.operation_method">
          <h4 class="section-title">
            <Activity class="w-4 h-4" />
            操作方法
          </h4>
          <p class="section-content">{{ currentItem.operation_method }}</p>
        </div>

        <!-- 通过标准 -->
        <div class="detail-section" v-if="currentItem.pass_criteria">
          <h4 class="section-title">
            <CheckCircle class="w-4 h-4" />
            通过标准
          </h4>
          <p class="section-content">{{ currentItem.pass_criteria }}</p>
        </div>

        <!-- 政策依据 -->
        <div class="detail-section" v-if="currentItem.policy_reference">
          <h4 class="section-title">
            <BookOpen class="w-4 h-4" />
            政策依据
          </h4>
          <p class="section-content">{{ currentItem.policy_reference }}</p>
        </div>
      </div>

      <template #footer>
        <button @click="showItemDetail = false" class="btn-cancel">关闭</button>
        <button @click="startAssessment" class="btn-primary">
          <Play class="w-4 h-4" />
          开始评估
        </button>
      </template>
    </el-dialog>

    <!-- AI分析建议 -->
    <div class="ai-insights">
      <div class="insight-header">
        <div class="flex items-center space-x-2">
          <Zap class="w-5 h-5 text-yellow-500" />
          <h3 class="text-lg font-semibold">AI 智能分析</h3>
        </div>
        <button class="refresh-btn" @click="refreshInsights">
          <RefreshCw class="w-4 h-4" />
        </button>
      </div>

      <div class="insight-content">
        <div class="insight-item" v-for="insight in aiInsights" :key="insight.id">
          <div class="insight-icon" :class="insight.iconClass">
            <component :is="insight.icon" class="w-5 h-5" />
          </div>
          <div class="insight-text">
            <h4 class="font-medium text-gray-900">{{ insight.title }}</h4>
            <p class="text-sm text-gray-600 mt-1">{{ insight.content }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 快速操作 -->
    <div class="quick-actions" v-if="userRole === 'teacher'">
      <button class="action-btn primary">
        <Download class="w-4 h-4" />
        导出知识图谱
      </button>
      <button class="action-btn secondary">
        <BookOpen class="w-4 h-4" />
        查看政策原文
      </button>
      <button class="action-btn secondary">
        <HelpCircle class="w-4 h-4" />
        使用指南
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
// 导入所有 echarts-gl 功能
import 'echarts-gl'
import {
  Brain, Share2, FileText, Target, Sparkles, Search,
  ChevronRight, ChevronDown, ChevronUp, CheckCircle, AlertCircle, Zap, RefreshCw,
  Download, BookOpen, HelpCircle, TrendingUp, Users, Activity,
  Box, Sun, Network, Info, Play  // 新增图标
} from 'lucide-vue-next'
import { ElDialog } from 'element-plus'
import knowledgeGraphAPI from '@/api/knowledge-graph'

const router = useRouter()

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

// 状态
const currentView = ref('graph')
const graphMode = ref('force')  // 新增：图谱模式 force | sunburst | 3d
const searchQuery = ref('')
const expandedGroups = ref(['0-3'])
const graphContainer = ref(null)
let graphChart = null
const loading = ref(false)
const showItemDetail = ref(false)  // 新增：详情弹窗
const currentItem = ref(null)  // 新增：当前选中项

// 统计数据
const stats = ref({
  entities: 298,
  relations: 819,
  standards: 2,
  accuracy: 97.4
})

// 视图模式
const viewModes = ['graph', 'hierarchy', 'search']
const viewLabels = {
  graph: '图谱视图',
  hierarchy: '层级视图',
  search: '搜索视图'
}

// 新增：图谱模式
const graphModes = [
  { value: 'force', label: '力导向图', icon: Network },
  { value: 'sunburst', label: '旭日图', icon: Sun },
  { value: '3d', label: '3D网络', icon: Box }
]

// 图例项
const legendItems = [
  { label: '健康领域', color: '#10B981' },
  { label: '语言领域', color: '#3B82F6' },
  { label: '社会领域', color: '#F59E0B' },
  { label: '科学领域', color: '#8B5CF6' },
  { label: '艺术领域', color: '#EC4899' }
]

// 年龄分组数据
const ageGroups = ref([])

// 搜索结果
const searchResults = ref([])

// 搜索统计信息
const searchStats = ref({
  total_found: 0,
  returned: 0,
  total_items: 0
})

// 展开的结果卡片ID列表
const expandedResults = ref([])

// AI分析洞察
const aiInsights = ref([])

// 数据加载方法
const loadStats = async () => {
  try {
    const response = await knowledgeGraphAPI.getStats()
    if (response.data) {
      stats.value = {
        entities: response.data.entities.total,
        relations: response.data.relations.total,
        standards: response.data.standards.count,
        accuracy: response.data.accuracy
      }
    }
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

const loadAgeGroups = async () => {
  try {
    const response = await knowledgeGraphAPI.getAgeGroups()
    if (response.data) {
      ageGroups.value = response.data
    }
  } catch (error) {
    console.error('加载年龄分组失败:', error)
  }
}

const loadInsights = async () => {
  try {
    const response = await knowledgeGraphAPI.getInsights()
    if (response.data) {
      // 添加图标映射
      const iconMap = {
        trend: TrendingUp,
        difference: Users,
        recommendation: Activity,
        alert: AlertCircle
      }
      const colorMap = {
        trend: 'bg-green-100 text-green-600',
        difference: 'bg-blue-100 text-blue-600',
        recommendation: 'bg-purple-100 text-purple-600',
        alert: 'bg-red-100 text-red-600'
      }

      aiInsights.value = response.data.map(insight => ({
        ...insight,
        icon: iconMap[insight.type] || Activity,
        iconClass: colorMap[insight.type] || 'bg-gray-100 text-gray-600'
      }))
    }
  } catch (error) {
    console.error('加载AI洞察失败:', error)
  }
}

// 方法
const toggleGroup = (groupId) => {
  const index = expandedGroups.value.indexOf(groupId)
  if (index > -1) {
    expandedGroups.value.splice(index, 1)
  } else {
    expandedGroups.value.push(groupId)
  }
}

const handleSearch = async () => {
  if (!searchQuery.value) {
    searchResults.value = []
    searchStats.value = {
      total_found: 0,
      returned: 0,
      total_items: 0
    }
    expandedResults.value = []
    return
  }

  try {
    loading.value = true
    const response = await knowledgeGraphAPI.search(searchQuery.value)
    if (response.data) {
      searchResults.value = response.data
      searchStats.value = {
        total_found: response.total_found || 0,
        returned: response.returned || 0,
        total_items: response.total_items || 0
      }
      expandedResults.value = []
    }
  } catch (error) {
    console.error('搜索失败:', error)
    // 使用默认数据作为降级方案
    searchResults.value = [
      {
        id: 1,
        type: 'domain',
        title: '语言领域',
        description: '幼儿语言发展评估'
      }
    ]
    searchStats.value = {
      total_found: 1,
      returned: 1,
      total_items: 261
    }
  } finally {
    loading.value = false
  }
}

const refreshInsights = () => {
  loadInsights()
}

// 获取类型标签
const getTypeLabel = (type) => {
  const typeMap = {
    'assessment_item': '评估项',
    'domain': '发展领域',
    'age': '年龄段',
    'age_group': '年龄组'
  }
  return typeMap[type] || type
}

// 切换搜索结果卡片的展开状态
const toggleResultExpand = (id) => {
  const index = expandedResults.value.indexOf(id)
  if (index > -1) {
    expandedResults.value.splice(index, 1)
  } else {
    expandedResults.value.push(id)
  }
}

// 新增：切换图谱模式
const switchGraphMode = async (mode, forceInit = false) => {
  // 如果模式相同且不是强制初始化，直接返回
  if (graphMode.value === mode && !forceInit) return

  graphMode.value = mode
  loading.value = true

  // 销毁旧图表，确保完全清理
  if (graphChart) {
    try {
      graphChart.clear()  // 先清空图表内容
      graphChart.dispose()  // 再销毁实例
      graphChart = null
    } catch (err) {
      console.error('销毁图表失败:', err)
      graphChart = null
    }
  }

  // 等待DOM更新和垃圾回收
  await nextTick()
  await new Promise(resolve => setTimeout(resolve, 100))

  // 根据模式加载不同数据和渲染
  try {
    switch (mode) {
      case 'force':
        await initForceGraph()
        break
      case 'sunburst':
        await initSunburst()
        break
      case '3d':
        await init3DNetwork()
        break
    }
  } catch (error) {
    console.error(`初始化${mode}图表失败:`, error)
    // 如果失败，尝试回退到力导向图
    if (mode !== 'force') {
      graphMode.value = 'force'
      await initForceGraph()
    }
  }

  loading.value = false
}

// 新增：初始化旭日图
const initSunburst = async () => {
  if (!graphContainer.value) return

  try {
    const response = await knowledgeGraphAPI.getHierarchy()
    const hierarchyData = response.data

    graphChart = echarts.init(graphContainer.value)

    const option = {
      backgroundColor: 'transparent',
      title: {
        text: '知识图谱层级结构',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          const { name, value, data } = params
          if (data.itemData) {
            return `
              <div style="padding: 10px;">
                <strong>${name}</strong><br/>
                月龄：${data.itemData.age_month}个月<br/>
                领域：${data.itemData.domain}<br/>
                点击查看详情
              </div>
            `
          }
          return `${name}: ${value}项`
        }
      },
      series: [{
        type: 'sunburst',
        data: hierarchyData.children,
        radius: [0, '90%'],
        label: {
          fontSize: 10,
          color: '#333'
        },
        itemStyle: {
          borderRadius: 5,
          borderColor: '#fff',
          borderWidth: 2
        },
        levels: [
          {}, // 0级配置（留空使用默认）
          {
            // 1级：领域
            r0: '0%',
            r: '35%',
            label: {
              fontSize: 14,
              fontWeight: 'bold'
            }
          },
          {
            // 2级：年龄段
            r0: '35%',
            r: '60%',
            label: {
              fontSize: 12
            }
          },
          {
            // 3级：评估项
            r0: '60%',
            r: '90%',
            label: {
              position: 'outside',
              fontSize: 10,
              silent: false
            },
            itemStyle: {
              borderWidth: 1
            }
          }
        ],
        emphasis: {
          focus: 'ancestor',
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }]
    }

    graphChart.setOption(option)

    // 点击事件
    graphChart.on('click', (params) => {
      if (params.data.itemData) {
        // 点击了评估项目
        currentItem.value = params.data.itemData
        showItemDetail.value = true
      }
    })

  } catch (error) {
    console.error('初始化旭日图失败:', error)
  }
}

// 新增：初始化3D网络
const init3DNetwork = async () => {
  if (!graphContainer.value) return

  try {
    const response = await knowledgeGraphAPI.getNetwork3D(150)
    const { nodes, links } = response.data

    graphChart = echarts.init(graphContainer.value)

    // 检测是否为移动设备
    const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) || window.innerWidth < 768

    // 为节点生成3D坐标
    const nodes3D = nodes.map((node, i) => {
      const angle = (i / nodes.length) * Math.PI * 2
      const radius = Math.random() * 50 + 20
      const height = (Math.random() - 0.5) * 100

      return {
        name: node.name,
        value: [
          radius * Math.cos(angle),  // x
          radius * Math.sin(angle),  // y
          height,                     // z
          node.value || 10,          // 大小值
          node.type                   // 类型（用于颜色）
        ],
        itemStyle: {
          color: getColorByType(node.type)
        },
        label: {
          show: true,  // 移动端也显示标签
          formatter: node.name,
          fontSize: isMobile ? 8 : 10,  // 移动端字体更小
          color: '#333'
        },
        emphasis: {
          label: {
            show: true
          }
        },
        id: node.id,
        type: node.type
      }
    })

    // 生成3D连线数据
    const lines3D = links.map(link => {
      const sourceNode = nodes3D.find(n => n.id === link.source)
      const targetNode = nodes3D.find(n => n.id === link.target)

      if (sourceNode && targetNode) {
        return {
          coords: [
            [sourceNode.value[0], sourceNode.value[1], sourceNode.value[2]],
            [targetNode.value[0], targetNode.value[1], targetNode.value[2]]
          ],
          lineStyle: {
            width: isMobile ? 0.5 : 1,
            color: 'rgba(100, 149, 237, 0.2)',
            opacity: isMobile ? 0.3 : 0.5
          }
        }
      }
      return null
    }).filter(Boolean)

    // 移动端简化配置
    const mobileConfig = {
      grid3D: {
        show: false,
        boxWidth: 200,
        boxHeight: 100,
        boxDepth: 200,
        viewControl: {
          projection: 'perspective',
          autoRotate: false,  // 移动端关闭自动旋转
          autoRotateSpeed: 5,
          distance: 250,
          alpha: 20,
          beta: 30
        },
        light: {
          main: {
            intensity: 1,
            shadow: false  // 移动端关闭阴影
          },
          ambient: {
            intensity: 0.8
          }
        },
        postEffect: {
          enable: false  // 移动端完全关闭后期效果
        }
      },
      series: [
        {
          type: 'scatter3D',
          data: nodes3D,
          symbolSize: (val) => Math.max(val[3] / 3, 8),  // 移动端稍微减小节点
          symbol: 'circle',
          // 移动端也显示标签
          label: {
            show: true,
            formatter: '{b}',
            position: 'top',
            distance: 3,
            textStyle: {
              color: '#333',
              fontSize: 8,  // 移动端字体较小
              fontWeight: 'normal'
            }
          },
          itemStyle: {
            borderWidth: 0,
            opacity: 0.9
          },
          emphasis: {
            scale: 1.2,
            itemStyle: {
              opacity: 1
            },
            label: {
              show: true,
              formatter: '{b}',
              position: 'top',
              distance: 5,
              textStyle: {
                color: '#333',
                backgroundColor: 'rgba(255, 255, 255, 0.8)',
                padding: 3,
                borderRadius: 3,
                fontSize: 12
              }
            }
          }
        },
        {
          type: 'line3D',
          data: lines3D,
          lineStyle: {
            width: 0.5,
            opacity: 0.3
          }
        }
      ]
    }

    // PC端完整配置
    const desktopConfig = {
      grid3D: {
        show: false,
        boxWidth: 200,
        boxHeight: 100,
        boxDepth: 200,
        viewControl: {
          projection: 'perspective',
          autoRotate: true,
          autoRotateSpeed: 10,
          distance: 200,
          alpha: 30,
          beta: 30,
          minAlpha: -90,
          maxAlpha: 90
        },
        light: {
          main: {
            intensity: 1.2,
            shadow: true
          },
          ambient: {
            intensity: 0.3
          }
        },
        postEffect: {
          enable: true,
          bloom: {
            enable: true,
            intensity: 0.1
          },
          // 关闭SSAO，避免纹理缓冲区错误
          SSAO: {
            enable: false
          }
        }
      },
      series: [
        {
          type: 'scatter3D',
          data: nodes3D,
          symbolSize: (val) => Math.max(val[3] / 2, 10),
          symbol: 'circle',
          shading: 'realistic',  // PC端使用真实感渲染
          realisticMaterial: {
            roughness: 0.2,
            metalness: 0
          },
          label: {
            show: true,
            formatter: '{b}',
            position: 'top',
            distance: 5,
            textStyle: {
              color: '#333',
              fontSize: 10,
              fontWeight: 'normal'
            }
          },
          itemStyle: {
            borderWidth: 0,
            opacity: 0.95
          },
          emphasis: {
            scale: 1.3,
            itemStyle: {
              borderColor: '#fff',
              borderWidth: 2,
              opacity: 1
            },
            label: {
              show: true,
              formatter: '{b}',
              position: 'top',
              distance: 8,
              textStyle: {
                color: '#000',
                backgroundColor: 'rgba(255, 255, 255, 0.9)',
                padding: 5,
                borderRadius: 3,
                fontSize: 14,
                fontWeight: 'bold'
              }
            }
          },
          animation: true,
          animationDurationUpdate: 1000
        },
        {
          type: 'line3D',
          data: lines3D,
          lineStyle: {
            width: 1.5,
            color: 'rgba(100, 149, 237, 0.3)',
            opacity: 0.4
          },
          effect: {
            show: false,
            period: 4,
            constantSpeed: 100,
            trailLength: 0.1
          }
        }
      ]
    }

    const option = {
      backgroundColor: 'transparent',
      title: {
        text: isMobile ? '知识图谱3D' : '知识图谱3D网络',
        left: 'center',
        textStyle: {
          fontSize: isMobile ? 14 : 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        show: true,
        formatter: (params) => {
          if (params.componentType === 'series' && params.seriesType === 'scatter3D') {
            const node = nodes3D[params.dataIndex]
            return `
              <div style="padding: 10px;">
                <strong>${node.name}</strong><br/>
                类型：${node.type}<br/>
                ${node.type === 'AssessmentItem' ? '点击查看详情' : ''}
              </div>
            `
          }
          return ''
        }
      },
      xAxis3D: {
        type: 'value',
        show: false
      },
      yAxis3D: {
        type: 'value',
        show: false
      },
      zAxis3D: {
        type: 'value',
        show: false
      },
      ...(isMobile ? mobileConfig : desktopConfig)
    }

    graphChart.setOption(option)

    // 点击事件 - 修复点击处理
    graphChart.on('click', (params) => {
      console.log('3D图点击事件:', params)
      if (params.componentType === 'series' && params.seriesType === 'scatter3D') {
        const clickedNode = nodes3D[params.dataIndex]
        console.log('点击的节点:', clickedNode)

        if (clickedNode && clickedNode.type === 'AssessmentItem') {
          // 如果是评估项，加载详情
          // 从节点ID中提取数字部分
          let itemId = clickedNode.id
          if (itemId.startsWith('item_')) {
            itemId = itemId.replace('item_', '')
          }
          loadItemDetail(itemId)
        } else {
          // 非评估项节点，显示基本信息
          console.log(`节点类型: ${clickedNode.type}, 名称: ${clickedNode.name}`)
          // 可以添加一个提示或显示简单信息
        }
      }
    })

  } catch (error) {
    console.error('初始化3D网络失败:', error)
  }
}

// 新增：加载评估项详情
const loadItemDetail = async (itemId) => {
  try {
    // 从 "item_111" 格式提取数字ID
    let numericId = itemId
    if (typeof itemId === 'string' && itemId.startsWith('item_')) {
      numericId = itemId.replace('item_', '')
    }

    const response = await knowledgeGraphAPI.getItemDetail(numericId)
    currentItem.value = response.data
    showItemDetail.value = true
  } catch (error) {
    console.error('加载详情失败:', error)
    // 如果加载失败，尝试显示基本信息
    if (error.response?.status === 404) {
      console.log('评估项不存在或ID格式不匹配')
    }
  }
}

// 新增：开始评估
const startAssessment = () => {
  if (currentItem.value) {
    router.push({
      path: '/assessment',
      query: {
        itemId: currentItem.value.item_id,
        domain: currentItem.value.domain
      }
    })
  }
}

// 修改：初始化力导向图
const initForceGraph = async () => {
  if (!graphContainer.value) return

  try {
    // 获取图谱结构数据
    loading.value = true
    const response = await knowledgeGraphAPI.getStructure(100)
    const graphData = response.data

    if (!graphData || !graphData.nodes || graphData.nodes.length === 0) {
      console.log('使用默认数据')
      // 使用模拟数据作为降级方案
      graphChart = echarts.init(graphContainer.value)
      graphChart.setOption(getDefaultOption())
      return
    }

    graphChart = echarts.init(graphContainer.value)

    // 处理节点数据
    const nodes = graphData.nodes.map(node => ({
      id: node.id,
      name: node.label || node.id,
      value: 20,
      symbolSize: node.type === 'domain' ? 100 : (node.type === 'age_group' ? 70 : 40),
      category: getCategoryByType(node.type),
      itemStyle: {
        color: getColorByType(node.type),
        borderWidth: 3,
        borderColor: '#fff',
        shadowBlur: 15,
        shadowColor: getColorByType(node.type)
      },
      label: {
        show: true,
        fontSize: node.type === 'domain' ? 14 : (node.type === 'age_group' ? 12 : 10),
        fontWeight: node.type === 'domain' ? 'bold' : 'normal',
        color: '#333'
      }
    }))

    // 处理边数据
    const links = (graphData.edges || []).map(edge => ({
      source: edge.source,
      target: edge.target,
      value: edge.value || 1,
      lineStyle: {
        width: 2,
        opacity: 0.3,
        curveness: 0.2
      }
    }))

    const option = {
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          if (params.dataType === 'node') {
            return `<div style="padding: 8px;">
              <strong>${params.data.name}</strong><br/>
              类型: ${getCategoryName(params.data.category)}<br/>
              连接数: ${params.data.value || 0}
            </div>`
          } else if (params.dataType === 'edge') {
            return `${params.data.source} → ${params.data.target}`
          }
          return ''
        }
      },
      legend: {
        data: ['年龄段', '领域', '评估项'],
        orient: 'horizontal',
        left: 'center',
        bottom: 10,
        itemWidth: 15,
        itemHeight: 15,
        textStyle: {
          fontSize: 12
        }
      },
      series: [{
        type: 'graph',
        layout: 'force',
        animation: true,
        animationDuration: 2000,
        animationEasingUpdate: 'quinticInOut',
        data: nodes,
        links: links,
        roam: true,
        draggable: true,
        focusNodeAdjacency: true,
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 5,
            opacity: 0.8
          },
          itemStyle: {
            borderWidth: 3
          }
        },
        force: {
          repulsion: 1500,
          gravity: 0.03,
          edgeLength: [150, 300],
          layoutAnimation: true,
          friction: 0.8,
          initLayout: 'circular'
        },
        lineStyle: {
          color: 'source',
          curveness: 0.3,
          opacity: 0.4
        },
        categories: [
          {
            name: '年龄段',
            itemStyle: {
              color: '#3B82F6',
              borderColor: '#2563EB'
            }
          },
          {
            name: '领域',
            itemStyle: {
              color: '#10B981',
              borderColor: '#059669'
            }
          },
          {
            name: '评估项',
            itemStyle: {
              color: '#F59E0B',
              borderColor: '#D97706'
            }
          }
        ]
      }]
    }

    graphChart.setOption(option)

  } catch (error) {
    console.error('初始化力导向图失败:', error)
    // 使用默认配置
    if (graphContainer.value) {
      graphChart = echarts.init(graphContainer.value)
      graphChart.setOption(getDefaultOption())
    }
  } finally {
    loading.value = false
  }
}

// 获取默认配置（降级方案）
const getDefaultOption = () => {
  return {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}个连接'
    },
    series: [{
      type: 'graph',
      layout: 'force',
      data: generateGraphData(),
      links: generateGraphLinks(),
      roam: true,
      label: {
        show: true,
        position: 'right',
        formatter: '{b}'
      },
      force: {
        repulsion: 100,
        gravity: 0.1,
        edgeLength: [10, 50]
      },
      lineStyle: {
        color: 'source',
        curveness: 0.3
      }
    }]
  }
}

// 根据类型获取分类
const getCategoryByType = (type) => {
  const categoryMap = {
    'age_group': 0,
    'domain': 1,
    'assessment_item': 2
  }
  return categoryMap[type] || 0
}

// 根据类型获取颜色
const getColorByType = (type) => {
  const colorMap = {
    'Domain': '#10B981',
    'AgeGroup': '#3B82F6',
    'AgePhase': '#3B82F6',
    'AssessmentItem': '#F59E0B',
    'PolicyStandard': '#8B5CF6',
    'DQLevel': '#EC4899',
    'age_group': '#3B82F6',
    'domain': '#10B981',
    'assessment_item': '#F59E0B'
  }
  return colorMap[type] || '#6B7280'
}

// 获取分类名称
const getCategoryName = (category) => {
  const names = ['年龄段', '领域', '评估项']
  return names[category] || '其他'
}

// 生成图数据（模拟）
const generateGraphData = () => {
  const categories = ['健康', '语言', '社会', '科学', '艺术']
  const colors = ['#10B981', '#3B82F6', '#F59E0B', '#8B5CF6', '#EC4899']

  return categories.map((cat, i) => ({
    name: `${cat}领域`,
    value: Math.floor(Math.random() * 50) + 30,
    symbolSize: 40 + Math.random() * 20,
    category: i,
    itemStyle: {
      color: colors[i]
    }
  }))
}

const generateGraphLinks = () => {
  return [
    { source: '健康领域', target: '语言领域', value: 15 },
    { source: '语言领域', target: '社会领域', value: 20 },
    { source: '社会领域', target: '科学领域', value: 12 },
    { source: '科学领域', target: '艺术领域', value: 18 },
    { source: '艺术领域', target: '健康领域', value: 10 }
  ]
}

onMounted(() => {
  // 加载所有数据
  loadStats()
  loadAgeGroups()
  loadInsights()

  // 初始化图谱 - 第一次加载时强制初始化
  if (currentView.value === 'graph') {
    setTimeout(() => {
      switchGraphMode(graphMode.value, true)  // 传入 true 强制初始化
    }, 100)
  }
})

// 监听视图切换
watch(currentView, (newView) => {
  if (newView === 'graph') {
    setTimeout(() => {
      // 视图切换时也检查是否需要初始化
      if (!graphChart) {
        switchGraphMode(graphMode.value, true)  // 如果图表不存在，强制初始化
      } else {
        switchGraphMode(graphMode.value)  // 否则正常切换
      }
    }, 100)
  }
})

// 响应式处理 - 窗口大小变化时重新渲染
if (typeof window !== 'undefined') {
  window.addEventListener('resize', () => {
    if (graphChart) {
      graphChart.resize()
    }
  })
}
</script>

<style scoped>
.knowledge-graph-container {
  @apply p-4 lg:p-6 max-w-7xl mx-auto;
}

/* 统计卡片 */
.stats-grid {
  @apply grid grid-cols-2 lg:grid-cols-4 gap-3 lg:gap-4 mb-6;
}

.stat-card {
  @apply rounded-xl p-4 flex items-center space-x-3 text-white;
}

.gradient-purple {
  @apply bg-gradient-to-br from-purple-500 to-purple-600;
}

.gradient-blue {
  @apply bg-gradient-to-br from-blue-500 to-blue-600;
}

.gradient-green {
  @apply bg-gradient-to-br from-green-500 to-green-600;
}

.gradient-orange {
  @apply bg-gradient-to-br from-orange-500 to-orange-600;
}

.stat-icon {
  @apply w-12 h-12 bg-white/20 rounded-lg flex items-center justify-center;
}

.stat-content {
  @apply flex-1;
}

.stat-value {
  @apply text-2xl font-bold;
}

.stat-label {
  @apply text-sm opacity-90;
}

/* 图谱区域 */
.graph-section {
  @apply bg-white rounded-xl shadow-sm mb-6;
}

.section-header {
  @apply flex items-center justify-between p-4 border-b border-gray-100;
}

.section-title {
  @apply text-lg font-semibold text-gray-900 flex items-center space-x-2;
}

.view-controls {
  @apply flex space-x-2;
}

.view-btn {
  @apply px-3 py-1.5 text-sm text-gray-600 rounded-lg transition-colors;
}

.view-btn.active {
  @apply bg-purple-50 text-purple-600 font-medium;
}

/* 新增：图谱模式选择器 */
.graph-mode-selector {
  @apply px-4 pb-3 border-b border-gray-100;
}

.mode-tabs {
  @apply flex space-x-2 bg-gray-50 p-1 rounded-lg;
}

.mode-btn {
  @apply flex items-center space-x-2 px-4 py-2 rounded-md transition-all;
  @apply text-gray-600 hover:text-gray-900;
}

.mode-btn.active {
  @apply bg-white text-purple-600 shadow-sm font-medium;
}

/* 图谱画布 */
.graph-wrapper {
  @apply relative p-4;
}

.graph-canvas {
  @apply h-[400px] lg:h-[500px] bg-gray-50 rounded-lg;
}

.graph-canvas[data-mode="3d"] {
  @apply cursor-grab;
}

.graph-canvas[data-mode="3d"]:active {
  @apply cursor-grabbing;
}

.graph-legend {
  @apply flex flex-wrap gap-3 mt-4 p-3 bg-gray-50 rounded-lg;
}

.legend-item {
  @apply flex items-center space-x-2;
}

.legend-dot {
  @apply w-3 h-3 rounded-full;
}

.legend-label {
  @apply text-sm text-gray-600;
}

/* 新增：图表提示 */
.graph-tips {
  @apply flex items-center space-x-2 mt-3 p-3 bg-blue-50 text-blue-700 rounded-lg text-sm;
}

/* 新增：加载状态 */
.loading-overlay {
  @apply absolute inset-0 flex flex-col items-center justify-center bg-white/80 z-10 rounded-lg;
}

.loading-spinner {
  @apply w-10 h-10 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mb-2;
}

/* 新增：详情弹窗样式 */
.item-detail-dialog .detail-content {
  @apply space-y-4;
}

.detail-section {
  @apply border-l-4 border-purple-500 pl-4;
}

.section-title {
  @apply flex items-center space-x-2 text-base font-semibold text-gray-800 mb-2;
}

.info-grid {
  @apply grid grid-cols-3 gap-3;
}

.info-item {
  @apply text-sm;
}

.info-item label {
  @apply text-gray-500 mr-1;
}

.section-content {
  @apply text-sm text-gray-700 leading-relaxed;
}

.btn-primary {
  @apply flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-lg;
  @apply hover:bg-purple-700 transition-colors;
}

.btn-cancel {
  @apply px-4 py-2 border border-gray-300 text-gray-700 rounded-lg;
  @apply hover:bg-gray-50 transition-colors;
}

/* 层级视图 */
.hierarchy-view {
  @apply p-4 space-y-3;
}

.age-group {
  @apply border border-gray-200 rounded-lg overflow-hidden;
}

.group-header {
  @apply flex items-center p-3 bg-gray-50 cursor-pointer hover:bg-gray-100 transition-colors;
}

.chevron {
  @apply w-5 h-5 text-gray-400 transition-transform;
}

.chevron.expanded {
  @apply rotate-90;
}

.group-title {
  @apply flex-1 ml-2 font-medium text-gray-900;
}

.group-badge {
  @apply px-2 py-1 bg-purple-100 text-purple-600 text-xs rounded-full;
}

.group-content {
  @apply p-4 space-y-3;
}

.domain-card {
  @apply p-3 bg-gray-50 rounded-lg;
}

.domain-name {
  @apply font-medium text-gray-900 mb-2;
}

.indicators {
  @apply space-y-2;
}

.indicator {
  @apply flex items-center space-x-2 text-sm text-gray-600;
}

/* 搜索视图 */
.search-view {
  @apply p-4;
}

.search-box {
  @apply relative mb-4;
}

.search-icon {
  @apply absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400;
}

.search-input {
  @apply w-full pl-10 pr-4 py-3 bg-gray-50 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500;
}

.search-results {
  @apply space-y-3;
}

.result-card {
  @apply p-4 border border-gray-200 rounded-lg transition-all cursor-pointer;
}

.result-card:hover {
  @apply shadow-md border-purple-200;
}

.result-card.expanded {
  @apply shadow-lg border-purple-300 bg-purple-50/30;
}

.result-header {
  @apply flex items-center space-x-2 mb-2 relative;
}

.expand-icon {
  @apply w-5 h-5 text-gray-400 absolute right-0 transition-transform;
}

.result-type {
  @apply px-2 py-1 bg-purple-100 text-purple-600 text-xs rounded;
}

.result-age {
  @apply text-xs text-gray-500;
}

.result-title {
  @apply font-medium text-gray-900 mb-1;
}

.result-desc {
  @apply text-sm text-gray-600 mb-2;
}

.result-domain {
  @apply text-sm text-gray-500;
}

.result-tags {
  @apply flex flex-wrap gap-2;
}

.result-details {
  @apply mt-4 pt-4 border-t border-gray-200 space-y-3;
}

.detail-label {
  @apply flex items-center space-x-2 text-sm font-semibold text-gray-700 mb-2;
}

.detail-content {
  @apply text-sm text-gray-600 leading-relaxed pl-6;
}

.tag {
  @apply px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded;
}

.no-results {
  @apply text-center py-12;
}

/* AI分析 */
.ai-insights {
  @apply bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-4 mb-6;
}

.insight-header {
  @apply flex items-center justify-between mb-3;
}

.refresh-btn {
  @apply p-2 text-gray-600 hover:bg-white/50 rounded-lg transition-colors;
}

.insight-content {
  @apply space-y-3;
}

.insight-item {
  @apply flex space-x-3 p-3 bg-white/80 rounded-lg;
}

.insight-icon {
  @apply w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0;
}

.insight-text {
  @apply flex-1;
}

/* 快速操作 */
.quick-actions {
  @apply flex flex-wrap gap-3;
}

.action-btn {
  @apply flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-colors;
}

.action-btn.primary {
  @apply bg-purple-600 text-white hover:bg-purple-700;
}

.action-btn.secondary {
  @apply bg-white border border-gray-200 text-gray-700 hover:bg-gray-50;
}

/* 动画 */
.collapse-enter-active,
.collapse-leave-active {
  @apply transition-all duration-300 ease-in-out;
}

.collapse-enter-from,
.collapse-leave-to {
  @apply max-h-0 opacity-0 overflow-hidden;
}

.collapse-enter-to,
.collapse-leave-from {
  @apply max-h-[500px] opacity-100;
}

/* 展开动画 */
.expand-enter-active {
  @apply transition-all duration-300 ease-out;
}

.expand-leave-active {
  @apply transition-all duration-200 ease-in;
}

.expand-enter-from {
  @apply opacity-0 transform translate-y-2;
}

.expand-leave-to {
  @apply opacity-0 transform translate-y-2;
}

/* 移动端适配 */
@media (max-width: 640px) {
  .stat-card {
    @apply p-3;
  }

  .stat-value {
    @apply text-xl;
  }

  .graph-canvas {
    @apply h-[300px];
  }

  .view-controls {
    @apply w-full justify-around mt-3;
  }

  .section-header {
    @apply flex-col items-start;
  }
}
</style>