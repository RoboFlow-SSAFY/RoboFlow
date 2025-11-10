import torch
import torch.nn.functional as F
from typing import Dict
from PIL import Image

from .model_mt import InductorMT, load_checkpoint
from .transforms import build_tf_center, build_tf_square
from ..settings import settings


class InferencePipeline:
    def __init__(self, ckpt_path: str, device: torch.device):
        ckpt = load_checkpoint(ckpt_path)
        self.backbone = ckpt.get("backbone", "efficientnet_b2")
        self.img_size = int(ckpt.get("img", 384))
        base_t = float(ckpt.get("threshold_defect", 0.5))

        # .env 값이 있으면 우선
        self.th_high = (
            settings.thresh_high if settings.thresh_high is not None else base_t
        )
        self.th_low = (
            settings.thresh_low
            if settings.thresh_low is not None
            else max(0.0, base_t - 0.02)
        )

        self.model = InductorMT(self.backbone)
        self.model.load_state_dict(ckpt["state_dict"], strict=True)
        self.model.to(device).eval()
        self.device = device

        self.tfs = [build_tf_center(self.img_size), build_tf_square(self.img_size)]

    @torch.inference_mode()
    def infer_pil(self, img: Image.Image) -> Dict:
        img = img.convert("RGB")
        type_logits_sum = None
        def_logit_sum = 0.0

        for tf in self.tfs:
            x = tf(img).unsqueeze(0).to(self.device, non_blocking=True)
            for flip in (False, True):
                xi = torch.flip(x, dims=[3]) if flip else x
                with torch.cuda.amp.autocast(enabled=(self.device.type == "cuda")):
                    t_logits, d_logit = self.model(xi)
                type_logits_sum = (
                    t_logits if type_logits_sum is None else type_logits_sum + t_logits
                )
                def_logit_sum += d_logit

        n = len(self.tfs) * 2
        t_logits = type_logits_sum / n
        d_logit = def_logit_sum / n

        p_def = torch.sigmoid(d_logit)[0].item()
        p_type = F.softmax(t_logits, dim=1)[0]

        if p_def >= self.th_high:
            final = "defect"
        elif p_def >= self.th_low:
            final = "hold"
        else:
            final = "101_top" if int(torch.argmax(p_type)) == 0 else "701_top"

        probs = {
            "defect": float(p_def),
            "101_top": float(p_type[0].item()),
            "701_top": float(p_type[1].item()),
        }
        return {"final": final, "probs": probs}
