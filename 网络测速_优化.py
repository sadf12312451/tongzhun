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
    # 尝试多种SSL配置
    ssl_configs = [
        ("默认配置", lambda: ssl.create_default_context()),
        ("最低安全要求", lambda: ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)),
        ("兼容模式", lambda: ssl.SSLContext(ssl.PROTOCOL_TLS))
    ]
    
    for config_name, context_factory in ssl_configs:
        try:
            context = context_factory()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            # 尝试不同的加密套件
            cipher_suites = [
                'DEFAULT',
                'ALL',
                'HIGH',
                'MEDIUM',
                'LOW',
                'DEFAULT:@SECLEVEL=0',
                'ECDHE+AESGCM',
                'RSA+AESGCM',
                'AES256-SHA'
            ]
            
            for cipher in cipher_suites:
                try:
                    context.set_ciphers(cipher)
                    start_time = time.time()
                    with socket.create_connection((hostname, port), timeout=10) as sock:
                        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                            end_time = time.time()
                            return True, end_time - start_time, f"{config_name} - Cipher: {ssock.cipher()}, Version: {ssock.version()}"
                except ssl.SSLError:
                    continue
                    
        except Exception as e:
            continue
    
    return False, "所有SSL配置都失败", None

def test_tls_versions(hostname, port):
    """测试不同TLS版本"""
    tls_versions = [
        ("TLSv1.3", ssl.PROTOCOL_TLS_CLIENT),
        ("TLSv1.2", ssl.PROTOCOL_TLSv1_2),
        ("TLSv1.1", ssl.PROTOCOL_TLSv1_1),
        ("TLSv1.0", ssl.PROTOCOL_TLSv1)
    ]
    
    for version_name, protocol in tls_versions:
        try:
            context = ssl.SSLContext(protocol)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            start_time = time.time()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    end_time = time.time()
                    return True, end_time - start_time, f"{version_name} - Cipher: {ssock.cipher()}, Version: {ssock.version()}"
        except Exception as e:
            print(f"   {version_name} 失败: {str(e)[:100]}")
            continue
    
    return False, "所有TLS版本都失败", None

def diagnose_ssl_issue(hostname, port):
    """诊断SSL问题"""
    print("\n7. SSL问题诊断...")
    
    # 检查服务器基本信息
    try:
        # 获取服务器证书信息
        cert = ssl.get_server_certificate((hostname, port))
        print(f"✓ 获取到服务器证书")
        
        # 解析证书信息
        x509 = ssl.PEM_cert_to_DER_cert(cert)
        print(f"   证书格式: PEM")
    except Exception as e:
        print(f"✗ 无法获取服务器证书: {e}")
    
    # 检查支持的协议
    print("\n   支持的SSL/TLS协议:")
    for protocol_name in ['TLSv1_3', 'TLSv1_2', 'TLSv1_1', 'TLSv1', 'SSLv3', 'SSLv2']:
        if hasattr(ssl, f'PROTOCOL_{protocol_name}'):
            print(f"   - {protocol_name}")
    
    # 检查可用的加密套件
    print("\n   可用的加密套件:")
    try:
        context = ssl.create_default_context()
        ciphers = context.get_ciphers()
        for cipher in ciphers[:5]:  # 只显示前5个
            print(f"   - {cipher['name']}")
        if len(ciphers) > 5:
            print(f"   - ... 还有 {len(ciphers)-5} 个加密套件")
    except Exception as e:
        print(f"   无法获取加密套件列表: {e}")
    
    # 尝试最基础的连接
    print("\n   尝试最基础的SSL连接...")
    try:
        # 使用最宽松的配置
        context = ssl.SSLContext(ssl.PROTOCOL_TLS)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        context.set_ciphers('ALL')
        
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                print(f"✓ 基础连接成功!")
                print(f"   协议版本: {ssock.version()}")
                print(f"   加密套件: {ssock.cipher()}")
    except Exception as e:
        print(f"✗ 基础连接失败: {e}")

hostname = 'q.quuvv.cn'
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
success, result, info = test_ssl_connection(hostname, port)
if success:
    print(f"✓ SSL连接成功! 延迟: {result:.3f}秒")
    print(f"   {info}")
else:
    print(f"✗ SSL连接失败: {result}")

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

# 添加SSL问题诊断
diagnose_ssl_issue(hostname, port)

print("\n" + "=" * 50)
print("测试完成！")