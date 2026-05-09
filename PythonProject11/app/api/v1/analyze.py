from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError
from app.jobs.runner import launch_analyze_job
from app.jobs.store import InMemoryAnalyzeJobStore
from app.schemas.analyze import (
    AnalyzeJobCreateResponse,
    AnalyzeJobStatusResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    ErrorResponse,
)
from app.services.log_analyzer_agent import LogAnalyzeAgent


router = APIRouter()
job_store = InMemoryAnalyzeJobStore()


def get_log_analyze_agent() -> LogAnalyzeAgent:
    return LogAnalyzeAgent()


def get_job_store() -> InMemoryAnalyzeJobStore:
    return job_store


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(
    request: AnalyzeRequest,
    agent: LogAnalyzeAgent = Depends(get_log_analyze_agent),
) -> AnalyzeResponse:
    try:
        result = agent.analyze(log_text=request.log_text, question=request.question)
    except AppError as exc:
        error_response = ErrorResponse(
            request_id=str(uuid4()),
            error={"code": exc.code, "message": exc.message},
        )
        return JSONResponse(status_code=502, content=error_response.model_dump())  # type: ignore[return-value]

    return AnalyzeResponse(
        success=True,
        request_id=str(uuid4()),
        data=result,
        error=None,
    )


@router.post("/analyze/jobs", response_model=AnalyzeJobCreateResponse)
def create_analyze_job(
    request: AnalyzeRequest,
    store: InMemoryAnalyzeJobStore = Depends(get_job_store),
) -> AnalyzeJobCreateResponse:
    job = store.create_job()
    launch_analyze_job(
        store=store,
        task_id=job.task_id,
        agent_factory=get_log_analyze_agent,
        log_text=request.log_text,
        question=request.question,
    )
    return AnalyzeJobCreateResponse(success=True, task_id=job.task_id, status=job.status)


@router.get("/analyze/jobs/{task_id}", response_model=AnalyzeJobStatusResponse)
def get_analyze_job_status(
    task_id: str,
    store: InMemoryAnalyzeJobStore = Depends(get_job_store),
) -> AnalyzeJobStatusResponse:
    job = store.get_job(task_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")

    return AnalyzeJobStatusResponse(
        success=job.status == "succeeded",
        task_id=job.task_id,
        status=job.status,
        result_markdown=job.result_markdown,
        result_html=job.result_html,
        error=(
            {"code": job.error_code or "UNKNOWN", "message": job.error_message or "任务失败"}
            if job.status == "failed"
            else None
        ),
    )
