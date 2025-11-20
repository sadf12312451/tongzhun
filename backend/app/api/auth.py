"""
用户认证API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.db.database import get_session
from app.models import User, UserCreate, UserRead, UserLogin
from app.core.security import (
    verify_password, get_password_hash,
    create_access_token, get_current_active_user
)
from datetime import datetime, timedelta
from typing import Dict, Any

router = APIRouter(prefix="/api/auth", tags=["认证"])

@router.post("/register", response_model=UserRead)
def register(user: UserCreate, session: Session = Depends(get_session)):
    """用户注册"""
    # 检查用户名是否存在
    existing_user = session.exec(
        select(User).where(User.username == user.username)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 创建新用户
    db_user = User(
        id=user.id,
        username=user.username,
        password_hash=get_password_hash(user.password),
        full_name=user.full_name,
        role=user.role,
        email=user.email,
        phone=user.phone,
        avatar=user.avatar,
        is_active=user.is_active
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return UserRead.from_orm(db_user)

@router.post("/login")
def login(credentials: UserLogin, session: Session = Depends(get_session)) -> Dict[str, Any]:
    """用户登录"""
    # 查询用户
    user = session.exec(
        select(User).where(User.username == credentials.username)
    ).first()

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )

    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    session.add(user)
    session.commit()

    # 创建访问令牌
    access_token = create_access_token(
        data={"sub": user.id, "role": user.role}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "email": user.email,
            "avatar": user.avatar
        }
    }

@router.get("/me", response_model=UserRead)
def get_current_user(current_user: User = Depends(get_current_active_user)):
    """获取当前用户信息"""
    return UserRead.from_orm(current_user)

@router.post("/logout")
def logout(current_user: User = Depends(get_current_active_user)):
    """用户登出"""
    # 前端应清除token
    return {"message": "登出成功"}