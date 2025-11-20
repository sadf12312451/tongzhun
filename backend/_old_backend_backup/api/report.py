"""
报告生成 API 路由
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from sqlmodel import Session
from typing import Optional, List
from pathlib import Path

from app.db.database import get_session
from app.models import Report, ReportCreate, Assessment
from app.services.report_service import ReportService
try:
    from app.services.enhanced_report_service import EnhancedReportService
    ENHANCED_REPORT_AVAILABLE = True
except ImportError:
    ENHANCED_REPORT_AVAILABLE = False
from app.core.config import settings

router = APIRouter()


@router.post("/generate/{assessment_id}")
async def generate_report(
    assessment_id: int,
    format: str = Query("pdf", description="报告格式: pdf, docx, html, markdown, txt, image"),
    template: Optional[str] = Query("default", description="报告模板"),
    session: Session = Depends(get_session)
):
    """
    生成评估报告

    Args:
        assessment_id: 评估记录 ID
        format: 报告格式
        template: 报告模板
    """
    # 验证格式
    valid_formats = ["pdf", "docx", "html", "markdown", "txt", "image"]
    if format not in valid_formats:
        raise HTTPException(status_code=400, detail=f"不支持的格式: {format}")

    # 获取评估记录
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        report_service = ReportService(session)

        # 生成报告
        report_path = await report_service.generate_report(
            assessment=assessment,
            format=format,
            template=template
        )

        # 保存报告记录
        report = Report(
            child_id=assessment.child_id,
            assessment_id=assessment_id,
            report_type="comprehensive",
            format=format,
            title=f"{assessment.child.name} - 发展评估报告",
            content="",  # 内容存储在文件中
            file_path=str(report_path)
        )
        session.add(report)
        session.commit()

        return {
            "status": "success",
            "report_id": report.id,
            "file_path": str(report_path),
            "format": format,
            "download_url": f"/api/v1/report/download/{report.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{report_id}")
async def download_report(
    report_id: int,
    session: Session = Depends(get_session)
):
    """
    下载报告文件

    Args:
        report_id: 报告 ID
    """
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    if not report.file_path or not Path(report.file_path).exists():
        raise HTTPException(status_code=404, detail="报告文件不存在")

    # 确定 MIME 类型
    mime_types = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "html": "text/html",
        "markdown": "text/markdown",
        "txt": "text/plain",
        "image": "image/png"
    }

    return FileResponse(
        path=report.file_path,
        filename=f"report_{report_id}.{report.format}",
        media_type=mime_types.get(report.format, "application/octet-stream")
    )


@router.post("/batch-generate")
async def batch_generate_reports(
    assessment_ids: List[int],
    format: str = Query("pdf", description="报告格式"),
    session: Session = Depends(get_session)
):
    """
    批量生成报告

    Args:
        assessment_ids: 评估记录 ID 列表
        format: 报告格式
    """
    report_service = ReportService(session)
    results = []
    errors = []

    for assessment_id in assessment_ids:
        try:
            assessment = session.get(Assessment, assessment_id)
            if not assessment:
                errors.append({
                    "assessment_id": assessment_id,
                    "error": "评估记录不存在"
                })
                continue

            # 生成报告
            report_path = await report_service.generate_report(
                assessment=assessment,
                format=format
            )

            # 保存报告记录
            report = Report(
                child_id=assessment.child_id,
                assessment_id=assessment_id,
                report_type="comprehensive",
                format=format,
                title=f"{assessment.child.name} - 发展评估报告",
                content="",
                file_path=str(report_path)
            )
            session.add(report)

            results.append({
                "assessment_id": assessment_id,
                "report_id": report.id,
                "status": "success"
            })
        except Exception as e:
            errors.append({
                "assessment_id": assessment_id,
                "error": str(e)
            })

    session.commit()

    return {
        "status": "completed",
        "total": len(assessment_ids),
        "success": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }


@router.get("/list")
async def list_reports(
    child_id: Optional[int] = None,
    format: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session)
):
    """
    列出报告

    Args:
        child_id: 幼儿 ID（可选）
        format: 报告格式（可选）
        page: 页码
        page_size: 每页数量
    """
    from sqlmodel import select

    # 构建查询
    statement = select(Report)

    if child_id:
        statement = statement.where(Report.child_id == child_id)
    if format:
        statement = statement.where(Report.format == format)

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    reports = session.exec(statement).all()

    return {
        "status": "success",
        "page": page,
        "page_size": page_size,
        "reports": [
            {
                "id": report.id,
                "child_id": report.child_id,
                "assessment_id": report.assessment_id,
                "title": report.title,
                "format": report.format,
                "created_at": report.created_at.isoformat(),
                "download_url": f"/api/v1/report/download/{report.id}"
            }
            for report in reports
        ]
    }


@router.delete("/{report_id}")
async def delete_report(
    report_id: int,
    session: Session = Depends(get_session)
):
    """
    删除报告

    Args:
        report_id: 报告 ID
    """
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    # 删除文件
    if report.file_path and Path(report.file_path).exists():
        try:
            Path(report.file_path).unlink()
        except:
            pass  # 忽略文件删除错误

    # 删除数据库记录
    session.delete(report)
    session.commit()

    return {
        "status": "success",
        "message": "报告已删除"
    }


@router.get("/preview/{assessment_id}")
async def preview_report(
    assessment_id: int,
    session: Session = Depends(get_session)
):
    """
    预览报告内容（不生成文件）

    Args:
        assessment_id: 评估记录 ID
    """
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    try:
        report_service = ReportService(session)

        # 生成报告内容
        report_content = await report_service.generate_report_content(assessment)

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "content": report_content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-intelligent/{assessment_id}")
async def generate_intelligent_report(
    assessment_id: int,
    format: str = Query("html", description="报告格式: pdf, html, markdown, json"),
    use_llm: bool = Query(True, description="是否使用 LLM 分析"),
    session: Session = Depends(get_session)
):
    """
    生成智能化评估报告（集成 LLM 和 RAG）

    Args:
        assessment_id: 评估记录 ID
        format: 报告格式
        use_llm: 是否使用 LLM 分析
    """
    if not ENHANCED_REPORT_AVAILABLE:
        raise HTTPException(status_code=503, detail="智能报告服务暂不可用")

    # 验证格式
    valid_formats = ["pdf", "html", "markdown", "json"]
    if format not in valid_formats:
        raise HTTPException(status_code=400, detail=f"不支持的格式: {format}")

    # 获取评估记录
    assessment = session.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="评估记录不存在")

    # 确保加载关联的child数据
    _ = assessment.child  # 触发懒加载

    try:
        # 使用增强型报告服务
        enhanced_service = EnhancedReportService(session)

        # 生成智能报告
        report_path = await enhanced_service.generate_intelligent_report(
            assessment=assessment,
            format=format,
            use_llm=use_llm
        )

        return {
            "status": "success",
            "message": "智能报告生成成功",
            "file_path": str(report_path),
            "format": format,
            "llm_enabled": use_llm,
            "download_url": f"/api/v1/report/download-file?path={report_path}"
        }
    except Exception as e:
        import traceback
        error_detail = f"智能报告生成失败: {str(e)}\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)


@router.get("/download-file")
async def download_file(
    path: str,
    session: Session = Depends(get_session)
):
    """
    下载指定路径的报告文件

    Args:
        path: 文件路径
    """
    file_path = Path(path)

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    # 安全检查：确保文件在报告目录中
    report_dir = Path(settings.REPORT_DIR).resolve()
    file_path = file_path.resolve()

    if not str(file_path).startswith(str(report_dir)):
        raise HTTPException(status_code=403, detail="无权访问该文件")

    # 确定 MIME 类型
    suffix = file_path.suffix.lower()
    mime_types = {
        ".pdf": "application/pdf",
        ".html": "text/html",
        ".md": "text/markdown",
        ".json": "application/json",
        ".txt": "text/plain"
    }

    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type=mime_types.get(suffix, "application/octet-stream")
    )