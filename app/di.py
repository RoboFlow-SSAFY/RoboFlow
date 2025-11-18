# app/di.py
from __future__ import annotations

from typing import Optional

import torch

from .settings import settings
from .infra.http_client import HttpClient
from .infra.mqtt_client import MqttClient
from .infra.notifier import Notifier
from .inference.pipeline import InferencePipeline
from .inference.model_yolo import YoloDefect


# 모듈 단위 싱글톤 객체들
_pipeline: Optional[InferencePipeline] = None
_yolo: Optional[YoloDefect] = None
_http_client: Optional[HttpClient] = None
_mqtt_client: Optional[MqttClient] = None
_notifier: Optional[Notifier] = None


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_pipeline() -> InferencePipeline:
    """4클래스 분류 파이프라인 싱글톤."""
    global _pipeline
    if _pipeline is None:
        device = get_device()
        _pipeline = InferencePipeline(settings.ckpt_path, device)
    return _pipeline


def get_yolo() -> Optional[YoloDefect]:
    """
    YOLO 결함 탐지 모델 싱글톤.
    이번 /ai/predict에서는 사용 안 하지만, 기존 코드 호환을 위해 남겨둠.
    """
    global _yolo
    if _yolo is None and settings.yolo_model_path:
        _yolo = YoloDefect(settings.yolo_model_path, settings.yolo_conf_defect)
    return _yolo


def get_http_client() -> Optional[HttpClient]:
    """Spring 알림용 httpx 클라이언트 싱글톤."""
    global _http_client
    if _http_client is None and settings.spring_notify_url:
        _http_client = HttpClient(timeout=settings.spring_timeout)
    return _http_client


def get_mqtt_client() -> Optional[MqttClient]:
    """MQTT 클라이언트 싱글톤."""
    global _mqtt_client
    if _mqtt_client is None and settings.mqtt_broker_host:
        url = f"tcp://{settings.mqtt_broker_host}:{settings.mqtt_broker_port}"
        _mqtt_client = MqttClient(
            url=url,
            username=settings.mqtt_username,
            password=settings.mqtt_password,
        )
    return _mqtt_client


def get_notifier() -> Notifier:
    """Spring + MQTT 모두 한 번에 보내는 Notifier 싱글톤."""
    global _notifier
    if _notifier is None:
        http = get_http_client()
        mqtt = get_mqtt_client()
        _notifier = Notifier(
            http=http,
            mqtt=mqtt,
            spring_url=settings.spring_notify_url,
            topic=settings.mqtt_topic,
            qos=settings.mqtt_qos,
        )
    return _notifier
