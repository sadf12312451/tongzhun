#!/usr/bin/env python3
"""测试解析真实的体检表Excel文件"""

import asyncio
import pandas as pd
from pathlib import Path
import logging
import sys

sys.path.append('/workspace/backend')

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_parse_real_excel():
    """测试解析真实的体检表Excel文件"""

    file_path = "/workspace/backend/uploads/20251112_144713_2025年秋季卓米贝贝 (1).xlsx"

    # 调用解析函数
    from app.api.batch_import import parse_with_ai
    from unittest.mock import MagicMock
    from app.models import User

    # 创建模拟的session和user
    session = MagicMock()
    current_user = User(id="test", username="test", role="admin")

    # 测试解析第一个sheet（不指定sheet）
    print("📋 测试解析第一个sheet（新生）...")
    result = await parse_with_ai(
        file_path=str(file_path),
        file_type="xlsx",
        sheet_name=None,  # 不指定sheet会自动检测多个sheet
        session=session,
        current_user=current_user
    )

    if result.get("has_multiple_sheets"):
        print(f"\n✅ 检测到多个工作表: {len(result.get('sheets', []))} 个")
        for sheet in result.get('sheets', [])[:3]:
            print(f"  - {sheet['name']}: {sheet['rows']} 行")

        # 测试解析指定的sheet
        print("\n📋 测试解析指定的sheet（中一班）...")
        result = await parse_with_ai(
            file_path=str(file_path),
            file_type="xlsx",
            sheet_name="中一班",
            session=session,
            current_user=current_user
        )

    if result.get('children'):
        print(f"\n📊 解析结果:")
        print(f"总数: {result.get('total', 0)}")
        print(f"有效: {result.get('valid', 0)}")
        print(f"建议: {result.get('suggestions', '')}")

        print(f"\n👶 解析到的幼儿 (前5个):")
        for i, child in enumerate(result['children'][:5]):
            print(f"\n  [{i+1}] {child.get('name', '未知')}")
            print(f"      性别: {child.get('gender', '-')}")
            print(f"      生日: {child.get('birthDate', '-')}")
            print(f"      班级: {child.get('className', '-')}")
            if child.get('hasWarning'):
                print(f"      ⚠️ 警告: {child.get('warnings')}")
    else:
        print("❌ 没有解析到任何数据")

if __name__ == "__main__":
    asyncio.run(test_parse_real_excel())