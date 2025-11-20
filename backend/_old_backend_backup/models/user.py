"""
用户相关数据模型
"""

from sqlmodel import Field, SQLModel, Relationship as SQLRelationship, JSON, Column
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from enum import Enum

if TYPE_CHECKING:
    from .child import Child
    from .class_model import Class
    from .assessment import Assessment
    from .report import Report
    from .record import ObservationRecord

class UserRole(str, Enum):
    """用户角色枚举"""
    teacher = "teacher"
    parent = "parent"
    admin = "admin"

class UserBase(SQLModel):
    """用户基础模型"""
    username: str = Field(max_length=50, unique=True, index=True)
    full_name: str = Field(max_length=100)
    role: UserRole = Field(default=UserRole.parent)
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
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    settings: Optional["UserSettings"] = SQLRelationship(back_populates="user")
    user_roles: List["UserRoleRelation"] = SQLRelationship(back_populates="user")
    sessions: List["UserSession"] = SQLRelationship(back_populates="user")
    statistics: List["UserStatistics"] = SQLRelationship(back_populates="user")
    class_relations: List["UserClassRelation"] = SQLRelationship(back_populates="user")
    dashboard_settings: Optional["UserDashboardSettings"] = SQLRelationship(back_populates="user")

    # TODO: 当创建以下模型后取消注释
    # 作为评估者
    # assessments: List["Assessment"] = SQLRelationship(back_populates="assessor")

    # 作为观察者
    # observation_records: List["ObservationRecord"] = SQLRelationship(back_populates="observer")

class UserSettings(SQLModel, table=True):
    """用户设置模型"""
    __tablename__ = "user_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", unique=True)
    notification_enabled: bool = Field(default=True)
    notification_email: bool = Field(default=True)
    notification_sms: bool = Field(default=False)
    notification_push: bool = Field(default=True)
    theme: str = Field(default="light", max_length=20)
    language: str = Field(default="zh-CN", max_length=20)
    font_size: str = Field(default="medium", max_length=20)
    auto_save: bool = Field(default=True)
    privacy_settings: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    user: User = SQLRelationship(back_populates="settings")

class UserRoleRelation(SQLModel, table=True):
    """用户角色关系模型"""
    __tablename__ = "user_roles"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    role_type: UserRole
    is_active: bool = Field(default=True)
    class_id: Optional[int] = None
    child_id: Optional[int] = None
    permissions: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    user: User = SQLRelationship(back_populates="user_roles")

class UserSession(SQLModel, table=True):
    """用户会话模型"""
    __tablename__ = "user_sessions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    session_token: str = Field(max_length=255, unique=True)
    device_type: Optional[str] = Field(max_length=50, default=None)
    device_id: Optional[str] = Field(max_length=100, default=None)
    ip_address: Optional[str] = Field(max_length=50, default=None)
    user_agent: Optional[str] = None
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    user: User = SQLRelationship(back_populates="sessions")

class UserStatistics(SQLModel, table=True):
    """用户统计模型"""
    __tablename__ = "user_statistics"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    stat_date: datetime
    login_count: int = Field(default=0)
    work_days: int = Field(default=0)
    assessments_count: int = Field(default=0)
    reports_count: int = Field(default=0)
    records_count: int = Field(default=0)
    total_usage_minutes: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    user: User = SQLRelationship(back_populates="statistics")

class UserClassRelation(SQLModel, table=True):
    """用户班级关系模型"""
    __tablename__ = "user_class_relations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    class_id: int = Field(foreign_key="classes.id")
    role_in_class: str  # main_teacher, assistant_teacher, parent
    join_date: datetime
    leave_date: Optional[datetime] = None
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    user: User = SQLRelationship(back_populates="class_relations")

class UserDashboardSettings(SQLModel, table=True):
    """用户仪表盘设置模型"""
    __tablename__ = "user_dashboard_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", unique=True)
    show_statistics: bool = Field(default=True)
    show_recent_activities: bool = Field(default=True)
    show_alerts: bool = Field(default=True)
    show_quick_actions: bool = Field(default=True)
    dashboard_layout: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    widget_settings: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    user: User = SQLRelationship(back_populates="dashboard_settings")

# 请求/响应模型
class UserCreate(UserBase):
    """创建用户请求模型"""
    password: str

class UserUpdate(SQLModel):
    """更新用户请求模型"""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar: Optional[str] = None

class UserRead(UserBase):
    """用户响应模型"""
    id: str
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

class UserLogin(SQLModel):
    """用户登录请求模型"""
    username: str
    password: str
    role: Optional[UserRole] = None

class UserChangePassword(SQLModel):
    """修改密码请求模型"""
    old_password: str
    new_password: str