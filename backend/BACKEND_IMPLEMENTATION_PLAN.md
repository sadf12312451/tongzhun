# 后端API实现计划

## 一、现状分析

### 1.1 已注册的路由（8个）
- ✅ auth_router - 用户认证
- ✅ dashboard_router - 仪表盘
- ✅ upload_router - 数据上传
- ✅ analysis_router - AI分析
- ✅ search_router - 政策搜索
- ✅ report_router - 报告生成
- ✅ children_router - 幼儿管理
- ✅ assessment_router - 评估管理

### 1.2 前端需求统计（76个API）
- 认证相关：5个
- 用户管理：8个
- 幼儿管理：11个
- 班级管理：1个
- 评估报告：8个
- 观察记录：9个
- 数据分析：8个
- 知识图谱：8个
- AI功能：11个
- 通用功能：5个

### 1.3 数据库更新
- 已创建65张表（AI表优化后）
- 数据库已从SQLite迁移到MySQL
- 所有表结构都已按新需求创建

## 二、需要实现的API模块

### 2.1 缺失的路由模块
需要新增以下路由模块：
- ❌ classes_router - 班级管理
- ❌ records_router - 观察记录
- ❌ knowledge_router - 知识图谱
- ❌ ai_chat_router - AI聊天
- ❌ notifications_router - 通知管理

### 2.2 需要更新的现有路由

#### auth_router 需要新增：
- POST /api/auth/forgot-password - 忘记密码
- POST /api/auth/refresh - 刷新令牌

#### children_router 需要新增：
- GET /api/children/search - 搜索幼儿
- GET /api/children/statistics - 获取幼儿统计
- POST /api/children/import - 批量导入
- GET /api/children/export - 导出数据
- POST /api/children/{id}/quick-assess - 快速评估
- POST /api/children/{id}/generate-report - 生成报告

#### report_router 需要新增：
- POST /api/reports/ai-generate - AI生成报告
- POST /api/reports/{id}/share - 分享报告
- PUT /api/reports/{id}/status - 更新报告状态
- POST /api/reports/batch-export - 批量导出

#### analysis_router 需要新增：
- GET /api/analysis/trends - 发展趋势
- GET /api/analysis/ability-distribution - 能力分布
- GET /api/analysis/domain-comparison - 领域对比
- GET /api/analysis/class-ranking - 班级排名

### 2.3 需要创建的新API文件

```
backend/app/api/
├── classes.py          # 班级管理API
├── records.py          # 观察记录API
├── knowledge.py        # 知识图谱API
├── ai_chat.py          # AI聊天API
├── notifications.py    # 通知管理API
└── user.py            # 用户管理API（从auth分离）
```

## 三、数据模型更新需求

### 3.1 需要创建的新模型文件

```
backend/app/models/
├── user.py             # 用户相关模型
├── class_model.py      # 班级相关模型
├── record.py           # 观察记录模型
├── ai_chat.py          # AI聊天模型
├── notification.py     # 通知模型
└── knowledge.py        # 知识图谱模型
```

### 3.2 需要更新的现有模型
- child.py - 添加健康记录、考勤、发展得分等关联
- assessment.py - 添加领域得分、评估项目明细
- report.py - 添加报告领域、报告项目、分享功能

## 四、实施计划

### Phase 1：基础API完善（优先级：高）
1. **认证功能完善**
   - 实现忘记密码功能
   - 实现令牌刷新机制
   - 添加角色切换功能

2. **用户管理模块**
   - 创建 user.py API文件
   - 实现用户资料管理
   - 实现用户设置管理
   - 实现用户统计功能

### Phase 2：核心业务API（优先级：高）
1. **班级管理**
   - 创建 classes.py API文件
   - 实现班级CRUD操作
   - 实现班级统计功能

2. **观察记录**
   - 创建 records.py API文件
   - 实现记录CRUD操作
   - 实现点赞、评论、分享功能
   - 实现媒体文件关联

3. **幼儿管理增强**
   - 添加搜索功能
   - 添加批量导入/导出
   - 添加快速评估功能

### Phase 3：AI和高级功能（优先级：中）
1. **AI聊天**
   - 创建 ai_chat.py API文件
   - 实现会话管理
   - 实现聊天历史
   - 实现语音转文字

2. **知识图谱**
   - 创建 knowledge.py API文件
   - 实现图谱查询
   - 实现实体详情
   - 实现层级数据

### Phase 4：辅助功能（优先级：低）
1. **通知系统**
   - 创建 notifications.py API文件
   - 实现通知推送
   - 实现通知管理

2. **数据分析增强**
   - 添加趋势分析
   - 添加能力分布
   - 添加班级排名

## 五、代码实现示例

### 5.1 用户管理API示例

```python
# backend/app/api/user.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User, UserSettings, UserStatistics
from app.core.auth import get_current_user
from typing import List

router = APIRouter(prefix="/api/user", tags=["用户管理"])

@router.get("/profile")
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户资料"""
    # 查询用户详细信息
    pass

@router.put("/profile")
async def update_profile(
    profile_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户资料"""
    # 更新用户信息
    pass

@router.get("/settings")
async def get_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户设置"""
    # 查询用户设置
    pass

@router.put("/settings")
async def update_settings(
    settings: UserSettings,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户设置"""
    # 更新设置
    pass

@router.get("/statistics")
async def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户统计"""
    # 获取用户统计数据
    pass

@router.post("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    # 验证旧密码并更新新密码
    pass

@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传头像"""
    # 处理头像上传
    pass

@router.post("/switch-role")
async def switch_role(
    role: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """切换角色"""
    # 切换用户角色
    pass
```

### 5.2 观察记录API示例

```python
# backend/app/api/records.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.record import ObservationRecord, RecordComment
from app.core.auth import get_current_user
from typing import List, Optional

router = APIRouter(prefix="/api/records", tags=["观察记录"])

@router.get("/")
async def get_records(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    child_id: Optional[int] = None,
    record_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取记录列表"""
    # 查询记录列表
    pass

@router.post("/create")
async def create_record(
    record_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建记录"""
    # 创建新记录
    pass

@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除记录"""
    # 删除记录
    pass

@router.post("/{record_id}/like")
async def like_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """点赞记录"""
    # 添加点赞
    pass

@router.delete("/{record_id}/like")
async def unlike_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """取消点赞"""
    # 取消点赞
    pass

@router.post("/{record_id}/comment")
async def add_comment(
    record_id: int,
    content: str,
    parent_comment_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发表评论"""
    # 添加评论
    pass

@router.get("/{record_id}/comments")
async def get_comments(
    record_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取评论列表"""
    # 查询评论
    pass

@router.post("/{record_id}/share")
async def share_record(
    record_id: int,
    share_type: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """分享记录"""
    # 创建分享链接
    pass

@router.get("/statistics")
async def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取记录统计"""
    # 获取统计数据
    pass

@router.get("/templates")
async def get_templates(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取记录模板"""
    # 查询模板列表
    pass
```

## 六、数据库适配

由于已从SQLite迁移到MySQL，需要注意：
1. **连接池配置** - 已在config.py中配置MySQL连接池
2. **事务管理** - 已在database.py中添加事务装饰器
3. **SQL语法差异** - 使用SQLAlchemy ORM避免直接SQL
4. **数据类型映射** - JSON字段需要特殊处理

## 七、测试计划

### 7.1 单元测试
- 每个API端点都需要对应的测试用例
- 使用pytest进行测试
- 覆盖正常流程和异常流程

### 7.2 集成测试
- 测试API之间的协作
- 测试数据库事务
- 测试权限控制

### 7.3 性能测试
- 测试并发请求处理
- 测试大数据量查询
- 测试文件上传下载

## 八、实施进度

| 阶段 | 内容 | 预计时间 | 优先级 | 状态 |
|------|------|----------|--------|------|
| Phase 1 | 基础API完善 | 2天 | 高 | 待开始 |
| Phase 2 | 核心业务API | 3天 | 高 | 待开始 |
| Phase 3 | AI和高级功能 | 3天 | 中 | 待开始 |
| Phase 4 | 辅助功能 | 2天 | 低 | 待开始 |
| 测试 | 全面测试 | 2天 | 高 | 待开始 |

## 九、注意事项

1. **权限控制** - 所有API都需要根据用户角色进行权限验证
2. **数据验证** - 使用Pydantic进行输入数据验证
3. **错误处理** - 统一的错误响应格式
4. **日志记录** - 记录所有关键操作
5. **性能优化** - 使用缓存、分页、延迟加载等技术

## 十、下一步行动

1. 创建缺失的API模块文件
2. 实现用户管理API（最基础）
3. 实现班级和记录管理API
4. 集成AI功能
5. 完善测试用例