# 知识图谱可视化增强 - 详细执行文档

## 📋 项目概述

### 1.1 目标
在现有的知识图谱组件（`KnowledgeGraphView.vue`）中，增加**旭日图（Sunburst）**和**3D网络图（3D Network）**两种可视化展示方式，作为"图谱视图"的子模式，实现对261个评估项目的多维度展示。

### 1.2 核心价值
- **同一份数据，三种视角** - 力导向图、旭日图、3D网络图
- **交互式探索** - 点击最小评估项目可查看详情
- **性能优化** - 渐进式加载，按需渲染

### 1.3 技术栈
- **前端**：Vue 3 + TypeScript + ECharts 5 + ECharts-GL
- **后端**：FastAPI + Python 3.11
- **数据**：JSON文件（261个评估项目 + 298个实体 + 819个关系）

---

## 🏗️ 技术架构

### 2.1 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                    前端 Vue 组件                         │
├─────────────────────────────────────────────────────────┤
│  KnowledgeGraphView.vue                                  │
│  ├── 视图控制器 (currentView: graph/hierarchy/search)   │
│  └── 图谱模式 (graphMode: force/sunburst/3d)           │
│      ├── ForceGraph (现有)                              │
│      ├── SunburstChart (新增)                           │
│      └── Network3D (新增)                               │
├─────────────────────────────────────────────────────────┤
│                    API 接口层                            │
├─────────────────────────────────────────────────────────┤
│  /api/knowledge-graph/                                   │
│  ├── /structure (现有)                                   │
│  ├── /hierarchy (新增) - 层级数据                        │
│  └── /network-3d (新增) - 3D网络数据                     │
├─────────────────────────────────────────────────────────┤
│                    数据层                                │
├─────────────────────────────────────────────────────────┤
│  /backend/data/knowledge_graph/                          │
│  ├── assessment_items.json (261项)                       │
│  ├── entities.json (298个实体)                           │
│  └── relations.json (819个关系)                          │
└─────────────────────────────────────────────────────────┘
```

### 2.2 数据流设计

```mermaid
flowchart LR
    A[JSON数据文件] --> B[后端API处理]
    B --> C{数据转换}
    C -->|层级化| D[旭日图数据]
    C -->|3D坐标| E[3D网络数据]
    C -->|节点边| F[力导向数据]

    D --> G[前端渲染]
    E --> G
    F --> G

    G --> H[用户交互]
    H --> I[查看详情]
```

---

## 📝 详细实现步骤

### 第1步：后端API优化

#### 1.1 新增层级数据接口

**文件**：`/workspace/backend/app/api/knowledge_graph.py`

```python
@router.get("/hierarchy", summary="获取层级结构数据")
async def get_hierarchy_data():
    """
    返回旭日图所需的层级数据
    """
    try:
        # 加载原始数据
        with open('data/knowledge_graph/assessment_items.json', 'r', encoding='utf-8') as f:
            items_data = json.load(f)

        # 构建层级结构
        hierarchy = {
            "name": "智慧幼教AI评估系统",
            "value": 261,
            "children": []
        }

        # 按领域分组
        domains = {
            "大运动": [],
            "精细动作": [],
            "适应能力": [],
            "语言": [],
            "社会行为": []
        }

        # 整理数据
        for item in items_data['assessment_items']:
            domain = item['domain']
            age_month = item['age_month']

            # 按月龄段分组
            age_group = f"{(age_month-1)//12}岁" if age_month > 12 else f"{age_month}月"

            # 添加到对应领域
            if domain in domains:
                domains[domain].append({
                    "age_group": age_group,
                    "item": item
                })

        # 构建层级数据
        for domain_name, items in domains.items():
            # 按年龄分组
            age_groups = {}
            for item_data in items:
                age = item_data['age_group']
                if age not in age_groups:
                    age_groups[age] = []
                age_groups[age].append(item_data['item'])

            # 构建领域节点
            domain_node = {
                "name": domain_name,
                "value": len(items),
                "children": []
            }

            # 添加年龄节点
            for age, age_items in age_groups.items():
                age_node = {
                    "name": age,
                    "value": len(age_items),
                    "children": [
                        {
                            "name": item['description'][:20],
                            "value": 1,
                            "itemId": item['item_id'],
                            "itemData": item
                        } for item in age_items[:10]  # 限制每个年龄段显示10个
                    ]
                }
                domain_node['children'].append(age_node)

            hierarchy['children'].append(domain_node)

        return {
            "code": 200,
            "data": hierarchy,
            "message": "获取层级数据成功"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

#### 1.2 新增3D网络数据接口

```python
@router.get("/network-3d", summary="获取3D网络数据")
async def get_3d_network_data(
    limit: int = Query(150, description="限制节点数量")
):
    """
    返回3D网络图所需的数据
    """
    import random
    import math

    try:
        # 加载数据
        with open('data/knowledge_graph/entities.json', 'r', encoding='utf-8') as f:
            entities_data = json.load(f)

        with open('data/knowledge_graph/relations.json', 'r', encoding='utf-8') as f:
            relations_data = json.load(f)

        nodes = []
        links = []

        # 生成节点（带3D坐标）
        for i, entity in enumerate(entities_data['entities'][:limit]):
            # 根据类型分配空间位置
            if entity['type'] == 'Domain':
                # 领域节点在中心
                r = random.uniform(0, 2)
                theta = random.uniform(0, 2 * math.pi)
                phi = random.uniform(0, math.pi)
            elif entity['type'] == 'AgeGroup':
                # 年龄组在中间层
                r = random.uniform(3, 5)
                theta = random.uniform(0, 2 * math.pi)
                phi = random.uniform(0, math.pi)
            else:
                # 评估项在外层
                r = random.uniform(6, 8)
                theta = random.uniform(0, 2 * math.pi)
                phi = random.uniform(0, math.pi)

            # 球坐标转笛卡尔坐标
            x = r * math.sin(phi) * math.cos(theta)
            y = r * math.sin(phi) * math.sin(theta)
            z = r * math.cos(phi)

            nodes.append({
                "id": entity['id'],
                "name": entity['name'],
                "type": entity['type'],
                "position": [x, y, z],
                "value": random.randint(10, 50),
                "symbolSize": 20 if entity['type'] == 'Domain' else 10
            })

        # 生成边（限制数量）
        for relation in relations_data['relations'][:limit*2]:
            links.append({
                "source": relation['source'],
                "target": relation['target'],
                "value": relation.get('weight', 1)
            })

        return {
            "code": 200,
            "data": {
                "nodes": nodes,
                "links": links
            },
            "message": "获取3D网络数据成功"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 第2步：前端依赖安装

```bash
cd /workspace/frontend
npm install echarts-gl@^2.0.9 --save
```

### 第3步：前端API扩展

**文件**：`/workspace/frontend/src/api/knowledge-graph.js`

```javascript
// 新增API方法
export const knowledgeGraphAPI = {
  // ... 现有方法

  /**
   * 获取层级结构数据（旭日图）
   * @returns {Promise}
   */
  getHierarchy() {
    return request({
      url: '/api/knowledge-graph/hierarchy',
      method: 'get'
    })
  },

  /**
   * 获取3D网络数据
   * @param {Number} limit 节点数量限制
   * @returns {Promise}
   */
  getNetwork3D(limit = 150) {
    return request({
      url: '/api/knowledge-graph/network-3d',
      method: 'get',
      params: { limit }
    })
  }
}
```

### 第4步：Vue组件修改

#### 4.1 模板结构更新

**文件**：`/workspace/frontend/src/components/views/KnowledgeGraphView.vue`

```vue
<template>
  <!-- 在现有图谱视图部分添加 -->
  <div class="graph-section">
    <!-- ... 现有header ... -->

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

    <!-- 修改：根据模式渲染不同图表 -->
    <div class="graph-wrapper" v-if="currentView === 'graph'">
      <!-- 保留原有容器，根据模式切换内容 -->
      <div ref="graphContainer" class="graph-canvas"></div>

      <!-- 图例（根据模式显示不同内容） -->
      <div class="graph-legend" v-if="graphMode === 'force'">
        <!-- 现有图例 -->
      </div>

      <!-- 旭日图提示 -->
      <div class="graph-tips" v-if="graphMode === 'sunburst'">
        <Info class="w-4 h-4" />
        <span>点击扇形区域可钻取查看，点击中心返回上级</span>
      </div>

      <!-- 3D图控制提示 -->
      <div class="graph-tips" v-if="graphMode === '3d'">
        <Info class="w-4 h-4" />
        <span>鼠标拖动旋转，滚轮缩放，右键平移</span>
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
      <div class="detail-section">
        <h4 class="section-title">
          <Activity class="w-4 h-4" />
          操作方法
        </h4>
        <p class="section-content">{{ currentItem.operation_method }}</p>
      </div>

      <!-- 通过标准 -->
      <div class="detail-section">
        <h4 class="section-title">
          <CheckCircle class="w-4 h-4" />
          通过标准
        </h4>
        <p class="section-content">{{ currentItem.pass_criteria }}</p>
      </div>

      <!-- 政策依据 -->
      <div class="detail-section">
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
</template>
```

#### 4.2 脚本逻辑更新

```javascript
<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'  // 导入3D支持
import {
  // ... 现有图标
  Box, Sun, Network, Info, Play
} from 'lucide-vue-next'

// 新增：图谱模式
const graphMode = ref('force')  // force | sunburst | 3d
const graphModes = [
  { value: 'force', label: '力导向图', icon: Network },
  { value: 'sunburst', label: '旭日图', icon: Sun },
  { value: '3d', label: '3D网络', icon: Box }
]

// 新增：详情弹窗
const showItemDetail = ref(false)
const currentItem = ref(null)

// 新增：切换图谱模式
const switchGraphMode = async (mode) => {
  if (graphMode.value === mode) return

  graphMode.value = mode
  loading.value = true

  // 销毁旧图表
  if (graphChart) {
    graphChart.dispose()
    graphChart = null
  }

  // 等待DOM更新
  await nextTick()

  // 根据模式加载不同数据和渲染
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

  loading.value = false
}

// 新增：初始化旭日图
const initSunburst = async () => {
  if (!graphContainer.value) return

  try {
    // 获取层级数据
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
    // 获取3D网络数据
    const response = await knowledgeGraphAPI.getNetwork3D(150)
    const { nodes, links } = response.data

    graphChart = echarts.init(graphContainer.value)

    const option = {
      backgroundColor: 'transparent',
      title: {
        text: '知识图谱3D网络',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          if (params.dataType === 'node') {
            return `
              <div style="padding: 10px;">
                <strong>${params.data.name}</strong><br/>
                类型：${params.data.type}<br/>
                ${params.data.type === 'assessment_item' ? '点击查看详情' : ''}
              </div>
            `
          }
          return ''
        }
      },
      series: [{
        type: 'graph3D',
        layout: 'force3D',
        nodes: nodes,
        edges: links,

        // 节点样式
        symbol: 'sphere',
        symbolSize: (value, params) => {
          return params.data.symbolSize || 10
        },
        itemStyle: {
          color: (params) => {
            const colorMap = {
              'Domain': '#FF6B9D',
              'AgeGroup': '#4ECDC4',
              'assessment_item': '#FFD93D'
            }
            return colorMap[params.data.type] || '#95E77E'
          },
          opacity: 0.9
        },

        // 边样式
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.3)',
          width: 0.5,
          opacity: 0.5
        },

        // 力导向配置
        forceAtlas2: {
          steps: 5,
          stopThreshold: 20,
          jitterTolerance: 10,
          edgeWeight: [0.2, 1],
          gravity: 5,
          edgeWeightInfluence: 1,
          scalingRatio: 10
        },

        // 3D配置
        viewControl: {
          projection: 'perspective',
          autoRotate: false,
          autoRotateSpeed: 10,
          distance: 150,
          alpha: 30,
          beta: 30
        },

        // 标签
        label: {
          show: true,
          position: 'top',
          formatter: '{b}',
          fontSize: 10,
          color: '#333'
        },

        // 高亮
        emphasis: {
          scale: 1.5,
          label: {
            show: true,
            fontSize: 14
          },
          lineStyle: {
            width: 3,
            opacity: 1
          }
        }
      }]
    }

    graphChart.setOption(option)

    // 点击事件
    graphChart.on('click', (params) => {
      if (params.dataType === 'node' && params.data.type === 'assessment_item') {
        // 获取完整数据并显示
        loadItemDetail(params.data.id)
      }
    })

  } catch (error) {
    console.error('初始化3D网络失败:', error)
  }
}

// 新增：加载评估项详情
const loadItemDetail = async (itemId) => {
  // 从API获取完整数据或从缓存中读取
  try {
    const response = await knowledgeGraphAPI.getItemDetail(itemId)
    currentItem.value = response.data
    showItemDetail.value = true
  } catch (error) {
    console.error('加载详情失败:', error)
  }
}

// 新增：开始评估
const startAssessment = () => {
  if (currentItem.value) {
    // 跳转到评估页面
    router.push({
      path: '/assessment',
      query: {
        itemId: currentItem.value.item_id,
        domain: currentItem.value.domain
      }
    })
  }
}

// 修改：初始化逻辑
onMounted(() => {
  // ... 现有代码

  // 根据默认模式初始化
  if (currentView.value === 'graph') {
    setTimeout(() => {
      switchGraphMode(graphMode.value)
    }, 100)
  }
})

// 修改：监听视图切换
watch(currentView, (newView) => {
  if (newView === 'graph') {
    setTimeout(() => {
      switchGraphMode(graphMode.value)
    }, 100)
  }
})
</script>
```

#### 4.3 样式更新

```css
<style scoped>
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

/* 新增：图表提示 */
.graph-tips {
  @apply flex items-center space-x-2 mt-3 p-3 bg-blue-50 text-blue-700 rounded-lg text-sm;
}

/* 新增：详情弹窗 */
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

/* 3D图表特殊样式 */
.graph-canvas[data-mode="3d"] {
  @apply cursor-grab;
}

.graph-canvas[data-mode="3d"]:active {
  @apply cursor-grabbing;
}
</style>
```

---

## 🧪 测试方案

### 5.1 功能测试清单

| 测试项 | 测试内容 | 预期结果 |
|-------|---------|---------|
| 模式切换 | 点击切换按钮 | 平滑切换，无闪烁 |
| 旭日图交互 | 点击扇形区域 | 钻取/返回正常 |
| 3D旋转 | 拖拽旋转 | 流畅旋转，≥30fps |
| 节点点击 | 点击评估项 | 弹出详情窗口 |
| 数据加载 | 切换模式 | 显示加载状态 |
| 响应式 | 调整窗口 | 图表自适应 |

### 5.2 性能测试

```javascript
// 性能监控代码
const performanceMonitor = {
  start: Date.now(),

  log(action) {
    const duration = Date.now() - this.start
    console.log(`[Performance] ${action}: ${duration}ms`)
    this.start = Date.now()
  }
}

// 使用示例
performanceMonitor.log('Sunburst rendering')
```

### 5.3 兼容性测试

- **浏览器**：Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **分辨率**：1366x768 ~ 3840x2160
- **设备**：PC, iPad Pro, iPad

---

## 📦 部署说明

### 6.1 构建命令

```bash
# 前端构建
cd /workspace/frontend
npm run build

# 后端启动
cd /workspace/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6.2 环境变量

```env
# .env.production
VITE_API_BASE_URL=https://api.example.com
VITE_ENABLE_3D=true
VITE_MAX_NODES=200
```

### 6.3 Nginx配置

```nginx
location /api/knowledge-graph/ {
    proxy_pass http://localhost:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    proxy_cache_bypass $http_upgrade;
}
```

---

## 🔧 优化建议

### 7.1 性能优化
- **数据缓存**：使用 localStorage 缓存层级数据
- **懒加载**：3D模式按需加载 echarts-gl
- **节点限制**：3D模式最多显示200个节点

### 7.2 用户体验
- **加载动画**：切换模式时显示骨架屏
- **快捷键**：支持键盘操作（R重置，F全屏）
- **导出功能**：支持导出为图片

### 7.3 扩展功能
- **搜索高亮**：在图中高亮搜索结果
- **路径分析**：显示两个节点间的最短路径
- **时间轴**：展示月龄发展时间线

---

## 📅 时间规划

| 阶段 | 任务 | 时间 | 负责人 |
|-----|-----|-----|-------|
| 第1周 | 后端API开发 | 2天 | 后端 |
| 第1周 | 前端基础集成 | 3天 | 前端 |
| 第2周 | 旭日图开发 | 2天 | 前端 |
| 第2周 | 3D网络开发 | 2天 | 前端 |
| 第2周 | 交互功能 | 1天 | 前端 |
| 第3周 | 测试优化 | 3天 | QA |
| 第3周 | 文档完善 | 2天 | 全体 |

---

## 📚 参考资源

### 技术文档
- [ECharts官方文档](https://echarts.apache.org/zh/index.html)
- [ECharts-GL文档](https://echarts.apache.org/zh/option-gl.html)
- [Vue 3文档](https://v3.cn.vuejs.org/)
- [FastAPI文档](https://fastapi.tiangolo.com/)

### 示例代码
- [ECharts旭日图示例](https://echarts.apache.org/examples/zh/editor.html?c=sunburst-drink)
- [ECharts 3D力导向图示例](https://echarts.apache.org/examples/zh/editor.html?c=graph3D-les-miserables&gl=1)

### 设计参考
- [D3.js Sunburst](https://observablehq.com/@d3/sunburst)
- [Three.js 3D Graph](https://github.com/vasturiano/3d-force-graph)

---

## ✅ 验收标准

1. **功能完整性**
   - ✅ 三种图谱模式可正常切换
   - ✅ 旭日图支持钻取交互
   - ✅ 3D网络支持旋转缩放
   - ✅ 点击节点可查看详情
   - ✅ 详情页可跳转评估

2. **性能指标**
   - ✅ 模式切换 < 2秒
   - ✅ 3D渲染 ≥ 30fps
   - ✅ 内存占用 < 200MB

3. **用户体验**
   - ✅ 界面美观统一
   - ✅ 交互流畅自然
   - ✅ 提示信息完善

---

## 🤝 团队协作

### 沟通机制
- 每日站会：同步进度
- 代码评审：保证质量
- 文档维护：持续更新

### 问题反馈
- Issue跟踪：GitHub Issues
- 即时沟通：Slack/钉钉
- 会议讨论：腾讯会议

---

**文档版本**：v1.0.0
**最后更新**：2024-11-14
**编写人**：AI助手
**状态**：待实施