# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概览

**智慧幼教 AI 评估系统** - 2025 数智运筹 AI 应用创新大赛商业赛道参赛项目

基于 WS/T 580-2017《0-6岁儿童发育行为评估量表》国家标准，构建的幼儿园智能评估与管理系统。通过知识图谱数字化、RAG检索增强和机器学习模型，实现科学化、标准化的幼儿发展评估。

### 核心创新点
1. **政策标准数字化（国内首创）** - 将 WS/T 580-2017 标准完全数字化为知识图谱（298实体+819关系）
2. **真实数据验证** - 218名真实幼儿数据验证���准确率达97.4%（卓米贝贝幼儿园）
3. **模块化AI系统** - 知识图谱+RAG系统（1024维SOTA中文嵌入）+ML模型（迁移学习）+LLM生成
4. **双端应用** - 教师端（评估管理）+家长端（成长追踪）

## 系统架构

```
前端 Vue 3 + Element Plus + TypeScript + Tailwind CSS + ECharts
    ↓ HTTP/REST API
后端 FastAPI + SQLModel + Alembic
    ↓
核心层：知识图谱 | 规则引擎 | 数据生成器 | 数据处理器
    ↓
AI层：RAG系统 | ML模型（4个） | 向量数据库 | LLM服务
    ↓
数据层：MySQL/SQLite | ChromaDB | JSON文件 | 真实数据
```

## 快速启动

```bash
# 完整系统启动（推荐）
cd /workspace
./start_all.sh

# 或者分别启动
# 后端
cd /workspace/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 前端
cd /workspace/frontend
npm install  # 首次运行
npm run dev
```

### 访问地址
- 前端界面：http://localhost:5173
- API文档：http://localhost:8000/docs
- 默认账号：admin / admin123

## 核心组件说明

### 知识图谱系统
- **位置**：`backend/app/core/knowledge_graph.py`
- **数据**：`backend/data/knowledge_graph/`
  - entities.json（298个实体，5993行）
  - relations.json（819条关系，8204行）
  - assessment_items.json（261个评估项，3140行）
- **功能**：政策标准数字化、评估项查询、发展建议生成

### RAG检索系统
- **位置**：`backend/app/rag/`
- **模块结构**：
  - vectorizer/ - 向量化服务（BAAI/bge-large-zh-v1.5，1024维）
  - document/ - 文档处理（PDF/TXT/Markdown）
  - storage/ - ChromaDB向量数据库
  - retrieval/ - 多层级搜索与重排序
- **性能**：查询延迟41ms，QPS 24，相关度0.68

### ML模型系统
- **位置**：`backend/app/ml/`
- **已训练模型**：`backend/app/ml/saved_models/`
  - predictor_v1.0.pkl（3.0MB）- 发展趋势预测
  - detector_v1.0.pkl（1.1MB）- 异常检测
  - clustering_v1.0.pkl（5.6KB）- 发展模式聚类
  - recommender_v1.0.pkl（1.3KB）- 个性化推荐
- **训练方法**：迁移学习（1500+生成数据预训练 + 218真实数据微调）

### 数据处理
- **真实数据**：`backend/data/real_data/processed_data.json`（218条记录）
- **生成器**：`backend/app/core/data_generator.py`（基于政策生成训练数据）
- **处理器**：`backend/app/core/data_processor.py`（Excel数据清洗与验证）
- **关键处理**：
  - 年龄格式智能解析（"3岁"、"3.5岁"、"3岁10个月"）
  - 数据从Excel第5行开始：`df_raw.iloc[4:]`
  - 使用月龄（age_month）作为标准单位

## API端点概览

### 认证与用户
```
POST /api/auth/login          # 登录
POST /api/auth/logout         # 登出
GET  /api/auth/me            # 当前用户信息
```

### 幼儿管理
```
GET    /api/children          # 获取幼儿列表
POST   /api/children          # 创建幼儿档案
GET    /api/children/{id}     # 获取幼儿详情
PUT    /api/children/{id}     # 更新幼儿信息
DELETE /api/children/{id}     # 删除幼儿档案
POST   /api/children/batch-import  # Excel批量导入
```

### 评估系统
```
POST /api/assessments         # 创建评估
GET  /api/assessments         # 获取评估列表
GET  /api/assessments/{id}    # 获取评估详情
PUT  /api/assessments/{id}    # 更新评估
GET  /api/assessments/child/{child_id}/latest  # 最新评估
```

### 报告生成
```
POST /api/reports             # 异步生成报告
GET  /api/reports             # 获取报告列表
GET  /api/reports/{id}        # 获取报告详情
POST /api/reports/share       # 生成分享码
GET  /api/reports/export      # 导出PDF/HTML
```

### AI分析
```
POST /api/v1/analysis/predict   # 发展趋势预测（3-6月）
POST /api/v1/analysis/anomaly   # 异常检测
POST /api/v1/analysis/cluster   # 发展模式聚类
POST /api/v1/analysis/recommend # 个性化活动推荐
```

### AI聊天与RAG
```
POST /api/chat/send-message   # 发送消息
GET  /api/chat/history/{id}   # 获取历史
POST /api/search/query        # RAG政策检索
```

### 知识图谱
```
GET /api/knowledge-graph/entities      # 获取实体
GET /api/knowledge-graph/relations     # 获取关系
GET /api/knowledge-graph/assessments   # 获取评估项
```

## 常用开发命令

### 数据库操作
```bash
# MySQL初始化（如果可用）
./setup_mysql.sh

# 数据库迁移
cd /workspace/backend
alembic upgrade head

# 创建新迁移
alembic revision --autogenerate -m "描述"

# 回滚迁移
alembic downgrade -1
```

### 测试命令
```bash
# 运行所有测试
cd /workspace/backend
pytest

# 测试覆盖率
pytest --cov=app --cov-report=term-missing

# 测试特定功能
python test_children_data.py     # 测试幼儿数据处理
python test_rag_interactive.py   # 测试RAG系统
python demo_trained_models.py    # 测试ML模型
```

### ML模型训练
```bash
# 训练所有模型
cd /workspace/backend
python train_models.py

# 生成训练数据
python -c "from app.core.data_generator import PolicyBasedDataGenerator; gen = PolicyBasedDataGenerator(); gen.generate_batch(1500)"

# 处理真实数据
python -c "from app.core.data_processor import process_real_data; process_real_data()"
```

### RAG系统操作
```bash
# 初始化RAG系统
python -c "from app.rag import create_rag_system; rag = create_rag_system(); rag.initialize()"

# 测试RAG搜索
python -c "from app.rag import create_rag_system; rag = create_rag_system(); print(rag.search('4岁儿童语言发展标准', k=3))"

# 加载政策文档
python -c "from app.rag import create_rag_system; rag = create_rag_system(); rag.load_default_policies()"
```

### 知识图谱操作
```bash
# 查看知识图谱统计
python -c "from app.core.knowledge_graph import KnowledgeGraph; kg = KnowledgeGraph(); kg.load_from_files(); print(kg.get_statistics())"

# 运行知识图谱演示
python demo_policy_kg.py
```

## 重要技术细节

### 年龄处理规范
- **始终使用月龄（age_month）**，不使用年龄
- **格式解析**：支持 "3岁"、"3.5岁"、"3岁10个月"等多种格式
- **计算示例**："3岁10个月" = 3*12 + 10 = 46个月

### 数据验证标准
- **五个维度**：大运动、精细动作、语言、适应能力、社会行为
- **DQ等级**：
  - 优秀(130+)、良好(115-129)、中等(85-114)、临界偏低(70-84)、发育障碍(<70)
- **准确率计算**：基于218条真实数据与生成数据的对比

### 向量模型注意事项
- **模型**：BAAI/bge-large-zh-v1.5（中文优化）
- **维度**：1024维
- **存储**：每个模型需要独立的ChromaDB实例（维度不同）
- **路径**：`backend/data/chroma_db_bge/`

### 性能优化要点
- **异步处理**：报告生成使用ThreadPoolExecutor
- **批量操作**：支持批量导入、批量评估
- **缓存策略**：RAG查询结果缓存15分钟
- **数据库降级**：MySQL不可用时自动切换到SQLite

## 常见问题解决

### 数据库连接问题
```bash
# 检查数据库连接
python -c "from app.db.database import engine; print(engine.url)"

# 手动切换到SQLite
export DATABASE_URL="sqlite:///./app.db"
```

### 向量数据库初始化失败
```bash
# 重新初始化ChromaDB
cd /workspace/backend
rm -rf data/chroma_db_*
python -c "from app.rag import create_rag_system; rag = create_rag_system(); rag.initialize()"
```

### 模型加载失败
```bash
# 重新下载中文嵌入模型
python -c "from sentence_transformers import SentenceTransformer; model = SentenceTransformer('BAAI/bge-large-zh-v1.5'); model.save('models/bge-large-zh-v1.5')"

# 使用备用模型
export EMBEDDING_MODEL="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
```

### 前端依赖安装问题
```bash
# 清理并重新安装
cd /workspace/frontend
rm -rf node_modules package-lock.json
npm config set registry https://registry.npmmirror.com  # 使用淘宝镜像
npm install
```

## 项目文件结构

### 关键数据文件
- `backend/data/real_data/processed_data.json` - 218条真实幼儿数据
- `backend/data/knowledge_graph/*.json` - 知识图谱数据（298实体，819关系）
- `backend/app/ml/saved_models/*.pkl` - 训练好的ML模型
- `backend/data/chroma_db_bge/` - 向量数据库索引

### 文档文件
- `/workspace/PROJECT_SUMMARY.md` - 项目总结
- `/workspace/FEATURE_CHECKLIST.md` - 功能清单
- `/workspace/DEMO_FLOW.md` - 演示流程
- `/workspace/backend/data/real_data/VALIDATION_REPORT.md` - 数据验证报告

## 注意事项

1. **数据格式**：所有年龄使用月龄（age_month），不使用年份
2. **政策优先**：所有AI决策必须有政策标准依据
3. **真实数据**：218条数据已脱敏，仅用于验证和演示
4. **向量存储**：不同嵌入模型需要独立的向量数据库
5. **路径约定**：使用绝对路径（从 /workspace 开始）
6. **API认证**：默认用户名/密码为 admin/admin123