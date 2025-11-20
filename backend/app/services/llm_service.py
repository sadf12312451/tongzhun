"""
LLM 服务层
使用 DeepSeek API 进行文本生成和分析
"""

import os
import json
import random
from typing import Dict, List, Optional, Any
from openai import OpenAI
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LLMService:
    """LLM 服务类，封装 DeepSeek API 调用"""

    def __init__(self):
        """初始化 LLM 服务"""
        # DeepSeek API 密钥池
        self.api_keys = [
            "sk-2f6a14e4b8f44dc892e753130b241acf",
            "sk-0271869f1a9a48d0923d1ba879438151",
            "sk-98bd4ff2f82e4e4d9388157786f36fa4",
            "sk-08128412060c435085508f24dc59b495",
            "sk-c7b0a95601614a46a4939eaee7285781"
        ]

        # 随机选择一个 API 密钥（负载均衡）
        self.current_api_key = random.choice(self.api_keys)
        self.api_key_index = 0

        # 初始化 OpenAI 客户端（DeepSeek 兼容 OpenAI API）
        self.client = OpenAI(
            api_key=self.current_api_key,
            base_url="https://api.deepseek.com"
        )

        # 模型配置
        self.model = "deepseek-chat"  # DeepSeek 模型名��
        self.max_tokens = 4096
        self.temperature = 0.7

        logger.info(f"✅ LLM 服务初始化成功，使用 DeepSeek 模型: {self.model}")

    def _rotate_api_key(self):
        """轮换 API 密钥"""
        self.api_key_index = (self.api_key_index + 1) % len(self.api_keys)
        self.current_api_key = self.api_keys[self.api_key_index]
        self.client = OpenAI(
            api_key=self.current_api_key,
            base_url="https://api.deepseek.com"
        )
        logger.info(f"切换到 API 密钥 #{self.api_key_index + 1}")

    def _call_llm(self, messages: List[Dict], retry_count: int = 3) -> Optional[str]:
        """调用 LLM API"""
        for attempt in range(retry_count):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                return response.choices[0].message.content

            except Exception as e:
                logger.warning(f"API 调用失败 (尝试 {attempt + 1}/{retry_count}): {e}")
                if attempt < retry_count - 1:
                    self._rotate_api_key()  # 切换 API 密钥
                else:
                    logger.error(f"所有重试失败: {e}")
                    return None

    def analyze_child_development(self,
                                  child_data: Dict,
                                  assessment_data: Dict,
                                  policy_references: List[Dict],
                                  observation_records: List[Dict] = None,
                                  historical_assessments: List[Dict] = None) -> Dict:
        """
        分析幼儿发展状况

        Args:
            child_data: 幼儿基本信息
            assessment_data: 评估数据
            policy_references: RAG 检索到的相关政策
            observation_records: 观察记录（可选）
            historical_assessments: 历史评估（可选）

        Returns:
            LLM 分析结果
        """
        # 构建系统提示词
        system_prompt = """你是一位专业的幼儿教育专家，具有丰富的儿童发展评估经验。
你需要根据国家政策标准，对幼儿的发展状况进行专业分析，并提供个性化的发展建议。

分析时请注意：
1. 严格参照《3-6岁儿童学习与发展指南》和《0-6岁儿童发育行为评估量表》
2. 结合幼儿的年龄、性别等个体差异
3. 提供具体、可操作的发展建议
4. 使用专业但易于家长理解的语言

请以 JSON 格式返回分析结果。"""

        # 构建用户提示词
        user_content = f"""
# 幼儿基本信息
姓名：{child_data.get('name')}
性别：{child_data.get('gender')}
年龄：{child_data.get('age_month')}个月
身高：{child_data.get('height')}cm
体重：{child_data.get('weight')}kg
班级：{child_data.get('class_name')}

# 当前评估结果
健康领域：{assessment_data.get('health_score')}/5.0
语言领域：{assessment_data.get('language_score')}/5.0
社会领域：{assessment_data.get('social_score')}/5.0
科学领域：{assessment_data.get('science_score')}/5.0
艺术领域：{assessment_data.get('art_score')}/5.0
"""

        # ⭐ 添加观察记录（如果有）
        if observation_records and len(observation_records) > 0:
            user_content += f"\n# 观察记录（最近{len(observation_records)}条）\n"
            for i, obs in enumerate(observation_records[:10], 1):  # 最多10条
                user_content += f"\n## 观察{i}（{obs.get('date')}）\n"
                user_content += f"领域：{obs.get('domain')}\n"
                user_content += f"内容：{obs.get('content')}\n"
                if obs.get('tags'):
                    user_content += f"标签：{', '.join(obs.get('tags'))}\n"
        else:
            user_content += "\n# 观察记录\n暂无观察记录\n"

        # ⭐ 添加历史评估（如果有）
        if historical_assessments and len(historical_assessments) > 0:
            user_content += f"\n# 历史评估记录（最近{len(historical_assessments)}次）\n"
            for i, hist in enumerate(historical_assessments, 1):
                user_content += f"\n## 评估{i}（{hist.get('date')}）\n"
                scores = hist.get('scores', {})
                user_content += f"健康：{scores.get('health')}/5.0 | "
                user_content += f"语言：{scores.get('language')}/5.0 | "
                user_content += f"社会：{scores.get('social')}/5.0 | "
                user_content += f"科学：{scores.get('science')}/5.0 | "
                user_content += f"艺术：{scores.get('art')}/5.0\n"
        else:
            user_content += "\n# 历史评估记录\n暂无历史评估\n"

        user_content += "\n# 相关政策标准参考\n"

        # 添加政策参考
        for i, ref in enumerate(policy_references[:3], 1):  # 只取前3个最相关的
            user_content += f"\n## 参考{i}：{ref.get('source', '政策文档')}\n"
            user_content += f"{ref.get('content', '')[:500]}...\n"  # 限制长度

        user_content += """
请基于以上信息，生成专业的幼儿发展分析报告。返回JSON格式，包含以下字段：
{
    "overall_evaluation": "整体发展水平评价（100字以内）",
    "development_stage": "发展阶段（如：正常发展/超前发展/需要关注）",
    "strengths": ["优势领域1", "优势领域2"],
    "areas_for_improvement": ["待提升领域1", "待提升领域2"],
    "detailed_analysis": {
        "health": "健康领域分析（150字）",
        "language": "语言领域分析（150字）",
        "social": "社会领域分析（150字）",
        "science": "科学领域分析（150字）",
        "art": "艺术领域分析（150字）"
    },
    "recommendations": [
        {
            "priority": 1,
            "domain": "领域",
            "activity": "具体活动建议",
            "reason": "建议原因",
            "expected_outcome": "预期效果"
        }
    ],
    "parent_guidance": "给家长的建议（200字）",
    "teacher_suggestions": "给教师的建议（200字）",
    "follow_up_plan": "后续跟进计划（100字）"
}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        # 调用 LLM
        response = self._call_llm(messages)

        if response:
            try:
                # 清理 markdown 代码块
                cleaned_response = response.strip()
                if cleaned_response.startswith("```json"):
                    cleaned_response = cleaned_response[7:]  # 移除 ```json
                elif cleaned_response.startswith("```"):
                    cleaned_response = cleaned_response[3:]  # 移除 ```
                if cleaned_response.endswith("```"):
                    cleaned_response = cleaned_response[:-3]  # 移除结尾的 ```
                cleaned_response = cleaned_response.strip()

                # 解析 JSON 响应
                result = json.loads(cleaned_response)
                result['generated_at'] = datetime.now().isoformat()
                result['model_used'] = self.model
                return result
            except json.JSONDecodeError:
                logger.error("LLM 返回的不是有效的 JSON 格式")
                # 返回原始文本
                return {
                    "raw_response": response,
                    "error": "JSON 解析失败",
                    "generated_at": datetime.now().isoformat()
                }
        else:
            # 返回默认分析结果
            return self._get_fallback_analysis(child_data, assessment_data)

    def extract_from_text(self, text: str) -> Dict:
        """
        从非结构化文本中提取评估信息

        Args:
            text: 教师评价文本

        Returns:
            提取的结构化数据
        """
        system_prompt = """你是一个专业的文本信息提取助手。
请从教师的评价文本中提取幼儿各领域的发展评分和关键信息。

评分范围是0-5分，其中：
- 0-1分：发展明显滞后
- 1-2分：发展滞后
- 2-3分：发展正常偏低
- 3-4分：发展正常
- 4-5分：发展优秀

如果文本中没有明确的分数，请根据描述推断合理的分数。"""

        user_content = f"""
请从以下教师评价中提取信息：

{text}

返回JSON格式：
{{
    "health_score": 0-5的分数,
    "language_score": 0-5的分数,
    "social_score": 0-5的分数,
    "science_score": 0-5的分数,
    "art_score": 0-5的分数,
    "key_observations": ["关键观察1", "关键观察2"],
    "teacher_notes": "教师评语摘要"
}}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        response = self._call_llm(messages)

        if response:
            try:
                # 清理 markdown 代码块
                cleaned_response = response.strip()
                if cleaned_response.startswith("```json"):
                    cleaned_response = cleaned_response[7:]
                elif cleaned_response.startswith("```"):
                    cleaned_response = cleaned_response[3:]
                if cleaned_response.endswith("```"):
                    cleaned_response = cleaned_response[:-3]
                cleaned_response = cleaned_response.strip()

                return json.loads(cleaned_response)
            except json.JSONDecodeError:
                logger.error("文本提取失败，使用默认值")

        # 返回默认值
        return {
            "health_score": 3.5,
            "language_score": 3.5,
            "social_score": 3.5,
            "science_score": 3.5,
            "art_score": 3.5,
            "key_observations": [],
            "teacher_notes": text[:200]
        }

    def generate_personalized_advice(self,
                                    analysis_result: Dict,
                                    child_age_month: int) -> List[Dict]:
        """
        生成个性化的活动建议

        Args:
            analysis_result: LLM 分析结果
            child_age_month: 幼儿月龄

        Returns:
            活动建议列表
        """
        age_group = "3-4岁" if child_age_month < 48 else "4-5岁" if child_age_month < 60 else "5-6岁"

        system_prompt = f"""你是一位资深的幼儿活动设计专家。
请根据幼儿的发展分析结果，设计适合{age_group}幼儿的活动方案。

活动设计原则：
1. 符合该年龄段的身心发展特点
2. 具有趣味性和可操作性
3. 能够促进薄弱领域的发展
4. 家庭可以轻松实施"""

        areas = analysis_result.get('areas_for_improvement', [])
        user_content = f"""
需要提升的领域：{', '.join(areas)}

请为每个领域设计2-3个具体的活动方案，返回JSON格式：
[
    {{
        "domain": "领域名称",
        "activity_name": "活动名称",
        "materials": ["材料1", "材料2"],
        "steps": ["步骤1", "步骤2", "步骤3"],
        "duration": "建议时长",
        "frequency": "建议频率",
        "tips": "实施要点"
    }}
]
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        response = self._call_llm(messages)

        if response:
            try:
                # 清理 markdown 代码块
                cleaned_response = response.strip()
                if cleaned_response.startswith("```json"):
                    cleaned_response = cleaned_response[7:]
                elif cleaned_response.startswith("```"):
                    cleaned_response = cleaned_response[3:]
                if cleaned_response.endswith("```"):
                    cleaned_response = cleaned_response[:-3]
                cleaned_response = cleaned_response.strip()

                return json.loads(cleaned_response)
            except json.JSONDecodeError:
                logger.error("活动建议生成失败")

        return []

    def _get_fallback_analysis(self, child_data: Dict, assessment_data: Dict) -> Dict:
        """获取兜底的分析结果"""
        avg_score = (
            assessment_data.get('health_score', 3.5) +
            assessment_data.get('language_score', 3.5) +
            assessment_data.get('social_score', 3.5) +
            assessment_data.get('science_score', 3.5) +
            assessment_data.get('art_score', 3.5)
        ) / 5

        return {
            "overall_evaluation": f"该幼儿整体发展水平{self._get_level_desc(avg_score)}，各领域发展较为均衡。",
            "development_stage": "正常发展" if avg_score >= 3.0 else "需要关注",
            "strengths": self._identify_strengths(assessment_data),
            "areas_for_improvement": self._identify_weaknesses(assessment_data),
            "detailed_analysis": {
                "health": f"健康领域得分{assessment_data.get('health_score')}分，建议加强体育锻炼。",
                "language": f"语言领域得分{assessment_data.get('language_score')}分，建议增加亲子阅读。",
                "social": f"社会领域得分{assessment_data.get('social_score')}分，建议多参与集体活动。",
                "science": f"科学领域得分{assessment_data.get('science_score')}分，建议开展科学小实验。",
                "art": f"艺术领域得分{assessment_data.get('art_score')}分，建议培养艺术兴趣。"
            },
            "recommendations": [
                {
                    "priority": 1,
                    "domain": "综合",
                    "activity": "户外探索活动",
                    "reason": "促进多领域协同发展",
                    "expected_outcome": "提升观察力和体能"
                }
            ],
            "parent_guidance": "建议家长多陪伴孩子，关注孩子的情感需求，创造良好的家庭教育环境。",
            "teacher_suggestions": "建议教师根据幼儿个体差异，制定个性化教育方案。",
            "follow_up_plan": "建议每月进行一次发展评估，及时调整教育策略。",
            "generated_at": datetime.now().isoformat(),
            "model_used": "fallback"
        }

    def _get_level_desc(self, score: float) -> str:
        """获取水平描述"""
        if score >= 4.5:
            return "优秀"
        elif score >= 4.0:
            return "良好"
        elif score >= 3.0:
            return "正常"
        elif score >= 2.0:
            return "偏低"
        else:
            return "需要重点关注"

    def _identify_strengths(self, assessment_data: Dict) -> List[str]:
        """识别优势领域"""
        domains = {
            "健康": assessment_data.get('health_score', 0),
            "语言": assessment_data.get('language_score', 0),
            "社会": assessment_data.get('social_score', 0),
            "科学": assessment_data.get('science_score', 0),
            "艺术": assessment_data.get('art_score', 0)
        }

        # 找出得分最高的两个领域
        sorted_domains = sorted(domains.items(), key=lambda x: x[1], reverse=True)
        return [f"{domain}领域" for domain, _ in sorted_domains[:2]]

    def _identify_weaknesses(self, assessment_data: Dict) -> List[str]:
        """识别待提升领域"""
        domains = {
            "健康": assessment_data.get('health_score', 0),
            "语言": assessment_data.get('language_score', 0),
            "社会": assessment_data.get('social_score', 0),
            "科学": assessment_data.get('science_score', 0),
            "艺术": assessment_data.get('art_score', 0)
        }

        # 找出得分最低的两个领域
        sorted_domains = sorted(domains.items(), key=lambda x: x[1])
        return [f"{domain}领域" for domain, _ in sorted_domains[:2]]


# 单例模式
_llm_service_instance = None


def get_llm_service() -> LLMService:
    """获取 LLM 服务单例"""
    global _llm_service_instance
    if _llm_service_instance is None:
        _llm_service_instance = LLMService()
    return _llm_service_instance