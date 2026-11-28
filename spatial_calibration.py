"""Rank box-tower filters by 3x3 collapse error inside training boxes versus their surroundings."""
import argparse
import hashlib
import math
from pathlib import Path

import cv2
import numpy as np
import json
import torch
from ultralytics import YOLO
from ultralytics.utils.torch_utils import init_seeds
from lightconv import model_config
from spatial_operator import SITES
import torch.nn.functional as F


def sample(path, data):
    im = cv2.imread(str(path))
    h, w = im.shape[:2]
    scale = 960 / max(h, w)
    nh, nw = round(h * scale), round(w * scale)
    top, left = (960 - nh) // 2, (960 - nw) // 2
    padded = np.full((960, 960, 3), 114, dtype=np.uint8)
    padded[top:top+nh, left:left+nw] = cv2.resize(im, (nw, nh))
    tensor = torch.from_numpy(padded[:, :, ::-1].copy()).permute(2, 0, 1).unsqueeze(0).float() / 255
    boxes = []
    label = data / "labels/train" / (path.stem + ".txt")
    for line in label.read_text().splitlines() if label.exists() else ():
        c, x, y, bw, bh = map(float, line.split())
        boxes.append((int(c), left + x*nw, top + y*nh, bw*nw, bh*nh))
    return tensor, boxes


def region(x, y, w, h, size, factor):
    stride = 960 / size
    left = max(0, min(size-1, math.floor((x - w*factor/2) / stride)))
    right = max(left+1, min(size, math.ceil((x + w*factor/2) / stride)))
    top = max(0, min(size-1, math.floor((y - h*factor/2) / stride)))
    bottom = max(top+1, min(size, math.ceil((y + h*factor/2) / stride)))
    return (slice(top, bottom), slice(left, right))


@torch.inference_mode()
def rank(out, device, limit, data, weights):
    init_seeds(0, deterministic=True)
    model = YOLO(str(model_config(out)), verbose=False).load(str(weights)).model.eval().to(device)
    files = sorted(p for p in (data / "images/train").iterdir() if p.suffix.lower() in {".jpg",".jpeg",".png"})
    rng = np.random.default_rng(314159)
    chosen = [files[i] for i in rng.permutation(len(files))[:limit]]
    if not chosen:
        raise ValueError("Empty calibration dataset")
    cache, handles = {}, []
    for site in SITES:
        layer = model.model.get_submodule(site)[0]
        def capture(module, inputs, output, name=site):
            approx = module.act(module.bn(F.conv2d(inputs[0], module.conv.weight.sum((2,3), keepdim=True))))
            cache[name] = (output - approx).abs()[0]
        handles.append(layer.register_forward_hook(capture))
    totals = {s: [[], []] for s in SITES}
    for path in chosen:
        image, boxes = sample(path, data)
        if not boxes:
            continue
        model(image.to(device))
        for site in SITES:
            residual = cache[site]
            size = residual.shape[-1]
            assert residual.shape[-2] == size
            occupied = torch.zeros((size, size), dtype=torch.bool, device=device)
            for _, x,y,w,h in boxes:
                occupied[region(x,y,w,h,size,1)] = True
            for c,x,y,w,h in boxes:
                inside = region(x,y,w,h,size,1)
                outer = region(x,y,w,h,size,2)
                ring = ~occupied[outer]
                if not ring.any():
                    continue
                fg = residual[:,inside[0],inside[1]].mean((1,2))
                bg = residual[:,outer[0],outer[1]][:,ring].mean(1)
                totals[site][c].append((fg-bg).cpu())
    for hook in handles:
        hook.remove()
    result = dict(split="train", files=[p.name for p in chosen], draw_seed=314159,
                  weights_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(), sites={})
    for site, groups in totals.items():
        if any(len(rows)==0 for rows in groups):
            raise ValueError("Each class must have a usable training box")
        scores = torch.stack([torch.stack(rows).mean(0) for rows in groups]).mean(0)
        assert torch.isfinite(scores).all()
        keep = scores.argsort(descending=True,stable=True)[:len(scores)//2].tolist()
        result["sites"][site] = dict(keep=sorted(keep), scores=scores.tolist(), boxes=[len(t) for t in groups])
    (out / "channels.json").write_text(json.dumps({k: v["keep"] for k, v in result["sites"].items()}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--weights", type=Path, required=True)
    p.add_argument("--device", default="cpu")
    p.add_argument("--images", default=96, type=int)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(2)
    cv2.setNumThreads(1)
    rank(args.out, args.device, args.images, args.data_root, args.weights)
