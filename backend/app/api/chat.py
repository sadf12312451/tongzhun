"""
AI聊天API - 整合RAG系统和DeepSeek LLM
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlmodel import Session, select
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
import json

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
        ai_response = await call_deepseek(enhanced_prompt)

        # 5. 添加AI回复到会话
        session.add_message("assistant", ai_response["content"])

        # 6. 构建响应
        response_data = {
            "status": "success",
            "message": ai_response["content"],
            "sources": [],
            "suggestions": [],
            "confidence": ai_response.get("confidence", 0.8)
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


async def call_deepseek(prompt: str) -> Dict[str, Any]:
    """调用DeepSeek API"""
    import httpx

    # 获取API密钥
    api_key = deepseek_service._get_next_api_key()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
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
                    "confidence": 0.9
                }
            else:
                logger.error(f"DeepSeek API错误: {response.status_code}")
                raise Exception("API调用失败")

    except Exception as e:
        logger.error(f"调用DeepSeek失败: {e}")
        raise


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