#!/usr/bin/env python3
"""测试多sheet Excel模板生成"""

import requests
import pandas as pd

# 1. 登录获取token
login_response = requests.post(
    "http://localhost:8000/api/auth/login",
    json={"username": "admin", "password": "admin123"}
)

if login_response.status_code == 200:
    token = login_response.json()["access_token"]
    print(f"✅ 登录成功")

    # 2. 下载单sheet模板
    headers = {"Authorization": f"Bearer {token}"}
    single_response = requests.get(
        "http://localhost:8000/api/batch/template",
        headers=headers,
        params={"multi_sheet": False}
    )

    if single_response.status_code == 200:
        with open("/workspace/backend/uploads/template_single.xlsx", "wb") as f:
            f.write(single_response.content)
        print(f"\n📋 单Sheet模板:")
        excel_file = pd.ExcelFile("/workspace/backend/uploads/template_single.xlsx")
        print(f"  Sheet数量: {len(excel_file.sheet_names)}")
        print(f"  Sheet名称: {excel_file.sheet_names}")

    # 3. 下载多sheet模板
    multi_response = requests.get(
        "http://localhost:8000/api/batch/template",
        headers=headers,
        params={"multi_sheet": True}
    )

    if multi_response.status_code == 200:
        with open("/workspace/backend/uploads/template_multi.xlsx", "wb") as f:
            f.write(multi_response.content)
        print(f"\n📋 多Sheet模板:")
        excel_file = pd.ExcelFile("/workspace/backend/uploads/template_multi.xlsx")
        print(f"  Sheet数量: {len(excel_file.sheet_names)}")
        print(f"  Sheet名称: {excel_file.sheet_names}")

        # 查看每个sheet的内容
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel("/workspace/backend/uploads/template_multi.xlsx", sheet_name=sheet_name)
            print(f"\n  {sheet_name}班: {len(df)}条示例数据")
            print(f"    列名: {list(df.columns)}")
else:
    print(f"❌ 登录失败")