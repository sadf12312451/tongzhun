# 前端API需求文档

基于前端页面开发完成后的实际需求整理

## 一、认证相关 API

### 1.1 用户登录
- **端点**: `POST /api/auth/login`
- **请求**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **响应**:
  ```json
  {
    "access_token": "string",
    "refresh_token": "string",
    "user": {
      "id": "number",
      "username": "string",
      "full_name": "string",
      "role": "teacher|parent",
      "avatar": "string",
      "class_id": "number"  // 教师的班级ID
    }
  }
  ```

### 1.2 退出登录
- **端点**: `POST /api/auth/logout`
- **状态**: ✅ 已实现

### 1.3 获取当前用户信息
- **端点**: `GET /api/auth/me`
- **状态**: ✅ 已实现

## 二、仪表盘 API

### 2.1 首页概览
- **端点**: `GET /api/dashboard/overview`
- **状态**: ✅ 已实现
- **响应**:
  ```json
  {
    "user_info": {
      "name": "string",
      "avatar": "string",
      "description": "string"
    },
    "stats": {
      "pending": "number",
      "completed": "number",
      "attention": "number"
    },
    "today_tasks": [],  // 教师端
    "growth_records": [],  // 家长端
    "insights": [],
    "attention_children": []  // 需要关注的幼儿
  }
  ```

## 三、幼儿管理 API

### 3.1 获取幼儿列表
- **端点**: `GET /api/children`
- **状态**: ✅ 已实现
- **查询参数**:
  - `search`: 搜索关键词
  - `status`: 状态筛选
  - `class_id`: 班级ID
  - `page`: 页码
  - `page_size`: 每页数量

### 3.2 获取幼儿详情
- **端点**: `GET /api/children/{id}`
- **状态**: ❌ 待实现
- **响应**:
  ```json
  {
    "id": "number",
    "name": "string",
    "gender": "string",
    "age_months": "number",
    "class_name": "string",
    "parent_name": "string",
    "parent_phone": "string",
    "health_status": "string",
    "development_level": "object",
    "recent_assessments": []
  }
  ```

### 3.3 创建幼儿信息
- **端点**: `POST /api/children`
- **状态**: ❌ 待实现

### 3.4 更新幼儿信息
- **端点**: `PUT /api/children/{id}`
- **状态**: ❌ 待实现

### 3.5 批量导入幼儿
- **端点**: `POST /api/children/import`
- **状态**: ❌ 待实现
- **请求**: FormData with Excel/CSV file

### 3.6 导出幼儿数据
- **端点**: `GET /api/children/export`
- **状态**: ❌ 待实现
- **响应**: Excel/CSV file

## 四、评估相关 API

### 4.1 创建评估
- **端点**: `POST /api/assessments/create`
- **状态**: ❌ 待实现
- **请求**:
  ```json
  {
    "child_id": "number",
    "assessment_type": "string",
    "domains": {
      "health": "number",
      "language": "number",
      "social": "number",
      "science": "number",
      "art": "number"
    },
    "notes": "string"
  }
  ```

### 4.2 获取评估列表
- **端点**: `GET /api/assessments`
- **状态**: ❌ 待实现

### 4.3 获取评估详情
- **端点**: `GET /api/assessments/{id}`
- **状态**: ❌ 待实现

### 4.4 快速评估
- **端点**: `POST /api/assessments/quick`
- **状态**: ❌ 待实现

## 五、报告相关 API

### 5.1 获取报告列表
- **端点**: `GET /api/reports`
- **状态**: ❌ 待实现
- **查询参数**:
  - `type`: 报告类型（monthly|assessment|ai）
  - `child_id`: 幼儿ID（家长端）
  - `date_from`: 开始日期
  - `date_to`: 结束日期

### 5.2 获取报告详情
- **端点**: `GET /api/reports/{id}`
- **状态**: ❌ 待实现

### 5.3 生成AI报告
- **端点**: `POST /api/reports/ai-generate`
- **状态**: ❌ 待实现
- **请求**:
  ```json
  {
    "child_id": "number",
    "report_type": "string",
    "date_range": {
      "from": "date",
      "to": "date"
    }
  }
  ```

### 5.4 下载报告
- **端点**: `GET /api/reports/{id}/download`
- **状态**: ❌ 待实现
- **响应**: PDF file

### 5.5 批量导出报告
- **端点**: `POST /api/reports/batch-export`
- **状态**: ❌ 待实现

## 六、观察记录 API

### 6.1 创建记录
- **端点**: `POST /api/records/create`
- **状态**: ❌ 待实现
- **请求**:
  ```json
  {
    "child_id": "number",
    "record_type": "string",
    "content": "string",
    "images": ["string"],  // 图片URLs
    "ai_analysis": "object",
    "tags": ["string"]
  }
  ```

### 6.2 获取记录列表
- **端点**: `GET /api/records`
- **状态**: ❌ 待实现
- **查询参数**:
  - `child_id`: 幼儿ID
  - `type`: 记录类型
  - `date`: 日期筛选

### 6.3 点赞记录
- **端点**: `POST /api/records/{id}/like`
- **状态**: ❌ 待实现

### 6.4 评论记录
- **端点**: `POST /api/records/{id}/comment`
- **状态**: ❌ 待实现

### 6.5 分享记录
- **端点**: `POST /api/records/{id}/share`
- **状态**: ❌ 待实现

## 七、数据分析 API

### 7.1 班级统计数据
- **端点**: `GET /api/analysis/statistics`
- **状态**: ❌ 待实现
- **响应**:
  ```json
  {
    "total_children": "number",
    "avg_score": "number",
    "total_reports": "number",
    "assessment_rate": "number",
    "trend_data": [],
    "domain_comparison": []
  }
  ```

### 7.2 发展趋势
- **端点**: `GET /api/analysis/trends`
- **状态**: ❌ 待实现
- **查询参数**:
  - `child_id`: 幼儿ID（可选）
  - `period`: 时间周期（week|month|semester|year）

### 7.3 能力分布
- **端点**: `GET /api/analysis/distribution`
- **状态**: ❌ 待实现

## 八、AI功能 API

### 8.1 AI对话
- **端点**: `POST /api/ai/chat`
- **状态**: ❌ 待实现
- **请求**:
  ```json
  {
    "message": "string",
    "context": "object"  // 可选的上下文
  }
  ```

### 8.2 AI分析
- **端点**: `POST /api/ai/analyze`
- **状态**: ❌ 待实现
- **请求**:
  ```json
  {
    "type": "record|assessment",
    "data": "object"
  }
  ```

### 8.3 语音转文字
- **端点**: `POST /api/ai/voice-to-text`
- **状态**: ❌ 待实现
- **请求**: FormData with audio file

## 九、文件上传 API

### 9.1 上传图片
- **端点**: `POST /api/upload/image`
- **状态**: ❌ 待实现
- **请求**: FormData with image file
- **响应**:
  ```json
  {
    "url": "string",
    "filename": "string"
  }
  ```

### 9.2 上传文件
- **端点**: `POST /api/upload/file`
- **状态**: ❌ 待实现

## 十、知识图谱 API

### 10.1 获取知识图谱数据
- **端点**: `GET /api/knowledge-graph`
- **状态**: ❌ 待实现
- **响应**:
  ```json
  {
    "entities": [],
    "relations": [],
    "statistics": {
      "total_entities": "number",
      "total_relations": "number",
      "accuracy_rate": "number"
    }
  }
  ```

### 10.2 搜索知识点
- **端点**: `GET /api/knowledge-graph/search`
- **状态**: ❌ 待实现
- **查询参数**:
  - `keyword`: 搜索关键词
  - `domain`: 领域筛选

## 十一、个人中心 API

### 11.1 更新个人信息
- **端点**: `PUT /api/user/profile`
- **状态**: ❌ 待实现

### 11.2 修改密码
- **端点**: `POST /api/user/change-password`
- **状态**: ❌ 待实现

### 11.3 更新通知设置
- **端点**: `PUT /api/user/notification-settings`
- **状态**: ❌ 待实现

## API实现统计

- **总API数量**: 40个
- **已实现**: 4个 (10%)
- **待实现**: 36个 (90%)

## 优先级建议

### 高优先级（核心功能）
1. 幼儿管理完整CRUD
2. 评估创建和查看
3. 报告生成和查看
4. 观察记录创建和查看

### 中优先级（增强功能）
1. 数据分析统计
2. 文件上传下载
3. 批量操作

### 低优先级（高级功能）
1. AI对话和分析
2. 知识图谱
3. 语音功能