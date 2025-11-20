# 后端完整实现方案

## 📋 目标

构建一个**完整的生产级后端系统**，支持前端76个API，64张数据表，同时保留现有AI核心功能（知识图谱、RAG、ML模型）。

---

## 🏗️ 架构设计

### 整体架构
```
智慧幼教AI评估系统后端
├── 核心AI服务层（已完成）
│   ├── 知识图谱系统 (298实体 + 819关系)
│   ├── RAG检索系统 (BAAI/bge-large-zh-v1.5)
│   ├── ML预测系统 (4个模型)
│   └── 报告生成系统
├── 业务数据层（需重建）
│   ├── 用户认证系统
│   ├── 用户管理系统
│   ├── 幼儿管理系统
│   ├── 班级管理系统
│   ├── 评估系统
│   ├── 报告系统
│   ├── 观察记录系统
│   └── 通知系统
└── 数据存储层（需重建）
    ├── MySQL（主数据库）
    ├── ChromaDB（向量数据库，已有）
    └── Redis（缓存，可选）
```

---

## 📊 数据库设计

**详细设计文档**: 参见 [DATABASE_DESIGN_MYSQL.md](./DATABASE_DESIGN_MYSQL.md)

### 核心表概览

**Phase 1: 核心表（7张）- P0优先级**
1. `users` - 用户基础信息表（教师、家长、管理员）
2. `classes` - 班级信息表
3. `children` - 幼儿基础信息表
4. `assessments` - 评估记录表（五大领域 + AI分析结果）
5. `reports` - 评估报告表（AI生成报告）
6. `observation_records` - 观察记录表
7. `notifications` - 系统通知表

**Phase 2: 扩展表（15张）- P1优先级**
- 用户相关：`user_settings`, `user_sessions`, `user_class_relations`
- 幼儿相关：`child_development_scores`, `child_health_records`, `parent_child_relations`
- 观察记录相关：`record_media`, `record_comments`, `record_likes`
- 报告相关：`report_shares`
- 分析相关：`domain_analysis`, `class_statistics`
- AI相关：`ai_chat_sessions`, `ai_chat_messages`, `ai_insights`

**Phase 3: 高级功能表 - P2优先级**（按需扩展）

---

## 🔧 API实现路线图

### Week 1: 核心功能（15个API）

#### 1.1 认证系统 (5个)
```python
POST   /api/auth/login           ✅ 用户登录
POST   /api/auth/logout          - 用户登出
GET    /api/auth/me              - 获取当前用户
POST   /api/auth/refresh         - 刷新token
POST   /api/user/switch-role     - 切换角色
```

#### 1.2 用户管理 (3个)
```python
GET    /api/user/profile         - 获取用户资料
PUT    /api/user/profile         - 更新用户资料
GET    /api/user/statistics      - 获取用户统计
```

#### 1.3 幼儿管理 (5个)
```python
GET    /api/children             ✅ 获取幼儿列表
POST   /api/children             - 创建幼儿
GET    /api/children/{id}        - 获取幼儿详情
PUT    /api/children/{id}        - 更新幼儿
DELETE /api/children/{id}        - 删除幼儿
```

#### 1.4 班级管理 (2个)
```python
GET    /api/classes              - 获取班级列表
GET    /api/classes/{id}         - 获取班级详情
```

### Week 2: 业务功能（20个API）

#### 2.1 评估系统 (5个)
```python
GET    /api/assessments          - 获取评估列表
POST   /api/assessments          - 创建评估
GET    /api/assessments/{id}     - 获取评估详情
PUT    /api/assessments/{id}     - 更新评估
DELETE /api/assessments/{id}     - 删除评估
```

#### 2.2 报告系统 (5个)
```python
GET    /api/reports              - 获取报告列表
GET    /api/reports/{id}         - 获取报告详情
POST   /api/reports/generate     - 生成报告（集成现有AI）
GET    /api/reports/{id}/download - 下载报告
POST   /api/reports/{id}/share   - 分享报告
```

#### 2.3 观察记录 (6个)
```python
GET    /api/records              - 获取记录列表
POST   /api/records              - 创建记录
GET    /api/records/{id}         - 获取记录详情
DELETE /api/records/{id}         - 删除记录
POST   /api/records/{id}/like    - 点赞记录
POST   /api/records/{id}/comment - 评论记录
```

#### 2.4 通知系统 (4个)
```python
GET    /api/notifications        - 获取通知列表
PUT    /api/notifications/{id}/read - 标记已读
DELETE /api/notifications/{id}   - 删除通知
POST   /api/notifications/read-all - 全部已读
```

### Week 3: 数据分析（10个API）

#### 3.1 统计分析 (6个)
```python
GET    /api/analysis/class-stats - 班级统计
GET    /api/analysis/child-stats - 幼儿统计
GET    /api/analysis/trends      - 发展趋势
GET    /api/analysis/distribution - 能力分布
GET    /api/analysis/comparison  - 领域对比
GET    /api/analysis/insights    - AI洞察
```

#### 3.2 ML模型（已有，需对接）
```python
POST   /api/ml/predict/{id}      ✅ 发展预测
POST   /api/ml/detect-anomaly/{id} ✅ 异常检测
POST   /api/ml/cluster/{id}      ✅ 模式识别
POST   /api/ml/recommend/{id}    ✅ 个性化推荐
```

### Week 4+: 高级功能（剩余API）
- AI聊天功能
- 知识图谱接口
- 批量操作
- 高级搜索

---

## 📝 详细实施步骤

### Step 1: 环境准备（2小时）

#### 1.1 安装依赖
```bash
cd /workspace/backend

# 数据库相关（MySQL）
pip install sqlmodel pymysql alembic cryptography

# 认证相关
pip install python-jose[cryptography] passlib[bcrypt] python-multipart

# 文件处理
pip install python-multipart aiofiles pillow

# 已有的保留
# fastapi uvicorn pydantic langchain chromadb sentence-transformers
```

#### 1.2 数据库配置
```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # MySQL数据库
    DATABASE_URL: str = "mysql+pymysql://user:pass@localhost:3306/kindergarten_ai?charset=utf8mb4"
    # 或开发用 SQLite
    # DATABASE_URL: str = "sqlite:///./kindergarten.db"

    # JWT认证
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # 文件存储
    UPLOAD_DIR: str = "./uploads"
    REPORT_DIR: str = "./reports"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB

    # AI配置（已有）
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"
    CHROMA_DB_PATH: str = "./data/chroma_db"

    class Config:
        env_file = ".env"

settings = Settings()
```

### Step 2: 创建数据库模型（4小时）

```bash
# 复用已有的模型设计
cp -r /workspace/backend/_old_backend_backup/models /workspace/backend/app/models

# 调整导入和依赖
```

**核心文件结构**：
```
backend/app/models/
├── __init__.py           # 导出所有模型
├── user.py              # 用户模型（已有）
├── child.py             # 幼儿模型（已有）
├── class_model.py       # 班级模型（已有）
├── assessment.py        # 评估模型（需新建）
├── report.py            # 报告模型（已有）
├── record.py            # 观察记录（需新建）
└── notification.py      # 通知模型（需新建）
```

### Step 3: 创建数据库迁移（2小时）

```bash
# 初始化Alembic
cd /workspace/backend
alembic init alembic

# 配置alembic.ini
# 编辑 alembic/env.py 导入模型

# 创建首次迁移
alembic revision --autogenerate -m "Initial tables"

# 执行迁移
alembic upgrade head
```

### Step 4: 实现认证系统（4小时）

```python
# backend/app/core/security.py
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

# backend/app/core/deps.py
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlmodel import Session, select
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = session.get(User, user_id)
    if user is None:
        raise credentials_exception
    return user
```

### Step 5: 实现核心API（每个2-4小时）

#### 示例：幼儿管理API
```python
# backend/app/api/children.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from app.models import Child, ChildCreate, ChildUpdate, ChildRead, User
from app.db.database import get_session
from app.core.deps import get_current_user
from datetime import date

router = APIRouter()

@router.get("/", response_model=List[ChildRead])
async def get_children(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=100),
    class_id: Optional[int] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取幼儿列表"""
    statement = select(Child).where(Child.is_active == True)

    # 根据角色过滤
    if current_user.role == "parent":
        # 家长只能看自己的孩子
        statement = statement.join(ParentChildRelation).where(
            ParentChildRelation.parent_id == current_user.id
        )
    elif current_user.role == "teacher" and class_id:
        statement = statement.where(Child.class_id == class_id)

    # 搜索
    if search:
        statement = statement.where(Child.name.contains(search))

    # 分页
    statement = statement.offset(skip).limit(limit)

    children = session.exec(statement).all()

    # 计算月龄
    for child in children:
        child.age_months = child.calculated_age_months

    return children

@router.post("/", response_model=ChildRead, status_code=201)
async def create_child(
    child_data: ChildCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """创建幼儿"""
    # 权限检查
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(403, "无权限创建幼儿")

    # 创建幼儿
    child = Child(**child_data.dict())
    child.age_months = child.calculated_age_months

    session.add(child)
    session.commit()
    session.refresh(child)

    return child

@router.get("/{child_id}", response_model=ChildRead)
async def get_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取幼儿详情"""
    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(404, "幼儿不存在")

    # 权限检查
    if current_user.role == "parent":
        # 检查是否为该幼儿的家长
        statement = select(ParentChildRelation).where(
            ParentChildRelation.child_id == child_id,
            ParentChildRelation.parent_id == current_user.id
        )
        relation = session.exec(statement).first()
        if not relation:
            raise HTTPException(403, "无权限查看该幼儿")

    child.age_months = child.calculated_age_months
    return child

@router.put("/{child_id}", response_model=ChildRead)
async def update_child(
    child_id: int,
    child_data: ChildUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """更新幼儿信息"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(403, "无权限更新幼儿信息")

    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(404, "幼儿不存在")

    # 更新字段
    for key, value in child_data.dict(exclude_unset=True).items():
        setattr(child, key, value)

    child.age_months = child.calculated_age_months
    session.add(child)
    session.commit()
    session.refresh(child)

    return child

@router.delete("/{child_id}")
async def delete_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """删除幼儿（软删除）"""
    if current_user.role not in ["admin"]:
        raise HTTPException(403, "无权限删除幼儿")

    child = session.get(Child, child_id)
    if not child:
        raise HTTPException(404, "幼儿不存在")

    child.is_active = False
    session.add(child)
    session.commit()

    return {"message": "删除成功"}
```

### Step 6: 集成现有AI功能（2小时）

```python
# 在报告生成API中集成现有的EnhancedReportService
# 在评估API中集成现有的ML模型
# 保持现有knowledge_graph和RAG系统不变
```

### Step 7: 注册路由（1小时）

```python
# backend/app/main.py
from fastapi import FastAPI
from app.api import (
    auth, users, children, classes,
    assessments, reports, records,
    notifications, analysis, search
)

app = FastAPI(title="智慧幼教AI评估系统")

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(children.router, prefix="/api/children", tags=["幼儿"])
app.include_router(classes.router, prefix="/api/classes", tags=["班级"])
app.include_router(assessments.router, prefix="/api/assessments", tags=["评估"])
app.include_router(reports.router, prefix="/api/reports", tags=["报告"])
app.include_router(records.router, prefix="/api/records", tags=["记录"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["通知"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["分析"])
app.include_router(search.router, prefix="/api/search", tags=["搜索"])
```

---

## 🧪 测试策略

### 1. 单元测试
```python
# backend/tests/test_children.py
def test_create_child():
    # 测试创建幼儿
    pass

def test_get_children_by_teacher():
    # 测试教师获取幼儿列表
    pass

def test_get_children_by_parent():
    # 测试家长只能看自己的孩子
    pass
```

### 2. API测试
使用 FastAPI 自动生成的 `/docs` 进行手动测试

### 3. 集成测试
- 测试完整的用户流程
- 测试AI功能集成

---

## 📅 时间规划

| 阶段 | 任务 | 时间 | 输出 |
|------|------|------|------|
| Week 1 | 环境+数据库+认证+核心API | 40h | 15个核心API可用 |
| Week 2 | 业务功能API | 40h | 评估、报告、记录系统 |
| Week 3 | 数据分析+AI集成 | 40h | 完整分析功能 |
| Week 4 | 高级功能+优化 | 40h | 完善所有功能 |

**总计**：160小时（4周全职工作）

---

## ✅ 验收标准

### 最小可用产品 (MVP) - Week 1结束
- [x] 用户可以登录
- [x] 教师可以管理幼儿
- [x] 教师可以创建评估
- [x] 系统可以调用ML模型分析
- [x] 基本的前后端联调成功

### 完整产品 - Week 4结束
- [x] 所有核心API实现
- [x] 前端能正常使用所有功能
- [x] AI功能完整集成
- [x] 系统稳定性测试通过

---

## 🚀 快速启动指南

### 方案A：使用SQLite（开发环境）
```bash
# 1. 安装依赖
cd /workspace/backend
pip install sqlmodel alembic python-jose passlib[bcrypt]

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env：DATABASE_URL=sqlite:///./kindergarten.db

# 3. 创建数据库
python -c "from app.db.database import create_db_and_tables; create_db_and_tables()"

# 4. 运行
python -m uvicorn app.main:app --reload
```

### 方案B：使用PostgreSQL（生产环境）
```bash
# 1. 安装PostgreSQL
sudo apt install postgresql postgresql-contrib

# 2. 创建数据库
sudo -u postgres createdb kindergarten_ai

# 3. 配置环境变量
DATABASE_URL=postgresql://user:pass@localhost/kindergarten_ai

# 4. 运行迁移
alembic upgrade head

# 5. 启动服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 📚 参考资源

- FastAPI文档: https://fastapi.tiangolo.com
- SQLModel文档: https://sqlmodel.tiangolo.com
- Alembic文档: https://alembic.sqlalchemy.org
- 现有AI代码: `/workspace/backend/app/core/`, `/workspace/backend/app/rag/`, `/workspace/backend/app/ml/`

---

**制定时间**: 2025-11-10
**预计完成时间**: 4周后
**风险评估**: 中等（主要风险在前后端联调）
