from .http_client import HttpClient
from .mqtt_client import MqttClient


class Notifier:
    def __init__(
        self,
        http: HttpClient | None,
        mqtt: MqttClient | None,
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
        if self.http and self.spring_url:
            try:
                await self.http.post_json(self.spring_url, payload)
            except Exception:
                # 로깅만 하고 무시
                pass

    def notify_mqtt(self, payload: dict):
        if self.mqtt and self.topic:
            try:
                self.mqtt.publish_json(self.topic, payload, qos=self.qos)
            except Exception:
                pass
