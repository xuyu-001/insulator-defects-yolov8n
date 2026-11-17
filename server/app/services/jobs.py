from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from ..config import settings
from ..database import SessionLocal
from ..models import (
    BatchStatus,
    Detection,
    DetectionStatus,
    InspectionBatch,
    InspectionRecord,
    ReviewStatus,
)
from .detector import detector
from .visibility import is_visible_detection


def process_record(record_id: int, conf_threshold: float | None = None) -> None:
    db = SessionLocal()
    try:
        record = db.get(InspectionRecord, record_id)
        if record is None:
            return

        record.detection_status = DetectionStatus.processing
        record.detection_error = None
        db.commit()

        original_path = Path(record.original_path)
        annotated_path = settings.annotated_dir / f"{record.record_code}.jpg"

        output = detector.detect(
            image_path=original_path,
            annotated_path=annotated_path,
            conf_threshold=conf_threshold,
        )

        db.query(Detection).filter(Detection.record_id == record.id).delete()
        for item in output["detections"]:
            db.add(Detection(record_id=record.id, **item))

        record.annotated_path = str(annotated_path)
        record.detection_status = DetectionStatus.completed
        record.detection_count = int(output["count"])
        record.avg_confidence = float(output["avg_confidence"])
        record.elapsed_ms = float(output["elapsed_ms"])
        record.width = int(output["width"])
        record.height = int(output["height"])
        record.model_name = output["model_name"]
        visible_detections = output.get("visible_detections") or [
            item for item in output["detections"]
            if is_visible_detection(item)
        ]
        abnormal = any(
            item.get("condition") not in ("normal", "unknown")
            for item in visible_detections
        )
        record.alert_required = abnormal
        record.review_status = (
            ReviewStatus.pending if abnormal else ReviewStatus.none
        )
        db.commit()
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        try:
            record = db.get(InspectionRecord, record_id)
            if record is not None:
                record.detection_status = DetectionStatus.failed
                record.detection_error = str(exc)
                db.commit()
        finally:
            db.close()
    else:
        db.close()


def process_batch(batch_id: int, conf_threshold: float | None = None) -> None:
    db = SessionLocal()
    try:
        batch = db.get(InspectionBatch, batch_id)
        if batch is None:
            return
        batch.status = BatchStatus.processing
        db.commit()
        record_ids = [
            row[0]
            for row in db.query(InspectionRecord.id)
            .filter(InspectionRecord.batch_id == batch_id)
            .order_by(InspectionRecord.id)
            .all()
        ]
    finally:
        db.close()

    for record_id in record_ids:
        process_record(record_id, conf_threshold)

    db = SessionLocal()
    try:
        batch = db.get(InspectionBatch, batch_id)
        if batch is None:
            return
        batch.completed_images = (
            db.query(InspectionRecord)
            .filter(
                InspectionRecord.batch_id == batch_id,
                InspectionRecord.detection_status == DetectionStatus.completed,
            )
            .count()
        )
        batch.failed_images = (
            db.query(InspectionRecord)
            .filter(
                InspectionRecord.batch_id == batch_id,
                InspectionRecord.detection_status == DetectionStatus.failed,
            )
            .count()
        )
        if batch.completed_images + batch.failed_images >= batch.total_images:
            batch.status = BatchStatus.completed
            batch.completed_at = datetime.now(timezone.utc)
        else:
            batch.status = BatchStatus.failed
        db.commit()
    finally:
        db.close()

