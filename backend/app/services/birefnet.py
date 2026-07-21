"""BiRefNet background removal service."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional

import numpy as np
import psutil
import torch
from PIL import Image
from torchvision import transforms

from app.config import settings
from app.models.schemas import (
    MemoryStats,
    ModelInfo,
    QualityStats,
    TimingStats,
)


@dataclass
class RemovalResult:
    image: Image.Image
    model: ModelInfo
    timing: TimingStats
    memory: MemoryStats
    quality: QualityStats
    preprocess_size: tuple[int, int]


class BiRefNetService:
    def __init__(self) -> None:
        self.model = None
        self.device: torch.device = torch.device("cpu")
        self.gpu_name: Optional[str] = None
        self.precision: str = "fp32"
        self.model_load_ms: Optional[float] = None
        self._loaded = False

    @property
    def loaded(self) -> bool:
        return self._loaded

    def _resolve_device(self) -> torch.device:
        pref = settings.device.lower()
        if pref == "cpu":
            return torch.device("cpu")
        if pref == "cuda":
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA requested but not available")
            return torch.device("cuda")
        # auto
        if torch.cuda.is_available():
            return torch.device("cuda")
        return torch.device("cpu")

    def load(self) -> None:
        if self._loaded:
            return

        t0 = time.perf_counter()
        self.device = self._resolve_device()
        self.precision = (
            "fp16"
            if settings.precision == "fp16" and self.device.type == "cuda"
            else "fp32"
        )

        if self.device.type == "cuda":
            self.gpu_name = torch.cuda.get_device_name(0)

        from transformers import AutoModelForImageSegmentation

        # Keep weights in fp32 — BiRefNet .half() causes
        # "Input type (float) and bias type (c10::Half)" mismatches.
        # Use autocast during inference when precision=fp16.
        model = AutoModelForImageSegmentation.from_pretrained(
            settings.model_id,
            trust_remote_code=True,
            torch_dtype=torch.float32,
        )
        model.to(self.device)
        model.eval()

        self.model = model
        self.model_load_ms = (time.perf_counter() - t0) * 1000
        self._loaded = True

    def _transform(self, size: int) -> transforms.Compose:
        return transforms.Compose(
            [
                transforms.Resize((size, size)),
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ]
        )

    @torch.inference_mode()
    def remove_background(
        self,
        image: Image.Image,
        *,
        infer_size: Optional[int] = None,
        keep_original_size: bool = True,
        background: str = "transparent",
    ) -> RemovalResult:
        if not self._loaded:
            self.load()

        assert self.model is not None

        process = psutil.Process()
        ram_before = process.memory_info().rss / (1024 * 1024)
        gpu_peak = None
        if self.device.type == "cuda":
            torch.cuda.reset_peak_memory_stats()
            torch.cuda.empty_cache()

        rgb = image.convert("RGB")
        orig_w, orig_h = rgb.size
        size = infer_size or settings.infer_size

        t_pre = time.perf_counter()
        tensor = self._transform(size)(rgb).unsqueeze(0).to(
            self.device, dtype=torch.float32
        )
        preprocess_ms = (time.perf_counter() - t_pre) * 1000

        t_inf = time.perf_counter()
        use_autocast = self.precision == "fp16" and self.device.type == "cuda"
        with torch.autocast(
            device_type=self.device.type,
            dtype=torch.float16,
            enabled=use_autocast,
        ):
            outputs = self.model(tensor)
        # BiRefNet returns list of preds; last is refined mask
        pred = outputs[-1].sigmoid() if isinstance(outputs, (list, tuple)) else outputs.sigmoid()
        if self.device.type == "cuda":
            torch.cuda.synchronize()
        inference_ms = (time.perf_counter() - t_inf) * 1000

        t_post = time.perf_counter()
        mask = pred[0].squeeze().float().cpu().numpy()
        mask_img = Image.fromarray((mask * 255).astype(np.uint8))
        if keep_original_size:
            mask_img = mask_img.resize((orig_w, orig_h), Image.Resampling.BILINEAR)
            out_w, out_h = orig_w, orig_h
            base = rgb
        else:
            base = rgb.resize((size, size), Image.Resampling.LANCZOS)
            out_w, out_h = size, size

        mask_arr = np.array(mask_img).astype(np.float32) / 255.0
        rgba = np.dstack([np.array(base), (mask_arr * 255).astype(np.uint8)])

        if background.lower() != "transparent" and background.startswith("#"):
            hex_color = background.lstrip("#")
            if len(hex_color) == 6:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                alpha = mask_arr[..., None]
                bg = np.array([r, g, b], dtype=np.float32)
                fg = np.array(base).astype(np.float32)
                composed = fg * alpha + bg * (1 - alpha)
                result = Image.fromarray(composed.astype(np.uint8), mode="RGB")
            else:
                result = Image.fromarray(rgba, mode="RGBA")
        else:
            result = Image.fromarray(rgba, mode="RGBA")

        postprocess_ms = (time.perf_counter() - t_post) * 1000
        total_ms = preprocess_ms + inference_ms + postprocess_ms
        megapixels = (out_w * out_h) / 1_000_000
        throughput = megapixels / (inference_ms / 1000) if inference_ms > 0 else None

        if self.device.type == "cuda":
            gpu_peak = torch.cuda.max_memory_allocated() / (1024 * 1024)
        ram_after = process.memory_info().rss / (1024 * 1024)

        flat = mask_arr.flatten()
        coverage = float((flat > 0.5).mean() * 100)
        soft = float(((flat > 0.05) & (flat < 0.95)).mean() * 100)
        mean_alpha = float(flat.mean())

        return RemovalResult(
            image=result,
            model=ModelInfo(
                model_name="BiRefNet",
                model_id=settings.model_id,
                device=str(self.device),
                gpu_name=self.gpu_name,
                precision=self.precision,
                input_resolution=size,
                batch_size=1,
            ),
            timing=TimingStats(
                model_load_ms=self.model_load_ms,
                preprocess_ms=round(preprocess_ms, 2),
                inference_ms=round(inference_ms, 2),
                postprocess_ms=round(postprocess_ms, 2),
                total_ms=round(total_ms, 2),
                throughput_mpps=round(throughput, 3) if throughput else None,
            ),
            memory=MemoryStats(
                peak_gpu_mb=round(gpu_peak, 2) if gpu_peak is not None else None,
                peak_ram_mb=round(max(ram_before, ram_after), 2),
            ),
            quality=QualityStats(
                mask_coverage_pct=round(coverage, 2),
                mean_alpha=round(mean_alpha, 4),
                soft_edge_ratio_pct=round(soft, 2),
                has_alpha_matting=True,
            ),
            preprocess_size=(size, size),
        )


birefnet_service = BiRefNetService()
