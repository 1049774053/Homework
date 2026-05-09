from __future__ import annotations

import json

from app.core.exceptions import LLMCallError, ModelOutputError, PromptLoadError
from app.llm.factory import create_llm_client
from app.prompts.loader import build_system_prompt
from app.schemas.analyze import AnalyzeResult


class LogAnalyzeAgent:
    def __init__(self, llm=None) -> None:
        self.llm = llm or create_llm_client()

    def analyze(self, log_text: str, question: str | None) -> AnalyzeResult:
        try:
            system_prompt = build_system_prompt()
        except OSError as exc:
            raise PromptLoadError() from exc
        user_prompt = self._build_user_prompt(log_text=log_text, question=question)
        try:
            content = self._invoke(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception as exc:
            raise LLMCallError() from exc

        try:
            payload = self._parse_payload(content)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            return self._build_fallback_result(content)
        normalized_payload = self._normalize_payload(payload)
        try:
            return AnalyzeResult.model_validate(normalized_payload)
        except Exception as exc:
            fallback = self._build_compatible_fallback(normalized_payload, content)
            try:
                return AnalyzeResult.model_validate(fallback)
            except Exception:
                raise ModelOutputError() from exc

    def analyze_markdown(self, log_text: str, question: str | None) -> str:
        try:
            system_prompt = build_system_prompt()
        except OSError as exc:
            raise PromptLoadError() from exc

        user_prompt = "\n".join(
            [
                "请基于内置知识库分析以下原始日志。",
                f"用户问题：{question or '未提供'}",
                "原始日志：",
                log_text,
                "请直接返回 Markdown 分析结果，包含结论、关键报文、流程判断和建议。",
            ]
        )
        try:
            return self._invoke(system_prompt=system_prompt, user_prompt=user_prompt)
        except Exception as exc:
            raise LLMCallError() from exc

    @staticmethod
    def _build_user_prompt(log_text: str, question: str | None) -> str:
        prompt_parts = [
            "请基于内置知识库分析以下原始日志。",
            f"用户问题：{question or '未提供'}",
            "原始日志：",
            log_text,
            "请严格输出 JSON。",
        ]
        return "\n".join(prompt_parts)

    def _invoke(self, system_prompt: str, user_prompt: str) -> str:
        response = self.llm.invoke(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )
        return self._extract_content(response)

    def _parse_payload(self, content: str) -> dict:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            repaired_content = self._repair_output(content)
            return json.loads(repaired_content)

    def _repair_output(self, invalid_content: str) -> str:
        repair_prompt = "\n".join(
            [
                "请将以下分析结果整理为合法 JSON。",
                "必须包含字段：summary, process_category, current_step, next_step, communication_status, matched_frames, issues, suggestions, raw_answer。",
                "原始分析：",
                invalid_content,
            ]
        )
        return self._invoke(
            system_prompt="你是一个 JSON 格式修复助手，只输出合法 JSON。",
            user_prompt=repair_prompt,
        )

    @staticmethod
    def _build_fallback_result(raw_answer: str) -> AnalyzeResult:
        return AnalyzeResult(
            summary="模型未稳定返回结构化结果，已回退为原始分析文本。",
            process_category="未识别",
            current_step="未识别",
            next_step="请缩短日志范围或重试",
            communication_status="未知",
            matched_frames=[],
            issues=[],
            suggestions=["缩短日志范围后重试", "检查提示词或模型输出格式稳定性"],
            raw_answer=raw_answer,
        )

    @staticmethod
    def _build_compatible_fallback(payload: dict, raw_answer: str) -> dict:
        fallback = {
            "summary": payload.get("summary", "模型返回了兼容结构结果。"),
            "process_category": payload.get("process_category", "未识别"),
            "current_step": payload.get("current_step", "未识别"),
            "next_step": payload.get("next_step", "请结合原始分析继续判断"),
            "communication_status": payload.get("communication_status", "未知"),
            "matched_frames": payload.get("matched_frames", []),
            "issues": payload.get("issues", []),
            "suggestions": payload.get("suggestions", []),
            "raw_answer": payload.get("raw_answer", raw_answer),
        }
        return fallback

    @staticmethod
    def _normalize_payload(payload: dict) -> dict:
        expected_keys = {
            "summary",
            "process_category",
            "current_step",
            "next_step",
            "communication_status",
            "matched_frames",
            "issues",
            "suggestions",
            "raw_answer",
        }
        if expected_keys.issubset(payload.keys()):
            return payload

        report = payload.get("报文解析", {})
        knowledge = payload.get("知识库匹配", {})
        frames = []

        request_hex = report.get("发送命令")
        response_hex = report.get("响应命令")
        if request_hex:
            frames.append({"hex": request_hex, "type": "request", "meaning": "模型识别的发送命令"})
        if response_hex:
            frames.append({"hex": response_hex, "type": "response", "meaning": "模型识别的响应命令"})

        summary = payload.get("备注") or payload.get("流程跳转建议") or "模型已返回兼容结构结果。"
        next_step = knowledge.get("下一步") or payload.get("流程跳转建议") or "请结合完整日志继续判断"
        raw_answer = json.dumps(payload, ensure_ascii=False, indent=2)

        return {
            "summary": summary,
            "process_category": knowledge.get("流程大类", "未识别"),
            "current_step": knowledge.get("当前步骤", "未识别"),
            "next_step": next_step,
            "communication_status": payload.get("执行状态", "未知"),
            "matched_frames": frames,
            "issues": [],
            "suggestions": [payload.get("流程跳转建议")] if payload.get("流程跳转建议") else [],
            "raw_answer": raw_answer,
        }

    @staticmethod
    def _extract_content(response) -> str:
        if isinstance(response, str):
            return response
        if hasattr(response, "content"):
            return response.content
        raise TypeError("Unsupported LLM response type.")
