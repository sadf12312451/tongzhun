#!/usr/bin/env python3
"""检查用户上传的真实Excel文件"""

import pandas as pd
from pathlib import Path

file_path = "/workspace/backend/uploads/20251112_144713_2025年秋季卓米贝贝 (1).xlsx"

try:
    # 读取Excel文件
    excel_file = pd.ExcelFile(file_path)
    print(f"📋 Excel文件包含 {len(excel_file.sheet_names)} 个工作表:")
    for sheet in excel_file.sheet_names:
        print(f"  - {sheet}")

    # 读取每个sheet的前几行
    for sheet_name in excel_file.sheet_names[:3]:  # 只看前3个sheet
        print(f"\n🔍 查看工作表: {sheet_name}")
        df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=5)
        print(f"  形状: {df.shape}")
        print(f"  列名: {list(df.columns)}")
        if not df.empty:
            print(f"  前几行数据:")
            print(df.head(3))

except Exception as e:
    print(f"❌ 读取文件失败: {e}")