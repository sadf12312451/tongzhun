"""
数据模型包

导出所有数据模型供外部使用
"""

# 用户模型
from app.models.user import (
    User,
    UserBase,
    UserCreate,
    UserRead,
    UserLogin
)

# 班级模型
from app.models.class_model import (
    Class,
    ClassBase,
    ClassCreate,
    ClassRead,
    ClassUpdate
)

# 幼儿模型
from app.models.child import (
    Child,
    ChildBase,
    ChildCreate,
    ChildRead,
    ChildUpdate,
    Gender,
    HealthStatus,
    DevelopmentStatus
)

# 评估模型
from app.models.assessment import (
    Assessment,
    AssessmentBase,
    AssessmentCreate,
    AssessmentRead,
    AssessmentUpdate,
    AssessmentType,
    AssessmentStatus
)

# 报告模型
from app.models.report import (
    Report,
    ReportBase,
    ReportCreate,
    ReportRead,
    ReportUpdate,
    ReportShare,
    ReportType,
    ReportFormat,
    ReportStatus
)

# 观察记录模型
from app.models.observation_record import (
    ObservationRecord,
    ObservationRecordBase,
    ObservationRecordCreate,
    ObservationRecordRead,
    ObservationRecordUpdate,
    RecordType,
    DevelopmentDomain
)

# 通知模型
from app.models.notification import (
    Notification,
    NotificationBase,
    NotificationCreate,
    NotificationRead,
    NotificationUpdate,
    NotificationBatch,
    NotificationType,
    NotificationPriority
)

# 健康记录模型
from app.models.health_record import (
    ChildHealthRecord,
    HealthRecordBase,
    HealthRecordCreate,
    HealthRecordRead,
    HealthRecordUpdate,
    HealthStatistics,
    GrowthChart,
    VisionStatus,
    HearingStatus,
    BloodType
)

__all__ = [
    # User
    "User", "UserBase", "UserCreate", "UserRead", "UserLogin",

    # Class
    "Class", "ClassBase", "ClassCreate", "ClassRead", "ClassUpdate",

    # Child
    "Child", "ChildBase", "ChildCreate", "ChildRead", "ChildUpdate",
    "Gender", "HealthStatus", "DevelopmentStatus",

    # Assessment
    "Assessment", "AssessmentBase", "AssessmentCreate",
    "AssessmentRead", "AssessmentUpdate", "AssessmentType", "AssessmentStatus",

    # Report
    "Report", "ReportBase", "ReportCreate", "ReportRead",
    "ReportUpdate", "ReportShare", "ReportType", "ReportFormat", "ReportStatus",

    # ObservationRecord
    "ObservationRecord", "ObservationRecordBase", "ObservationRecordCreate",
    "ObservationRecordRead", "ObservationRecordUpdate", "RecordType", "DevelopmentDomain",

    # Notification
    "Notification", "NotificationBase", "NotificationCreate",
    "NotificationRead", "NotificationUpdate", "NotificationBatch",
    "NotificationType", "NotificationPriority",

    # HealthRecord
    "ChildHealthRecord", "HealthRecordBase", "HealthRecordCreate",
    "HealthRecordRead", "HealthRecordUpdate", "HealthStatistics",
    "GrowthChart", "VisionStatus", "HearingStatus", "BloodType"
]