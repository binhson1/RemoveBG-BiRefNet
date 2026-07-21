from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    processing = "processing"
    done = "done"
    failed = "failed"


class RemoveBgOptions(BaseModel):
    keep_original_size: bool = True
    background: str = "transparent"  # transparent | #RRGGBB
    infer_size: Optional[int] = None


class ImageInfo(BaseModel):
    filename: str
    width: int
    height: int
    format: str
    size_bytes: int
    channels: str
    preprocess_width: Optional[int] = None
    preprocess_height: Optional[int] = None
    output_width: Optional[int] = None
    output_height: Optional[int] = None
    output_format: Optional[str] = None
    output_size_bytes: Optional[int] = None


class ModelInfo(BaseModel):
    model_name: str
    model_id: str
    device: str
    gpu_name: Optional[str] = None
    precision: str
    input_resolution: int
    batch_size: int = 1


class TimingStats(BaseModel):
    model_load_ms: Optional[float] = None
    preprocess_ms: float = 0
    inference_ms: float = 0
    postprocess_ms: float = 0
    total_ms: float = 0
    throughput_mpps: Optional[float] = None


class MemoryStats(BaseModel):
    peak_gpu_mb: Optional[float] = None
    peak_ram_mb: Optional[float] = None


class QualityStats(BaseModel):
    mask_coverage_pct: float = 0
    mean_alpha: float = 0
    soft_edge_ratio_pct: float = 0
    has_alpha_matting: bool = True


class JobStats(BaseModel):
    job_id: str
    status: JobStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    error_message: Optional[str] = None
    image: Optional[ImageInfo] = None
    model: Optional[ModelInfo] = None
    timing: Optional[TimingStats] = None
    memory: Optional[MemoryStats] = None
    quality: Optional[QualityStats] = None
    session_id: Optional[str] = None
    user_agent: Optional[str] = None
    options: Optional[RemoveBgOptions] = None
    input_url: Optional[str] = None
    result_url: Optional[str] = None


class JobListResponse(BaseModel):
    total: int
    items: list[JobStats]


class SummaryStats(BaseModel):
    total_jobs: int
    success_count: int
    failed_count: int
    success_rate: float
    avg_latency_ms: float
    avg_inference_ms: float
    avg_mask_coverage_pct: float
    total_images_processed: int
    device_usage: dict[str, int] = Field(default_factory=dict)
    recent_jobs: list[JobStats] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_id: str
    device: str
    gpu_name: Optional[str] = None
    precision: str
    details: dict[str, Any] = Field(default_factory=dict)
