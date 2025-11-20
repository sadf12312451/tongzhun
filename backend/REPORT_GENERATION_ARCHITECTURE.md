# 后端报告文件生成架构

## 文件生成流程图

```
用户请求
   ↓
【1】API层 (/api/reports.py)
   ├── POST /api/reports - 创建报告
   └── POST /api/reports/{id}/export - 导出报告
       ↓
【2】服务层 (/services/)
   ├── enhanced_report_service.py - 主要生成逻辑
   └── report_service.py - 基础报告服务
       ↓
【3】生成方法
   ├── 文件生成 (_generate_file)
   └── 内容渲染 (render_content)
       ↓
【4】输出
   ├── 文件存储 (/workspace/backend/reports/)
   └── API响应 (Base64/文本)
```

## 核心文件职责

### 1. `/workspace/backend/app/api/reports.py` (API入口)

**主要功能**：处理HTTP请求，协调报告生成和导出

**关键函数**：
- `create_report()` - 创建新报告（行 40-103）
  - 接收报告参数
  - 调用服务层生成报告
  - 使用线程池异步生成

- `export_report()` - 导出现有报告（行 615-837）
  - 支持5种格式：HTML, PDF, Word, Markdown, JSON
  - PDF/Word返回base64编码
  - 文本格式直接返回字符串

**导出处理逻辑**：
```python
# 行 693-744: PDF生成
if format == ReportFormat.pdf:
    # 使用pdf_html模板生成HTML
    # 通过weasyprint转换为PDF
    # 返回base64编码

# 行 746-833: Word生成
elif format == ReportFormat.docx:
    # 使用python-docx创建文档
    # 添加标题、表格等内容
    # 返回base64编码

# 行 819-831: 文本格式
else:
    # 调用render_content渲染
    # 直接返回文本内容
```

### 2. `/workspace/backend/app/services/enhanced_report_service.py` (核心生成服务)

**主要功能**：报告内容生成、格式渲染、文件创建

**关键类**：`EnhancedReportService`

**重要方法**：

#### `generate_intelligent_report()` (行 36-201)
- 完整的报告生成流程
- 整合AI分析、政策检索、观察记录
- 保存到数据库

#### `render_content()` (行 526-547)
- 内容渲染调度器
- 支持格式：html, pdf_html, markdown, json
```python
if format == "html":
    return await self._render_html(content)
elif format == "pdf_html":
    return await self._render_pdf_html(content)  # PDF专用
elif format == "markdown":
    return await self._render_markdown(content)
elif format == "json":
    return json.dumps(content, ensure_ascii=False, indent=2)
```

#### 模板渲染方法：
- `_render_html()` (行 560-820) - 精美HTML模板（带渐变背景）
- `_render_pdf_html()` (行 822-1102) - PDF专用模板（白色背景）
- `_render_markdown()` (行 1104-1160) - Markdown格式
- `_generate_enhanced_html()` (行 1162-1644) - 增强版HTML（带图表）

#### `_generate_file()` (行 549-559)
- 文件生成调度器
- 根据格式调用不同生成方法

#### `_generate_pdf()` (行 1656-1673)
- PDF文件生成（使用weasyprint）
- 先生成HTML，再转换为PDF

### 3. `/workspace/backend/app/services/report_service.py` (基础服务)

**主要功能**：基础报告生成功能

**关键方法**：
- `generate_report()` - 基础报告生成
- `_generate_html()` - 简单HTML模板
- `_generate_pdf()` - PDF生成（行 205-218）
- `_generate_docx()` - Word生成（行 220-274）
- `_generate_markdown()` - Markdown生成（行 276-319）

### 4. `/workspace/backend/app/services/llm_service.py` (AI服务)

**主要功能**：提供AI分析能力
- 调用LLM生成智能分析
- 生成个性化建议

### 5. `/workspace/backend/app/services/rag_service.py` (RAG服务)

**主要功能**：政策检索服务
- 检索相关政策文档
- 为报告提供政策依据

## 文件存储位置

**报告文件目录**：`/workspace/backend/reports/`
- 文件命名：`intelligent_report_{assessment_id}_{timestamp}.{format}`
- 支持格式：html, pdf, markdown, json, docx

## 依赖库

- **weasyprint** - HTML转PDF（已安装 v66.0）
- **python-docx** - 生成Word文档（已安装 v1.2.0）
- **jinja2** - HTML模板渲染
- **json** - JSON格式化

## 生成流程示例

### 创建新报告流程：
1. API接收请求 (`reports.py:create_report`)
2. 创建数据库记录（状态：generating）
3. 提交到线程池异步生成
4. 线程中调用 `enhanced_report_service.generate_intelligent_report`
5. 收集数据（儿童信息、评估、观察记录）
6. AI分析（如果启用）
7. 生成内容字典
8. 渲染为指定格式
9. 保存文件（可选）
10. 更新数据库状态（completed）

### 导出报告流程：
1. API接收导出请求 (`reports.py:export_report`)
2. 从数据库读取报告内容
3. 根据格式处理：
   - JSON: 格式化输出
   - PDF: 生成pdf_html → weasyprint转换 → base64编码
   - Word: python-docx生成 → base64编码
   - HTML/Markdown: 直接渲染
4. 返回内容（文本或base64）

## 关键设计决策

1. **异步生成**：使用ThreadPoolExecutor避免阻塞
2. **格式分离**：PDF使用专门模板（白色背景，打印优化）
3. **降级策略**：PDF失败→HTML，Word失败→Markdown
4. **缓存机制**：优先读取已生成文件，避免重复生成
5. **二进制传输**：PDF/Word使用base64编码传输

## 配置参数

```python
# settings.py
REPORT_DIR = "reports"  # 报告存储目录
MAX_WORKERS = 3  # 线程池大小
```

## 扩展点

1. 添加新格式：在`render_content()`添加分支
2. 自定义模板：修改`_render_*`方法中的模板
3. 批量生成：扩展线程池处理
4. 缓存优化：添加Redis缓存层