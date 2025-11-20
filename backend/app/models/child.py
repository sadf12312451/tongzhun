"""
幼儿模型
"""

from sqlmodel import Field, SQLModel
from typing import Optional
from datetime import datetime, date
from enum import Enum

class Gender(str, Enum):
    """性别枚举"""
    male = "male"
    female = "female"

class HealthStatus(str, Enum):
    """健康状态枚举"""
    healthy = "healthy"
    attention = "attention"
    special = "special"

class DevelopmentStatus(str, Enum):
    """发展状态枚举"""
    excellent = "excellent"
    normal = "normal"
    attention = "attention"

class ChildBase(SQLModel):
    """幼儿基础模型"""
    name: str = Field(max_length=50, index=True)
    gender: Gender
    birth_date: date
    class_id: Optional[int] = Field(foreign_key="classes.id", default=None)
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    health_status: HealthStatus = Field(default=HealthStatus.healthy)
    development_status: DevelopmentStatus = Field(default=DevelopmentStatus.normal)
    avatar: Optional[str] = Field(max_length=255, default=None)
    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = Field(default=True)

class Child(ChildBase, table=True):
    """幼儿数据库模型"""
    __tablename__ = "children"

    id: Optional[int] = Field(default=None, primary_key=True)
    age_months: Optional[int] = None  # 月龄，在应用层计算
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def calculated_age_months(self) -> int:
        """计算月龄"""
        if self.birth_date:
            today = date.today()
            months = (today.year - self.birth_date.year) * 12
            months += today.month - self.birth_date.month
            if today.day < self.birth_date.day:
                months -= 1
            return max(0, months)
        return 0

class ChildCreate(ChildBase):
    """创建幼儿模型"""
    pass

class ChildRead(ChildBase):
    """幼儿响应模型"""
    id: int
    age_months: int
    created_at: datetime
    updated_at: datetime
    class_name: Optional[str] = None  # 额外字段，从关联查询获取

class ChildUpdate(SQLModel):
    """更新幼儿模型"""
    name: Optional[str] = None
    gender: Optional[Gender] = None
    birth_date: Optional[date] = None
    class_id: Optional[int] = None
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    health_status: Optional[HealthStatus] = None
    development_status: Optional[DevelopmentStatus] = None
    avatar: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None