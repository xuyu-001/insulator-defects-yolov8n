from __future__ import annotations

import shutil
import uuid
import zipfile
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

from fastapi import UploadFile

from ..config import settings


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ZIP_EXTENSIONS = {".zip"}


def code_prefix(prefix: str) -> str:
    return f"{prefix}-{datetime.now():%Y%m%d}-{uuid.uuid4().hex[:10].upper()}"


def safe_filename(filename: str | None) -> str:
    if not filename:
        return ""
    return Path(filename).name.replace("\x00", "").strip() or "upload.bin"


def is_image_name(filename: str) -> bool:
    return Path(filename).suffix.lower() in IMAGE_EXTENSIONS


def is_zip_name(filename: str) -> bool:
    return Path(filename).suffix.lower() in ZIP_EXTENSIONS


def save_upload_file(upload: UploadFile, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as out:
        shutil.copyfileobj(upload.file, out, length=1024 * 1024)


def save_upload_file_limited(
    upload: UploadFile,
    destination: Path,
    max_bytes: int,
) -> int:
    destination.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with destination.open("wb") as out:
        while True:
            chunk = upload.file.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError("file is too large")
            out.write(chunk)
    return total


def save_bytes(stream: BinaryIO, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as out:
        shutil.copyfileobj(stream, out, length=1024 * 1024)


def extract_zip_images(zip_path: Path, destination: Path) -> list[Path]:
    """Extract image files from a ZIP while preventing zip-slip attacks."""

    destination.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    destination_resolved = destination.resolve()

    with zipfile.ZipFile(zip_path, "r") as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            member_name = safe_filename(info.filename)
            if not member_name or not is_image_name(member_name):
                continue

            raw = Path(info.filename)
            if raw.is_absolute() or ".." in raw.parts:
                continue

            target = (destination / raw).resolve()
            if not target.is_relative_to(destination_resolved):
                continue

            # Prefix collisions with a short unique suffix.
            if target.exists():
                target = target.with_name(f"{target.stem}-{uuid.uuid4().hex[:6]}{target.suffix}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info, "r") as src, target.open("wb") as out:
                shutil.copyfileobj(src, out, length=1024 * 1024)
            extracted.append(target)

    return sorted(extracted)


def file_url(path: str | None) -> str | None:
    if not path:
        return None
    try:
        relative = Path(path).resolve().relative_to(settings.data_dir.resolve())
        return f"/files/{relative.as_posix()}"
    except ValueError:
        return None

