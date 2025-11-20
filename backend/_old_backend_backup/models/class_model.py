"""
班级相关数据模型
"""

from sqlmodel import Field, SQLModel, Relationship as SQLRelationship, JSON, Column
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date
from enum import Enum

if TYPE_CHECKING:
    from .user import User, UserClassRelation
    from .child import Child

class Grade(str, Enum):
    """年级枚举"""
    small = "小班"
    medium = "中班"
    large = "大班"
    mixed = "混龄班"

class Semester(str, Enum):
    """学期枚举"""
    spring = "spring"
    autumn = "autumn"

class PeriodType(str, Enum):
    """统计周期类型"""
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"

class ClassBase(SQLModel):
    """班级基础模型"""
    name: str = Field(max_length=50)
    grade: Grade
    teacher_id: Optional[str] = Field(default=None)
    classroom: Optional[str] = Field(max_length=50, default=None)
    capacity: Optional[int] = None
    current_count: int = Field(default=0)
    school_year: Optional[str] = Field(max_length=20, default=None)
    semester: Semester = Field(default=Semester.autumn)
    is_active: bool = Field(default=True)

class Class(ClassBase, table=True):
    """班级数据库模型"""
    __tablename__ = "classes"

    id: Optional[int] = Field(default=None, primary_key=True)
    teacher_id: Optional[str] = Field(foreign_key="users.id", default=None)
    assistant_teacher_ids: Optional[List[str]] = Field(
        default=None,
        sa_column=Column(JSON)
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    children: List["Child"] = SQLRelationship(back_populates="class_info")
    statistics: List["ClassStatistics"] = SQLRelationship(back_populates="class_info")
    # user_relations: List["UserClassRelation"] = SQLRelationship(back_populates="class_info")

class ClassStatistics(SQLModel, table=True):
    """班级统计模型"""
    __tablename__ = "class_statistics"

    id: Optional[int] = Field(default=None, primary_key=True)
    class_id: int = Field(foreign_key="classes.id")
    stat_date: date
    period_type: PeriodType = Field(default=PeriodType.daily)
    total_children: Optional[int] = None
    present_children: Optional[int] = None
    avg_score: Optional[float] = None
    health_avg: Optional[float] = None
    language_avg: Optional[float] = None
    social_avg: Optional[float] = None
    science_avg: Optional[float] = None
    art_avg: Optional[float] = None
    excellent_count: Optional[int] = None
    good_count: Optional[int] = None
    average_count: Optional[int] = None
    below_average_count: Optional[int] = None
    assessment_count: Optional[int] = None
    report_count: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    class_info: Optional[Class] = SQLRelationship(back_populates="statistics")

# 请求/响应模型
class ClassCreate(ClassBase):
    """创建班级请求模型"""
    pass

class ClassUpdate(SQLModel):
    """更新班级请求模型"""
    name: Optional[str] = None
    grade: Optional[Grade] = None
    teacher_id: Optional[str] = None
    assistant_teacher_ids: Optional[List[str]] = None
    classroom: Optional[str] = None
    capacity: Optional[int] = None
    school_year: Optional[str] = None
    semester: Optional[Semester] = None
    is_active: Optional[bool] = None

class ClassRead(ClassBase):
    """班级响应模型"""
    id: int
    current_count: int
    created_at: datetime
    updated_at: datetime

class ClassWithChildren(ClassRead):
    """包含幼儿信息的班级响应模型"""
    children: List["Child"] = []

class ClassStatisticsRead(SQLModel):
    """班级统计响应模型"""
    class_id: int
    stat_date: date
    period_type: PeriodType
    total_children: Optional[int]
    present_children: Optional[int]
    attendance_rate: Optional[float]  # 计算字段
    avg_score: Optional[float]
    health_avg: Optional[float]
    language_avg: Optional[float]
    social_avg: Optional[float]
    science_avg: Optional[float]
    art_avg: Optional[float]
    performance_distribution: dict  # 优秀、良好、一般、需关注的分布

    @property
    def attendance_rate(self) -> Optional[float]:
        """计算出勤率"""
        if self.total_children and self.present_children:
            return round(self.present_children / self.total_children * 100, 1)
        return None

    @property
    def performance_distribution(self) -> dict:
        """获取表现分布"""
        return {
            "excellent": self.excellent_count or 0,
            "good": self.good_count or 0,
            "average": self.average_count or 0,
            "below_average": self.below_average_count or 0
        }