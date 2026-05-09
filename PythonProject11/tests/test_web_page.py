from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def test_home_page_returns_html():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_home_page_contains_log_input_and_actions():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "电检log解析工具台" in body
    assert "开始分析" in body
    assert "清空内容" in body
    assert "textarea" in body


def test_home_page_references_static_assets():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "/static/css/app.css" in body
    assert "/static/js/app.js" in body


def test_css_contains_layout_tokens():
    content = Path("app/static/css/app.css").read_text(encoding="utf-8")
    assert ".layout" in content
    assert ".panel" in content
    assert "--accent" in content


def test_js_contains_analyze_submit_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "/api/v1/analyze/jobs" in content
    assert "analyze-form" in content
    assert "log-text" in content


def test_js_contains_file_reader_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "FileReader" in content
    assert "file-input" in content
    assert "clear-button" in content
    assert "日志较长" in content


def test_home_page_contains_result_sections():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "任务状态" in body
    assert "Markdown 结果" in body
    assert "原始 Markdown" in body


def test_home_page_contains_error_and_empty_state_placeholders():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "提交日志后在这里显示解析结果" in body
    assert "error-message" in body


def test_readme_contains_web_usage():
    content = Path("README.md").read_text(encoding="utf-8")
    assert "浏览器访问" in content
    assert "http://127.0.0.1:8000/" in content


def test_js_contains_job_submit_and_polling_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "/api/v1/analyze/jobs" in content
    assert "setTimeout" in content
    assert "task_id" in content
    assert 'payload.error?.message' in content


def test_home_page_contains_markdown_result_sections():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "Markdown 结果" in body
    assert "原始 Markdown" in body
