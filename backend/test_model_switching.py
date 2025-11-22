"""
测试 DeepSeek 智能模型切换功能
"""
import asyncio
import sys
import os

# 添加路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.deepseek_service import DeepSeekService

async def test_model_selection():
    """测试模型选择逻辑"""
    service = DeepSeekService()

    print("=" * 60)
    print("DeepSeek 智能模型切换测试")
    print("=" * 60)

    # 测试场景1：简单问题 - 应该使用快速模型
    print("\n📝 测试场景1：简单查询")
    model1 = service._select_model(
        analysis_type="single",
        content="今天孩子很开心",
        records_count=1
    )
    print(f"选择的模型: {model1}")
    assert model1 == service.MODEL_FAST, "简单场景应该使用快速模型"
    print("✅ 通过")

    # 测试场景2：检测到异常关键词 - 应该使用推理模型
    print("\n📝 测试场景2：异常检测")
    model2 = service._select_model(
        analysis_type="single",
        content="孩子今天有困难，表现异常",
        records_count=1
    )
    print(f"选择的模型: {model2}")
    assert model2 == service.MODEL_REASONING, "检测到异常应该使用推理模型"
    print("✅ 通过")

    # 测试场景3：整体评估且记录数较多 - 应该使用推理模型
    print("\n📝 测试场景3：整体评估（多条记录）")
    model3 = service._select_model(
        analysis_type="overall",
        content="",
        records_count=8
    )
    print(f"选择的模型: {model3}")
    assert model3 == service.MODEL_REASONING, "多条记录整体评估应该使用推理模型"
    print("✅ 通过")

    # 测试场景4：报告生成 - 应该使用推理模型
    print("\n📝 测试场景4：报告生成")
    model4 = service._select_model(
        analysis_type="report",
        content="",
        records_count=1
    )
    print(f"选择的模型: {model4}")
    assert model4 == service.MODEL_REASONING, "报告生成应该使用推理模型"
    print("✅ 通过")

    # 测试场景5：强制使用推理模型
    print("\n📝 测试场景5：强制推理模式")
    model5 = service._select_model(
        analysis_type="single",
        content="简单内容",
        records_count=1,
        force_reasoning=True
    )
    print(f"选择的模型: {model5}")
    assert model5 == service.MODEL_REASONING, "强制推理应该使用推理模型"
    print("✅ 通过")

    # 测试场景6：记录数较少的整体评估 - 应该使用快速模型
    print("\n📝 测试场景6：整体评估（少量记录）")
    model6 = service._select_model(
        analysis_type="overall",
        content="",
        records_count=3
    )
    print(f"选择的模型: {model6}")
    assert model6 == service.MODEL_FAST, "少量记录应该使用快速模型"
    print("✅ 通过")

    print("\n" + "=" * 60)
    print("✅ 所有测试通过！")
    print("=" * 60)

    # 显示模型配置
    print(f"\n模型配置:")
    print(f"  快速模型: {service.MODEL_FAST}")
    print(f"  推理模型: {service.MODEL_REASONING}")
    print(f"  异常分数阈值: {service.anomaly_score_threshold}")
    print(f"  深度分析记录数阈值: {service.deep_analysis_record_count}")
    print(f"  API密钥数量: {len(service.api_keys)}")

async def test_actual_api_call():
    """测试实际的API调用（可选）"""
    print("\n" + "=" * 60)
    print("实际API调用测试（跳过 - 避免消耗配额）")
    print("=" * 60)
    print("如需测试实际API调用，请取消注释以下代码:")
    print("""
    service = DeepSeekService()

    # 测试快速模型
    result1 = await service.analyze_dimension(
        dimension="health",
        content="孩子今天很活跃，跑跳都很好",
        age_months=48
    )
    print(f"快速模型结果: {result1}")

    # 测试推理模型
    result2 = await service.analyze_dimension(
        dimension="health",
        content="孩子运动时出现困难，需要帮助",
        age_months=48,
        force_reasoning=True
    )
    print(f"推理模型结果: {result2}")
    """)

if __name__ == "__main__":
    print("\n🚀 开始测试 DeepSeek 智能模型切换功能...\n")

    # 运行测试
    asyncio.run(test_model_selection())
    asyncio.run(test_actual_api_call())

    print("\n✨ 测试完成！\n")
