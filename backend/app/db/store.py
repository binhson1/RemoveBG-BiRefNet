import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Optional

from app.config import settings
from app.models.schemas import JobStats, JobStatus, SummaryStats


def _serialize(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    return obj


class JobStore:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = str(db_path or settings.db_path)
        self._init_db()

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    finished_at TEXT,
                    error_message TEXT,
                    payload TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at DESC)"
            )

    def upsert(self, job: JobStats) -> JobStats:
        payload = json.dumps(job.model_dump(mode="json"))
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO jobs (job_id, status, created_at, started_at, finished_at, error_message, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    status=excluded.status,
                    started_at=excluded.started_at,
                    finished_at=excluded.finished_at,
                    error_message=excluded.error_message,
                    payload=excluded.payload
                """,
                (
                    job.job_id,
                    job.status.value,
                    job.created_at.isoformat(),
                    job.started_at.isoformat() if job.started_at else None,
                    job.finished_at.isoformat() if job.finished_at else None,
                    job.error_message,
                    payload,
                ),
            )
        # also write json sidecar for easy inspection
        path = settings.metadata_dir / f"{job.job_id}.json"
        path.write_text(payload, encoding="utf-8")
        return job

    def get(self, job_id: str) -> Optional[JobStats]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT payload FROM jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
        if not row:
            return None
        return JobStats.model_validate_json(row["payload"])

    def list_jobs(
        self,
        limit: int = 50,
        offset: int = 0,
        status: Optional[JobStatus] = None,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
    ) -> tuple[int, list[JobStats]]:
        where = ""
        params: list[Any] = []
        if status:
            where = "WHERE status = ?"
            params.append(status.value)

        allowed_sort = {"created_at", "status"}
        sort_col = sort_by if sort_by in allowed_sort else "created_at"
        direction = "ASC" if sort_dir.lower() == "asc" else "DESC"

        with self._conn() as conn:
            total = conn.execute(
                f"SELECT COUNT(*) AS c FROM jobs {where}", params
            ).fetchone()["c"]
            rows = conn.execute(
                f"""
                SELECT payload FROM jobs
                {where}
                ORDER BY {sort_col} {direction}
                LIMIT ? OFFSET ?
                """,
                [*params, limit, offset],
            ).fetchall()

        items = [JobStats.model_validate_json(r["payload"]) for r in rows]

        if sort_by == "latency":
            items.sort(
                key=lambda j: (j.timing.total_ms if j.timing else 0),
                reverse=(sort_dir.lower() == "desc"),
            )
        elif sort_by == "size":
            items.sort(
                key=lambda j: (j.image.size_bytes if j.image else 0),
                reverse=(sort_dir.lower() == "desc"),
            )

        return total, items

    def summary(self) -> SummaryStats:
        with self._conn() as conn:
            rows = conn.execute("SELECT payload FROM jobs").fetchall()

        jobs = [JobStats.model_validate_json(r["payload"]) for r in rows]
        success = [j for j in jobs if j.status == JobStatus.done]
        failed = [j for j in jobs if j.status == JobStatus.failed]

        latencies = [j.timing.total_ms for j in success if j.timing]
        inferences = [j.timing.inference_ms for j in success if j.timing]
        coverages = [j.quality.mask_coverage_pct for j in success if j.quality]

        device_usage: dict[str, int] = {}
        for j in success:
            if j.model:
                device_usage[j.model.device] = device_usage.get(j.model.device, 0) + 1

        recent = sorted(jobs, key=lambda j: j.created_at, reverse=True)[:8]

        return SummaryStats(
            total_jobs=len(jobs),
            success_count=len(success),
            failed_count=len(failed),
            success_rate=(len(success) / len(jobs) * 100) if jobs else 0.0,
            avg_latency_ms=(sum(latencies) / len(latencies)) if latencies else 0.0,
            avg_inference_ms=(sum(inferences) / len(inferences)) if inferences else 0.0,
            avg_mask_coverage_pct=(sum(coverages) / len(coverages)) if coverages else 0.0,
            total_images_processed=len(success),
            device_usage=device_usage,
            recent_jobs=recent,
        )


job_store = JobStore()
