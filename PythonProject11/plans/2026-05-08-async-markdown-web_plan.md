# 电检log解析异步 Markdown Web 工具台 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将现有同步日志分析页面改造成“全文输入 + 异步任务 + Markdown 结果展示”的 Web 工具台。

**Architecture:** 后端新增进程内任务存储和异步分析任务接口，页面提交后立即获取 `task_id` 并轮询任务状态。日志全文原样提交给模型，不做裁剪。成功结果以 `result_markdown` 和 `result_html` 形式返回，页面以格式化 Markdown 为主展示。

**Tech Stack:** Python 3.11+, FastAPI, Jinja2 Templates, HTML, CSS, Vanilla JavaScript, pytest, httpx, markdown

---

### Task 1: 定义异步任务数据模型

**Files:**
- Modify: `app/schemas/analyze.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from app.schemas.analyze import AnalyzeJobCreateResponse


def test_job_create_response_contains_task_id():
    payload = AnalyzeJobCreateResponse(success=True, task_id="123", status="pending")
    assert payload.task_id == "123"
    assert payload.status == "pending"
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_job_create_response_contains_task_id -v`
Expected: FAIL because async job schemas do not exist

**Step 3: Write minimal implementation**

新增：
- `AnalyzeJobCreateResponse`
- `AnalyzeJobStatusResponse`
- 任务状态类型字段

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_job_create_response_contains_task_id -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/schemas/analyze.py tests/test_api_analyze.py
git commit -m "feat: add async analyze job schemas"
```

### Task 2: 新增任务存储

**Files:**
- Create: `app/jobs/__init__.py`
- Create: `app/jobs/store.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from app.jobs.store import InMemoryAnalyzeJobStore


def test_job_store_can_create_pending_job():
    store = InMemoryAnalyzeJobStore()
    job = store.create_job()
    assert job.status == "pending"
    assert job.task_id
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_job_store_can_create_pending_job -v`
Expected: FAIL because job store does not exist

**Step 3: Write minimal implementation**

实现内存任务仓库：
- 创建任务
- 查询任务
- 更新状态

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_job_store_can_create_pending_job -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/jobs tests/test_api_analyze.py
git commit -m "feat: add in-memory analyze job store"
```

### Task 3: 新增后台任务执行器

**Files:**
- Create: `app/jobs/runner.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from app.jobs.runner import render_markdown_result


def test_render_markdown_result_returns_html():
    html = render_markdown_result("## 标题")
    assert "<h2>" in html
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_render_markdown_result_returns_html -v`
Expected: FAIL because runner utilities do not exist

**Step 3: Write minimal implementation**

实现：
- Markdown -> HTML 渲染
- 后台任务执行入口
- 成功/失败写回任务仓库

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_render_markdown_result_returns_html -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/jobs/runner.py tests/test_api_analyze.py
git commit -m "feat: add async analyze runner"
```

### Task 4: 为 Agent 增加 Markdown 结果输出

**Files:**
- Modify: `app/services/log_analyzer_agent.py`
- Test: `tests/test_log_analyzer_agent.py`

**Step 1: Write the failing test**

```python
from app.services.log_analyzer_agent import LogAnalyzeAgent


class MarkdownLLM:
    def invoke(self, _input):
        return "## 分析结果\n- 已进入扩展模式"


def test_agent_can_return_markdown_text():
    agent = LogAnalyzeAgent(llm=MarkdownLLM())
    result = agent.analyze_markdown(log_text="10 03", question=None)
    assert "## 分析结果" in result
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_log_analyzer_agent.py::test_agent_can_return_markdown_text -v`
Expected: FAIL because markdown analyze method does not exist

**Step 3: Write minimal implementation**

实现：
- 新增 `analyze_markdown`
- 保留现有结构化分析方法
- Markdown 路径不强制结构化 JSON

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_log_analyzer_agent.py::test_agent_can_return_markdown_text -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/services/log_analyzer_agent.py tests/test_log_analyzer_agent.py
git commit -m "feat: add markdown analyze path"
```

### Task 5: 新增异步任务提交接口

**Files:**
- Modify: `app/api/v1/analyze.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_post_analyze_jobs_returns_task_id():
    client = TestClient(app)
    response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
    assert response.status_code == 200
    assert "task_id" in response.json()
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_post_analyze_jobs_returns_task_id -v`
Expected: FAIL because async job endpoint does not exist

**Step 3: Write minimal implementation**

实现：
- 提交接口
- 创建任务
- 启动后台执行
- 立即返回 `task_id`

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_post_analyze_jobs_returns_task_id -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/api/v1/analyze.py tests/test_api_analyze.py
git commit -m "feat: add analyze job submit api"
```

### Task 6: 新增任务状态查询接口

**Files:**
- Modify: `app/api/v1/analyze.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_get_analyze_job_status_returns_pending_or_result():
    client = TestClient(app)
    create_response = client.post("/api/v1/analyze/jobs", json={"log_text": "10 03"})
    task_id = create_response.json()["task_id"]
    response = client.get(f"/api/v1/analyze/jobs/{task_id}")
    assert response.status_code == 200
    assert "status" in response.json()
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_get_analyze_job_status_returns_pending_or_result -v`
Expected: FAIL because status endpoint does not exist

**Step 3: Write minimal implementation**

实现：
- 查询接口
- 返回任务状态
- 完成时返回 markdown/html/error

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_api_analyze.py::test_get_analyze_job_status_returns_pending_or_result -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/api/v1/analyze.py tests/test_api_analyze.py
git commit -m "feat: add analyze job status api"
```

### Task 7: 页面改为任务提交 + 轮询

**Files:**
- Modify: `app/static/js/app.js`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_js_contains_job_submit_and_polling_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "/api/v1/analyze/jobs" in content
    assert "setInterval" in content or "setTimeout" in content
    assert "task_id" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_job_submit_and_polling_flow -v`
Expected: FAIL because page still uses synchronous analyze API

**Step 3: Write minimal implementation**

实现：
- 提交任务
- 保存 `task_id`
- 周期轮询任务状态
- 页面状态切换

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_job_submit_and_polling_flow -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/js/app.js app/templates/index.html tests/test_web_page.py
git commit -m "feat: add async job polling flow"
```

### Task 8: 页面增加 Markdown 展示区

**Files:**
- Modify: `app/templates/index.html`
- Modify: `app/static/css/app.css`
- Modify: `app/static/js/app.js`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_contains_markdown_result_sections():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "Markdown 结果" in body
    assert "原始 Markdown" in body
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_markdown_result_sections -v`
Expected: FAIL because markdown result sections do not exist

**Step 3: Write minimal implementation**

实现：
- HTML 结果展示区
- 原始 Markdown 折叠区
- 等待态/完成态/失败态切换

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_markdown_result_sections -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/templates/index.html app/static/css/app.css app/static/js/app.js tests/test_web_page.py
git commit -m "feat: add markdown result display sections"
```

### Task 9: 更新 README 与使用说明

**Files:**
- Modify: `README.md`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_readme_contains_async_job_usage():
    content = Path("README.md").read_text(encoding="utf-8")
    assert "/api/v1/analyze/jobs" in content
    assert "任务状态" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_readme_contains_async_job_usage -v`
Expected: FAIL because README lacks async job usage

**Step 3: Write minimal implementation**

补充：
- 页面等待逻辑说明
- 异步任务接口说明
- Markdown 结果展示说明

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_readme_contains_async_job_usage -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md tests/test_web_page.py
git commit -m "docs: add async markdown analyze usage"
```

### Task 10: 执行完整验证

**Files:**
- Test: `tests/test_config.py`
- Test: `tests/test_log_analyzer_agent.py`
- Test: `tests/test_api_analyze.py`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

本任务不新增测试，执行全量回归。

**Step 2: Run test to verify baseline**

Run: `.venv/bin/python -m pytest -q`
Expected: 全部测试通过

**Step 3: Write minimal implementation**

如回归失败，仅修复当前异步任务和 Markdown 展示改造引入的问题。

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest -q`
Expected: PASS

**Step 5: Commit**

```bash
git add .
git commit -m "test: verify async markdown web flow"
```
