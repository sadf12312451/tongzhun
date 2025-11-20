"""
用户模型
"""

from sqlmodel import Field, SQLModel
from typing import Optional
from datetime import datetime

class UserBase(SQLModel):
    """用户基础模型"""
    username: str = Field(max_length=50, unique=True, index=True)
    full_name: str = Field(max_length=100)
    role: str = Field(default="parent", max_length=20)  # teacher/parent/admin
    email: Optional[str] = Field(max_length=100, unique=True, default=None)
    phone: Optional[str] = Field(max_length=20, unique=True, default=None)
    avatar: Optional[str] = Field(max_length=255, default=None)
    is_active: bool = Field(default=True)

class User(UserBase, table=True):
    """用户数据库模型"""
    __tablename__ = "users"

    id: str = Field(primary_key=True, max_length=50)
    password_hash: str = Field(max_length=255)
    last_login: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(UserBase):
    """创建用户模型"""
    id: str = Field(max_length=50)
    password: str  # 明文密码，将在服务层加密

class UserRead(UserBase):
    """用户响应模型"""
    id: str
    last_login: Optional[datetime] = None
    created_at: datetime

class UserLogin(SQLModel):
    """用户登录模型"""
    username: str
    password: str