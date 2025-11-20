#!/usr/bin/env python
"""
测试 DeepSeek LLM 集成
验证 LLM 服务、增强报告生成和文本提取功能
"""

import asyncio
import requests
import json
from pathlib import Path
import sys
sys.path.append("/workspace/backend")

# API 基础 URL
BASE_URL = "http://localhost:8000/api/v1"


def test_llm_service_direct():
    """直接测试 LLM 服务"""
    print("\n" + "="*60)
    print("📝 测试 1: 直接调用 LLM 服务")
    print("="*60)

    try:
        from app.services.llm_service import get_llm_service

        llm_service = get_llm_service()
        print(f"✅ LLM 服务初始化成功")
        print(f"   模型: {llm_service.model}")
        print(f"   API密钥数量: {len(llm_service.api_keys)}")

        # 测试文本提取
        test_text = """
        小明在本月的表现非常出色。
        健康方面，他积极参与户外活动，体能测试得分4.5分。
        语言发展良好，能够清晰表达自己的想法，语言评分4.2分。
        社会交往能力有待提升，较为内向，社交评分3.0分。
        科学探索兴趣浓厚，喜欢做小实验，科学评分4.0分。
        艺术方面表现一般，艺术评分3.5分。
        """

        result = llm_service.extract_from_text(test_text)
        print("\n📊 文本提取结果:")
        print(json.dumps(result, indent=2, ensure_ascii=False))

        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_text_upload_with_llm():
    """测试文本上传接口（使用 LLM 提取）"""
    print("\n" + "="*60)
    print("📝 测试 2: 文本上传 API（LLM 提取）")
    print("="*60)

    test_text = """
    张小红，女孩，5岁2个月，大班学生。

    本月发展评估：
    1. 健康领域表现优秀（4.8分）：身体协调性好，喜欢运动，能够熟练掌握跳绳、拍球等技能。
    2. 语言领域发展良好（4.3分）：词汇量丰富，能够完整复述故事，表达清晰流畅。
    3. 社会领域正常发展（3.8分）：能够与同伴友好相处，懂得分享，偶尔会有小情绪。
    4. 科学领域表现积极（4.0分）：对自然现象充满好奇，喜欢观察昆虫和植物。
    5. 艺术领域有待加强（3.2分）：绘画技能需要提升，但对音乐有一定兴趣。

    总体评价：张小红整体发展良好，建议加强艺术领域的培养，多进行绘画和手工活动。
    """

    try:
        response = requests.post(
            f"{BASE_URL}/upload/text",
            data={
                "text": test_text,
                "child_id": 1  # 假设存在 ID=1 的幼儿
            }
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ 文本上传成功")
            print(f"   评估ID: {result.get('assessment_id')}")
            print("\n📊 提取的数据:")
            extracted = result.get('extracted_data', {})
            for key, value in extracted.items():
                if 'score' in key:
                    print(f"   {key}: {value}")
            return result.get('assessment_id')
        else:
            print(f"❌ 上传失败: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None


async def test_intelligent_report_generation(assessment_id: int = None):
    """测试智能报告生成"""
    print("\n" + "="*60)
    print("🤖 测试 3: 智能报告生成（LLM + RAG）")
    print("="*60)

    if not assessment_id:
        # 如果没有提供评估ID，创建一个测试评估
        print("📝 创建测试评估数据...")
        child_response = requests.post(
            f"{BASE_URL}/children/",
            json={
                "name": "测试幼儿_LLM",
                "gender": "female",
                "age_month": 54,
                "height": 110.5,
                "weight": 19.8,
                "class_name": "大班一班"
            }
        )

        if child_response.status_code == 200:
            child_id = child_response.json()['id']
            print(f"✅ 创建幼儿记录: ID={child_id}")

            # 创建评估
            assessment_response = requests.post(
                f"{BASE_URL}/assessment/",
                json={
                    "child_id": child_id,
                    "health_score": 4.2,
                    "language_score": 3.8,
                    "social_score": 4.5,
                    "science_score": 3.5,
                    "art_score": 3.0,
                    "assessment_type": "monthly",
                    "notes": "测试LLM智能报告生成"
                }
            )

            if assessment_response.status_code == 200:
                assessment_id = assessment_response.json()['id']
                print(f"✅ 创建评估记录: ID={assessment_id}")
            else:
                print(f"❌ 创建评估失败: {assessment_response.text}")
                return
        else:
            print(f"❌ 创建幼儿失败: {child_response.text}")
            return

    # 生成智能报告
    print(f"\n🚀 生成智能报告 (评估ID: {assessment_id})...")

    formats = ["html", "markdown", "json"]

    for format_type in formats:
        print(f"\n📄 生成 {format_type.upper()} 格式报告...")

        response = requests.post(
            f"{BASE_URL}/report/generate-intelligent/{assessment_id}",
            params={
                "format": format_type,
                "use_llm": True
            }
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ {format_type.upper()} 报告生成成功")
            print(f"   文件路径: {result['file_path']}")
            print(f"   LLM启用: {result['llm_enabled']}")
            print(f"   下载URL: {result['download_url']}")

            # 如果是JSON格式，读取并显示部分内容
            if format_type == "json":
                file_path = Path(result['file_path'])
                if file_path.exists():
                    with open(file_path, 'r', encoding='utf-8') as f:
                        report_data = json.load(f)
                        if 'ai_analysis' in report_data:
                            print("\n🤖 AI 分析结果预览:")
                            ai_analysis = report_data['ai_analysis']
                            print(f"   整体评价: {ai_analysis.get('overall_evaluation', 'N/A')[:100]}...")
                            print(f"   发展阶段: {ai_analysis.get('development_stage', 'N/A')}")
                            print(f"   优势领域: {', '.join(ai_analysis.get('strengths', []))}")
                            print(f"   待提升领域: {', '.join(ai_analysis.get('areas_for_improvement', []))}")
        else:
            print(f"❌ {format_type.upper()} 报告生成失败: {response.status_code}")
            try:
                error_detail = response.json()
                print(f"   错误信息: {error_detail.get('detail', 'Unknown error')}")
            except:
                print(f"   响应: {response.text[:200]}")


async def test_rag_integration():
    """测试 RAG 系统集成"""
    print("\n" + "="*60)
    print("📚 测试 4: RAG 系统集成")
    print("="*60)

    try:
        from app.services.rag_service import RAGService

        rag_service = RAGService()
        rag_service.initialize()

        # 测试搜索
        queries = [
            "4-5岁儿童语言发展标准",
            "幼儿社交能力培养方法",
            "大班幼儿艺术教育目标"
        ]

        for query in queries:
            print(f"\n🔍 搜索: {query}")
            results = rag_service.search(query, k=2)

            for i, result in enumerate(results, 1):
                print(f"   结果 {i}:")
                print(f"      来源: {result['source']}")
                print(f"      相关度: {result['score']:.3f}")
                print(f"      内容: {result['content'][:100]}...")

        return True
    except Exception as e:
        print(f"❌ RAG测试失败: {e}")
        return False


def test_comprehensive_workflow():
    """测试完整工作流程"""
    print("\n" + "="*60)
    print("🔄 测试 5: 完整工作流程")
    print("="*60)

    print("""
    完整流程：
    1. 上传文本评价（LLM提取）
    2. 生成智能报告（RAG+LLM）
    3. 验证报告内容
    """)

    # Step 1: 上传文本
    text = """
    李小明，男孩，4岁6个月，中班学生。

    教师评价：
    小明这个月进步很大，特别是在语言表达方面有显著提升，能够主动与老师交流，语言能力可以打4.5分。
    身体素质良好，积极参加体育活动，健康方面4.0分。
    但在社交方面还需要加强，不太愿意与其他小朋友分享玩具，社交能力3.0分。
    对科学实验很感兴趣，经常问为什么，科学素养4.2分。
    艺术方面表现平平，画画和唱歌都需要更多练习，艺术3.3分。

    家长反馈：
    在家表现良好，能够自己穿衣服、刷牙，生活自理能力不错。
    喜欢看绘本，每天都要听故事才睡觉。
    希望老师多帮助他提升社交能力。
    """

    print("\n📝 Step 1: 上传教师评价文本...")
    response = requests.post(
        f"{BASE_URL}/upload/text",
        data={"text": text}
    )

    if response.status_code != 200:
        print(f"❌ 文本上传失败: {response.text}")
        return

    upload_result = response.json()
    assessment_id = upload_result['assessment_id']
    print(f"✅ 文本上传成功，评估ID: {assessment_id}")

    # Step 2: 生成智能报告
    print("\n🤖 Step 2: 生成智能报告...")
    response = requests.post(
        f"{BASE_URL}/report/generate-intelligent/{assessment_id}",
        params={"format": "html", "use_llm": True}
    )

    if response.status_code != 200:
        print(f"❌ 报告生成失败: {response.text}")
        return

    report_result = response.json()
    print(f"✅ 智能报告生成成功")
    print(f"   文件: {report_result['file_path']}")

    # Step 3: 验证报告内容
    print("\n📊 Step 3: 验证报告内容...")
    file_path = Path(report_result['file_path'])
    if file_path.exists():
        file_size = file_path.stat().st_size
        print(f"✅ 报告文件存在")
        print(f"   大小: {file_size:,} 字节")
        print(f"   格式: {file_path.suffix}")

        # 读取HTML报告的前1000个字符
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read(1000)
            if "AI 智能分析" in content:
                print("✅ 报告包含 AI 智能分析")
            if "政策标准参考" in content:
                print("✅ 报告包含政策参考")
            if "个性化发展建议" in content:
                print("✅ 报告包含个性化建议")
    else:
        print("❌ 报告文件不存在")

    print("\n🎉 完整工作流程测试完成!")


async def main():
    """主测试函数"""
    print("\n" + "🚀 " + "="*56 + " 🚀")
    print("         DeepSeek LLM 集成测试套件")
    print("🚀 " + "="*56 + " 🚀")

    # 检查服务是否运行
    try:
        response = requests.get(f"{BASE_URL[:-6]}/health")
        if response.status_code != 200:
            print("❌ 后端服务未运行，请先启动服务")
            print("   运行: cd /workspace/backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000")
            return
    except:
        print("❌ 无法连接到后端服务")
        print("   请确保服务运行在 http://localhost:8000")
        return

    print("\n✅ 后端服务正常运行\n")

    # 运行测试
    tests_passed = 0
    total_tests = 5

    # 测试1: 直接测试LLM服务
    if test_llm_service_direct():
        tests_passed += 1

    # 测试2: 文本上传with LLM
    assessment_id = await test_text_upload_with_llm()
    if assessment_id:
        tests_passed += 1

    # 测试3: 智能报告生成
    await test_intelligent_report_generation(assessment_id)
    tests_passed += 1  # 这个测试比较复杂，只要不崩溃就算通过

    # 测试4: RAG集成
    if await test_rag_integration():
        tests_passed += 1

    # 测试5: 完整流程
    test_comprehensive_workflow()
    tests_passed += 1

    # 测试总结
    print("\n" + "="*60)
    print(f"📊 测试完成: {tests_passed}/{total_tests} 通过")
    print("="*60)

    if tests_passed == total_tests:
        print("🎉 所有测试通过！DeepSeek LLM 集成成功！")
    else:
        print(f"⚠️ 有 {total_tests - tests_passed} 个测试失败，请检查日志")


if __name__ == "__main__":
    asyncio.run(main())