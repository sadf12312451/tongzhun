#!/usr/bin/env python3
"""
创建幼儿管理测试数据
用于前后端联调测试
"""

import requests
import json
from datetime import datetime, timedelta, date
import random

BASE_URL = "http://localhost:8000"
USERNAME = "test_teacher"
PASSWORD = "123456"

class ChildrenTestData:
    def __init__(self):
        self.session = requests.Session()
        self.token = None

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

    def create_test_children(self):
        """创建测试幼儿数据"""
        print("\n📝 创建测试幼儿数据...")

        test_children = [
            {
                "name": "王小明",
                "gender": "male",
                "birth_date": "2019-06-15",  # 5岁5个月
                "enrollment_date": "2023-09-01",
                "health_status": "healthy",
                "development_status": "normal",
                "is_active": True
            },
            {
                "name": "李小红",
                "gender": "female",
                "birth_date": "2019-03-20",  # 5岁8个月
                "enrollment_date": "2023-09-01",
                "health_status": "healthy",
                "development_status": "excellent",
                "is_active": True
            },
            {
                "name": "张小华",
                "gender": "male",
                "birth_date": "2020-01-10",  # 4岁10个月
                "enrollment_date": "2023-09-01",
                "health_status": "healthy",
                "development_status": "good",
                "is_active": True
            },
            {
                "name": "刘小美",
                "gender": "female",
                "birth_date": "2019-12-25",  # 4岁11个月
                "enrollment_date": "2023-09-01",
                "health_status": "sub_healthy",
                "development_status": "delayed",
                "is_active": True
            },
            {
                "name": "陈小强",
                "gender": "male",
                "birth_date": "2019-08-05",  # 5岁3个月
                "enrollment_date": "2023-09-01",
                "health_status": "healthy",
                "development_status": "normal",
                "is_active": True
            }
        ]

        created_children = []
        for child_data in test_children:
            try:
                response = self.session.post(
                    f"{BASE_URL}/api/children",
                    json=child_data
                )
                if response.status_code == 201:
                    child = response.json()
                    created_children.append(child)
                    print(f"✅ 创建幼儿: {child['name']} (ID: {child['id']})")
                else:
                    print(f"⚠️ 创建失败: {child_data['name']} - {response.text}")
            except Exception as e:
                print(f"❌ 错误: {e}")

        return created_children

    def create_test_assessments(self, children):
        """为每个幼儿创建测试评估数据"""
        print("\n📊 创建测试评估数据...")

        for child in children:
            assessment_data = {
                "child_id": child["id"],
                "assessment_date": date.today().isoformat(),
                "health_score": random.uniform(3.5, 5.0),
                "language_score": random.uniform(3.5, 5.0),
                "social_score": random.uniform(3.5, 5.0),
                "science_score": random.uniform(3.5, 5.0),
                "art_score": random.uniform(3.5, 5.0),
                "assessor_id": USERNAME,
                "notes": f"测试评估记录 - {child['name']}"
            }

            # 根据发展状态调整分数
            if child.get("development_status") == "excellent":
                # 优秀的孩子分数更高
                assessment_data["health_score"] = random.uniform(4.5, 5.0)
                assessment_data["language_score"] = random.uniform(4.5, 5.0)
                assessment_data["social_score"] = random.uniform(4.5, 5.0)
            elif child.get("development_status") == "delayed":
                # 需要关注的孩子分数较低
                assessment_data["health_score"] = random.uniform(3.0, 3.8)
                assessment_data["language_score"] = random.uniform(3.0, 3.8)
                assessment_data["social_score"] = random.uniform(3.0, 3.8)

            try:
                response = self.session.post(
                    f"{BASE_URL}/api/assessments",
                    json=assessment_data
                )
                if response.status_code in [200, 201]:
                    assessment = response.json()
                    print(f"✅ 创建评估: {child['name']} - 综合分: {assessment.get('overall_score', 'N/A')}")
                else:
                    print(f"⚠️ 评估创建失败: {child['name']} - {response.text}")
            except Exception as e:
                print(f"❌ 错误: {e}")

    def test_api_integration(self):
        """测试API集成"""
        print("\n🔍 测试API集成...")

        # 1. 测试获取幼儿列表
        response = self.session.get(f"{BASE_URL}/api/children")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 获取幼儿列表: {data.get('total', 0)} 条记录")
        else:
            print(f"❌ 获取列表失败: {response.text}")

        # 2. 测试获取统计数据
        response = self.session.get(f"{BASE_URL}/api/children/stats/overview")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ 统计数据:")
            print(f"   总人数: {stats.get('total', 0)}")
            print(f"   发展状态: {stats.get('development_status', {})}")
        else:
            print(f"❌ 获取统计失败: {response.text}")

    def run_all(self):
        """运行所有测试"""
        print("=" * 60)
        print("🚀 开始创建幼儿管理测试数据")
        print("=" * 60)

        if not self.login():
            return

        # 创建测试数据
        children = self.create_test_children()
        if children:
            self.create_test_assessments(children)

        # 测试API
        self.test_api_integration()

        print("\n" + "=" * 60)
        print("✅ 测试数据创建完成！")
        print("   现在可以在前端页面查看数据了")
        print("=" * 60)

if __name__ == "__main__":
    tester = ChildrenTestData()
    tester.run_all()