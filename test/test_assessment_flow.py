#!/usr/bin/env python
"""测试评估加载和AI分析功能"""

import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"

async def test_assessment_flow():
    """测试评估流程"""

    async with httpx.AsyncClient() as client:
        # 1. 登录
        print("1. 登录系统...")
        login_resp = await client.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "admin", "password": "admin123"}
        )
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")

        # 2. 获取最新的评估
        print("\n2. 获取最新评估...")
        assessments_resp = await client.get(
            f"{BASE_URL}/api/assessments",
            headers=headers,
            params={"limit": 1}
        )

        if assessments_resp.status_code != 200:
            print(f"❌ 获取评估失败: {assessments_resp.text}")
            return

        assessments = assessments_resp.json()
        if not assessments:
            print("❌ 没有找到评估记录")
            return

        latest = assessments[0]
        assessment_id = latest["id"]
        print(f"✅ 找到最新评估: ID={assessment_id}, Child ID={latest.get('child_id')}")

        # 3. 获取评估详情
        print(f"\n3. 获取评估详情 (ID: {assessment_id})...")
        detail_resp = await client.get(
            f"{BASE_URL}/api/assessments/{assessment_id}",
            headers=headers
        )

        if detail_resp.status_code == 200:
            detail = detail_resp.json()
            print(f"✅ 评估详情:")
            print(f"   - Child ID: {detail.get('child_id')}")
            print(f"   - Date: {detail.get('assessment_date')}")
            print(f"   - Status: {detail.get('status')}")
            print(f"   - Health Score: {detail.get('health_score')}")
            child_id = detail.get('child_id')
        else:
            print(f"❌ 获取评估详情失败: {detail_resp.text}")
            return

        # 4. 获取幼儿信息
        if child_id:
            print(f"\n4. 获取幼儿信息 (ID: {child_id})...")
            child_resp = await client.get(
                f"{BASE_URL}/api/children/{child_id}",
                headers=headers
            )

            if child_resp.status_code == 200:
                child = child_resp.json()
                print(f"✅ 幼儿信息:")
                print(f"   - Name: {child.get('name')}")
                print(f"   - Age Months: {child.get('age_months')}")
            else:
                print(f"❌ 获取幼儿信息失败: {child_resp.text}")

        print("\n🎉 评估加载流程测试完成！")

if __name__ == "__main__":
    asyncio.run(test_assessment_flow())