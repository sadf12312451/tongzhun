#!/usr/bin/env python3
"""
快速验证模块化RAG系统结构
只测试导入和基本结构，不下载模型
"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))


def test_imports():
    """测试所有模块是否可以正常导入"""
    print("=" * 60)
    print("🧪 模块化RAG系统导入测试")
    print("=" * 60)

    tests = []

    # 1. 测试向量化模块
    print("\n1️⃣ 测试向量化模块导入...")
    try:
        from app.rag.vectorizer import (
            BaseVectorizer,
            EmbeddingService,
            get_embedding_service,
            ModelLibrary,
            ModelConfig
        )
        print("  ✅ vectorizer 模块导入成���")
        tests.append(("vectorizer", True))
    except Exception as e:
        print(f"  ❌ vectorizer 模块导入失败: {e}")
        tests.append(("vectorizer", False))

    # 2. 测试文档处理模块
    print("\n2️⃣ 测试文档处理模块导入...")
    try:
        from app.rag.document import (
            DocumentProcessor,
            PDFProcessor,
            TextProcessor,
            DocumentProcessorFactory,
            TextSplitter,
            ChineseTextSplitter,
            SmartTextSplitter,
            DocumentSplitter
        )
        print("  ✅ document 模块导入成功")
        tests.append(("document", True))
    except Exception as e:
        print(f"  ❌ document 模块导入失败: {e}")
        tests.append(("document", False))

    # 3. 测试存储模块
    print("\n3️⃣ 测试存储模块导入...")
    try:
        from app.rag.storage import (
            VectorDatabase,
            DocumentRegistry,
            DocumentRecord,
            DocumentStatus
        )
        print("  ✅ storage 模块导入成功")
        tests.append(("storage", True))
    except Exception as e:
        print(f"  ❌ storage 模块导入失败: {e}")
        tests.append(("storage", False))

    # 4. 测试检索模块
    print("\n4️⃣ 测试检索模块导入...")
    try:
        from app.rag.retrieval import (
            Searcher,
            HybridSearcher,
            MultiLevelSearcher,
            Reranker,
            ScoreReranker,
            MetadataReranker,
            CrossEncoderReranker,
            CombinedReranker
        )
        print("  ✅ retrieval 模块导入成功")
        tests.append(("retrieval", True))
    except Exception as e:
        print(f"  ❌ retrieval 模块导入失败: {e}")
        tests.append(("retrieval", False))

    # 5. 测试主系统模块
    print("\n5️⃣ 测试主系统模块导入...")
    try:
        from app.rag import (
            UnifiedRAGSystem,
            create_rag_system,
            EmbeddingService,
            get_embedding_service
        )
        print("  ✅ 主系统模块导入成功")
        tests.append(("main", True))
    except Exception as e:
        print(f"  ❌ 主系统模块导入失败: {e}")
        tests.append(("main", False))

    # 6. 测试模型库
    print("\n6️⃣ 测试模型库...")
    try:
        from app.rag.vectorizer import ModelLibrary
        models = ModelLibrary.list_models()
        print(f"  ✅ 模型库可用，包含 {len(models)} 个预定义模型:")
        for name, config in models.items():
            print(f"     - {name}: {config.dimension}维")
        tests.append(("model_library", True))
    except Exception as e:
        print(f"  ❌ 模型库测试失败: {e}")
        tests.append(("model_library", False))

    # 总结
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)

    all_pass = all(result for _, result in tests)

    for module, result in tests:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {module}: {status}")

    if all_pass:
        print("\n🎉 所有导入测试通过！模块化重构成功！")
        print("\n下一步建议:")
        print("  1. 运行完整测试 (test_modular_rag.py)")
        print("  2. 开始AI模型训练")
        print("  3. 开发前端界面")
    else:
        print("\n⚠️ 部分模块导入失败，请检查问题")

    return all_pass


def test_structure():
    """测试文件结构是否正确"""
    print("\n" + "=" * 60)
    print("📁 文件结构验证")
    print("=" * 60)

    expected_files = {
        "vectorizer": [
            "app/rag/vectorizer/__init__.py",
            "app/rag/vectorizer/base.py",
            "app/rag/vectorizer/embeddings.py",
            "app/rag/vectorizer/models.py"
        ],
        "document": [
            "app/rag/document/__init__.py",
            "app/rag/document/processor.py",
            "app/rag/document/splitter.py"
        ],
        "storage": [
            "app/rag/storage/__init__.py",
            "app/rag/storage/vector_db.py",
            "app/rag/storage/registry.py"
        ],
        "retrieval": [
            "app/rag/retrieval/__init__.py",
            "app/rag/retrieval/searcher.py",
            "app/rag/retrieval/reranker.py"
        ],
        "main": [
            "app/rag/__init__.py",
            "app/rag/rag_system.py"
        ]
    }

    all_exist = True
    for module, files in expected_files.items():
        print(f"\n  {module} 模块:")
        for file_path in files:
            full_path = os.path.join("/workspace/backend", file_path)
            if os.path.exists(full_path):
                print(f"    ✅ {file_path}")
            else:
                print(f"    ❌ {file_path} (不存在)")
                all_exist = False

    if all_exist:
        print("\n✅ 文件结构完整正确")
    else:
        print("\n❌ 文件结构不完整")

    return all_exist


if __name__ == "__main__":
    # 测试文件结构
    structure_ok = test_structure()

    # 测试模块导入
    imports_ok = test_imports()

    # 最终结果
    print("\n" + "=" * 60)
    if structure_ok and imports_ok:
        print("✨ 模块化RAG系统结构验证成功！")
        print("\n系统已经成功重构为模块化架构：")
        print("""
app/rag/
├── vectorizer/     # 向量化服务（独立可复用）
├── document/       # 文档处理
├── storage/        # 存储管理
├── retrieval/      # 搜索与重排序
└── rag_system.py   # 统一系统集成
        """)
        print("\n现在可以:")
        print("1. 运行完整功能测试")
        print("2. 开始迁移学习模型训练")
        print("3. 开发前端界面")
    else:
        print("⚠️ 验证失败，请检查错误信息")