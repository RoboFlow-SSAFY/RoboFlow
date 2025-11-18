# app/api/health.py
from fastapi import APIRouter, Depends

from ..inference.pipeline import InferencePipeline
from ..settings import settings
from ..di import get_pipeline

router = APIRouter(prefix="/ai", tags=["health"])


@router.get("/health")
def health(pipe: InferencePipeline = Depends(get_pipeline)):
    """
    서버 상태 및 4클래스 분류 모델 로딩 정보 확인용.
    """
    return {
        "status": "ok",
        "model": {
            "ckpt_path": settings.ckpt_path,
            "device": str(pipe.device),
            "img_size": pipe.img_size,
            "center_crop_ratio": pipe.center_crop_ratio,
            "num_classes": len(pipe.class_names),
            "class_names": pipe.class_names,
        },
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
        },
    }
