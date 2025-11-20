"""
用户管理 API 路由
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import get_session
from app.models.user import (
    User, UserSettings, UserStatistics, UserUpdate,
    UserChangePassword, UserClassRelation, UserDashboardSettings
)
from app.models.child import ParentChildRelation
from app.api.deps import get_current_user
from app.core.config import settings
from typing import Optional, List
from datetime import datetime, date
import bcrypt
import os
import uuid

router = APIRouter(prefix="/api/user", tags=["用户管理"])

@router.get("/profile")
async def get_profile(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取用户资料"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取用户设置
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == user.id
    ).first()

    # 获取班级信息（如果是教师）
    class_info = None
    if user.role == "teacher":
        class_relation = db.query(UserClassRelation).filter(
            UserClassRelation.user_id == user.id,
            UserClassRelation.is_active == True
        ).first()

        if class_relation:
            result = db.execute(text("""
                SELECT id, name, grade, current_count
                FROM classes
                WHERE id = :class_id
            """), {"class_id": class_relation.class_id}).fetchone()

            if result:
                class_info = {
                    "id": result[0],
                    "name": result[1],
                    "grade": result[2],
                    "student_count": result[3],
                    "role_in_class": class_relation.role_in_class
                }

    # 获取孩子信息（如果是家长）
    children_info = None
    if user.role == "parent":
        results = db.execute(text("""
            SELECT c.id, c.name, c.gender, c.age_months, cl.name as class_name
            FROM parent_child_relations pcr
            JOIN children c ON pcr.child_id = c.id
            LEFT JOIN classes cl ON c.class_id = cl.id
            WHERE pcr.parent_id = :user_id
        """), {"user_id": user.id}).fetchall()

        children_info = [
            {
                "id": r[0],
                "name": r[1],
                "gender": r[2],
                "age_months": r[3],
                "age_text": f"{r[3]//12}岁{r[3]%12}个月" if r[3] else None,
                "class_name": r[4]
            }
            for r in results
        ]

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "user": {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "role": user.role,
                "email": user.email,
                "phone": user.phone,
                "avatar": user.avatar,
                "last_login": user.last_login,
                "created_at": user.created_at
            },
            "settings": {
                "notification_enabled": settings.notification_enabled if settings else True,
                "notification_email": settings.notification_email if settings else True,
                "notification_sms": settings.notification_sms if settings else False,
                "notification_push": settings.notification_push if settings else True,
                "theme": settings.theme if settings else "light",
                "language": settings.language if settings else "zh-CN",
                "font_size": settings.font_size if settings else "medium",
                "auto_save": settings.auto_save if settings else True
            },
            "class_info": class_info,
            "children_info": children_info
        }
    }

@router.put("/profile")
async def update_profile(
    profile_data: UserUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """更新用户资料"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 更新允许修改的字段
    update_data = profile_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(user, field):
            setattr(user, field, value)

    user.updated_at = datetime.utcnow()
    db.add(user)
    db.commit()

    return {
        "code": 200,
        "message": "更新成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "phone": user.phone
        }
    }

@router.get("/settings")
async def get_settings(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取用户设置"""
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user["id"]
    ).first()

    # 如果没有设置记录，创建默认设置
    if not settings:
        settings = UserSettings(
            user_id=current_user["id"],
            notification_enabled=True,
            notification_email=True,
            notification_sms=False,
            notification_push=True,
            theme="light",
            language="zh-CN",
            font_size="medium",
            auto_save=True
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "notification_enabled": settings.notification_enabled,
            "notification_email": settings.notification_email,
            "notification_sms": settings.notification_sms,
            "notification_push": settings.notification_push,
            "theme": settings.theme,
            "language": settings.language,
            "font_size": settings.font_size,
            "auto_save": settings.auto_save,
            "privacy_settings": settings.privacy_settings
        }
    }

@router.put("/settings")
async def update_settings(
    settings_data: dict,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """更新用户设置"""
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user["id"]
    ).first()

    if not settings:
        # 创建新设置
        settings = UserSettings(user_id=current_user["id"])

    # 更新设置
    for field, value in settings_data.items():
        if hasattr(settings, field):
            setattr(settings, field, value)

    settings.updated_at = datetime.utcnow()
    db.add(settings)
    db.commit()

    return {
        "code": 200,
        "message": "设置更新成功"
    }

@router.get("/statistics")
async def get_statistics(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取用户统计"""
    # 获取今天的统计
    today_stats = db.query(UserStatistics).filter(
        UserStatistics.user_id == current_user["id"],
        UserStatistics.stat_date == date.today()
    ).first()

    # 获取本月统计汇总
    month_stats = db.execute(text("""
        SELECT
            SUM(login_count) as total_logins,
            SUM(assessments_count) as total_assessments,
            SUM(reports_count) as total_reports,
            SUM(records_count) as total_records,
            COUNT(DISTINCT stat_date) as active_days
        FROM user_statistics
        WHERE user_id = :user_id
        AND DATE_FORMAT(stat_date, '%Y-%m') = DATE_FORMAT(CURDATE(), '%Y-%m')
    """), {"user_id": current_user["id"]}).fetchone()

    # 获取更多统计信息
    extra_stats = {}

    if current_user["role"] == "teacher":
        # 教师统计
        teacher_stats = db.execute(text("""
            SELECT
                (SELECT COUNT(*) FROM children WHERE class_id IN
                    (SELECT class_id FROM user_class_relations
                     WHERE user_id = :user_id AND is_active = true)) as student_count,
                (SELECT COUNT(*) FROM assessments
                 WHERE assessor_id = :user_id
                 AND DATE(assessment_date) = CURDATE()) as today_assessments,
                (SELECT COUNT(*) FROM observation_records
                 WHERE observer_id = :user_id
                 AND DATE(created_at) = CURDATE()) as today_records
        """), {"user_id": current_user["id"]}).fetchone()

        if teacher_stats:
            extra_stats = {
                "student_count": teacher_stats[0] or 0,
                "today_assessments": teacher_stats[1] or 0,
                "today_records": teacher_stats[2] or 0
            }

    elif current_user["role"] == "parent":
        # 家长统计
        parent_stats = db.execute(text("""
            SELECT
                (SELECT COUNT(*) FROM parent_child_relations
                 WHERE parent_id = :user_id) as child_count,
                (SELECT COUNT(*) FROM reports r
                 JOIN parent_child_relations pcr ON r.child_id = pcr.child_id
                 WHERE pcr.parent_id = :user_id
                 AND r.status = 'published') as total_reports,
                (SELECT MAX(assessment_date) FROM assessments a
                 JOIN parent_child_relations pcr ON a.child_id = pcr.child_id
                 WHERE pcr.parent_id = :user_id) as last_assessment_date
        """), {"user_id": current_user["id"]}).fetchone()

        if parent_stats:
            extra_stats = {
                "child_count": parent_stats[0] or 0,
                "total_reports": parent_stats[1] or 0,
                "last_assessment_date": parent_stats[2]
            }

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "today": {
                "login_count": today_stats.login_count if today_stats else 0,
                "assessments_count": today_stats.assessments_count if today_stats else 0,
                "reports_count": today_stats.reports_count if today_stats else 0,
                "records_count": today_stats.records_count if today_stats else 0
            },
            "month": {
                "total_logins": month_stats[0] or 0 if month_stats else 0,
                "total_assessments": month_stats[1] or 0 if month_stats else 0,
                "total_reports": month_stats[2] or 0 if month_stats else 0,
                "total_records": month_stats[3] or 0 if month_stats else 0,
                "active_days": month_stats[4] or 0 if month_stats else 0
            },
            "extra": extra_stats
        }
    }

@router.post("/change-password")
async def change_password(
    password_data: UserChangePassword,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """修改密码"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 验证旧密码
    if not bcrypt.checkpw(password_data.old_password.encode(), user.password_hash.encode()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误"
        )

    # 设置新密码
    new_password_hash = bcrypt.hashpw(
        password_data.new_password.encode(),
        bcrypt.gensalt()
    ).decode()

    user.password_hash = new_password_hash
    user.updated_at = datetime.utcnow()
    db.add(user)
    db.commit()

    return {
        "code": 200,
        "message": "密码修改成功"
    }

@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """上传头像"""
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的文件类型"
        )

    # 验证文件大小（最大5MB）
    max_size = 5 * 1024 * 1024
    contents = await file.read()
    if len(contents) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件大小不能超过5MB"
        )

    # 生成文件名
    file_ext = file.filename.split(".")[-1]
    file_name = f"{current_user['id']}_{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, "avatars", file_name)

    # 确保目录存在
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    # 保存文件
    with open(file_path, "wb") as f:
        f.write(contents)

    # 更新用户头像路径
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if user:
        # 删除旧头像文件（如果存在）
        if user.avatar:
            old_file_path = os.path.join(settings.UPLOAD_DIR, user.avatar)
            if os.path.exists(old_file_path):
                os.remove(old_file_path)

        # 更新头像路径
        user.avatar = f"/uploads/avatars/{file_name}"
        user.updated_at = datetime.utcnow()
        db.add(user)
        db.commit()

    return {
        "code": 200,
        "message": "头像上传成功",
        "data": {
            "avatar_url": f"/uploads/avatars/{file_name}"
        }
    }

@router.post("/switch-role")
async def switch_role(
    role: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """切换角色（仅限多角色用户）"""
    # 检查用户是否有该角色权限
    user_roles = db.execute(text("""
        SELECT role_type, is_active
        FROM user_roles
        WHERE user_id = :user_id AND role_type = :role AND is_active = true
    """), {"user_id": current_user["id"], "role": role}).fetchone()

    if not user_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="您没有该角色的权限"
        )

    # 更新用户当前角色
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if user:
        user.role = role
        user.updated_at = datetime.utcnow()
        db.add(user)
        db.commit()

        # 创建新的token
        from app.core.auth import create_tokens
        tokens = create_tokens(user.id, role)

        return {
            "code": 200,
            "message": f"已切换到{role}角色",
            "data": {
                "role": role,
                "access_token": tokens["access_token"],
                "refresh_token": tokens["refresh_token"]
            }
        }

    raise HTTPException(status_code=404, detail="用户不存在")

@router.get("/class")
async def get_user_class(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取用户班级信息"""
    # 查询用户的班级关系
    class_relations = db.execute(text("""
        SELECT c.id, c.name, c.grade, c.current_count, c.capacity,
               ucr.role_in_class, ucr.join_date
        FROM user_class_relations ucr
        JOIN classes c ON ucr.class_id = c.id
        WHERE ucr.user_id = :user_id AND ucr.is_active = true
    """), {"user_id": current_user["id"]}).fetchall()

    if not class_relations:
        return {
            "code": 200,
            "message": "用户暂无班级信息",
            "data": []
        }

    classes = []
    for relation in class_relations:
        classes.append({
            "id": relation[0],
            "name": relation[1],
            "grade": relation[2],
            "current_count": relation[3],
            "capacity": relation[4],
            "role_in_class": relation[5],
            "join_date": relation[6]
        })

    return {
        "code": 200,
        "message": "获取成功",
        "data": classes
    }