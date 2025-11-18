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
    global _mqtt_client

    if _mqtt_client is not None:
        return _mqtt_client

    # 1) MQTT URL 만들기
    # .env 에 MQTT_URL 이 있으면 그대로 사용
    mqtt_url = getattr(settings, "mqtt_url", "")

    # 없으면 예전 스타일 환경변수로 조합
    if not mqtt_url:
        host = getattr(settings, "mqtt_host", "") or getattr(settings, "mqtt_broker_host", "")
        port = getattr(settings, "mqtt_port", 1883) or getattr(settings, "mqtt_broker_port", 1883)
        if host:
            mqtt_url = f"tcp://{host}:{port}"

    if not mqtt_url:
        # URL 없으면 MQTT 사용 안 함
        return None

    username = getattr(settings, "mqtt_username", "") or getattr(settings, "mqtt_user", "")
    password = getattr(settings, "mqtt_password", "")

    client = MqttClient(url=mqtt_url, username=username, password=password)
    client.connect()  # ← 여기서 실제로 self.client 를 세팅
    _mqtt_client = client
    return _mqtt_client

def get_notifier() -> Notifier:
    global _notifier

    if _notifier is not None:
        return _notifier

    http = None
    if getattr(settings, "spring_notify_url", ""):
        http = HttpClient(timeout=getattr(settings, "spring_timeout", 5.0))

    mqtt = get_mqtt_client()

    topic = getattr(settings, "mqtt_topic", "") or getattr(settings, "mqtt_topic_result", "")
    qos = int(getattr(settings, "mqtt_qos", 1))

    _notifier = Notifier(
        http=http,
        mqtt=mqtt,
        spring_url=getattr(settings, "spring_notify_url", ""),
        topic=topic,
        qos=qos,
    )
    return _notifier
