"""Image helpers and job orchestration."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from PIL import Image

from app.config import settings
from app.db.store import job_store
from app.models.schemas import (
    ImageInfo,
    JobStats,
    JobStatus,
    RemoveBgOptions,
)
from app.services.birefnet import birefnet_service


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def detect_channels(img: Image.Image) -> str:
    mode = img.mode
    mapping = {
        "L": "L",
        "RGB": "RGB",
        "RGBA": "RGBA",
        "CMYK": "CMYK",
        "P": "P",
    }
    return mapping.get(mode, mode)


def process_upload(
    file_bytes: bytes,
    filename: str,
    options: RemoveBgOptions,
    *,
    session_id: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> JobStats:
    job_id = str(uuid.uuid4())
    created = utcnow()

    job = JobStats(
        job_id=job_id,
        status=JobStatus.processing,
        created_at=created,
        started_at=created,
        session_id=session_id,
        user_agent=user_agent,
        options=options,
    )
    job_store.upsert(job)

    input_path = settings.inputs_dir / f"{job_id}_{Path(filename).name}"
    try:
        input_path.write_bytes(file_bytes)
        with Image.open(input_path) as img:
            img.load()
            src = img.copy()

        image_info = ImageInfo(
            filename=filename,
            width=src.width,
            height=src.height,
            format=src.format or Path(filename).suffix.lstrip(".").upper() or "UNKNOWN",
            size_bytes=len(file_bytes),
            channels=detect_channels(src),
        )
        job.image = image_info
        job.input_url = f"/api/jobs/{job_id}/input"
        job_store.upsert(job)

        result = birefnet_service.remove_background(
            src,
            infer_size=options.infer_size,
            keep_original_size=options.keep_original_size,
            background=options.background,
        )

        out_name = f"{job_id}.png"
        out_path = settings.outputs_dir / out_name
        result.image.save(out_path, format="PNG")
        out_size = out_path.stat().st_size

        image_info.preprocess_width = result.preprocess_size[0]
        image_info.preprocess_height = result.preprocess_size[1]
        image_info.output_width = result.image.width
        image_info.output_height = result.image.height
        image_info.output_format = "PNG"
        image_info.output_size_bytes = out_size

        job.image = image_info
        job.model = result.model
        job.timing = result.timing
        job.memory = result.memory
        job.quality = result.quality
        job.status = JobStatus.done
        job.finished_at = utcnow()
        job.result_url = f"/api/jobs/{job_id}/result"
        job_store.upsert(job)
        return job

    except Exception as exc:  # noqa: BLE001
        job.status = JobStatus.failed
        job.error_message = str(exc)
        job.finished_at = utcnow()
        job_store.upsert(job)
        return job
