#!/usr/bin/env python
"""验证评估数据加载是否正常"""

import httpx
import json

BASE_URL = "http://localhost:8000"

# 1. 登录
login_resp = httpx.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "admin", "password": "admin123"}
)
token = login_resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 2. 获取幼儿列表（批量包含最新评估）
print("获取幼儿列表（包含最新评估）...")
children_resp = httpx.get(
    f"{BASE_URL}/api/children",
    headers=headers,
    params={"limit": 5}
)

data = children_resp.json()
print(f"总共找到 {data['total']} 个幼儿\n")

# 3. 批量获取评估数据
if data['items']:
    child_ids = [child['id'] for child in data['items']]
    print(f"批量获取 {len(child_ids)} 个幼儿的最新评估...")

    batch_resp = httpx.post(
        f"{BASE_URL}/api/assessments/batch/latest",
        headers=headers,
        json=child_ids
    )

    assessments = batch_resp.json()

    print("\n评估数据汇总：")
    print("-" * 60)
    for child in data['items']:
        child_id = child['id']
        assessment = assessments.get(str(child_id))

        print(f"幼儿: {child['name']} (ID: {child_id})")
        if assessment:
            print(f"  ✅ 有评估记录")
            print(f"     - 状态: {assessment['status']}")
            print(f"     - 综合评分: {assessment.get('overall_score', 'N/A')}")
            print(f"     - 评估日期: {assessment['assessment_date']}")
        else:
            print(f"  ❌ 暂无评估记录")
        print()