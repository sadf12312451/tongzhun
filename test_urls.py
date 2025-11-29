#!/usr/bin/env python3
"""
测试多个网址的连通性
"""
import asyncio
import httpx
import socket
import ssl
from urllib.parse import urlparse
import time

URLS = [
    "https://c.cspok.cn",
    "https://anyrouter.top", 
    "https://pmpjfbhq.cn-nb1.rainapp.top",
    "https://a-ocnfniawgw.cn-shanghai.fcapp.run"
]

async def test_tcp_connection(url):
    """测试TCP连接"""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port or (443 if parsed.scheme == 'https' else 80)
        
        # TCP连接测试
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        start_time = time.time()
        sock.connect((hostname, port))
        connect_time = (time.time() - start_time) * 1000
        sock.close()
        
        return {"status": "success", "connect_time": f"{connect_time:.2f}ms"}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

async def test_ssl_handshake(url):
    """测试SSL握手"""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port or 443
        
        # SSL握手测试
        context = ssl.create_default_context()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((hostname, port))
        
        start_time = time.time()
        ssl_sock = context.wrap_socket(sock, server_hostname=hostname)
        handshake_time = (time.time() - start_time) * 1000
        
        # 获取证书信息
        cert = ssl_sock.getpeercert()
        ssl_sock.close()
        
        return {
            "status": "success", 
            "handshake_time": f"{handshake_time:.2f}ms",
            "cert_valid": bool(cert)
        }
    except Exception as e:
        return {"status": "failed", "error": str(e)}

async def test_http_response(url):
    """测试HTTP响应"""
    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            start_time = time.time()
            response = await client.get(url, follow_redirects=True)
            response_time = (time.time() - start_time) * 1000
            
            return {
                "status": "success",
                "status_code": response.status_code,
                "response_time": f"{response_time:.2f}ms",
                "content_length": len(response.content)
            }
    except Exception as e:
        return {"status": "failed", "error": str(e)}

async def test_url(url):
    """全面测试单个URL"""
    print(f"\n🔍 测试 {url}")
    print("-" * 50)
    
    # TCP连接测试
    tcp_result = await test_tcp_connection(url)
    print(f"TCP连接: {tcp_result['status']}")
    if tcp_result['status'] == 'success':
        print(f"  连接时间: {tcp_result['connect_time']}")
    else:
        print(f"  错误: {tcp_result['error']}")
    
    # SSL握手测试
    ssl_result = await test_ssl_handshake(url)
    print(f"SSL握手: {ssl_result['status']}")
    if ssl_result['status'] == 'success':
        print(f"  握手时间: {ssl_result['handshake_time']}")
        print(f"  证书有效: {ssl_result['cert_valid']}")
    else:
        print(f"  错误: {ssl_result['error']}")
    
    # HTTP响应测试
    http_result = await test_http_response(url)
    print(f"HTTP响应: {http_result['status']}")
    if http_result['status'] == 'success':
        print(f"  状态码: {http_result['status_code']}")
        print(f"  响应时间: {http_result['response_time']}")
        print(f"  内容长度: {http_result['content_length']} bytes")
    else:
        print(f"  错误: {http_result['error']}")
    
    # 总体评估
    overall_status = "✅ 可连接" if all([
        tcp_result['status'] == 'success',
        ssl_result['status'] == 'success', 
        http_result['status'] == 'success'
    ]) else "❌ 不可连接"
    
    print(f"\n总体状态: {overall_status}")
    return overall_status

async def main():
    """主测试函数"""
    print("🚀 开始测试网址连通性")
    print("=" * 60)
    
    results = {}
    for url in URLS:
        result = await test_url(url)
        results[url] = result
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    for url, status in results.items():
        print(f"{status} {url}")
    
    # 统计
    success_count = sum(1 for status in results.values() if "✅" in status)
    print(f"\n📈 统计: {success_count}/{len(URLS)} 个网址可连接")

if __name__ == "__main__":
    asyncio.run(main())