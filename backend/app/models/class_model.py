"""
班级模型
"""

from sqlmodel import Field, SQLModel
from typing import Optional
from datetime import datetime

class ClassBase(SQLModel):
    """班级基础模型"""
    name: str = Field(max_length=100)
    grade: Optional[str] = Field(max_length=50, default=None)  # 小班/中班/大班
    teacher_id: Optional[str] = Field(foreign_key="users.id", default=None)
    capacity: int = Field(default=30)
    current_count: int = Field(default=0)
    school_year: Optional[str] = Field(max_length=20, default=None)
    classroom_location: Optional[str] = Field(max_length=100, default=None)
    description: Optional[str] = None
    is_active: bool = Field(default=True)

class Class(ClassBase, table=True):
    """班级数据库模型"""
    __tablename__ = "classes"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ClassCreate(ClassBase):
    """创建班级模型"""
    pass

class ClassRead(ClassBase):
    """班级响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime
    teacher_name: Optional[str] = None  # 额外字段，从关联查询获取

class ClassUpdate(SQLModel):
    """更新班级模型"""
    name: Optional[str] = None
    grade: Optional[str] = None
    teacher_id: Optional[str] = None
    capacity: Optional[int] = None
    school_year: Optional[str] = None
    classroom_location: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None