"""
创建测试数据脚本
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# 创建几个测试幼儿
children = [
    {"name": "李小红", "gender": "female", "age_month": 54, "height": 110.2, "weight": 19.5, "class_name": "中班二班"},
    {"name": "王小刚", "gender": "male", "age_month": 60, "height": 115.8, "weight": 21.3, "class_name": "大班一班"},
    {"name": "赵小美", "gender": "female", "age_month": 42, "height": 102.3, "weight": 17.1, "class_name": "小班三班"},
    {"name": "刘小强", "gender": "male", "age_month": 66, "height": 118.5, "weight": 22.8, "class_name": "大班二班"},
]

print("🎯 创建测试数据...")
print("=" * 50)

# 创建幼儿记录
child_ids = []
for child_data in children:
    response = requests.post(f"{BASE_URL}/children/", json=child_data)
    if response.status_code == 200:
        child = response.json()
        child_ids.append(child["id"])
        print(f"✅ 创建幼儿: {child['name']} (ID: {child['id']})")
    else:
        print(f"❌ 创建失败: {child_data['name']}")

print("\n" + "=" * 50)

# 为每个幼儿创建评估记录
assessments = []
for i, child_id in enumerate(child_ids):
    assessment_data = {
        "child_id": child_id,
        "health_score": 3.5 + i * 0.2,
        "language_score": 3.8 + i * 0.15,
        "social_score": 3.6 + i * 0.1,
        "science_score": 3.4 + i * 0.2,
        "art_score": 3.7 + i * 0.1,
        "assessment_type": "monthly",
        "notes": f"第 {i+1} 个月评估记录"
    }

    response = requests.post(f"{BASE_URL}/assessment/", json=assessment_data)
    if response.status_code == 200:
        assessment = response.json()
        assessments.append(assessment["id"])
        print(f"✅ 创建评估记录: 幼儿ID {child_id}, 评估ID {assessment['id']}")
    else:
        print(f"❌ 评估创建失败: 幼儿ID {child_id}")

print("\n" + "=" * 50)
print("📊 数据统计：")

# 获取统计信息
response = requests.get(f"{BASE_URL}/children/statistics/summary")
if response.status_code == 200:
    stats = response.json()
    print(f"  幼儿总数: {stats['total_count']}")
    print(f"  性别分布: {stats['gender_distribution']}")
    print(f"  年龄分布: {stats['age_distribution']}")

print("\n✨ 测试数据创建完成！")
print("您现在可以：")
print("  1. 访问 http://localhost:8000/docs 查看和测试 API")
print("  2. 使用已创建的数据进行 AI 分析")
print("  3. 生成评估报告")