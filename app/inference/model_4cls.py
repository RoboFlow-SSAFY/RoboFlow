# app/inference/model_4cls.py

from typing import Dict, Any, List

import torch
from torch import nn
from torchvision import models


class Inductor4Cls(nn.Module):
    """
    EfficientNet-B0 기반 4클래스 분류 모델.
    학습 때 썼던 구조와 동일한 state_dict 키를 맞추기 위해
    원본 EfficientNet의 서브모듈 이름(features, avgpool, classifier)을 그대로 사용.
    """

    def __init__(self, num_classes: int):
        super().__init__()
        base = models.efficientnet_b0(weights=None)
        in_features = base.classifier[1].in_features
        base.classifier[1] = nn.Linear(in_features, num_classes)

        # 여기서 그대로 꺼내서 달아주면
        # state_dict 키가 "features.*", "classifier.*"로 맞춰짐
        self.features = base.features
        self.avgpool = base.avgpool
        self.classifier = base.classifier

    def forward(self, x):
        x = self.features(x)
        x = self.avgpool(x)
        x = torch.flatten(x, 1)
        x = self.classifier(x)
        return x


def load_4cls_checkpoint(path: str, device: torch.device) -> Dict[str, Any]:
    """
    학습에서 저장한 checkpoint 로드.

    - 내가 준 학습코드처럼 저장한 경우:
        {"model_state": state_dict, "class_names": [...], ...}
    - 예전 코드처럼 "state_dict" 키로 저장한 경우도 지원:
        {"state_dict": state_dict, ...}
    - 아니면 곧바로 state_dict만 들어있을 수도 있음.
    """
    ckpt = torch.load(path, map_location=device)

    if isinstance(ckpt, dict):
        if "model_state" in ckpt:
            state = ckpt["model_state"]
        elif "state_dict" in ckpt:
            state = ckpt["state_dict"]
        else:
            # dict지만 안에 바로 weight들이 들어있을 수도 있음
            state = ckpt
        class_names: List[str] = ckpt.get(
            "class_names",
            ["101_normal", "101_defect", "701_normal", "701_defect"],
        )
    else:
        # 그냥 state_dict만 저장한 경우
        state = ckpt
        class_names = ["101_normal", "101_defect", "701_normal", "701_defect"]

    return {
        "state_dict": state,
        "class_names": class_names,
    }
