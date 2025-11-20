"""
评估数据模型
"""

from sqlmodel import Field, SQLModel, Relationship
from typing import Optional
from datetime import datetime


class AssessmentBase(SQLModel):
    """评估基础模型"""
    child_id: int = Field(foreign_key="children.id")

    # 五大领域评分
    health_score: float = Field(ge=0, le=5)
    language_score: float = Field(ge=0, le=5)
    social_score: float = Field(ge=0, le=5)
    science_score: float = Field(ge=0, le=5)
    art_score: float = Field(ge=0, le=5)

    # 发育商
    dq_score: Optional[float] = None

    # 评估信息
    assessment_type: str = Field(default="monthly")  # monthly, quarterly, annual
    evaluator: Optional[str] = None
    notes: Optional[str] = None


class Assessment(AssessmentBase, table=True):
    """评估数据库模型"""
    __tablename__ = "assessments"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Optional["Child"] = Relationship(back_populates="assessments")

    # AI 分析结果（JSON 格式存储）
    prediction_result: Optional[str] = None  # 预测结果 JSON
    anomaly_result: Optional[str] = None    # 异常检测结果 JSON
    cluster_result: Optional[str] = None    # 聚类结果 JSON
    recommendations: Optional[str] = None   # 推荐建议 JSON


class AssessmentCreate(AssessmentBase):
    """创建评估时的模型"""
    pass


class AssessmentRead(AssessmentBase):
    """读取评估时的模型"""
    id: int
    created_at: datetime