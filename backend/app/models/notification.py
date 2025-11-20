"""
通知模型
"""

from sqlmodel import Field, SQLModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class NotificationType(str, Enum):
    """通知类型枚举"""
    assessment = "assessment"  # 评估通知
    report = "report"  # 报告通知
    alert = "alert"  # 预警通知
    system = "system"  # 系统通知
    message = "message"  # 消息通知

class NotificationPriority(str, Enum):
    """通知优先级枚举"""
    high = "high"
    normal = "normal"
    low = "low"

class NotificationBase(SQLModel):
    """通知基础模型"""
    user_id: str = Field(foreign_key="users.id")
    type: NotificationType
    title: str = Field(max_length=200)
    content: Optional[str] = None
    link: Optional[str] = Field(max_length=500, default=None)
    related_id: Optional[int] = None  # 关联业务ID
    is_read: bool = Field(default=False)
    priority: NotificationPriority = Field(default=NotificationPriority.normal)

class Notification(NotificationBase, table=True):
    """通知数据库模型"""
    __tablename__ = "notifications"

    id: Optional[int] = Field(default=None, primary_key=True)
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class NotificationCreate(NotificationBase):
    """创建通知模型"""
    expires_at: Optional[datetime] = None

class NotificationRead(NotificationBase):
    """通知响应模型"""
    id: int
    expires_at: Optional[datetime] = None
    created_at: datetime

class NotificationUpdate(SQLModel):
    """更新通知模型"""
    is_read: Optional[bool] = None

class NotificationBatch(SQLModel):
    """批量操作模型"""
    notification_ids: List[int]
    action: str  # mark_read, delete