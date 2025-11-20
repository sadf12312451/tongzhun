#!/usr/bin/env python3
"""测试AI解析功能"""

import asyncio
import pandas as pd
from pathlib import Path
import logging
import sys

sys.path.append('/workspace/backend')

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_ai_parse():
    """测试AI解析功能"""

    from app.services.deepseek_service import deepseek_service
    import httpx
    import json

    # 创建测试数据
    test_data = pd.DataFrame({
        '姓名': ['张小明', '李小红'],
        '性别': ['男', '女'],
        '出生日期': ['2020-03-15', '2020-05-20'],
        '班级': ['大班一班', '大班一班']
    })

    sample_data = test_data.to_string()
    print("📋 测试数据:")
    print(sample_data)
    print("=" * 50)

    # 构建提示词
    prompt = f"""
请分析以下表格数据，提取幼儿信息并返回JSON格式。

表格数据：
{sample_data}

请识别表格中的列名，并返回以下JSON格式：

{{
    "columns_mapping": {{
        "姓名列": "实际的姓名列名",
        "性别列": "实际的性别列名",
        "出生日期列": "实际的出生日期列名",
        "班级列": "实际的班级列名（如果有）"
    }},
    "suggestions": "数据质量建议"
}}

请只返回JSON格式，不要添加其他说明。
"""

    # 调用AI
    print("🤖 调用DeepSeek AI...")
    api_key = deepseek_service._get_next_api_key()
    print(f"使用API Key: {api_key[:20]}...")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{deepseek_service.api_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": deepseek_service.model,
                    "messages": [
                        {"role": "system", "content": "你是一位数据分析专家，擅长从表格中提取和清洗数据。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 2000
                }
            )

            print(f"响应状态码: {response.status_code}")

            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"]
                print(f"\n✅ AI响应内容:")
                print(ai_response)

                # 尝试解析JSON
                import re
                json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
                if json_match:
                    ai_data = json.loads(json_match.group())
                    print(f"\n📊 解析结果:")
                    print(json.dumps(ai_data, indent=2, ensure_ascii=False))
                else:
                    print("❌ 无法从响应中提取JSON")
            else:
                print(f"❌ API调用失败: {response.status_code}")
                print(response.text)

    except Exception as e:
        print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    asyncio.run(test_ai_parse())