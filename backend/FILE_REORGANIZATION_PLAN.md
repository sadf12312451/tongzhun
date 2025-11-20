# 项目文件重组计划

## 📊 当前文件分析（12个文件）

### 🔴 冗余文件（需要删除）
1. **data_generator.py** - 旧版数据生成器，已被policy_based替代
2. **a800_rag_system.py** - 已整合到unified版本
3. **gpu_rag_system.py** - 已整合到unified版本
4. **rag_system.py** - 架构设计文件，已整合
5. **real_rag_system.py** - 初版实现，已整合

### 🟢 核心文件（需要保留）
1. **knowledge_graph.py** - 政策知识图谱（298实体+819关系）
2. **rule_engine.py** - 评估规则引擎
3. **policy_based_data_generator.py** - 基于政策的数据生成器
4. **real_data_processor.py** - 真实数据处理器（218名幼儿）
5. **unified_rag_system.py** - 统一的RAG系统
6. **vectorizer.py** - 独立的向量化服务

## 📁 新的目录结构

```
backend/
├── app/
│   ├── core/                     # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── knowledge_graph.py    # 知识图谱
│   │   ├── rule_engine.py        # 规则引擎
│   │   ├── data_generator.py     # 数据生成器（policy_based改名）
│   │   └── data_processor.py     # 数据处理器（real_data改名）
│   │
│   ├── rag/                      # RAG检索系统
│   │   ├── __init__.py
│   │   ├── vectorizer.py         # 向量化服务
│   │   └── rag_system.py         # RAG主系统（unified改名）
│   │
│   └── api/                      # API接口（预留）
│       └── __init__.py
│
├── data/                         # 数据存储
│   ├── chroma_db_a800/           # 向量数据库
│   ├── real_data/                # 真实数据
│   └── generated_data/           # 生成数据
│
├── docs/                         # 文档
│   ├── API.md                    # API文档
│   └── DEVELOPMENT.md            # 开发文档
│
└── tests/                        # 测试文件
    └── __init__.py

根目录文件：
├── demo_policy_kg.py             # 知识图谱演示
├── test_rag_extensions.py        # RAG扩展测试
├── RAG_SYSTEM_DESIGN.md          # 系统设计文档
├── RAG_MODEL_COMPARISON.md       # 模型对比文档
└── RAG_ARCHITECTURE_DESIGN.md    # 架构设计文档
```

## 🎯 重组方案

### 第1步：保留的文件（改名使其更清晰）
- `policy_based_data_generator.py` → `data_generator.py`
- `real_data_processor.py` → `data_processor.py`
- `unified_rag_system.py` → `rag/rag_system.py`
- `vectorizer.py` → `rag/vectorizer.py`

### 第2步：删除的文件
- `data_generator.py`（旧版）
- `a800_rag_system.py`
- `gpu_rag_system.py`
- `rag_system.py`
- `real_rag_system.py`

### 第3步：核心功能整理
1. **核心业务（core/）**：
   - 知识图谱
   - 规则引擎
   - 数据生成
   - 数据处理

2. **RAG系统（rag/）**：
   - 向量化服务
   - 检索系统

## 📝 文件说明

| 模块 | 文件 | 功能 | 行数 | 状态 |
|------|------|------|------|------|
| **core** | knowledge_graph.py | 政策知识图谱 | 300+ | ✅ |
| **core** | rule_engine.py | 规则引擎 | 450+ | ✅ |
| **core** | data_generator.py | 智能数据生成 | 600+ | ✅ |
| **core** | data_processor.py | 真实数据处理 | 650+ | ✅ |
| **rag** | vectorizer.py | 向量化服务 | 450+ | ✅ |
| **rag** | rag_system.py | RAG主系统 | 680+ | ✅ |

## 🔧 执行步骤

```bash
# 1. 创建新目录结构
mkdir -p backend/app/rag
mkdir -p backend/app/api
mkdir -p backend/docs
mkdir -p backend/tests

# 2. 移动和重命名文件
# RAG相关
mv unified_rag_system.py rag/rag_system.py
mv vectorizer.py rag/vectorizer.py

# 核心功能
mv policy_based_data_generator.py data_generator.py
mv real_data_processor.py data_processor.py

# 3. 删除冗余文件
rm a800_rag_system.py
rm gpu_rag_system.py
rm rag_system.py
rm real_rag_system.py
rm data_generator.py (旧版)

# 4. 更新导入路径
# 需要更新所有 import 语句
```

## ✅ 预期效果

1. **更清晰的模块划分**：核心业务 vs RAG系统
2. **更少的文件数量**：从12个减少到6个核心文件
3. **更好的可维护性**：每个文件职责单一
4. **更易于理解**：文件名直接反映功能