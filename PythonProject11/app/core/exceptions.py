class AppError(Exception):
    code = "APP_ERROR"
    message = "应用异常"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)
        self.message = message or self.message


class PromptLoadError(AppError):
    code = "PROMPT_LOAD_FAILED"
    message = "提示词加载失败"


class LLMCallError(AppError):
    code = "LLM_CALL_FAILED"
    message = "本地模型调用失败"


class ModelOutputError(AppError):
    code = "MODEL_OUTPUT_INVALID"
    message = "模型输出结构无效"
