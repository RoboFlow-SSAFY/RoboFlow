# app/infra/notifier.py
import logging
from typing import Optional

from .http_client import HttpClient
from .mqtt_client import MqttClient

logger = logging.getLogger(__name__)


class Notifier:
    def __init__(
        self,
        http: Optional[HttpClient],
        mqtt: Optional[MqttClient],
        spring_url: str,
        topic: str,
        qos: int,
    ):
        self.http = http
        self.mqtt = mqtt
        self.spring_url = spring_url
        self.topic = topic
        self.qos = qos

    async def notify_spring(self, payload: dict):
        """스프링 서버에는 A0/A1/B0/B1 코드만 전송."""
        if not self.http or not self.spring_url:
            logger.warning(
                "[Notifier] notify_spring skipped (http client or spring_url missing)"
            )
            return

        code = payload.get("code")
        body = {"code": code}

        logger.info(
            f"[Notifier] notify_spring url={self.spring_url} body={body}"
        )
        await self.http.post_json(self.spring_url, body)

    def notify_mqtt(self, payload: dict):
        """MQTT(아두이노)에는 A0/A1/B0/B1 코드만 '문자열'로 전송."""
        if not self.mqtt or not self.topic:
            logger.warning(
                "[Notifier] notify_mqtt skipped (mqtt client or topic missing)"
            )
            return

        code = (payload or {}).get("code")
        if not code:
            logger.warning(
                f"[Notifier] notify_mqtt skipped (no 'code' in payload) payload={payload}"
            )
            return

        code = str(code).strip().upper()
        logger.info(
            f"[Notifier] notify_mqtt topic={self.topic} code={code}"
        )
        self.mqtt.publish_text(self.topic, code, qos=self.qos)
