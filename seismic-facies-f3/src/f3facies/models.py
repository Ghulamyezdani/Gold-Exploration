"""CNN architectures for section-based seismic facies segmentation.

* ``EncDec``  - encoder-decoder *without* skip connections (in the spirit of the section-based
               deconvnet baseline of Alaudah et al., 2019). Boundaries must be rebuilt from the
               bottleneck only, so they come out blurry.
* ``UNet``    - same encoder, but decoder levels are concatenated with encoder features (skips),
               which preserves thin layers and sharp facies boundaries.
* ``ResUNet`` - U-Net with residual blocks and a dilated (atrous) context module at the bottleneck,
               giving a larger receptive field for laterally continuous facies.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def conv_bn(i: int, o: int, dilation: int = 1) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv2d(i, o, 3, padding=dilation, dilation=dilation, bias=False),
        nn.BatchNorm2d(o),
        nn.ReLU(inplace=True),
    )


class DoubleConv(nn.Module):
    def __init__(self, i: int, o: int, dropout: float = 0.0):
        super().__init__()
        self.body = nn.Sequential(conv_bn(i, o), nn.Dropout2d(dropout) if dropout else nn.Identity(), conv_bn(o, o))

    def forward(self, x):
        return self.body(x)


class ResBlock(nn.Module):
    def __init__(self, i: int, o: int, dropout: float = 0.0):
        super().__init__()
        self.c1 = conv_bn(i, o)
        self.drop = nn.Dropout2d(dropout) if dropout else nn.Identity()
        self.c2 = nn.Sequential(nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o))
        self.skip = nn.Identity() if i == o else nn.Sequential(nn.Conv2d(i, o, 1, bias=False), nn.BatchNorm2d(o))

    def forward(self, x):
        return F.relu(self.c2(self.drop(self.c1(x))) + self.skip(x), inplace=True)


class DilatedContext(nn.Module):
    """Parallel dilated convolutions (ASPP-like) summed back into the bottleneck."""

    def __init__(self, c: int, rates=(1, 2, 4, 8)):
        super().__init__()
        self.branches = nn.ModuleList([conv_bn(c, c // 2, d) for d in rates])
        self.fuse = nn.Sequential(nn.Conv2d(len(rates) * (c // 2), c, 1, bias=False), nn.BatchNorm2d(c))

    def forward(self, x):
        return F.relu(x + self.fuse(torch.cat([b(x) for b in self.branches], 1)), inplace=True)


class _Base(nn.Module):
    def __init__(self, in_ch: int, n_classes: int, base: int, depth: int, block, skips: bool,
                 dropout: float, context: bool):
        super().__init__()
        ch = [base * 2 ** k for k in range(depth + 1)]
        self.skips = skips
        self.enc = nn.ModuleList([block(in_ch, ch[0])] + [block(ch[k], ch[k + 1], dropout if k == depth - 1 else 0.0)
                                                          for k in range(depth)])
        self.context = DilatedContext(ch[-1]) if context else nn.Identity()
        self.up = nn.ModuleList([nn.ConvTranspose2d(ch[k + 1], ch[k], 2, stride=2) for k in range(depth)])
        self.dec = nn.ModuleList([block(2 * ch[k] if skips else ch[k], ch[k]) for k in range(depth)])
        self.head = nn.Conv2d(ch[0], n_classes, 1)
        self.multiple = 2 ** depth

    def forward(self, x):
        feats = []
        for k, e in enumerate(self.enc):
            x = e(x if k == 0 else F.max_pool2d(x, 2))
            feats.append(x)
        x = self.context(x)
        for k in range(len(self.dec) - 1, -1, -1):
            x = self.up[k](x)
            if self.skips:
                x = torch.cat([x, feats[k]], 1)
            x = self.dec[k](x)
        return self.head(x)


class EncDec(_Base):
    def __init__(self, in_ch=1, n_classes=6, base=16, depth=4, dropout=0.1):
        super().__init__(in_ch, n_classes, base, depth, DoubleConv, skips=False, dropout=dropout, context=False)


class UNet(_Base):
    def __init__(self, in_ch=1, n_classes=6, base=16, depth=4, dropout=0.1):
        super().__init__(in_ch, n_classes, base, depth, DoubleConv, skips=True, dropout=dropout, context=False)


class ResUNet(_Base):
    def __init__(self, in_ch=1, n_classes=6, base=16, depth=4, dropout=0.1):
        super().__init__(in_ch, n_classes, base, depth, ResBlock, skips=True, dropout=dropout, context=True)


ARCHS = {"encdec": EncDec, "unet": UNet, "resunet": ResUNet}


def build_model(arch: str, **kw) -> nn.Module:
    return ARCHS[arch](**kw)


def count_params(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters())
