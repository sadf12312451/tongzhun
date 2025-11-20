#!/usr/bin/env python
"""
测试通过 API 调用 DeepSeek 集成
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_api_with_llm():
    print("="*60)
    print("🚀 通过 API 测试 DeepSeek 集成")
    print("="*60)

    # 1. 创建测试幼儿
    print("\n📝 Step 1: 创建测试幼儿...")
    child_response = requests.post(
        f"{BASE_URL}/children/",
        json={
            "name": "DeepSeek测试儿童",
            "gender": "female",
            "age_month": 60,
            "height": 115.0,
            "weight": 20.5,
            "class_name": "大班"
        }
    )

    if child_response.status_code == 200:
        child = child_response.json()
        child_id = child["id"]
        print(f"✅ 创建幼儿成功: ID={child_id}, 姓名={child['name']}")
    else:
        print(f"❌ 创建失败: {child_response.text}")
        return

    # 2. 使用 LLM 提取文本评价
    print("\n📝 Step 2: 使用 LLM 提取文本评价...")
    text = """
    DeepSeek测试儿童，5岁女孩，大班学生。

    本月评估：
    健康发展非常好，体能优秀，得4.8分；
    语言表达清晰流利，得4.5分；
    社交能力良好，得4.0分；
    科学探索兴趣浓厚，得4.3分；
    艺术表现有进步，得3.8分。

    整体表现优秀，建议继续保持。
    """

    upload_response = requests.post(
        f"{BASE_URL}/upload/text",
        data={"text": text, "child_id": child_id}
    )

    if upload_response.status_code == 200:
        result = upload_response.json()
        assessment_id = result["assessment_id"]
        print(f"✅ 文本提取成功: 评估ID={assessment_id}")

        extracted = result.get("extracted_data", {})
        print("📊 LLM 提取的评分:")
        for key in ["health_score", "language_score", "social_score", "science_score", "art_score"]:
            if key in extracted:
                print(f"   {key}: {extracted[key]}")
    else:
        print(f"❌ 提取失败: {upload_response.text}")
        return

    # 3. 生成智能报告（使用 LLM 和 RAG）
    print("\n🤖 Step 3: 生成智能报告（LLM+RAG）...")
    report_response = requests.post(
        f"{BASE_URL}/report/generate-intelligent/{assessment_id}",
        params={"format": "json", "use_llm": True}
    )

    if report_response.status_code == 200:
        report_result = report_response.json()
        print(f"✅ 智能报告生成成功!")
        print(f"   文件路径: {report_result['file_path']}")

        # 读取并显示部分报告内容
        import pathlib
        report_path = pathlib.Path(report_result['file_path'])
        if report_path.exists():
            with open(report_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)

                if "ai_analysis" in report_data:
                    ai = report_data["ai_analysis"]
                    print("\n🤖 AI 分析内容:")
                    print(f"   整体评价: {ai.get('overall_evaluation', 'N/A')[:50]}...")
                    print(f"   发展阶段: {ai.get('development_stage', 'N/A')}")

                    if "strengths" in ai:
                        print(f"   优势领域: {', '.join(ai['strengths'])}")
                    if "areas_for_improvement" in ai:
                        print(f"   待提升: {', '.join(ai['areas_for_improvement'])}")

                print("\n✨ DeepSeek LLM 集成完全成功！")
        else:
            print("⚠️ 报告文件不存在")
    else:
        print(f"❌ 报告生成失败: {report_response.status_code}")
        try:
            error = report_response.json()
            print(f"   错误: {error.get('detail', 'Unknown')[:200]}")
        except:
            print(f"   响应: {report_response.text[:200]}")

    print("\n" + "="*60)
    print("测试完成！")

if __name__ == "__main__":
    test_api_with_llm()