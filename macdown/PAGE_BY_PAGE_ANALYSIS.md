# 前端页面API和数据需求 - 逐页分析

## 1. 登录页面 (LoginView.vue)

### 需要的API
```
POST /api/auth/login
  请求: {username, password}
  响应: {access_token, refresh_token, user}
```

### 需要的数据表
- users (用户表)

### 功能需求
- [x] 用户登录
- [x] 记住密码（本地存储）
- [x] 自动跳转

---

## 2. 首页/工作台 (HomeView.vue)

### 需要的API
```
GET /api/dashboard/overview
  响应: {user_info, stats, today_tasks/growth_records, insights, attention_children}

GET /api/dashboard/quick-stats
  响应: {pending, completed, attention}
```

### 需要的数据表
- users (用户信息)
- tasks (待办任务)
- children (需关注幼儿)
- observation_records (成长记录)
- class_statistics (班级统计)

### 功能需求
- [x] 显示用户信息
- [x] 今日统计
- [x] 快捷操作按钮
- [ ] 待办任务列表
- [ ] 成长记录时间线
- [ ] 数据洞察卡片

---

## 3. 幼儿管理 (ChildrenView.vue)

### 需要的API
```
GET /api/children
  参数: {search, status, class_id, page, page_size}
  响应: {children[], total}

GET /api/children/{id}
  响应: {child详情}

POST /api/children
  请求: {name, gender, birth_date, class_id, ...}

PUT /api/children/{id}
  请求: {更新字段}

DELETE /api/children/{id}

POST /api/children/import
  请求: FormData(Excel/CSV文件)

GET /api/children/export
  响应: 文件下载

GET /api/children/{id}/assessments
  响应: {该幼儿的评估记录}

POST /api/children/{id}/quick-assess
  请求: {快速评估数据}
```

### 需要的数据表
- children (幼儿表)
- classes (班级表)
- parent_child_relations (家长关系)
- assessments (评估记录)

### 功能需求
- [x] 幼儿列表展示
- [x] 搜索和筛选
- [ ] 查看幼儿详情
- [ ] 添加新幼儿
- [ ] 编辑幼儿信息
- [ ] 删除幼儿
- [ ] 批量导入
- [ ] 导出数据
- [ ] 快速评估

---

## 4. 知识图谱 (KnowledgeGraphView.vue)

### 需要的API
```
GET /api/knowledge-graph
  响应: {entities[], relations[], statistics}

GET /api/knowledge-graph/search
  参数: {keyword, domain}
  响应: {results[]}

GET /api/knowledge-graph/entity/{id}
  响应: {entity详情, related_entities[]}

GET /api/knowledge-graph/recommendations
  参数: {age_months, domain}
  响应: {recommendations[]}
```

### 需要的数据表
- knowledge_entities (知识实体)
- knowledge_relations (知识关系)

### 功能需求
- [x] 图谱可视化展示
- [x] 统计数据展示
- [ ] 实体搜索
- [ ] 关系探索
- [ ] AI推荐

---

## 5. 评估报告 (ReportsView.vue)

### 需要的API
```
GET /api/reports
  参数: {type, child_id, date_from, date_to, page}
  响应: {reports[], total}

GET /api/reports/{id}
  响应: {report详情}

POST /api/reports/generate
  请求: {child_id, report_type, date_range}

POST /api/reports/ai-generate
  请求: {child_id, data_range}

GET /api/reports/{id}/download
  响应: PDF文件

POST /api/reports/batch-export
  请求: {report_ids[]}

DELETE /api/reports/{id}

PUT /api/reports/{id}/publish
  发布报告
```

### 需要的数据表
- reports (报告表)
- report_domains (报告领域)
- assessments (评估数据源)
- children (幼儿信息)

### 功能需求
- [x] 报告列表
- [x] 筛选标签
- [ ] 查看报告详情
- [ ] AI生成报告
- [ ] 下载PDF
- [ ] 批量导出
- [ ] 分享报告

---

## 6. 观察记录 (RecordsView.vue)

### 需要的API
```
GET /api/records
  参数: {child_id, type, date, page}
  响应: {records[], total}

POST /api/records
  请求: {child_id, type, content, images[], tags[]}

PUT /api/records/{id}
  请求: {更新内容}

DELETE /api/records/{id}

POST /api/records/{id}/like

POST /api/records/{id}/unlike

POST /api/records/{id}/comment
  请求: {comment_text}

GET /api/records/{id}/comments
  响应: {comments[]}

POST /api/records/{id}/share
  响应: {share_url}
```

### 需要的数据表
- observation_records (观察记录)
- record_media (记录媒体)
- record_interactions (互动记录)

### 功能需求
- [x] 时间线展示
- [x] 快速记录入口
- [ ] 创建记录
- [ ] 上传照片/视频
- [ ] 点赞功能
- [ ] 评论功能
- [ ] 分享功能

---

## 7. 拍照记录页 (PhotoRecordPage.vue)

### 需要的API
```
POST /api/upload/image
  请求: FormData(图片文件)
  响应: {url, filename}

POST /api/records/photo
  请求: {child_id, content, images[], type, ai_analysis}

POST /api/ai/analyze-photo
  请求: {image_url}
  响应: {analysis}

POST /api/ai/voice-to-text
  请求: FormData(音频文件)
  响应: {text}
```

### 需要的数据表
- observation_records (记录表)
- record_media (媒体表)
- uploaded_files (文件表)
- ai_analysis_results (AI分析结果)

### 功能需求
- [x] 选择学生
- [x] 文字记录
- [ ] 拍照/上传图片
- [ ] 语音输入
- [ ] AI分析
- [ ] 保存记录

---

## 8. 数据分析 (AnalysisView.vue)

### 需要的API
```
GET /api/analysis/overview
  参数: {class_id, child_id}
  响应: {statistics, charts_data}

GET /api/analysis/trends
  参数: {period, child_id, domains[]}
  响应: {trend_data[]}

GET /api/analysis/distribution
  参数: {class_id}
  响应: {distribution_data}

GET /api/analysis/comparison
  参数: {entity_ids[], type}
  响应: {comparison_data}

GET /api/analysis/ai-insights
  参数: {data_type, entity_id}
  响应: {insights[]}
```

### 需要的数据表
- class_statistics (班级统计)
- child_development_trends (发展趋势)
- assessment_domains (评估领域数据)
- ai_analysis_results (AI洞察)

### 功能需求
- [x] 统计卡片
- [x] 趋势图表
- [x] 雷达图
- [x] 领域对比
- [ ] 数据筛选
- [ ] 导出图表
- [ ] AI洞察

---

## 9. AI聊天 (AIChatView.vue)

### 需要的API
```
POST /api/ai/chat
  请求: {message, context}
  响应: {reply, resources[]}

GET /api/ai/chat/history
  参数: {session_id, limit}
  响应: {messages[]}

POST /api/ai/chat/feedback
  请求: {message_id, feedback_type}

GET /api/ai/chat/suggestions
  响应: {suggestions[]}

POST /api/upload/file
  请求: FormData(文件)
  响应: {url, analysis}
```

### 需要的数据表
- ai_conversations (对话记录)
- ai_analysis_results (分析结果)

### 功能需求
- [x] 对话界面
- [x] 快速问题
- [ ] 真实AI对话
- [ ] 历史记录
- [ ] 文件上传
- [ ] 反馈系统

---

## 10. 个人中心 (ProfileView.vue)

### 需要的API
```
GET /api/user/profile
  响应: {user详情}

PUT /api/user/profile
  请求: {name, email, phone, ...}

POST /api/user/change-password
  请求: {old_password, new_password}

POST /api/user/upload-avatar
  请求: FormData(图片)
  响应: {avatar_url}

GET /api/user/settings
  响应: {settings}

PUT /api/user/settings
  请求: {notification_settings, theme, ...}

GET /api/user/statistics
  响应: {work_days, assessments_count, ...}

POST /api/feedback
  请求: {content, type}
```

### 需要的数据表
- users (用户表)
- user_settings (用户设置)
- activity_logs (活动日志)

### 功能需求
- [x] 显示个人信息
- [x] 统计数据
- [x] 功能菜单
- [ ] 编辑个人信息
- [ ] 修改密码
- [ ] 上传头像
- [ ] 系统设置
- [ ] 消息通知设置
- [ ] 意见反馈

---

## 11. 通用/全局功能

### 需要的API
```
POST /api/auth/logout
  退出登录

POST /api/auth/refresh
  刷新token

GET /api/notifications
  获取通知列表

PUT /api/notifications/{id}/read
  标记已读

GET /api/system/config
  获取系统配置

GET /api/system/version
  获取版本信息
```

### 需要的数据表
- activity_logs (操作日志)
- system_configs (系统配置)

### 功能需求
- [x] 自动退出
- [ ] Token刷新
- [ ] 消息通知
- [ ] 全局搜索
- [ ] 错误处理
- [ ] 加载状态

---

## 汇总统计

### API端点统计
- 认证相关: 4个
- 仪表盘: 2个
- 幼儿管理: 9个
- 知识图谱: 4个
- 报告管理: 8个
- 观察记录: 9个
- 数据分析: 5个
- AI功能: 6个
- 个人中心: 8个
- 文件上传: 3个
- 系统通用: 6个
**总计: 64个API端点**

### 数据表统计
- 用户相关: 3张
- 幼儿相关: 5张
- 评估相关: 3张
- 报告相关: 2张
- 记录相关: 3张
- 知识图谱: 2张
- AI相关: 2张
- 系统相关: 3张
**总计: 23张数据表**

### 功能完成度
- UI完成: 100%
- API对接: 约10%
- 核心功能: 约30%