from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import AuthDep
from ..models import InspectionRecord, RepairOrder, RepairStatus, ReviewStatus
from ..schemas import RecordOut, ReviewRequest
from ..utils.files import code_prefix, file_url


router = APIRouter(prefix="/api/records", dependencies=[AuthDep], tags=["review"])


def _record_out(record: InspectionRecord) -> RecordOut:
    item = RecordOut.model_validate(record)
    item.original_url = file_url(record.original_path)
    item.annotated_url = file_url(record.annotated_path)
    return item


@router.post("/{record_id}/review", response_model=RecordOut)
def review_record(
    record_id: int,
    payload: ReviewRequest,
    db: Session = Depends(get_db),
) -> RecordOut:
    record = db.get(InspectionRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")

    decision = ReviewStatus(payload.decision)
    record.review_status = decision
    record.review_note = payload.note
    record.reviewed_by = payload.reviewed_by
    record.reviewed_at = datetime.now(timezone.utc)

    if decision == ReviewStatus.fault:
        order = record.repair_order
        if order is None:
            order = RepairOrder(
                order_code=code_prefix("WO"),
                record_id=record.id,
                status=RepairStatus.pending,
                priority=payload.priority,
                description=payload.note or "人工审核确认绝缘子异常",
                assignee=payload.assignee,
                created_by=payload.reviewed_by,
            )
            db.add(order)
            db.flush()
            record.repair_order = order
        else:
            order.priority = payload.priority
            if payload.assignee:
                order.assignee = payload.assignee
            if payload.note:
                order.description = payload.note
        record.repair_status = order.status
    elif record.repair_order is None:
        record.repair_status = RepairStatus.none

    db.commit()
    db.refresh(record)
    return _record_out(record)

