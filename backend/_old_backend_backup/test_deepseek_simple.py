#!/usr/bin/env python
"""
简单的 DeepSeek API 测试
验证基本的 LLM 功能
"""

import sys
sys.path.append("/workspace/backend")

from openai import OpenAI
import json

def test_deepseek_basic():
    """测试 DeepSeek 基本功能"""
    print("="*60)
    print("🚀 DeepSeek API 基本测试")
    print("="*60)

    # 使用您提供的 API 密钥
    api_key = "sk-2f6a14e4b8f44dc892e753130b241acf"

    print(f"\n✅ 使用 API Key: {api_key[:10]}...{api_key[-4:]}")

    # 创建客户端
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    print("✅ OpenAI 客户端创建成功")

    # 测试文本提取
    print("\n📝 测试1: 文本信息提取")
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "system",
                "content": "你是一个专业的文本信息提取助手。从教师评价中提取幼儿各领域评分（0-5分）。返回JSON格式。"
            },
            {
                "role": "user",
                "content": """
                小明本月表现良好：
                - 健康方面积极参加运动，体能优秀，4.5分
                - 语言表达流畅，词汇丰富，4.2分
                - 社交能力一般，需要加强，3.0分
                - 科学探索兴趣浓厚，4.0分
                - 艺术表现平平，3.5分

                返回JSON格式：{"health_score": ..., "language_score": ..., "social_score": ..., "science_score": ..., "art_score": ...}
                """
            }
        ],
        max_tokens=200,
        temperature=0.1
    )

    result = response.choices[0].message.content
    print(f"响应: {result}")

    try:
        scores = json.loads(result)
        print("✅ 成功提取评分:")
        for key, value in scores.items():
            print(f"   {key}: {value}")
    except:
        print("⚠️ JSON 解析失败，但 API 调用成功")

    # 测试幼儿发展分析
    print("\n🤖 测试2: 幼儿发展分析")
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "system",
                "content": "你是一位幼儿教育专家，根据评分分析幼儿发展状况。"
            },
            {
                "role": "user",
                "content": """
                幼儿：小红，女，5岁
                健康：4.5分，语言：4.0分，社会：3.5分，科学：3.8分，艺术：3.2分

                请给出简短的发展评价（50字以内）
                """
            }
        ],
        max_tokens=100,
        temperature=0.7
    )

    analysis = response.choices[0].message.content
    print(f"分析结果: {analysis}")

    print("\n✨ 所有测试完成！DeepSeek API 工作正常！")
    return True

if __name__ == "__main__":
    try:
        test_deepseek_basic()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()