from __future__ import annotations

import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from PIL import Image, ImageDraw
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import AuthDep
from ..models import (
    Detection,
    DetectionStatus,
    InspectionRecord,
    RepairStatus,
    ReviewStatus,
    SourceType,
)
from ..schemas import DetectionOut, RecordOut, RecordPage, SummaryOut
from ..services.visibility import is_visible_detection
from ..utils.files import file_url


router = APIRouter(prefix="/api", dependencies=[AuthDep], tags=["records"])


def _record_out(record: InspectionRecord) -> RecordOut:
    item = RecordOut.model_validate(record)
    item.original_url = file_url(record.original_path)
    item.annotated_url = file_url(record.annotated_path)
    return item


@router.get("/records", response_model=RecordPage)
def list_records(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=200),
    source: SourceType | None = None,
    detection_status: DetectionStatus | None = None,
    review_status: ReviewStatus | None = None,
    repair_status: RepairStatus | None = None,
    alert_required: bool | None = None,
    batch_id: int | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
) -> RecordPage:
    stmt = select(InspectionRecord)
    filters = []
    if source is not None:
        filters.append(InspectionRecord.source_type == source)
    if detection_status is not None:
        filters.append(InspectionRecord.detection_status == detection_status)
    if review_status is not None:
        filters.append(InspectionRecord.review_status == review_status)
    if repair_status is not None:
        filters.append(InspectionRecord.repair_status == repair_status)
    if alert_required is not None:
        filters.append(InspectionRecord.alert_required == alert_required)
    if batch_id is not None:
        filters.append(InspectionRecord.batch_id == batch_id)
    if q:
        filters.append(
            or_(
                InspectionRecord.record_code.ilike(f"%{q}%"),
                InspectionRecord.original_filename.ilike(f"%{q}%"),
            )
        )
    if filters:
        stmt = stmt.where(*filters)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    records = db.scalars(
        stmt.order_by(InspectionRecord.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).all()
    return RecordPage(
        total=total,
        page=page,
        size=size,
        items=[_record_out(record) for record in records],
    )


@router.get("/records/{record_id}")
def get_record(
    record_id: int,
    include_low: bool = False,
    db: Session = Depends(get_db),
) -> dict:
    record = db.get(InspectionRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    detections = db.scalars(
        select(Detection).where(Detection.record_id == record_id).order_by(Detection.id)
    ).all()
    all_detections = detections
    if not include_low:
        detections = [
            item for item in detections if is_visible_detection(
                {
                    "condition": item.condition,
                    "confidence": item.confidence,
                }
            )
        ]
    hidden_count = sum(
        1 for item in all_detections if not is_visible_detection(
            {
                "condition": item.condition,
                "confidence": item.confidence,
            }
        )
    )
    return {
        "record": _record_out(record),
        "detections": [DetectionOut.model_validate(item) for item in detections],
        "hidden_detection_count": hidden_count,
    }


@router.get("/records/{record_id}/detections", response_model=list[DetectionOut])
def record_detections(
    record_id: int,
    include_low: bool = False,
    db: Session = Depends(get_db),
) -> list[DetectionOut]:
    record = db.get(InspectionRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    detections = db.scalars(
        select(Detection).where(Detection.record_id == record_id).order_by(Detection.id)
    ).all()
    if not include_low:
        detections = [
            item for item in detections if is_visible_detection(
                {
                    "condition": item.condition,
                    "confidence": item.confidence,
                }
            )
        ]
    return [DetectionOut.model_validate(item) for item in detections]


@router.get("/records/{record_id}/annotated-low")
def record_annotated_low(record_id: int, db: Session = Depends(get_db)) -> Response:
    record = db.get(InspectionRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    if not record.original_path:
        raise HTTPException(status_code=404, detail="Original image not found")

    detections = db.scalars(
        select(Detection).where(Detection.record_id == record_id).order_by(Detection.id)
    ).all()
    low = [
        item for item in detections
        if not is_visible_detection(
            {
                "condition": item.condition,
                "confidence": item.confidence,
            }
        )
    ]

    try:
        image = Image.open(record.original_path).convert("RGB")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Unable to open original image: {exc}") from exc

    draw = ImageDraw.Draw(image)
    for item in low:
        box = (item.x1, item.y1, item.x2, item.y2)
        draw.rectangle(box, outline=(255, 82, 82), width=3)
        draw.text(
            (max(0, item.x1), max(0, item.y1 - 16)),
            f"{item.condition} {item.confidence:.2f}",
            fill=(255, 82, 82),
        )

    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    return Response(
        content=buffer.getvalue(),
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store"},
    )


@router.get("/summary", response_model=SummaryOut)
def summary(db: Session = Depends(get_db)) -> SummaryOut:
    return SummaryOut(
        total_records=db.scalar(select(func.count(InspectionRecord.id))) or 0,
        pending_detection=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.detection_status.in_(
                    [DetectionStatus.pending, DetectionStatus.processing]
                )
            )
        )
        or 0,
        failed_detection=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.detection_status == DetectionStatus.failed
            )
        )
        or 0,
        needs_review=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.review_status == ReviewStatus.pending
            )
        )
        or 0,
        confirmed_fault=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.review_status == ReviewStatus.fault
            )
        )
        or 0,
        pending_repair=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.repair_status.in_(
                    [RepairStatus.pending, RepairStatus.assigned, RepairStatus.repairing]
                )
            )
        )
        or 0,
        completed_repair=db.scalar(
            select(func.count(InspectionRecord.id)).where(
                InspectionRecord.repair_status == RepairStatus.completed
            )
        )
        or 0,
        total_detections=db.scalar(select(func.count(Detection.id))) or 0,
    )


@router.get("/export/records.csv")
def export_records_csv(db: Session = Depends(get_db)) -> Response:
    records = db.scalars(
        select(InspectionRecord).order_by(InspectionRecord.created_at.desc())
    ).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "record_code",
            "filename",
            "source",
            "width",
            "height",
            "detection_count",
            "alert_required",
            "review_status",
            "repair_status",
            "model",
            "elapsed_ms",
            "created_at",
        ]
    )
    for record in records:
        writer.writerow(
            [
                record.record_code,
                record.original_filename,
                record.source_type.value,
                record.width or "",
                record.height or "",
                record.detection_count,
                record.alert_required,
                record.review_status.value,
                record.repair_status.value,
                record.model_name,
                record.elapsed_ms or "",
                record.created_at.isoformat() if record.created_at else "",
            ]
        )
    return Response(
        content=output.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=inspection_records.csv"},
    )

