from __future__ import annotations

from collections.abc import Callable
from threading import Thread

import markdown

from app.core.exceptions import AppError
from app.jobs.store import InMemoryAnalyzeJobStore
from app.services.log_analyzer_agent import LogAnalyzeAgent


def render_markdown_result(content: str) -> str:
    return markdown.markdown(
        content,
        extensions=["fenced_code", "tables"],
    )


def run_analyze_job(
    *,
    store: InMemoryAnalyzeJobStore,
    task_id: str,
    agent: LogAnalyzeAgent | None = None,
    agent_factory: Callable[[], LogAnalyzeAgent] | None = None,
    log_text: str,
    question: str | None,
) -> None:
    store.update_job(task_id, status="running")
    try:
        current_agent = agent or (agent_factory() if agent_factory is not None else LogAnalyzeAgent())
        result_markdown = current_agent.analyze_markdown(log_text=log_text, question=question)
        result_html = render_markdown_result(result_markdown)
        store.update_job(
            task_id,
            status="succeeded",
            result_markdown=result_markdown,
            result_html=result_html,
            error_code=None,
            error_message=None,
        )
    except AppError as exc:
        store.update_job(
            task_id,
            status="failed",
            error_code=exc.code,
            error_message=exc.message,
        )
    except Exception as exc:
        store.update_job(
            task_id,
            status="failed",
            error_code="UNEXPECTED_ERROR",
            error_message=str(exc),
        )


def launch_analyze_job(
    *,
    store: InMemoryAnalyzeJobStore,
    task_id: str,
    agent: LogAnalyzeAgent | None = None,
    agent_factory: Callable[[], LogAnalyzeAgent] | None = None,
    log_text: str,
    question: str | None,
) -> None:
    thread = Thread(
        target=run_analyze_job,
        kwargs={
            "store": store,
            "task_id": task_id,
            "agent": agent,
            "agent_factory": agent_factory,
            "log_text": log_text,
            "question": question,
        },
        daemon=True,
    )
    thread.start()
