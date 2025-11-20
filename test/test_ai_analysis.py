#!/usr/bin/env python
"""测试AI评估分析功能"""

import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"

async def test_ai_analysis():
    """测试AI评估分析"""

    async with httpx.AsyncClient() as client:
        # 1. 登录
        print("1. 登录系统...")
        login_resp = await client.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "admin", "password": "admin123"}
        )
        if login_resp.status_code != 200:
            print(f"❌ 登录失败: {login_resp.text}")
            return

        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")

        # 2. 测试单个维度分析
        print("\n2. 测试单个维度AI分析...")

        # 测试健康维度
        health_resp = await client.post(
            f"{BASE_URL}/api/ai/analyze-dimension",
            headers=headers,
            json={
                "child_id": 1,
                "dimension": "health",
                "content": "今天户外活动时，小明能连续跳绳20下，平衡木行走稳定，跑步速度很快，表现非常活跃。",
                "age_months": 48
            }
        )

        if health_resp.status_code == 200:
            result = health_resp.json()
            print(f"✅ 健康维度分析成功:")
            print(f"   建议评分: {result['suggested_score']}/5")
            print(f"   理由: {result['reason']}")
        else:
            print(f"❌ 健康维度分析失败: {health_resp.text}")

        # 测试语言维度
        language_resp = await client.post(
            f"{BASE_URL}/api/ai/analyze-dimension",
            headers=headers,
            json={
                "child_id": 1,
                "dimension": "language",
                "content": "能够清晰表达自己的想法，词汇量丰富，喜欢主动与老师和同伴交流。",
                "age_months": 48
            }
        )

        if language_resp.status_code == 200:
            result = language_resp.json()
            print(f"\n✅ 语言维度分析成功:")
            print(f"   建议评分: {result['suggested_score']}/5")
            print(f"   理由: {result['reason']}")
        else:
            print(f"❌ 语言维度分析失败: {language_resp.text}")

        # 3. 测试基于日常记录的整体分析
        print("\n3. 测试基于日常记录的整体分析...")

        overall_resp = await client.post(
            f"{BASE_URL}/api/ai/analyze-from-records",
            headers=headers,
            json={
                "child_id": 1,
                "period": "1month"
            }
        )

        if overall_resp.status_code == 200:
            result = overall_resp.json()
            print(f"✅ 整体分析成功:")
            print(f"   分析记录数: {result['records_count']}条")
            print(f"   各维度建议评分:")
            for dim, score in result['scores'].items():
                print(f"     - {dim}: {score}/5")
            print(f"   分析摘要: {result['summary']}")
            print(f"   置信度: {result['confidence']}")
        else:
            print(f"❌ 整体分析失败: {overall_resp.text}")

        print("\n🎉 AI评估分析功能测试完成！")

if __name__ == "__main__":
    asyncio.run(test_ai_analysis())