# app/infra/yolo_defect.py
from typing import Dict
from PIL import Image
from ultralytics import YOLO

class YoloDefect:
    """
    Ultralytics YOLO를 감싸는 간단한 래퍼.
    .infer(img) -> {"has_defect": bool, "num_defects": int, "max_conf": float}
    """
    def __init__(self, model_path: str, conf: float = 0.5, target_cls_id: int = 1):
        # target_cls_id: Scratch_Defect 클래스 id (기본 1)
        self.model = YOLO(model_path)
        self.conf = conf
        self.target_cls_id = target_cls_id

    def infer(self, img: Image.Image) -> Dict:
        # img는 PIL.Image
        results = self.model.predict(img, conf=self.conf, verbose=False)
        r = results[0]

        num_defects = 0
        max_conf = 0.0

        if getattr(r, "boxes", None) is not None and len(r.boxes) > 0:
            cls_list = r.boxes.cls.tolist()
            conf_list = r.boxes.conf.tolist()
            for cls_id, c in zip(cls_list, conf_list):
                if int(cls_id) == int(self.target_cls_id):
                    num_defects += 1
                    if c > max_conf:
                        max_conf = float(c)

        return {
            "has_defect": num_defects > 0,
            "num_defects": num_defects,
            "max_conf": max_conf if num_defects > 0 else 0.0,
        }
