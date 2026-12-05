"""PotholeBAF-Net for RGB images, reconstructed from Alghamdi & Qasim (2026).

The paper specifies the fusion equations and stage widths, but not every
internal width or attention kernel. The choices used here are explicit below.
The forward method returns logits, so training can use BCEWithLogitsLoss.
"""

from pathlib import Path

import torch
from torch import Tensor, nn
from torch.nn import functional as F
from torchvision.models import EfficientNet_B3_Weights, efficientnet_b3


class ConvBNAct(nn.Sequential):
    """Convolution, batch normalization and SiLU with size-preserving padding."""

    def __init__(self, in_channels, out_channels, kernel_size=1, dilation=1, groups=1):
        super().__init__(
            nn.Conv2d(
                in_channels, out_channels, kernel_size,
                padding=(kernel_size // 2) * dilation,
                dilation=dilation, groups=groups, bias=False,
            ),
            nn.BatchNorm2d(out_channels),
            nn.SiLU(),
        )


class DSConvBNAct(nn.Sequential):
    """Depthwise 3×3 and pointwise 1×1, each followed by BN and SiLU (Eq. 31)."""

    def __init__(self, in_channels, out_channels, dilation=1):
        super().__init__(
            ConvBNAct(in_channels, in_channels, 3, dilation, groups=in_channels),
            ConvBNAct(in_channels, out_channels),
        )


class ResidualDSBlock(nn.Module):
    def __init__(self, channels, dilation=1):
        super().__init__()
        self.refine = nn.Sequential(
            DSConvBNAct(channels, channels, dilation),
            DSConvBNAct(channels, channels),
        )

    def forward(self, x):
        return x + self.refine(x)


class LiteCBAM(nn.Module):
    """Lightweight channel/spatial gates. Reduction and spatial kernel are reconstruction choices."""

    def __init__(self, channels):
        super().__init__()
        hidden = max(8, channels // 16)
        self.channel = nn.Sequential(
            nn.Conv2d(channels, hidden, 1),
            nn.SiLU(),
            nn.Conv2d(hidden, channels, 1),
        )
        self.spatial = nn.Conv2d(2, 1, kernel_size=7, padding=3, bias=False)

    def forward(self, x):
        avg = F.adaptive_avg_pool2d(x, 1)
        peak = F.adaptive_max_pool2d(x, 1)
        channel_weight = torch.sigmoid(self.channel(avg) + self.channel(peak))
        spatial_input = torch.cat([x.mean(dim=1, keepdim=True), x.amax(dim=1, keepdim=True)], dim=1)
        spatial_weight = torch.sigmoid(self.spatial(spatial_input))
        return x * channel_weight * spatial_weight


class TransformerBridge(nn.Module):
    def __init__(self, in_channels):
        super().__init__()
        self.project = ConvBNAct(in_channels, 256)
        # Independent, pre-normalized layers as specified in Section 3.5.2.
        self.transformer = nn.Sequential(*[
            nn.TransformerEncoderLayer(
                d_model=256, nhead=4, dim_feedforward=512, dropout=0.05,
                activation="gelu", batch_first=True, norm_first=True,
            )
            for _ in range(2)
        ])
        self.local = ResidualDSBlock(256, dilation=2)

    def forward(self, x):
        projected = self.project(x)
        tokens = projected.flatten(2).transpose(1, 2)
        encoded = self.transformer(tokens).transpose(1, 2).reshape_as(projected)
        return self.local(encoded)


class BoundaryAwareFusion(nn.Module):
    def __init__(self, decoder_channels, skip_channels, out_channels, dilation):
        super().__init__()
        # Section 3.5.3 specifies the operations, but omits the hidden boundary width.
        boundary_channels = max(8, skip_channels // 4)
        self.boundary = nn.Sequential(
            ConvBNAct(skip_channels, boundary_channels, 3),
            nn.Conv2d(boundary_channels, 1, 1),
            nn.Sigmoid(),
        )
        self.skip_attention = LiteCBAM(skip_channels)
        self.skip_project = ConvBNAct(skip_channels, out_channels)
        self.decoder_project = ConvBNAct(decoder_channels, out_channels)
        self.gate = nn.Sequential(
            nn.Conv2d(2 * out_channels, out_channels, 1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.Sigmoid(),
        )
        self.refine = nn.Sequential(
            ResidualDSBlock(out_channels, dilation=dilation),
            LiteCBAM(out_channels),
        )

    def forward(self, decoder, skip):
        # Use the skip size for 72 -> 143 (572 is not divisible by 32).
        decoder = F.interpolate(decoder, size=skip.shape[-2:], mode="bilinear", align_corners=False)
        x = self.decoder_project(decoder)
        enhanced = self.skip_attention(skip) * (1 + self.boundary(skip))
        s = self.skip_project(enhanced)
        gate = self.gate(torch.cat([x, s], dim=1))
        return self.refine(gate * x + (1 - gate) * s)


class PotholeBAFNet(nn.Module):
    """EfficientNet-B3, a two-layer transformer bridge, four BAF blocks, and a binary head."""

    def __init__(self, pretrained: bool = True):
        super().__init__()
        local_weights = Path(__file__).resolve().parent.parent / "pesos" / "efficientnet_b3_rwightman-b3899882.pth"
        if pretrained and local_weights.is_file():
            backbone = efficientnet_b3(weights=None)
            backbone.load_state_dict(torch.load(local_weights, map_location="cpu", weights_only=True))
        else:
            weights = EfficientNet_B3_Weights.IMAGENET1K_V1 if pretrained else None
            backbone = efficientnet_b3(weights=weights)
        # Stem and all seven MBConv stages; the ImageNet classification head is omitted.
        self.encoder = backbone.features[:8]
        self.bridge = TransformerBridge(384)
        self.decoder = nn.ModuleList([
            BoundaryAwareFusion(256, 136, 192, dilation=1),
            BoundaryAwareFusion(192, 48, 128, dilation=2),
            BoundaryAwareFusion(128, 32, 80, dilation=1),
            BoundaryAwareFusion(80, 40, 48, dilation=2),
        ])
        self.head = nn.Sequential(
            ResidualDSBlock(48),
            DSConvBNAct(48, 24),
            nn.Conv2d(24, 1, 1),
        )

    def forward(self, image: Tensor) -> Tensor:
        """Return one logit per input pixel, e.g. [B, 3, 572, 572] -> [B, 1, 572, 572]."""
        x = image
        skips = []
        for index, stage in enumerate(self.encoder):
            x = stage(x)
            if index in (0, 2, 3, 5):
                skips.append(x)
        x = self.bridge(x)
        for layer, skip in zip(self.decoder, reversed(skips)):
            x = layer(x, skip)
        logits = self.head(x)
        return F.interpolate(logits, size=image.shape[-2:], mode="bilinear", align_corners=False)
