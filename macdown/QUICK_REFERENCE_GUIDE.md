# 智慧幼教AI评估系统 - 快速参考指南

## 一、快速导航

### 最常用的API端点

```
用户管理
POST   /api/auth/login                     - 登录
POST   /api/auth/register                  - 注册

幼儿管理  
POST   /api/children                       - 创建幼儿
GET    /api/children?skip=0&limit=20       - 获取幼儿列表
GET    /api/children/{id}                  - 获取幼儿详情
PUT    /api/children/{id}                  - 更新幼儿信息
POST   /api/children/{id}/assessments      - 幼儿的评估历史

评估管理
POST   /api/assessments                    - 创建评估
GET    /api/assessments                    - 获取评估列表
GET    /api/assessments/{id}               - 获取评估详情
POST   /api/assessments/{id}/analyze       - AI分析评估

报告生成 (核心功能)
POST   /api/reports                        - 生成报告 (支持LLM)
GET    /api/reports                        - 报告列表
GET    /api/reports/{id}/download          - 下载报告

观察记录
POST   /api/records                        - 创建观察记录 (支持上传)
GET    /api/records?child_id={id}          - 获取幼儿的观察记录

AI分析 (高价值功能)
POST   /api/ai/analyze-dimension           - 分析单个维度
POST   /api/ai/predict-development         - 发展趋势预测
POST   /api/ai/detect-anomalies            - 异常检测
POST   /api/ai/recommend-activities        - 推荐教育活动

知识图谱
GET    /api/knowledge-graph/entities       - 获取实体库
GET    /api/knowledge-graph/assessment-items - 获取评估项

政策检索
POST   /api/v1/search/policy               - 搜索相关政策
```

---

## 二、核心数据模型速查

### Child (幼儿)
```json
{
  "id": 1,
  "name": "张三",
  "gender": "male",
  "birth_date": "2021-01-15",
  "age_months": 36,
  "class_id": 1,
  "health_status": "healthy",
  "development_status": "normal",
  "created_at": "2024-01-01T10:00:00Z"
}
```

### Assessment (评估)
```json
{
  "id": 1,
  "child_id": 1,
  "assessment_date": "2024-11-12",
  "assessment_type": "monthly",
  "health_score": 4.5,
  "language_score": 4.2,
  "social_score": 3.8,
  "science_score": 4.0,
  "art_score": 3.9,
  "overall_score": 4.08,
  "status": "completed"
}
```

### ObservationRecord (观察记录)
```json
{
  "id": 1,
  "child_id": 1,
  "record_type": "daily",
  "title": "今天的表现很好",
  "content": "在语言课中积极参与...",
  "domain": "language",
  "observation_date": "2024-11-12",
  "tags": ["活跃", "主动"],
  "media_urls": [{"type": "image", "url": "/uploads/xxx.jpg"}],
  "ai_analysis": "表现优异，继续保持..."
}
```

### Report (报告)
```json
{
  "id": 1,
  "child_id": 1,
  "assessment_id": 1,
  "report_type": "intelligent",
  "format": "html",
  "status": "completed",
  "content": "<html>...</html>",
  "title": "张三 - 幼儿发展评估报告",
  "created_at": "2024-11-12T10:00:00Z"
}
```

---

## 三、关键功能实现位置

### 功能查询表

| 功能 | 主要文件 | 说明 |
|------|---------|------|
| 评估创建 | api/assessments.py | POST / 端点 |
| 报告生成 | api/reports.py (977行) | 最复杂的功能模块 |
| AI分析 | api/ai_analysis.py | 6个AI分析端点 |
| 幼儿管理 | api/children.py | 幼儿的CRUD操作 |
| 观察记录 | api/observations.py | 记录管理和上传 |
| 批量导入 | api/batch_import.py | Excel/CSV解析 |
| 知识图谱 | core/knowledge_graph.py | 298实体+819关系 |
| 规则引擎 | core/rule_engine.py | 评估验证规则 |
| RAG系统 | rag/rag_system.py | 政策文档检索 |
| ML预测 | ml/models/predictor.py | XGBoost预测模型 |
| 异常检测 | ml/models/detector.py | 发展异常识别 |
| 聚类分析 | ml/models/clustering.py | 发展模式识别 |
| 推荐引擎 | ml/models/recommender.py | 教育活动推荐 |

---

## 四、常见任务操作指南

### 创建评估并生成报告

```python
# 1. 创建评估
POST /api/assessments
{
  "child_id": 1,
  "assessment_date": "2024-11-12",
  "health_score": 4.5,
  "language_score": 4.2,
  "social_score": 3.8,
  "science_score": 4.0,
  "art_score": 3.9,
  "assessment_type": "monthly"
}

# 2. 获取评估ID (假设返回 id=101)

# 3. 生成报告
POST /api/reports
{
  "assessment_id": 101,
  "report_type": "intelligent",
  "format": "html",
  "use_llm": true
}

# 4. 获取报告
GET /api/reports/{report_id}

# 5. 下载报告
GET /api/reports/{report_id}/download?format=pdf
```

### 批量导入幼儿数据

```python
# 1. 上传文件
POST /api/batch/upload
(multipart/form-data with file)

# 2. AI解析文件
POST /api/batch/parse-with-ai
{
  "file_path": "/uploads/xxx.xlsx",
  "file_type": "xlsx",
  "sheet_name": "幼儿数据"
}

# 3. 批量导入
POST /api/batch/import
{
  "children_data": [
    {"name": "张三", "gender": "male", "birth_date": "2021-01-15"},
    ...
  ],
  "class_id": 1
}
```

### 进行AI分析

```python
# 1. 分析单个维度
POST /api/ai/analyze-dimension
{
  "child_id": 1,
  "dimension": "language",
  "content": "观察到孩子在说话时...",
  "age_months": 36
}

# 2. 预测发展趋势
POST /api/ai/predict-development
{
  "child_id": 1,
  "horizon_months": 3
}

# 3. 异常检测
POST /api/ai/detect-anomalies
{
  "child_id": 1
}

# 4. 推荐教育活动
POST /api/ai/recommend-activities
{
  "child_id": 1,
  "num_recommendations": 5
}
```

---

## 五、前端页面快速导航

| 页面路径 | 组件 | 功能 |
|---------|------|------|
| /login | LoginView | 用户登录 |
| /app | ResponsiveLayout | 主应用界面 |
| /app (HomeView) | HomeView | 系统首页 |
| /app (ChildrenView) | ChildrenView | 幼儿管理 |
| /app (AssessmentView) | AssessmentView | 创建/编辑评估 |
| /app (ReportsView) | ReportsView | 报告查看和下载 |
| /app (AnalysisView) | AnalysisView | AI分析结果展示 |
| /app (RecordsView) | RecordsView | 观察记录管理 |
| /app (KnowledgeGraphView) | KnowledgeGraphView | 知识图谱查询 |

---

## 六、开发调试技巧

### 查看API文档
```
访问: http://localhost:8000/docs
- 交互式Swagger UI
- 实时API测试
- 请求/响应示例
```

### 查看数据库
```bash
# SQLite (开发环境)
sqlite3 app.db
.tables
SELECT * FROM children LIMIT 5;

# MySQL (生产环境)
mysql -u root -p kindergarten_ai
SHOW TABLES;
SELECT * FROM children LIMIT 5;
```

### 测试ML模型
```bash
cd /workspace/backend

# 测试预测模型
python -c "from app.ml.models.predictor import DevelopmentPredictor; p = DevelopmentPredictor(); print('预测模型加载成功')"

# 测试异常检测
python -c "from app.ml.models.detector import AnomalyDetector; d = AnomalyDetector(); print('异常检测器加载成功')"

# 测试RAG系统
python -c "from app.rag import create_rag_system; rag = create_rag_system(); results = rag.search('4岁语言发展', k=3); print(f'检索到{len(results)}个结果')"

# 测试知识图谱
python -c "from app.core.knowledge_graph import KnowledgeGraph; kg = KnowledgeGraph(); print(f'实体数: {len(kg.assessment_items)}')"
```

---

## 七、重要配置说明

### 数据库配置
**文件**: `/workspace/backend/app/db/database.py`

```python
# 生产环境 (MySQL)
DATABASE_URL = "mysql+pymysql://root:password123@localhost/kindergarten_ai?charset=utf8mb4"

# 开发环境 (SQLite) - 自动回退
DATABASE_URL = "sqlite:///./app.db"
```

### 向量模型配置
**文件**: `/workspace/backend/app/core/config.py`

```python
# 使用SOTA中文嵌入模型
EMBEDDING_MODEL = "BAAI/bge-large-zh-v1.5"

# 向量维度: 1024
# 存储: ChromaDB
# 查询延迟: 41ms
```

### LLM服务配置
**文件**: `/workspace/backend/app/services/deepseek_service.py`

```python
# 需要设置环境变量
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# 支持降级到本地规则
如果API调用失败 → 使用知识图谱+规则引擎
```

---

## 八、常见问题解答

### Q: 如何修改数据库连接？
A: 编辑 `/workspace/backend/app/db/database.py` 的 DATABASE_URL

### Q: 如何启用GPU加速？
A: 设置 `/workspace/backend/app/core/config.py` 中的 `RAG_FORCE_CPU = False`

### Q: 报告生成失败如何调试？
A: 检查 `/workspace/backend/app/api/reports.py` 的错误日志，通常是:
- DeepSeek API key 未配置
- 向量模型未加载
- 模板文件不存在

### Q: 如何训练新的ML模型？
A: 运行 `/workspace/backend/train_models.py`
```bash
cd /workspace/backend
python train_models.py
```

### Q: 知识图谱数据如何更新？
A: 编辑 `/workspace/backend/data/knowledge_graph/` 中的JSON文件
- entities.json - 添加实体
- relations.json - 添加关系
- assessment_items.json - 添加评估项

---

## 九、核心类和方法速查

### KnowledgeGraph
```python
from app.core.knowledge_graph import KnowledgeGraph

kg = KnowledgeGraph()

# 根据月龄获取评估项
items = kg.get_items_by_age(36)

# 根据领域获取评估项
items = kg.get_items_by_domain("语言")

# 获取评分规则
rule = kg.get_scoring_rule(36)

# 获取发育商等级
level = kg.get_dq_level(95)  # 返回: "优秀"
```

### RuleEngine
```python
from app.core.rule_engine import RuleEngine

engine = RuleEngine()

# 验证评估得分
is_valid = engine.validate_assessment(assessment_data)

# 生成教育建议
suggestions = engine.generate_recommendations(assessment_data)

# 检测异常
anomalies = engine.detect_anomalies(assessment_data)
```

### RAGSystem
```python
from app.rag import create_rag_system

rag = create_rag_system()

# 搜索相关政策
results = rag.search("4岁儿童语言发展", k=3)

# 搜索结果格式
# [
#   {
#     "content": "政策文本内容...",
#     "score": 0.85,
#     "source": "WS/T 580-2017"
#   },
#   ...
# ]
```

### MLService
```python
from app.services.ml_service import MLService

ml = MLService()
ml.load_models()

# 预测发展
prediction = ml.predict_development(features, horizon=3)

# 异常检测
anomalies = ml.detect_anomalies(features)

# 聚类
clusters = ml.cluster_patterns(features)

# 推荐
recommendations = ml.recommend_activities(features)
```

---

## 十、部署检查清单

### 启动前检查
- [ ] MySQL数据库已启动
- [ ] 数据表已创建 (`alembic upgrade head`)
- [ ] 知识图谱数据已加载
- [ ] API密钥已配置 (DEEPSEEK_API_KEY)
- [ ] 上传目录已创建 (/workspace/backend/uploads)

### 启动后验证
- [ ] 访问 http://localhost:8000/health 检查健康状态
- [ ] 访问 http://localhost:8000/docs 查看API文档
- [ ] 测试登录功能
- [ ] 创建幼儿档案
- [ ] 生成评估报告

### 生产部署
- [ ] 更改JWT密钥 (app/core/security.py)
- [ ] 配置MySQL连接 (app/db/database.py)
- [ ] 配置CORS白名单 (main.py)
- [ ] 关闭DEBUG模式 (app/core/config.py)
- [ ] 设置日志级别为INFO

---

## 十一、性能优化建议

### 数据库优化
```sql
-- 创建必要的索引
CREATE INDEX idx_child_name ON children(name);
CREATE INDEX idx_assessment_date ON assessments(assessment_date);
CREATE INDEX idx_child_class ON children(class_id);
```

### 缓存策略
- 知识图谱: 应用启动时加载，存储在内存
- 向量模型: 使用全局变量避免重复加载
- API响应: 添加Redis缓存层

### 异步处理
- 报告生成: 异步线程池处理
- 文件上传: 后台任务队列
- LLM调用: 异步HTTP请求

---

## 十二、故障排查流程图

```
API请求失败
    ↓
检查HTTP状态码
    ↓
4xx - 客户端错误          5xx - 服务器错误
  ↓                       ↓
检查请求参数           查看服务器日志
是否正确                  ↓
  ↓                  查找具体错误信息
修复请求                  ↓
或查看文档           数据库错误?
                        ↓
                    检查连接字符串
                    
                    模型加载错误?
                        ↓
                    检查模型文件路径
                    
                    API调用错误?
                        ↓
                    检查API密钥配置
```

---

**更新时间**: 2024-11-12  
**维护者**: AI代码分析工具  
**相关文档**: PROJECT_CODEBASE_ANALYSIS.md

