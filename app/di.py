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

# 모듈 단위 싱글톤
_pipeline: Optional[InferencePipeline] = None
_yolo: Optional[YoloDefect] = None
_http_client: Optional[HttpClient] = None
_mqtt_client: Optional[MqttClient] = None
_notifier: Optional[Notifier] = None


def _get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_pipeline() -> InferencePipeline:
    """멀티태스크 인덕터 파이프라인 싱글톤."""
    global _pipeline
    if _pipeline is None:
        device = _get_device()
        _pipeline = InferencePipeline(settings.ckpt_path, device)
    return _pipeline


def get_yolo() -> YoloDefect:
    """YOLO 결함 감지 모델 싱글톤."""
    global _yolo
    if _yolo is None:
        _yolo = YoloDefect(settings.yolo_model_path, settings.yolo_conf_defect)
    return _yolo


def get_http_client() -> Optional[HttpClient]:
    """Spring 서버용 HTTP 클라이언트 (없으면 None)."""
    global _http_client
    if not settings.spring_notify_url:
        return None
    if _http_client is None:
        _http_client = HttpClient(settings.spring_timeout)
    return _http_client


def get_mqtt_client() -> Optional[MqttClient]:
    """Mosquitto(Aduino)용 MQTT 클라이언트 (없으면 None)."""
    global _mqtt_client
    if not settings.mqtt_broker_host or not settings.mqtt_topic:
        return None

    if _mqtt_client is None:
        url = f"tcp://{settings.mqtt_broker_host}:{settings.mqtt_broker_port}"
        c = MqttClient(url, settings.mqtt_username, settings.mqtt_password)
        c.connect()  # 내부에서 connect_async + loop_start, 실패해도 None 처리
        _mqtt_client = c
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
