from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _enum_values(enum_cls: type[Enum]) -> list[str]:
    return [item.value for item in enum_cls]


class SourceType(str, Enum):
    manual = "manual"
    zip = "zip"
    dji = "dji"


class DetectionStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class BatchStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class ReviewStatus(str, Enum):
    none = "none"
    pending = "pending"
    normal = "normal"
    fault = "fault"
    uncertain = "uncertain"


class RepairStatus(str, Enum):
    none = "none"
    pending = "pending"
    assigned = "assigned"
    repairing = "repairing"
    completed = "completed"


class RepairPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


def enum_column(enum_cls: type[Enum]) -> Any:
    return SAEnum(
        enum_cls,
        values_callable=_enum_values,
        native_enum=False,
        create_constraint=False,
    )


class InspectionBatch(Base):
    __tablename__ = "inspection_batches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    source_type: Mapped[SourceType] = mapped_column(
        enum_column(SourceType), default=SourceType.zip
    )
    original_filename: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[BatchStatus] = mapped_column(
        enum_column(BatchStatus), default=BatchStatus.pending, index=True
    )
    total_images: Mapped[int] = mapped_column(Integer, default=0)
    completed_images: Mapped[int] = mapped_column(Integer, default=0)
    failed_images: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    records: Mapped[list["InspectionRecord"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )


class InspectionRecord(Base):
    __tablename__ = "inspection_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    record_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("inspection_batches.id", ondelete="SET NULL"), nullable=True, index=True
    )
    source_type: Mapped[SourceType] = mapped_column(
        enum_column(SourceType), default=SourceType.manual, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), default="")
    original_path: Mapped[str] = mapped_column(Text, default="")
    annotated_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    mime_type: Mapped[str] = mapped_column(String(80), default="")
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    file_size: Mapped[int] = mapped_column(Integer, default=0)
    model_name: Mapped[str] = mapped_column(String(120), default="")
    detection_status: Mapped[DetectionStatus] = mapped_column(
        enum_column(DetectionStatus), default=DetectionStatus.pending, index=True
    )
    detection_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    detection_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    elapsed_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    alert_required: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    review_status: Mapped[ReviewStatus] = mapped_column(
        enum_column(ReviewStatus), default=ReviewStatus.none, index=True
    )
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    repair_status: Mapped[RepairStatus] = mapped_column(
        enum_column(RepairStatus), default=RepairStatus.none, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow
    )

    batch: Mapped[InspectionBatch | None] = relationship(back_populates="records")
    detections: Mapped[list["Detection"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", order_by="Detection.id"
    )
    repair_order: Mapped["RepairOrder | None"] = relationship(
        back_populates="record", cascade="all, delete-orphan", uselist=False
    )


class Detection(Base):
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    record_id: Mapped[int] = mapped_column(
        ForeignKey("inspection_records.id", ondelete="CASCADE"), index=True
    )
    class_name: Mapped[str] = mapped_column(String(120), default="insulator")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    x1: Mapped[float] = mapped_column(Float, default=0.0)
    y1: Mapped[float] = mapped_column(Float, default=0.0)
    x2: Mapped[float] = mapped_column(Float, default=0.0)
    y2: Mapped[float] = mapped_column(Float, default=0.0)
    condition: Mapped[str] = mapped_column(String(40), default="normal")
    condition_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String(20), default="primary")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    record: Mapped[InspectionRecord] = relationship(back_populates="detections")


class RepairOrder(Base):
    __tablename__ = "repair_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    record_id: Mapped[int] = mapped_column(
        ForeignKey("inspection_records.id", ondelete="CASCADE"), unique=True, index=True
    )
    status: Mapped[RepairStatus] = mapped_column(
        enum_column(RepairStatus), default=RepairStatus.pending, index=True
    )
    priority: Mapped[RepairPriority] = mapped_column(
        enum_column(RepairPriority), default=RepairPriority.medium
    )
    description: Mapped[str] = mapped_column(Text, default="")
    assignee: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    repair_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow
    )

    record: Mapped[InspectionRecord] = relationship(back_populates="repair_order")

