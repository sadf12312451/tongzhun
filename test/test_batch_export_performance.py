"""
批量导出性能测试脚本
测试不同并发数的导出性能
"""
import requests
import time
import concurrent.futures
from datetime import datetime

# Configuration
API_BASE = 'http://localhost:8000'
CONCURRENT_LEVELS = [1, 2, 3, 5]  # 不同的并发级别

def login():
    """登录并获取token"""
    resp = requests.post(f'{API_BASE}/api/auth/login',
        json={'username': 'admin', 'password': 'admin123'})
    return resp.json()['access_token']

def get_completed_reports(token, limit=20):
    """获取已完成的报告列表"""
    headers = {'Authorization': f'Bearer {token}'}
    resp = requests.get(f'{API_BASE}/api/reports?skip=0&limit={limit}', headers=headers)
    reports = resp.json()
    # 只返回已完成的报告
    return [r for r in reports if r.get('status') == 'completed']

def export_report(report_id, format, token):
    """导出单个报告"""
    headers = {'Authorization': f'Bearer {token}'}
    start_time = time.time()

    try:
        resp = requests.post(
            f'{API_BASE}/api/reports/{report_id}/export?format={format}',
            headers=headers,
            timeout=30
        )

        if resp.status_code == 200:
            result = resp.json()
            elapsed = time.time() - start_time
            return {
                'id': report_id,
                'success': True,
                'time': elapsed,
                'size': len(result.get('content', ''))
            }
        else:
            return {
                'id': report_id,
                'success': False,
                'time': time.time() - start_time,
                'error': f'Status {resp.status_code}'
            }
    except Exception as e:
        return {
            'id': report_id,
            'success': False,
            'time': time.time() - start_time,
            'error': str(e)
        }

def test_concurrent_export(reports, concurrency, token):
    """测试指定并发级别的批量导出"""
    print(f"\n测试并发数: {concurrency}")
    print("-" * 50)

    start_time = time.time()
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        # 提交所有任务
        futures = []
        for report in reports:
            future = executor.submit(export_report, report['id'], 'html', token)
            futures.append(future)

        # 收集结果
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)

            # 实时显示进度
            success_count = sum(1 for r in results if r['success'])
            fail_count = sum(1 for r in results if not r['success'])
            print(f"  进度: {len(results)}/{len(reports)} (成功: {success_count}, 失败: {fail_count})", end='\r')

    total_time = time.time() - start_time

    # 统计结果
    success_count = sum(1 for r in results if r['success'])
    fail_count = sum(1 for r in results if not r['success'])
    avg_time = sum(r['time'] for r in results) / len(results) if results else 0
    total_size = sum(r.get('size', 0) for r in results if r['success'])

    print(f"\n  完成: {len(results)} 份报告")
    print(f"  成功: {success_count} 份")
    print(f"  失败: {fail_count} 份")
    print(f"  总耗时: {total_time:.2f} 秒")
    print(f"  平均单个: {avg_time:.2f} 秒")
    print(f"  总大小: {total_size / 1024:.1f} KB")
    print(f"  吞吐量: {len(results) / total_time:.2f} 份/秒")

    return {
        'concurrency': concurrency,
        'total_time': total_time,
        'success_count': success_count,
        'fail_count': fail_count,
        'avg_time': avg_time,
        'throughput': len(results) / total_time
    }

def main():
    """主测试函数"""
    print("=" * 60)
    print("批量导出性能测试")
    print("=" * 60)

    # 登录
    token = login()
    print(f"✅ 登录成功")

    # 获取报告
    reports = get_completed_reports(token, limit=10)
    print(f"✅ 获取到 {len(reports)} 份已完成的报告")

    if len(reports) < 5:
        print("⚠️ 报告数量不足，至少需要5份")
        return

    # 测试不同并发级别
    test_results = []
    for concurrency in CONCURRENT_LEVELS:
        # 限制测试报告数量
        test_reports = reports[:min(len(reports), 10)]
        result = test_concurrent_export(test_reports, concurrency, token)
        test_results.append(result)

        # 间隔一下避免服务器压力过大
        time.sleep(2)

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print("\n并发数 | 总耗时(秒) | 吞吐量(份/秒) | 成功率")
    print("-" * 50)

    for result in test_results:
        success_rate = (result['success_count'] / (result['success_count'] + result['fail_count'])) * 100 if (result['success_count'] + result['fail_count']) > 0 else 0
        print(f"  {result['concurrency']:^3}  |  {result['total_time']:^8.2f}  |  {result['throughput']:^10.2f}  | {success_rate:^6.1f}%")

    # 建议
    print("\n💡 建议：")
    best_result = min(test_results, key=lambda x: x['total_time'])
    print(f"  - 最优并发数: {best_result['concurrency']} (耗时 {best_result['total_time']:.2f} 秒)")

    if test_results[0]['total_time'] < test_results[-1]['total_time'] * 1.5:
        print("  - 当前导出性能较好，并发提升不明显")
    else:
        print("  - 并发导出能显著提升性能")

    # 预估20份报告
    estimated_time_serial = test_results[0]['avg_time'] * 20
    estimated_time_parallel = best_result['total_time'] * (20 / len(test_reports))

    print(f"\n📊 20份报告预估时间：")
    print(f"  - 串行导出（并发=1）: {estimated_time_serial:.1f} 秒")
    print(f"  - 最优并发（并发={best_result['concurrency']}）: {estimated_time_parallel:.1f} 秒")
    print(f"  - 节省时间: {estimated_time_serial - estimated_time_parallel:.1f} 秒 ({((estimated_time_serial - estimated_time_parallel) / estimated_time_serial * 100):.1f}%)")

if __name__ == '__main__':
    main()