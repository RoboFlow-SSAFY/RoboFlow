# app/inference/pipeline.py
from typing import Dict, Any, List

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms

from .model_4cls import Inductor4Cls, load_4cls_checkpoint
from ..settings import settings


class InferencePipeline:
    """
    4클래스 분류 파이프라인:
      - 입력 이미지 중앙을 짧은 변 기준 40% 정사각형으로 crop
      - 320x320 Resize
      - EfficientNet-B0 4클래스 분류
      - 클래스 이름을 A0/A1/B0/B1 코드로 매핑
    """

    def __init__(self, ckpt_path: str, device: torch.device):
        self.device = device
        self.center_crop_ratio: float = 0.4
        self.img_size: int = 320

        ckpt = load_4cls_checkpoint(ckpt_path, device)
        self.class_names: List[str] = ckpt["class_names"]
        num_classes = len(self.class_names)

        self.model = Inductor4Cls(num_classes=num_classes)
        self.model.load_state_dict(ckpt["state_dict"])
        self.model.to(self.device)
        self.model.eval()

        # 학습 때 쓴 것과 동일한 Normalize
        self.tf = transforms.Compose([
            transforms.Resize((self.img_size, self.img_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=(0.485, 0.456, 0.406),
                std=(0.229, 0.224, 0.225),
            ),
        ])

    def _center_crop_ratio(self, img: Image.Image) -> Image.Image:
        """
        원본 이미지 중앙을 짧은 변 * center_crop_ratio 만큼 정사각형으로 잘라냄.
        (학습 데이터 만들 때 0.4로 자른 것과 동일한 방식)
        """
        w, h = img.size
        side = int(min(w, h) * self.center_crop_ratio)

        cx, cy = w // 2, h // 2
        left = max(cx - side // 2, 0)
        top = max(cy - side // 2, 0)
        right = min(left + side, w)
        bottom = min(top + side, h)

        return img.crop((left, top, right, bottom))

    def _class_to_code(self, cls_name: str) -> str:
        """
        클래스 이름 -> A0/A1/B0/B1 코드로 변환.

        규칙:
          - 101_xxx -> settings.type_code_101 (기본 A)
          - 701_xxx -> settings.type_code_701 (기본 B)
          - *_normal -> 0
          - *_defect -> 1
        """
        name = cls_name.lower()

        # 타입 코드
        if "101" in name:
            type_code = settings.type_code_101
        elif "701" in name:
            type_code = settings.type_code_701
        else:
            # 혹시 이상한 이름이면 A/B 구분 못하니 A로 fallback
            type_code = settings.type_code_101

        # 정상/불량
        if "defect" in name or "ng" in name:
            status_code = "1"
        else:
            status_code = "0"

        return f"{type_code}{status_code}"

    def predict(self, img: Image.Image) -> Dict[str, Any]:
        """
        단일 이미지에 대해 추론 수행.
        반환:
          {
            "final": "A0" / "A1" / "B0" / "B1",
            "code": 동일한 코드,
            "pred_class": "101_normal" 등,
            "probs": {"101_normal": 0.xx, ...}
          }
        """
        # 1) 중앙 crop
        img_c = self._center_crop_ratio(img)

        # 2) 전처리
        x = self.tf(img_c).unsqueeze(0).to(self.device)

        # 3) 추론
        with torch.no_grad():
            logits = self.model(x)
            probs = F.softmax(logits, dim=1)[0].cpu()

        # 4) 최종 클래스 및 코드
        pred_idx = int(torch.argmax(probs).item())
        pred_class = self.class_names[pred_idx]
        code = self._class_to_code(pred_class)

        probs_dict: Dict[str, float] = {
            cls: float(probs[i].item())
            for i, cls in enumerate(self.class_names)
        }

        return {
            "final": code,
            "code": code,
            "pred_class": pred_class,
            "probs": probs_dict,
        }
