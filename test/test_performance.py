#!/usr/bin/env python
"""
性能测试对比：单个请求 vs 批量请求
"""
import requests
import time
import statistics

# 配置
BASE_URL = "http://localhost:8000"
CHILD_IDS = [1, 2, 3, 4, 5, 6, 7]

def login():
    """登录获取token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        'username': 'admin',
        'password': 'admin123'
    })
    return response.json()['access_token']

def test_individual_requests(headers, child_ids):
    """测试单个请求方式（旧方法）"""
    start_time = time.time()
    results = []

    for child_id in child_ids:
        response = requests.get(
            f"{BASE_URL}/api/assessments",
            params={'child_id': child_id, 'limit': 1},
            headers=headers
        )
        if response.status_code == 200:
            results.append(response.json())

    end_time = time.time()
    return (end_time - start_time) * 1000, len(results)

def test_batch_request(headers, child_ids):
    """测试批量请求方式（新方法）"""
    start_time = time.time()

    response = requests.post(
        f"{BASE_URL}/api/assessments/batch/latest",
        json=child_ids,
        headers=headers
    )

    end_time = time.time()
    results = response.json() if response.status_code == 200 else {}
    return (end_time - start_time) * 1000, len(results)

def main():
    # 登录
    token = login()
    headers = {'Authorization': f'Bearer {token}'}

    print("=" * 60)
    print("性能测试对比：单个请求 vs 批量请求")
    print("=" * 60)
    print(f"测试数据：{len(CHILD_IDS)} 个幼儿")
    print()

    # 多次测试取平均值
    individual_times = []
    batch_times = []

    for i in range(5):
        print(f"第 {i+1} 轮测试:")

        # 测试单个请求
        ind_time, ind_count = test_individual_requests(headers, CHILD_IDS)
        individual_times.append(ind_time)
        print(f"  单个请求: {ind_time:.2f}ms，获取 {ind_count} 条数据")

        # 测试批量请求
        batch_time, batch_count = test_batch_request(headers, CHILD_IDS)
        batch_times.append(batch_time)
        print(f"  批量请求: {batch_time:.2f}ms，获取 {batch_count} 条数据")

        time.sleep(0.5)  # 避免请求过快

    print()
    print("=" * 60)
    print("📊 统计结果:")
    print("=" * 60)

    # 计算统计数据
    ind_avg = statistics.mean(individual_times)
    batch_avg = statistics.mean(batch_times)
    improvement = ((ind_avg - batch_avg) / ind_avg) * 100
    speedup = ind_avg / batch_avg

    print(f"单个请求（N+1）:")
    print(f"  - 平均耗时: {ind_avg:.2f}ms")
    print(f"  - 最小耗时: {min(individual_times):.2f}ms")
    print(f"  - 最大耗时: {max(individual_times):.2f}ms")
    print(f"  - 请求次数: {len(CHILD_IDS)} 次")

    print()
    print(f"批量请求（优化后）:")
    print(f"  - 平均耗时: {batch_avg:.2f}ms")
    print(f"  - 最小耗时: {min(batch_times):.2f}ms")
    print(f"  - 最大耗时: {max(batch_times):.2f}ms")
    print(f"  - 请求次数: 1 次")

    print()
    print(f"🚀 性能提升:")
    print(f"  - 响应时间减少: {improvement:.1f}%")
    print(f"  - 速度提升: {speedup:.1f}x")
    print(f"  - 减少请求数: {len(CHILD_IDS)-1} 个")

    # 预估大规模场景
    print()
    print("📈 大规模场景预估（假设100个幼儿）:")
    est_ind = (ind_avg / len(CHILD_IDS)) * 100
    est_batch = batch_avg * 1.5  # 批量请求增长较小
    print(f"  - 单个请求预估: {est_ind:.1f}ms")
    print(f"  - 批量请求预估: {est_batch:.1f}ms")
    print(f"  - 预估提升: {(est_ind/est_batch):.1f}x")

if __name__ == "__main__":
    main()