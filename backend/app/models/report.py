"""
报告模型
"""

from sqlmodel import Field, SQLModel
from typing import Optional
from datetime import datetime
from enum import Enum

class ReportType(str, Enum):
    """报告类型枚举"""
    standard = "standard"
    intelligent = "intelligent"
    custom = "custom"

class ReportFormat(str, Enum):
    """报告格式枚举"""
    html = "html"
    pdf = "pdf"
    markdown = "markdown"
    json = "json"
    docx = "docx"  # Word文档格式

class ReportStatus(str, Enum):
    """报告状态枚举"""
    generating = "generating"
    completed = "completed"
    failed = "failed"

class ReportBase(SQLModel):
    """报告基础模型"""
    child_id: int = Field(foreign_key="children.id")
    assessment_id: Optional[int] = Field(foreign_key="assessments.id", default=None)
    report_type: ReportType = Field(default=ReportType.standard)
    title: str = Field(max_length=200)
    content: Optional[str] = None  # HTML或Markdown内容
    file_path: Optional[str] = Field(max_length=500, default=None)
    format: ReportFormat = Field(default=ReportFormat.html)
    status: ReportStatus = Field(default=ReportStatus.completed)
    generated_by: str = Field(default="AI", max_length=50)
    is_shared: bool = Field(default=False)
    view_count: int = Field(default=0)

class Report(ReportBase, table=True):
    """报告数据库模型"""
    __tablename__ = "reports"

    id: Optional[int] = Field(default=None, primary_key=True)
    share_code: Optional[str] = Field(max_length=100, unique=True, default=None)
    share_expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ReportCreate(SQLModel):
    """创建报告模型"""
    assessment_id: int = Field(foreign_key="assessments.id")  # 必填：评估ID
    report_type: ReportType = Field(default=ReportType.standard)
    title: Optional[str] = None  # 可选，后端会生成默认标题
    format: ReportFormat = Field(default=ReportFormat.html)
    # child_id 将从 assessment 中获取，不需要前端传递

class ReportRead(ReportBase):
    """报告响应模型"""
    id: int
    share_code: Optional[str] = None
    share_expires_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    # 额外字段
    child_name: Optional[str] = None
    assessment_date: Optional[datetime] = None

class ReportUpdate(SQLModel):
    """更新报告模型"""
    title: Optional[str] = None
    content: Optional[str] = None
    file_path: Optional[str] = None
    status: Optional[ReportStatus] = None
    is_shared: Optional[bool] = None

class ReportShare(SQLModel):
    """报告分享模型"""
    report_id: int
    expires_hours: int = Field(default=72, ge=1, le=720)  # 1小时到30天