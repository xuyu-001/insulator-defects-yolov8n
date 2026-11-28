"""Static mixed output kernels for the P3 and P4 box towers of YOLOv8n."""
import torch
from torch import nn
from ultralytics.nn.modules import Conv

SITES = ("22.cv2.0", "22.cv2.1")


class MixedOutputConv(nn.Module):
    def __init__(self, spatial, point):
        super().__init__()
        self.spatial = spatial
        self.point = point

    def forward(self, x):
        return torch.cat((self.spatial(x), self.point(x)), dim=1)


@torch.no_grad()
def split_box_kernels(model, keep, sites=None):
    """Pack the 3x3 rows first and absorb the output permutation into the next filter."""
    names = SITES if sites is None else tuple(sites)
    assert len(set(names)) == len(names) and set(names) == set(keep) and set(names) <= set(SITES)
    for site in names:
        tower = model.model.get_submodule(site)
        old, following = tower[0], tower[1].conv
        weight = old.conv.weight
        out_channels, in_channels, kh, kw = weight.shape
        assert (kh, kw) == (3, 3) and old.conv.stride == (1, 1)
        assert old.conv.groups == following.groups == 1 and following.in_channels == out_channels
        spatial = sorted(keep[site])
        point = sorted(set(range(out_channels)) - set(spatial))
        assert len(set(spatial)) == len(spatial) == len(point) == out_channels // 2 and min(spatial) >= 0 and max(spatial) < out_channels
        branches = []
        for indices, kernel in ((spatial, 3), (point, 1)):
            branch = Conv(in_channels, len(indices), kernel).to(weight)
            rows = weight[indices]
            branch.conv.weight.copy_(rows if kernel == 3 else rows.sum((2, 3), keepdim=True))
            for key in ("weight", "bias", "running_mean", "running_var"):
                getattr(branch.bn, key).copy_(getattr(old.bn, key)[indices])
            branch.bn.num_batches_tracked.copy_(old.bn.num_batches_tracked)
            branch.bn.eps, branch.bn.momentum = old.bn.eps, old.bn.momentum
            branches.append(branch)
        following.weight.copy_(following.weight[:, spatial + point])
        tower[0] = MixedOutputConv(*branches).train(old.training)
