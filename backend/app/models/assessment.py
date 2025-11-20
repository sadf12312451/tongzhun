"""
评估模型
"""

from sqlmodel import Field, SQLModel, Column, JSON
from typing import Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

class AssessmentType(str, Enum):
    """评估类型枚举"""
    monthly = "monthly"
    semester = "semester"
    annual = "annual"
    special = "special"

class AssessmentStatus(str, Enum):
    """评估状态枚举"""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"

class AssessmentBase(SQLModel):
    """评估基础模型"""
    child_id: int = Field(foreign_key="children.id")
    assessor_id: str = Field(foreign_key="users.id")
    assessment_date: date
    assessment_type: Optional[AssessmentType] = None

    # 五大领域得分 (1.0-5.0)
    health_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    language_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    social_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    science_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    art_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    overall_score: Optional[float] = Field(default=None, ge=1.0, le=5.0)

    status: str = Field(default="completed", max_length=20)
    notes: Optional[str] = None

class Assessment(AssessmentBase, table=True):
    """评估数据库模型"""
    __tablename__ = "assessments"

    id: Optional[int] = Field(default=None, primary_key=True)

    # AI分析结果 (JSON字段) - 注释掉数据库中不存在的字段
    # prediction_result: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    # anomaly_result: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    # cluster_result: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    # recommendations: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))

    # ai_analyzed_at: Optional[datetime] = None  # 数据库中不存在此字段
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class AssessmentCreate(AssessmentBase):
    """创建评估模型"""
    # 覆盖基类必填字段，让它们可选（由后端自动设置）
    assessor_id: Optional[str] = None
    status: Optional[str] = None

    # AI分析结果可选 - 暂时注释，数据库表中不存在
    # prediction_result: Optional[Dict[str, Any]] = None
    # anomaly_result: Optional[Dict[str, Any]] = None
    # cluster_result: Optional[Dict[str, Any]] = None
    # recommendations: Optional[Dict[str, Any]] = None

class AssessmentRead(AssessmentBase):
    """评估响应模型"""
    id: int
    # prediction_result: Optional[Dict[str, Any]] = None
    # anomaly_result: Optional[Dict[str, Any]] = None
    # cluster_result: Optional[Dict[str, Any]] = None
    # recommendations: Optional[Dict[str, Any]] = None
    # ai_analyzed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    # 额外字段
    child_name: Optional[str] = None
    assessor_name: Optional[str] = None

class AssessmentUpdate(SQLModel):
    """更新评估模型"""
    assessment_date: Optional[date] = None
    assessment_type: Optional[AssessmentType] = None
    health_score: Optional[float] = None
    language_score: Optional[float] = None
    social_score: Optional[float] = None
    science_score: Optional[float] = None
    art_score: Optional[float] = None
    overall_score: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    prediction_result: Optional[Dict[str, Any]] = None
    anomaly_result: Optional[Dict[str, Any]] = None
    cluster_result: Optional[Dict[str, Any]] = None
    recommendations: Optional[Dict[str, Any]] = None