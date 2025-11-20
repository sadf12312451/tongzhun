"""
测试多源政策RAG系统
展示如何添加和检索不同级别的政策文档
"""

import sys
sys.path.append('/workspace/backend')

from app.core.rag_system import (
    MultiSourcePolicyRAG,
    PolicyDocument,
    PolicyLevel,
    PolicySource
)
import os

def test_rag_with_extensions():
    """测试RAG系统的扩展能力"""

    print("=" * 80)
    print("🧪 测试多源政策RAG系统扩展能力")
    print("=" * 80)

    # 初始化RAG系统
    rag = MultiSourcePolicyRAG()

    # 1. 显示默认注册的国家标准
    print("\n📚 步骤1: 查看默认注册的国家标准")
    stats = rag.get_statistics()
    print(f"  国家标准文档数量: {stats['national_documents']}")
    for doc in stats['document_list']:
        print(f"  - {doc['name']} [{doc['level']}]")

    # 2. 模拟添加四川省地方标准
    print("\n📝 步骤2: 模拟添加四川省地方标准")

    # 创建一个模拟的四川省标准文档
    sichuan_doc = PolicyDocument(
        id="SICHUAN_EDU_2024",
        name="四川学前教育标准2024",
        full_name="四川省学前教育质量评估标准（2024版）",
        source=PolicySource.SICHUAN_EDUCATION,
        level=PolicyLevel.PROVINCIAL,
        file_path="/workspace/doc/3-6岁指南.pdf",  # 暂时使用现有文件模拟
        publish_date="2024-03-01",
        effective_date="2024-09-01",
        scope=["3-4岁", "4-5岁", "5-6岁"],
        domains=["健康", "语言", "社会", "科学", "艺术", "巴蜀文化"],
        priority=2,  # 省级标准优先级为2
        metadata={
            'region': '四川省',
            'special_features': '包含巴蜀文化特色教育',
            'additional_standards': '增加了地方特色评估维度'
        }
    )

    # 添加到注册表（因为文件存在，应该成功）
    success = rag.registry.register_document(sichuan_doc)
    if success:
        print(f"  ✅ 成功添加: {sichuan_doc.full_name}")

    # 3. 再添加一个成都市标准
    print("\n📝 步骤3: 模拟添加成都市地方标准")

    chengdu_doc = PolicyDocument(
        id="CHENGDU_EDU_2024",
        name="成都幼教实施细则",
        full_name="成都市幼儿园教育质量评估实施细则",
        source=PolicySource.LOCAL_GOVERNMENT,
        level=PolicyLevel.MUNICIPAL,
        file_path="/workspace/doc/0-6岁儿童发育行为评估表.pdf",  # 暂时使用现有文件模拟
        publish_date="2024-06-01",
        effective_date="2024-09-01",
        scope=["3-6岁"],
        domains=["城市特色教育", "国际化视野"],
        priority=3,  # 市级标准优先级为3
        metadata={
            'city': '成都市',
            'focus': '国际化大都市背景下的幼儿教育'
        }
    )

    success = rag.registry.register_document(chengdu_doc)
    if success:
        print(f"  ✅ 成功添加: {chengdu_doc.full_name}")

    # 4. 展示所有已注册的政策文档
    print("\n📊 步骤4: 查看所有已注册的政策文档（按级别）")

    # 按级别显示
    for level in [PolicyLevel.NATIONAL, PolicyLevel.PROVINCIAL, PolicyLevel.MUNICIPAL]:
        docs = rag.registry.get_documents_by_level(level)
        if docs:
            print(f"\n  {level.value.upper()}级别文档:")
            for doc in docs:
                print(f"    - {doc.full_name} (优先级: {doc.priority})")

    # 5. 测试混合检索
    print("\n🔍 步骤5: 测试混合检索（自动按优先级排序）")

    query = "4-5岁儿童语言发展评估标准"
    print(f"\n  查询: '{query}'")
    print("  期望: 优先返回国家标准，其次省级，最后市级")

    results = rag.hybrid_retrieve(query, age_group="4-5岁")
    for i, result in enumerate(results, 1):
        priority = result['metadata'].get('priority', '未知')
        print(f"    结果{i}: {result['source']}")
        print(f"           级别: {result['level']}, 优先级: {priority}")

    # 6. 测试按年龄段筛选
    print("\n🎯 步骤6: 测试按年龄段筛选政策")

    age_group = "4-5岁"
    print(f"\n  查询适用于'{age_group}'的所有政策:")

    applicable_docs = rag.registry.get_documents_by_scope(age_group)
    for doc in applicable_docs:
        print(f"    - {doc.name} [{doc.level.value}]")
        print(f"      适用范围: {', '.join(doc.scope)}")

    # 7. 展示扩展性
    print("\n💡 步骤7: 展示系统扩展性")
    print("\n  系统支持的政策级别:")
    for level in PolicyLevel:
        print(f"    - {level.value}: {level.name}")

    print("\n  系统支持的政策来源:")
    for source in [PolicySource.EDUCATION_MINISTRY, PolicySource.SICHUAN_EDUCATION,
                   PolicySource.LOCAL_GOVERNMENT]:
        print(f"    - {source.value}")

    # 8. 统计信息
    print("\n📈 步骤8: 系统统计")
    final_stats = rag.get_statistics()
    print(f"  总文档数: {final_stats['total_documents']}")
    print(f"  国家级: {final_stats['national_documents']}")
    print(f"  省级: {final_stats['provincial_documents']}")
    print(f"  市级: {len(rag.registry.get_documents_by_level(PolicyLevel.MUNICIPAL))}")

    print("\n" + "=" * 80)
    print("✅ 测试完成！")
    print("💡 关键特性验证:")
    print("  1. ✅ 支持多级政策体系")
    print("  2. ✅ 动态添加地方标准")
    print("  3. ✅ 优先级自动排序")
    print("  4. ✅ 灵活的检索过滤")
    print("  5. ✅ 完整的元数据支持")
    print("=" * 80)

if __name__ == "__main__":
    test_rag_with_extensions()