# 现有API和模型更新指南

## 一、紧急需要更新的问题

### 1.1 数据库连接问题
**问题**: 所有API仍在使用 SQLite，需要切换到 MySQL
- auth.py 使用 `sqlite3.connect('kindergarten.db')`
- 需要改为使用 SQLAlchemy 和 MySQL 连接

### 1.2 表结构不匹配
**问题**: 现有模型与新数据表结构严重不符
- Child 模型缺少大量字段
- 没有 User、Class 等关键模型
- 关联关系未定义

## 二、文件具体更新方案

### 2.1 app/models/child.py 更新

#### 当前结构（简化版）:
```python
class ChildBase(SQLModel):
    name: str
    gender: str
    age_month: int
    height: float
    weight: float
    class_name: str
    parent_phone: str
```

#### 需要更新为（完整版）:
```python
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date
from enum import Enum

class Gender(str, Enum):
    male = "male"
    female = "female"

class DevelopmentStatus(str, Enum):
    excellent = "excellent"
    normal = "normal"
    attention = "attention"

class ChildBase(SQLModel):
    """幼儿基础模型 - 匹配新数据库结构"""
    name: str = Field(max_length=50, index=True)
    gender: Gender
    birth_date: date
    age_months: Optional[int] = None  # 应用层计算
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    class_id: Optional[int] = Field(default=None, foreign_key="classes.id")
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
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    class_info: Optional["Class"] = Relationship(back_populates="children")
    development_scores: List["ChildDevelopmentScore"] = Relationship(back_populates="child")
    development_trends: List["ChildDevelopmentTrend"] = Relationship(back_populates="child")
    health_records: List["ChildHealthRecord"] = Relationship(back_populates="child")
    emergency_contacts: List["ChildEmergencyContact"] = Relationship(back_populates="child")
    attendance_records: List["ChildAttendance"] = Relationship(back_populates="child")
    parent_relations: List["ParentChildRelation"] = Relationship(back_populates="child")
    assessments: List["Assessment"] = Relationship(back_populates="child")
    reports: List["Report"] = Relationship(back_populates="child")
    observation_records: List["ObservationRecord"] = Relationship(back_populates="child")

    @property
    def calculated_age_months(self) -> int:
        """计算月龄"""
        if self.birth_date:
            today = date.today()
            months = (today.year - self.birth_date.year) * 12
            months += today.month - self.birth_date.month
            return max(0, months)
        return 0
```

### 2.2 新建 app/models/user.py

```python
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from enum import Enum

if TYPE_CHECKING:
    from .child import Child
    from .class_model import Class

class UserRole(str, Enum):
    teacher = "teacher"
    parent = "parent"
    admin = "admin"

class UserBase(SQLModel):
    """用户基础模型"""
    username: str = Field(max_length=50, unique=True, index=True)
    full_name: str = Field(max_length=100)
    role: UserRole = Field(default=UserRole.parent)
    email: Optional[str] = Field(max_length=100, unique=True, default=None)
    phone: Optional[str] = Field(max_length=20, unique=True, default=None)
    avatar: Optional[str] = Field(max_length=255, default=None)
    is_active: bool = Field(default=True)
    last_login: Optional[datetime] = None

class User(UserBase, table=True):
    """用户数据库模型"""
    __tablename__ = "users"

    id: str = Field(primary_key=True, max_length=50)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )

    # 关系
    settings: Optional["UserSettings"] = Relationship(back_populates="user")
    roles: List["UserRole"] = Relationship(back_populates="user")
    sessions: List["UserSession"] = Relationship(back_populates="user")
    statistics: List["UserStatistics"] = Relationship(back_populates="user")
    class_relations: List["UserClassRelation"] = Relationship(back_populates="user")
    dashboard_settings: Optional["UserDashboardSettings"] = Relationship(back_populates="user")

    # 作为教师
    teaching_classes: List["Class"] = Relationship(back_populates="teacher")

    # 作为家长
    children_relations: List["ParentChildRelation"] = Relationship(back_populates="parent")

class UserSettings(SQLModel, table=True):
    """用户设置"""
    __tablename__ = "user_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", unique=True)
    notification_enabled: bool = Field(default=True)
    notification_email: bool = Field(default=True)
    notification_sms: bool = Field(default=False)
    notification_push: bool = Field(default=True)
    theme: str = Field(default="light", max_length=20)
    language: str = Field(default="zh-CN", max_length=20)
    font_size: str = Field(default="medium", max_length=20)
    auto_save: bool = Field(default=True)
    privacy_settings: Optional[dict] = Field(default=None, sa_column=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    user: User = Relationship(back_populates="settings")
```

### 2.3 新建 app/models/class_model.py

```python
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from enum import Enum

if TYPE_CHECKING:
    from .child import Child
    from .user import User

class Grade(str, Enum):
    small = "小班"
    medium = "中班"
    large = "大班"
    mixed = "混龄班"

class Semester(str, Enum):
    spring = "spring"
    autumn = "autumn"

class ClassBase(SQLModel):
    """班级基础模型"""
    name: str = Field(max_length=50)
    grade: Grade
    teacher_id: Optional[str] = Field(foreign_key="users.id", default=None)
    assistant_teacher_ids: Optional[List[str]] = Field(default=None, sa_column=JSON)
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
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # 关系
    teacher: Optional["User"] = Relationship(back_populates="teaching_classes")
    children: List["Child"] = Relationship(back_populates="class_info")
    statistics: List["ClassStatistics"] = Relationship(back_populates="class_info")
    user_relations: List["UserClassRelation"] = Relationship(back_populates="class_info")
```

### 2.4 更新 app/api/auth.py

主要更改：
1. 从 SQLite 切换到 MySQL（使用 SQLAlchemy）
2. 使用新的 User 模型
3. 添加缺失的端点

```python
"""
认证相关 API 路由 - 更新版
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import bcrypt

from app.db.database import get_session
from app.models.user import User, UserRole
from app.core.auth import verify_password, create_tokens, decode_token
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["认证"])

# 请求和响应模型保持不变...

@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_session)
):
    """
    用户登录 - 使用新的数据库结构
    """
    # 查询用户 - 使用 SQLAlchemy
    user = db.query(User).filter(User.username == request.username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 验证密码 - 使用 bcrypt
    if not bcrypt.checkpw(request.password.encode(), user.password_hash.encode()):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 检查用户状态
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )

    # 检查角色
    if request.role and user.role != request.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"该账号不是{request.role}角色"
        )

    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    db.add(user)
    db.commit()

    # 获取额外信息
    class_info = None
    children_info = None

    if user.role == UserRole.teacher:
        # 查询教师的班级信息
        result = db.execute(text("""
            SELECT c.id, c.name, c.grade, ucr.role_in_class
            FROM user_class_relations ucr
            JOIN classes c ON ucr.class_id = c.id
            WHERE ucr.user_id = :user_id AND ucr.is_active = true
        """), {"user_id": user.id}).fetchone()

        if result:
            class_info = {
                "id": result[0],
                "name": result[1],
                "grade": result[2],
                "role": result[3]
            }

    elif user.role == UserRole.parent:
        # 查询家长的孩子信息
        results = db.execute(text("""
            SELECT c.id, c.name, c.gender, c.age_months, cl.name as class_name
            FROM parent_child_relations pcr
            JOIN children c ON pcr.child_id = c.id
            LEFT JOIN classes cl ON c.class_id = cl.id
            WHERE pcr.parent_id = :user_id
        """), {"user_id": user.id}).fetchall()

        children_info = [
            {
                "id": r[0],
                "name": r[1],
                "gender": r[2],
                "age_months": r[3],
                "age_text": f"{r[3]//12}岁{r[3]%12}个月" if r[3] else None,
                "class_name": r[4]
            }
            for r in results
        ]

    # 创建 tokens
    tokens = create_tokens(user.id, user.role)

    # 构建响应
    response_data = {
        "token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "phone": user.phone,
            "email": user.email,
            "avatar_url": user.avatar
        }
    }

    if class_info:
        response_data["user"]["class_info"] = class_info
    if children_info:
        response_data["user"]["children_info"] = children_info

    return LoginResponse(data=response_data)

@router.post("/forgot-password")
async def forgot_password(
    email: str,
    db: Session = Depends(get_session)
):
    """
    忘记密码 - 新增功能
    """
    user = db.query(User).filter(User.email == email).first()

    if not user:
        # 为了安全，不透露邮箱是否存在
        return {
            "code": 200,
            "message": "如果邮箱存在，重置链接已发送到您的邮箱"
        }

    # TODO: 实现发送重置密码邮件的逻辑
    # 1. 生成重置令牌
    # 2. 存储到 user_tokens 表
    # 3. 发送邮件

    return {
        "code": 200,
        "message": "如果邮箱存在，重置链接已发送到您的邮箱"
    }

@router.get("/me")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    获取当前用户信息 - 更新为 /api/auth/me
    """
    user = db.query(User).filter(User.id == current_user["id"]).first()

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取用户统计
    stats = db.execute(text("""
        SELECT work_days, assessments_count, reports_count, records_count
        FROM user_statistics
        WHERE user_id = :user_id AND stat_date = CURDATE()
    """), {"user_id": user.id}).fetchone()

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "email": user.email,
            "phone": user.phone,
            "avatar": user.avatar,
            "last_login": user.last_login,
            "statistics": {
                "work_days": stats[0] if stats else 0,
                "assessments_count": stats[1] if stats else 0,
                "reports_count": stats[2] if stats else 0,
                "records_count": stats[3] if stats else 0
            } if stats else None
        }
    }
```

### 2.5 更新 app/api/children.py

主要更改：
1. 使用新的 Child 模型
2. 添加缺失的端点
3. 支持新的字段和关联

```python
"""
幼儿管理 API 路由 - 更新版
"""

from fastapi import APIRouter, HTTPException, Depends, Query, File, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, List
from datetime import datetime, date
import pandas as pd
import io

from app.db.database import get_session
from app.models.child import Child, ChildCreate, ChildUpdate, ChildRead
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/search")
async def search_children(
    keyword: str,
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """搜索幼儿 - 新增功能"""
    children = db.query(Child).filter(
        (Child.name.contains(keyword)) |
        (Child.id_card.contains(keyword))
    ).all()

    return {
        "code": 200,
        "data": [
            {
                "id": child.id,
                "name": child.name,
                "gender": child.gender,
                "age_months": child.calculated_age_months,
                "class_id": child.class_id,
                "avatar": child.avatar
            }
            for child in children
        ]
    }

@router.get("/statistics")
async def get_children_statistics(
    class_id: Optional[int] = None,
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """获取幼儿统计 - 新增功能"""
    # 基础统计
    query = db.query(Child).filter(Child.is_active == True)
    if class_id:
        query = query.filter(Child.class_id == class_id)

    total = query.count()
    male_count = query.filter(Child.gender == "male").count()
    female_count = query.filter(Child.gender == "female").count()

    # 年龄分布
    age_distribution = db.execute(text("""
        SELECT
            CASE
                WHEN age_months < 36 THEN '3岁以下'
                WHEN age_months < 48 THEN '3-4岁'
                WHEN age_months < 60 THEN '4-5岁'
                ELSE '5岁以上'
            END as age_group,
            COUNT(*) as count
        FROM children
        WHERE is_active = true
        GROUP BY age_group
    """)).fetchall()

    # 发展状态分布
    status_distribution = db.execute(text("""
        SELECT development_status, COUNT(*) as count
        FROM children
        WHERE is_active = true
        GROUP BY development_status
    """)).fetchall()

    return {
        "code": 200,
        "data": {
            "total": total,
            "gender": {
                "male": male_count,
                "female": female_count
            },
            "age_distribution": [
                {"group": r[0], "count": r[1]} for r in age_distribution
            ],
            "status_distribution": [
                {"status": r[0], "count": r[1]} for r in status_distribution
            ]
        }
    }

@router.post("/import")
async def import_children(
    file: UploadFile = File(...),
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """批量导入 - 新增功能"""
    # 检查权限
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")

    # 读取Excel文件
    contents = await file.read()
    df = pd.read_excel(io.BytesIO(contents))

    success_count = 0
    failed_count = 0
    errors = []

    for index, row in df.iterrows():
        try:
            child = Child(
                name=row.get("姓名"),
                gender="male" if row.get("性别") == "男" else "female",
                birth_date=pd.to_datetime(row.get("出生日期")).date(),
                class_id=row.get("班级ID"),
                id_card=row.get("身份证号"),
                address=row.get("地址")
            )
            db.add(child)
            success_count += 1
        except Exception as e:
            failed_count += 1
            errors.append(f"第{index+2}行: {str(e)}")

    db.commit()

    return {
        "code": 200,
        "message": f"导入完成：成功{success_count}条，失败{failed_count}条",
        "data": {
            "success": success_count,
            "failed": failed_count,
            "errors": errors[:10]  # 最多返回10条错误
        }
    }

@router.get("/export")
async def export_children(
    class_id: Optional[int] = None,
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """导出数据 - 新增功能"""
    query = db.query(Child).filter(Child.is_active == True)
    if class_id:
        query = query.filter(Child.class_id == class_id)

    children = query.all()

    data = []
    for child in children:
        data.append({
            "ID": child.id,
            "姓名": child.name,
            "性别": "男" if child.gender == "male" else "女",
            "出生日期": child.birth_date,
            "月龄": child.calculated_age_months,
            "班级ID": child.class_id,
            "健康状态": child.health_status,
            "发展状态": child.development_status,
            "入园日期": child.enrollment_date,
            "身份证号": child.id_card,
            "地址": child.address
        })

    # 转换为CSV或Excel
    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)

    from fastapi.responses import StreamingResponse

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=children.xlsx"}
    )

@router.post("/{child_id}/quick-assess")
async def quick_assess(
    child_id: int,
    assessment_data: dict,
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """快速评估 - 新增功能"""
    child = db.query(Child).filter(Child.id == child_id).first()
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 创建快速评估记录
    from app.models.assessment import Assessment

    assessment = Assessment(
        child_id=child_id,
        assessor_id=current_user["id"],
        assessment_type="quick",
        assessment_date=date.today(),
        age_months=child.calculated_age_months,
        status="completed",
        overall_score=assessment_data.get("overall_score"),
        notes=assessment_data.get("notes")
    )

    db.add(assessment)
    db.commit()

    return {
        "code": 200,
        "message": "快速评估完成",
        "data": {
            "assessment_id": assessment.id,
            "child_id": child_id,
            "overall_score": assessment.overall_score
        }
    }

@router.post("/{child_id}/generate-report")
async def generate_report(
    child_id: int,
    report_type: str = "monthly",
    db: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """生成报告 - 新增功能"""
    child = db.query(Child).filter(Child.id == child_id).first()
    if not child:
        raise HTTPException(status_code=404, detail="幼儿不存在")

    # 创建报告生成任务
    from app.models.report import ReportGenerationTask

    task = ReportGenerationTask(
        task_id=f"TASK_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        child_id=child_id,
        requested_by=current_user["id"],
        task_type=report_type,
        status="pending"
    )

    db.add(task)
    db.commit()

    # TODO: 触发异步报告生成任务

    return {
        "code": 200,
        "message": "报告生成任务已创建",
        "data": {
            "task_id": task.task_id,
            "status": task.status
        }
    }
```

## 三、数据模型依赖关系

```
User
├── UserSettings (1:1)
├── UserRoles (1:N)
├── UserSessions (1:N)
├── UserStatistics (1:N)
├── UserClassRelations (1:N)
├── UserDashboardSettings (1:1)
└── ParentChildRelations (1:N)

Child
├── ChildDevelopmentScores (1:N)
├── ChildDevelopmentTrends (1:N)
├── ChildHealthRecords (1:N)
├── ChildEmergencyContacts (1:N)
├── ChildAttendance (1:N)
├── ParentChildRelations (1:N)
├── Assessments (1:N)
├── Reports (1:N)
└── ObservationRecords (1:N)

Class
├── Children (1:N)
├── ClassStatistics (1:N)
└── UserClassRelations (1:N)

Assessment
├── AssessmentDomains (1:N)
├── AssessmentItems (1:N)
└── Reports (1:N)

Report
├── ReportDomains (1:N)
├── ReportItems (1:N)
├── ReportShares (1:N)
└── ReportStatistics (1:1)

ObservationRecord
├── RecordMedia (1:N)
├── RecordInteractions (1:N)
├── RecordComments (1:N)
├── RecordShares (1:N)
└── RecordTagRelations (1:N)
```

## 四、实施优先级

### 第一阶段（立即执行）
1. ✅ 更新数据库连接配置（已完成）
2. ⏳ 创建所有缺失的模型文件
3. ⏳ 更新 auth.py 使用新数据库
4. ⏳ 更新 children.py 使用新模型

### 第二阶段（核心功能）
1. 创建 user.py API
2. 创建 classes.py API
3. 创建 records.py API
4. 更新 report.py

### 第三阶段（高级功能）
1. 创建 ai_chat.py API
2. 创建 knowledge.py API
3. 创建 notifications.py API

## 五、测试检查清单

- [ ] 所有API使用MySQL连接
- [ ] 所有模型字段与数据库表匹配
- [ ] 所有外键关系正确建立
- [ ] JWT认证正常工作
- [ ] 角色权限检查生效
- [ ] 文件上传功能正常
- [ ] 数据导入导出功能正常
- [ ] 分页查询功能正常
- [ ] 错误处理统一格式
- [ ] 日志记录完整