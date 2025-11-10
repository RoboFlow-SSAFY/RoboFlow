# app/api/health.py
from fastapi import APIRouter, Depends

from ..inference.pipeline import InferencePipeline
from ..inference.model_yolo import YoloDefect
from ..settings import settings
from ..di import get_pipeline, get_yolo

router = APIRouter(prefix="", tags=["health"])


@router.get("/health")
def health(
    pipe: InferencePipeline = Depends(get_pipeline),
    yolo: YoloDefect = Depends(get_yolo),
):
    return {
        "status": "ok",
        "backbone": pipe.backbone,
        "img_size": pipe.img_size,
        "threshold_high": pipe.th_high,
        "threshold_low": pipe.th_low,
        "ckpt_path": settings.ckpt_path,
        "yolo_model_path": settings.yolo_model_path,
        "yolo_conf_defect": settings.yolo_conf_defect,
        "spring_notify_url": settings.spring_notify_url,
        "mqtt": {
            "broker_host": settings.mqtt_broker_host,
            "broker_port": settings.mqtt_broker_port,
            "topic": settings.mqtt_topic,
            "qos": settings.mqtt_qos,
        },
        "ab_code": {
            "type_101": settings.type_code_101,
            "type_701": settings.type_code_701,
            "hold_is_defect": settings.hold_is_defect,
        },
    }
