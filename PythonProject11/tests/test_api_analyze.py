from pathlib import Path
import time

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.v1.analyze import get_job_store, get_log_analyze_agent
from app.core.exceptions import ModelOutputError
from app.jobs.runner import render_markdown_result
from app.jobs.store import InMemoryAnalyzeJobStore
from app.main import app
from app.schemas.analyze import AnalyzeJobCreateResponse, AnalyzeRequest, AnalyzeResult


def test_analyze_request_requires_log_text():
    try:
        AnalyzeRequest()
    except ValidationError:
        assert True
    else:
        assert False


def test_post_analyze_returns_success_response():
    class FakeAgent:
        def analyze(self, log_text: str, question: str | None) -> AnalyzeResult:
            return AnalyzeResult(
                summary="通信正常，已进入扩展模式",
                process_category="进入标定模式",
                current_step="进入扩展模式",
                next_step="执行工厂模式确认",
                communication_status="成功",
                matched_frames=[],
                issues=[],
                suggestions=["继续执行工厂模式确认"],
                raw_answer=f"log_text={log_text}\nquestion={question or '未提供'}",
            )

    app.dependency_overrides[get_log_analyze_agent] = lambda: FakeAgent()
    client = TestClient(app)
    try:
        response = client.post(
            "/api/v1/analyze",
            json={"log_text": "10 03\n50 03 00 32 00 C8"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["data"]["process_category"] == "进入标定模式"


def test_post_analyze_returns_422_when_log_text_missing():
    client = TestClient(app)
    response = client.post("/api/v1/analyze", json={"question": "帮我看下"})
    assert response.status_code == 422


def test_post_analyze_returns_standard_error_when_agent_fails():
    class FailingAgent:
        def analyze(self, log_text: str, question: str | None) -> AnalyzeResult:
            raise ModelOutputError()

    app.dependency_overrides[get_log_analyze_agent] = lambda: FailingAgent()
    client = TestClient(app)
    try:
        response = client.post(
            "/api/v1/analyze",
            json={"log_text": "10 03\n50 03 00 32 00 C8"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "MODEL_OUTPUT_INVALID"


def test_readme_contains_run_instructions():
    content = Path("README.md").read_text(encoding="utf-8")
    assert "uvicorn app.main:app" in content
    assert "/api/v1/analyze" in content


def test_job_create_response_contains_task_id():
    payload = AnalyzeJobCreateResponse(success=True, task_id="123", status="pending")
    assert payload.task_id == "123"
    assert payload.status == "pending"


def test_job_store_can_create_pending_job():
    store = InMemoryAnalyzeJobStore()
    job = store.create_job()
    assert job.status == "pending"
    assert job.task_id


def test_render_markdown_result_returns_html():
    html = render_markdown_result("## 标题")
    assert "<h2>" in html


def test_post_analyze_jobs_returns_task_id():
    client = TestClient(app)
    response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
    assert response.status_code == 200
    assert "task_id" in response.json()


def test_get_analyze_job_status_returns_pending_or_result():
    client = TestClient(app)
    create_response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
    task_id = create_response.json()["task_id"]
    response = client.get(f"/api/v1/analyze/jobs/{task_id}")
    assert response.status_code == 200
    assert "status" in response.json()


def test_post_analyze_jobs_still_returns_task_id_when_agent_dependency_fails(monkeypatch):
    def failing_agent_dependency():
        raise RuntimeError("agent init failed")

    store = InMemoryAnalyzeJobStore()
    app.dependency_overrides[get_job_store] = lambda: store
    monkeypatch.setattr("app.api.v1.analyze.get_log_analyze_agent", failing_agent_dependency)
    client = TestClient(app)
    try:
        response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert "task_id" in response.json()


def test_get_analyze_job_status_returns_failed_when_background_agent_init_fails(monkeypatch):
    def failing_agent_dependency():
        raise RuntimeError("agent init failed")

    store = InMemoryAnalyzeJobStore()
    app.dependency_overrides[get_job_store] = lambda: store
    monkeypatch.setattr("app.api.v1.analyze.get_log_analyze_agent", failing_agent_dependency)
    client = TestClient(app)
    try:
        create_response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
        task_id = create_response.json()["task_id"]
        for _ in range(20):
            response = client.get(f"/api/v1/analyze/jobs/{task_id}")
            payload = response.json()
            if payload["status"] == "failed":
                break
            time.sleep(0.01)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert payload["status"] == "failed"
    assert payload["error"]["code"] == "UNEXPECTED_ERROR"
    assert "agent init failed" in payload["error"]["message"]
