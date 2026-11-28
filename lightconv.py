"""Train the three-scale defect detector, keeping its preselected spatial channels."""
import json
from pathlib import Path

import torch
import yaml
import ultralytics
from ultralytics.nn.tasks import DetectionModel
from map100 import Trainer100
from p5_lightconv import simplify_p5
from spatial_operator import split_box_kernels
from training_loss import LightConvLoss

ROOT = Path(__file__).resolve().parent
RECIPE = json.loads((ROOT / "config/recipe.json").read_text())
CHANNELS = json.loads((ROOT / "config/channels.json").read_text())


def model_config(directory):
    source = Path(ultralytics.__file__).parent / "cfg/models/v8/yolov8.yaml"
    config = yaml.safe_load(source.read_text(encoding="utf8"))
    config.update(nc=2, scale="n", scales={"n": config["scales"]["n"]})
    path = directory / "yolov8n-lightconv.yaml"
    path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf8")
    return path


class LightConvModel(DetectionModel):
    def init_criterion(self):
        return LightConvLoss(self, RECIPE)


class LightConvTrainer(Trainer100):
    def get_model(self, cfg=None, weights=None, verbose=True):
        model = super().get_model(cfg, weights, verbose)
        model.__class__ = LightConvModel
        with torch.random.fork_rng(devices=[]):
            simplify_p5(model)
            split_box_kernels(model, CHANNELS)
        return model
