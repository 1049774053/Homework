from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock
from uuid import uuid4


@dataclass
class AnalyzeJob:
    task_id: str
    status: str
    result_markdown: str | None = None
    result_html: str | None = None
    error_code: str | None = None
    error_message: str | None = None


class InMemoryAnalyzeJobStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._jobs: dict[str, AnalyzeJob] = {}

    def create_job(self) -> AnalyzeJob:
        job = AnalyzeJob(task_id=str(uuid4()), status="pending")
        with self._lock:
            self._jobs[job.task_id] = job
        return job

    def get_job(self, task_id: str) -> AnalyzeJob | None:
        with self._lock:
            return self._jobs.get(task_id)

    def update_job(self, task_id: str, **changes) -> AnalyzeJob | None:
        with self._lock:
            job = self._jobs.get(task_id)
            if job is None:
                return None
            for key, value in changes.items():
                setattr(job, key, value)
            return job
