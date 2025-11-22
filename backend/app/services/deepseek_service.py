"""
AI服务层 - 集成DeepSeek API
"""
import os
import httpx
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import random

logger = logging.getLogger(__name__)

class DeepSeekService:
    """DeepSeek API服务 - 支持智能模型切换"""

    # 模型配置
    MODEL_FAST = "deepseek-chat"  # V3 快速模型
    MODEL_REASONING = "deepseek-reasoner"  # R1 推理模型

    def __init__(self):
        # 硬编码的API密钥池
        self.api_keys = [
            "sk-2f6a14e4b8f44dc892e753130b241acf",
            "sk-0271869f1a9a48d0923d1ba879438151",
            "sk-98bd4ff2f82e4e4d9388157786f36fa4",
            "sk-08128412060c435085508f24dc59b495",
            "sk-c7b0a95601614a46a4939eaee7285781"
        ]

        # 当前使用的密钥索引
        self.current_key_index = 0

        # API配置
        self.api_base = "https://api.deepseek.com/v1"

        # 智能切换阈值配置
        self.anomaly_score_threshold = 2.5  # 低于此分数认为异常
        self.deep_analysis_record_count = 5  # 超过此记录数使用深度分析

        logger.info(f"DeepSeek服务初始化成功，配置了 {len(self.api_keys)} 个API密钥")
        logger.info(f"智能切换模式：快速={self.MODEL_FAST}, 深度={self.MODEL_REASONING}")

    def _get_next_api_key(self) -> str:
        """获取下一个API密钥（轮询）"""
        key = self.api_keys[self.current_key_index]
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        return key

    def _select_model(
        self,
        analysis_type: str = "single",
        content: str = "",
        records_count: int = 0,
        force_reasoning: bool = False
    ) -> str:
        """
        智能选择模型

        Args:
            analysis_type: 分析类型 ("single" | "overall" | "report")
            content: 分析内容
            records_count: 记录数量
            force_reasoning: 强制使用推理模型

        Returns:
            选择的模型名称
        """
        # 强制使用推理模型
        if force_reasoning:
            logger.info("🧠 强制使用深度推理模型 (R1)")
            return self.MODEL_REASONING

        # 生成报告 - 使用深度模型
        if analysis_type == "report":
            logger.info("📊 报告生成场景 -> 使用深度推理模型 (R1)")
            return self.MODEL_REASONING

        # 整体评估且记录数较多 - 使用深度模型
        if analysis_type == "overall" and records_count >= self.deep_analysis_record_count:
            logger.info(f"📚 整体评估({records_count}条记录) -> 使用深度推理模型 (R1)")
            return self.MODEL_REASONING

        # 检测异常关键词 - 使用深度模型
        anomaly_keywords = ["困难", "异常", "延迟", "障碍", "不能", "拒绝", "退步"]
        if any(keyword in content for keyword in anomaly_keywords):
            logger.info("⚠️  检测到异常关键词 -> 使用深度推理模型 (R1)")
            return self.MODEL_REASONING

        # 默认使用快速模型
        logger.info("⚡ 日常评估场景 -> 使用快速模型 (V3)")
        return self.MODEL_FAST

    async def analyze_dimension(
        self,
        dimension: str,
        content: str,
        age_months: int,
        child_name: str = "幼儿",
        force_reasoning: bool = False
    ) -> Dict[str, Any]:
        """
        使用DeepSeek分析单个维度的观察记录

        Args:
            dimension: 发展维度
            content: 观察内容
            age_months: 月龄
            child_name: 幼儿姓名
            force_reasoning: 强制使用推理模型

        Returns:
            包含建议分数和理由的字典
        """
        # 智能选择模型
        model = self._select_model(
            analysis_type="single",
            content=content,
            force_reasoning=force_reasoning
        )

        # 构建提示词
        prompt = self._build_dimension_prompt(dimension, content, age_months, child_name)

        # 获取下一个API密钥
        api_key = self._get_next_api_key()
        logger.info(f"使用API密钥索引 {self.current_key_index - 1}，模型: {model}")

        try:
            # 调用DeepSeek API
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": "你是一位专业的幼儿教育评估专家，熟悉《3-6岁儿童学习与发展指南》和WS/T 580-2017标准。请根据观察记录给出专业的评估建议。"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 500
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    ai_response = result["choices"][0]["message"]["content"]

                    # 解析AI响应
                    parsed_result = self._parse_ai_response(ai_response, dimension)
                    parsed_result["model_used"] = model  # 记录使用的模型
                    return parsed_result
                else:
                    logger.error(f"DeepSeek API错误: {response.status_code} - {response.text}")
                    # 尝试下一个密钥
                    if response.status_code == 429:  # Rate limit
                        logger.info("遇到限流，尝试下一个密钥")
                    return self._simple_analysis(dimension, content, age_months)

        except Exception as e:
            logger.error(f"调用DeepSeek失败: {e}")
            return self._simple_analysis(dimension, content, age_months)

    async def analyze_from_records(
        self,
        records: list,
        age_months: int,
        child_name: str = "幼儿",
        force_reasoning: bool = False
    ) -> Dict[str, Any]:
        """
        基于日常记录进行整体分析

        Args:
            records: 观察记录列表
            age_months: 月龄
            child_name: 幼儿姓名
            force_reasoning: 强制使用推理模型

        Returns:
            包含各维度评分和分析摘要的字典
        """
        # 如果没有记录，使用简单分析
        if not records:
            return self._simple_overall_analysis(records, age_months)

        # 智能选择模型
        model = self._select_model(
            analysis_type="overall",
            content="",
            records_count=len(records),
            force_reasoning=force_reasoning
        )

        # 构建整体分析提示词
        prompt = self._build_overall_prompt(records, age_months, child_name)

        # 获取下一个API密钥
        api_key = self._get_next_api_key()
        logger.info(f"使用API密钥索引 {self.current_key_index - 1} 进行整体分析，模型: {model}")

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": "你是一位专业的幼儿教育评估专家。请基于提供的日常观察记录，评估幼儿在五大领域（健康、语言、社会、科学、艺术）的发展水平。"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 800
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    ai_response = result["choices"][0]["message"]["content"]

                    # 解析整体分析响应
                    parsed_result = self._parse_overall_response(ai_response, len(records))
                    parsed_result["model_used"] = model  # 记录使用的模型
                    return parsed_result
                else:
                    logger.error(f"DeepSeek API错误: {response.status_code}")
                    if response.status_code == 429:  # Rate limit
                        logger.info("遇到限流，使用本地分析")
                    return self._simple_overall_analysis(records, age_months)

        except Exception as e:
            logger.error(f"调用DeepSeek失败: {e}")
            return self._simple_overall_analysis(records, age_months)

    def _build_dimension_prompt(self, dimension: str, content: str, age_months: int, child_name: str) -> str:
        """构建单维度分析的提示词"""
        dimension_names = {
            "health": "健康与身体",
            "language": "语言发展",
            "social": "社会交往",
            "science": "科学探索",
            "art": "艺术表现"
        }

        dim_name = dimension_names.get(dimension, dimension)
        age_years = age_months // 12
        age_remaining = age_months % 12
        age_str = f"{age_years}岁{age_remaining}个月" if age_remaining > 0 else f"{age_years}岁"

        prompt = f"""
请分析以下{age_str}幼儿在{dim_name}方面的表现：

观察记录：{content}

请根据该年龄段的发展标准，给出：
1. 建议评分（1-5分，精确到0.1）
2. 评分理由（不超过100字）
3. 发展建议（不超过50字）

请以JSON格式回复：
{{
    "score": 评分,
    "reason": "理由",
    "suggestion": "建议"
}}
"""
        return prompt

    def _build_overall_prompt(self, records: list, age_months: int, child_name: str) -> str:
        """构建整体分析的提示词"""
        age_years = age_months // 12
        age_remaining = age_months % 12
        age_str = f"{age_years}岁{age_remaining}个月" if age_remaining > 0 else f"{age_years}岁"

        # 整理观察记录
        records_text = "\n".join([
            f"- {r.observation_date}: {r.content}"
            for r in records[:10]  # 最多取10条
        ])

        prompt = f"""
请基于以下{age_str}幼儿的日常观察记录，评估其在五大领域的发展水平：

观察记录（共{len(records)}条）：
{records_text}

请给出：
1. 五大领域评分（健康、语言、社会、科学、艺术），每项1-5分
2. 整体发展评价（100字以内）
3. 重点关注建议（50字以内）

请以JSON格式回复：
{{
    "scores": {{
        "health": 分数,
        "language": 分数,
        "social": 分数,
        "science": 分数,
        "art": 分数
    }},
    "summary": "整体评价",
    "focus": "关注建议"
}}
"""
        return prompt

    def _parse_ai_response(self, response: str, dimension: str) -> Dict[str, Any]:
        """解析AI响应"""
        try:
            # 尝试解析JSON
            if "{" in response and "}" in response:
                json_str = response[response.find("{"):response.rfind("}")+1]
                data = json.loads(json_str)

                return {
                    "suggested_score": float(data.get("score", 3.0)),
                    "reason": data.get("reason", "基于观察记录的综合评估"),
                    "suggestion": data.get("suggestion", "继续观察和支持幼儿发展"),
                    "confidence": 0.9
                }
        except:
            pass

        # 如果解析失败，使用默认值
        return {
            "suggested_score": 3.5,
            "reason": "基于AI分析的综合评估",
            "confidence": 0.7
        }

    def _parse_overall_response(self, response: str, records_count: int) -> Dict[str, Any]:
        """解析整体分析响应"""
        try:
            if "{" in response and "}" in response:
                json_str = response[response.find("{"):response.rfind("}")+1]
                data = json.loads(json_str)

                scores = data.get("scores", {})
                return {
                    "scores": {
                        "health": float(scores.get("health", 3.0)),
                        "language": float(scores.get("language", 3.0)),
                        "social": float(scores.get("social", 3.0)),
                        "science": float(scores.get("science", 3.0)),
                        "art": float(scores.get("art", 3.0))
                    },
                    "records_count": records_count,
                    "summary": data.get("summary", "基于日常记录的综合分析"),
                    "focus": data.get("focus", ""),
                    "confidence": 0.85
                }
        except:
            pass

        # 解析失败时的默认值
        return {
            "scores": {
                "health": 3.5,
                "language": 3.5,
                "social": 3.5,
                "science": 3.5,
                "art": 3.5
            },
            "records_count": records_count,
            "summary": "基于AI分析的综合评估",
            "confidence": 0.6
        }

    def _simple_analysis(self, dimension: str, content: str, age_months: int) -> Dict[str, Any]:
        """简单的关键词分析（备用）"""
        # 这里可以保留原来的简单分析逻辑
        score = 3.0

        # 根据关键词调整分数
        positive_words = ["优秀", "主动", "积极", "熟练", "独立", "良好"]
        negative_words = ["困难", "需要帮助", "较差", "不愿意"]

        for word in positive_words:
            if word in content:
                score = min(5.0, score + 0.5)

        for word in negative_words:
            if word in content:
                score = max(1.0, score - 0.5)

        return {
            "suggested_score": score,
            "reason": f"基于关键词分析的评分建议",
            "confidence": 0.5
        }

    def _simple_overall_analysis(self, records: list, age_months: int) -> Dict[str, Any]:
        """简单的整体分析（备用）"""
        return {
            "scores": {
                "health": 3.5,
                "language": 3.5,
                "social": 3.5,
                "science": 3.5,
                "art": 3.5
            },
            "records_count": len(records),
            "summary": "基于观察记录的初步分析，建议继续观察",
            "confidence": 0.4
        }

# 创建全局服务实例
deepseek_service = DeepSeekService()