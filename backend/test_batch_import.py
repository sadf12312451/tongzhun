#!/usr/bin/env python3
"""测试批量导入功能"""

import pandas as pd
import requests
import json
from pathlib import Path

# 创建测试Excel文件
def create_test_excel():
    """创建包含多个sheet的测试Excel文件"""

    # 创建第一个sheet数据
    data_class1 = {
        '姓名': ['张小明', '李小红', '王小刚'],
        '性别': ['男', '女', '男'],
        '出生日期': ['2020-03-15', '2020-05-20', '2019-12-08'],
        '联系人': ['张先生', '李女士', '王先生'],
        '联系电话': ['13800138000', '13900139000', '13700137000'],
        '家庭地址': ['北京市朝阳区xxx', '北京市海淀区xxx', '北京市东城区xxx']
    }

    # 创建第二个sheet数据
    data_class2 = {
        '姓名': ['赵小美', '钱小强', '孙小丽'],
        '性别': ['女', '男', '女'],
        '出生日期': ['2020-01-15', '2020-04-10', '2019-11-25'],
        '联系人': ['赵女士', '钱先生', '孙女士'],
        '联系电话': ['13600136000', '13500135000', '13400134000'],
        '家庭地址': ['北京市西城区xxx', '北京市丰台区xxx', '北京市石景山区xxx']
    }

    # 写入Excel文件
    file_path = Path('/workspace/backend/uploads/test_multi_sheet.xlsx')
    file_path.parent.mkdir(exist_ok=True)

    with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
        pd.DataFrame(data_class1).to_excel(writer, sheet_name='大班一班', index=False)
        pd.DataFrame(data_class2).to_excel(writer, sheet_name='大班二班', index=False)

    print(f"✅ 创建测试文件: {file_path}")
    return str(file_path)

# 测试文件解析
def test_parse_file(file_path):
    """测试文件解析（不调用AI）"""
    import sys
    sys.path.append('/workspace/backend')

    from app.api.batch_import import fallback_parse

    # 读取第一个sheet
    df = pd.read_excel(file_path, sheet_name=0)
    df = df.fillna("")

    result = fallback_parse(df)

    print("\n📋 解析结果:")
    print(f"- 总数: {result['total']}")
    print(f"- 有效: {result['valid']}")

    for i, child in enumerate(result['children'][:3]):
        print(f"\n幼儿 {i+1}:")
        print(f"  姓名: {child.get('name')}")
        print(f"  性别: {child.get('gender')}")
        print(f"  出生日期: {child.get('birthDate')}")
        if child.get('hasError'):
            print(f"  ❌ 错误: {child.get('errors')}")
        if child.get('hasWarning'):
            print(f"  ⚠️ 警告: {child.get('warnings')}")

# 主函数
def main():
    print("🧪 测试批量导入功能")
    print("=" * 50)

    # 创建测试文件
    file_path = create_test_excel()

    # 测试解析
    test_parse_file(file_path)

    print("\n✅ 测试完成!")

if __name__ == "__main__":
    main()