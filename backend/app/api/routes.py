from fastapi import APIRouter, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from app.config import settings
from app.db.store import job_store
from app.models.schemas import (
    HealthResponse,
    JobListResponse,
    JobStats,
    JobStatus,
    RemoveBgOptions,
    SummaryStats,
)
from app.services.birefnet import birefnet_service
from app.services.pipeline import process_upload

router = APIRouter(prefix="/api")


@router.post("/model/load")
def load_model():
    try:
        birefnet_service.load()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {
        "model_loaded": True,
        "device": str(birefnet_service.device),
        "gpu_name": birefnet_service.gpu_name,
        "precision": birefnet_service.precision,
        "model_load_ms": birefnet_service.model_load_ms,
    }


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model_loaded=birefnet_service.loaded,
        model_id=settings.model_id,
        device=str(birefnet_service.device) if birefnet_service.loaded else settings.device,
        gpu_name=birefnet_service.gpu_name,
        precision=birefnet_service.precision if birefnet_service.loaded else settings.precision,
        details={
            "infer_size": settings.infer_size,
            "max_upload_mb": settings.max_upload_mb,
        },
    )


@router.post("/remove-bg", response_model=JobStats)
async def remove_bg(
    file: UploadFile = File(...),
    keep_original_size: bool = Form(True),
    background: str = Form("transparent"),
    infer_size: int | None = Form(None),
    x_session_id: str | None = Header(default=None),
    user_agent: str | None = Header(default=None),
) -> JobStats:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    data = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {settings.max_upload_mb}MB limit",
        )

    options = RemoveBgOptions(
        keep_original_size=keep_original_size,
        background=background,
        infer_size=infer_size,
    )
    return process_upload(
        data,
        file.filename or "upload.png",
        options,
        session_id=x_session_id,
        user_agent=user_agent,
    )


@router.get("/jobs", response_model=JobListResponse)
def list_jobs(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    status: JobStatus | None = None,
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
) -> JobListResponse:
    total, items = job_store.list_jobs(
        limit=limit,
        offset=offset,
        status=status,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )
    return JobListResponse(total=total, items=items)


@router.get("/jobs/{job_id}", response_model=JobStats)
def get_job(job_id: str) -> JobStats:
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/jobs/{job_id}/result")
def get_result(job_id: str):
    job = job_store.get(job_id)
    if not job or job.status != JobStatus.done:
        raise HTTPException(status_code=404, detail="Result not found")
    path = settings.outputs_dir / f"{job_id}.png"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Result file missing")
    name = (job.image.filename if job.image else "result") + "_nobg.png"
    return FileResponse(path, media_type="image/png", filename=name)


@router.get("/jobs/{job_id}/input")
def get_input(job_id: str):
    job = job_store.get(job_id)
    if not job or not job.image:
        raise HTTPException(status_code=404, detail="Input not found")
    matches = list(settings.inputs_dir.glob(f"{job_id}_*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Input file missing")
    path = matches[0]
    return FileResponse(path, filename=job.image.filename)


@router.get("/stats/summary", response_model=SummaryStats)
def stats_summary() -> SummaryStats:
    return job_store.summary()
