"""
简化版首页仪表盘API
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, List, Any
from datetime import datetime
import sqlite3
import json

from app.api.deps import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview")
async def get_dashboard_overview(current_user: dict = Depends(get_current_user)):
    """
    获取首页仪表盘数据
    """

    # 构建响应数据
    response = {
        "user_info": {
            "name": current_user.get("real_name", current_user.get("username", "用户")),
            "role": current_user.get("role", "teacher"),
            "avatar": current_user.get("real_name", current_user.get("username", "用户"))[0],
            "description": f"{current_user.get('role', 'teacher')} · 智慧幼教系统"
        },
        "stats": {
            "pending": 5,
            "completed": 12,
            "attention": 3
        },
        "today_tasks": [],
        "growth_records": [],
        "insights": [],
        "attention_children": []
    }

    # 根据角色返回不同数据
    if current_user.get("role") == "teacher":
        # 教师数据
        response["user_info"]["description"] = "大班1班 · 28名幼儿"

        response["today_tasks"] = [
            {
                "id": 1,
                "child_name": "小明",
                "task": "完成月度健康评估",
                "time": "14:00",
                "completed": False
            },
            {
                "id": 2,
                "child_name": "小红",
                "task": "记录语言发展观察",
                "time": "15:30",
                "completed": False
            },
            {
                "id": 3,
                "child_name": "小刚",
                "task": "家长沟通反馈",
                "time": "16:00",
                "completed": True
            }
        ]

        response["insights"] = [
            {
                "value": "28",
                "label": "班级人数",
                "trend": "stable",
                "trend_value": "0%"
            },
            {
                "value": "85%",
                "label": "平均评分",
                "trend": "up",
                "trend_value": "5%"
            },
            {
                "value": "156",
                "label": "本月评估",
                "trend": "up",
                "trend_value": "12%"
            }
        ]

        response["attention_children"] = [
            {
                "id": 1,
                "name": "小明",
                "avatar": "明",
                "description": "社会能力评分偏低，建议加强引导"
            }
        ]
    else:
        # 家长数据
        response["user_info"]["description"] = "小明的家长 · 大班1班"

        response["growth_records"] = [
            {
                "id": 1,
                "type": "milestone",
                "title": "第一次独立完成拼图",
                "date": "今天",
                "description": "今天小明独立完成了30片的拼图，专注力和空间认知能力有明显提升",
                "images": []
            },
            {
                "id": 2,
                "type": "daily",
                "title": "参加班级表演",
                "date": "昨天",
                "description": "在班级活动中表现活跃，主动与小朋友互动，社交能力进步明显",
                "images": []
            }
        ]

        response["insights"] = [
            {
                "value": "1",
                "label": "我的孩子",
                "trend": "stable",
                "trend_value": "0%"
            },
            {
                "value": "92%",
                "label": "发展水平",
                "trend": "up",
                "trend_value": "5%"
            },
            {
                "value": "23",
                "label": "成长记录",
                "trend": "up",
                "trend_value": "8%"
            }
        ]

    return response


@router.get("/quick-stats")
async def get_quick_stats(current_user: dict = Depends(get_current_user)):
    """获取快速统计数据"""

    stats = {}

    if current_user.get("role") == "teacher":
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
            "child_age_months": 56,
            "growth_records": 23,
            "photos_count": 156,
            "development_score": 92,
            "health_score": 95,
            "social_score": 88,
            "language_score": 90
        }

    return {"data": stats}