#!/usr/bin/env python3
"""
测试AI聊天功能
"""

import asyncio
import httpx
import json
import sys
from datetime import datetime

# 配置
BASE_URL = "http://localhost:8000"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# ANSI颜色代码
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"


def print_colored(message, color=RESET):
    """打印带颜色的消息"""
    print(f"{color}{message}{RESET}")


def print_header(title):
    """打印标题"""
    print(f"\n{BOLD}{'='*60}{RESET}")
    print(f"{BOLD}{title.center(60)}{RESET}")
    print(f"{BOLD}{'='*60}{RESET}\n")


async def login():
    """登录获取token"""
    print_colored("正在登录...", BLUE)
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
        )
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print_colored("✓ 登录成功", GREEN)
            return token
        else:
            print_colored(f"✗ 登录失败: {response.text}", RED)
            return None


async def test_chat_send_message(token):
    """测试发送聊天消息"""
    print_colored("\n📝 测试发送消息功能...", BLUE)

    test_messages = [
        "3-4岁幼儿语言发展标准是什么？",
        "如何培养孩子的社交能力？",
        "5岁儿童的认知发展特点",
        "孩子注意力不集中怎么办？"
    ]

    headers = {"Authorization": f"Bearer {token}"}
    session_id = f"test_session_{datetime.now().timestamp()}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, message in enumerate(test_messages, 1):
            print_colored(f"\n测试消息 {i}: {message}", YELLOW)

            try:
                response = await client.post(
                    f"{BASE_URL}/api/chat/send",
                    json={
                        "message": message,
                        "session_id": session_id
                    },
                    headers=headers
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") in ["success", "partial"]:
                        print_colored("✓ 发送成功", GREEN)
                        print(f"  AI回复: {data.get('message', '')[:200]}...")
                        print(f"  置信度: {data.get('confidence', 0)}")

                        # 显示来源
                        sources = data.get("sources", [])
                        if sources:
                            print(f"  参考来源: {len(sources)}个")
                            for source in sources[:2]:
                                print(f"    - {source.get('title', '未知')}")

                        # 显示建议
                        suggestions = data.get("suggestions", [])
                        if suggestions:
                            print(f"  建议问题:")
                            for sug in suggestions[:3]:
                                print(f"    - {sug}")
                    else:
                        print_colored(f"✗ 响应状态异常: {data.get('status')}", RED)
                else:
                    print_colored(f"✗ 请求失败: HTTP {response.status_code}", RED)
                    print(f"  错误详情: {response.text[:200]}")

            except Exception as e:
                print_colored(f"✗ 异常: {str(e)}", RED)

            # 短暂延迟避免请求过快
            await asyncio.sleep(2)

    return session_id


async def test_chat_history(token, session_id):
    """测试获取聊天历史"""
    print_colored("\n📚 测试获取聊天历史...", BLUE)

    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/chat/history",
            params={"session_id": session_id, "limit": 10},
            headers=headers
        )

        if response.status_code == 200:
            data = response.json()
            messages = data.get("messages", [])
            print_colored(f"✓ 获取成功，共 {len(messages)} 条消息", GREEN)

            for msg in messages[:5]:  # 只显示前5条
                role = "👤 用户" if msg["role"] == "user" else "🤖 AI"
                content = msg["content"][:100]
                print(f"  {role}: {content}...")
        else:
            print_colored(f"✗ 获取失败: {response.text}", RED)


async def test_quick_questions(token):
    """测试快速问题"""
    print_colored("\n💡 测试快速问题...", BLUE)

    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/chat/quick-questions",
            headers=headers
        )

        if response.status_code == 200:
            data = response.json()
            questions = data.get("questions", [])
            print_colored(f"✓ 获取成功，共 {len(questions)} 个快速问题", GREEN)

            for q in questions:
                print(f"  • {q.get('text', '未知问题')}")
                if q.get("category"):
                    print(f"    分类: {q['category']}")
        else:
            print_colored(f"✗ 获取失败: {response.text}", RED)


async def test_policy_search(token):
    """测试政策搜索（RAG）"""
    print_colored("\n🔍 测试RAG政策搜索...", BLUE)

    headers = {"Authorization": f"Bearer {token}"}

    search_queries = [
        ("4岁儿童语言发展标准", 48, "语言"),
        ("5岁儿童健康发展指标", 60, "健康"),
        ("3-4岁社会性发展目标", 42, "社会")
    ]

    async with httpx.AsyncClient() as client:
        for query, age_month, domain in search_queries:
            print_colored(f"\n搜索: {query}", YELLOW)

            response = await client.get(
                f"{BASE_URL}/api/v1/search/policy",
                params={
                    "query": query,
                    "k": 3,
                    "age_month": age_month,
                    "domain": domain
                },
                headers=headers
            )

            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                print_colored(f"✓ 搜索成功，找到 {len(results)} 条结果", GREEN)

                for i, result in enumerate(results[:2], 1):
                    print(f"  结果{i}: {result.get('content', '')[:150]}...")
            else:
                print_colored(f"✗ 搜索失败: {response.text[:200]}", RED)


async def test_clear_session(token, session_id):
    """测试清除会话"""
    print_colored("\n🗑️ 测试清除会话...", BLUE)

    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/chat/clear",
            json={"session_id": session_id},
            headers=headers
        )

        if response.status_code == 200:
            print_colored("✓ 会话清除成功", GREEN)
        else:
            print_colored(f"✗ 清除失败: {response.text}", RED)


async def test_deepseek_connection():
    """测试DeepSeek API连接"""
    print_colored("\n🔌 测试DeepSeek API连接...", BLUE)

    # 测试DeepSeek API
    api_keys = [
        "sk-2f6a14e4b8f44dc892e753130b241acf",
        "sk-0271869f1a9a48d0923d1ba879438151"
    ]

    test_prompt = "你好，请简单回复'我是AI助手'"

    for i, api_key in enumerate(api_keys[:2], 1):  # 只测试前2个密钥
        print_colored(f"测试API密钥 {i}...", YELLOW)

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.post(
                    "https://api.deepseek.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "deepseek-chat",
                        "messages": [
                            {"role": "user", "content": test_prompt}
                        ],
                        "temperature": 0.1,
                        "max_tokens": 50
                    }
                )

                if response.status_code == 200:
                    print_colored(f"✓ API密钥 {i} 有效", GREEN)
                    return True
                elif response.status_code == 429:
                    print_colored(f"⚠ API密钥 {i} 达到限流", YELLOW)
                else:
                    print_colored(f"✗ API密钥 {i} 无效: HTTP {response.status_code}", RED)

            except Exception as e:
                print_colored(f"✗ 连接失败: {str(e)}", RED)

    return False


async def main():
    """主测试流程"""
    print_header("AI聊天功能测试")

    # 1. 登录
    token = await login()
    if not token:
        print_colored("\n❌ 无法继续测试，请检查后端服务", RED)
        return

    # 2. 测试DeepSeek连接
    deepseek_ok = await test_deepseek_connection()
    if not deepseek_ok:
        print_colored("\n⚠️  DeepSeek API可能不可用，聊天功能可能降级", YELLOW)

    # 3. 测试聊天发送
    session_id = await test_chat_send_message(token)

    # 4. 测试聊天历史
    if session_id:
        await test_chat_history(token, session_id)

    # 5. 测试快速问题
    await test_quick_questions(token)

    # 6. 测试政策搜索
    await test_policy_search(token)

    # 7. 清除测试会话
    if session_id:
        await test_clear_session(token, session_id)

    # 总结
    print_header("测试完成")
    print_colored("✅ AI聊天功能测试完成！", GREEN)
    print("\n建议:")
    print("1. 检查后端日志查看详细信息")
    print("2. 确认RAG系统已初始化")
    print("3. 验证DeepSeek API密钥有效性")
    print("4. 在前端界面进行实际体验测试")


if __name__ == "__main__":
    # 检查后端服务
    print_colored("检查后端服务...", BLUE)
    try:
        import httpx
        response = httpx.get(f"{BASE_URL}/health", timeout=5.0)
        if response.status_code == 200:
            print_colored("✓ 后端服务正常", GREEN)
            asyncio.run(main())
        else:
            print_colored(f"✗ 后端服务异常: HTTP {response.status_code}", RED)
    except Exception as e:
        print_colored(f"✗ 无法连接到后端服务: {str(e)}", RED)
        print("\n请先启动后端服务:")
        print("cd /workspace/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")