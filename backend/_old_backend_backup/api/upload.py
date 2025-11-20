"""
数据上传 API 路由
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from sqlmodel import Session
from typing import List, Optional
import pandas as pd
from pathlib import Path
import json
from datetime import datetime

from app.db.database import get_session
from app.models import Child, ChildCreate, ChildRead
from app.services.data_service import DataService
from app.core.config import settings

router = APIRouter()


@router.post("/excel", response_model=dict)
async def upload_excel(
    file: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    """
    上传 Excel 文件并批量导入幼儿数据
    """
    # 验证文件类型
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持 Excel 文件")

    # 验证文件大小
    contents = await file.read()
    if len(contents) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制")

    # 保存文件
    upload_path = Path(settings.UPLOAD_DIR) / file.filename
    upload_path.parent.mkdir(parents=True, exist_ok=True)

    with open(upload_path, "wb") as f:
        f.write(contents)

    try:
        # 处理 Excel 文件
        data_service = DataService(session)
        result = await data_service.process_excel(str(upload_path))

        return {
            "status": "success",
            "message": f"成功导入 {result['imported']} 条数据",
            "details": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text", response_model=dict)
async def upload_text(
    text: str = Form(...),
    child_id: Optional[int] = Form(None),
    session: Session = Depends(get_session)
):
    """
    上传文本评价并使用 LLM 提取结构化信息
    """
    try:
        data_service = DataService(session)

        # 使用 LLM 提取结构化数据
        extracted_data = await data_service.extract_from_text(text)

        # 如果没有提供 child_id，创建一个新的幼儿记录
        if not child_id:
            # 从文本中尝试提取姓名等信息，或使用默认值
            from app.models import Child
            import re

            # 尝试从文本中提取姓名
            name_match = re.search(r'([^，,。.\s]+)[，,]?[男女]', text)
            name = name_match.group(1) if name_match else f"幼儿_{datetime.now().strftime('%Y%m%d%H%M%S')}"

            # 尝试提取性别
            gender = "male" if "男" in text[:50] else "female" if "女" in text[:50] else "male"

            # 尝试提取年龄
            age_match = re.search(r'(\d+)岁', text)
            age_month = int(age_match.group(1)) * 12 if age_match else 48

            # 创建幼儿记录
            child = Child(
                name=name,
                gender=gender,
                age_month=age_month,
                class_name="未知班级",
                height=100.0,  # 默认值
                weight=15.0    # 默认值
            )
            session.add(child)
            session.commit()
            session.refresh(child)
            child_id = child.id

        # 保存评估数据
        extracted_data["child_id"] = child_id
        assessment = await data_service.save_assessment(extracted_data)

        return {
            "status": "success",
            "message": "文本解析成功",
            "child_id": child_id,
            "assessment_id": assessment.id,
            "extracted_data": extracted_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/form", response_model=dict)
async def upload_form(
    child_data: ChildCreate,
    health_score: float = Form(...),
    language_score: float = Form(...),
    social_score: float = Form(...),
    science_score: float = Form(...),
    art_score: float = Form(...),
    notes: Optional[str] = Form(None),
    session: Session = Depends(get_session)
):
    """
    通过表单上传幼儿数据和评估结果
    """
    try:
        data_service = DataService(session)

        # 创建或更新幼儿信息
        child = await data_service.create_or_update_child(child_data)

        # 保存评估数据
        assessment_data = {
            "child_id": child.id,
            "health_score": health_score,
            "language_score": language_score,
            "social_score": social_score,
            "science_score": science_score,
            "art_score": art_score,
            "notes": notes
        }
        assessment = await data_service.save_assessment(assessment_data)

        return {
            "status": "success",
            "message": "数据保存成功",
            "child_id": child.id,
            "assessment_id": assessment.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/templates/{template_type}")
async def download_template(template_type: str):
    """
    下载数据上传模板

    Args:
        template_type: 模板类型 (excel, form)
    """
    templates = {
        "excel": "data_upload_template.xlsx",
        "form": "form_fields.json"
    }

    if template_type not in templates:
        raise HTTPException(status_code=404, detail="模板不存在")

    template_path = Path("templates") / templates[template_type]

    if not template_path.exists():
        # 动态生成模板
        if template_type == "excel":
            # 生成 Excel 模板
            df = pd.DataFrame({
                "姓名": ["示例"],
                "性别": ["男"],
                "年龄（月）": [48],
                "身高（cm）": [105.0],
                "体重（kg）": [18.0],
                "班级": ["大班"],
                "健康评分": [4.0],
                "语言评分": [4.0],
                "社会评分": [4.0],
                "科学评分": [4.0],
                "艺术评分": [4.0],
                "备注": [""]
            })
            template_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_excel(template_path, index=False)

        elif template_type == "form":
            # 生成表单字段定义
            form_fields = {
                "child_info": {
                    "name": {"type": "text", "label": "姓名", "required": True},
                    "gender": {"type": "select", "label": "性别", "options": ["男", "女"], "required": True},
                    "age_month": {"type": "number", "label": "年龄（月）", "min": 0, "max": 72, "required": True},
                    "height": {"type": "number", "label": "身高（cm）", "min": 50, "max": 150},
                    "weight": {"type": "number", "label": "体重（kg）", "min": 5, "max": 50},
                    "class_name": {"type": "text", "label": "班级"}
                },
                "assessment": {
                    "health_score": {"type": "slider", "label": "健康评分", "min": 0, "max": 5, "step": 0.1},
                    "language_score": {"type": "slider", "label": "语言评分", "min": 0, "max": 5, "step": 0.1},
                    "social_score": {"type": "slider", "label": "社会评分", "min": 0, "max": 5, "step": 0.1},
                    "science_score": {"type": "slider", "label": "科学评分", "min": 0, "max": 5, "step": 0.1},
                    "art_score": {"type": "slider", "label": "艺术评分", "min": 0, "max": 5, "step": 0.1},
                    "notes": {"type": "textarea", "label": "备注", "rows": 4}
                }
            }
            template_path.parent.mkdir(parents=True, exist_ok=True)
            with open(template_path, "w", encoding="utf-8") as f:
                json.dump(form_fields, f, ensure_ascii=False, indent=2)

    from fastapi.responses import FileResponse
    return FileResponse(
        path=str(template_path),
        filename=templates[template_type],
        media_type="application/octet-stream"
    )