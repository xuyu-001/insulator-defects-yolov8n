from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import AuthDep
from ..models import InspectionRecord, RepairOrder, RepairStatus, ReviewStatus
from ..schemas import RepairOrderCreate, RepairOrderOut, RepairOrderUpdate
from ..utils.files import code_prefix


router = APIRouter(prefix="/api", dependencies=[AuthDep], tags=["repair"])


def _order_out(order: RepairOrder) -> RepairOrderOut:
    return RepairOrderOut.model_validate(order)


@router.get("/repair-orders", response_model=list[RepairOrderOut])
def list_repair_orders(
    status: RepairStatus | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[RepairOrderOut]:
    stmt = select(RepairOrder)
    if status is not None:
        stmt = stmt.where(RepairOrder.status == status)
    orders = db.scalars(
        stmt.order_by(RepairOrder.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).all()
    return [_order_out(order) for order in orders]


@router.get("/repair-orders/{order_id}", response_model=RepairOrderOut)
def get_repair_order(order_id: int, db: Session = Depends(get_db)) -> RepairOrderOut:
    order = db.get(RepairOrder, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Repair order not found")
    return _order_out(order)


@router.post(
    "/records/{record_id}/repair-order",
    response_model=RepairOrderOut,
    status_code=201,
)
def create_repair_order(
    record_id: int,
    payload: RepairOrderCreate,
    db: Session = Depends(get_db),
) -> RepairOrderOut:
    record = db.get(InspectionRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    if record.review_status != ReviewStatus.fault:
        raise HTTPException(
            status_code=409,
            detail="Repair order can only be created after fault review",
        )
    if record.repair_order is not None:
        raise HTTPException(status_code=409, detail="Repair order already exists")

    order = RepairOrder(
        order_code=code_prefix("WO"),
        record_id=record.id,
        status=RepairStatus.pending,
        priority=payload.priority,
        description=payload.description,
        assignee=payload.assignee,
        created_by=payload.created_by,
    )
    db.add(order)
    record.repair_status = RepairStatus.pending
    db.commit()
    db.refresh(order)
    return _order_out(order)


@router.patch("/repair-orders/{order_id}", response_model=RepairOrderOut)
def update_repair_order(
    order_id: int,
    payload: RepairOrderUpdate,
    db: Session = Depends(get_db),
) -> RepairOrderOut:
    order = db.get(RepairOrder, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Repair order not found")

    values = payload.model_dump(exclude_unset=True)
    for key, value in values.items():
        setattr(order, key, value)

    if payload.status == RepairStatus.completed:
        order.completed_at = datetime.now(timezone.utc)
    order.record.repair_status = order.status
    db.commit()
    db.refresh(order)
    return _order_out(order)


@router.post("/repair-orders/{order_id}/complete", response_model=RepairOrderOut)
def complete_repair_order(order_id: int, db: Session = Depends(get_db)) -> RepairOrderOut:
    order = db.get(RepairOrder, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Repair order not found")
    order.status = RepairStatus.completed
    order.completed_at = datetime.now(timezone.utc)
    order.record.repair_status = RepairStatus.completed
    db.commit()
    db.refresh(order)
    return _order_out(order)

