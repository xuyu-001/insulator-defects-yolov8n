from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from ..config import settings


DEFECT_CLASSES = {
    "explosion",
    "breakage",
    "flashover",
    "broken",
    "defect",
    "missing",
    "pollution",
    "damaged",
}
INSULATOR_CLASSES = {"insulator"}


class DefectAnalyzer:
    """Optional secondary model plus a conservative image-heuristic fallback."""

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path or settings.defect_model_path
        self._model: Any | None = None
        self._lock = threading.Lock()

    def _ensure_model(self) -> Any | None:
        if self._model is not None:
            return self._model
        if not self.model_path.exists():
            return None
        with self._lock:
            if self._model is not None:
                return self._model
            from ultralytics import YOLO

            self._model = YOLO(str(self.model_path))
        return self._model

    def model_loaded(self) -> bool:
        return self._ensure_model() is not None

    def detect(self, source: Path | np.ndarray) -> list[dict[str, Any]]:
        model = self._ensure_model()
        if model is None:
            return []
        with self._lock:
            results = model.predict(
                source=source,
                device=settings.device,
                imgsz=settings.imgsz,
                conf=settings.defect_conf_threshold,
                iou=settings.iou_threshold,
                verbose=False,
                save=False,
            )
        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return []

        xyxy = boxes.xyxy.cpu().numpy()
        confidences = boxes.conf.cpu().numpy()
        classes = boxes.cls.cpu().numpy().astype(int)
        names = getattr(model, "names", {})
        output: list[dict[str, Any]] = []
        for box, confidence, class_id in zip(xyxy, confidences, classes):
            output.append(
                {
                    "class_name": str(names.get(int(class_id), str(int(class_id)))),
                    "confidence": float(confidence),
                    "x1": float(box[0]),
                    "y1": float(box[1]),
                    "x2": float(box[2]),
                    "y2": float(box[3]),
                }
            )
        return output

    def analyze_crop(
        self,
        crop: np.ndarray,
    ) -> tuple[str, float | None]:
        if crop is None or crop.size == 0:
            return "unknown", None

        detections = self.detect(crop)
        defects = [
            item
            for item in detections
            if item["class_name"].lower() in DEFECT_CLASSES
        ]
        if defects:
            best = max(defects, key=lambda item: item["confidence"])
            return best["class_name"].lower(), best["confidence"]
        if self.model_loaded():
            return "normal", None
        return self.heuristic(crop)

    @staticmethod
    def heuristic(crop: np.ndarray) -> tuple[str, float | None]:
        """Very conservative fallback for times when no public defect weight exists."""

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        dark_ratio = float(np.mean(gray < 55))
        edge_density = float(np.mean(cv2.Canny(gray, 55, 150) > 0))
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        suspicious = dark_ratio > 0.035 or edge_density > 0.22 or laplacian_var < 18
        return ("suspected_defect", None) if suspicious else ("normal", None)


defect_analyzer = DefectAnalyzer()

