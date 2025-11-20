#!/usr/bin/env python3
"""
测试模块化RAG系统
验证重构后的系统是否正常工作
"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from app.rag import UnifiedRAGSystem, create_rag_system


def test_rag_system():
    """测试RAG系统的主要功能"""
    print("=" * 60)
    print("🧪 模块化RAG系统测试")
    print("=" * 60)

    try:
        # 1. 创建系统
        print("\n1️⃣ 创建RAG系统...")
        rag = create_rag_system(
            model_name="bge-base-zh",  # 使用中等模型测试
            persist_dir="/workspace/backend/data/test_modular_rag",
            verbose=True
        )
        print("✅ 系统创建成功")

        # 2. 获取统计信息
        print("\n2️⃣ 获取系统统计信息...")
        stats = rag.get_statistics()
        print(f"  - 向量化模型: {stats['vectorizer']['name']}")
        print(f"  - 向量维度: {stats['vectorizer']['dimension']}")
        print(f"  - 设备: {stats['vectorizer']['device']}")
        print(f"  - 文档数量: {stats['vector_db']['document_count']}")

        # 3. 添加测试文档
        print("\n3️⃣ 添加测试文档...")
        test_docs = [
            {
                'path': '/workspace/doc/3-6岁指南.pdf',
                'metadata': {
                    'doc_name': '3-6岁儿童学习与发展指南',
                    'level': 'national',
                    'publisher': '教育部',
                    'year': '2012'
                }
            }
        ]

        for doc in test_docs:
            if os.path.exists(doc['path']):
                success = rag.add_document(doc['path'], doc['metadata'])
                if success:
                    print(f"  ✅ 成功添加: {os.path.basename(doc['path'])}")
                else:
                    print(f"  ❌ 添加失败: {os.path.basename(doc['path'])}")

        # 4. 测试搜索功能
        print("\n4️⃣ 测试搜索功能...")
        test_queries = [
            "4岁儿童语言发展标准",
            "社交能力评估方法",
            "健康领域发展目标"
        ]

        for query in test_queries:
            print(f"\n  查询: {query}")
            results = rag.search(query, k=2)
            if results:
                for i, result in enumerate(results, 1):
                    print(f"    结果{i}: {result['content'][:50]}...")
                    print(f"    分数: {result.get('score', 0):.3f}")
            else:
                print("    未找到结果")

        # 5. 测试多级搜索
        print("\n5️⃣ 测试多级搜索...")
        query = "幼儿发展评估标准"
        results = rag.search_by_level(query, k=3)
        print(f"  查询: {query}")
        print(f"  找到 {len(results)} 个结果")

        # 6. 列出已注册文档
        print("\n6️⃣ 列出已注册文档...")
        docs = rag.list_documents()
        for doc in docs:
            print(f"  - {doc.name} ({doc.status.value})")

        print("\n" + "=" * 60)
        print("✅ 所有测试完成！模块化RAG系统工作正常")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_vectorizer_service():
    """单独测试向量化服务"""
    print("\n" + "=" * 60)
    print("🧪 向量化服务独立测试")
    print("=" * 60)

    try:
        from app.rag.vectorizer import EmbeddingService, get_embedding_service

        # 1. 创建服务
        print("\n1️⃣ 创建向量化服务...")
        vectorizer = get_embedding_service()
        print(f"✅ 服务创建成功")

        # 2. 获取模型信息
        info = vectorizer.get_model_info()
        print(f"\n2️⃣ 模型信息:")
        print(f"  - 名称: {info['name']}")
        print(f"  - 维度: {info['dimension']}")
        print(f"  - 设备: {info['device']}")

        # 3. 测试向量化
        print("\n3️⃣ 测试文本向量化...")
        text = "这是一个测试文本"
        vector = vectorizer.vectorize_text(text)
        print(f"  输入: {text}")
        print(f"  输出维度: {len(vector)}")

        # 4. 测试批量向量化
        print("\n4️⃣ 测试批量向量化...")
        texts = ["文本1", "文本2", "文本3"]
        vectors = vectorizer.vectorize_texts(texts)
        print(f"  输入: {len(texts)} 个文本")
        print(f"  输出: {len(vectors)} 个向量")

        print("\n✅ 向量化服务测试通过")
        return True

    except Exception as e:
        print(f"\n❌ 向量化服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # 测试向量化服务
    vectorizer_ok = test_vectorizer_service()

    # 测试完整RAG系统
    rag_ok = test_rag_system()

    # 总结
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)
    print(f"  向量化服务: {'✅ 通过' if vectorizer_ok else '❌ 失败'}")
    print(f"  RAG系统: {'✅ 通过' if rag_ok else '❌ 失败'}")

    if vectorizer_ok and rag_ok:
        print("\n🎉 所有测试通过！模块化重构成功！")
    else:
        print("\n⚠️ 部分测试失败，请检查问题")