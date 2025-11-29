"""
增强型报告服务层
集成 LLM 和 RAG 系统，生成智能化评估报告
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from jinja2 import Template
import pandas as pd
import logging

from app.core.config import settings
from app.services.llm_service import get_llm_service
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class EnhancedReportService:
    """增强型报告生成服务 - 集成 LLM 分析"""

    def __init__(self, session):
        self.session = session
        self.report_dir = Path(settings.REPORT_DIR)
        self.report_dir.mkdir(parents=True, exist_ok=True)

        # 初始化 LLM 和 RAG 服务
        self.llm_service = get_llm_service()
        self.rag_service = RAGService()
        self.rag_service.initialize()

        logger.info("✅ 增强型报告服务初始化完成")

    async def generate_intelligent_report(self,
                                         assessment,
                                         report_type: str = "comprehensive",
                                         format: str = "html",
                                         use_llm: bool = True,
                                         generated_by: Optional[str] = None,
                                         observation_period: str = "1month",
                                         report_id: Optional[int] = None):
        """
        生成智能化报告

        Args:
            assessment: 评估记录
            report_type: 报告类型（comprehensive/development/comparison/intervention）
            format: 输出格式（html/pdf/markdown/json）
            use_llm: 是否使用 LLM 分析
            generated_by: 生成者用户ID
            observation_period: 观察记录时间范围（1week/1month/3months）
            report_id: 现有报告ID（如果提供，则更新而不是创建新报告）

        Returns:
            Report对象（已保存到数据库）
        """
        # Step 1: 准备基础数据（✅ 适配新数据库）
        from app.models import Child, Class, ChildHealthRecord
        from sqlmodel import select, col

        child = self.session.get(Child, assessment.child_id)
        if not child:
            raise ValueError(f"幼儿记录不存在: {assessment.child_id}")

        # 获取班级名称
        class_name = ""
        if child.class_id:
            class_obj = self.session.get(Class, child.class_id)
            if class_obj:
                class_name = class_obj.name

        # 查询最新健康记录
        health_record = None
        try:
            health_statement = select(ChildHealthRecord).where(
                ChildHealthRecord.child_id == assessment.child_id
            ).order_by(col(ChildHealthRecord.record_date).desc()).limit(1)
            health_records = self.session.exec(health_statement).all()
            if health_records:
                health_record = health_records[0]
                logger.info(f"✅ 找到幼儿 {child.name} 的健康记录")
        except Exception as e:
            logger.warning(f"查询健康记录失败: {e}")

        # 计算月龄
        age_months = child.calculated_age_months

        child_data = {
            'name': child.name,
            'gender': '男' if child.gender == 'male' else '女',
            'age_month': age_months,
            'height': health_record.height if health_record else None,
            'weight': health_record.weight if health_record else None,
            'bmi': health_record.bmi if health_record else None,
            'blood_type': health_record.blood_type if health_record else None,
            'vision_left': health_record.vision_left if health_record else None,
            'vision_right': health_record.vision_right if health_record else None,
            'allergies': health_record.allergies if health_record else None,
            'class_name': class_name
        }

        assessment_data = {
            'health_score': assessment.health_score,
            'language_score': assessment.language_score,
            'social_score': assessment.social_score,
            'science_score': assessment.science_score,
            'art_score': assessment.art_score
        }

        # Step 1.5: 查询观察记录和历史评估（⭐ 新增）
        observation_records = await self._get_observation_records(
            assessment.child_id,
            observation_period
        )

        historical_assessments = await self._get_historical_assessments(
            assessment.child_id,
            current_assessment_id=assessment.id
        )

        # Step 2: RAG 检索相关政策
        policy_references = await self._retrieve_policy_references(
            age_months,
            assessment_data
        )

        # Step 3: LLM 分析（如果启用）
        if use_llm:
            llm_analysis = await self._get_llm_analysis(
                child_data,
                assessment_data,
                policy_references,
                observation_records,  # ⭐ 传递观察记录
                historical_assessments  # ⭐ 传递历史评估
            )
        else:
            llm_analysis = None

        # Step 4: 生成报告内容
        report_content = await self._build_report_content(
            child_data,
            assessment_data,
            policy_references,
            llm_analysis,
            observation_records,  # ⭐ 传递观察记录
            historical_assessments  # ⭐ 传递历史评估
        )

        # Step 5: 生成报告文件（可选）
        file_path = None
        if format in ["html", "pdf", "markdown"]:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"intelligent_report_{assessment.id}_{timestamp}.{format}"
            file_path = self.report_dir / filename
            await self._generate_file(report_content, file_path, format)

        # Step 6: 保存报告记录到数据库
        from app.models import Report, ReportType, ReportFormat, ReportStatus

        # 映射报告类型 - 修正为与模型定义一致
        report_type_map = {
            "standard": ReportType.standard,
            "intelligent": ReportType.intelligent,
            "custom": ReportType.custom,
            # 兼容旧的命名
            "comprehensive": ReportType.intelligent,
            "development": ReportType.standard,
        }

        # 映射格式
        format_map = {
            "html": ReportFormat.html,
            "pdf": ReportFormat.pdf,
            "markdown": ReportFormat.markdown,
            "json": ReportFormat.json
        }

        # 如果提供了 report_id，更新现有报告；否则创建新报告
        if report_id:
            # 更新现有报告
            report = self.session.get(Report, report_id)
            if not report:
                raise ValueError(f"报告不存在: {report_id}")

            # 更新报告字段
            report.report_type = report_type_map.get(report_type, ReportType.intelligent)
            report.format = format_map.get(format, ReportFormat.html)
            report.title = f"{child_data['name']} - {'AI智能分析' if use_llm else '标准评估'}报告"
            report.content = json.dumps(report_content, ensure_ascii=False)
            report.file_path = str(file_path) if file_path else None
            report.status = ReportStatus.completed
            report.updated_at = datetime.utcnow()

            self.session.add(report)
            self.session.commit()
            self.session.refresh(report)

            logger.info(f"✅ 报告更新成功: Report ID={report.id}")
        else:
            # 创建新报告
            report = Report(
                assessment_id=assessment.id,
                child_id=assessment.child_id,  # 添加 child_id
                report_type=report_type_map.get(report_type, ReportType.intelligent),  # 默认使用 intelligent
                format=format_map.get(format, ReportFormat.html),
                title=f"{child_data['name']} - {'AI智能分析' if use_llm else '标准评估'}报告",
                content=json.dumps(report_content, ensure_ascii=False),  # 转换为JSON字符串
                file_path=str(file_path) if file_path else None,
                generated_by=generated_by,
                status=ReportStatus.completed  # 修正为小写
            )
            self.session.add(report)
            self.session.commit()
            self.session.refresh(report)

            logger.info(f"✅ 智能报告生成成功: Report ID={report.id}")

        return report

    async def _get_observation_records(self, child_id: int, period: str) -> List[Dict]:
        """
        查询观察记录

        Args:
            child_id: 幼儿ID
            period: 时间范围（1week/1month/3months）

        Returns:
            观察记录列表
        """
        from app.models import ObservationRecord
        from sqlmodel import select
        from datetime import timedelta

        # 计算时间范围
        period_days = {
            "1week": 7,
            "1month": 30,
            "3months": 90
        }
        days = period_days.get(period, 30)
        start_date = datetime.now() - timedelta(days=days)

        # 查询观察记录
        statement = select(ObservationRecord).where(
            ObservationRecord.child_id == child_id,
            ObservationRecord.observation_date >= start_date.date()
        ).order_by(ObservationRecord.observation_date.desc())

        results = self.session.exec(statement).all()

        # 转换为字典列表
        observations = []
        for record in results:
            observations.append({
                "date": record.observation_date.isoformat(),
                "domain": record.domain.value if record.domain else "未分类",
                "content": record.content,
                "tags": record.tags or [],
                "record_type": record.record_type.value
            })

        logger.info(f"📝 查询到 {len(observations)} 条观察记录（{period}）")
        return observations

    async def _get_historical_assessments(self, child_id: int, current_assessment_id: int) -> List[Dict]:
        """
        查询历史评估记录

        Args:
            child_id: 幼儿ID
            current_assessment_id: 当前评估ID（排除）

        Returns:
            历史评估列表（最近3次）
        """
        from app.models import Assessment
        from sqlmodel import select

        # 查询历史评估（排除当前，最近3次）
        statement = select(Assessment).where(
            Assessment.child_id == child_id,
            Assessment.id != current_assessment_id,
            Assessment.status == "completed"
        ).order_by(Assessment.assessment_date.desc()).limit(3)

        results = self.session.exec(statement).all()

        # 转换为字典列表
        history = []
        for assessment in results:
            history.append({
                "date": assessment.assessment_date.isoformat(),
                "scores": {
                    "health": assessment.health_score,
                    "language": assessment.language_score,
                    "social": assessment.social_score,
                    "science": assessment.science_score,
                    "art": assessment.art_score
                },
                "overall": assessment.overall_score
            })

        logger.info(f"📊 查询到 {len(history)} 条历史评估记录")
        return history

    async def _retrieve_policy_references(self,
                                         age_month: int,
                                         assessment_data: Dict) -> List[Dict]:
        """
        通过 RAG 检索相关政策文档

        Args:
            age_month: 幼儿月龄
            assessment_data: 评估数据

        Returns:
            相关政策列表
        """
        # 构建查询
        age_group = "3-4岁" if age_month < 48 else "4-5岁" if age_month < 60 else "5-6岁"

        # 找出薄弱领域
        weak_domains = []
        if assessment_data.get('health_score') is not None and assessment_data['health_score'] < 3.5:
            weak_domains.append("健康")
        if assessment_data.get('language_score') is not None and assessment_data['language_score'] < 3.5:
            weak_domains.append("语言")
        if assessment_data.get('social_score') is not None and assessment_data['social_score'] < 3.5:
            weak_domains.append("社会")
        if assessment_data.get('science_score') is not None and assessment_data['science_score'] < 3.5:
            weak_domains.append("科学")
        if assessment_data.get('art_score') is not None and assessment_data['art_score'] < 3.5:
            weak_domains.append("艺术")

        # 执行 RAG 搜索
        references = []

        # 搜索年龄相关的发展标准
        query1 = f"{age_group}儿童发展标准"
        results1 = self.rag_service.search(query1, k=2)
        references.extend(results1)

        # 搜索薄弱领域的指导
        for domain in weak_domains[:2]:  # 只取最弱的两个领域
            query = f"{age_group}{domain}领域发展目标和教育建议"
            results = self.rag_service.search(query, k=1)
            references.extend(results)

        logger.info(f"📚 检索到 {len(references)} 条相关政策")
        return references

    async def _get_llm_analysis(self,
                               child_data: Dict,
                               assessment_data: Dict,
                               policy_references: List[Dict],
                               observation_records: List[Dict],
                               historical_assessments: List[Dict]) -> Dict:
        """
        获取 LLM 分析结果

        Args:
            child_data: 幼儿数据
            assessment_data: 评估数据
            policy_references: 政策参考
            observation_records: 观察记录
            historical_assessments: 历史评估

        Returns:
            LLM 分析结果
        """
        try:
            # 调用 LLM 服务进行分析（传递完整上下文）
            analysis = self.llm_service.analyze_child_development(
                child_data,
                assessment_data,
                policy_references,
                observation_records,  # ⭐ 传递观察记录
                historical_assessments  # ⭐ 传递历史评估
            )

            # 生成个性化活动建议
            if 'areas_for_improvement' in analysis:
                activities = self.llm_service.generate_personalized_advice(
                    analysis,
                    child_data['age_month']
                )
                analysis['personalized_activities'] = activities

            logger.info("🤖 LLM 分析完成")
            return analysis

        except Exception as e:
            logger.error(f"LLM 分析失败: {e}")
            return None

    async def _build_report_content(self,
                                   child_data: Dict,
                                   assessment_data: Dict,
                                   policy_references: List[Dict],
                                   llm_analysis: Optional[Dict],
                                   observation_records: List[Dict],
                                   historical_assessments: List[Dict]) -> Dict:
        """
        构建完整的报告内容

        Args:
            child_data: 幼儿数据
            assessment_data: 评估数据
            policy_references: 政策参考
            llm_analysis: LLM 分析结果
            observation_records: 观察记录
            historical_assessments: 历史评估

        Returns:
            报告内容字典
        """
        # 计算平均分（忽略 None 值）
        scores = [
            assessment_data.get('health_score'),
            assessment_data.get('language_score'),
            assessment_data.get('social_score'),
            assessment_data.get('science_score'),
            assessment_data.get('art_score')
        ]
        # 过滤掉 None 值
        valid_scores = [s for s in scores if s is not None]
        avg_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0

        # 构建报告内容
        content = {
            "title": f"{child_data['name']} - 智能化幼儿发展评估报告",
            "report_date": datetime.now().strftime("%Y年%m月%d日"),
            "report_type": "AI智能分析报告" if llm_analysis else "标准评估报告",

            # 基本信息
            "child_info": {
                "name": child_data['name'],
                "gender": child_data['gender'],
                "age": f"{child_data['age_month'] // 12}岁{child_data['age_month'] % 12}个月",
                "age_month": child_data['age_month'],
                "height": child_data['height'],
                "weight": child_data['weight'],
                "bmi": child_data.get('bmi') or (round(child_data['weight'] / ((child_data['height'] / 100) ** 2), 1) if child_data['height'] and child_data['weight'] else None),
                "blood_type": child_data.get('blood_type'),
                "vision_left": child_data.get('vision_left'),
                "vision_right": child_data.get('vision_right'),
                "allergies": child_data.get('allergies'),
                "class": child_data['class_name']
            },

            # 评估分数
            "assessment_scores": {
                "health": assessment_data.get('health_score', 0),
                "language": assessment_data.get('language_score', 0),
                "social": assessment_data.get('social_score', 0),
                "science": assessment_data.get('science_score', 0),
                "art": assessment_data.get('art_score', 0),
                "average": round(avg_score, 2)
            },

            # 可视化数据（用于图表）
            "chart_data": {
                "radar": [
                    {"name": "健康", "value": assessment_data.get('health_score', 0)},
                    {"name": "语言", "value": assessment_data.get('language_score', 0)},
                    {"name": "社会", "value": assessment_data.get('social_score', 0)},
                    {"name": "科学", "value": assessment_data.get('science_score', 0)},
                    {"name": "艺术", "value": assessment_data.get('art_score', 0)}
                ]
            }
        }

        # 如果有 LLM 分析，添加智能分析内容
        if llm_analysis:
            content.update({
                "ai_analysis": {
                    "overall_evaluation": llm_analysis.get('overall_evaluation', ''),
                    "development_stage": llm_analysis.get('development_stage', ''),
                    "strengths": llm_analysis.get('strengths', []),
                    "areas_for_improvement": llm_analysis.get('areas_for_improvement', []),
                    "detailed_analysis": llm_analysis.get('detailed_analysis', {}),
                    "parent_guidance": llm_analysis.get('parent_guidance', ''),
                    "teacher_suggestions": llm_analysis.get('teacher_suggestions', ''),
                    "follow_up_plan": llm_analysis.get('follow_up_plan', '')
                },
                "personalized_recommendations": llm_analysis.get('recommendations', []),
                "personalized_activities": llm_analysis.get('personalized_activities', [])
            })
        else:
            # 使用默认分析
            content["default_analysis"] = self._get_default_analysis(assessment_data)

        # ⭐ 添加观察记录
        content["observation_records"] = observation_records
        content["observation_summary"] = {
            "total_count": len(observation_records),
            "domains": {}
        }
        # 按领域统计观察记录
        for obs in observation_records:
            domain = obs.get('domain', '未分类')
            if domain not in content["observation_summary"]["domains"]:
                content["observation_summary"]["domains"][domain] = 0
            content["observation_summary"]["domains"][domain] += 1

        # ⭐ 添加历史评估
        content["historical_assessments"] = historical_assessments
        content["trend_analysis"] = {}
        # 如果有历史数据，计算趋势
        if historical_assessments and len(historical_assessments) > 0:
            latest_hist = historical_assessments[0]
            for domain in ["health", "language", "social", "science", "art"]:
                current = assessment_data.get(f'{domain}_score')
                previous = latest_hist.get('scores', {}).get(domain)
                if current and previous:
                    change = current - previous
                    content["trend_analysis"][domain] = {
                        "current": current,
                        "previous": previous,
                        "change": round(change, 2),
                        "direction": "上升" if change > 0 else ("下降" if change < 0 else "持平")
                    }

        # 添加政策参考
        content["policy_references"] = [
            {
                "source": ref.get('source', '政策文档'),
                "content": ref.get('content', '')[:200] + "...",
                "relevance_score": ref.get('score', 0)
            }
            for ref in policy_references[:5]
        ]

        # 添加数据来源说明
        content["data_source"] = {
            "llm_model": self.llm_service.model if llm_analysis else None,
            "rag_enabled": len(policy_references) > 0,
            "policy_count": len(policy_references),
            "observation_count": len(observation_records),
            "historical_count": len(historical_assessments),
            "generation_time": datetime.now().isoformat()
        }

        return content

    async def render_content(self, content: Dict, format: str) -> str:
        """
        渲染报告内容为字符串（不写文件）

        Args:
            content: 报告内容字典
            format: 格式（html/markdown/json/pdf_html）

        Returns:
            渲染后的内容字符串
        """
        if format == "html":
            return await self._render_html(content)
        elif format == "pdf_html":
            # PDF专用的HTML，白色背景，无渐变
            return await self._render_pdf_html(content)
        elif format == "markdown":
            return await self._render_markdown(content)
        elif format == "json":
            return json.dumps(content, ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"不支持的格式: {format}")

    async def _generate_file(self, content: Dict, file_path: Path, format: str):
        """生成指定格式的文件"""
        if format == "html":
            await self._generate_enhanced_html(content, file_path)
        elif format == "pdf":
            await self._generate_pdf(content, file_path)
        elif format == "json":
            await self._generate_json(content, file_path)
        elif format == "markdown":
            await self._generate_enhanced_markdown(content, file_path)
        else:
            # 默认生成 HTML
            await self._generate_enhanced_html(content, file_path.with_suffix(".html"))

    async def _render_html(self, content: Dict) -> str:
        """渲染HTML内容（不写文件）"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .report-type {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 8px 20px;
            border-radius: 20px;
            font-size: 0.9em;
            margin-top: 10px;
        }
        .content {
            padding: 40px;
        }
        .section {
            margin-bottom: 40px;
        }
        .section-title {
            color: #333;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .info-item {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .info-label {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 5px;
        }
        .info-value {
            color: #333;
            font-size: 1.2em;
            font-weight: bold;
        }
        .chart-container {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
        }
        #radar-chart {
            width: 100%;
            height: 400px;
        }
        .ai-analysis {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
        }
        .evaluation-box {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .tag {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 15px;
            margin: 5px;
            font-size: 0.9em;
        }
        .tag.strength {
            background: #48bb78;
        }
        .tag.improvement {
            background: #ed8936;
        }
        .recommendation-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 20px;
            margin: 15px 0;
        }
        .policy-ref {
            background: #edf2f7;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
            border-left: 3px solid #4a5568;
        }
        .footer {
            background: #f7fafc;
            padding: 20px;
            text-align: center;
            color: #718096;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <div class="report-type">{{ report_type }}</div>
            <p style="margin-top: 15px;">生成日期：{{ report_date }}</p>
        </div>

        <div class="content">
            <div class="section">
                <h2 class="section-title">👶 基本信息</h2>
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">姓名</div>
                        <div class="info-value">{{ child_info.name }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">性别</div>
                        <div class="info-value">{{ child_info.gender }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">年龄</div>
                        <div class="info-value">{{ child_info.age }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">班级</div>
                        <div class="info-value">{{ child_info.class }}</div>
                    </div>
                </div>
            </div>

            <div class="section">
                <h2 class="section-title">📊 发展评估</h2>
                <div class="chart-container">
                    <div id="radar-chart"></div>
                </div>
                <p style="text-align: center; color: #666;">
                    综合评分：<strong style="color: #667eea; font-size: 1.5em;">{{ assessment_scores.average }}</strong> / 5.0
                </p>
            </div>

            {% if ai_analysis %}
            <div class="section">
                <h2 class="section-title">🤖 AI 智能分析</h2>
                <div class="ai-analysis">
                    <div class="evaluation-box">
                        <h3>整体评价</h3>
                        <p>{{ ai_analysis.overall_evaluation }}</p>
                    </div>
                    <div class="evaluation-box">
                        <h3>优势领域</h3>
                        {% for strength in ai_analysis.strengths %}
                        <span class="tag strength">{{ strength }}</span>
                        {% endfor %}
                    </div>
                    <div class="evaluation-box">
                        <h3>待提升领域</h3>
                        {% for area in ai_analysis.areas_for_improvement %}
                        <span class="tag improvement">{{ area }}</span>
                        {% endfor %}
                    </div>
                </div>
            </div>
            {% endif %}

            <div class="section">
                <h2 class="section-title">📚 政策参考</h2>
                {% for ref in policy_references %}
                <div class="policy-ref">
                    <h4>{{ ref.source }}</h4>
                    <p style="margin-top: 10px;">{{ ref.content }}</p>
                </div>
                {% endfor %}
            </div>
        </div>

        <div class="footer">
            <p>本报告由智慧幼教AI评估系统生成</p>
            <p>生成时间：{{ data_source.generation_time }}</p>
        </div>
    </div>

    <script>
        // 异步加载 ECharts，支持多个备选 CDN
        (function() {
            var cdnList = [
                'https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js',
                'https://unpkg.com/echarts@5/dist/echarts.min.js',
                'https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js'
            ];
            var currentIndex = 0;

            function loadScript(url, callback, errorCallback) {
                var script = document.createElement('script');
                script.type = 'text/javascript';
                script.async = true;
                script.src = url;
                script.onload = callback;
                script.onerror = errorCallback;
                document.head.appendChild(script);
            }

            function tryLoadEcharts() {
                if (currentIndex >= cdnList.length) {
                    console.error('所有 CDN 均加载失败，显示备选内容');
                    showFallbackChart();
                    return;
                }
                loadScript(cdnList[currentIndex], initChart, function() {
                    console.warn('CDN 加载失败: ' + cdnList[currentIndex]);
                    currentIndex++;
                    tryLoadEcharts();
                });
            }

            function initChart() {
                if (typeof echarts === 'undefined') {
                    showFallbackChart();
                    return;
                }
                var chartDom = document.getElementById('radar-chart');
                if (!chartDom) return;

                var radarChart = echarts.init(chartDom);
                var option = {
                    title: { text: '五大领域发展水平', left: 'center' },
                    tooltip: {},
                    radar: {
                        indicator: [
                            { name: '健康', max: 5 },
                            { name: '语言', max: 5 },
                            { name: '社会', max: 5 },
                            { name: '科学', max: 5 },
                            { name: '艺术', max: 5 }
                        ]
                    },
                    series: [{
                        type: 'radar',
                        data: [{
                            value: [
                                {{ assessment_scores.health }},
                                {{ assessment_scores.language }},
                                {{ assessment_scores.social }},
                                {{ assessment_scores.science }},
                                {{ assessment_scores.art }}
                            ],
                            name: '当前水平'
                        }]
                    }]
                };
                radarChart.setOption(option);
                window.addEventListener('resize', function() { radarChart.resize(); });
            }

            function showFallbackChart() {
                var chartDom = document.getElementById('radar-chart');
                if (!chartDom) return;
                chartDom.innerHTML = '<div style="text-align:center;padding:40px;">' +
                    '<h3 style="color:#667eea;margin-bottom:20px;">五大领域发展水平</h3>' +
                    '<table style="margin:0 auto;border-collapse:collapse;">' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">健康</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.health }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">语言</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.language }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">社会</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.social }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">科学</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.science }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">艺术</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.art }}/5.0</td></tr>' +
                    '</table></div>';
            }

            // 开始加载
            tryLoadEcharts();
        })();
    </script>
</body>
</html>
"""
        template = Template(html_template)
        return template.render(**content)

    async def _render_pdf_html(self, content: Dict) -> str:
        """渲染PDF专用的HTML内容（白色背景，无渐变）"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        @page {
            margin: 2cm;
            size: A4;
        }
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', 'SimSun', sans-serif;
            background: white;
            color: #333;
            line-height: 1.6;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        h1 {
            color: #2c3e50;
            font-size: 24pt;
            margin-bottom: 10pt;
            text-align: center;
            page-break-after: avoid;
        }
        h2 {
            color: #34495e;
            font-size: 18pt;
            margin-top: 20pt;
            margin-bottom: 10pt;
            border-bottom: 2px solid #3498db;
            padding-bottom: 5pt;
            page-break-after: avoid;
        }
        h3 {
            color: #34495e;
            font-size: 14pt;
            margin-top: 15pt;
            margin-bottom: 8pt;
            page-break-after: avoid;
        }
        .report-meta {
            text-align: center;
            color: #666;
            margin-bottom: 20pt;
            font-size: 11pt;
        }
        .section {
            margin-bottom: 20pt;
            page-break-inside: avoid;
        }
        .info-table {
            width: 100%;
            border-collapse: collapse;
            margin: 10pt 0;
        }
        .info-table th,
        .info-table td {
            border: 1px solid #ddd;
            padding: 8pt;
            text-align: left;
        }
        .info-table th {
            background-color: #f8f9fa;
            font-weight: bold;
            color: #2c3e50;
        }
        .score-table {
            width: 100%;
            border-collapse: collapse;
            margin: 15pt 0;
        }
        .score-table th {
            background-color: #3498db;
            color: white;
            padding: 10pt;
            text-align: center;
            font-size: 11pt;
        }
        .score-table td {
            border: 1px solid #ddd;
            padding: 10pt;
            text-align: center;
            font-size: 12pt;
            font-weight: bold;
        }
        .analysis-box {
            background-color: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 15pt;
            margin: 15pt 0;
            page-break-inside: avoid;
        }
        .strength-list,
        .improvement-list {
            margin: 10pt 0;
            padding-left: 20pt;
        }
        .strength-list li {
            color: #27ae60;
            margin: 5pt 0;
        }
        .improvement-list li {
            color: #e74c3c;
            margin: 5pt 0;
        }
        .recommendation-box {
            background-color: #fff9e6;
            border: 1px solid #f39c12;
            padding: 15pt;
            margin: 15pt 0;
            page-break-inside: avoid;
        }
        .policy-box {
            background-color: #edf2f7;
            padding: 10pt;
            margin: 10pt 0;
            border-radius: 5pt;
        }
        .footer {
            margin-top: 30pt;
            padding-top: 15pt;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #666;
            font-size: 10pt;
        }
        /* 防止分页切割 */
        .no-break {
            page-break-inside: avoid;
        }
        /* 分页符 */
        .page-break {
            page-break-before: always;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <div class="report-meta">
            {{ report_type }} | {{ report_date }}
        </div>

        <!-- 基本信息 -->
        <div class="section no-break">
            <h2>一、基本信息</h2>
            <table class="info-table">
                <tr>
                    <th width="25%">姓名</th>
                    <td width="25%">{{ child_info.name }}</td>
                    <th width="25%">性别</th>
                    <td width="25%">{{ child_info.gender }}</td>
                </tr>
                <tr>
                    <th>年龄</th>
                    <td>{{ child_info.age }}</td>
                    <th>班级</th>
                    <td>{{ child_info.class }}</td>
                </tr>
            </table>
        </div>

        <!-- 发展评估 -->
        <div class="section no-break">
            <h2>二、发展评估</h2>
            <table class="score-table">
                <tr>
                    <th>健康</th>
                    <th>语言</th>
                    <th>社会</th>
                    <th>科学</th>
                    <th>艺术</th>
                    <th>平均分</th>
                </tr>
                <tr>
                    <td>{{ assessment_scores.health }}/5.0</td>
                    <td>{{ assessment_scores.language }}/5.0</td>
                    <td>{{ assessment_scores.social }}/5.0</td>
                    <td>{{ assessment_scores.science }}/5.0</td>
                    <td>{{ assessment_scores.art }}/5.0</td>
                    <td style="color: #3498db;">{{ assessment_scores.average }}/5.0</td>
                </tr>
            </table>
        </div>

        {% if ai_analysis %}
        <!-- AI智能分析 -->
        <div class="section">
            <h2>三、AI智能分析</h2>

            <div class="analysis-box no-break">
                <h3>整体评价</h3>
                <p>{{ ai_analysis.overall_evaluation }}</p>
            </div>

            {% if ai_analysis.strengths %}
            <div class="analysis-box no-break">
                <h3>优势领域</h3>
                <ul class="strength-list">
                    {% for strength in ai_analysis.strengths %}
                    <li>{{ strength }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}

            {% if ai_analysis.areas_for_improvement %}
            <div class="analysis-box no-break">
                <h3>待提升领域</h3>
                <ul class="improvement-list">
                    {% for area in ai_analysis.areas_for_improvement %}
                    <li>{{ area }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}

            {% if ai_analysis.parent_guidance %}
            <div class="recommendation-box no-break">
                <h3>家长指导建议</h3>
                <p>{{ ai_analysis.parent_guidance }}</p>
            </div>
            {% endif %}

            {% if ai_analysis.teacher_suggestions %}
            <div class="recommendation-box no-break">
                <h3>教师教学建议</h3>
                <p>{{ ai_analysis.teacher_suggestions }}</p>
            </div>
            {% endif %}
        </div>
        {% endif %}

        {% if personalized_recommendations %}
        <!-- 个性化建议 -->
        <div class="section page-break">
            <h2>四、个性化发展建议</h2>
            {% for rec in personalized_recommendations %}
            <div class="recommendation-box no-break">
                <h3>{{ rec.domain }}</h3>
                <p><strong>活动：</strong>{{ rec.activity }}</p>
                <p><strong>理由：</strong>{{ rec.reason }}</p>
                <p><strong>预期效果：</strong>{{ rec.expected_outcome }}</p>
            </div>
            {% endfor %}
        </div>
        {% endif %}

        {% if policy_references %}
        <!-- 政策参考 -->
        <div class="section">
            <h2>五、政策参考</h2>
            {% for ref in policy_references[:3] %}
            <div class="policy-box no-break">
                <h4>{{ ref.source }}</h4>
                <p>{{ ref.content }}</p>
            </div>
            {% endfor %}
        </div>
        {% endif %}

        <div class="footer">
            <p>本报告由智慧幼教AI评估系统生成</p>
            <p>生成时间：{{ data_source.generation_time }}</p>
        </div>
    </div>
</body>
</html>
"""
        from jinja2 import Template
        template = Template(html_template)
        return template.render(**content)

    async def _render_markdown(self, content: Dict) -> str:
        """渲染Markdown内容（不写文件）"""
        md = f"""# {content['title']}

> {content['report_type']} | {content['report_date']}

---

## 👶 基本信息

| 项目 | 内容 |
|------|------|
| 姓名 | {content['child_info']['name']} |
| 性别 | {content['child_info']['gender']} |
| 年龄 | {content['child_info']['age']} |
| 班级 | {content['child_info']['class']} |

## 📊 发展评估

| 领域 | 得分 |
|------|------|
| 健康 | {content['assessment_scores']['health']}/5.0 |
| 语言 | {content['assessment_scores']['language']}/5.0 |
| 社会 | {content['assessment_scores']['social']}/5.0 |
| 科学 | {content['assessment_scores']['science']}/5.0 |
| 艺术 | {content['assessment_scores']['art']}/5.0 |
| **平均分** | **{content['assessment_scores']['average']}/5.0** |

"""
        if 'ai_analysis' in content:
            ai = content['ai_analysis']
            md += f"""## 🤖 AI 智能分析

### 整体评价
{ai.get('overall_evaluation', '')}

### 优势领域
"""
            for strength in ai.get('strengths', []):
                md += f"- ✅ {strength}\n"

            md += "\n### 待提升领域\n"
            for area in ai.get('areas_for_improvement', []):
                md += f"- ⚠️ {area}\n"

        md += "\n## 📚 政策参考\n\n"
        for ref in content.get('policy_references', []):
            md += f"### {ref['source']}\n"
            md += f"{ref['content']}\n\n"

        md += f"""
---

*报告生成时间：{content['data_source']['generation_time']}*
"""
        return md

    async def _generate_enhanced_html(self, content: Dict, file_path: Path):
        """生成增强版 HTML 报告（包含图表和 AI 分析）"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .report-type {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 8px 20px;
            border-radius: 20px;
            font-size: 0.9em;
            margin-top: 10px;
        }
        .content {
            padding: 40px;
        }
        .section {
            margin-bottom: 40px;
        }
        .section-title {
            color: #333;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
            display: flex;
            align-items: center;
        }
        .section-icon {
            width: 30px;
            height: 30px;
            margin-right: 10px;
        }
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .info-item {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .info-label {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 5px;
        }
        .info-value {
            color: #333;
            font-size: 1.2em;
            font-weight: bold;
        }
        .chart-container {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
        }
        #radar-chart {
            width: 100%;
            height: 400px;
        }
        .ai-analysis {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
        }
        .evaluation-box {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .tag {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 15px;
            margin: 5px;
            font-size: 0.9em;
        }
        .tag.strength {
            background: #48bb78;
        }
        .tag.improvement {
            background: #ed8936;
        }
        .recommendation-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 20px;
            margin: 15px 0;
            transition: transform 0.3s;
        }
        .recommendation-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.1);
        }
        .priority-badge {
            background: #ff6b6b;
            color: white;
            padding: 3px 10px;
            border-radius: 10px;
            font-size: 0.8em;
        }
        .activity-card {
            background: #fff5f5;
            border-left: 4px solid #fc8181;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }
        .policy-ref {
            background: #edf2f7;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
            border-left: 3px solid #4a5568;
        }
        .footer {
            background: #f7fafc;
            padding: 20px;
            text-align: center;
            color: #718096;
            font-size: 0.9em;
        }
        @media print {
            body { background: white; }
            .container { box-shadow: none; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <div class="report-type">{{ report_type }}</div>
            <p style="margin-top: 15px;">生成日期：{{ report_date }}</p>
        </div>

        <div class="content">
            <!-- 基本信息 -->
            <div class="section">
                <h2 class="section-title">
                    <span>👶</span> 基本信息
                </h2>
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">姓名</div>
                        <div class="info-value">{{ child_info.name }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">性别</div>
                        <div class="info-value">{{ child_info.gender }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">年龄</div>
                        <div class="info-value">{{ child_info.age }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">班级</div>
                        <div class="info-value">{{ child_info.class }}</div>
                    </div>
                    {% if child_info.height %}
                    <div class="info-item">
                        <div class="info-label">身高</div>
                        <div class="info-value">{{ child_info.height }} cm</div>
                    </div>
                    {% endif %}
                    {% if child_info.weight %}
                    <div class="info-item">
                        <div class="info-label">体重</div>
                        <div class="info-value">{{ child_info.weight }} kg</div>
                    </div>
                    {% endif %}
                    {% if child_info.bmi %}
                    <div class="info-item">
                        <div class="info-label">BMI</div>
                        <div class="info-value">{{ child_info.bmi }}</div>
                    </div>
                    {% endif %}
                    {% if child_info.blood_type %}
                    <div class="info-item">
                        <div class="info-label">血型</div>
                        <div class="info-value">{{ child_info.blood_type }}型</div>
                    </div>
                    {% endif %}
                    {% if child_info.vision_left or child_info.vision_right %}
                    <div class="info-item">
                        <div class="info-label">视力</div>
                        <div class="info-value">左{{ child_info.vision_left or '--' }} / 右{{ child_info.vision_right or '--' }}</div>
                    </div>
                    {% endif %}
                    {% if child_info.allergies %}
                    <div class="info-item" style="grid-column: 1 / -1;">
                        <div class="info-label">过敏史</div>
                        <div class="info-value">{{ child_info.allergies }}</div>
                    </div>
                    {% endif %}
                </div>
            </div>

            <!-- 发展评估雷达图 -->
            <div class="section">
                <h2 class="section-title">
                    <span>📊</span> 发展评估可视化
                </h2>
                <div class="chart-container">
                    <div id="radar-chart"></div>
                </div>
                <p style="text-align: center; color: #666;">
                    综合评分：<strong style="color: #667eea; font-size: 1.5em;">{{ assessment_scores.average }}</strong> / 5.0
                </p>
            </div>

            {% if ai_analysis %}
            <!-- AI 智能分析 -->
            <div class="section">
                <h2 class="section-title">
                    <span>🤖</span> AI 智能分析
                </h2>
                <div class="ai-analysis">
                    <div class="evaluation-box">
                        <h3>整体评价</h3>
                        <p>{{ ai_analysis.overall_evaluation }}</p>
                        <p style="margin-top: 10px;">
                            发展阶段：<span class="tag">{{ ai_analysis.development_stage }}</span>
                        </p>
                    </div>

                    <div class="evaluation-box">
                        <h3>优势领域</h3>
                        {% for strength in ai_analysis.strengths %}
                        <span class="tag strength">{{ strength }}</span>
                        {% endfor %}
                    </div>

                    <div class="evaluation-box">
                        <h3>待提升领域</h3>
                        {% for area in ai_analysis.areas_for_improvement %}
                        <span class="tag improvement">{{ area }}</span>
                        {% endfor %}
                    </div>

                    {% if ai_analysis.detailed_analysis %}
                    <div class="evaluation-box">
                        <h3>详细分析</h3>
                        {% for domain, analysis in ai_analysis.detailed_analysis.items() %}
                        <h4 style="color: #667eea; margin-top: 15px;">{{ domain }}领域</h4>
                        <p>{{ analysis }}</p>
                        {% endfor %}
                    </div>
                    {% endif %}
                </div>
            </div>

            <!-- 个性化建议 -->
            <div class="section">
                <h2 class="section-title">
                    <span>💡</span> 个性化发展建议
                </h2>
                {% for rec in personalized_recommendations %}
                <div class="recommendation-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3>{{ rec.activity }}</h3>
                        <span class="priority-badge">优先级 {{ rec.priority }}</span>
                    </div>
                    <p style="color: #666; margin-top: 10px;">
                        <strong>领域：</strong>{{ rec.domain }} |
                        <strong>原因：</strong>{{ rec.reason }}
                    </p>
                    <p style="margin-top: 10px;">
                        <strong>预期效果：</strong>{{ rec.expected_outcome }}
                    </p>
                </div>
                {% endfor %}

                {% if ai_analysis.parent_guidance %}
                <div class="evaluation-box" style="margin-top: 20px;">
                    <h3>👨‍👩‍👧 家长指导</h3>
                    <p>{{ ai_analysis.parent_guidance }}</p>
                </div>
                {% endif %}

                {% if ai_analysis.teacher_suggestions %}
                <div class="evaluation-box">
                    <h3>👩‍🏫 教师建议</h3>
                    <p>{{ ai_analysis.teacher_suggestions }}</p>
                </div>
                {% endif %}
            </div>
            {% endif %}

            <!-- 政策参考 -->
            <div class="section">
                <h2 class="section-title">
                    <span>📚</span> 政策标准参考
                </h2>
                {% for ref in policy_references %}
                <div class="policy-ref">
                    <h4>{{ ref.source }}</h4>
                    <p style="margin-top: 10px; color: #4a5568;">{{ ref.content }}</p>
                    <p style="margin-top: 5px; color: #a0aec0; font-size: 0.9em;">
                        相关度：{{ "%.2f"|format(ref.relevance_score) }}
                    </p>
                </div>
                {% endfor %}
            </div>
        </div>

        <div class="footer">
            <p>本报告由智慧幼教AI评估系统生成</p>
            {% if data_source.llm_model %}
            <p>AI模型：{{ data_source.llm_model }} | RAG检索：{{ data_source.policy_count }}条政策</p>
            {% endif %}
            <p>生成时间：{{ data_source.generation_time }}</p>
        </div>
    </div>

    <script>
        // 异步加载 ECharts，支持多个备选 CDN
        (function() {
            var cdnList = [
                'https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js',
                'https://unpkg.com/echarts@5/dist/echarts.min.js',
                'https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js'
            ];
            var currentIndex = 0;

            function loadScript(url, callback, errorCallback) {
                var script = document.createElement('script');
                script.type = 'text/javascript';
                script.async = true;
                script.src = url;
                script.onload = callback;
                script.onerror = errorCallback;
                document.head.appendChild(script);
            }

            function tryLoadEcharts() {
                if (currentIndex >= cdnList.length) {
                    console.error('所有 CDN 均加载失败，显示备选内容');
                    showFallbackChart();
                    return;
                }
                loadScript(cdnList[currentIndex], initChart, function() {
                    console.warn('CDN 加载失败: ' + cdnList[currentIndex]);
                    currentIndex++;
                    tryLoadEcharts();
                });
            }

            function initChart() {
                if (typeof echarts === 'undefined') {
                    showFallbackChart();
                    return;
                }
                var chartDom = document.getElementById('radar-chart');
                if (!chartDom) return;

                var radarChart = echarts.init(chartDom);
                var option = {
                    title: {
                        text: '五大领域发展水平',
                        left: 'center'
                    },
                    tooltip: {},
                    radar: {
                        indicator: [
                            { name: '健康', max: 5 },
                            { name: '语言', max: 5 },
                            { name: '社会', max: 5 },
                            { name: '科学', max: 5 },
                            { name: '艺术', max: 5 }
                        ],
                        shape: 'polygon',
                        splitNumber: 5,
                        axisLine: {
                            lineStyle: {
                                color: 'rgba(102, 126, 234, 0.3)'
                            }
                        },
                        splitLine: {
                            lineStyle: {
                                color: 'rgba(102, 126, 234, 0.2)'
                            }
                        }
                    },
                    series: [{
                        type: 'radar',
                        data: [{
                            value: [
                                {{ assessment_scores.health }},
                                {{ assessment_scores.language }},
                                {{ assessment_scores.social }},
                                {{ assessment_scores.science }},
                                {{ assessment_scores.art }}
                            ],
                            name: '当前水平',
                            areaStyle: {
                                color: 'rgba(102, 126, 234, 0.3)'
                            },
                            lineStyle: {
                                color: '#667eea',
                                width: 2
                            },
                            itemStyle: {
                                color: '#667eea'
                            }
                        }]
                    }]
                };
                radarChart.setOption(option);
                window.addEventListener('resize', function() { radarChart.resize(); });
            }

            function showFallbackChart() {
                var chartDom = document.getElementById('radar-chart');
                if (!chartDom) return;
                chartDom.innerHTML = '<div style="text-align:center;padding:40px;">' +
                    '<h3 style="color:#667eea;margin-bottom:20px;">五大领域发展水平</h3>' +
                    '<table style="margin:0 auto;border-collapse:collapse;">' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">健康</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.health }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">语言</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.language }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">社会</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.social }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">科学</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.science }}/5.0</td></tr>' +
                    '<tr><td style="padding:10px;border:1px solid #ddd;">艺术</td><td style="padding:10px;border:1px solid #ddd;font-weight:bold;">{{ assessment_scores.art }}/5.0</td></tr>' +
                    '</table></div>';
            }

            // 开始加载
            tryLoadEcharts();
        })();
    </script>
</body>
</html>
"""
        template = Template(html_template)
        html_content = template.render(**content)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    async def _generate_enhanced_markdown(self, content: Dict, file_path: Path):
        """生成增强版 Markdown 报告"""
        md_content = f"""# {content['title']}

> {content['report_type']} | {content['report_date']}

---

## 👶 基本信息

| 项目 | 内容 |
|------|------|
| 姓名 | {content['child_info']['name']} |
| 性别 | {content['child_info']['gender']} |
| 年龄 | {content['child_info']['age']} |
| 班级 | {content['child_info']['class']} |
"""
        # 添加健康档案数据（如果存在）
        child_info = content['child_info']
        if child_info.get('height'):
            md_content += f"| 身高 | {child_info['height']} cm |\n"
        if child_info.get('weight'):
            md_content += f"| 体重 | {child_info['weight']} kg |\n"
        if child_info.get('bmi'):
            md_content += f"| BMI | {child_info['bmi']} |\n"
        if child_info.get('blood_type'):
            md_content += f"| 血型 | {child_info['blood_type']}型 |\n"
        if child_info.get('vision_left') or child_info.get('vision_right'):
            md_content += f"| 视力 | 左{child_info.get('vision_left', '--')} / 右{child_info.get('vision_right', '--')} |\n"
        if child_info.get('allergies'):
            md_content += f"| 过敏史 | {child_info['allergies']} |\n"

        md_content += """
## 📊 发展评估

| 领域 | 得分 |
|------|------|
| 健康 | {content['assessment_scores']['health']}/5.0 |
| 语言 | {content['assessment_scores']['language']}/5.0 |
| 社会 | {content['assessment_scores']['social']}/5.0 |
| 科学 | {content['assessment_scores']['science']}/5.0 |
| 艺术 | {content['assessment_scores']['art']}/5.0 |
| **平均分** | **{content['assessment_scores']['average']}/5.0** |

"""

        if 'ai_analysis' in content:
            ai = content['ai_analysis']
            md_content += f"""## 🤖 AI 智能分析

### 整体评价
{ai['overall_evaluation']}

**发展阶段：** {ai['development_stage']}

### 优势领域
"""
            for strength in ai['strengths']:
                md_content += f"- ✅ {strength}\n"

            md_content += "\n### 待提升领域\n"
            for area in ai['areas_for_improvement']:
                md_content += f"- ⚠️ {area}\n"

            if ai['detailed_analysis']:
                md_content += "\n### 详细分析\n"
                for domain, analysis in ai['detailed_analysis'].items():
                    md_content += f"\n#### {domain}领域\n{analysis}\n"

            md_content += f"""
### 家长指导
{ai.get('parent_guidance', '')}

### 教师建议
{ai.get('teacher_suggestions', '')}

## 💡 个性化发展建议
"""
            for i, rec in enumerate(content.get('personalized_recommendations', []), 1):
                md_content += f"""
### {i}. {rec['activity']}
- **优先级：** {rec['priority']}
- **领域：** {rec['domain']}
- **原因：** {rec['reason']}
- **预期效果：** {rec['expected_outcome']}
"""

        md_content += "\n## 📚 政策参考\n\n"
        for ref in content.get('policy_references', []):
            md_content += f"### {ref['source']}\n"
            md_content += f"{ref['content']}\n"
            md_content += f"*相关度: {ref['relevance_score']:.2f}*\n\n"

        md_content += f"""
---

*报告生成信息：*
- 生成时间：{content['data_source']['generation_time']}
"""
        if content['data_source'].get('llm_model'):
            md_content += f"- AI模型：{content['data_source']['llm_model']}\n"
        if content['data_source'].get('rag_enabled'):
            md_content += f"- RAG检索：{content['data_source']['policy_count']}条政策\n"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(md_content)

    async def _generate_json(self, content: Dict, file_path: Path):
        """生成 JSON 格式报告"""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(content, f, ensure_ascii=False, indent=2)

    async def _generate_pdf(self, content: Dict, file_path: Path):
        """生成 PDF 报告"""
        # 先生成 HTML
        html_path = file_path.with_suffix(".html")
        await self._generate_enhanced_html(content, html_path)

        try:
            # 尝试使用 weasyprint 转换
            from weasyprint import HTML
            HTML(filename=str(html_path)).write_pdf(str(file_path))
            html_path.unlink()  # 删除临时 HTML 文件
            logger.info(f"PDF 生成成功: {file_path}")
        except ImportError:
            logger.warning("weasyprint 未安装，保留 HTML 格式")
            # 如果 weasyprint 不可用，保留 HTML 文件
            file_path = html_path

    def _get_default_analysis(self, assessment_data: Dict) -> Dict:
        """获取默认分析（不使用 LLM 时）"""
        # 过滤掉 None 值
        valid_scores = [v for v in assessment_data.values() if v is not None]
        avg_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0

        return {
            "summary": f"幼儿整体发展{'良好' if avg_score >= 3.5 else '正常' if avg_score >= 3.0 else '需要关注'}",
            "level": "正常" if avg_score >= 3.0 else "偏低",
            "suggestions": [
                "加强体育锻炼，促进身体健康发展",
                "增加亲子阅读时间，提升语言能力",
                "参与集体活动，培养社交技能",
                "开展科学小实验，激发探索兴趣",
                "进行艺术创作，培养审美能力"
            ]
        }