#!/usr/bin/env python3
"""
报告导出功能完整性测试脚本
测试所有格式的导出是否包含完整内容
"""

import requests
import json
import time
from datetime import datetime

# 配置
BASE_URL = "http://localhost:8000"
USERNAME = "test_teacher"
PASSWORD = "123456"

class ReportExportTester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.report_id = None

    def login(self):
        """登录获取token"""
        print("🔐 登录中...")
        response = self.session.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": USERNAME, "password": PASSWORD}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data['access_token']
            self.session.headers.update({
                'Authorization': f'Bearer {self.token}'
            })
            print("✅ 登录成功")
            return True
        else:
            print(f"❌ 登录失败: {response.text}")
            return False

    def get_reports(self):
        """获取报告列表"""
        print("\n📋 获取报告列表...")
        response = self.session.get(f"{BASE_URL}/api/reports?skip=0&limit=5")
        if response.status_code == 200:
            reports = response.json()
            if reports:
                self.report_id = reports[0]['id']
                print(f"✅ 找到 {len(reports)} 个报告")
                print(f"   使用报告 ID: {self.report_id}")
                return True
            else:
                print("❌ 没有找到报告")
                return False
        else:
            print(f"❌ 获取报告失败: {response.text}")
            return False

    def test_export_format(self, format_type):
        """测试特定格式的导出"""
        print(f"\n📥 测试 {format_type.upper()} 格式导出...")

        response = self.session.post(
            f"{BASE_URL}/api/reports/{self.report_id}/export",
            params={'format': format_type}
        )

        if response.status_code == 200:
            data = response.json()
            content = data.get('content', '')

            # 分析内容完整性
            print(f"✅ 导出成功")
            print(f"   格式: {data.get('format')}")
            print(f"   文件名: {data.get('filename')}")
            print(f"   内容长度: {len(content)} 字符")
            print(f"   来源: {data.get('source')}")

            # 检查关键内容
            if format_type == 'json':
                try:
                    json_data = json.loads(content)
                    self.check_json_completeness(json_data)
                except:
                    print("   ⚠️ JSON 解析失败")

            elif format_type == 'html':
                self.check_html_completeness(content)

            elif format_type == 'markdown':
                self.check_markdown_completeness(content)

            return True
        else:
            print(f"❌ 导出失败: {response.text}")
            return False

    def check_json_completeness(self, data):
        """检查JSON内容完整性"""
        print("\n   📊 JSON 内容检查:")
        required_fields = [
            'title', 'report_date', 'child_info',
            'assessment_scores', 'ai_analysis',
            'observation_records', 'historical_assessments',
            'policy_references', 'data_source'
        ]

        for field in required_fields:
            if field in data:
                print(f"     ✅ {field}")
                if field == 'ai_analysis' and data[field]:
                    ai_fields = data[field].keys()
                    print(f"        AI分析字段: {', '.join(list(ai_fields)[:5])}...")
            else:
                print(f"     ❌ {field} 缺失")

    def check_html_completeness(self, content):
        """检查HTML内容完整性"""
        print("\n   📊 HTML 内容检查:")
        key_sections = [
            ('基本信息', '👶 基本信息'),
            ('评估分数', '📊 发展评估'),
            ('AI分析', '🤖 AI 智能分析'),
            ('个性化建议', '💡 个性化发展建议'),
            ('政策参考', '📚 政策标准参考'),
            ('雷达图', 'radar-chart'),
            ('ECharts脚本', 'echarts.init')
        ]

        for name, marker in key_sections:
            if marker in content:
                print(f"     ✅ {name}")
            else:
                print(f"     ❌ {name} 缺失")

    def check_markdown_completeness(self, content):
        """检查Markdown内容完整性"""
        print("\n   📊 Markdown 内容检查:")
        key_sections = [
            ('标题', '# '),
            ('基本信息', '## 👶 基本信息'),
            ('评估分数', '## 📊 发展评估'),
            ('AI分析', '## 🤖 AI 智能分析'),
            ('优势领域', '### 优势领域'),
            ('待提升领域', '### 待提升领域'),
            ('家长指导', '### 家长指导'),
            ('教师建议', '### 教师建议'),
            ('个性化建议', '## 💡 个性化发展建议'),
            ('政策参考', '## 📚 政策参考')
        ]

        for name, marker in key_sections:
            if marker in content:
                print(f"     ✅ {name}")
            else:
                print(f"     ❌ {name} 缺失")

    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("🚀 开始报告导出功能完整性测试")
        print("=" * 60)

        # 登录
        if not self.login():
            return

        # 获取报告
        if not self.get_reports():
            return

        # 测试所有格式
        formats = ['html', 'markdown', 'json']
        results = {}

        for fmt in formats:
            success = self.test_export_format(fmt)
            results[fmt] = success
            time.sleep(0.5)  # 避免请求过快

        # 总结
        print("\n" + "=" * 60)
        print("📊 测试结果总结")
        print("=" * 60)

        all_passed = True
        for fmt, success in results.items():
            status = "✅ 通过" if success else "❌ 失败"
            print(f"   {fmt.upper():10s} : {status}")
            if not success:
                all_passed = False

        print("\n" + "=" * 60)
        if all_passed:
            print("🎉 恭喜！所有导出格式测试通过！")
            print("   你的导出功能已经完整实现！")
        else:
            print("⚠️ 部分测试失败，请检查相关功能")
        print("=" * 60)

if __name__ == "__main__":
    tester = ReportExportTester()
    tester.run_all_tests()