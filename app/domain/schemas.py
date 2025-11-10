# app/domain/schemas.py
from typing import Dict
from pydantic import BaseModel


class PredictOut(BaseModel):
    final: str
    probs: Dict[str, float]
    latency_ms: float
    yolo_has_defect: bool
    yolo_num_defects: int
    yolo_max_conf: float
    latency_yolo_ms: float
