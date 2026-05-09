# 电检log解析 Agent Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 基于 LangChain 与本地 LLM 实现一个接收原始日志文本、输出结构化分析结果的电检log解析 API 服务。

**Architecture:** 使用 FastAPI 暴露单一分析接口，业务核心由 `LogAnalyzeAgent` 负责组装提示词、内置知识库和原始日志，再通过 LangChain 调用本地模型。输出以结构化 JSON 为主，失败时执行一次格式修复并统一返回错误码。

**Tech Stack:** Python 3.11+, FastAPI, Pydantic, LangChain, PyYAML, pytest, httpx

---

### Task 1: 初始化项目骨架与依赖

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `.env.example`
- Create: `app/main.py`
- Create: `app/__init__.py`
- Create: `app/api/__init__.py`
- Create: `app/api/v1/__init__.py`
- Create: `app/core/__init__.py`
- Create: `app/schemas/__init__.py`
- Create: `app/services/__init__.py`
- Create: `app/llm/__init__.py`
- Create: `app/prompts/__init__.py`
- Create: `app/knowledge/__init__.py`
- Create: `config/settings.yaml`
- Create: `prompts/eol_log_analyzer_system.txt`
- Test: `tests/test_config.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_project_scaffold_files_exist():
    required = [
        "pyproject.toml",
        "config/settings.yaml",
        "prompts/eol_log_analyzer_system.txt",
        "app/main.py",
    ]
    for path in required:
        assert Path(path).exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py::test_project_scaffold_files_exist -v`
Expected: FAIL because scaffold files do not exist yet

**Step 3: Write minimal implementation**

创建最小项目目录、依赖定义、默认配置文件、提示词文件和 FastAPI 入口文件，确保测试只验证骨架是否就位。

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py::test_project_scaffold_files_exist -v`
Expected: PASS

**Step 5: Commit**

```bash
git add pyproject.toml README.md .env.example app config prompts tests
git commit -m "feat: scaffold log analyzer service"
```

### Task 2: 实现配置加载

**Files:**
- Modify: `app/core/config.py`
- Modify: `config/settings.yaml`
- Test: `tests/test_config.py`

**Step 1: Write the failing test**

```python
from app.core.config import load_settings


def test_load_settings_reads_yaml_values():
    settings = load_settings()
    assert settings.llm.provider == "openai_compatible"
    assert settings.agent.system_prompt_path.endswith("eol_log_analyzer_system.txt")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py::test_load_settings_reads_yaml_values -v`
Expected: FAIL because `load_settings` is not implemented

**Step 3: Write minimal implementation**

实现：
- Pydantic settings 模型
- YAML 文件读取
- `.env` 中 `LLM_API_KEY` 注入
- 基础配置校验

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py::test_load_settings_reads_yaml_values -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/core/config.py config/settings.yaml tests/test_config.py
git commit -m "feat: add application settings loader"
```

### Task 3: 实现提示词与知识库装配

**Files:**
- Create: `app/prompts/loader.py`
- Create: `app/knowledge/eol_calibration.py`
- Test: `tests/test_log_analyzer_agent.py`

**Step 1: Write the failing test**

```python
from app.prompts.loader import build_system_prompt


def test_build_system_prompt_includes_prompt_and_knowledge():
    prompt = build_system_prompt()
    assert "Profile" in prompt
    assert "进入标定模式" in prompt
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_log_analyzer_agent.py::test_build_system_prompt_includes_prompt_and_knowledge -v`
Expected: FAIL because prompt loader is not implemented

**Step 3: Write minimal implementation**

实现：
- 读取外部系统提示词文件
- 定义内置 EOL/UDS 知识库常量
- 拼接最终 system prompt

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_log_analyzer_agent.py::test_build_system_prompt_includes_prompt_and_knowledge -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/prompts/loader.py app/knowledge/eol_calibration.py tests/test_log_analyzer_agent.py
git commit -m "feat: add prompt and knowledge assembly"
```

### Task 4: 实现 LLM provider 工厂

**Files:**
- Create: `app/llm/providers.py`
- Create: `app/llm/factory.py`
- Test: `tests/test_log_analyzer_agent.py`

**Step 1: Write the failing test**

```python
from app.llm.factory import create_llm_client


def test_create_llm_client_supports_openai_compatible():
    client = create_llm_client()
    assert client is not None
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_log_analyzer_agent.py::test_create_llm_client_supports_openai_compatible -v`
Expected: FAIL because LLM factory is not implemented

**Step 3: Write minimal implementation**

实现：
- provider 枚举或简单分支
- 默认 `openai_compatible` 初始化逻辑
- 预留未来扩展 Ollama 的接口结构

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_log_analyzer_agent.py::test_create_llm_client_supports_openai_compatible -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/llm/providers.py app/llm/factory.py tests/test_log_analyzer_agent.py
git commit -m "feat: add llm client factory"
```

### Task 5: 定义请求响应模型

**Files:**
- Create: `app/schemas/analyze.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from pydantic import ValidationError

from app.schemas.analyze import AnalyzeRequest


def test_analyze_request_requires_log_text():
    try:
        AnalyzeRequest()
    except ValidationError:
        assert True
    else:
        assert False
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_api_analyze.py::test_analyze_request_requires_log_text -v`
Expected: FAIL because schema file does not exist

**Step 3: Write minimal implementation**

定义：
- `AnalyzeRequest`
- `MatchedFrame`
- `IssueItem`
- `AnalyzeResult`
- `AnalyzeResponse`
- `ErrorResponse`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_api_analyze.py::test_analyze_request_requires_log_text -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/schemas/analyze.py tests/test_api_analyze.py
git commit -m "feat: add analyze request and response schemas"
```

### Task 6: 实现日志分析服务主流程

**Files:**
- Create: `app/services/log_analyzer_agent.py`
- Test: `tests/test_log_analyzer_agent.py`

**Step 1: Write the failing test**

```python
from app.services.log_analyzer_agent import LogAnalyzeAgent


class FakeLLM:
    def invoke(self, _input):
        return """
        {
          "summary": "通信正常，已进入扩展模式",
          "process_category": "进入标定模式",
          "current_step": "进入扩展模式",
          "next_step": "执行工厂模式确认",
          "communication_status": "成功",
          "matched_frames": [],
          "issues": [],
          "suggestions": [],
          "raw_answer": "通信正常，已进入扩展模式"
        }
        """


def test_agent_returns_structured_result_from_llm_json():
    agent = LogAnalyzeAgent(llm=FakeLLM())
    result = agent.analyze(log_text="10 03\n50 03 00 32 00 C8", question=None)
    assert result.process_category == "进入标定模式"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_log_analyzer_agent.py::test_agent_returns_structured_result_from_llm_json -v`
Expected: FAIL because `LogAnalyzeAgent` is not implemented

**Step 3: Write minimal implementation**

实现：
- 构造 LangChain 输入
- 调用 LLM
- JSON 反序列化
- 映射为 `AnalyzeResult`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_log_analyzer_agent.py::test_agent_returns_structured_result_from_llm_json -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/services/log_analyzer_agent.py tests/test_log_analyzer_agent.py
git commit -m "feat: add core log analysis agent"
```

### Task 7: 实现结构化输出回退修复

**Files:**
- Modify: `app/services/log_analyzer_agent.py`
- Test: `tests/test_log_analyzer_agent.py`

**Step 1: Write the failing test**

```python
from app.services.log_analyzer_agent import LogAnalyzeAgent


class RetryLLM:
    def __init__(self):
        self.calls = 0

    def invoke(self, _input):
        self.calls += 1
        if self.calls == 1:
            return "通信正常，已进入扩展模式，下一步执行工厂模式确认"
        return """
        {
          "summary": "通信正常，已进入扩展模式",
          "process_category": "进入标定模式",
          "current_step": "进入扩展模式",
          "next_step": "执行工厂模式确认",
          "communication_status": "成功",
          "matched_frames": [],
          "issues": [],
          "suggestions": [],
          "raw_answer": "通信正常，已进入扩展模式，下一步执行工厂模式确认"
        }
        """


def test_agent_retries_when_first_output_is_not_json():
    llm = RetryLLM()
    agent = LogAnalyzeAgent(llm=llm)
    result = agent.analyze(log_text="10 03", question=None)
    assert result.current_step == "进入扩展模式"
    assert llm.calls == 2
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_log_analyzer_agent.py::test_agent_retries_when_first_output_is_not_json -v`
Expected: FAIL because retry/repair flow is not implemented

**Step 3: Write minimal implementation**

实现：
- 首次输出解析失败时进入一次格式修复调用
- 第二次仍失败则抛出领域异常

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_log_analyzer_agent.py::test_agent_retries_when_first_output_is_not_json -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/services/log_analyzer_agent.py tests/test_log_analyzer_agent.py
git commit -m "feat: add model output repair flow"
```

### Task 8: 实现 API 路由

**Files:**
- Create: `app/api/v1/analyze.py`
- Modify: `app/main.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_post_analyze_returns_success_response():
    client = TestClient(app)
    response = client.post(
        "/api/v1/analyze",
        json={"log_text": "10 03\n50 03 00 32 00 C8"}
    )
    assert response.status_code == 200
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_api_analyze.py::test_post_analyze_returns_success_response -v`
Expected: FAIL because route is not mounted

**Step 3: Write minimal implementation**

实现：
- 路由注册
- 请求校验
- 服务调用
- `request_id` 生成
- 成功与错误响应封装

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_api_analyze.py::test_post_analyze_returns_success_response -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/api/v1/analyze.py app/main.py tests/test_api_analyze.py
git commit -m "feat: add analyze api endpoint"
```

### Task 9: 实现错误模型与异常映射

**Files:**
- Modify: `app/main.py`
- Modify: `app/services/log_analyzer_agent.py`
- Modify: `app/schemas/analyze.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_post_analyze_returns_422_when_log_text_missing():
    client = TestClient(app)
    response = client.post("/api/v1/analyze", json={"question": "帮我看下"})
    assert response.status_code == 422
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_api_analyze.py::test_post_analyze_returns_422_when_log_text_missing -v`
Expected: FAIL until request validation and exception mapping are complete

**Step 3: Write minimal implementation**

实现：
- 请求参数校验
- 领域异常到标准错误响应的映射
- `PROMPT_LOAD_FAILED / LLM_CALL_FAILED / MODEL_OUTPUT_INVALID` 的统一返回

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_api_analyze.py::test_post_analyze_returns_422_when_log_text_missing -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/main.py app/services/log_analyzer_agent.py app/schemas/analyze.py tests/test_api_analyze.py
git commit -m "feat: standardize analyze api error handling"
```

### Task 10: 完成联调文档与基础运行说明

**Files:**
- Modify: `README.md`
- Modify: `.env.example`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_readme_contains_run_instructions():
    content = Path("README.md").read_text(encoding="utf-8")
    assert "uvicorn app.main:app" in content
    assert "/api/v1/analyze" in content
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_api_analyze.py::test_readme_contains_run_instructions -v`
Expected: FAIL because README does not yet document usage

**Step 3: Write minimal implementation**

补充：
- 环境准备说明
- 配置说明
- 启动命令
- 接口示例
- 后续 Web 扩展方向

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_api_analyze.py::test_readme_contains_run_instructions -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md .env.example tests/test_api_analyze.py
git commit -m "docs: add run and api usage instructions"
```

### Task 11: 执行完整验证

**Files:**
- Test: `tests/test_config.py`
- Test: `tests/test_log_analyzer_agent.py`
- Test: `tests/test_api_analyze.py`

**Step 1: Write the failing test**

本任务不新增测试，执行全集测试作为回归验证。

**Step 2: Run test to verify baseline**

Run: `pytest -q`
Expected: 全部测试通过；若失败，定位并修复最小问题

**Step 3: Write minimal implementation**

如回归失败，仅修复阻断当前目标的最小问题，不扩展范围。

**Step 4: Run test to verify it passes**

Run: `pytest -q`
Expected: PASS

**Step 5: Commit**

```bash
git add .
git commit -m "test: verify log analyzer api baseline"
```
