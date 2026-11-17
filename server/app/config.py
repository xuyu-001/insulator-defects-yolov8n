from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


SERVER_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = SERVER_DIR.parent
DATA_DIR = SERVER_DIR / "data"

load_dotenv(SERVER_DIR / ".env")


def _default_data_dir() -> Path:
    return Path(os.getenv("DATA_DIR", str(DATA_DIR))).resolve()


def _as_tuple(value: str | None, default: str) -> tuple[str, ...]:
    raw = value if value is not None else default
    return tuple(item.strip() for item in raw.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Insulator Inspection API")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    data_dir: Path = _default_data_dir()
    database_url: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(_default_data_dir() / 'insulator.db').as_posix()}",
    )
    model_path: Path = Path(
        os.getenv(
            "MODEL_PATH",
            str(
                PROJECT_ROOT
                / "实验权重"
                / "CPLID-benchmark-v1"
                / "yolov8n-seed0"
                / "best.pt"
            ),
        )
    ).resolve()
    rescue_model_path: Path = Path(
        os.getenv(
            "RESCUE_MODEL_PATH",
            str(PROJECT_ROOT / "最终模型" / "yolov8n-final" / "best.pt"),
        )
    ).resolve()
    defect_model_path: Path = Path(
        os.getenv(
            "DEFECT_MODEL_PATH",
            str(SERVER_DIR / "models" / "insulator_defect_yolov8n.pt"),
        )
    ).resolve()
    device: str = os.getenv("DEVICE", "cpu")
    imgsz: int = int(os.getenv("IMGSZ", "640"))
    conf_threshold: float = float(os.getenv("CONF_THRESHOLD", "0.35"))
    iou_threshold: float = float(os.getenv("IOU_THRESHOLD", "0.45"))
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "200"))
    api_key: str | None = os.getenv("API_KEY")
    cors_origins: tuple[str, ...] = _as_tuple(os.getenv("CORS_ORIGINS"), "*")
    ui_mode: str = os.getenv("UI_MODE", "upload")
    defect_conf_threshold: float = float(os.getenv("DEFECT_CONF_THRESHOLD", "0.30"))
    insulator_display_threshold: float = float(os.getenv("INSULATOR_DISPLAY_THRESHOLD", "0.80"))
    defect_display_threshold: float = float(os.getenv("DEFECT_DISPLAY_THRESHOLD", "0.65"))

    @property
    def upload_dir(self) -> Path:
        return self.data_dir / "uploads"

    @property
    def annotated_dir(self) -> Path:
        return self.data_dir / "annotated"

    @property
    def batch_dir(self) -> Path:
        return self.data_dir / "batches"

    def ensure_directories(self) -> None:
        for path in (self.data_dir, self.upload_dir, self.annotated_dir, self.batch_dir):
            path.mkdir(parents=True, exist_ok=True)


settings = Settings()

