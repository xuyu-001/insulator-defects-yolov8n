from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image

from ..config import settings
from .defect_analyzer import DEFECT_CLASSES, INSULATOR_CLASSES, defect_analyzer
from .visibility import is_visible_detection


def _iou(box_a: dict[str, Any], box_b: dict[str, Any]) -> float:
    x1 = max(box_a["x1"], box_b["x1"])
    y1 = max(box_a["y1"], box_b["y1"])
    x2 = min(box_a["x2"], box_b["x2"])
    y2 = min(box_a["y2"], box_b["y2"])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, box_a["x2"] - box_a["x1"]) * max(0.0, box_a["y2"] - box_a["y1"])
    area_b = max(0.0, box_b["x2"] - box_b["x1"]) * max(0.0, box_b["y2"] - box_b["y1"])
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def _best_overlap(box: dict[str, Any], candidates: list[dict[str, Any]]) -> tuple[float, dict[str, Any] | None]:
    best: dict[str, Any] | None = None
    best_iou = 0.0
    for candidate in candidates:
        score = _iou(box, candidate)
        if score > best_iou:
            best_iou = score
            best = candidate
    return best_iou, best


class YOLODetector:
    def __init__(
        self,
        model_path: Path | None = None,
        rescue_model_path: Path | None = None,
        defect_analyzer_instance: Any | None = None,
    ) -> None:
        self.model_path = model_path or settings.model_path
        self.rescue_model_path = rescue_model_path or settings.rescue_model_path
        self.defect_analyzer = defect_analyzer_instance or defect_analyzer
        self._model: Any | None = None
        self._rescue_model: Any | None = None
        self._lock = threading.Lock()

    def _ensure_model(self) -> Any:
        if self._model is not None:
            return self._model
        with self._lock:
            if self._model is not None:
                return self._model
            if not self.model_path.exists():
                raise FileNotFoundError(f"Model not found: {self.model_path}")
            from ultralytics import YOLO

            self._model = YOLO(str(self.model_path))
        return self._model

    def _ensure_rescue_model(self) -> Any | None:
        if self._rescue_model is not None:
            return self._rescue_model
        if not self.rescue_model_path.exists():
            return None
        with self._lock:
            if self._rescue_model is not None:
                return self._rescue_model
            from ultralytics import YOLO

            self._rescue_model = YOLO(str(self.rescue_model_path))
        return self._rescue_model

    def _predict(
        self,
        model: Any,
        source: Path | np.ndarray,
        conf_threshold: float,
    ) -> list[dict[str, Any]]:
        results = model.predict(
            source=source,
            device=settings.device,
            imgsz=settings.imgsz,
            conf=conf_threshold,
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

    def detect(
        self,
        image_path: Path,
        annotated_path: Path,
        conf_threshold: float | None = None,
    ) -> dict[str, Any]:
        model = self._ensure_model()
        conf = conf_threshold if conf_threshold is not None else settings.conf_threshold

        with self._lock:
            started = time.perf_counter()
            primary = self._predict(model, image_path, conf)
            rescue_conf = (
                max(conf * 0.45, 0.16)
                if primary
                else max(conf * 0.20, 0.06)
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0

        rescue_model = self._ensure_rescue_model() or model
        rescue = self._predict(rescue_model, image_path, rescue_conf)

        merged: list[dict[str, Any]] = [
            {
                **box,
                "condition": "normal",
                "condition_confidence": None,
                "source": "primary",
            }
            for box in primary
        ]

        rescue_limit = 12 if not primary else 4
        rescue_added = 0
        for box in rescue:
            if rescue_added >= rescue_limit:
                break
            if any(_iou(box, item) > 0.20 for item in merged):
                continue
            merged.append(
                {
                    **box,
                    "condition": "unknown",
                    "condition_confidence": None,
                    "source": "rescue",
                }
            )
            rescue_added += 1

        full_defects = self.defect_analyzer.detect(image_path)
        for item in full_defects:
            name = item["class_name"].lower()
            if name in DEFECT_CLASSES:
                overlap_score, target = _best_overlap(item, merged)
                if target is not None and overlap_score >= 0.08:
                    target["condition"] = name
                    target["condition_confidence"] = item["confidence"]
                    target["source"] = "primary" if target["source"] == "primary" else "rescue"
                else:
                    merged.append(
                        {
                            **item,
                            "class_name": "insulator",
                            "condition": name,
                            "condition_confidence": item["confidence"],
                            "source": "defect_model",
                        }
                    )
            elif name in INSULATOR_CLASSES:
                if not any(_iou(item, existing) > 0.20 for existing in merged):
                    merged.append(
                        {
                            **item,
                            "class_name": "insulator",
                            "condition": "unknown",
                            "condition_confidence": None,
                            "source": "rescue",
                        }
                    )

        original = cv2.imdecode(
            np.fromfile(str(image_path), dtype=np.uint8), cv2.IMREAD_COLOR
        )
        if original is None:
            raise RuntimeError(f"Unable to decode image: {image_path}")

        height, width = original.shape[:2]
        for item in merged:
            x1 = max(0, int(item["x1"]))
            y1 = max(0, int(item["y1"]))
            x2 = min(width, int(item["x2"]))
            y2 = min(height, int(item["y2"]))
            crop = original[y1:y2, x1:x2]
            if crop.size == 0:
                continue

            condition, condition_confidence = self.defect_analyzer.analyze_crop(crop)
            if item.get("condition") in ("normal", "unknown") and condition != "normal":
                item["condition"] = condition
                item["condition_confidence"] = condition_confidence

        if self.defect_analyzer.model_loaded():
            for item in merged:
                if item.get("source") == "rescue" and item.get("condition") == "unknown":
                    item["condition"] = "normal"
        elif not primary:
            for item in merged:
                if item.get("source") == "rescue" and item.get("condition") == "unknown":
                    item["condition"] = "suspected_defect"

        visible_detections = [
            item for item in merged if is_visible_detection(item)
        ]

        for item in merged:
            if item not in visible_detections:
                continue
            x1 = max(0, int(item["x1"]))
            y1 = max(0, int(item["y1"]))
            x2 = min(width, int(item["x2"]))
            y2 = min(height, int(item["y2"]))
            abnormal = item.get("condition", "normal") not in ("normal", "unknown")
            color = (0, 0, 255) if abnormal else (0, 255, 0)
            cv2.rectangle(original, (x1, y1), (x2, y2), color, 2)
            label = (
                f"{item.get('condition','normal')} "
                f"{item.get('confidence', 0.0):.2f}"
            )
            cv2.putText(
                original,
                label,
                (x1, max(18, y1 - 6)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2,
                cv2.LINE_AA,
            )

        annotated_path.parent.mkdir(parents=True, exist_ok=True)
        ok, encoded = cv2.imencode(".jpg", original)
        if not ok:
            raise RuntimeError("Unable to encode annotated image")
        encoded.tofile(str(annotated_path))

        with Image.open(image_path) as img:
            img_width, img_height = img.size

        avg_confidence = (
            sum(item["confidence"] for item in visible_detections) / len(visible_detections)
            if visible_detections
            else 0.0
        )
        return {
            "detections": merged,
            "visible_detections": visible_detections,
            "count": len(visible_detections),
            "avg_confidence": avg_confidence,
            "elapsed_ms": elapsed_ms,
            "width": img_width,
            "height": img_height,
            "model_name": f"{self.model_path.stem}+{self.rescue_model_path.stem}",
        }


detector = YOLODetector()

