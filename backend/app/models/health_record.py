"""
幼儿健康记录模型
"""

from sqlmodel import Field, SQLModel, JSON, Column
from typing import Optional, Dict, Any, List
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

class VisionStatus(str, Enum):
    """视力状态枚举"""
    normal = "normal"  # 正常
    myopia = "myopia"  # 近视
    hyperopia = "hyperopia"  # 远视
    astigmatism = "astigmatism"  # 散光
    attention = "attention"  # 需关注

class HearingStatus(str, Enum):
    """听力状态枚举"""
    normal = "normal"  # 正常
    attention = "attention"  # 需关注
    abnormal = "abnormal"  # 异常

class BloodType(str, Enum):
    """血型枚举"""
    A = "A"
    B = "B"
    AB = "AB"
    O = "O"
    UNKNOWN = "UNKNOWN"

class HealthRecordBase(SQLModel):
    """健康记录基础模型"""
    child_id: int = Field(foreign_key="children.id", index=True)
    record_date: date = Field(index=True)

    # 基础测量数据
    height: Optional[float] = Field(default=None, description="身高（厘米）", ge=0, le=250)
    weight: Optional[float] = Field(default=None, description="体重（千克）", ge=0, le=200)
    bmi: Optional[float] = Field(default=None, description="BMI指数")
    head_circumference: Optional[float] = Field(default=None, description="头围（厘米）", ge=0, le=100)
    chest_circumference: Optional[float] = Field(default=None, description="胸围（厘米）", ge=0, le=150)

    # 视力数据
    vision_left: Optional[str] = Field(default=None, max_length=10, description="左眼视力")
    vision_right: Optional[str] = Field(default=None, max_length=10, description="右眼视力")
    vision_status: Optional[VisionStatus] = Field(default=None, description="视力状态")

    # 听力数据
    hearing_status: Optional[HearingStatus] = Field(default=HearingStatus.normal, description="听力状态")
    hearing_notes: Optional[str] = Field(default=None, description="听力备注")

    # 血型和过敏信息
    blood_type: Optional[BloodType] = Field(default=BloodType.UNKNOWN, description="血型")
    allergies: Optional[str] = Field(default=None, description="过敏史")

    # 其他医疗信息
    medical_history: Optional[str] = Field(default=None, description="病史记录")
    vaccinations: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON), description="疫苗接种记录")
    special_needs: Optional[str] = Field(default=None, description="特殊需求")
    doctor_notes: Optional[str] = Field(default=None, description="医生备注")

    # 生活习惯
    sleep_hours: Optional[float] = Field(default=None, description="日均睡眠时长（小时）", ge=0, le=24)
    diet_notes: Optional[str] = Field(default=None, description="饮食备注")
    exercise_minutes: Optional[int] = Field(default=None, description="日均运动时长（分钟）", ge=0, le=1440)

    def calculate_bmi(self) -> Optional[float]:
        """计算BMI指数"""
        if self.height and self.weight and self.height > 0:
            height_m = self.height / 100  # 转换为米
            return round(self.weight / (height_m ** 2), 2)
        return None

class ChildHealthRecord(HealthRecordBase, table=True):
    """健康记录数据库模型"""
    __tablename__ = "child_health_records"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def __init__(self, **data):
        super().__init__(**data)
        # 自动计算BMI
        if self.height and self.weight and not self.bmi:
            self.bmi = self.calculate_bmi()

class HealthRecordCreate(HealthRecordBase):
    """创建健康记录模型"""
    pass

class HealthRecordRead(HealthRecordBase):
    """健康记录响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime
    child_name: Optional[str] = None  # 额外字段，从关联查询获取
    age_months: Optional[int] = None  # 记录时的月龄

class HealthRecordUpdate(SQLModel):
    """更新健康记录模型"""
    record_date: Optional[date] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    bmi: Optional[float] = None
    head_circumference: Optional[float] = None
    chest_circumference: Optional[float] = None
    vision_left: Optional[str] = None
    vision_right: Optional[str] = None
    vision_status: Optional[VisionStatus] = None
    hearing_status: Optional[HearingStatus] = None
    hearing_notes: Optional[str] = None
    blood_type: Optional[BloodType] = None
    allergies: Optional[str] = None
    medical_history: Optional[str] = None
    vaccinations: Optional[Dict[str, Any]] = None
    special_needs: Optional[str] = None
    doctor_notes: Optional[str] = None
    sleep_hours: Optional[float] = None
    diet_notes: Optional[str] = None
    exercise_minutes: Optional[int] = None

class HealthStatistics(SQLModel):
    """健康统计模型"""
    child_id: int
    child_name: str
    latest_height: Optional[float] = None
    latest_weight: Optional[float] = None
    latest_bmi: Optional[float] = None
    height_percentile: Optional[float] = None  # 身高百分位
    weight_percentile: Optional[float] = None  # 体重百分位
    growth_trend: Optional[str] = None  # 生长趋势：fast, normal, slow
    health_warnings: List[str] = []  # 健康预警信息

class GrowthChart(SQLModel):
    """生长曲线数据模型"""
    child_id: int
    dates: List[str] = []  # 日期列表
    heights: List[float] = []  # 身高数据
    weights: List[float] = []  # 体重数据
    bmis: List[float] = []  # BMI数据
    standard_heights: List[float] = []  # 标准身高曲线
    standard_weights: List[float] = []  # 标准体重曲线