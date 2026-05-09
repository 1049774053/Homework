from app.schemas.analyze import AnalyzeResult
from app.services.log_analyzer_agent import LogAnalyzeAgent
from app.llm.factory import create_llm_client
from app.prompts.loader import build_system_prompt
import app.llm.factory as llm_factory


def test_build_system_prompt_includes_prompt_and_knowledge():
    prompt = build_system_prompt()
    assert "Profile" in prompt
    assert "进入标定模式" in prompt


def test_create_llm_client_supports_openai_compatible():
    client = create_llm_client()
    assert client is not None


def test_create_llm_client_uses_no_timeout_when_config_is_zero(monkeypatch):
    captured = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    class FakeSettings:
        class llm:
            provider = "openai_compatible"
            model = "demo-model"
            base_url = "http://127.0.0.1:11434/v1"
            api_key = ""
            temperature = 0
            timeout_seconds = 0

    monkeypatch.setattr(llm_factory, "ChatOpenAI", FakeChatOpenAI)
    monkeypatch.setattr(llm_factory, "load_settings", lambda: FakeSettings())
    create_llm_client()
    assert captured["timeout"] is None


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
    assert isinstance(result, AnalyzeResult)
    assert result.process_category == "进入标定模式"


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


class CompatibleChineseLLM:
    def invoke(self, _input):
        return """
        {
          "报文解析": {
            "发送命令": "10 03",
            "响应命令": "50 03 00 32 00 C8"
          },
          "知识库匹配": {
            "流程大类": "进入标定模式",
            "当前步骤": "进入扩展模式",
            "下一步": "工厂模式确认"
          },
          "执行状态": "成功",
          "流程跳转建议": "继续执行 27 01",
          "备注": "通信已建立"
        }
        """


def test_agent_normalizes_compatible_chinese_payload():
    agent = LogAnalyzeAgent(llm=CompatibleChineseLLM())
    result = agent.analyze(log_text="10 03\n50 03 00 32 00 C8", question=None)
    assert result.process_category == "进入标定模式"
    assert result.current_step == "进入扩展模式"
    assert result.next_step == "工厂模式确认"


class UnstableJsonLLM:
    def __init__(self):
        self.calls = 0

    def invoke(self, _input):
        self.calls += 1
        if self.calls == 1:
            return "当前日志显示已进入扩展模式，建议继续执行工厂模式确认。"
        return "```json\nnot valid json\n```"


def test_agent_falls_back_to_raw_answer_when_json_repair_still_fails():
    agent = LogAnalyzeAgent(llm=UnstableJsonLLM())
    result = agent.analyze(log_text="10 03\n50 03 00 32 00 C8", question=None)
    assert result.process_category == "未识别"
    assert "当前日志显示已进入扩展模式" in result.raw_answer


def test_agent_keeps_full_log_input_before_invocation():
    captured = {}

    class CaptureLLM:
        def invoke(self, messages):
            captured["user_prompt"] = messages[1]["content"]
            return """
            {
              "summary": "ok",
              "process_category": "未识别",
              "current_step": "未识别",
              "next_step": "请继续分析",
              "communication_status": "未知",
              "matched_frames": [],
              "issues": [],
              "suggestions": [],
              "raw_answer": "ok"
            }
            """

    long_log = ("10 03\n50 03 00 32 00 C8\n" * 5000).strip()
    agent = LogAnalyzeAgent(llm=CaptureLLM())
    agent.analyze(log_text=long_log, question=None)
    assert "日志过长，以下内容已截断" not in captured["user_prompt"]
    assert long_log in captured["user_prompt"]


class MarkdownLLM:
    def invoke(self, _input):
        return "## 分析结果\n- 已进入扩展模式"


def test_agent_can_return_markdown_text():
    agent = LogAnalyzeAgent(llm=MarkdownLLM())
    result = agent.analyze_markdown(log_text="10 03", question=None)
    assert "## 分析结果" in result
