#!/usr/bin/env python3
"""测试完整的批量导入流程"""

import asyncio
import pandas as pd
from pathlib import Path
import logging
import sys

sys.path.append('/workspace/backend')

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_parse_with_ai():
    """测试完整的文件解析流程"""

    # 创建测试Excel文件
    test_data = {
        '姓名': ['张小明', '李小红', '王小刚'],
        '性别': ['男', '女', '男'],
        '出生日期': ['2020-03-15', '2020-05-20', '2019-12-08'],
        '班级': ['大班一班', '大班一班', '大班二班'],
        '联系人': ['张先生', '李女士', '王先生'],
        '联系电话': ['13800138000', '13900139000', '13700137000'],
        '家庭地址': ['北京市朝阳区xxx', '北京市海淀区xxx', '北京市东城区xxx']
    }

    file_path = Path('/workspace/backend/uploads/test_import.xlsx')
    file_path.parent.mkdir(exist_ok=True)

    # 写入Excel
    df = pd.DataFrame(test_data)
    df.to_excel(file_path, index=False)
    print(f"✅ 创建测试文件: {file_path}")

    # 调用解析函数
    from app.api.batch_import import parse_with_ai
    from app.db.database import get_session
    from app.models import User
    from sqlmodel import Session
    from unittest.mock import MagicMock

    # 创建模拟的session和user
    session = MagicMock(spec=Session)
    current_user = User(id="test", username="test", role="admin")

    # 调用解析函数
    result = await parse_with_ai(
        file_path=str(file_path),
        file_type="xlsx",
        sheet_name=None,
        session=session,
        current_user=current_user
    )

    print("\n📊 解析结果:")
    print(f"总数: {result.get('total', 0)}")
    print(f"有效: {result.get('valid', 0)}")
    print(f"建议: {result.get('suggestions', '')}")

    if result.get('children'):
        print(f"\n👶 解析到的幼儿 ({len(result['children'])}个):")
        for i, child in enumerate(result['children'][:5]):
            print(f"\n  [{i+1}] {child.get('name', '未知')}")
            print(f"      性别: {child.get('gender', '-')}")
            print(f"      生日: {child.get('birthDate', '-')}")
            print(f"      班级: {child.get('className', '-')}")
            if child.get('hasError'):
                print(f"      ❌ 错误: {child.get('errors')}")
            if child.get('hasWarning'):
                print(f"      ⚠️ 警告: {child.get('warnings')}")
    else:
        print("❌ 没有解析到任何数据")

if __name__ == "__main__":
    asyncio.run(test_parse_with_ai())