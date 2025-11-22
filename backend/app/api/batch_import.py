"""
批量导入API
提供文件上传、AI解析、批量导入和班级管理功能
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Body
from sqlmodel import Session, select, text
from typing import List, Dict, Any, Optional
import pandas as pd
import io
import os
import json
from datetime import datetime, date
from pathlib import Path
import logging
import numpy as np

from app.db.database import get_session
from app.models import User, Child, Class, ChildHealthRecord
from app.core.security import get_current_user
from app.services.deepseek_service import deepseek_service

router = APIRouter(prefix="/api/batch", tags=["批量导入"])
logger = logging.getLogger(__name__)

# 自定义JSON编码器处理特殊值
class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            if np.isnan(obj) or np.isinf(obj):
                return None
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return super(NpEncoder, self).default(obj)

# 上传目录
UPLOAD_DIR = Path("/workspace/backend/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload", summary="上传文件")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    上传Excel或CSV文件

    Returns:
        文件路径和基本信息
    """
    # 验证文件类型
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="仅支持 Excel 和 CSV 文件")

    # 验证文件大小（最大10MB）
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过10MB")

    # 保存文件
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = UPLOAD_DIR / safe_filename

    with open(file_path, 'wb') as f:
        f.write(content)

    return {
        "file_path": str(file_path),
        "filename": file.filename,
        "size": len(content)
    }

@router.post("/parse-with-ai", summary="AI解析文件")
async def parse_with_ai(
    file_path: str = Body(...),
    file_type: str = Body(...),
    sheet_name: Optional[str] = Body(None),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    使用AI解析上传的文件内容，支持多sheet

    Args:
        file_path: 文件路径
        file_type: 文件类型 (xlsx/xls/csv)
        sheet_name: 指定sheet名称（可选）

    Returns:
        解析后的幼儿数据
    """
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    try:
        # 检测是否有多个sheet
        sheets_info = []
        if file_type != 'csv':
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names

            if len(sheet_names) > 1 and not sheet_name:
                # 返回sheet列表供用户选择
                for sheet in sheet_names:
                    try:
                        temp_df = pd.read_excel(file_path, sheet_name=sheet, nrows=5)
                        # 清理NaN值
                        temp_df = temp_df.fillna("")
                        # 将列名转换为字符串
                        temp_df.columns = [str(col) for col in temp_df.columns]

                        full_df = pd.read_excel(file_path, sheet_name=sheet)
                        sheets_info.append({
                            "name": sheet,
                            "rows": len(full_df),
                            "columns": list(temp_df.columns),
                            "preview": temp_df.head(3).replace({pd.NA: None, float('inf'): None, float('-inf'): None}).to_dict('records')
                        })
                    except Exception as e:
                        logger.warning(f"读取sheet {sheet} 失败: {e}")
                        continue

                return {
                    "has_multiple_sheets": True,
                    "sheets": sheets_info,
                    "message": "文件包含多个数据表，请选择要导入的表"
                }

        # 读取指定的sheet或单个sheet
        if file_type == 'csv':
            df = pd.read_csv(file_path, encoding='utf-8-sig')
            # 清理NaN值
            df = df.fillna("")
            detected_class_name = None
        else:
            # 尝试检测是否是体检登记表格式（特殊格式）
            temp_df = pd.read_excel(file_path, sheet_name=sheet_name if sheet_name else 0, nrows=5)

            # 判断是否是特殊的体检表格式
            is_special_format = False
            if temp_df.shape[1] > 10 and any('幼 儿 园' in str(col) for col in temp_df.iloc[0] if pd.notna(col)):
                is_special_format = True
                logger.info("检测到特殊的体检表格式，使用特殊解析方法")

            if is_special_format:
                # 特殊格式：从第4行开始读取数据
                if sheet_name:
                    df = pd.read_excel(file_path, sheet_name=sheet_name, header=3)
                    detected_class_name = sheet_name
                else:
                    df = pd.read_excel(file_path, header=3)
                    excel_file = pd.ExcelFile(file_path)
                    detected_class_name = excel_file.sheet_names[0] if excel_file.sheet_names else None

                # 清理列名
                df.columns = [str(col).strip() for col in df.columns]
                # 删除全为空的行
                df = df.dropna(how='all')
            else:
                # 标准格式
                if sheet_name:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    detected_class_name = sheet_name
                else:
                    df = pd.read_excel(file_path)
                    excel_file = pd.ExcelFile(file_path)
                    detected_class_name = excel_file.sheet_names[0] if excel_file.sheet_names else None

            # 清理NaN值
            df = df.fillna("")

        # 获取前几行作为样本
        sample_data = df.head(10).to_string()

        # 构建AI提示词
        prompt = f"""
请分析以下表格数据，提取幼儿信息并返回JSON格式。

表格数据：
{sample_data}

请识别表格中的列名，并返回以下JSON格式：

{{
    "columns_mapping": {{
        "姓名列": "实际的姓名列名",
        "性别列": "实际的性别列名",
        "出生日期列": "实际的出生日期列名",
        "班级列": "实际的班级列名（如果有）",
        "联系人列": "实际的联系人列名（如果有）",
        "联系电话列": "实际的电话列名（如果有）",
        "地址列": "实际的地址列名（如果有）"
    }},
    "suggestions": "数据质量建议"
}}

例如，如果表格的列名是"姓名"、"性别"、"出生日期"，则返回：
{{
    "columns_mapping": {{
        "姓名列": "姓名",
        "性别列": "性别",
        "出生日期列": "出生日期"
    }},
    "suggestions": "数据格式规范，可以正常导入"
}}

请只返回JSON格式，不要添加其他说明。
"""

        # 调用DeepSeek分析
        api_key = deepseek_service._get_next_api_key()
        import httpx

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{deepseek_service.api_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": deepseek_service.model,
                    "messages": [
                        {"role": "system", "content": "你是一位数据分析专家，擅长从表格中提取和清洗数据。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 2000
                }
            )

            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"]

                logger.info(f"AI响应内容: {ai_response[:500]}")  # 记录前500个字符

                # 解析AI响应
                try:
                    # 提取JSON部分
                    import re
                    json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
                    if json_match:
                        ai_data = json.loads(json_match.group())
                        logger.info(f"解析到的列映射: {ai_data.get('columns_mapping', {})}")
                    else:
                        logger.error("AI响应中没有找到JSON格式数据")
                        raise ValueError("无法解析AI响应")

                    # 根据AI识别的列映射处理整个数据框
                    columns_mapping = ai_data.get("columns_mapping", {})
                    logger.info(f"DataFrame列名: {list(df.columns)}")
                    logger.info(f"DataFrame形状: {df.shape}")

                    # 如果AI没有返回列映射，使用自动检测
                    if not columns_mapping:
                        logger.warning("AI没有返回列映射，使用自动检测")
                        return fallback_parse(df)

                    # 处理所有数据行
                    children_data = []
                    errors = []
                    warnings = []

                    logger.info(f"开始处理 {len(df)} 行数据")

                    for idx, row in df.iterrows():
                        # 跳过空行
                        if pd.isna(row).all() or all(str(v).strip() == "" for v in row if not pd.isna(v)):
                            logger.debug(f"跳过空行 {idx}")
                            continue

                        child = {}
                        row_errors = []
                        row_warnings = []

                        # 提取姓名
                        name_col = columns_mapping.get("姓名列")
                        if name_col and name_col in df.columns:
                            name_value = str(row[name_col]).strip()
                            if name_value and name_value != "nan" and name_value != "":
                                child["name"] = name_value
                        else:
                            # 尝试常见的列名
                            for col in ['姓名', '名字', 'Name', '学生姓名', '幼儿姓名']:
                                if col in df.columns:
                                    name_value = str(row[col]).strip()
                                    if name_value and name_value != "nan" and name_value != "":
                                        child["name"] = name_value
                                        break

                        if not child.get("name"):
                            row_errors.append("缺少姓名")

                        # 提取性别
                        gender_col = columns_mapping.get("性别列")
                        if gender_col and gender_col in df.columns:
                            gender_val = str(row[gender_col]).strip()
                            child["gender"] = "男" if "男" in gender_val else "女"
                        else:
                            for col in ['性别', 'Gender', 'Sex']:
                                if col in df.columns:
                                    gender_val = str(row[col]).strip()
                                    child["gender"] = "男" if "男" in gender_val else "女"
                                    break

                        if not child.get("gender"):
                            row_warnings.append("缺少性别，默认设为'男'")
                            child["gender"] = "男"

                        # 提取出生日期
                        birth_col = columns_mapping.get("出生日期列")
                        if birth_col and birth_col in df.columns:
                            birth_val = row[birth_col]
                        else:
                            for col in ['出生日期', '生日', 'Birth', '出生年月']:
                                if col in df.columns:
                                    birth_val = row[col]
                                    break
                            else:
                                birth_val = None

                        if birth_val:
                            try:
                                # 尝试解析日期
                                if isinstance(birth_val, str):
                                    from dateutil import parser
                                    birth_date = parser.parse(birth_val)
                                else:
                                    birth_date = pd.to_datetime(birth_val)
                                child["birthDate"] = birth_date.strftime("%Y-%m-%d")
                            except:
                                row_warnings.append("出生日期格式不正确")
                                # 使用默认日期
                                child["birthDate"] = "2020-01-01"
                        else:
                            row_warnings.append("缺少出生日期，使用默认值")
                            child["birthDate"] = "2020-01-01"

                        # 提取班级
                        for col in ['班级', 'Class', '所在班级']:
                            if col in df.columns:
                                child["className"] = str(row[col]).strip()
                                break

                        # 如果没有班级列但有sheet名称，使用sheet名称作为班级
                        if not child.get("className") and detected_class_name:
                            child["className"] = detected_class_name

                        # 提取联系人信息
                        for col in ['联系人', '家长姓名', 'Contact']:
                            if col in df.columns:
                                child["contactName"] = str(row[col]).strip()
                                break

                        for col in ['联系电话', '电话', 'Phone', '手机']:
                            if col in df.columns:
                                child["contactPhone"] = str(row[col]).strip()
                                break

                        for col in ['地址', '家庭地址', 'Address']:
                            if col in df.columns:
                                child["address"] = str(row[col]).strip()
                                break

                        # 提取健康数据（如果有）
                        health_data = {}

                        # 提取身高
                        for col in ['身高', '身高(cm)', '身高（厘米）', 'Height']:
                            if col in df.columns and pd.notna(row[col]):
                                try:
                                    height_val = float(str(row[col]).replace('cm', '').replace('厘米', '').strip())
                                    if 0 < height_val < 200:  # 合理范围验证
                                        health_data["height"] = height_val
                                        break
                                except:
                                    pass

                        # 提取体重
                        for col in ['体重', '体重(kg)', '体重（千克）', 'Weight']:
                            if col in df.columns and pd.notna(row[col]):
                                try:
                                    weight_val = float(str(row[col]).replace('kg', '').replace('千克', '').strip())
                                    if 0 < weight_val < 100:  # 合理范围验证
                                        health_data["weight"] = weight_val
                                        break
                                except:
                                    pass

                        # 提取血型
                        for col in ['血型', 'Blood Type', 'BloodType']:
                            if col in df.columns and pd.notna(row[col]):
                                blood_val = str(row[col]).strip().upper()
                                if blood_val in ['A', 'B', 'AB', 'O']:
                                    health_data["blood_type"] = blood_val
                                    break

                        # 提取过敏史
                        for col in ['过敏史', '过敏', 'Allergies']:
                            if col in df.columns and pd.notna(row[col]):
                                allergy_val = str(row[col]).strip()
                                if allergy_val and allergy_val != 'nan':
                                    health_data["allergies"] = allergy_val
                                    break

                        # 如果有健康数据，添加到子记录中
                        if health_data:
                            child["health_data"] = health_data

                        # 添加验证信息
                        if row_errors:
                            child["hasError"] = True
                            child["errors"] = row_errors
                        if row_warnings:
                            child["hasWarning"] = True
                            child["warnings"] = row_warnings

                        # 只添加有姓名的记录
                        if child.get("name"):
                            children_data.append(child)
                            logger.debug(f"添加幼儿: {child['name']}")

                    logger.info(f"AI解析完成，得到 {len(children_data)} 条记录")

                    # 如果没有解析到任何数据，使用备用方法
                    if not children_data:
                        logger.warning("AI解析结果为空，使用备用解析方法")
                        return fallback_parse(df)

                    return {
                        "children": children_data,
                        "total": len(children_data),
                        "valid": len([c for c in children_data if not c.get("hasError")]),
                        "suggestions": ai_data.get("suggestions", "")
                    }

                except Exception as e:
                    logger.error(f"解析AI响应失败: {e}")
                    logger.info("使用备用解析方法")
                    # 使用备用解析方法
                    return fallback_parse(df)
            else:
                logger.error(f"AI解析失败: {response.status_code}")
                logger.info(f"响应内容: {response.text[:500]}")
                return fallback_parse(df)

    except Exception as e:
        logger.error(f"文件解析失败: {e}")
        raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")

def fallback_parse(df):
    """备用解析方法（不使用AI）"""
    # 清理NaN值
    df = df.fillna("")
    children_data = []

    logger.info(f"[Fallback] 开始解析 {len(df)} 行数据")
    logger.info(f"[Fallback] 列名: {list(df.columns)}")

    # 检测是否是特殊格式（列名为Unnamed）
    is_special_format = sum(1 for col in df.columns if 'Unnamed' in str(col)) > 3

    for idx, row in df.iterrows():
        # 跳过空行
        if all(str(v).strip() == "" for v in row):
            logger.debug(f"[Fallback] 跳过空行 {idx}")
            continue

        child = {}
        errors = []
        warnings = []

        if is_special_format:
            # 特殊格式处理（体检表格式）
            # Unnamed: 0 = 编号
            # Unnamed: 1 = 姓名
            # Unnamed: 2 = 性别
            # Unnamed: 3 = 年龄（如"3.8岁"）

            # 姓名
            if 'Unnamed: 1' in df.columns:
                name_value = str(row['Unnamed: 1']).strip()
                if name_value and name_value != "nan" and name_value != "":
                    child["name"] = name_value

            # 性别
            if 'Unnamed: 2' in df.columns:
                gender_val = str(row['Unnamed: 2']).strip()
                if gender_val and gender_val != "nan":
                    child["gender"] = "男" if "男" in gender_val else "女"

            # 处理年龄并推算出生日期
            if 'Unnamed: 3' in df.columns:
                age_str = str(row['Unnamed: 3']).strip()
                if age_str and age_str != "nan":
                    # 解析年龄（如"3.8岁"）
                    try:
                        import re
                        from datetime import datetime, timedelta
                        from dateutil.relativedelta import relativedelta

                        # 匹配数字
                        match = re.search(r'(\d+)\.?(\d*)', age_str)
                        if match:
                            years = int(match.group(1))
                            months = int(match.group(2)) if match.group(2) else 0

                            # 从当前日期推算出生日期
                            today = datetime.now()
                            birth_date = today - relativedelta(years=years, months=months)
                            child["birthDate"] = birth_date.strftime("%Y-%m-%d")
                    except Exception as e:
                        logger.debug(f"解析年龄失败: {age_str}, 错误: {e}")
                        child["birthDate"] = "2020-01-01"
                        warnings.append(f"年龄解析失败，使用默认出生日期")
        else:
            # 标准格式处理
            # 尝试提取基本字段
            for name_col in ['姓名', '名字', 'Name', '学生姓名', '幼儿姓名']:
                if name_col in df.columns:
                    name_value = str(row[name_col]).strip()
                    if name_value and name_value != "nan" and name_value != "":
                        child["name"] = name_value
                        break

            # 性别
            for gender_col in ['性别', 'Gender', 'Sex']:
                if gender_col in df.columns:
                    gender_val = str(row[gender_col]).strip()
                    if gender_val and gender_val != "nan":
                        child["gender"] = "男" if "男" in gender_val else "女"
                        break

            # 出生日期
            for birth_col in ['出生日期', '生日', 'Birth', '出生年月']:
                if birth_col in df.columns:
                    birth_val = row[birth_col]
                    if str(birth_val).strip() and str(birth_val) != "nan":
                        try:
                            if isinstance(birth_val, str):
                                from dateutil import parser
                                birth_date = parser.parse(birth_val)
                            else:
                                birth_date = pd.to_datetime(birth_val)
                            child["birthDate"] = birth_date.strftime("%Y-%m-%d")
                            break
                        except:
                            pass

            # 班级
            for class_col in ['班级', 'Class', '所在班级']:
                if class_col in df.columns:
                    class_val = str(row[class_col]).strip()
                    if class_val and class_val != "nan":
                        child["className"] = class_val
                        break

        # 检查必需字段
        if not child.get("name"):
            logger.debug(f"[Fallback] 第{idx+1}行缺少姓名，跳过")
            continue  # 跳过没有姓名的行

        if not child.get("gender"):
            child["gender"] = "男"
            warnings.append("缺少性别信息，默认为男")

        if not child.get("birthDate"):
            child["birthDate"] = "2020-01-01"
            warnings.append("缺少出生日期，使用默认值")

        # 添加错误和警告
        if errors:
            child["hasError"] = True
            child["errors"] = errors
        if warnings:
            child["hasWarning"] = True
            child["warnings"] = warnings

        children_data.append(child)
        logger.debug(f"[Fallback] 添加幼儿: {child['name']}")

    logger.info(f"[Fallback] 解析完成，得到 {len(children_data)} 条记录")

    return {
        "children": children_data,
        "total": len(children_data),
        "valid": len([c for c in children_data if not c.get("hasError")]),
        "suggestions": "未使用AI分析，请检查数据格式是否正确"
    }

@router.post("/import-children", summary="批量导入幼儿")
async def batch_import_children(
    children: List[Dict[str, Any]] = Body(...),
    auto_create_class: bool = Body(True),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    批量导入幼儿数据到数据库

    Args:
        children: 幼儿数据列表
        auto_create_class: 是否自动创建不存在的班级

    Returns:
        导入结果统计
    """
    success_count = 0
    failed_count = 0
    failed_items = []
    created_classes = set()

    for child_data in children:
        try:
            # 检查是否已存在
            existing = session.exec(
                select(Child).where(
                    Child.name == child_data["name"],
                    Child.birth_date == child_data.get("birth_date")
                )
            ).first()

            if existing:
                failed_count += 1
                failed_items.append({
                    "name": child_data["name"],
                    "reason": "幼儿已存在"
                })
                continue

            # 处理班级
            class_name = child_data.get("class_name", "")
            class_id = None
            if class_name and auto_create_class:
                # 检查班级是否存在
                existing_class = session.exec(
                    select(Class).where(Class.name == class_name)
                ).first()

                if not existing_class:
                    # 创建新班级
                    new_class = Class(
                        name=class_name,
                        grade="",  # 可以根据班级名称推断
                        teacher_id=None,
                        capacity=30,  # 设置默认容量
                        current_count=0,
                        created_at=datetime.now()
                    )
                    session.add(new_class)
                    session.flush()  # 刷新以获取ID
                    class_id = new_class.id
                    created_classes.add(class_name)
                    logger.info(f"自动创建班级: {class_name}")
                else:
                    class_id = existing_class.id
            elif class_name:
                # 查找已存在的班级
                existing_class = session.exec(
                    select(Class).where(Class.name == class_name)
                ).first()
                if existing_class:
                    class_id = existing_class.id

            # 创建新记录
            child = Child(
                name=child_data["name"],
                gender="male" if child_data.get("gender", "男") == "男" else "female",
                birth_date=child_data.get("birth_date"),
                class_id=class_id,
                address=child_data.get("address", ""),
                notes=f"联系人: {child_data.get('contact_name', '')}, 电话: {child_data.get('contact_phone', '')}",
                is_active=True,
                created_at=datetime.now()
            )

            session.add(child)
            session.flush()  # 刷新以获取ID
            success_count += 1

            # 更新班级学生数量（如果有班级）
            if class_id:
                cls = session.get(Class, class_id)
                if cls:
                    cls.current_count = cls.current_count + 1

            # 创建健康记录（如果有健康数据）
            if child_data.get("health_data"):
                health_info = child_data["health_data"]
                health_record = ChildHealthRecord(
                    child_id=child.id,
                    record_date=datetime.now().date(),
                    height=health_info.get("height"),
                    weight=health_info.get("weight"),
                    blood_type=health_info.get("blood_type", "UNKNOWN"),
                    allergies=health_info.get("allergies"),
                    created_at=datetime.now()
                )

                # 计算BMI（如果有身高体重）
                if health_info.get("height") and health_info.get("weight"):
                    height_m = health_info["height"] / 100
                    health_record.bmi = round(health_info["weight"] / (height_m ** 2), 2)

                session.add(health_record)
                logger.info(f"为幼儿 {child.name} 创建了健康记录")

        except Exception as e:
            failed_count += 1
            failed_items.append({
                "name": child_data.get("name", "未知"),
                "reason": str(e)
            })

    # 提交事务
    session.commit()

    return {
        "success_count": success_count,
        "failed_count": failed_count,
        "failed_items": failed_items,
        "created_classes": list(created_classes),
        "total": len(children)
    }

@router.get("/template", summary="下载导入模板")
async def download_template(
    multi_sheet: bool = False,  # 是否生成多sheet模板
    current_user: User = Depends(get_current_user)
):
    """
    下载批量导入模板文件

    Args:
        multi_sheet: 是否生成包含多个班级的模板

    Returns:
        Excel模板文件
    """
    # 创建Excel文件
    output = io.BytesIO()

    if multi_sheet:
        # 多sheet模板，每个班级一个sheet
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # 大班模板
            template_data_da = {
                "姓名": ["张小明", "李小红", "王小刚"],
                "性别": ["男", "女", "男"],
                "出生日期": ["2019-03-15", "2019-05-20", "2019-12-08"],
                "联系人": ["张先生", "李女士", "王先生"],
                "联系电话": ["13800138000", "13900139000", "13700137000"],
                "家庭地址": ["北京市朝阳区xxx", "北京市海淀区xxx", "北京市东城区xxx"]
            }
            df_da = pd.DataFrame(template_data_da)
            df_da.to_excel(writer, sheet_name='大班', index=False)

            # 中班模板
            template_data_zhong = {
                "姓名": ["赵小美", "钱小强"],
                "性别": ["女", "男"],
                "出生日期": ["2020-01-15", "2020-04-10"],
                "联系人": ["赵女士", "钱先生"],
                "联系电话": ["13600136000", "13500135000"],
                "家庭地址": ["北京市西城区xxx", "北京市丰台区xxx"]
            }
            df_zhong = pd.DataFrame(template_data_zhong)
            df_zhong.to_excel(writer, sheet_name='中班', index=False)

            # 小班模板
            template_data_xiao = {
                "姓名": ["孙小丽"],
                "性别": ["女"],
                "出生日期": ["2021-06-25"],
                "联系人": ["孙女士"],
                "联系电话": ["13400134000"],
                "家庭地址": ["北京市石景山区xxx"]
            }
            df_xiao = pd.DataFrame(template_data_xiao)
            df_xiao.to_excel(writer, sheet_name='小班', index=False)

            # 设置列宽
            for sheet_name in ['大班', '中班', '小班']:
                worksheet = writer.sheets[sheet_name]
                for i in range(7):  # 7列
                    worksheet.set_column(i, i, 15)
    else:
        # 单sheet模板
        template_data = {
            "姓名": ["张小明", "李小红", "王小刚"],
            "性别": ["男", "女", "男"],
            "出生日期": ["2020-03-15", "2020-05-20", "2019-12-08"],
            "班级": ["大班一班", "大班一班", "中班二班"],
            "联系人": ["张先生", "李女士", "王先生"],
            "联系电话": ["13800138000", "13900139000", "13700137000"],
            "家庭地址": ["北京市朝阳区xxx", "北京市海淀区xxx", "北京市东城区xxx"],
            "身高(cm)": ["110.5", "108.2", "115.3"],
            "体重(kg)": ["20.5", "19.8", "22.1"],
            "血型": ["A", "B", "O"],
            "过敏史": ["无", "花粉过敏", "无"]
        }

        df = pd.DataFrame(template_data)

        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name='幼儿信息', index=False)

            # 获取workbook和worksheet对象
            workbook = writer.book
            worksheet = writer.sheets['幼儿信息']

            # 设置列宽
            for i, col in enumerate(df.columns):
                column_width = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, column_width)

    output.seek(0)
    content = output.read()

    from fastapi.responses import Response
    filename = "children_import_template_multi.xlsx" if multi_sheet else "children_import_template.xlsx"
    return Response(
        content=content,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename={filename}'
        }
    )

@router.post("/migrate-class", summary="批量迁移班级")
async def migrate_children_class(
    from_class: Optional[str] = Body(None),
    to_class: str = Body(...),
    child_ids: Optional[List[int]] = Body(None),
    auto_create_class: bool = Body(True),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    批量迁移幼儿到新班级

    Args:
        from_class: 源班级名称（为None或"未分配班级"时表示未分配班级的学生）
        to_class: 目标班级名称
        child_ids: 指定要迁移的幼儿ID列表（可选，不指定则迁移整个班级）
        auto_create_class: 是否自动创建目标班级

    Returns:
        迁移结果
    """
    # 处理源班级
    from_class_id = None
    if from_class and from_class != "未分配班级":
        from_class_obj = session.exec(
            select(Class).where(Class.name == from_class)
        ).first()
        if from_class_obj:
            from_class_id = from_class_obj.id

    # 检查目标班级
    target_class = session.exec(
        select(Class).where(Class.name == to_class)
    ).first()

    if not target_class and auto_create_class:
        # 创建新班级
        target_class = Class(
            name=to_class,
            grade="",
            teacher_id=None,
            capacity=30,  # 设置默认容量
            current_count=0,
            created_at=datetime.now()
        )
        session.add(target_class)
        session.commit()
        logger.info(f"自动创建班级: {to_class}")
    elif not target_class:
        raise HTTPException(status_code=404, detail=f"目标班级 {to_class} 不存在")

    # 查询要迁移的幼儿
    if child_ids:
        # 迁移指定的幼儿
        if from_class_id is None:
            # 从未分配班级迁移指定幼儿
            children_query = select(Child).where(
                Child.id.in_(child_ids),
                Child.class_id == None
            )
        else:
            # 从指定班级迁移指定幼儿
            children_query = select(Child).where(
                Child.id.in_(child_ids),
                Child.class_id == from_class_id
            )
    else:
        # 迁移整个班级或所有未分配的学生
        if from_class_id is None:
            children_query = select(Child).where(Child.class_id == None)
        else:
            children_query = select(Child).where(Child.class_id == from_class_id)

    children = session.exec(children_query).all()

    if not children:
        raise HTTPException(status_code=404, detail="没有找到要迁移的幼儿")

    # 执行迁移
    migrated_count = 0
    for child in children:
        child.class_id = target_class.id
        migrated_count += 1

    # 更新班级学生数量
    if from_class_id:
        from_class_obj = session.get(Class, from_class_id)
        if from_class_obj:
            from_class_obj.current_count = max(0, from_class_obj.current_count - migrated_count)

    if target_class:
        target_class.current_count += migrated_count

    session.commit()

    return {
        "migrated_count": migrated_count,
        "from_class": from_class or "未分配班级",
        "to_class": to_class,
        "message": f"成功迁移 {migrated_count} 名幼儿到 {to_class}"
    }

@router.post("/create-class", summary="创建班级")
async def create_class(
    name: str = Body(...),
    grade: str = Body(""),
    teacher_name: str = Body(""),  # 接收teacher_name但暂不存储
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    创建新班级

    Args:
        name: 班级名称
        grade: 年级
        teacher_name: 班主任姓名（暂不存储）

    Returns:
        创建的班级信息
    """
    # 检查班级是否已存在
    existing = session.exec(
        select(Class).where(Class.name == name)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="班级已存在")

    # 创建班级
    new_class = Class(
        name=name,
        grade=grade,
        teacher_id=None,  # 暂时不存储教师信息
        capacity=30,  # 设置默认容量
        current_count=0,
        created_at=datetime.now()
    )

    session.add(new_class)
    session.commit()
    session.refresh(new_class)

    return {
        "id": new_class.id,
        "name": new_class.name,
        "grade": new_class.grade,
        "teacher_name": teacher_name,  # 返回接收到的teacher_name
        "student_count": new_class.current_count
    }

@router.get("/classes", summary="获取班级列表")
async def get_classes(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取所有班级列表

    Returns:
        班级列表
    """
    classes = session.exec(select(Class)).all()

    # 统计每个班级的实际学生数量
    result = []
    for cls in classes:
        # 统计该班级的学生数量（使用class_id）
        student_count = len(session.exec(
            select(Child).where(Child.class_id == cls.id)
        ).all())

        result.append({
            "id": cls.id,
            "name": cls.name,
            "grade": cls.grade or "",
            "teacher_name": "",  # 暂时返回空字符串
            "student_count": student_count,  # 使用实际统计的学生数量
            "current_count": student_count,  # 添加 current_count 字段
            "capacity": cls.capacity if hasattr(cls, 'capacity') else 30,  # 添加 capacity 字段
            "created_at": cls.created_at.isoformat() if cls.created_at else None
        })

    # 添加一个特殊的"未分配班级"选项，统计没有班级的学生
    unassigned_count = len(session.exec(
        select(Child).where(Child.class_id == None)
    ).all())

    if unassigned_count > 0:
        result.append({
            "id": 0,
            "name": "未分配班级",
            "grade": "",
            "teacher_name": "",
            "student_count": unassigned_count,
            "current_count": unassigned_count,  # 添加 current_count 字段
            "capacity": 999,  # 未分配班级没有容量限制
            "created_at": None
        })

    return result

@router.delete("/class/{class_id}", summary="删除班级")
async def delete_class(
    class_id: int,
    force: bool = False,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    删除班级

    Args:
        class_id: 班级ID
        force: 是否强制删除（即使有学生）

    Returns:
        删除结果
    """
    # 获取班级
    cls = session.get(Class, class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 检查是否有学生
    students = session.exec(
        select(Child).where(Child.class_id == cls.id)
    ).all()

    if students and not force:
        raise HTTPException(
            status_code=400,
            detail=f"班级还有 {len(students)} 名学生，不能删除。使用force=true强制删除。"
        )

    # 如果强制删除，清空学生的班级信息
    if students and force:
        for student in students:
            student.class_id = None

    # 删除班级
    session.delete(cls)
    session.commit()

    return {
        "message": f"班级 {cls.name} 已删除",
        "affected_students": len(students) if students else 0
    }

@router.get("/class-students", summary="获取班级学生列表")
async def get_class_students(
    class_name: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    获取指定班级的学生列表

    Args:
        class_name: 班级名称（为None或"未分配班级"时返回未分配班级的学生）

    Returns:
        学生列表
    """
    # 处理"未分配班级"的情况
    if class_name == "未分配班级" or class_name is None:
        students_query = select(Child).where(Child.class_id == None)
    else:
        # 先查找班级ID
        class_obj = session.exec(
            select(Class).where(Class.name == class_name)
        ).first()
        if class_obj:
            students_query = select(Child).where(Child.class_id == class_obj.id)
        else:
            # 班级不存在，返回空列表
            return []

    students = session.exec(students_query).all()

    result = []
    for student in students:
        # 获取班级名称
        class_name_display = "未分配班级"
        if student.class_id:
            cls = session.get(Class, student.class_id)
            if cls:
                class_name_display = cls.name

        result.append({
            "id": student.id,
            "name": student.name,
            "gender": student.gender,
            "age": calculate_age_string(student.birth_date) if hasattr(student, 'birth_date') and student.birth_date else "未知",
            "class_name": class_name_display
        })

    return result

def calculate_age_string(birth_date):
    """计算年龄字符串"""
    try:
        if isinstance(birth_date, str):
            birth_date = datetime.strptime(birth_date, "%Y-%m-%d").date()
        age_days = (date.today() - birth_date).days
        years = age_days // 365
        months = (age_days % 365) // 30
        if months > 0:
            return f"{years}岁{months}月"
        return f"{years}岁"
    except:
        return "未知"