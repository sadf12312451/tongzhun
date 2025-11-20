"""
报告数据模型
"""

from sqlmodel import Field, SQLModel, Relationship
from typing import Optional
from datetime import datetime


class ReportBase(SQLModel):
    """报告基础模型"""
    child_id: int = Field(foreign_key="children.id")
    assessment_id: Optional[int] = Field(default=None, foreign_key="assessments.id")

    report_type: str = Field(default="comprehensive")  # comprehensive, monthly, special
    format: str = Field(default="pdf")  # pdf, docx, html, markdown, txt, image

    # 报告内容
    title: str
    content: str  # 报告主要内容（JSON 或 HTML）
    summary: Optional[str] = None  # AI 生成的摘要


class Report(ReportBase, table=True):
    """报告数据库模型"""
    __tablename__ = "reports"

    id: Optional[int] = Field(default=None, primary_key=True)
    file_path: Optional[str] = None  # 生成的文件路径
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    child: Optional["Child"] = Relationship(back_populates="reports")


class ReportCreate(ReportBase):
    """创建报告时的模型"""
    pass


class ReportRead(ReportBase):
    """读取报告时的模型"""
    id: int
    file_path: Optional[str]
    created_at: datetime