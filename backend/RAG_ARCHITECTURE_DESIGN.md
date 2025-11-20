# RAG系统模块化架构设计

## 📊 当前架构问题

### 现在的设计（耦合的）
```
UnifiedRAGSystem类
    ├── 向量化功能（embeddings）❌ 耦合在一起
    ├── 文档处理（process_pdf）
    ├── 数据库操作（vector_store）
    └── 搜索功能（search）
```

**问题：**
- 向量化功能被嵌入在RAG类中
- 无法独立调用向量化
- 难以在其他模块复用
- 更换模型需要修改整个RAG系统

## ✅ 推荐的模块化架构

```
推荐的文件结构：
backend/app/core/
├── vectorizer/
│   ├── __init__.py
│   ├── base.py           # 向量化基类
│   ├── embeddings.py      # 向量化实现（独立模块）⭐
│   └── models.py          # 模型配置管理
│
├── document/
│   ├── __init__.py
│   ├── processor.py       # PDF/文档处理
│   └── splitter.py        # 文本分割
│
├── storage/
│   ├── __init__.py
│   ├── vector_db.py       # 向量数据库操作
│   └── registry.py        # 文档注册表
│
├── retrieval/
│   ├── __init__.py
│   ├── searcher.py        # 搜索功能
│   └── reranker.py        # 重排序
│
└── rag_system.py          # 整合所有模块的主系统
```

## 🔧 核心模块设计

### 1. 独立的向量化模块（vectorizer/embeddings.py）

```python
class VectorizerService:
    """独立的向量化服务"""

    def __init__(self, model_name="auto"):
        self.model = self._select_model(model_name)
        self.embeddings = self._load_model()

    def vectorize_text(self, text: str) -> np.ndarray:
        """向量化单个文本（用于查询）"""
        return self.embeddings.embed_query(text)

    def vectorize_documents(self, documents: List[str]) -> List[np.ndarray]:
        """批量向量化文档（用于索引）"""
        return self.embeddings.embed_documents(documents)

    def get_dimension(self) -> int:
        """获取向量维度"""
        return self.dimension

    def switch_model(self, model_name: str):
        """切换模型"""
        self.model = self._select_model(model_name)
        self.embeddings = self._load_model()
```

### 2. 文档处理模块（document/processor.py）

```python
class DocumentProcessor:
    """独立的文档处理模块"""

    def __init__(self):
        self.splitter = TextSplitter()

    def process_pdf(self, pdf_path: str) -> List[Document]:
        """处理PDF文档"""
        text = self._extract_text(pdf_path)
        chunks = self.splitter.split(text)
        return chunks

    def process_text(self, text: str) -> List[Document]:
        """处理纯文本"""
        return self.splitter.split(text)
```

### 3. 向量存储模块（storage/vector_db.py）

```python
class VectorStorage:
    """独立的向量存储模块"""

    def __init__(self, vectorizer: VectorizerService):
        self.vectorizer = vectorizer  # 依赖注入
        self.db = ChromaDB()

    def add_documents(self, documents: List[Document]):
        """添加文档"""
        # 调用向量化服务
        vectors = self.vectorizer.vectorize_documents(
            [doc.content for doc in documents]
        )
        self.db.add(documents, vectors)

    def search(self, query: str, k: int = 5):
        """搜索"""
        # 调用向量化服务
        query_vector = self.vectorizer.vectorize_text(query)
        return self.db.similarity_search(query_vector, k)
```

### 4. 主RAG系统（rag_system.py）

```python
class ModularRAGSystem:
    """模块化的RAG系统"""

    def __init__(self, model_name="auto"):
        # 初始化各个独立模块
        self.vectorizer = VectorizerService(model_name)
        self.processor = DocumentProcessor()
        self.storage = VectorStorage(self.vectorizer)
        self.searcher = Searcher(self.storage)

    def add_knowledge(self, pdf_path: str):
        """添加知识库"""
        # 1. 处理文档
        documents = self.processor.process_pdf(pdf_path)

        # 2. 存储（内部会调用向量化）
        self.storage.add_documents(documents)

    def query(self, question: str) -> List[Result]:
        """用户查询"""
        # 搜索（内部会调用向量化）
        return self.searcher.search(question)

    def get_vectorizer(self) -> VectorizerService:
        """获取向量化服务（供其他模块使用）"""
        return self.vectorizer
```

## 💡 使用场景

### 场景1：用户实时查询
```python
# 在API端点中
@app.post("/api/query")
async def query(question: str):
    # 直接使用向量化服务
    vector = rag.vectorizer.vectorize_text(question)
    results = rag.storage.search_by_vector(vector)
    return results
```

### 场景2：批量添加知识库
```python
# 批量处理新文档
vectorizer = VectorizerService()
processor = DocumentProcessor()

for pdf_path in pdf_files:
    documents = processor.process_pdf(pdf_path)
    vectors = vectorizer.vectorize_documents(documents)
    storage.batch_add(documents, vectors)
```

### 场景3：模型A/B测试
```python
# 同时使用两个模型
vectorizer_a = VectorizerService("bge-large-zh")
vectorizer_b = VectorizerService("bge-base-zh")

# 对比效果
vector_a = vectorizer_a.vectorize_text(query)
vector_b = vectorizer_b.vectorize_text(query)

results_a = storage.search_by_vector(vector_a)
results_b = storage.search_by_vector(vector_b)
```

## 🤔 当前设计的问题

在 `unified_rag_system.py` 中：
```python
class UnifiedRAGSystem:
    def __init__(self):
        # 向量化功能被嵌入在类内部
        self.embeddings = HuggingFaceEmbeddings(...)  # ❌ 耦合

    def search(self, query):
        # 内部调用，外部无法单独使用向量化
        results = self.vector_store.similarity_search(query)  # ❌ 不透明
```

## 🎯 建议的改进

1. **拆分成独立模块**
   - vectorizer模块：独立的向量化服务
   - document模块：文档处理
   - storage模块：存储管理
   - retrieval模块：检索功能

2. **依赖注入**
   - 各模块通过依赖注入方式组合
   - 便于测试和替换

3. **接口标准化**
   - 定义清晰的接口
   - 支持多种实现

需要我按照这个模块化设计重新实现吗？这样会让系统更灵活、可维护性更好。