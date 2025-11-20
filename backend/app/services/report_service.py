"""
报告服务层
生成各种格式的评估报告
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from jinja2 import Template
import pandas as pd

from app.core.config import settings


class ReportService:
    """报告生成服务"""

    def __init__(self, session):
        self.session = session
        self.report_dir = Path(settings.REPORT_DIR)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    async def generate_report(self, assessment, format: str = "pdf", template: str = "default") -> Path:
        """生成报告文件"""
        # 生成报告内容
        report_content = await self.generate_report_content(assessment)

        # 根据格式生成文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{assessment.id}_{timestamp}.{format}"
        file_path = self.report_dir / filename

        if format == "html":
            await self._generate_html(report_content, file_path)
        elif format == "pdf":
            await self._generate_pdf(report_content, file_path)
        elif format == "docx":
            await self._generate_docx(report_content, file_path)
        elif format == "markdown":
            await self._generate_markdown(report_content, file_path)
        elif format == "txt":
            await self._generate_txt(report_content, file_path)
        elif format == "image":
            await self._generate_image(report_content, file_path)
        else:
            raise ValueError(f"不支持的格式: {format}")

        return file_path

    async def generate_report_content(self, assessment) -> Dict:
        """生成报告内容"""
        # ✅ 适配新数据库：手动查询 child
        from app.models import Child, Class
        child = self.session.get(Child, assessment.child_id)
        if not child:
            raise ValueError(f"幼儿记录不存在: {assessment.child_id}")

        # 获取班级名称
        class_name = ""
        if child.class_id:
            class_obj = self.session.get(Class, child.class_id)
            if class_obj:
                class_name = class_obj.name

        # 计算月龄
        age_months = child.calculated_age_months

        # 解析 AI 分析结果（JSON 字段已经是 dict，不需要 json.loads）
        prediction_result = assessment.prediction_result if assessment.prediction_result else {}
        anomaly_result = assessment.anomaly_result if assessment.anomaly_result else {}
        cluster_result = assessment.cluster_result if assessment.cluster_result else {}
        recommendations = assessment.recommendations if assessment.recommendations else []

        # 构建报告内容
        content = {
            "title": f"{child.name} - 幼儿发展评估报告",
            "report_date": datetime.now().strftime("%Y年%m月%d日"),
            "child_info": {
                "name": child.name,
                "gender": "男" if child.gender == "male" else "女",
                "age": f"{age_months // 12}岁{age_months % 12}个月",
                "age_month": age_months,
                "height": None,  # 当前数据库暂无此字段
                "weight": None,  # 当前数据库暂无此字段
                "class": class_name,
                "bmi": None  # 因为没有身高体重数据
            },
            "assessment_scores": {
                "health": assessment.health_score,
                "language": assessment.language_score,
                "social": assessment.social_score,
                "science": assessment.science_score,
                "art": assessment.art_score,
                "average": round((assessment.health_score + assessment.language_score + assessment.social_score + assessment.science_score + assessment.art_score) / 5, 2)
            },
            "development_analysis": {
                "pattern": cluster_result.get("pattern_name", "均衡发展型"),
                "description": cluster_result.get("description", "该幼儿发展状况良好"),
                "is_anomaly": anomaly_result.get("is_anomaly", False),
                "anomaly_level": anomaly_result.get("level", "low"),
                "anomaly_details": anomaly_result.get("details", {})
            },
            "predictions": prediction_result.get("predictions", {}),
            "recommendations": recommendations[:5] if recommendations else self._get_default_recommendations(),
            "policy_references": self._get_policy_references(age_months, assessment),
            "notes": assessment.notes
        }

        return content

    async def _generate_html(self, content: Dict, file_path: Path):
        """生成 HTML 报告"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body { font-family: 'Microsoft YaHei', sans-serif; margin: 40px; line-height: 1.8; }
        h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; margin-top: 30px; }
        .info-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; background: #f8f9fa; padding: 20px; border-radius: 8px; }
        .score-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: 20px 0; }
        .score-item { text-align: center; padding: 15px; background: #ffffff; border: 2px solid #e0e0e0; border-radius: 8px; }
        .score-value { font-size: 24px; font-weight: bold; color: #3498db; }
        .recommendation { background: #e8f4f8; padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; }
        .warning { background: #fff3cd; border-color: #ffc107; }
        .success { background: #d4edda; border-color: #28a745; }
    </style>
</head>
<body>
    <h1>{{ title }}</h1>
    <p style="text-align: right; color: #7f8c8d;">生成日期：{{ report_date }}</p>

    <h2>一、基本信息</h2>
    <div class="info-grid">
        <div><strong>姓名：</strong>{{ child_info.name }}</div>
        <div><strong>性别：</strong>{{ child_info.gender }}</div>
        <div><strong>年龄：</strong>{{ child_info.age }}</div>
        <div><strong>班级：</strong>{{ child_info.class }}</div>
        <div><strong>身高：</strong>{{ child_info.height }} cm</div>
        <div><strong>体重：</strong>{{ child_info.weight }} kg</div>
    </div>

    <h2>二、发展评估</h2>
    <div class="score-grid">
        <div class="score-item">
            <div>健康</div>
            <div class="score-value">{{ assessment_scores.health }}</div>
        </div>
        <div class="score-item">
            <div>语言</div>
            <div class="score-value">{{ assessment_scores.language }}</div>
        </div>
        <div class="score-item">
            <div>社会</div>
            <div class="score-value">{{ assessment_scores.social }}</div>
        </div>
        <div class="score-item">
            <div>科学</div>
            <div class="score-value">{{ assessment_scores.science }}</div>
        </div>
        <div class="score-item">
            <div>艺术</div>
            <div class="score-value">{{ assessment_scores.art }}</div>
        </div>
    </div>

    <h2>三、发展分析</h2>
    <p><strong>发展模式：</strong>{{ development_analysis.pattern }}</p>
    <p>{{ development_analysis.description }}</p>

    <h2>四、个性化建议</h2>
    {% for rec in recommendations %}
    <div class="recommendation">
        <strong>{{ loop.index }}. {{ rec.activity }}</strong>
        <p>发展领域：{{ rec.domain }} | 优先级：{{ rec.priority }}</p>
    </div>
    {% endfor %}

    <h2>五、政策依据</h2>
    <ul>
        {% for ref in policy_references %}
        <li>{{ ref }}</li>
        {% endfor %}
    </ul>

    {% if notes %}
    <h2>六、备注</h2>
    <p>{{ notes }}</p>
    {% endif %}
</body>
</html>
        """

        template = Template(html_template)
        html_content = template.render(**content)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    async def _generate_pdf(self, content: Dict, file_path: Path):
        """生成 PDF 报告"""
        # 先生成 HTML
        html_path = file_path.with_suffix(".html")
        await self._generate_html(content, html_path)

        try:
            # 使用 weasyprint 转换
            from weasyprint import HTML
            HTML(filename=str(html_path)).write_pdf(str(file_path))
            html_path.unlink()  # 删除临时 HTML 文件
        except:
            # 如果 weasyprint 不可用，保留 HTML 文件
            file_path = html_path

    async def _generate_docx(self, content: Dict, file_path: Path):
        """生成 Word 报告"""
        try:
            from docx import Document
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            doc = Document()

            # 标题
            title = doc.add_heading(content["title"], 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # 日期
            doc.add_paragraph(f"生成日期：{content['report_date']}")

            # 基本信息
            doc.add_heading("一、基本信息", level=1)
            info = content["child_info"]
            doc.add_paragraph(f"姓名：{info['name']} | 性别：{info['gender']} | 年龄：{info['age']}")
            doc.add_paragraph(f"班级：{info['class']} | 身高：{info['height']}cm | 体重：{info['weight']}kg")

            # 发展评估
            doc.add_heading("二、发展评估", level=1)
            scores = content["assessment_scores"]
            table = doc.add_table(rows=2, cols=5)
            table.style = "Light Grid Accent 1"

            # 表头
            headers = ["健康", "语言", "社会", "科学", "艺术"]
            for i, header in enumerate(headers):
                table.cell(0, i).text = header

            # 分数
            score_values = [scores["health"], scores["language"], scores["social"], scores["science"], scores["art"]]
            for i, score in enumerate(score_values):
                table.cell(1, i).text = str(score)

            # 发展分析
            doc.add_heading("三、发展分析", level=1)
            analysis = content["development_analysis"]
            doc.add_paragraph(f"发展模式：{analysis['pattern']}")
            doc.add_paragraph(analysis['description'])

            # 个性化建议
            doc.add_heading("四、个性化建议", level=1)
            for i, rec in enumerate(content["recommendations"], 1):
                doc.add_paragraph(f"{i}. {rec.get('activity', '活动建议')}", style="List Number")

            # 保存
            doc.save(str(file_path))

        except ImportError:
            # 如果 python-docx 不可用，生成文本文件
            await self._generate_txt(content, file_path.with_suffix(".txt"))

    async def _generate_markdown(self, content: Dict, file_path: Path):
        """生成 Markdown 报告"""
        md_content = f"""# {content['title']}

生成日期：{content['report_date']}

## 一、基本信息

| 项目 | 内容 |
|------|------|
| 姓名 | {content['child_info']['name']} |
| 性别 | {content['child_info']['gender']} |
| 年龄 | {content['child_info']['age']} |
| 班级 | {content['child_info']['class']} |
| 身高 | {content['child_info']['height']} cm |
| 体重 | {content['child_info']['weight']} kg |

## 二、发展评估

| 健康 | 语言 | 社会 | 科学 | 艺术 |
|------|------|------|------|------|
| {content['assessment_scores']['health']} | {content['assessment_scores']['language']} | {content['assessment_scores']['social']} | {content['assessment_scores']['science']} | {content['assessment_scores']['art']} |

平均分：**{content['assessment_scores']['average']}**

## 三、发展分析

**发展模式**：{content['development_analysis']['pattern']}

{content['development_analysis']['description']}

## 四、个性化建议

"""

        for i, rec in enumerate(content["recommendations"], 1):
            md_content += f"{i}. **{rec.get('activity', '活动')}** - {rec.get('domain', '领域')}\n"

        md_content += "\n## 五、政策依据\n\n"
        for ref in content["policy_references"]:
            md_content += f"- {ref}\n"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(md_content)

    async def _generate_txt(self, content: Dict, file_path: Path):
        """生成文本报告"""
        txt_content = f"""{content['title']}
{'=' * 50}
生成日期：{content['report_date']}

【基本信息】
姓名：{content['child_info']['name']}
性别：{content['child_info']['gender']}
年龄：{content['child_info']['age']}
班级：{content['child_info']['class']}

【发展评估】
健康：{content['assessment_scores']['health']}
语言：{content['assessment_scores']['language']}
社会：{content['assessment_scores']['social']}
科学：{content['assessment_scores']['science']}
艺术：{content['assessment_scores']['art']}
平均分：{content['assessment_scores']['average']}

【发展分析】
发展模式：{content['development_analysis']['pattern']}
{content['development_analysis']['description']}

【个性化建议】
"""

        for i, rec in enumerate(content["recommendations"], 1):
            txt_content += f"{i}. {rec.get('activity', '活动建议')}\n"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(txt_content)

    async def _generate_image(self, content: Dict, file_path: Path):
        """生成图片报告"""
        # 暂时生成 HTML，实际应该生成图片
        await self._generate_html(content, file_path.with_suffix(".html"))

    def _get_default_recommendations(self) -> List[Dict]:
        """获取默认建议"""
        return [
            {"activity": "亲子阅读", "domain": "语言", "priority": 1},
            {"activity": "户外运动", "domain": "健康", "priority": 2},
            {"activity": "手工制作", "domain": "艺术", "priority": 3},
            {"activity": "科学小实验", "domain": "科学", "priority": 4},
            {"activity": "集体游戏", "domain": "社会", "priority": 5}
        ]

    def _get_policy_references(self, age_month: int, assessment) -> List[str]:
        """获取政策引用"""
        age_range = "3-4岁" if age_month < 48 else "4-5岁" if age_month < 60 else "5-6岁"

        return [
            f"《3-6岁儿童学习与发展指南》{age_range}发展目标",
            f"《0-6岁儿童发育行为评估量表》(WS/T 580-2017) 评估标准",
            "教育部《关于大力推进幼儿园与小学科学衔接的指导意见》"
        ]