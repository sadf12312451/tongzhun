"""
认证相关 API 路由 - MySQL版本
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import bcrypt
import secrets
import string

from app.db.database import get_session
from app.models.user import User, UserRole, UserSession, UserStatistics
from app.models.child import ParentChildRelation
from app.models.class_model import Class
from app.core.auth import create_tokens, decode_token, verify_password
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["认证"])

# 请求和响应模型
class LoginRequest(BaseModel):
    username: str
    password: str
    role: Optional[str] = None  # teacher/parent/admin

class LoginResponse(BaseModel):
    code: int = 200
    message: str = "登录成功"
    data: dict

class UserInfo(BaseModel):
    id: str
    username: str
    full_name: str
    role: str
    phone: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None
    class_info: Optional[dict] = None
    children_info: Optional[List[dict]] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_session)
):
    """
    用户登录
    - 支持教师、家长、管理员登录
    - 返回 JWT token 和用户信息
    """
    # 查询用户 - 使用 SQLAlchemy ORM
    user = db.query(User).filter(User.username == request.username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 验证密码 - 使用 bcrypt
    # 注意：如果是从旧系统迁移，可能需要特殊处理
    try:
        # 尝试使用 bcrypt 验证
        if not bcrypt.checkpw(request.password.encode(), user.password_hash.encode()):
            # 如果 bcrypt 验证失败，尝试旧的 SHA256 方式（用于兼容）
            import hashlib
            old_hash = hashlib.sha256(request.password.encode()).hexdigest()
            if user.password_hash != old_hash:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户名或密码错误"
                )
            else:
                # 如果旧密码验证成功，更新为 bcrypt
                new_hash = bcrypt.hashpw(request.password.encode(), bcrypt.gensalt()).decode()
                user.password_hash = new_hash
                db.add(user)
                db.commit()
    except ValueError:
        # 如果不是有效的 bcrypt hash，尝试旧方式
        import hashlib
        old_hash = hashlib.sha256(request.password.encode()).hexdigest()
        if user.password_hash != old_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误"
            )
        else:
            # 更新为 bcrypt
            new_hash = bcrypt.hashpw(request.password.encode(), bcrypt.gensalt()).decode()
            user.password_hash = new_hash
            db.add(user)
            db.commit()

    # 检查用户状态
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )

    # 检查角色
    if request.role and user.role != request.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"该账号不是{request.role}角色"
        )

    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    db.add(user)

    # 创建会话记录
    session_token = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(64))
    new_session = UserSession(
        user_id=user.id,
        session_token=session_token,
        device_type="web",
        ip_address="",  # 可以从request中获取
        last_activity=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
    db.add(new_session)

    # 更新今日统计
    today = datetime.utcnow().date()
    today_stats = db.query(UserStatistics).filter(
        UserStatistics.user_id == user.id,
        UserStatistics.stat_date == today
    ).first()

    if today_stats:
        today_stats.login_count += 1
    else:
        today_stats = UserStatistics(
            user_id=user.id,
            stat_date=today,
            login_count=1,
            work_days=1
        )
        db.add(today_stats)

    db.commit()

    # 获取额外信息
    class_info = None
    children_info = None

    if user.role == UserRole.teacher:
        # 查询教师的班级信息 - 使用新的表结构
        result = db.execute(text("""
            SELECT c.id, c.name, c.grade, ucr.role_in_class, c.current_count
            FROM user_class_relations ucr
            JOIN classes c ON ucr.class_id = c.id
            WHERE ucr.user_id = :user_id AND ucr.is_active = true
            ORDER BY ucr.join_date DESC
            LIMIT 1
        """), {"user_id": user.id}).fetchone()

        if result:
            class_info = {
                "id": result[0],
                "name": result[1],
                "grade": result[2],
                "role": result[3],
                "student_count": result[4]
            }

    elif user.role == UserRole.parent:
        # 查询家长的孩子信息 - 使用新的表结构
        results = db.execute(text("""
            SELECT c.id, c.name, c.gender, c.birth_date, cl.name as class_name,
                   TIMESTAMPDIFF(MONTH, c.birth_date, CURDATE()) as age_months
            FROM parent_child_relations pcr
            JOIN children c ON pcr.child_id = c.id
            LEFT JOIN classes cl ON c.class_id = cl.id
            WHERE pcr.parent_id = :user_id
            AND c.is_active = true
        """), {"user_id": user.id}).fetchall()

        children_info = []
        for r in results:
            age_months = r[5] if r[5] else 0
            children_info.append({
                "id": r[0],
                "name": r[1],
                "gender": r[2],
                "birth_date": r[3].strftime("%Y-%m-%d") if r[3] else None,
                "age_months": age_months,
                "age_text": f"{age_months//12}岁{age_months%12}个月" if age_months else "未知",
                "class_name": r[4]
            })

    # 创建 tokens
    tokens = create_tokens(user.id, user.role)

    # 构建响应
    response_data = {
        "token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "phone": user.phone,
            "email": user.email,
            "avatar": user.avatar,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
    }

    if class_info:
        response_data["user"]["class_info"] = class_info
    if children_info:
        response_data["user"]["children_info"] = children_info

    return LoginResponse(data=response_data)

@router.post("/logout")
async def logout(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    用户登出
    - 清除会话记录
    - JWT 是无状态的，实际登出操作应在客户端删除 token
    """
    # 清除用户的活跃会话
    db.query(UserSession).filter(
        UserSession.user_id == current_user["id"],
        UserSession.expires_at > datetime.utcnow()
    ).update({"expires_at": datetime.utcnow()})

    db.commit()

    return {
        "code": 200,
        "message": "登出成功",
        "data": {
            "user_id": current_user["id"],
            "username": current_user.get("username")
        }
    }

@router.post("/refresh")
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_session)
):
    """
    刷新访问令牌
    使用 refresh_token 获取新的 access_token
    """
    payload = decode_token(request.refresh_token)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )

    user_id = payload.get("sub")
    role = payload.get("role")

    if not user_id or not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )

    # 验证用户是否存在且活跃
    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用"
        )

    # 创建新的访问令牌
    tokens = create_tokens(user_id, role)

    return {
        "code": 200,
        "message": "令牌刷新成功",
        "data": {
            "access_token": tokens["access_token"],
            "token_type": "Bearer"
        }
    }

@router.get("/me")
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    获取当前登录用户信息
    """
    user_id = current_user["id"]

    # 获取用户完整信息
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    user_role = user.role

    # 获取额外信息
    additional_info = {}

    if user_role == UserRole.teacher:
        # 获取教师统计信息
        result = db.execute(text("""
            SELECT
                (SELECT COUNT(*) FROM assessments WHERE assessor_id = :user_id) as assessment_count,
                (SELECT COUNT(*) FROM reports WHERE created_by = :user_id) as report_count,
                (SELECT COUNT(*) FROM children c
                 JOIN user_class_relations ucr ON c.class_id = ucr.class_id
                 WHERE ucr.user_id = :user_id AND ucr.is_active = true AND c.is_active = true) as student_count
        """), {"user_id": user_id}).fetchone()

        if result:
            additional_info["stats"] = {
                "assessment_count": result[0] or 0,
                "report_count": result[1] or 0,
                "student_count": result[2] or 0
            }

    elif user_role == UserRole.parent:
        # 获取家长的孩子最新评估
        results = db.execute(text("""
            SELECT c.name,
                   (SELECT MAX(assessment_date) FROM assessments WHERE child_id = c.id) as last_assessment,
                   (SELECT AVG(overall_score) FROM child_development_scores WHERE child_id = c.id) as avg_score
            FROM parent_child_relations pcr
            JOIN children c ON pcr.child_id = c.id
            WHERE pcr.parent_id = :user_id AND c.is_active = true
        """), {"user_id": user_id}).fetchall()

        if results:
            additional_info["children_stats"] = [
                {
                    "name": stat[0],
                    "last_assessment": stat[1].strftime("%Y-%m-%d") if stat[1] else None,
                    "avg_score": round(stat[2], 1) if stat[2] else None
                }
                for stat in results
            ]

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "email": user.email,
            "phone": user.phone,
            "avatar": user.avatar,
            "is_active": user.is_active,
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            **additional_info
        }
    }

@router.put("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    修改密码
    """
    user = db.query(User).filter(User.id == current_user["id"]).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 验证旧密码
    try:
        if not bcrypt.checkpw(old_password.encode(), user.password_hash.encode()):
            # 尝试旧的SHA256方式
            import hashlib
            old_hash = hashlib.sha256(old_password.encode()).hexdigest()
            if user.password_hash != old_hash:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="原密码错误"
                )
    except ValueError:
        # 如果不是有效的bcrypt hash，尝试SHA256
        import hashlib
        old_hash = hashlib.sha256(old_password.encode()).hexdigest()
        if user.password_hash != old_hash:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="原密码错误"
            )

    # 更新密码 - 使用 bcrypt
    new_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
    user.password_hash = new_hash
    user.updated_at = datetime.utcnow()

    db.add(user)
    db.commit()

    return {
        "code": 200,
        "message": "密码修改成功",
        "data": None
    }

@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_session)
):
    """
    忘记密码 - 发送重置邮件
    """
    # 查询用户
    user = db.query(User).filter(User.email == request.email).first()

    # 为了安全，无论邮箱是否存在都返回相同的消息
    if not user:
        return {
            "code": 200,
            "message": "如果邮箱存在，重置链接已发送到您的邮箱",
            "data": None
        }

    # 生成重置令牌
    reset_token = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))

    # 存储令牌到数据库（使用user_tokens表）
    db.execute(text("""
        INSERT INTO user_tokens (user_id, token_type, token_hash, expires_at, created_at)
        VALUES (:user_id, 'reset_password', :token_hash, :expires_at, NOW())
    """), {
        "user_id": user.id,
        "token_hash": reset_token,
        "expires_at": datetime.utcnow() + timedelta(hours=1)
    })
    db.commit()

    # TODO: 实际发送邮件
    # send_reset_email(user.email, reset_token)

    # 开发环境下，可以在响应中返回令牌（生产环境不要这样做）
    if True:  # 开发模式
        return {
            "code": 200,
            "message": "重置链接已发送到您的邮箱",
            "data": {
                "reset_token": reset_token,  # 仅开发环境
                "expires_in": "1小时"
            }
        }

    return {
        "code": 200,
        "message": "如果邮箱存在，重置链接已发送到您的邮箱",
        "data": None
    }

@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_session)
):
    """
    重置密码 - 使用令牌重置
    """
    # 验证令牌
    token_record = db.execute(text("""
        SELECT user_id, expires_at, is_revoked
        FROM user_tokens
        WHERE token_hash = :token_hash
        AND token_type = 'reset_password'
        ORDER BY created_at DESC
        LIMIT 1
    """), {"token_hash": request.token}).fetchone()

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的重置令牌"
        )

    if token_record[2]:  # is_revoked
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="令牌已被使用"
        )

    if token_record[1] < datetime.utcnow():  # expires_at
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="令牌已过期"
        )

    # 更新密码
    user = db.query(User).filter(User.id == token_record[0]).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 设置新密码
    new_hash = bcrypt.hashpw(request.new_password.encode(), bcrypt.gensalt()).decode()
    user.password_hash = new_hash
    user.updated_at = datetime.utcnow()
    db.add(user)

    # 标记令牌为已使用
    db.execute(text("""
        UPDATE user_tokens
        SET is_revoked = true
        WHERE token_hash = :token_hash
    """), {"token_hash": request.token})

    db.commit()

    return {
        "code": 200,
        "message": "密码重置成功",
        "data": None
    }