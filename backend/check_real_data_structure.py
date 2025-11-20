#!/usr/bin/env python3
"""检查真实Excel文件的实际数据结构"""

import pandas as pd
from pathlib import Path

file_path = "/workspace/backend/uploads/20251112_144713_2025年秋季卓米贝贝 (1).xlsx"

try:
    # 读取第一个sheet，跳过前几行
    sheet_name = "中一班"

    # 尝试从第4行开始读取（索引3）
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=3)

    print(f"📋 读取工作表: {sheet_name}")
    print(f"  形状: {df.shape}")
    print(f"  列名: {list(df.columns)[:10]}...")  # 只显示前10个列名

    # 清理列名
    df.columns = [str(col).strip() for col in df.columns]

    print(f"\n  清理后的列名: {list(df.columns)[:10]}...")

    # 删除全为空的行
    df = df.dropna(how='all')

    print(f"\n  删除空行后形状: {df.shape}")

    if not df.empty:
        print(f"\n  前3行数据（只显示关键列）:")
        # 只显示关键列
        key_cols = []
        for col in df.columns:
            if any(key in str(col) for key in ['姓名', '性别', '年龄', '出生']):
                key_cols.append(col)

        if key_cols:
            print(df[key_cols].head(3))
        else:
            print("没有找到关键列，显示前5列:")
            print(df.iloc[:3, :5])

except Exception as e:
    print(f"❌ 读取文件失败: {e}")
    import traceback
    traceback.print_exc()