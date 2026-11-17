from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .models import (
    BatchStatus,
    DetectionStatus,
    RepairPriority,
    RepairStatus,
    ReviewStatus,
    SourceType,
)


class DetectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float
    condition: str
    condition_confidence: float | None
    source: str


class RepairOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_code: str
    record_id: int
    status: RepairStatus
    priority: RepairPriority
    description: str
    assignee: str | None
    created_by: str | None
    repair_note: str | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    record_code: str
    batch_id: int | None
    source_type: SourceType
    original_filename: str
    mime_type: str
    width: int | None
    height: int | None
    file_size: int
    model_name: str
    detection_status: DetectionStatus
    detection_error: str | None
    detection_count: int
    avg_confidence: float
    elapsed_ms: float | None
    alert_required: bool
    review_status: ReviewStatus
    review_note: str | None
    reviewed_by: str | None
    reviewed_at: datetime | None
    repair_status: RepairStatus
    created_at: datetime
    updated_at: datetime
    original_url: str | None = None
    annotated_url: str | None = None


class BatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    batch_code: str
    source_type: SourceType
    original_filename: str
    status: BatchStatus
    total_images: int
    completed_images: int
    failed_images: int
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None


class UploadResponse(BaseModel):
    record: RecordOut


class BatchUploadResponse(BaseModel):
    batch: BatchOut
    record_count: int


class ReviewRequest(BaseModel):
    decision: Literal["normal", "fault", "uncertain"]
    note: str | None = Field(default=None, max_length=4000)
    reviewed_by: str | None = Field(default=None, max_length=120)
    priority: RepairPriority = RepairPriority.medium
    assignee: str | None = Field(default=None, max_length=120)


class RepairOrderCreate(BaseModel):
    priority: RepairPriority = RepairPriority.medium
    description: str = Field(default="", max_length=8000)
    assignee: str | None = Field(default=None, max_length=120)
    created_by: str | None = Field(default=None, max_length=120)


class RepairOrderUpdate(BaseModel):
    status: RepairStatus | None = None
    priority: RepairPriority | None = None
    assignee: str | None = None
    repair_note: str | None = Field(default=None, max_length=8000)


class RecordPage(BaseModel):
    total: int
    page: int
    size: int
    items: list[RecordOut]


class SummaryOut(BaseModel):
    total_records: int
    pending_detection: int
    failed_detection: int
    needs_review: int
    confirmed_fault: int
    pending_repair: int
    completed_repair: int
    total_detections: int

