"""Evaluate one checkpoint with the eleven-threshold protocol at 960 pixels."""
import argparse
import json
from pathlib import Path
from ultralytics import YOLO
from map100 import Validator100


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", default="weights/lightconv960-seed0-merged.pt")
    parser.add_argument("--data", required=True)
    parser.add_argument("--split", choices=["val", "test"], default="test")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    model = YOLO(args.weights)
    metrics = model.val(validator=Validator100, data=args.data, split=args.split, imgsz=960,
                        rect=False, batch=1, workers=0, device=args.device, conf=0.001, iou=0.7,
                        quantize=None if args.device == "cpu" else 16, plots=False, verbose=False)
    report = dict(split=args.split, seed_checkpoint=Path(args.weights).name, precision=float(metrics.box.mp),
                  recall=float(metrics.box.mr), map50=float(metrics.box.map50), **metrics.scores())
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
