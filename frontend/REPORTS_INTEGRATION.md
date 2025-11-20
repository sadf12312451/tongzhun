# 报告模块前后端对接说明

## ✅ 已完成的工作

### 1. API 调用模块 (`src/api/reports.js`)

封装了所有报告相关的API调用：

- `getReports()` - 获取报告列表
- `getReportDetail()` - 获取报告详情
- `createReport()` - 生成报告
- `exportReport()` - 导出报告
- `shareReport()` - 分享报告
- `deleteReport()` - 删除报告
- `getStatistics()` - 获取统计数据

**特性：**
- ✅ 自动添加 Token 认证
- ✅ 统一错误处理
- ✅ 60秒超时（适配LLM生成）
- ✅ 环境变量支持

---

### 2. 数据适配器 (`src/utils/reportAdapter.js`)

转换后端数据格式为前端UI所需格式：

**核心函数：**
- `adaptReportFromBackend()` - 转换单个报告
- `adaptReportsFromBackend()` - 转换报告列表
- `downloadFile()` - 下载文件辅助函数
- `formatDateTime()` - 日期格式化

**数据转换示例：**
```javascript
// 后端返回（5分制）
{
  content: {
    assessment_scores: {
      health: 4.5,
      language: 4.2
    }
  }
}

// 前端格式（100分制）
{
  domains: [
    { name: '健康', score: 90 },
    { name: '语言', score: 84 }
  ]
}
```

---

### 3. ReportsView.vue 集成

**功能实现：**
- ✅ 自动加载报告列表
- ✅ 生成AI报告（含观察记录）
- ✅ 查看报告详情
- ✅ 下载报告（HTML格式）
- ✅ 分享报告（72小时链接）
- ✅ 批量导出
- ✅ 动态标签页统计

---

## 🚀 使用方法

### 环境配置

创建 `.env` 文件（如果还没有）：

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

### 快速开始

#### 1. 启动后端
```bash
cd /workspace/backend
python -m uvicorn app.main:app --reload --port 8000
```

#### 2. 启动前端
```bash
cd /workspace/frontend
npm run dev
```

#### 3. 访问报告页面
打开浏览器访问 `http://localhost:5173/reports`

---

## 📋 API 使用示例

### 生成报告

```javascript
import { reportsAPI } from '@/api/reports'

// 生成综合评估报告
const report = await reportsAPI.createReport(
  {
    assessment_id: 1,
    report_type: 'comprehensive',  // comprehensive/development/comparison/intervention
    format: 'html'                 // html/pdf/markdown/json
  },
  {
    use_llm: true,                 // 是否使用LLM分析
    observation_period: '1month'   // 观察记录范围：1week/1month/3months
  }
)
```

### 获取报告列表

```javascript
// 获取所有报告
const reports = await reportsAPI.getReports()

// 筛选报告
const reports = await reportsAPI.getReports({
  assessment_id: 1,              // 按评估ID筛选
  report_type: 'comprehensive',  // 按类型筛选
  start_date: '2025-01-01',     // 开始日期
  end_date: '2025-01-31',       // 结束日期
  skip: 0,
  limit: 20
})
```

### 导出报告

```javascript
// 导出HTML
const result = await reportsAPI.exportReport(reportId, 'html')

// 下载文件
import { downloadFile, getMimeType } from '@/utils/reportAdapter'

const mimeType = getMimeType(result.format)
downloadFile(result.content, result.filename, mimeType)
```

### 分享报告

```javascript
// 生成分享链接（72小时有效期）
const result = await reportsAPI.shareReport(reportId, 72)

// 返回格式：
// {
//   share_code: "xxx-yyy",
//   share_url: "/api/reports/shared/xxx-yyy",
//   expires_at: "2025-01-13T10:30:00",
//   expires_in_hours: 72
// }

// 复制到剪贴板
const shareUrl = `${window.location.origin}${result.share_url}`
await navigator.clipboard.writeText(shareUrl)
```

---

## 🎯 完整流程示例

### 报告生成完整流程

```javascript
// 1. 选择幼儿和评估
const assessmentId = 1

// 2. 生成报告（包含观察记录和历史评估）
const report = await reportsAPI.createReport(
  {
    assessment_id: assessmentId,
    report_type: 'comprehensive',
    format: 'html'
  },
  {
    use_llm: true,
    observation_period: '1month'  // 包含最近1个月的观察记录
  }
)

// 3. 查看报告详情
const detail = await reportsAPI.getReportDetail(report.id)
console.log('报告内容:', detail.content)

// 4. 导出报告
const exported = await reportsAPI.exportReport(report.id, 'html')
downloadFile(exported.content, exported.filename, 'text/html')

// 5. 分享报告
const shared = await reportsAPI.shareReport(report.id, 72)
console.log('分享链接:', shared.share_url)
```

---

## 📊 数据结构说明

### 报告对象结构

```javascript
{
  id: 1,                         // 报告ID
  childName: "张小明",           // 幼儿姓名
  type: "综合评估报告",          // 报告类型
  status: "completed",           // 状态：completed/draft/processing
  date: "01-10",                 // 生成日期
  evaluator: "AI系统",           // 评估者
  domains: [                     // 五大领域分数（100分制）
    { name: "健康", score: 90 },
    { name: "语言", score: 84 },
    { name: "社会", score: 76 },
    { name: "科学", score: 80 },
    { name: "艺术", score: 70 }
  ],
  aiInsights: "整体发展良好...", // AI洞察（简短）
  rawContent: {                  // 完整内容（用于详情查看）
    child_info: {...},
    assessment_scores: {...},
    ai_analysis: {...},
    observation_records: [...],  // ⭐ 观察记录
    historical_assessments: [...], // ⭐ 历史评估
    trend_analysis: {...},       // ⭐ 趋势分析
    policy_references: [...]
  }
}
```

### 报告内容详细结构

```javascript
{
  title: "张小明 - AI智能分析报告",
  report_date: "2025年01月10日",
  report_type: "AI智能分析报告",

  // 幼儿信息
  child_info: {
    name: "张小明",
    gender: "男",
    age: "4岁2个月",
    age_month: 50,
    class: "中班"
  },

  // 评估分数
  assessment_scores: {
    health: 4.5,
    language: 4.2,
    social: 3.8,
    science: 4.0,
    art: 3.5,
    average: 4.0
  },

  // ⭐ AI分析（基于观察记录）
  ai_analysis: {
    overall_evaluation: "整体发展良好，健康和语言领域表现突出...",
    development_stage: "正常发展",
    strengths: ["健康", "语言"],
    areas_for_improvement: ["社会"],
    detailed_analysis: {
      health: "大肌肉运动能力强...",
      language: "词汇量丰富...",
      social: "需要加强同伴交往..."
    },
    parent_guidance: "建议家长...",
    teacher_suggestions: "建议教师...",
    follow_up_plan: "后续关注..."
  },

  // ⭐ 观察记录（最近的真实观察）
  observation_records: [
    {
      date: "2025-01-05",
      domain: "语言",
      content: "在阅读区主动翻阅绘本，能够复述故事情节，词汇运用准确...",
      tags: ["主动学习", "语言表达"],
      record_type: "daily"
    }
  ],
  observation_summary: {
    total_count: 15,
    domains: {
      "健康": 3,
      "语言": 5,
      "社会": 2,
      "科学": 3,
      "艺术": 2
    }
  },

  // ⭐ 历史评估（发展趋势）
  historical_assessments: [
    {
      date: "2024-12-01",
      scores: {
        health: 4.3,
        language: 4.0,
        social: 3.5,
        science: 3.8,
        art: 3.3
      }
    }
  ],

  // ⭐ 趋势分析
  trend_analysis: {
    health: {
      current: 4.5,
      previous: 4.3,
      change: 0.2,
      direction: "上升"
    },
    language: {
      current: 4.2,
      previous: 4.0,
      change: 0.2,
      direction: "上升"
    }
  },

  // 政策参考
  policy_references: [...],

  // 数据来源说明
  data_source: {
    llm_model: "deepseek-chat",
    rag_enabled: true,
    policy_count: 5,
    observation_count: 15,    // ⭐ 观察记录数量
    historical_count: 3,      // ⭐ 历史评估数量
    generation_time: "2025-01-10T10:30:00"
  }
}
```

---

## ⚠️ 注意事项

### 1. 认证Token

确保在localStorage中有有效的token：

```javascript
// 登录后保存token
localStorage.setItem('token', 'your_jwt_token')

// API会自动从localStorage读取token并添加到请求头
```

### 2. 错误处理

所有API调用都应该用 try-catch 包裹：

```javascript
try {
  const result = await reportsAPI.createReport(...)
} catch (error) {
  console.error('错误:', error.message)
  // 显示错误提示给用户
  alert(error.message)
}
```

### 3. 生成报告前提

- 必须有有效的 `assessment_id`
- 评估记录必须存在且状态为 `completed`
- 建议先创建评估记录，再生成报告

### 4. 观察记录影响

- LLM分析质量**高度依赖**观察记录的数量和质量
- 建议至少有5-10条观察记录再生成报告
- 观察记录应该详细描述具体行为，不要太简单

---

## 🔧 常见问题

### Q: 如何测试报告功能？

**A:** 需要先创建测试数据：

```bash
# 1. 创建幼儿
POST /api/children

# 2. 创建评估
POST /api/assessments

# 3. （可选）创建观察记录
POST /api/observations

# 4. 生成报告
POST /api/reports
```

### Q: 报告生成需要多久？

**A:**
- 不使用LLM：1-2秒
- 使用LLM：5-30秒（取决于观察记录数量）
- 超时设置：60秒

### Q: 如何查看生成的HTML报告？

**A:** 两种方式：

1. 直接在浏览器中打开下载的HTML文件
2. 使用`viewReport()`查看详情（需要实现详情对话框）

### Q: 如何批量生成报告？

**A:** 遍历评估记录：

```javascript
for (const assessment of assessments) {
  await reportsAPI.createReport({
    assessment_id: assessment.id,
    report_type: 'comprehensive',
    format: 'html'
  })
  await new Promise(r => setTimeout(r, 1000)) // 避免请求过快
}
```

---

## 📞 需要帮助？

如果遇到问题，检查：

1. ✅ 后端是否正常启动（http://localhost:8000/docs）
2. ✅ Token是否有效
3. ✅ 浏览器控制台是否有错误
4. ✅ 网络请求是否成功（Network面板）

---

**集成完成！前后端已完全打通！** 🎉
