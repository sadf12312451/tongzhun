#!/usr/bin/env python3
"""
详细测试网址连通性
"""
import socket
import ssl
import time
from urllib.parse import urlparse

URLS = [
    "https://c.cspok.cn",
    "https://anyrouter.top", 
    "https://pmpjfbhq.cn-nb1.rainapp.top",
    "https://a-ocnfniawgw.cn-shanghai.fcapp.run"
]

def test_connectivity(url):
    """测试单个URL的连通性"""
    print(f"\n🔍 测试 {url}")
    print("-" * 50)
    
    parsed = urlparse(url)
    hostname = parsed.hostname
    port = parsed.port or 443
    
    # 1. DNS解析
    try:
        print("1. DNS解析...")
        start = time.time()
        ip = socket.gethostbyname(hostname)
        dns_time = (time.time() - start) * 1000
        print(f"   ✅ 解析成功: {ip} ({dns_time:.2f}ms)")
    except Exception as e:
        print(f"   ❌ DNS解析失败: {e}")
        return False
    
    # 2. TCP连接
    try:
        print("2. TCP连接...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        start = time.time()
        sock.connect((hostname, port))
        tcp_time = (time.time() - start) * 1000
        sock.close()
        print(f"   ✅ TCP连接成功 ({tcp_time:.2f}ms)")
    except Exception as e:
        print(f"   ❌ TCP连接失败: {e}")
        return False
    
    # 3. SSL握手
    try:
        print("3. SSL握手...")
        context = ssl.create_default_context()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((hostname, port))
        start = time.time()
        ssl_sock = context.wrap_socket(sock, server_hostname=hostname)
        ssl_time = (time.time() - start) * 1000
        
        # 检查证书
        cert = ssl_sock.getpeercert()
        ssl_sock.close()
        print(f"   ✅ SSL握手成功 ({ssl_time:.2f}ms)")
        if cert:
            print(f"   📜 证书有效")
        
        return True
    except Exception as e:
        print(f"   ❌ SSL握手失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始详细测试网址连通性")
    print("=" * 60)
    
    results = {}
    for url in URLS:
        success = test_connectivity(url)
        results[url] = success
        print(f"\n总体状态: {'✅ 可连接' if success else '❌ 不可连接'}")
    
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