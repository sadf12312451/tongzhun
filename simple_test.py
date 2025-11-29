#!/usr/bin/env python3
"""
简单测试网址连通性
"""
import socket
import requests
import time
from urllib.parse import urlparse

URLS = [
    "https://c.cspok.cn",
    "https://anyrouter.top", 
    "https://pmpjfbhq.cn-nb1.rainapp.top",
    "https://a-ocnfniawgw.cn-shanghai.fcapp.run"
]

def test_url(url):
    """测试单个URL"""
    print(f"\n🔍 测试 {url}")
    print("-" * 50)
    
    # 解析URL
    parsed = urlparse(url)
    hostname = parsed.hostname
    port = parsed.port or 443
    
    # 1. DNS解析测试
    try:
        start_time = time.time()
        ip = socket.gethostbyname(hostname)
        dns_time = (time.time() - start_time) * 1000
        print(f"✅ DNS解析成功: {ip} ({dns_time:.2f}ms)")
    except Exception as e:
        print(f"❌ DNS解析失败: {e}")
        return False
    
    # 2. TCP连接测试
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        start_time = time.time()
        sock.connect((hostname, port))
        tcp_time = (time.time() - start_time) * 1000
        sock.close()
        print(f"✅ TCP连接成功 ({tcp_time:.2f}ms)")
    except Exception as e:
        print(f"❌ TCP连接失败: {e}")
        return False
    
    # 3. HTTP请求测试
    try:
        start_time = time.time()
        response = requests.get(url, timeout=10, verify=False)
        http_time = (time.time() - start_time) * 1000
        print(f"✅ HTTP请求成功: 状态码 {response.status_code} ({http_time:.2f}ms)")
        return True
    except requests.exceptions.Timeout:
        print("❌ HTTP请求超时")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ HTTP连接错误")
        return False
    except Exception as e:
        print(f"❌ HTTP请求失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始测试网址连通性")
    print("=" * 60)
    
    results = {}
    for url in URLS:
        success = test_url(url)
        results[url] = success
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    success_count = 0
    for url, success in results.items():
        status = "✅ 可连接" if success else "❌ 不可连接"
        print(f"{status} {url}")
        if success:
            success_count += 1
    
    print(f"\n📈 统计: {success_count}/{len(URLS)} 个网址可连接")

if __name__ == "__main__":
    main()