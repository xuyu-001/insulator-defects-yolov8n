"""Fine-tune LightConv960 from the COCO initialization used for channel ranking."""
import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from ultralytics import YOLO
from ultralytics.utils.torch_utils import init_seeds
from lightconv import LightConvTrainer, RECIPE, model_config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", default="0")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--project", default="runs/lightconv")
    args = parser.parse_args()
    if hashlib.sha256(args.weights.read_bytes()).hexdigest() != "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36":
        parser.error("The frozen channel ranking requires the documented COCO initialization.")
    recipe = dict(RECIPE)
    recipe["batch"] = args.batch
    recipe["close_mosaic"] = min(args.epochs - 1, round(args.epochs * recipe.pop("close_fraction")))
    # The fixed criterion reads these parameters directly.
    for key in ("box_iou", "hn_rank", "hn_topk", "hn_margin", "mix_aware"):
        recipe.pop(key)
    init_seeds(args.seed, deterministic=True)
    with TemporaryDirectory() as folder:
        model = YOLO(str(model_config(Path(folder))), verbose=False).load(str(args.weights))
        model.train(trainer=LightConvTrainer, data=args.data, imgsz=960, multi_scale=0,
                    epochs=args.epochs, patience=0, pretrained=str(args.weights),
                    device=args.device, workers=args.workers, seed=args.seed, deterministic=True,
                    project=args.project, name=f"seed{args.seed}", plots=False, amp=args.device != "cpu",
                    **recipe)


if __name__ == "__main__":
    main()
