"""
数据服务层
处理数据上传、解析和保存
"""

import pandas as pd
import json
from typing import Dict, Any, Optional
from sqlmodel import Session
import logging

from app.models import Child, ChildCreate, Assessment, AssessmentCreate
from app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)


class DataService:
    """数据处理服务"""

    def __init__(self, session: Session):
        self.session = session

    async def process_excel(self, file_path: str) -> Dict:
        """处理 Excel 文件"""
        try:
            # 读取 Excel
            df = pd.read_excel(file_path)

            # 标准化列名
            column_mapping = {
                "姓名": "name",
                "性别": "gender",
                "年龄（月）": "age_month",
                "年龄": "age_month",
                "身高（cm）": "height",
                "身高": "height",
                "体重（kg）": "weight",
                "体重": "weight",
                "班级": "class_name",
                "健康评分": "health_score",
                "语言评分": "language_score",
                "社会评分": "social_score",
                "科学评分": "science_score",
                "艺术评分": "art_score",
                "备注": "notes"
            }

            df = df.rename(columns=column_mapping)

            # 处理性别
            if "gender" in df.columns:
                df["gender"] = df["gender"].map({"男": "male", "女": "female", "male": "male", "female": "female"})

            imported_count = 0
            errors = []

            # 逐行处理
            for index, row in df.iterrows():
                try:
                    # 创建或更新幼儿
                    child_data = {
                        "name": row.get("name"),
                        "gender": row.get("gender", "male"),
                        "age_month": int(row.get("age_month", 48)),
                        "height": float(row.get("height")) if pd.notna(row.get("height")) else None,
                        "weight": float(row.get("weight")) if pd.notna(row.get("weight")) else None,
                        "class_name": row.get("class_name")
                    }

                    child = await self.create_or_update_child(ChildCreate(**child_data))

                    # 如果有评分数据，创建评估记录
                    if any(col in df.columns for col in ["health_score", "language_score", "social_score", "science_score", "art_score"]):
                        assessment_data = {
                            "child_id": child.id,
                            "health_score": float(row.get("health_score", 3.5)),
                            "language_score": float(row.get("language_score", 3.5)),
                            "social_score": float(row.get("social_score", 3.5)),
                            "science_score": float(row.get("science_score", 3.5)),
                            "art_score": float(row.get("art_score", 3.5)),
                            "notes": row.get("notes")
                        }

                        await self.save_assessment(assessment_data)

                    imported_count += 1

                except Exception as e:
                    errors.append({
                        "row": index + 1,
                        "error": str(e)
                    })

            return {
                "imported": imported_count,
                "total": len(df),
                "errors": errors
            }

        except Exception as e:
            raise Exception(f"Excel 处理失败: {e}")

    async def extract_from_text(self, text: str) -> Dict:
        """从文本中提取结构化数据"""
        try:
            # 使用 LLM 服务进行文本解析
            llm_service = get_llm_service()
            extracted = llm_service.extract_from_text(text)

            logger.info(f"✅ LLM 成功提取数据: {extracted.keys()}")
            return extracted

        except Exception as e:
            logger.warning(f"LLM 提取失败，使用规则提取: {e}")

            # 备用方案：简单规则提取
            extracted = {
                "health_score": 3.5,
                "language_score": 3.5,
                "social_score": 3.5,
                "science_score": 3.5,
                "art_score": 3.5,
                "notes": text[:500]  # 保留前 500 字符作为备注
            }

            # 尝试提取评分（简单规则）
            keywords = {
                "健康": "health_score",
                "语言": "language_score",
                "社会": "social_score",
                "科学": "science_score",
                "艺术": "art_score"
            }

            for keyword, field in keywords.items():
                if keyword in text:
                    # 尝试找到后面的数字
                    import re
                    pattern = f"{keyword}[^0-9]*([0-5]\.?[0-9]?)"
                    match = re.search(pattern, text)
                    if match:
                        try:
                            score = float(match.group(1))
                            extracted[field] = min(5.0, max(0.0, score))
                        except:
                            pass

            return extracted

    async def create_or_update_child(self, child_data: ChildCreate) -> Child:
        """创建或更新幼儿信息"""
        from sqlmodel import select

        # 查找是否存在同名幼儿
        statement = select(Child).where(Child.name == child_data.name)
        existing_child = self.session.exec(statement).first()

        if existing_child:
            # 更新现有记录
            for key, value in child_data.dict().items():
                if value is not None:
                    setattr(existing_child, key, value)
            self.session.add(existing_child)
            self.session.commit()
            self.session.refresh(existing_child)
            return existing_child
        else:
            # 创建新记录
            new_child = Child.from_orm(child_data)
            self.session.add(new_child)
            self.session.commit()
            self.session.refresh(new_child)
            return new_child

    async def save_assessment(self, assessment_data: Dict) -> Assessment:
        """保存评估数据"""
        assessment = Assessment(**assessment_data)
        self.session.add(assessment)
        self.session.commit()
        self.session.refresh(assessment)
        return assessment