"""
观察记录模型
"""

from sqlmodel import Field, SQLModel, Column, JSON
from typing import Optional, List, Dict
from datetime import datetime, date, time
from enum import Enum

class RecordType(str, Enum):
    """记录类型枚举"""
    milestone = "milestone"  # 里程碑
    daily = "daily"          # 日常记录
    health = "health"        # 健康记录
    skill = "skill"          # 技能发展
    behavior = "behavior"    # 行为观察（保留兼容）
    photo = "photo"          # 照片记录（保留兼容）
    video = "video"          # 视频记录（保留兼容）

class DevelopmentDomain(str, Enum):
    """发展领域枚举"""
    health = "健康"
    language = "语言"
    social = "社会"
    science = "科学"
    art = "艺术"

class ObservationRecordBase(SQLModel):
    """观察记录基础模型"""
    child_id: int = Field(foreign_key="children.id")
    observer_id: str = Field(foreign_key="users.id")
    record_type: RecordType = Field(default=RecordType.daily)
    title: Optional[str] = Field(max_length=200, default=None)
    content: str  # 记录内容
    category: Optional[str] = Field(max_length=50, default=None)  # 分类
    observation_date: date
    observation_time: Optional[time] = None
    location: Optional[str] = Field(max_length=100, default=None)
    domain: Optional[DevelopmentDomain] = None
    is_public: bool = Field(default=False)  # 是否对家长可见
    media_count: int = Field(default=0)
    # 新增字段
    ai_analysis: Optional[str] = None  # AI分析结果
    likes_count: int = Field(default=0)  # 点赞数
    comments_count: int = Field(default=0)  # 评论数

class ObservationRecord(ObservationRecordBase, table=True):
    """观察记录数据库模型"""
    __tablename__ = "observation_records"

    id: Optional[int] = Field(default=None, primary_key=True)
    tags: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))
    # 媒体文件URLs，存储格式: [{"type": "image", "url": "/uploads/xxx.jpg", "thumbnail": "/thumbnails/xxx.jpg"}]
    media_urls: Optional[List[Dict]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ObservationRecordCreate(ObservationRecordBase):
    """创建观察记录模型"""
    tags: Optional[List[str]] = None
    media_urls: Optional[List[Dict]] = None

class ObservationRecordRead(ObservationRecordBase):
    """观察记录响应模型"""
    id: int
    tags: Optional[List[str]] = None
    media_urls: Optional[List[Dict]] = None  # 媒体文件列表
    created_at: datetime
    updated_at: datetime

    # 额外字段
    child_name: Optional[str] = None
    observer_name: Optional[str] = None
    liked: Optional[bool] = False  # 当前用户是否点赞（前端需要）

    # 为前端兼容性转换
    @property
    def media(self):
        """将media_urls转换为前端期望的格式"""
        return self.media_urls if self.media_urls else []

    @property
    def likes(self):
        """前端期望的字段名"""
        return self.likes_count

    @property
    def comments(self):
        """前端期望的字段名"""
        return self.comments_count

class ObservationRecordUpdate(SQLModel):
    """更新观察记录模型"""
    record_type: Optional[RecordType] = None
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    observation_date: Optional[date] = None
    observation_time: Optional[time] = None
    location: Optional[str] = None
    domain: Optional[DevelopmentDomain] = None
    tags: Optional[List[str]] = None
    media_urls: Optional[List[Dict]] = None
    is_public: Optional[bool] = None
    ai_analysis: Optional[str] = None