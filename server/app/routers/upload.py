from __future__ import annotations

import mimetypes
from pathlib import Path

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from ..config import settings
from ..database import SessionLocal, get_db
from ..deps import AuthDep
from ..models import (
    BatchStatus,
    DetectionStatus,
    InspectionBatch,
    InspectionRecord,
    SourceType,
)
from ..schemas import BatchOut, BatchUploadResponse, RecordOut, UploadResponse
from ..services.jobs import process_batch, process_record
from ..utils.files import (
    code_prefix,
    extract_zip_images,
    file_url,
    is_image_name,
    is_zip_name,
    safe_filename,
    save_upload_file_limited,
)


router = APIRouter(prefix="/api/uploads", dependencies=[AuthDep], tags=["uploads"])


def _record_out(record: InspectionRecord) -> RecordOut:
    item = RecordOut.model_validate(record)
    item.original_url = file_url(record.original_path)
    item.annotated_url = file_url(record.annotated_path)
    return item


@router.post("/image", response_model=UploadResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    conf_threshold: float | None = Form(default=None),
    db: Session = Depends(get_db),
) -> UploadResponse:
    filename = safe_filename(file.filename)
    if not is_image_name(filename):
        raise HTTPException(status_code=400, detail="Only JPG, PNG, BMP and WebP images are accepted")

    record_code = code_prefix("IMG")
    destination = settings.upload_dir / f"{record_code}_{filename}"
    max_bytes = settings.max_upload_mb * 1024 * 1024
    try:
        size = save_upload_file_limited(file, destination, max_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc

    mime_type = file.content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    record = InspectionRecord(
        record_code=record_code,
        source_type=SourceType.manual,
        original_filename=filename,
        original_path=str(destination),
        mime_type=mime_type,
        file_size=size,
        detection_status=DetectionStatus.pending,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    background_tasks.add_task(process_record, record.id, conf_threshold)
    return UploadResponse(record=_record_out(record))


@router.post(
    "/zip",
    response_model=BatchUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def upload_zip(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    conf_threshold: float | None = Form(default=None),
    db: Session = Depends(get_db),
) -> BatchUploadResponse:
    filename = safe_filename(file.filename)
    if not is_zip_name(filename):
        raise HTTPException(status_code=400, detail="Only ZIP files are accepted")

    batch_code = code_prefix("BAT")
    batch_dir = settings.batch_dir / batch_code
    zip_destination = batch_dir / filename
    max_bytes = settings.max_upload_mb * 1024 * 1024
    try:
        save_upload_file_limited(file, zip_destination, max_bytes)
        extracted = extract_zip_images(zip_destination, batch_dir / "extracted")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"ZIP processing failed: {exc}") from exc

    if not extracted:
        raise HTTPException(status_code=400, detail="ZIP does not contain supported images")

    batch = InspectionBatch(
        batch_code=batch_code,
        source_type=SourceType.zip,
        original_filename=filename,
        status=BatchStatus.pending,
        total_images=len(extracted),
    )
    db.add(batch)
    db.flush()

    for path in extracted:
        record_code = code_prefix("IMG")
        record = InspectionRecord(
            record_code=record_code,
            batch_id=batch.id,
            source_type=SourceType.zip,
            original_filename=path.name,
            original_path=str(path),
            mime_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream",
            file_size=path.stat().st_size,
            detection_status=DetectionStatus.pending,
        )
        db.add(record)

    db.commit()
    db.refresh(batch)
    background_tasks.add_task(process_batch, batch.id, conf_threshold)
    return BatchUploadResponse(
        batch=BatchOut.model_validate(batch),
        record_count=batch.total_images,
    )


@router.get("/batches/{batch_id}", response_model=BatchOut)
def batch_status(batch_id: int, db: Session = Depends(get_db)) -> BatchOut:
    batch = db.get(InspectionBatch, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return BatchOut.model_validate(batch)

