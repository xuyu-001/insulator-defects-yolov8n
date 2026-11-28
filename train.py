import argparse
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="Train M2 at a 960-pixel input scale.")
    parser.add_argument("--data", required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", default="0")
    args = parser.parse_args()
    YOLO("yolov8n.pt").train(
        data=args.data, epochs=60, imgsz=960, batch=64, optimizer="AdamW",
        lr0=0.002, lrf=0.01, weight_decay=0.0005, warmup_epochs=3.0,
        mixup=0.1, cutmix=0.1, mosaic=1.0, close_mosaic=10, patience=20,
        amp=True, cache=True, deterministic=True, seed=args.seed, device=args.device,
        project="runs", name=f"m2-seed{args.seed}",
    )


if __name__ == "__main__":
    main()
