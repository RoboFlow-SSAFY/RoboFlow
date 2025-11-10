from ultralytics import YOLO
from PIL import Image
from typing import Dict

class YoloDefect:
    def __init__(self, model_path: str, conf: float):
        self.model = YOLO(model_path)
        self.conf = conf

    def infer_pil(self, img: Image.Image) -> Dict:
        r = self.model.predict(img, conf=self.conf, verbose=False)[0]
        num, mx = 0, 0.0
        if r.boxes is not None and len(r.boxes) > 0:
            for cls_id, c in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist()):
                if int(cls_id) == 1:
                    num += 1; mx = max(mx, float(c))
        return {"has_defect": num > 0, "num_defects": num, "max_conf": mx if num else 0.0}
