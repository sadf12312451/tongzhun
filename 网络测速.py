import ssl
import socket
import urllib.request
import time

def test_tcp_connection(hostname, port):
    """测试TCP连接"""
    try:
        start_time = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((hostname, port))
        end_time = time.time()
        sock.close()
        return True, end_time - start_time
    except Exception as e:
        return False, str(e)

def test_ssl_connection(hostname, port):
    """测试SSL连接"""
    try:
        # 方法1: 使用urllib
        start_time = time.time()
        response = urllib.request.urlopen(f'https://{hostname}:{port}/', timeout=10)
        end_time = time.time()
        return True, end_time - start_time, f"Status: {response.status}"
    except Exception as e:
        return False, str
        (e), None

def test_simple_ssl(hostname, port):
    """简化SSL测试"""
    try:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
        start_time = time.time()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                end_time = time.time()
                return True, end_time - start_time, f"Cipher: {ssock.cipher()}, Version: {ssock.version()}"
    except Exception as e:
        return False, str(e), None



hostname = 'anyrouter.top'
port = 443

print(f"测试连接到 {hostname}:{port}")
print("=" * 50)

# 测试TCP连接
print("1. 测试TCP连接...")
success, result = test_tcp_connection(hostname, port)
if success:
    print(f"✓ TCP连接成功! 延迟: {result:.3f}秒")
else:
    print(f"✗ TCP连接失败: {result}")

print("\n2. 测试SSL连接...")
success, result, info = test_simple_ssl(hostname, port)
if success:
    print(f"✓ SSL连接成功! 延迟: {result:.3f}秒")
    print(f"   {info}")
else:
    print(f"✗ SSL连接失败: {result}")

print("\n3. 测试最低安全要求的SSL...")
success, result, info = test_ssl_with_minimum(hostname, port)
if success:
    print(f"✓ 最低安全SSL连接成功! 延迟: {result:.3f}秒")
    print(f"   {info}")
else:
    print(f"✗ 最低安全SSL连接失败: {result}")

print("\n4. 测试不同TLS版本...")
success, result, info = test_tls_versions(hostname, port)
if success:
    print(f"✓ TLS连接成功! 延迟: {result:.3f}秒")
    print(f"   {info}")
else:
    print(f"✗ TLS连接失败: {result}")

print("\n5. 测试HTTP请求...")
# 方法1: 禁用证书验证
try:
    import ssl
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    start_time = time.time()
    response = urllib.request.urlopen(f'https://{hostname}/', timeout=10, context=ssl_context)
    end_time = time.time()
    print(f"✓ HTTP请求成功! 延迟: {end_time - start_time:.3f}秒")
    print(f"   状态码: {response.status}")
    # 读取响应内容的前100个字符
    content = response.read(100).decode('utf-8', errors='ignore')
    print(f"   响应预览: {content[:50]}...")
except Exception as e:
    print(f"✗ HTTP请求失败: {e}")

# 方法2: 使用requests库（如果可用）
print("\n6. 使用requests库测试...")
try:
    import requests
    start_time = time.time()
    response = requests.get(f'https://{hostname}/', timeout=10, verify=False)
    end_time = time.time()
    print(f"✓ requests请求成功! 延迟: {end_time - start_time:.3f}秒")
    print(f"   状态码: {response.status_code}")
    print(f"   响应预览: {response.text[:50]}...")
except ImportError:
    print("   requests库未安装，跳过此测试")
except Exception as e:
    print(f"✗ requests请求失败: {e}")