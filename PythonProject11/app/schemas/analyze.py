from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    log_text: str = Field(min_length=1)
    question: str | None = None


class MatchedFrame(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hex: str
    type: str
    meaning: str


class IssueItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    detail: str
    evidence: str


class AnalyzeResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    process_category: str
    current_step: str
    next_step: str
    communication_status: str
    matched_frames: list[MatchedFrame]
    issues: list[IssueItem]
    suggestions: list[str]
    raw_answer: str


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str


class AnalyzeResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool
    request_id: str
    data: AnalyzeResult | None
    error: ErrorDetail | None = None


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = False
    request_id: str
    data: Any | None = None
    error: ErrorDetail


class AnalyzeJobCreateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool
    task_id: str
    status: str


class AnalyzeJobStatusResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool
    task_id: str
    status: str
    result_markdown: str | None = None
    result_html: str | None = None
    error: ErrorDetail | None = None
