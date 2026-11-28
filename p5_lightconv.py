"""Reduce spatial and cross-channel computation in the P5 path."""
import torch

SPATIAL = ("19", "21.m.0.cv1", "21.m.0.cv2", "22.cv2.2.0", "22.cv2.2.1", "22.cv3.2.0", "22.cv3.2.1")
POINTWISE = ("21.cv1", "21.cv2")


@torch.no_grad()
def simplify_p5(model):
    assert model.model[-1].f == [15, 18, 21]
    names = (*SPATIAL, *POINTWISE)
    for name in names:
        layer = model.model.get_submodule(name)
        source = layer.conv
        old_kernel = 3 if name in SPATIAL else 1
        assert source.kernel_size == (old_kernel, old_kernel) and source.groups == 1 and source.bias is None
        kernel = 1
        groups = 4 if name in POINTWISE else 1
        weight = source.weight
        if kernel != old_kernel:
            weight = weight.sum((2, 3), keepdim=True)
        # For each output group keep its matching input slice from the pretrained weights.
        chunks = [w.chunk(groups, 1)[i] for i, w in enumerate(weight.chunk(groups, 0))]
        conv = torch.nn.Conv2d(source.in_channels, source.out_channels, kernel, source.stride,
                               padding=kernel // 2, groups=groups, bias=False,
                               device=weight.device, dtype=weight.dtype)
        conv.weight.copy_(torch.cat(chunks))
        layer.conv = conv.train(source.training)
