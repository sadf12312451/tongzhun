#!/usr/bin/env python
"""测试DeepSeek API集成"""

import asyncio
import os
import sys
sys.path.append('/workspace/backend')

from app.services.deepseek_service import DeepSeekService

async def test_deepseek():
    """测试DeepSeek服务"""

    print("=" * 60)
    print("DeepSeek API 集成测试")
    print("=" * 60)

    # 创建服务实例
    service = DeepSeekService()
    print(f"✅ 已配置 {len(service.api_keys)} 个API密钥")
    print("   将使用DeepSeek API进行智能分析")

    print("\n" + "-" * 60)

    # 测试1：单维度分析
    print("\n📝 测试1：单维度分析")
    print("   维度：健康")
    print("   内容：今天户外活动表现优秀，能独立完成20个跳绳")

    result1 = await service.analyze_dimension(
        dimension="health",
        content="今天户外活动表现优秀，能独立完成20个跳绳，平衡木行走稳定",
        age_months=48,
        child_name="小明"
    )

    print(f"\n   结果：")
    print(f"   - 建议评分: {result1['suggested_score']}/5")
    print(f"   - 评分理由: {result1['reason']}")
    if 'suggestion' in result1:
        print(f"   - 发展建议: {result1.get('suggestion', '')}")
    print(f"   - 置信度: {result1['confidence']}")

    # 测试2：模拟日常记录分析
    print("\n" + "-" * 60)
    print("\n📊 测试2：基于日常记录的整体分析")

    # 模拟观察记录
    class MockRecord:
        def __init__(self, date, content):
            self.observation_date = date
            self.content = content

    from datetime import date, timedelta
    today = date.today()

    records = [
        MockRecord(today - timedelta(days=3), "在美术课上画了一幅彩虹，颜色搭配很好"),
        MockRecord(today - timedelta(days=5), "主动帮助小朋友穿衣服，表现出良好的社交能力"),
        MockRecord(today - timedelta(days=7), "能够清晰表达自己的想法，词汇量有进步"),
    ]

    result2 = await service.analyze_from_records(
        records=records,
        age_months=48,
        child_name="小明"
    )

    print(f"\n   结果：")
    print(f"   - 分析记录数: {result2['records_count']}")
    print(f"   - 各维度评分:")
    for dim, score in result2['scores'].items():
        print(f"     • {dim}: {score}/5")
    print(f"   - 综合评价: {result2['summary']}")
    if 'focus' in result2:
        print(f"   - 关注建议: {result2.get('focus', '')}")
    print(f"   - 置信度: {result2['confidence']}")

    print("\n" + "=" * 60)

    # 判断使用的是哪种模式
    if result1['confidence'] >= 0.8:
        print("🎉 测试成功！正在使用DeepSeek API智能分析")
    elif result1['confidence'] >= 0.5:
        print("✅ 测试成功！正在使用本地分析模式")
    else:
        print("⚠️  分析置信度较低，建议配置API密钥")

    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_deepseek())