# 电检log解析 Web 工具台 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为现有 FastAPI 日志分析服务增加一个简洁的单页 Web 工具台，支持粘贴或导入日志并展示结构化分析结果。

**Architecture:** 使用 FastAPI 新增页面路由与模板渲染，静态资源通过 `static/` 提供，前端用原生 JavaScript 调用现有 `/api/v1/analyze` 接口。页面只负责输入采集、结果展示和错误提示，不承担日志解析逻辑。

**Tech Stack:** Python 3.11+, FastAPI, Jinja2 Templates, HTML, CSS, Vanilla JavaScript, pytest, httpx

---

### Task 1: 增加页面路由与模板测试

**Files:**
- Create: `app/web/routes.py`
- Create: `app/web/__init__.py`
- Modify: `app/main.py`
- Create: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_returns_html():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_returns_html -v`
Expected: FAIL because home page route does not exist

**Step 3: Write minimal implementation**

实现：
- `GET /` 页面路由
- 页面模板系统初始化
- 首页返回 HTML 响应

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_returns_html -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/web app/main.py tests/test_web_page.py
git commit -m "feat: add home page route"
```

### Task 2: 创建页面模板骨架

**Files:**
- Create: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_contains_log_input_and_actions():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "电检log解析工具台" in body
    assert "开始分析" in body
    assert "清空内容" in body
    assert "textarea" in body
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_log_input_and_actions -v`
Expected: FAIL because template content is incomplete

**Step 3: Write minimal implementation**

实现最小模板骨架：
- 页面标题和说明
- 左侧日志输入区
- 文件选择按钮
- 分析和清空按钮
- 右侧结果区和空状态占位

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_log_input_and_actions -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/templates/index.html tests/test_web_page.py
git commit -m "feat: add web toolbench template skeleton"
```

### Task 3: 挂载静态资源

**Files:**
- Create: `app/static/css/app.css`
- Create: `app/static/js/app.js`
- Modify: `app/main.py`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_references_static_assets():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "/static/css/app.css" in body
    assert "/static/js/app.js" in body
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_references_static_assets -v`
Expected: FAIL because static assets are not wired

**Step 3: Write minimal implementation**

实现：
- `StaticFiles` 挂载
- CSS 和 JS 文件
- 模板引用静态资源路径

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_references_static_assets -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static app/main.py app/templates/index.html tests/test_web_page.py
git commit -m "feat: mount static assets for web toolbench"
```

### Task 4: 实现简洁双栏样式

**Files:**
- Modify: `app/static/css/app.css`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_css_contains_layout_tokens():
    content = Path("app/static/css/app.css").read_text(encoding="utf-8")
    assert ".layout" in content
    assert ".panel" in content
    assert "--accent" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_css_contains_layout_tokens -v`
Expected: FAIL because stylesheet is incomplete

**Step 3: Write minimal implementation**

实现：
- 亮色主题变量
- 双栏布局
- 紧凑卡片和结果区域样式
- 移动端堆叠布局

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_css_contains_layout_tokens -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/css/app.css app/templates/index.html tests/test_web_page.py
git commit -m "feat: style compact web toolbench layout"
```

### Task 5: 实现页面表单交互

**Files:**
- Modify: `app/static/js/app.js`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_js_contains_analyze_submit_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "fetch('/api/v1/analyze'" in content
    assert "analyze-form" in content
    assert "log-text" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_analyze_submit_flow -v`
Expected: FAIL because JavaScript submit flow is missing

**Step 3: Write minimal implementation**

实现：
- 绑定表单提交事件
- 发送 JSON 到 `/api/v1/analyze`
- 控制 loading 状态
- 解析接口返回结果

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_analyze_submit_flow -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/js/app.js app/templates/index.html tests/test_web_page.py
git commit -m "feat: add analyze request interaction"
```

### Task 6: 实现文件导入与清空交互

**Files:**
- Modify: `app/static/js/app.js`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_js_contains_file_reader_flow():
    content = Path("app/static/js/app.js").read_text(encoding="utf-8")
    assert "FileReader" in content
    assert "input[type=\"file\"]" or "file-input" in content
    assert "clear-button" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_file_reader_flow -v`
Expected: FAIL because file import and clear logic are not implemented

**Step 3: Write minimal implementation**

实现：
- 限制文件类型为 `.txt,.log`
- `FileReader` 读取文本内容并填入文本框
- 清空按钮清理输入与结果状态

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_js_contains_file_reader_flow -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/js/app.js app/templates/index.html tests/test_web_page.py
git commit -m "feat: add file import and clear actions"
```

### Task 7: 实现结构化结果渲染

**Files:**
- Modify: `app/static/js/app.js`
- Modify: `app/templates/index.html`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_contains_result_sections():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "流程类别" in body
    assert "当前步骤" in body
    assert "下一步" in body
    assert "原始分析" in body
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_result_sections -v`
Expected: FAIL because template lacks full result section labels

**Step 3: Write minimal implementation**

实现：
- 结果卡片字段占位
- issues / suggestions / matched_frames 渲染节点
- raw_answer 展示区域

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_result_sections -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/js/app.js app/templates/index.html tests/test_web_page.py
git commit -m "feat: render structured analyze results"
```

### Task 8: 实现错误提示与空状态

**Files:**
- Modify: `app/static/js/app.js`
- Modify: `app/templates/index.html`
- Modify: `app/static/css/app.css`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_home_page_contains_error_and_empty_state_placeholders():
    client = TestClient(app)
    response = client.get("/")
    body = response.text
    assert "提交日志后在这里显示解析结果" in body
    assert "error-message" in body
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_error_and_empty_state_placeholders -v`
Expected: FAIL because placeholders are missing or incomplete

**Step 3: Write minimal implementation**

实现：
- 空状态文案
- 错误提示区
- loading 和失败态样式

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_home_page_contains_error_and_empty_state_placeholders -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/static/js/app.js app/static/css/app.css app/templates/index.html tests/test_web_page.py
git commit -m "feat: add web toolbench error and empty states"
```

### Task 9: 更新 README 与使用说明

**Files:**
- Modify: `README.md`
- Test: `tests/test_web_page.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_readme_contains_web_usage():
    content = Path("README.md").read_text(encoding="utf-8")
    assert "浏览器访问" in content
    assert "http://127.0.0.1:8000/" in content
```

**Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_readme_contains_web_usage -v`
Expected: FAIL because README lacks page usage instructions

**Step 3: Write minimal implementation**

补充：
- 页面访问地址
- 页面功能说明
- 粘贴与导入日志的使用方式

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_web_page.py::test_readme_contains_web_usage -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md tests/test_web_page.py
git commit -m "docs: add web toolbench usage guide"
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

如出现回归，仅修复当前 Web 接入引入的问题，不扩展范围。

**Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest -q`
Expected: PASS

**Step 5: Commit**

```bash
git add .
git commit -m "test: verify web toolbench integration"
```
