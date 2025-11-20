#!/usr/bin/env python
"""测试评估提交功能"""

import asyncio
import httpx
import json
from datetime import date

# API 基础 URL
BASE_URL = "http://localhost:8000"

async def test_assessment_submit():
    """测试评估提交功能"""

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

        # 2. 获取第一个幼儿
        print("\n2. 获取幼儿信息...")
        children_resp = await client.get(
            f"{BASE_URL}/api/children",
            headers=headers,
            params={"limit": 1}
        )
        if children_resp.status_code != 200:
            print(f"❌ 获取幼儿失败: {children_resp.text}")
            return

        children_data = children_resp.json()
        if not children_data["items"]:
            print("❌ 没有找到幼儿记录")
            return

        child = children_data["items"][0]
        child_id = child["id"]
        print(f"✅ 获取幼儿: {child['name']} (ID: {child_id})")

        # 3. 创建草稿评估
        print("\n3. 创建草稿评估...")
        assessment_data = {
            "child_id": child_id,
            "assessment_date": str(date.today()),
            "health_score": 4.5,
            "language_score": 4.0,
            "social_score": 4.2,
            "science_score": 3.8,
            "art_score": 4.3,
            "overall_score": 4.16,
            "notes": "测试评估 - 草稿状态",
            "status": "DRAFT"
        }

        create_resp = await client.post(
            f"{BASE_URL}/api/assessments",
            headers=headers,
            json=assessment_data
        )

        if create_resp.status_code not in [200, 201]:
            print(f"❌ 创建评估失败: {create_resp.text}")
            return

        assessment = create_resp.json()
        assessment_id = assessment["id"]
        print(f"✅ 创建草稿评估成功 (ID: {assessment_id}, 状态: {assessment['status']})")

        # 4. 更新为已完成状态
        print("\n4. 提交评估（更新为已完成）...")
        update_data = {
            **assessment_data,
            "status": "COMPLETED",
            "notes": "测试评估 - 已完成状态"
        }

        update_resp = await client.put(
            f"{BASE_URL}/api/assessments/{assessment_id}",
            headers=headers,
            json=update_data
        )

        if update_resp.status_code != 200:
            print(f"❌ 更新评估失败: {update_resp.text}")
            return

        updated = update_resp.json()
        print(f"✅ 评估已提交 (状态: {updated['status']})")

        # 5. 验证最新评估
        print("\n5. 验证最新评估...")
        latest_resp = await client.get(
            f"{BASE_URL}/api/assessments",
            headers=headers,
            params={"child_id": child_id, "limit": 1}
        )

        if latest_resp.status_code != 200:
            print(f"❌ 获取最新评估失败: {latest_resp.text}")
            return

        latest_list = latest_resp.json()
        if latest_list and len(latest_list) > 0:
            latest = latest_list[0]
            print(f"✅ 最新评估验证成功")
            print(f"   - ID: {latest['id']}")
            print(f"   - 状态: {latest['status']}")
            print(f"   - 综合评分: {latest['overall_score']}")
            print(f"   - 备注: {latest['notes']}")
        else:
            print("❌ 未找到评估记录")

        print("\n🎉 评估提交功能测试成功！")

if __name__ == "__main__":
    asyncio.run(test_assessment_submit())