"""
AI聊天API - 整合RAG系统和DeepSeek LLM
支持流式输出，避免前端长时间等待
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from typing import List, Optional, Dict, Any, AsyncGenerator
from datetime import datetime
import logging
import json
import asyncio

from app.db.database import get_session
from app.models import User
from app.core.security import get_current_user
from app.services.rag_service import RAGService
from app.services.deepseek_service import deepseek_service
from app.core.knowledge_graph import KnowledgeGraph

router = APIRouter(prefix="/api/chat", tags=["AI聊天"])
logger = logging.getLogger(__name__)

# 初始化服务
rag_service = None
kg = None

try:
    rag_service = RAGService()
    logger.info("RAG服务初始化成功")
except Exception as e:
    logger.error(f"RAG服务初始化失败: {e}")

try:
    kg = KnowledgeGraph()
    kg.load_from_files()
    logger.info("知识图谱加载成功")
except Exception as e:
    logger.error(f"知识图谱加载失败: {e}")


class ChatMessage:
    """聊天消息"""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.timestamp = datetime.now()


class ChatSession:
    """聊天会话管理"""
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.messages: List[ChatMessage] = []
        self.context = {}

    def add_message(self, role: str, content: str):
        self.messages.append(ChatMessage(role, content))
        # 只保留最近的10条消息作为上下文
        if len(self.messages) > 20:
            self.messages = self.messages[-20:]

    def get_context(self) -> str:
        """获取对话上下文"""
        context_messages = []
        for msg in self.messages[-6:]:  # 最近3轮对话
            context_messages.append(f"{msg.role}: {msg.content}")
        return "\n".join(context_messages)


# 会话存储（简单的内存存储，生产环境应该使用Redis等）
chat_sessions: Dict[str, ChatSession] = {}


@router.post("/send", summary="发送消息")
async def send_message(
    message: str = Body(..., embed=True),
    session_id: Optional[str] = Body(None, embed=True),
    current_user: User = Depends(get_current_user)
):
    """
    发送消息并获取AI回复

    Args:
        message: 用户消息
        session_id: 会话ID（可选）

    Returns:
        AI回复内容
    """
    # 获取或创建会话
    user_id = current_user.id
    session_key = f"{user_id}_{session_id}" if session_id else user_id

    if session_key not in chat_sessions:
        chat_sessions[session_key] = ChatSession(user_id)

    session = chat_sessions[session_key]

    # 添加用户消息到会话
    session.add_message("user", message)

    try:
        # 1. 使用RAG搜索相关知识
        rag_results = []
        if rag_service:
            try:
                rag_results = rag_service.search(message, k=3)
                logger.info(f"RAG搜索返回 {len(rag_results)} 条结果")
            except Exception as e:
                logger.error(f"RAG搜索失败: {e}")

        # 2. 从知识图谱获取相关信息
        kg_info = ""
        if kg:
            try:
                # 尝试提取年龄信息
                age_months = None
                for age in range(24, 73):  # 2-6岁
                    if f"{age//12}岁" in message or f"{age}个月" in message:
                        age_months = age
                        break

                if age_months:
                    standards = kg.get_assessment_standards(age_months)
                    if standards:
                        kg_info = f"相关发展标准：{json.dumps(standards[:2], ensure_ascii=False)}"
            except Exception as e:
                logger.error(f"知识图谱查询失败: {e}")

        # 3. 构建增强的提示词
        enhanced_prompt = await build_enhanced_prompt(
            message=message,
            rag_results=rag_results,
            kg_info=kg_info,
            context=session.get_context()
        )

        # 4. 调用DeepSeek生成回复
        ai_response = await call_deepseek(enhanced_prompt, message)

        # 5. 添加AI回复到会话
        session.add_message("assistant", ai_response["content"])

        # 6. 构建响应
        response_data = {
            "status": "success",
            "message": ai_response["content"],
            "sources": [],
            "suggestions": [],
            "confidence": ai_response.get("confidence", 0.8),
            "model_used": ai_response.get("model_used", "deepseek-chat")  # 记录使用的模型
        }

        # 添加来源信息
        if rag_results:
            response_data["sources"] = [
                {
                    "title": r.get("title", "政策文档"),
                    "content": r.get("content", "")[:200] + "...",
                    "relevance": r.get("relevance", 0.5)
                }
                for r in rag_results[:2]
            ]

        # 添加快速建议
        response_data["suggestions"] = generate_suggestions(message, ai_response["content"])

        return response_data

    except Exception as e:
        logger.error(f"处理消息失败: {e}")
        # 返回备用响应
        fallback_response = generate_fallback_response(message)
        session.add_message("assistant", fallback_response)

        return {
            "status": "partial",
            "message": fallback_response,
            "sources": [],
            "suggestions": [],
            "confidence": 0.3
        }


@router.post("/clear", summary="清除会话")
async def clear_session(
    session_id: Optional[str] = Body(None, embed=True),
    current_user: User = Depends(get_current_user)
):
    """清除聊天会话历史"""
    user_id = current_user.id
    session_key = f"{user_id}_{session_id}" if session_id else user_id

    if session_key in chat_sessions:
        del chat_sessions[session_key]

    return {"status": "success", "message": "会话已清除"}


@router.get("/history", summary="获取聊天历史")
async def get_chat_history(
    session_id: Optional[str] = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user)
):
    """获取聊天历史"""
    user_id = current_user.id
    session_key = f"{user_id}_{session_id}" if session_id else user_id

    if session_key not in chat_sessions:
        return {
            "status": "success",
            "messages": [],
            "total": 0
        }

    session = chat_sessions[session_key]
    messages = []

    for msg in session.messages[-limit:]:
        messages.append({
            "role": msg.role,
            "content": msg.content,
            "timestamp": msg.timestamp.isoformat()
        })

    return {
        "status": "success",
        "messages": messages,
        "total": len(messages)
    }


async def build_enhanced_prompt(
    message: str,
    rag_results: list,
    kg_info: str,
    context: str
) -> str:
    """构建增强的提示词"""

    prompt_parts = []

    # 1. 系统提示
    system_prompt = """你是一位专业的幼儿教育AI助手，具有以下特点：
1. 熟悉《3-6岁儿童学习与发展指南》和WS/T 580-2017等国家标准
2. 能够根据幼儿年龄提供个性化的发展建议
3. 回答专业、温暖、实用
4. 重视家园共育，提供可操作的建议"""

    prompt_parts.append(system_prompt)

    # 2. 添加RAG搜索结果
    if rag_results:
        prompt_parts.append("\n相关政策和标准：")
        for r in rag_results[:2]:
            prompt_parts.append(f"- {r.get('content', '')[:300]}")

    # 3. 添加知识图谱信息
    if kg_info:
        prompt_parts.append(f"\n{kg_info}")

    # 4. 添加对话上下文
    if context:
        prompt_parts.append(f"\n最近对话：\n{context}")

    # 5. 用户问题
    prompt_parts.append(f"\n用户问题：{message}")
    prompt_parts.append("\n请根据以上信息，为用户提供专业、详细的解答。")

    return "\n".join(prompt_parts)


async def call_deepseek(prompt: str, user_message: str = "") -> Dict[str, Any]:
    """调用DeepSeek API - 支持智能模型切换"""
    import httpx
    import os

    # 智能选择模型
    # 检测是否为复杂问题或需要深度分析
    complex_keywords = ["为什么", "怎么办", "如何解决", "深入分析", "详细说明", "比较", "评估"]
    simple_keywords = ["是什么", "定义", "标准", "范围"]

    use_reasoning = False

    # 基于用户消息判断
    if user_message:
        if any(keyword in user_message for keyword in complex_keywords):
            use_reasoning = True
            logger.info("⚡ 检测到复杂问题 -> 使用深度推理模型 (R1)")
        elif len(user_message) > 100:  # 长问题
            use_reasoning = True
            logger.info("📝 检测到长问题 -> 使用深度推理模型 (R1)")
        else:
            logger.info("🚀 简单问题 -> 使用快速模型 (V3)")

    # 选择模型
    model = deepseek_service.MODEL_REASONING if use_reasoning else deepseek_service.MODEL_FAST

    # 获取API密钥
    api_key = deepseek_service._get_next_api_key()

    # 配置代理（如果环境变量中有设置）
    proxies = None
    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")

    if http_proxy or https_proxy:
        proxies = {
            "http://": http_proxy,
            "https://": https_proxy
        }
        logger.info(f"使用代理: {proxies}")

    # 重试配置
    max_retries = 3
    retry_delay = 1  # 秒

    for attempt in range(max_retries):
        try:
            # 配置客户端
            client_config = {
                "timeout": 60.0,
                "follow_redirects": True
            }

            # 如果有代理，添加到配置
            if proxies:
                client_config["proxies"] = proxies

            async with httpx.AsyncClient(**client_config) as client:
                response = await client.post(
                    "https://api.deepseek.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {
                                "role": "system",
                                "content": "你是一位专业的幼儿教育AI助手，请用温暖、专业的语言回答用户问题。"
                            },
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        "temperature": 0.7,
                        "max_tokens": 800
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    return {
                        "content": result["choices"][0]["message"]["content"],
                        "confidence": 0.95 if use_reasoning else 0.85,
                        "model_used": model
                    }
                elif response.status_code == 429:
                    # 速率限制，等待后重试
                    logger.warning(f"速率限制，等待 {retry_delay} 秒后重试...")
                    import asyncio
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                    continue
                else:
                    logger.error(f"DeepSeek API错误: {response.status_code} - {response.text}")
                    if attempt < max_retries - 1:
                        continue
                    raise Exception(f"API调用失败: {response.status_code}")

        except httpx.ConnectError as e:
            logger.error(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                import asyncio
                await asyncio.sleep(retry_delay)
                retry_delay *= 2
                continue
            raise Exception(f"无法连接到DeepSeek API，请检查网络连接或代理设置")

        except httpx.TimeoutException as e:
            logger.error(f"超时错误 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                import asyncio
                await asyncio.sleep(retry_delay)
                continue
            raise Exception(f"DeepSeek API请求超时")

        except Exception as e:
            logger.error(f"调用DeepSeek失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                import asyncio
                await asyncio.sleep(retry_delay)
                continue
            raise

    # 如果所有重试都失败，抛出异常
    raise Exception("DeepSeek API调用失败，已达到最大重试次数")


def generate_fallback_response(message: str) -> str:
    """生成备用响应"""
    message_lower = message.lower()

    # 基于关键词的简单响应
    if "语言" in message:
        return """关于幼儿语言发展，我的建议是：

1. **多交流互动**：日常生活中多与孩子对话，使用规范的语言
2. **亲子阅读**：每天坚持15-20分钟的亲子阅读时间
3. **鼓励表达**：耐心倾听孩子说话，不要急于纠正
4. **游戏学习**：通过儿歌、故事等形式丰富词汇

如需更详细的建议，请提供孩子的具体年龄。"""

    elif "社交" in message or "社会" in message:
        return """关于培养幼儿社交能力：

1. **创造机会**：安排与同龄人互动的机会
2. **示范引导**：家长做好社交行为的榜样
3. **情绪管理**：教孩子认识和表达情绪
4. **规则意识**：在游戏中学习轮流、分享

建议根据孩子的具体表现制定个性化方案。"""

    elif "健康" in message or "身体" in message:
        return """关于幼儿健康发展：

1. **运动习惯**：保证每天户外活动时间
2. **营养均衡**：合理安排饮食，避免挑食
3. **作息规律**：建立稳定的作息时间
4. **安全意识**：教育基本的安全知识

具体建议需要结合孩子的年龄和发展情况。"""

    else:
        return """感谢您的提问。作为幼儿教育AI助手，我可以为您提供：

1. 幼儿发展评估建议
2. 教育活动设计方案
3. 行为问题解决策略
4. 家园共育指导

请您提供更具体的问题，如孩子的年龄、具体情况等，我将给出更准确的建议。"""


def generate_suggestions(user_message: str, ai_response: str) -> List[str]:
    """生成后续问题建议"""
    suggestions = []

    # 基于用户消息和AI回复生成建议
    if "语言" in user_message:
        suggestions.extend([
            "如何判断孩子语言发展是否正常？",
            "有哪些促进语言发展的游戏？",
            "孩子说话晚需要干预吗？"
        ])
    elif "社交" in user_message:
        suggestions.extend([
            "孩子不愿意和小朋友玩怎么办？",
            "如何培养孩子的同理心？",
            "幼儿园适应问题如何解决？"
        ])
    elif "评估" in user_message:
        suggestions.extend([
            "评估结果如何解读？",
            "多久进行一次发展评估？",
            "评估发现问题后如何改进？"
        ])
    else:
        # 通用建议
        suggestions.extend([
            "3-4岁幼儿发展关键指标有哪些？",
            "如何设计适龄的教育活动？",
            "家庭教育中常见的误区？"
        ])

    return suggestions[:3]  # 只返回3个建议


@router.get("/quick-questions", summary="获取快速问题")
async def get_quick_questions(
    category: Optional[str] = None
):
    """获取快速问题建议"""

    questions = {
        "development": [
            {
                "id": 1,
                "category": "语言发展",
                "text": "3-4岁幼儿语言发展标准是什么？",
                "icon": "message"
            },
            {
                "id": 2,
                "category": "社会性发展",
                "text": "如何培养孩子的社交能力？",
                "icon": "users"
            },
            {
                "id": 3,
                "category": "认知发展",
                "text": "如何判断孩子的认知发展水平？",
                "icon": "brain"
            }
        ],
        "behavior": [
            {
                "id": 4,
                "category": "行为问题",
                "text": "孩子注意力不集中怎么办？",
                "icon": "alert"
            },
            {
                "id": 5,
                "category": "情绪管理",
                "text": "如何帮助孩子管理情绪？",
                "icon": "heart"
            }
        ],
        "education": [
            {
                "id": 6,
                "category": "教育活动",
                "text": "如何设计符合年龄的游戏活动？",
                "icon": "puzzle"
            },
            {
                "id": 7,
                "category": "家园共育",
                "text": "家长如何配合幼儿园教育？",
                "icon": "home"
            }
        ]
    }

    if category and category in questions:
        return {
            "status": "success",
            "questions": questions[category]
        }

    # 返回所有问题
    all_questions = []
    for cat_questions in questions.values():
        all_questions.extend(cat_questions)

    return {
        "status": "success",
        "questions": all_questions[:6]  # 返回6个问题
    }


# ==================== 流式输出功能 ====================

async def call_deepseek_stream(prompt: str, user_message: str = "") -> AsyncGenerator[str, None]:
    """
    流式调用DeepSeek API

    Args:
        prompt: 增强的提示词
        user_message: 用户原始消息

    Yields:
        流式返回的文本片段
    """
    import httpx
    import os

    # 智能选择模型
    complex_keywords = ["为什么", "怎么办", "如何解决", "深入分析", "详细说明", "比较", "评估"]

    use_reasoning = False
    if user_message:
        if any(keyword in user_message for keyword in complex_keywords):
            use_reasoning = True
            logger.info("⚡ 检测到复杂问题 -> 使用深度推理模型 (R1)")
        elif len(user_message) > 100:
            use_reasoning = True
            logger.info("📝 检测到长问题 -> 使用深度推理模型 (R1)")
        else:
            logger.info("🚀 简单问题 -> 使用快速模型 (V3)")

    model = deepseek_service.MODEL_REASONING if use_reasoning else deepseek_service.MODEL_FAST
    api_key = deepseek_service._get_next_api_key()

    # 配置代理
    proxies = None
    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")

    if http_proxy or https_proxy:
        proxies = {
            "http://": http_proxy,
            "https://": https_proxy
        }

    # 配置客户端
    client_config = {
        "timeout": 60.0,
        "follow_redirects": True
    }
    if proxies:
        client_config["proxies"] = proxies

    try:
        async with httpx.AsyncClient(**client_config) as client:
            async with client.stream(
                "POST",
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一位专业的幼儿教育AI助手，请用温暖、专业的语言回答用户问题。"
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 800,
                    "stream": True  # 启用流式输出
                }
            ) as response:
                if response.status_code == 200:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]  # 移除 "data: " 前缀

                            if data_str == "[DONE]":
                                break

                            try:
                                data = json.loads(data_str)
                                delta = data.get("choices", [{}])[0].get("delta", {})
                                content = delta.get("content", "")

                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                continue
                else:
                    error_msg = f"API错误: {response.status_code}"
                    logger.error(error_msg)
                    yield f"\n\n抱歉，AI服务暂时不可用。({error_msg})"

    except Exception as e:
        logger.error(f"流式调用DeepSeek失败: {e}")
        yield f"\n\n抱歉，连接AI服务时出现问题。"


@router.post("/stream", summary="流式聊天（推荐）")
async def stream_chat(
    message: str = Body(..., embed=True),
    session_id: Optional[str] = Body(None, embed=True),
    current_user: User = Depends(get_current_user)
):
    """
    流式发送消息并获取AI回复
    使用SSE（Server-Sent Events）实现流式输出，避免前端长时间等待

    Args:
        message: 用户消息
        session_id: 会话ID（可选）

    Returns:
        StreamingResponse: SSE流式响应
    """

    async def generate_stream() -> AsyncGenerator[str, None]:
        """生成SSE事件流"""
        try:
            # 获取或创建会话
            user_id = current_user.id
            session_key = f"{user_id}_{session_id}" if session_id else user_id

            if session_key not in chat_sessions:
                chat_sessions[session_key] = ChatSession(user_id)

            session = chat_sessions[session_key]
            session.add_message("user", message)

            # 1. 发送开始事件
            yield f"data: {json.dumps({'type': 'start', 'message': '正在思考...'}, ensure_ascii=False)}\n\n"
            await asyncio.sleep(0.1)

            # 2. RAG搜索
            rag_results = []
            if rag_service:
                try:
                    rag_results = rag_service.search(message, k=3)
                    logger.info(f"RAG搜索返回 {len(rag_results)} 条结果")

                    # 发送RAG结果事件
                    yield f"data: {json.dumps({'type': 'rag', 'count': len(rag_results)}, ensure_ascii=False)}\n\n"
                except Exception as e:
                    logger.error(f"RAG搜索失败: {e}")

            # 3. 知识图谱查询
            kg_info = ""
            if kg:
                try:
                    age_months = None
                    for age in range(24, 73):
                        if f"{age//12}岁" in message or f"{age}个月" in message:
                            age_months = age
                            break

                    if age_months:
                        standards = kg.get_assessment_standards(age_months)
                        if standards:
                            kg_info = f"相关发展标准：{json.dumps(standards[:2], ensure_ascii=False)}"
                except Exception as e:
                    logger.error(f"知识图谱查询失败: {e}")

            # 4. 构建增强的提示词
            enhanced_prompt = await build_enhanced_prompt(
                message=message,
                rag_results=rag_results,
                kg_info=kg_info,
                context=session.get_context()
            )

            # 5. 发送内容开始事件
            yield f"data: {json.dumps({'type': 'content_start'}, ensure_ascii=False)}\n\n"

            # 6. 流式生成AI回复
            full_response = ""
            chunk_counter = 0
            async for chunk in call_deepseek_stream(enhanced_prompt, message):
                full_response += chunk

                # 将chunk拆分成更小的片段（每次发送1个字符），模拟打字机效果
                for char in chunk:
                    chunk_counter += 1

                    # 发送内容片段
                    event_data = json.dumps({'type': 'content', 'text': char}, ensure_ascii=False)
                    yield f"data: {event_data}\n\n"

                    # 记录日志
                    if chunk_counter % 50 == 0:
                        logger.info(f"已发送 {chunk_counter} 个字符")

                    # 快速延迟，让浏览器有时间处理
                    await asyncio.sleep(0.01)  # 10ms = 约100字符/秒

            # 7. 保存完整回复到会话
            session.add_message("assistant", full_response)

            # 8. 生成建议
            suggestions = generate_suggestions(message, full_response)

            # 9. 发送完成事件
            completion_data = {
                "type": "done",
                "suggestions": suggestions,
                "sources": [
                    {
                        "title": r.get("title", "政策文档"),
                        "content": r.get("content", "")[:200] + "...",
                        "relevance": r.get("relevance", 0.5)
                    }
                    for r in rag_results[:2]
                ] if rag_results else []
            }
            yield f"data: {json.dumps(completion_data, ensure_ascii=False)}\n\n"

        except Exception as e:
            logger.error(f"流式处理失败: {e}")
            # 发送错误事件
            error_data = {
                "type": "error",
                "message": generate_fallback_response(message)
            }
            yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # 禁用nginx缓冲
        }
    )