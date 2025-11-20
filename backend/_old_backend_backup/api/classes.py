"""
班级管理 API 路由
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import get_session
from app.models.class_model import (
    Class, ClassCreate, ClassUpdate, ClassRead,
    ClassStatistics, Grade, Semester
)
from app.models.child import Child
from app.api.deps import get_current_user
from typing import List, Optional
from datetime import datetime, date

router = APIRouter(prefix="/api/classes", tags=["班级管理"])

@router.get("/", response_model=List[ClassRead])
async def get_classes(
    grade: Optional[Grade] = None,
    is_active: bool = True,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取班级列表"""
    query = db.query(Class)

    # 应用过滤条件
    if is_active is not None:
        query = query.filter(Class.is_active == is_active)
    if grade:
        query = query.filter(Class.grade == grade)

    # 根据用户角色过滤
    if current_user["role"] == "teacher":
        # 教师只能看到自己相关的班级
        query = query.join(UserClassRelation).filter(
            UserClassRelation.user_id == current_user["id"],
            UserClassRelation.is_active == True
        )

    # 分页
    offset = (page - 1) * limit
    classes = query.offset(offset).limit(limit).all()

    # 构造响应数据
    result = []
    for cls in classes:
        # 获取教师信息
        teacher_info = None
        if cls.teacher_id:
            teacher = db.execute(text("""
                SELECT full_name, phone FROM users WHERE id = :teacher_id
            """), {"teacher_id": cls.teacher_id}).fetchone()
            if teacher:
                teacher_info = {
                    "id": cls.teacher_id,
                    "name": teacher[0],
                    "phone": teacher[1]
                }

        result.append({
            "id": cls.id,
            "name": cls.name,
            "grade": cls.grade,
            "teacher_info": teacher_info,
            "classroom": cls.classroom,
            "capacity": cls.capacity,
            "current_count": cls.current_count,
            "school_year": cls.school_year,
            "semester": cls.semester,
            "is_active": cls.is_active,
            "created_at": cls.created_at,
            "updated_at": cls.updated_at
        })

    return result

@router.post("/", response_model=ClassRead)
async def create_class(
    class_data: ClassCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """创建班级"""
    # 检查权限
    if current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="只有管理员可以创建班级")

    # 检查班级名是否重复
    existing = db.query(Class).filter(
        Class.name == class_data.name,
        Class.school_year == class_data.school_year,
        Class.semester == class_data.semester
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="该学年学期已存在同名班级"
        )

    # 创建班级
    new_class = Class(**class_data.dict())
    db.add(new_class)
    db.commit()
    db.refresh(new_class)

    # 如果指定了教师，创建教师班级关系
    if new_class.teacher_id:
        from app.models.user import UserClassRelation

        teacher_relation = UserClassRelation(
            user_id=new_class.teacher_id,
            class_id=new_class.id,
            role_in_class="main_teacher",
            join_date=date.today(),
            is_active=True
        )
        db.add(teacher_relation)
        db.commit()

    return new_class

@router.get("/{class_id}")
async def get_class_detail(
    class_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取班级详情"""
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 获取班级的幼儿列表
    children = db.query(Child).filter(
        Child.class_id == class_id,
        Child.is_active == True
    ).all()

    # 获取班级统计信息
    stats = db.execute(text("""
        SELECT
            AVG(cds.overall_score) as avg_score,
            COUNT(DISTINCT a.id) as assessment_count,
            COUNT(DISTINCT r.id) as report_count
        FROM classes c
        LEFT JOIN children ch ON ch.class_id = c.id
        LEFT JOIN child_development_scores cds ON cds.child_id = ch.id
        LEFT JOIN assessments a ON a.child_id = ch.id
        LEFT JOIN reports r ON r.child_id = ch.id
        WHERE c.id = :class_id
        GROUP BY c.id
    """), {"class_id": class_id}).fetchone()

    # 获取教师信息
    teachers = db.execute(text("""
        SELECT u.id, u.full_name, u.phone, u.email, ucr.role_in_class
        FROM user_class_relations ucr
        JOIN users u ON ucr.user_id = u.id
        WHERE ucr.class_id = :class_id
        AND ucr.is_active = true
        AND ucr.role_in_class IN ('main_teacher', 'assistant_teacher')
    """), {"class_id": class_id}).fetchall()

    teacher_list = [
        {
            "id": t[0],
            "name": t[1],
            "phone": t[2],
            "email": t[3],
            "role": t[4]
        }
        for t in teachers
    ]

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "class_info": {
                "id": cls.id,
                "name": cls.name,
                "grade": cls.grade,
                "classroom": cls.classroom,
                "capacity": cls.capacity,
                "current_count": cls.current_count,
                "school_year": cls.school_year,
                "semester": cls.semester,
                "is_active": cls.is_active
            },
            "teachers": teacher_list,
            "children": [
                {
                    "id": child.id,
                    "name": child.name,
                    "gender": child.gender,
                    "age_months": child.calculated_age_months,
                    "age_text": child.age_text,
                    "avatar": child.avatar
                }
                for child in children
            ],
            "statistics": {
                "avg_score": round(stats[0], 2) if stats and stats[0] else None,
                "assessment_count": stats[1] if stats else 0,
                "report_count": stats[2] if stats else 0
            }
        }
    }

@router.put("/{class_id}")
async def update_class(
    class_id: int,
    class_data: ClassUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """更新班级信息"""
    # 检查权限
    if current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="只有管理员可以修改班级信息")

    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 更新班级信息
    update_data = class_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(cls, field):
            setattr(cls, field, value)

    cls.updated_at = datetime.utcnow()
    db.add(cls)
    db.commit()

    # 如果更换了班主任，更新关系表
    if "teacher_id" in update_data:
        from app.models.user import UserClassRelation

        # 移除原班主任
        db.query(UserClassRelation).filter(
            UserClassRelation.class_id == class_id,
            UserClassRelation.role_in_class == "main_teacher"
        ).update({"is_active": False, "leave_date": date.today()})

        # 添加新班主任
        if update_data["teacher_id"]:
            new_relation = UserClassRelation(
                user_id=update_data["teacher_id"],
                class_id=class_id,
                role_in_class="main_teacher",
                join_date=date.today(),
                is_active=True
            )
            db.add(new_relation)

        db.commit()

    return {
        "code": 200,
        "message": "更新成功",
        "data": {
            "id": cls.id,
            "name": cls.name,
            "grade": cls.grade
        }
    }

@router.delete("/{class_id}")
async def delete_class(
    class_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """删除班级（软删除）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="只有管理员可以删除班级")

    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 检查是否有活跃的学生
    active_children = db.query(Child).filter(
        Child.class_id == class_id,
        Child.is_active == True
    ).count()

    if active_children > 0:
        raise HTTPException(
            status_code=400,
            detail=f"班级中还有{active_children}名活跃学生，无法删除"
        )

    # 软删除
    cls.is_active = False
    cls.updated_at = datetime.utcnow()
    db.add(cls)

    # 更新所有相关的用户班级关系
    from app.models.user import UserClassRelation
    db.query(UserClassRelation).filter(
        UserClassRelation.class_id == class_id,
        UserClassRelation.is_active == True
    ).update({
        "is_active": False,
        "leave_date": date.today()
    })

    db.commit()

    return {
        "code": 200,
        "message": "班级已删除"
    }

@router.get("/{class_id}/statistics")
async def get_class_statistics(
    class_id: int,
    period: str = Query("month", regex="^(day|week|month|term)$"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取班级统计数据"""
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 根据周期获取统计数据
    date_filter = ""
    if period == "day":
        date_filter = "AND stat_date = CURDATE()"
    elif period == "week":
        date_filter = "AND stat_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)"
    elif period == "month":
        date_filter = "AND stat_date >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH)"
    elif period == "term":
        date_filter = "AND stat_date >= DATE_SUB(CURDATE(), INTERVAL 3 MONTH)"

    # 获取统计数据
    stats = db.execute(text(f"""
        SELECT
            stat_date,
            total_children,
            present_children,
            avg_score,
            health_avg,
            language_avg,
            social_avg,
            science_avg,
            art_avg,
            excellent_count,
            good_count,
            average_count,
            below_average_count
        FROM class_statistics
        WHERE class_id = :class_id
        {date_filter}
        ORDER BY stat_date DESC
    """), {"class_id": class_id}).fetchall()

    # 构造响应数据
    statistics_data = []
    for stat in stats:
        statistics_data.append({
            "date": stat[0],
            "attendance": {
                "total": stat[1],
                "present": stat[2],
                "rate": round(stat[2] / stat[1] * 100, 1) if stat[1] else 0
            },
            "scores": {
                "overall": stat[3],
                "health": stat[4],
                "language": stat[5],
                "social": stat[6],
                "science": stat[7],
                "art": stat[8]
            },
            "distribution": {
                "excellent": stat[9],
                "good": stat[10],
                "average": stat[11],
                "below_average": stat[12]
            }
        })

    # 获取汇总信息
    summary = db.execute(text(f"""
        SELECT
            AVG(avg_score) as avg_score,
            AVG(present_children * 1.0 / total_children * 100) as avg_attendance_rate,
            SUM(assessment_count) as total_assessments,
            SUM(report_count) as total_reports
        FROM class_statistics
        WHERE class_id = :class_id
        {date_filter}
    """), {"class_id": class_id}).fetchone()

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "class_info": {
                "id": cls.id,
                "name": cls.name,
                "grade": cls.grade
            },
            "period": period,
            "summary": {
                "avg_score": round(summary[0], 2) if summary and summary[0] else None,
                "avg_attendance_rate": round(summary[1], 1) if summary and summary[1] else None,
                "total_assessments": summary[2] if summary else 0,
                "total_reports": summary[3] if summary else 0
            },
            "details": statistics_data
        }
    }

@router.post("/{class_id}/assign-teacher")
async def assign_teacher(
    class_id: int,
    teacher_id: str,
    role: str = "assistant_teacher",
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """分配教师到班级"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="只有管理员可以分配教师")

    # 检查班级是否存在
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")

    # 检查教师是否存在
    from app.models.user import User, UserClassRelation

    teacher = db.query(User).filter(
        User.id == teacher_id,
        User.role == "teacher"
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="教师不存在")

    # 检查是否已经分配
    existing = db.query(UserClassRelation).filter(
        UserClassRelation.user_id == teacher_id,
        UserClassRelation.class_id == class_id,
        UserClassRelation.is_active == True
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="该教师已分配到此班级")

    # 创建分配关系
    relation = UserClassRelation(
        user_id=teacher_id,
        class_id=class_id,
        role_in_class=role,
        join_date=date.today(),
        is_active=True
    )
    db.add(relation)

    # 如果是主班教师，更新班级表
    if role == "main_teacher":
        cls.teacher_id = teacher_id
        db.add(cls)

    db.commit()

    return {
        "code": 200,
        "message": "教师分配成功",
        "data": {
            "teacher_id": teacher_id,
            "teacher_name": teacher.full_name,
            "class_id": class_id,
            "class_name": cls.name,
            "role": role
        }
    }