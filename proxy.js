const http = require('http');
const https = require('https');
const url = require('url');
const tls = require('tls');

// 目标配置
const TARGET_HOST = 'anyrouter.top';
const TARGET_URL = 'https://anyrouter.top';

// 伪装头：尽可能模仿 Windows Chrome
const FAKE_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/json,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Pragma': 'no-cache'
};

const server = http.createServer((clientReq, clientRes) => {
    console.log(`收到请求: ${clientReq.method} ${clientReq.url}`);

    const options = {
        ...url.parse(TARGET_URL + clientReq.url),
        method: clientReq.method,
        headers: {
            ...clientReq.headers,
            ...FAKE_HEADERS,
            'host': TARGET_HOST,
        },
        // 【关键修复】显式指定 SNI，告诉防火墙我们要访问谁
        servername: TARGET_HOST, 
        
        // 忽略证书错误（因为走了 cpolar 隧道）
        rejectUnauthorized: false,
        
        // 尝试兼容更多加密套件，防止因加密算法不支持被踢
        ciphers: 'DEFAULT:@SECLEVEL=0' 
    };

    // 删除可能暴露身份的头
    delete options.headers['via'];
    delete options.headers['x-forwarded-for'];

    const proxyReq = https.request(options, (proxyRes) => {
        console.log(`目标响应状态: ${proxyRes.statusCode}`);
        
        // 将响应头回写给客户端
        const headers = proxyRes.headers;
        clientRes.writeHead(proxyRes.statusCode, headers);
        proxyRes.pipe(clientRes);
    });

    proxyReq.on('error', (e) => {
        console.error('代理请求发生错误:', e.message);
        console.error('错误代码:', e.code);
        // 尝试优雅地结束请求
        if (!clientRes.headersSent) {
            clientRes.statusCode = 502;
            clientRes.end('Proxy Error: ' + e.message);
        }
    });

    // 设置超时
    proxyReq.setTimeout(30000, () => {
        console.error('请求超时');
        proxyReq.destroy();
    });

    clientReq.pipe(proxyReq);
});

// 监听端口
const PORT = 3000;
server.listen(PORT, () => {
    console.log(`-----------------------------------------`);
    console.log(`🔥 伪装增强版代理已启动: http://127.0.0.1:${PORT}`);
    console.log(`🎯 目标地址: ${TARGET_URL}`);
    console.log(`-----------------------------------------`);
});