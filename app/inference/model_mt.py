import torch, timm
from torch import nn

class InductorMT(nn.Module):
    def __init__(self, backbone: str):
        super().__init__()
        self.backbone = timm.create_model(backbone, pretrained=False, num_classes=0, global_pool="avg")
        f = self.backbone.num_features
        self.head_type = nn.Linear(f, 2)
        self.head_def  = nn.Linear(f, 1)

    def forward(self, x):
        h = self.backbone(x)
        return self.head_type(h), self.head_def(h).squeeze(1)

def load_checkpoint(path: str):
    try:
        return torch.load(path, map_location="cpu", weights_only=True)
    except TypeError:
        return torch.load(path, map_location="cpu")
