# 批量导入和班级管理功能修复总结

## 修复的问题

### 1. JSON序列化错误
**问题**: "Out of range float values are not JSON compliant" - Excel文件中的NaN或Infinity值无法被JSON序列化

**解决方案**:
- 在读取DataFrame后立即使用 `df.fillna("")` 清理NaN值
- 添加自定义NpEncoder处理numpy特殊类型
- 在所有字符串处理中检查 "nan" 字符串

### 2. CORS错误
**问题**: 500错误时CORS头没有正确返回

**解决方案**:
- 添加自定义异常处理器确保CORS头总是存在
- 在CORSMiddleware配置中添加 `expose_headers=["*"]`

### 3. 数据库模型关系错误
**问题**: Child模型使用class_name字段而不是class_id外键

**解决方案**:
- 修改所有查询使用 `Child.class_id` 而不是 `Child.class_name`
- 在批量导入时正确设置class_id
- 在获取学生列表时通过class_id查找班级名称

### 4. 班级学生数量显示
**问题**: 班级管理界面没有显示实际的学生数量

**解决方案**:
- 在获取班级列表时，动态统计每个班级的学生数量
- 使用 `select(Child).where(Child.class_id == cls.id)` 查询
- 添加未分配班级的学生统计

### 5. 未分配班级学生迁移
**问题**: 没有分配班级的学生无法被迁移到新班级

**解决方案**:
- 处理 `class_id == None` 的情况
- 在迁移API中支持从"未分配班级"迁移
- 在前端显示"未分配班级"选项

## 测试用例

### 1. 创建测试Excel文件
```python
# 包含多个sheet的Excel文件
# Sheet1: 大班一班
# Sheet2: 大班二班
```

### 2. 测试批量导入流程
1. 上传Excel文件
2. AI解析（如果失败则使用fallback_parse）
3. 预览和确认
4. 批量导入到数据库

### 3. 测试班级管理功能
1. 查看班级列表（显示正确的学生数量）
2. 创建新班级
3. 删除班级（检查是否有学生）
4. 班级迁移（包括未分配班级的学生）

## 代码修改位置

### 后端文件
- `/workspace/backend/app/api/batch_import.py`
  - 修复NaN处理
  - 修复class_id使用
  - 改进错误处理

- `/workspace/backend/app/main.py`
  - 添加自定义异常处理器
  - 改进CORS配置

### 前端文件
- `/workspace/frontend/src/components/BatchImportModal.vue`
  - 实现3步骤导入流程
  - 支持多sheet选择

- `/workspace/frontend/src/components/ClassManagementModal.vue`
  - 修复import语句
  - 实现班级管理功能

## 使用说明

### 批量导入
1. 点击"批量导入"按钮
2. 上传Excel或CSV文件
3. 如果有多个sheet，选择要导入的sheet
4. 确认解析结果
5. 点击"确认导入"

### 班级管理
1. 点击"班级管理"按钮
2. 在"班级列表"标签查看所有班级
3. 在"新增班级"标签创建新班级
4. 在"班级迁移"标签进行学生迁移
5. 支持从"未分配班级"迁移学生

## 注意事项

1. Excel文件大小限制：10MB
2. 支持的文件格式：.xlsx, .xls, .csv
3. AI解析需要DeepSeek API（已配置5个API keys轮询）
4. 如果AI解析失败，会自动使用本地解析方法
5. 班级名称必须唯一
6. 删除有学生的班级需要force参数