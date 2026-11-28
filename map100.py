"""Eleven-threshold detection AP with a strict, one-to-one exact-box endpoint."""
from copy import copy

import numpy as np
import torch
from ultralytics.models.yolo.detect.train import DetectionTrainer
from ultralytics.models.yolo.detect.val import DetectionValidator
from ultralytics.utils.metrics import DetMetrics


class Metrics100(DetMetrics):
    @property
    def keys(self):
        return [*super().keys, "metrics/AP100(B)", "metrics/mAP50-100(B)"]

    def ap_table(self):
        ap = np.asarray(self.box.all_ap)
        if not ap.size:
            return np.zeros((0, 11))
        if ap.ndim != 2 or ap.shape[1] != 11:
            raise ValueError(f"Expected 11 IoU thresholds, got AP shape {ap.shape}")
        return ap

    def mean_results(self):
        ap = self.ap_table()
        first_ten, exact, all_eleven = (float(ap[:,:10].mean()), float(ap[:,10].mean()),
                                        float(ap.mean())) if len(ap) else (0., 0., 0.)
        return [*super().mean_results()[:3], first_ten, exact, all_eleven]

    def class_result(self, i):
        ap = self.ap_table()[i]
        return (*super().class_result(i)[:3], float(ap[:10].mean()), float(ap[10]), float(ap.mean()))

    @property
    def fitness(self):
        return self.mean_results()[-1]

    def scores(self):
        ap = self.ap_table()
        means = self.mean_results()
        return dict(map50_100=means[-1], ap100=means[-2], map95=means[-3],
                    class_map50_100={self.names[int(c)]: float(a.mean()) for c,a in zip(self.ap_class_index,ap)},
                    class_ap95={self.names[int(c)]: float(a[:10].mean()) for c,a in zip(self.ap_class_index,ap)})


class Validator100(DetectionValidator):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.iouv = torch.cat((self.iouv, self.iouv.new_ones(1)))
        self.niou = len(self.iouv)
        self.metrics = Metrics100()

    def get_desc(self):
        return ("%22s" + "%11s" * 8) % ("Class","Images","Instances","Box(P","R","mAP50","mAP50-95","AP100","mAP50-100)")

    def _process_batch(self, preds, batch):
        stats = super()._process_batch(preds, batch)
        target, boxes = batch["bboxes"], preds["bboxes"]
        if len(target) and len(boxes):
            # Exact equality avoids float32 IoU rounding near 1 and epsilon on tiny identical boxes.
            valid = (target[:, 2:] > target[:, :2]).all(1)
            same = (target[:,None] == boxes[None,:]).all(-1)
            same &= valid[:,None] & (batch["cls"].reshape(-1, 1) == preds["cls"].reshape(1, -1))
            matches = same.cpu().numpy()
            used = np.zeros(len(target), dtype=bool)
            exact = stats["tp"][:, -1]
            exact[:] = False
            for j in np.flatnonzero(matches.any(0)):
                possible = np.flatnonzero(matches[:,j] & ~used)
                if len(possible):
                    used[possible[0]] = exact[j] = True
        return stats


class Trainer100(DetectionTrainer):
    def get_validator(self):
        return Validator100(self.test_loader, save_dir=self.save_dir, args=copy(self.args), _callbacks=self.callbacks)
