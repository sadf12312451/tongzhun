"""
幼儿相关数据模型
"""

from sqlmodel import Field, SQLModel, Relationship as SQLRelationship, JSON, Column
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date
from enum import Enum

if TYPE_CHECKING:
    from .class_model import Class
    from .assessment import Assessment
    from .report import Report
    from .record import ObservationRecord
    from .user import User

class Gender(str, Enum):
    """性别枚举"""
    male = "male"
    female = "female"

class DevelopmentStatus(str, Enum):
    """发展状态枚举"""
    excellent = "excellent"
    normal = "normal"
    attention = "attention"

class AttendanceStatus(str, Enum):
    """考勤状态枚举"""
    present = "present"
    absent = "absent"
    sick = "sick"
    holiday = "holiday"

class ParentRelationship(str, Enum):
    """家长关系枚举"""
    father = "father"
    mother = "mother"
    grandfather = "grandfather"
    grandmother = "grandmother"
    other = "other"

class ChildBase(SQLModel):
    """幼儿基础模型"""
    name: str = Field(max_length=50, index=True)
    gender: Gender
    birth_date: date
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    class_id: Optional[int] = None
    health_status: str = Field(default="healthy", max_length=20)
    development_status: DevelopmentStatus = Field(default=DevelopmentStatus.normal)
    avatar: Optional[str] = Field(max_length=255, default=None)
    id_card: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = Field(default=True)

class Child(ChildBase, table=True):
    """幼儿数据库模型"""
    __tablename__ = "children"

    id: Optional[int] = Field(default=None, primary_key=True)
    class_id: Optional[int] = Field(foreign_key="classes.id", default=None)
    age_months: Optional[int] = None  # 通过应用层计算
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    class_info: Optional["Class"] = SQLRelationship(back_populates="children")
    development_scores: List["ChildDevelopmentScore"] = SQLRelationship(back_populates="child")
    development_trends: List["ChildDevelopmentTrend"] = SQLRelationship(back_populates="child")
    health_records: List["ChildHealthRecord"] = SQLRelationship(back_populates="child")
    emergency_contacts: List["ChildEmergencyContact"] = SQLRelationship(back_populates="child")
    attendance_records: List["ChildAttendance"] = SQLRelationship(back_populates="child")
    parent_relations: List["ParentChildRelation"] = SQLRelationship(back_populates="child")
    # TODO: 当创建以下模型后取消注释
    # assessments: List["Assessment"] = SQLRelationship(back_populates="child")
    # reports: List["Report"] = SQLRelationship(back_populates="child")
    # observation_records: List["ObservationRecord"] = SQLRelationship(back_populates="child")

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

    @property
    def age_text(self) -> str:
        """获取年龄文本"""
        months = self.calculated_age_months
        years = months // 12
        remaining_months = months % 12
        if remaining_months == 0:
            return f"{years}岁"
        else:
            return f"{years}岁{remaining_months}个月"

class ChildDevelopmentScore(SQLModel, table=True):
    """幼儿发展得分模型"""
    __tablename__ = "child_development_scores"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    assessment_date: date
    health_score: Optional[float] = None
    language_score: Optional[float] = None
    social_score: Optional[float] = None
    science_score: Optional[float] = None
    art_score: Optional[float] = None
    overall_score: Optional[float] = None
    status: Optional[str] = Field(max_length=20, default=None)
    assessor_id: Optional[str] = Field(foreign_key="users.id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="development_scores")

class ChildDevelopmentTrend(SQLModel, table=True):
    """幼儿发展趋势模型"""
    __tablename__ = "child_development_trends"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    record_date: date
    age_months: Optional[int] = None
    overall_score: Optional[float] = None
    health_score: Optional[float] = None
    language_score: Optional[float] = None
    social_score: Optional[float] = None
    science_score: Optional[float] = None
    art_score: Optional[float] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    assessment_id: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="development_trends")

class ChildHealthRecord(SQLModel, table=True):
    """幼儿健康记录模型"""
    __tablename__ = "child_health_records"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    record_date: date
    height: Optional[float] = None
    weight: Optional[float] = None
    vision_left: Optional[str] = Field(max_length=10, default=None)
    vision_right: Optional[str] = Field(max_length=10, default=None)
    hearing_status: Optional[str] = Field(max_length=20, default=None)
    blood_type: Optional[str] = Field(max_length=10, default=None)
    allergies: Optional[str] = None
    medical_history: Optional[str] = None
    vaccinations: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    special_needs: Optional[str] = None
    doctor_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="health_records")

class ChildEmergencyContact(SQLModel, table=True):
    """幼儿紧急联系人模型"""
    __tablename__ = "child_emergency_contacts"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    contact_name: str = Field(max_length=50)
    contact_phone: str = Field(max_length=20)
    relationship: Optional[str] = Field(max_length=50, default=None)
    priority: int = Field(default=1)
    is_active: bool = Field(default=True)
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="emergency_contacts")

class ChildAttendance(SQLModel, table=True):
    """幼儿考勤模型"""
    __tablename__ = "child_attendance"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    attendance_date: date
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    status: AttendanceStatus = Field(default=AttendanceStatus.present)
    reason: Optional[str] = Field(max_length=200, default=None)
    temperature_morning: Optional[float] = None
    temperature_afternoon: Optional[float] = None
    created_by: Optional[str] = Field(foreign_key="users.id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="attendance_records")

class ParentChildRelation(SQLModel, table=True):
    """家长幼儿关系模型"""
    __tablename__ = "parent_child_relations"

    id: Optional[int] = Field(default=None, primary_key=True)
    child_id: int = Field(foreign_key="children.id")
    parent_id: Optional[str] = Field(foreign_key="users.id", default=None)
    parent_name: str = Field(max_length=50)
    parent_phone: str = Field(max_length=20)
    relationship: ParentRelationship
    is_primary: bool = Field(default=False)
    is_emergency: bool = Field(default=True)
    occupation: Optional[str] = Field(max_length=100, default=None)
    work_unit: Optional[str] = Field(max_length=200, default=None)
    can_pickup: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Child = SQLRelationship(back_populates="parent_relations")

# 请求/响应模型
class ChildCreate(SQLModel):
    """创建幼儿请求模型"""
    name: str
    gender: Gender
    birth_date: date
    enrollment_date: Optional[date] = None
    class_id: Optional[int] = None
    health_status: str = "healthy"
    development_status: DevelopmentStatus = DevelopmentStatus.normal
    id_card: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None

class ChildUpdate(SQLModel):
    """更新幼儿请求模型"""
    name: Optional[str] = None
    gender: Optional[Gender] = None
    birth_date: Optional[date] = None
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    class_id: Optional[int] = None
    health_status: Optional[str] = None
    development_status: Optional[DevelopmentStatus] = None
    avatar: Optional[str] = None
    id_card: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

class ChildRead(ChildBase):
    """幼儿响应模型"""
    id: int
    age_months: int
    age_text: str
    created_at: datetime
    updated_at: datetime
    class_name: Optional[str] = None

class ChildWithDetails(ChildRead):
    """包含详细信息的幼儿响应模型"""
    development_scores: List[ChildDevelopmentScore] = []
    health_records: List[ChildHealthRecord] = []
    emergency_contacts: List[ChildEmergencyContact] = []
    parent_relations: List[ParentChildRelation] = []
    recent_attendance: List[ChildAttendance] = []