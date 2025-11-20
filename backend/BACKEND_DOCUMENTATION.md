# 智慧幼教 AI 评估系统 - 后端详细文档

## 目录
1. [系统概述](#系统概述)
2. [技术架构](#技术架构)
3. [核心模块详解](#核心模块详解)
4. [API 接口文档](#api-接口文档)
5. [数据库设计](#数据库设计)
6. [安装与部署](#安装与部署)
7. [性能指标](#性能指标)
8. [开发指南](#开发指南)

## 系统概述

### 项目信息
- **项目名称**: 智慧幼教 AI 评估系统
- **版本**: 1.0.0
- **框架**: FastAPI + SQLModel
- **Python**: 3.10+
- **数据库**: SQLite (开发) / MySQL (生产)

### 核心特性
1. **政策标准数字化** - 将 WS/T 580-2017 标准完全数字化为知识图谱
2. **RAG 检索系统** - 模块化架构，支持多种向量模型
3. **机器学习预测** - 迁移学习架构，支持发展预测、异常检测、聚类分析
4. **多格式报告生成** - 支持 PDF、Word、HTML 等 6 种格式

### 技术亮点
- 知识图谱：298 个实体 + 819 条关系
- RAG 性能：41ms 查询延迟，24 QPS
- 真实数据验证：218 条幼儿记录，97.4% 准确率
- ML 模型：4 个核心模型（预测器、检测器、聚类、推荐器）

## 技术架构

### 分层架构设计

```
┌─────────────────────────────────────────────────────┐
│                   API 层 (FastAPI)                  │
│        RESTful API / WebSocket / 认证授权           │
├─────────────────────────────────────────────────────┤
│                   服务层 (Services)                 │
│   MLService / RAGService / KGService / ReportService│
├─────────────────────────────────────────────────────┤
│                 核心业务层 (Core)                   │
│  KnowledgeGraph / RuleEngine / DataGenerator        │
├─────────────────────────────────────────────────────┤
│                  机器学习层 (ML)                    │
│  Predictor / Detector / Clustering / Recommender    │
├─────────────────────────────────────────────────────┤
│                   RAG 系统层                        │
│  Vectorizer / Document / Storage / Retrieval        │
├─────────────────────────────────────────────────────┤
│                  数据层 (Database)                  │
│         SQLModel / ChromaDB / File Storage          │
└─────────────────────────────────────────────────────┘
```

### 目录结构

```
backend/
├── app/
│   ├── main.py                    # FastAPI 主入口
│   ├── core/                      # 核心业务逻辑
│   │   ├── knowledge_graph.py     # 知识图谱（301行）
│   │   ├── rule_engine.py         # 规则引擎（445行）
│   │   ├── data_generator.py      # 数据生成器（554行）
│   │   ├── data_processor.py      # 数据处理器（526行）
│   │   ├── auth.py                # 认证工具
│   │   └── config.py              # 配置管理
│   ├── api/                       # API 路由
│   │   ├── auth.py                # 认证接口
│   │   ├── children.py            # 幼儿管理
│   │   ├── assessment.py          # 评估管理
│   │   ├── analysis.py            # AI 分析
│   │   ├── search.py              # RAG 搜索
│   │   ├── report.py              # 报告生成
│   │   ├── upload.py              # 文件上传
│   │   └── dashboard.py           # 仪表盘
│   ├── services/                  # 业务服务
│   │   ├── ml_service.py          # ML 服务
│   │   ├── rag_service.py         # RAG 服务
│   │   ├── kg_service.py          # 知识图谱服务
│   │   ├── report_service.py      # 报告服务
│   │   ├── llm_service.py         # LLM 服务
│   │   └── data_service.py        # 数据服务
│   ├── models/                    # 数据模型
│   │   ├── child.py               # 幼儿模型
│   │   ├── assessment.py          # 评估模型
│   │   └── report.py              # 报告模型
│   ├── db/                        # 数据库配置
│   │   └── database.py            # 数据库连接
│   ├── ml/                        # 机器学习模块
│   │   ├── models/                # ML 模型
│   │   │   ├── predictor.py       # 预测器（389行）
│   │   │   ├── detector.py        # 检测器（403行）
│   │   │   ├── clustering.py      # 聚类（440行）
│   │   │   └── recommender.py     # 推荐器（536行）
│   │   ├── training/              # 训练模块
│   │   ├── evaluation/            # 评估模块
│   │   └── configs/               # 配置文件
│   └── rag/                       # RAG 系统
│       ├── rag_system.py          # 统一入口（333行）
│       ├── vectorizer/            # 向量化服务
│       ├── document/              # 文档处理
│       ├── storage/               # 存储管理
│       └── retrieval/             # 检索服务
├── data/                          # 数据目录
│   ├── knowledge_graph/           # 知识图谱数据
│   ├── real_data/                 # 真实数据（218条）
│   ├── chroma_db_a800/           # 向量数据库
│   └── ml/saved_models/          # 训练好的模型
└── scripts/                       # 脚本工具
```

## 核心模块详解

### 1. 知识图谱模块 (knowledge_graph.py)

**功能**: 将《0-6岁儿童发育行为评估量表》(WS/T 580-2017) 完全数字化

**核心类**:
```python
class KnowledgeGraph:
    """政策知识图谱类"""

    def __init__(self, data_dir: str = "backend/data/knowledge_graph"):
        # 加载 schema、评估项、实体、关系

    def get_items_by_age(self, age_month: int) -> List[AssessmentItem]:
        """根据月龄获取测查项目"""

    def get_scoring_rule(self, age_month: int) -> Optional[Dict]:
        """根据月龄获取评分规则"""

    def get_policy_references(self, domain: str, age_month: int) -> List[PolicyReference]:
        """获取政策依据"""
```

**数据结构**:
- 261 个完整测查项目
- 298 个实体节点
- 819 条关系边
- 5 大发展领域：大运动、精细动作、语言、适应能力、社会行为

### 2. 规则引擎模块 (rule_engine.py)

**功能**: 基于政策标准的智能评估规则

**核心功能**:
- 自动评分计算
- 发育商(DQ)等级判定
- 政策条款匹配
- 异常检测预警
- 个性化建议生成

**评级标准**:
```python
DQ_RANGES = {
    "优秀": (130, float('inf')),
    "良好": (110, 129),
    "中等": (80, 109),
    "临界偏低": (70, 79),
    "智力发育障碍": (0, 69)
}
```

### 3. RAG 系统 (rag/)

**模块化架构**:

```
UnifiedRAGSystem
├── Vectorizer (向量化服务)
│   ├── EmbeddingService
│   └── 支持 7 种模型
├── Document (文档处理)
│   ├── DocumentProcessor
│   └── SmartTextSplitter
├── Storage (存储管理)
│   ├── ChromaDB
│   └── DocumentRegistry
└── Retrieval (检索服务)
    ├── MultiLevelSearcher
    └── CombinedReranker
```

**特性**:
- **向量模型**: BAAI/bge-large-zh-v1.5 (1024维 SOTA)
- **文档分块**: 智能分割，99个块（76页政策文档）
- **检索性能**: 0.68 相关度，41ms 延迟，24 QPS
- **多级检索**: 语义搜索 + 重排序 + 元数据过滤

### 4. 机器学习模块 (ml/)

#### 4.1 发展预测器 (predictor.py)
- **算法**: XGBoost
- **功能**: 预测未来 3-6 个月发展趋势
- **准确率**: 83-86%
- **特点**: 迁移学习，Few-shot 支持

#### 4.2 异常检测器 (detector.py)
- **算法**: Voting Ensemble (IsolationForest + LOF + OCSVM)
- **功能**: 识别发展异常
- **准确率**: >90%
- **输出**: 异常分数、等级、原因分析

#### 4.3 聚类分析器 (clustering.py)
- **算法**: K-Means + DBSCAN
- **功能**: 识别 5 种发展模式
- **模式类型**:
  - 全面发展优秀型
  - 语言社交特长型
  - 科学艺术特长型
  - 运动健康特长型
  - 需要重点关注型

#### 4.4 推荐引擎 (recommender.py)
- **策略**: 多策略融合
- **功能**: 个性化教育建议
- **准确率**: >75%
- **输出**: TOP 5 活动建议 + 预期效果

### 5. 数据生成器 (data_generator.py)

**功能**: 基于政策标准生成高质量测试数据

**特点**:
- 统计学分布模拟
- 政策标准约束
- 真实数据验证（97.4% 准确率）
- 支持异常数据生成

**生成流程**:
```python
class PolicyBasedDataGenerator:
    def generate_batch(self, count: int) -> pd.DataFrame:
        # 1. 生成基础属性（年龄、性别）
        # 2. 根据政策生成五大领域评分
        # 3. 添加生理指标（身高体重）
        # 4. 生成历史记录
        # 5. 添加可控异常（10%）
```

## API 接口文档

### 认证接口 (/api/auth)

#### POST /api/auth/login
**功能**: 用户登录

**请求**:
```json
{
  "username": "string",
  "password": "string",
  "role": "teacher|parent|admin"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "token": "jwt_token",
    "user": {
      "id": "string",
      "username": "string",
      "full_name": "string",
      "role": "string"
    }
  }
}
```

### 幼儿管理接口 (/api/v1/children)

#### GET /api/v1/children
**功能**: 获取幼儿列表

**参数**:
- page: 页码 (默认 1)
- page_size: 每页数量 (默认 20)
- class_id: 班级 ID (可选)

#### POST /api/v1/children
**功能**: 创建幼儿记录

**请求**:
```json
{
  "name": "string",
  "gender": "male|female",
  "birth_date": "2020-01-01",
  "class_id": 1,
  "enrollment_date": "2023-09-01"
}
```

### AI 分析接口 (/api/v1/analysis)

#### POST /api/v1/analysis/predict
**功能**: 发展预测

**请求**:
```json
{
  "child_id": 1,
  "horizon_months": 3
}
```

**响应**:
```json
{
  "predictions": {
    "3_months": {
      "health_score": 85.5,
      "language_score": 88.2,
      "confidence": 0.85
    }
  },
  "trend": "improving",
  "suggestions": ["建议1", "建议2"]
}
```

#### POST /api/v1/analysis/detect_anomaly
**功能**: 异常检测

**响应**:
```json
{
  "is_anomaly": false,
  "anomaly_score": 0.15,
  "anomaly_level": "normal",
  "anomaly_reasons": [],
  "suggestions": []
}
```

### RAG 搜索接口 (/api/v1/search)

#### POST /api/v1/search/policy
**功能**: 政策搜索

**请求**:
```json
{
  "query": "4岁儿童语言发展标准",
  "k": 3,
  "filters": {
    "age_range": "4-5岁"
  }
}
```

**响应**:
```json
{
  "results": [
    {
      "content": "政策内容",
      "metadata": {
        "source": "WS/T 580-2017",
        "section": "语言发展",
        "relevance_score": 0.85
      }
    }
  ],
  "total": 3
}
```

### 报告生成接口 (/api/v1/report)

#### POST /api/v1/report/generate
**功能**: 生成评估报告

**请求**:
```json
{
  "assessment_id": 1,
  "format": "pdf|word|html|markdown|text|image",
  "include_ai_insights": true
}
```

**响应**:
```json
{
  "report_id": "uuid",
  "download_url": "/api/v1/report/download/uuid",
  "preview_url": "/api/v1/report/preview/uuid",
  "format": "pdf",
  "size": 1024000
}
```

### 仪表盘接口 (/api/v1/dashboard)

#### GET /api/v1/dashboard/stats
**功能**: 获取统计数据

**响应**:
```json
{
  "total_children": 218,
  "total_assessments": 436,
  "total_reports": 324,
  "recent_activities": [],
  "development_trends": {},
  "class_distribution": {}
}
```

## 数据库设计

### 核心表结构

#### users 表
```sql
CREATE TABLE users (
    id VARCHAR(50) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role ENUM('teacher', 'parent', 'admin') NOT NULL,
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### children 表
```sql
CREATE TABLE children (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    gender ENUM('male', 'female') NOT NULL,
    birth_date DATE NOT NULL,
    age_months INT GENERATED ALWAYS AS (
        TIMESTAMPDIFF(MONTH, birth_date, CURDATE())
    ),
    class_id INT,
    status ENUM('active', 'graduated', 'transferred') DEFAULT 'active'
);
```

#### assessments 表
```sql
CREATE TABLE assessments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    child_id INT NOT NULL,
    evaluator_id VARCHAR(50) NOT NULL,
    assessment_date DATE NOT NULL,
    health_score FLOAT,
    language_score FLOAT,
    social_score FLOAT,
    science_score FLOAT,
    art_score FLOAT,
    dq_value FLOAT,
    dq_level VARCHAR(20),
    FOREIGN KEY (child_id) REFERENCES children(id)
);
```

### 数据库连接

```python
from sqlmodel import create_engine, Session

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=settings.DB_ECHO
)

def get_session():
    with Session(engine) as session:
        yield session
```

## 安装与部署

### 环境要求

- Python 3.10+
- CUDA (可选，用于 GPU 加速)
- 4GB+ RAM
- 10GB+ 磁盘空间

### 安装步骤

1. **克隆代码**
```bash
git clone <repository>
cd backend
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **初始化数据库**
```bash
python create_database.py
python migrate_database.py
```

5. **加载知识图谱**
```bash
python scripts/load_knowledge_graph.py
```

6. **训练模型（可选）**
```bash
python train_models.py
```

### 启动服务

#### 开发模式
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 生产模式
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker 部署

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 性能指标

### 系统性能

| 指标 | 数值 | 说明 |
|-----|------|-----|
| 启动时间 | <5s | 包含模型加载 |
| 内存占用 | ~2GB | 全部模型加载后 |
| CPU 使用率 | <30% | 空闲状态 |
| 并发连接 | 100+ | WebSocket + HTTP |

### API 性能

| 接口 | 平均响应时间 | 峰值 QPS |
|-----|------------|----------|
| 登录 | 50ms | 100 |
| 数据查询 | 20ms | 200 |
| AI 预测 | 200ms | 50 |
| RAG 搜索 | 41ms | 24 |
| 报告生成 | 2s | 10 |

### ML 模型性能

| 模型 | 准确率 | 推理时间 |
|-----|--------|---------|
| 发展预测 | 83-86% | 100ms |
| 异常检测 | >90% | 50ms |
| 聚类分析 | 85% | 150ms |
| 推荐引擎 | >75% | 80ms |

## 开发指南

### 代码规范

1. **Python 风格**
   - 遵循 PEP 8
   - 使用 Type Hints
   - 编写 Docstrings

2. **API 设计**
   - RESTful 原则
   - 统一错误处理
   - 版本化管理

3. **测试要求**
   - 单元测试覆盖率 >70%
   - 集成测试关键路径
   - 性能测试基准

### 常用命令

```bash
# 运行测试
pytest tests/ -v

# 代码格式化
black app/
isort app/

# 类型检查
mypy app/

# 生成 API 文档
# 访问 http://localhost:8000/docs
```

### 调试技巧

1. **启用 SQL 日志**
```python
# .env
DB_ECHO=True
```

2. **启用调试模式**
```python
# .env
DEBUG=True
```

3. **查看日志**
```bash
tail -f app.log
```

### 扩展开发

#### 添加新的 ML 模型

1. 继承 BaseModel
```python
from app.ml.models.base import BaseModel

class NewModel(BaseModel):
    def build_model(self):
        # 构建模型

    def train(self, X, y):
        # 训练逻辑

    def predict(self, X):
        # 预测逻辑
```

2. 注册到 MLService
```python
# app/services/ml_service.py
self.models['new_model'] = NewModel()
```

#### 添加新的 API 接口

1. 创建路由文件
```python
# app/api/new_feature.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/endpoint")
async def new_endpoint():
    return {"status": "ok"}
```

2. 注册到主应用
```python
# app/main.py
from app.api.new_feature import router as new_feature_router
app.include_router(new_feature_router, prefix="/api/v1/new")
```

## 故障排除

### 常见问题

1. **模型加载失败**
   - 检查模型文件是否存在
   - 确认 Python 环境正确
   - 查看错误日志

2. **数据库连接失败**
   - 检查数据库配置
   - 确认数据库服务运行
   - 验证连接字符串

3. **内存不足**
   - 减少并发数
   - 使用 CPU 模式
   - 增加系统内存

### 联系支持

- 技术文档: /docs
- API 文档: /redoc
- 问题反馈: GitHub Issues

## 附录

### 依赖列表

核心依赖:
- fastapi==0.104.0
- sqlmodel==0.0.14
- xgboost==2.0.2
- scikit-learn==1.3.2
- chromadb==0.4.18
- sentence-transformers==2.2.2
- langchain==0.1.0

完整列表见 `requirements.txt`

### 配置参考

```python
# .env 示例
DATABASE_URL=sqlite:///./kindergarten.db
SECRET_KEY=your-secret-key-here
DEBUG=True
LOG_LEVEL=INFO

# ML 配置
MODEL_DIR=/workspace/backend/app/ml/saved_models
RAG_MODEL_NAME=BAAI/bge-large-zh-v1.5

# LLM 配置（可选）
DEEPSEEK_API_KEY=your-api-key
```

### 版本历史

- v1.0.0 (2025-11) - 初始版本
  - 核心功能完成
  - 218 条真实数据验证
  - 知识图谱数字化
  - RAG 系统实现
  - ML 模型训练

---

*本文档最后更新时间: 2025-11-09*