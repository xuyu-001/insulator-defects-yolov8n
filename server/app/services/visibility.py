from __future__ import annotations

from typing import Any

from ..config import settings


def is_visible_detection(item: dict[str, Any]) -> bool:
    condition = item.get("condition", "normal")
    threshold = (
        settings.insulator_display_threshold
        if condition in ("normal", "unknown")
        else settings.defect_display_threshold
    )
    return float(item.get("confidence", 0.0)) >= threshold

