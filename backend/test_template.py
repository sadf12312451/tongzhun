#!/usr/bin/env python3
"""测试Excel模板生成"""

import requests
import json

# 1. 登录获取token
login_response = requests.post(
    "http://localhost:8000/api/auth/login",
    json={"username": "admin", "password": "admin123"}
)

if login_response.status_code == 200:
    token = login_response.json()["access_token"]
    print(f"✅ 登录成功，获取到token")

    # 2. 下载模板
    headers = {"Authorization": f"Bearer {token}"}
    template_response = requests.get(
        "http://localhost:8000/api/batch/template",
        headers=headers
    )

    if template_response.status_code == 200:
        # 保存文件
        with open("/workspace/backend/uploads/downloaded_template.xlsx", "wb") as f:
            f.write(template_response.content)
        print(f"✅ 模板下载成功，已保存为 downloaded_template.xlsx")
        print(f"  文件大小: {len(template_response.content)} bytes")
        print(f"  Content-Type: {template_response.headers.get('Content-Type')}")

        # 3. 验证Excel文件
        import pandas as pd
        df = pd.read_excel("/workspace/backend/uploads/downloaded_template.xlsx")
        print(f"\n📋 模板内容:")
        print(f"  列名: {list(df.columns)}")
        print(f"  数据行数: {len(df)}")
        print(f"\n示例数据:")
        print(df)
    else:
        print(f"❌ 下载模板失败: {template_response.status_code}")
else:
    print(f"❌ 登录失败: {login_response.status_code}")