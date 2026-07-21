from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "RemoveBG BiRefNet"
    model_id: str = "ZhengPeng7/BiRefNet"
    device: str = "auto"  # auto | cuda | cpu
    precision: str = "fp16"  # fp16 | fp32
    max_upload_mb: int = 25
    infer_size: int = 1024
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    eager_load_model: bool = False

    project_root: Path = Path(__file__).resolve().parents[2]
    outputs_dir: Path = project_root / "outputs"
    inputs_dir: Path = project_root / "inputs"
    metadata_dir: Path = project_root / "metadata"
    db_path: Path = project_root / "metadata" / "jobs.db"


settings = Settings()
settings.outputs_dir.mkdir(parents=True, exist_ok=True)
settings.inputs_dir.mkdir(parents=True, exist_ok=True)
settings.metadata_dir.mkdir(parents=True, exist_ok=True)
