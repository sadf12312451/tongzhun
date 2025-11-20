"""
测试幼儿档案删除功能

这个脚本用于测试幼儿管理模块的删除功能，包括：
1. 软删除（标记离园）
2. 永久删除
3. 权限验证
"""

import asyncio
import requests
from datetime import date
import json

# 配置
BASE_URL = "http://localhost:8000"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
TEACHER_USERNAME = "teacher"
TEACHER_PASSWORD = "teacher123"

def login(username, password):
    """登录获取token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": username, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        return data.get("access_token")
    else:
        print(f"登录失败: {response.text}")
        return None

def create_test_child(token):
    """创建测试幼儿"""
    headers = {"Authorization": f"Bearer {token}"}
    child_data = {
        "name": "测试删除幼儿",
        "gender": "male",
        "birth_date": "2020-01-01",
        "guardian_name": "测试家长",
        "guardian_phone": "13800138000",
        "admission_date": str(date.today()),
        "address": "测试地址",
        "notes": "这是一个用于测试删除功能的幼儿档案"
    }

    response = requests.post(
        f"{BASE_URL}/api/children",
        json=child_data,
        headers=headers
    )

    if response.status_code == 201:
        return response.json()
    else:
        print(f"创建幼儿失败: {response.text}")
        return None

def test_soft_delete(token, child_id):
    """测试软删除（标记离园）"""
    print("\n=== 测试软删除（标记离园）===")
    headers = {"Authorization": f"Bearer {token}"}

    # 执行软删除
    response = requests.delete(
        f"{BASE_URL}/api/children/{child_id}",
        params={"permanent": False},
        headers=headers
    )

    if response.status_code == 200:
        print(f"✅ 软删除成功: {response.json()}")

        # 验证幼儿状态
        child_response = requests.get(
            f"{BASE_URL}/api/children/{child_id}",
            headers=headers
        )
        if child_response.status_code == 200:
            child = child_response.json()
            if not child.get("is_active"):
                print("✅ 验证成功：幼儿已被标记为离园")
            else:
                print("❌ 验证失败：幼儿状态未更新")
        return True
    else:
        print(f"❌ 软删除失败: {response.text}")
        return False

def test_permanent_delete(token, child_id):
    """测试永久删除"""
    print("\n=== 测试永久删除 ===")
    headers = {"Authorization": f"Bearer {token}"}

    # 执行永久删除
    response = requests.delete(
        f"{BASE_URL}/api/children/{child_id}",
        params={"permanent": True},
        headers=headers
    )

    if response.status_code == 200:
        print(f"✅ 永久删除成功: {response.json()}")

        # 验证幼儿是否还存在
        child_response = requests.get(
            f"{BASE_URL}/api/children/{child_id}",
            headers=headers
        )
        if child_response.status_code == 404:
            print("✅ 验证成功：幼儿档案已被永久删除")
        else:
            print("❌ 验证失败：幼儿档案仍然存在")
        return True
    else:
        print(f"❌ 永久删除失败: {response.text}")
        return False

def test_permission_check():
    """测试权限验证"""
    print("\n=== 测试权限验证 ===")

    # 教师登录
    teacher_token = login(TEACHER_USERNAME, TEACHER_PASSWORD)
    if not teacher_token:
        print("❌ 教师登录失败，跳过权限测试")
        return

    # 创建测试幼儿
    test_child = create_test_child(teacher_token)
    if not test_child:
        print("❌ 创建测试幼儿失败")
        return

    # 教师尝试删除（应该失败）
    headers = {"Authorization": f"Bearer {teacher_token}"}
    response = requests.delete(
        f"{BASE_URL}/api/children/{test_child['id']}",
        headers=headers
    )

    if response.status_code == 403:
        print("✅ 权限验证成功：教师无法删除幼儿档案")
    else:
        print(f"❌ 权限验证失败：教师删除操作返回 {response.status_code}")

    # 清理：使用管理员删除
    admin_token = login(ADMIN_USERNAME, ADMIN_PASSWORD)
    if admin_token:
        headers = {"Authorization": f"Bearer {admin_token}"}
        requests.delete(
            f"{BASE_URL}/api/children/{test_child['id']}",
            params={"permanent": True},
            headers=headers
        )

def main():
    """主测试流程"""
    print("=" * 50)
    print("幼儿档案删除功能测试")
    print("=" * 50)

    # 管理员登录
    admin_token = login(ADMIN_USERNAME, ADMIN_PASSWORD)
    if not admin_token:
        print("❌ 管理员登录失败，测试终止")
        return

    print("✅ 管理员登录成功")

    # 创建测试幼儿1（用于软删除）
    print("\n创建测试幼儿1...")
    test_child1 = create_test_child(admin_token)
    if test_child1:
        print(f"✅ 创建成功: {test_child1['name']} (ID: {test_child1['id']})")
        # 测试软删除
        test_soft_delete(admin_token, test_child1['id'])

    # 创建测试幼儿2（用于永久删除）
    print("\n创建测试幼儿2...")
    test_child2 = create_test_child(admin_token)
    if test_child2:
        print(f"✅ 创建成功: {test_child2['name']} (ID: {test_child2['id']})")
        # 测试永久删除
        test_permanent_delete(admin_token, test_child2['id'])

    # 测试权限
    test_permission_check()

    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    # 检查服务是否运行
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code != 200:
            print("⚠️ 后端服务未运行，请先启动后端服务：")
            print("cd /workspace/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        else:
            main()
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保服务正在运行")
        print("启动命令：cd /workspace/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")