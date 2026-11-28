"""Convert a trained two-branch box head into a dense inference checkpoint, without running the model."""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

import torch
from ultralytics.nn.modules import Conv
from spatial_operator import MixedOutputConv, SITES


@torch.no_grad()
def merge_branches(layer):
    if not isinstance(layer, MixedOutputConv):
        raise ValueError("Expected the two-branch box head from spatial_operator.py")
    spatial, point = layer.spatial, layer.point
    for branch, kernel in ((spatial, 3), (point, 1)):
        c = branch.conv
        if (c.kernel_size != (kernel, kernel) or c.padding != (kernel // 2,) * 2
                or c.groups != 1 or c.dilation != (1, 1) or c.stride != (1, 1)
                or c.bias is not None or not isinstance(branch.act, torch.nn.SiLU)):
            raise ValueError("Unsupported branch layout")
    if spatial.conv.in_channels != point.conv.in_channels or spatial.bn.eps != point.bn.eps:
        raise ValueError("The two branches must share input width and batch norm epsilon")
    n = spatial.conv.out_channels
    merged = Conv(spatial.conv.in_channels, n + point.conv.out_channels, 3).to(spatial.conv.weight)
    merged.conv.weight.zero_()
    merged.conv.weight[:n].copy_(spatial.conv.weight)
    merged.conv.weight[n:, :, 1:2, 1:2].copy_(point.conv.weight)
    for key in ("weight", "bias", "running_mean", "running_var"):
        getattr(merged.bn, key).copy_(torch.cat((getattr(spatial.bn, key), getattr(point.bn, key))))
    merged.bn.eps = spatial.bn.eps
    merged.bn.momentum = spatial.bn.momentum
    merged.bn.num_batches_tracked.copy_(spatial.bn.num_batches_tracked)
    return merged.eval()


def convert(source, destination):
    if destination.exists():
        raise FileExistsError(destination)
    ckpt = torch.load(source, map_location="cpu", weights_only=False)
    model = ckpt.get("ema") or ckpt["model"]
    before = sum(p.numel() for p in model.parameters())
    for name in SITES:
        tower = model.model.get_submodule(name)
        tower[0] = merge_branches(tower[0])
    from ultralytics.nn.tasks import DetectionModel
    model.__class__ = DetectionModel
    model.criterion = None
    ckpt.update(model=model.eval(), ema=None, optimizer=None, epoch=-1)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False, suffix=".tmp") as temp:
        path = Path(temp.name)
    try:
        torch.save(ckpt, path)
        path.rename(destination)
    finally:
        path.unlink(missing_ok=True)
    print(f"{before:,} -> {sum(p.numel() for p in model.parameters()):,} parameters")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    convert(args.source, args.destination)
