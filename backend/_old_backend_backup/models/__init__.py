"""
数据模型包
"""

# 导入子模型
from app.models.child import (
    Child, ChildCreate, ChildUpdate, ChildRead,
    ChildDevelopmentScore, ChildDevelopmentTrend,
    ChildHealthRecord, ChildEmergencyContact,
    ChildAttendance, ParentChildRelation,
    Gender, DevelopmentStatus, AttendanceStatus, ParentRelationship
)

try:
    from app.models.user import (
        User, UserCreate, UserUpdate, UserRead,
        UserLogin, UserChangePassword,
        UserSettings, UserStatistics, UserClassRelation,
        UserDashboardSettings, UserRoleRelation, UserSession,
        UserRole
    )
except ImportError:
    User = UserCreate = UserUpdate = UserRead = None
    UserLogin = UserChangePassword = None
    UserSettings = UserStatistics = UserClassRelation = None
    UserDashboardSettings = UserRoleRelation = UserSession = None
    UserRole = None

try:
    from app.models.class_model import (
        Class, ClassCreate, ClassUpdate, ClassRead,
        ClassStatistics,
        Grade, Semester, PeriodType
    )
except ImportError:
    Class = ClassCreate = ClassUpdate = ClassRead = None
    ClassStatistics = None
    Grade = Semester = PeriodType = None

from app.models.assessment import (
    Assessment,
    AssessmentCreate,
    AssessmentRead
)

from app.models.report import (
    Report,
    ReportCreate,
    ReportRead
)

# 导出所有模型
__all__ = [
    # Child models
    "Child", "ChildCreate", "ChildUpdate", "ChildRead",
    "ChildDevelopmentScore", "ChildDevelopmentTrend",
    "ChildHealthRecord", "ChildEmergencyContact",
    "ChildAttendance", "ParentChildRelation",
    "Gender", "DevelopmentStatus", "AttendanceStatus", "ParentRelationship",

    # User models
    "User", "UserCreate", "UserUpdate", "UserRead",
    "UserLogin", "UserChangePassword",
    "UserSettings", "UserStatistics", "UserClassRelation",
    "UserDashboardSettings", "UserRoleRelation", "UserSession",
    "UserRole",

    # Class models
    "Class", "ClassCreate", "ClassUpdate", "ClassRead",
    "ClassStatistics",
    "Grade", "Semester", "PeriodType",

    # Assessment models
    "Assessment", "AssessmentCreate", "AssessmentRead",

    # Report models
    "Report", "ReportCreate", "ReportRead"
]