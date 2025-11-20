"""
认证依赖项
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db.database import get_session
from app.core.auth import decode_token
import sqlite3

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_session)
) -> dict:
    """
    获取当前用户
    从 JWT token 中解析用户信息
    """
    token = credentials.credentials
    payload = decode_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id: str = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据"
        )

    # 使用原生 SQL 查询用户信息
    conn = sqlite3.connect('kindergarten.db')
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, username, full_name, role, phone, email, status, avatar_url
        FROM users
        WHERE id = ? AND status = 'active'
    ''', (user_id,))

    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return {
        "id": user[0],
        "username": user[1],
        "full_name": user[2],
        "role": user[3],
        "phone": user[4],
        "email": user[5],
        "status": user[6],
        "avatar_url": user[7]
    }

def get_current_teacher(current_user: dict = Depends(get_current_user)) -> dict:
    """确保当前用户是教师"""
    if current_user["role"] != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要教师权限"
        )
    return current_user

def get_current_parent(current_user: dict = Depends(get_current_user)) -> dict:
    """确保当前用户是家长"""
    if current_user["role"] != "parent":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要家长权限"
        )
    return current_user

def get_current_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """确保当前用户是管理员"""
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user

class RoleChecker:
    """角色检查器"""
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: dict = Depends(get_current_user)) -> dict:
        if current_user["role"] not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"需要以下角色之一: {', '.join(self.allowed_roles)}"
            )
        return current_user

# 便捷的角色检查器实例
allow_teacher_parent = RoleChecker(["teacher", "parent"])
allow_teacher_admin = RoleChecker(["teacher", "admin"])
allow_all_roles = RoleChecker(["teacher", "parent", "admin"])