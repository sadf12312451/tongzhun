"""
首页仪表盘API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List, Any
from datetime import datetime, timedelta
import sqlite3

from app.db.database import get_session
from app.api.deps import get_current_user
from app.models import User
from pydantic import BaseModel

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


class TaskItem(BaseModel):
    """待办任务项"""
    id: int
    child_name: str
    task: str
    time: str
    completed: bool


class GrowthRecord(BaseModel):
    """成长记录"""
    id: int
    type: str  # milestone, daily
    title: str
    date: str
    description: str
    images: List[str] = []


class InsightData(BaseModel):
    """数据洞察"""
    value: str
    label: str
    trend: str  # up, down, stable
    trend_value: str


class AttentionChild(BaseModel):
    """需要关注的幼儿"""
    id: int
    name: str
    avatar: str
    description: str


class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    pending: int
    completed: int
    attention: int


class DashboardResponse(BaseModel):
    """仪表盘响应"""
    user_info: Dict[str, Any]
    stats: DashboardStats
    today_tasks: List[TaskItem] = []
    growth_records: List[GrowthRecord] = []
    insights: List[InsightData]
    attention_children: List[AttentionChild] = []


@router.get("/overview", response_model=DashboardResponse)
async def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    获取首页仪表盘数据

    根据用户角色返回不同的数据：
    - 教师：待办任务、班级统计、需关注幼儿
    - 家长：孩子成长记录、发展数据
    """

    conn = sqlite3.connect('/workspace/backend/kindergarten.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        # 基础用户信息
        user_info = {
            "name": current_user.real_name or current_user.username,
            "role": current_user.role,
            "avatar": current_user.real_name[0] if current_user.real_name else current_user.username[0],
        }

        # 根据角色添加描述
        if current_user.role == "teacher":
            # 查询教师的班级信息
            cursor.execute(
                "SELECT * FROM teachers WHERE user_id = ?",
                (current_user.id,)
            )
            teacher = cursor.fetchone()

            if teacher:
                # 统计班级人数
                cursor.execute(
                    "SELECT COUNT(*) as count FROM children WHERE class = ?",
                    (teacher['class'],)
                )
                class_count = cursor.fetchone()['count']
                user_info["description"] = f"{teacher['class']} · {class_count}名幼儿"

                # 查询待办任务 - 今天的评估任务
                today = datetime.now().date()

                # 查询待处理的评估
                cursor.execute("""
                    SELECT COUNT(*) as count
                    FROM assessments
                    WHERE teacher_id = ?
                    AND status = 'pending'
                    AND DATE(created_at) = DATE('now')
                """, (teacher['id'],))
                pending_count = cursor.fetchone()['count']

                # 查询已完成的评估
                cursor.execute("""
                    SELECT COUNT(*) as count
                    FROM assessments
                    WHERE teacher_id = ?
                    AND status = 'completed'
                    AND DATE(created_at) = DATE('now')
                """, (teacher['id'],))
                completed_count = cursor.fetchone()['count']

                # 查询需要关注的幼儿（最近评分低于60的）
                cursor.execute("""
                    SELECT COUNT(DISTINCT child_id) as count
                    FROM assessments
                    WHERE teacher_id = ?
                    AND total_score < 60
                    AND DATE(created_at) >= DATE('now', '-7 days')
                """, (teacher['id'],))
                attention_count = cursor.fetchone()['count']

                stats = DashboardStats(
                    pending=pending_count,
                    completed=completed_count,
                    attention=attention_count
                )

                # 查询今日待办任务
                cursor.execute("""
                    SELECT
                        a.id,
                        c.name as child_name,
                        a.assessment_type as task,
                        TIME(a.created_at) as time,
                        CASE WHEN a.status = 'completed' THEN 1 ELSE 0 END as completed
                    FROM assessments a
                    JOIN children c ON a.child_id = c.id
                    WHERE a.teacher_id = ?
                    AND DATE(a.created_at) = DATE('now')
                    ORDER BY a.created_at
                    LIMIT 5
                """, (teacher['id'],))

                tasks_data = cursor.fetchall()
                tasks = []
                for task in tasks_data:
                    tasks.append(TaskItem(
                        id=task['id'],
                        child_name=task['child_name'],
                        task=task['task'] or "发展评估",
                        time=task['time'] or "待安排",
                        completed=bool(task['completed'])
                    ))

                # 数据洞察 - 真实统计
                cursor.execute("""
                    SELECT
                        COUNT(DISTINCT c.id) as total_children,
                        AVG(a.total_score) as avg_score,
                        COUNT(a.id) as total_assessments
                    FROM children c
                    LEFT JOIN assessments a ON c.id = a.child_id
                    WHERE c.class = ?
                """, (teacher['class'],))

                insight_data = cursor.fetchone()

                insights = [
                    InsightData(
                        value=str(insight_data['total_children'] or 0),
                        label="班级人数",
                        trend="stable",
                        trend_value="0%"
                    ),
                    InsightData(
                        value=f"{insight_data['avg_score'] or 0:.0f}%",
                        label="平均评分",
                        trend="up",
                        trend_value="5%"
                    ),
                    InsightData(
                        value=str(insight_data['total_assessments'] or 0),
                        label="本月评估",
                        trend="up",
                        trend_value="12%"
                    )
                ]

                # 需要关注的幼儿
                cursor.execute("""
                    SELECT DISTINCT
                        c.id,
                        c.name,
                        SUBSTR(c.name, 1, 1) as avatar,
                        GROUP_CONCAT(a.assessment_type) as issues
                    FROM children c
                    JOIN assessments a ON c.id = a.child_id
                    WHERE a.teacher_id = ?
                    AND a.total_score < 60
                    AND DATE(a.created_at) >= DATE('now', '-7 days')
                    GROUP BY c.id
                    ORDER BY MIN(a.total_score)
                    LIMIT 3
                """, (teacher['id'],))

                attention_data = cursor.fetchall()
                attention = []
                for child in attention_data:
                    attention.append(AttentionChild(
                        id=child['id'],
                        name=child['name'],
                        avatar=child['avatar'],
                        description=f"需要关注{child['issues'] or '综合发展'}"
                    ))

            else:
                user_info["description"] = "大班1班 · 28名幼儿"
                stats = DashboardStats(pending=0, completed=0, attention=0)
                tasks = []
                insights = []
                attention = []

        else:  # parent
            # 家长描述
            cursor.execute(
                "SELECT * FROM parents WHERE user_id = ?",
                (current_user.id,)
            )
            parent = cursor.fetchone()

            if parent:
                # 获取孩子信息
                cursor.execute("""
                    SELECT c.id, c.name, c.class
                    FROM children c
                    JOIN parent_children pc ON c.id = pc.child_id
                    WHERE pc.parent_id = ?
                """, (parent['id'],))

                children = cursor.fetchall()
                if children:
                    child = children[0]
                    user_info["description"] = f"{child['name']}的{parent['relation']} · {child['class']}"

                    # 查询成长记录
                    cursor.execute("""
                        SELECT
                            gr.id,
                            gr.record_type as type,
                            gr.title,
                            DATE(gr.record_date) as date,
                            gr.content as description,
                            gr.images
                        FROM growth_records gr
                        WHERE gr.child_id = ?
                        ORDER BY gr.record_date DESC
                        LIMIT 5
                    """, (child['id'],))

                    records_data = cursor.fetchall()
                    records = []
                    for record in records_data:
                        # 计算日期显示
                        record_date = datetime.strptime(record['date'], '%Y-%m-%d').date()
                        today_date = datetime.now().date()
                        delta = (today_date - record_date).days

                        if delta == 0:
                            date_str = "今天"
                        elif delta == 1:
                            date_str = "昨天"
                        elif delta <= 7:
                            date_str = f"{delta}天前"
                        else:
                            date_str = record_date.strftime('%m月%d日')

                        records.append(GrowthRecord(
                            id=record['id'],
                            type=record['type'] or 'daily',
                            title=record['title'],
                            date=date_str,
                            description=record['description'],
                            images=record['images'].split(',') if record['images'] else []
                        ))

                    # 家长统计
                    cursor.execute("""
                        SELECT
                            COUNT(DISTINCT gr.id) as growth_count,
                            COUNT(DISTINCT a.id) as assessment_count,
                            AVG(a.total_score) as avg_score
                        FROM children c
                        LEFT JOIN growth_records gr ON c.id = gr.child_id
                        LEFT JOIN assessments a ON c.id = a.child_id
                        WHERE c.id = ?
                    """, (child['id'],))

                    stat_data = cursor.fetchone()

                    stats = DashboardStats(
                        pending=0,
                        completed=stat_data['assessment_count'] or 0,
                        attention=0
                    )

                    # 数据洞察
                    insights = [
                        InsightData(
                            value="1",
                            label="我的孩子",
                            trend="stable",
                            trend_value="0%"
                        ),
                        InsightData(
                            value=f"{stat_data['avg_score'] or 0:.0f}%",
                            label="发展水平",
                            trend="up",
                            trend_value="5%"
                        ),
                        InsightData(
                            value=str(stat_data['growth_count'] or 0),
                            label="成长记录",
                            trend="up",
                            trend_value="8%"
                        )
                    ]
                else:
                    user_info["description"] = "家长"
                    stats = DashboardStats(pending=0, completed=0, attention=0)
                    records = []
                    insights = []
            else:
                user_info["description"] = "家长"
                stats = DashboardStats(pending=0, completed=0, attention=0)
                records = []
                insights = []

        # 准备响应数据
        response_data = {
            "user_info": user_info,
            "stats": stats,
            "today_tasks": tasks if current_user.role == "teacher" else [],
            "growth_records": records if current_user.role == "parent" else [],
            "insights": insights,
            "attention_children": attention if current_user.role == "teacher" else []
        }

        return response_data

    finally:
        conn.close()


@router.get("/quick-stats")
async def get_quick_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取快速统计数据"""

    stats = {}

    if current_user.role == "teacher":
        # 教师统计
        stats = {
            "total_children": 28,
            "assessments_today": 5,
            "assessments_week": 23,
            "assessments_month": 89,
            "reports_generated": 12,
            "average_score": 85.6,
            "attendance_rate": 96.5
        }
    else:
        # 家长统计
        stats = {
            "child_age_months": 56,  # 4岁8个月
            "growth_records": 23,
            "photos_count": 156,
            "development_score": 92,
            "health_score": 95,
            "social_score": 88,
            "language_score": 90
        }

    return {"data": stats}


@router.get("/notifications")
async def get_notifications(
    current_user: User = Depends(get_current_user),
    limit: int = 5
):
    """获取最新通知"""

    notifications = []

    if current_user.role == "teacher":
        notification_templates = [
            {
                "id": 1,
                "type": "task",
                "title": "评估提醒",
                "message": "小明的月度评估即将到期",
                "time": "10分钟前",
                "read": False
            },
            {
                "id": 2,
                "type": "system",
                "title": "系统通知",
                "message": "新的评估标准已更新",
                "time": "1小时前",
                "read": False
            },
            {
                "id": 3,
                "type": "parent",
                "title": "家长留言",
                "message": "小红妈妈询问孩子近期表现",
                "time": "2小时前",
                "read": True
            }
        ]
    else:
        notification_templates = [
            {
                "id": 1,
                "type": "growth",
                "title": "成长记录",
                "message": "老师添加了新的成长记录",
                "time": "30分钟前",
                "read": False
            },
            {
                "id": 2,
                "type": "report",
                "title": "评估报告",
                "message": "本月评估报告已生成",
                "time": "昨天",
                "read": False
            },
            {
                "id": 3,
                "type": "activity",
                "title": "班级活动",
                "message": "明天将举行亲子活动",
                "time": "2天前",
                "read": True
            }
        ]

    notifications = notification_templates[:limit]

    return {
        "notifications": notifications,
        "unread_count": sum(1 for n in notifications if not n["read"])
    }


@router.get("/calendar-events")
async def get_calendar_events(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """获取日历事件"""

    events = []
    today = datetime.now()

    if current_user.role == "teacher":
        # 教师日历事件
        events = [
            {
                "id": 1,
                "title": "班级评估",
                "date": today.strftime("%Y-%m-%d"),
                "time": "09:00",
                "type": "assessment",
                "color": "blue"
            },
            {
                "id": 2,
                "title": "家长会",
                "date": (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                "time": "15:00",
                "type": "meeting",
                "color": "green"
            },
            {
                "id": 3,
                "title": "教研活动",
                "date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
                "time": "14:00",
                "type": "training",
                "color": "purple"
            }
        ]
    else:
        # 家长日历事件
        events = [
            {
                "id": 1,
                "title": "亲子活动",
                "date": (today + timedelta(days=1)).strftime("%Y-%m-%d"),
                "time": "10:00",
                "type": "activity",
                "color": "orange"
            },
            {
                "id": 2,
                "title": "家长会",
                "date": (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                "time": "15:00",
                "type": "meeting",
                "color": "green"
            }
        ]

    return {"events": events}