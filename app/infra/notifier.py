# app/infra/notifier.py
from typing import Optional

from .http_client import HttpClient
from .mqtt_client import MqttClient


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
            return

        # build_payload 에서 넣어준 code (예: "A0", "B1")
        code = payload.get("code")

        body = {
            "code": code,
        }
        await self.http.post_json(self.spring_url, body)

    def notify_mqtt(self, payload: dict):
        """MQTT(아두이노)에는 A0/A1/B0/B1 코드만 '문자열'로 전송."""
        if not self.mqtt or not self.topic:
            return
        code = (payload or {}).get("code")
        if not code:
            return
        code = str(code).strip().upper()  # 안전하게 보정
        self.mqtt.publish_text(self.topic, code, qos=self.qos)