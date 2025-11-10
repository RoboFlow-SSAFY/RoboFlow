# app/services/notifier.py
from __future__ import annotations
from typing import Optional, Dict, Any

class Notifier:
    """
    스프링 HTTP와 MQTT를 동시에(가능하면) 통지하는 어댑터.
    각 클라이언트가 None이면 해당 채널은 자동 스킵.
    """
    def __init__(
        self,
        http: Optional["HttpClient"],
        mqtt: Optional["MqttClient"],
        spring_url: str = "",
        mqtt_topic: str = "",
        mqtt_qos: int = 1,
    ) -> None:
        self.http = http
        self.mqtt = mqtt
        self.spring_url = spring_url
        self.mqtt_topic = mqtt_topic
        self.mqtt_qos = mqtt_qos

    async def notify_all(self, payload: Dict[str, Any]) -> None:
        # Spring
        if self.http and self.spring_url:
            try:
                await self.http.post_json(self.spring_url, payload)
            except Exception as e:
                print(f"[WARN] notify spring failed: {e}")

        # MQTT
        if self.mqtt and self.mqtt_topic:
            try:
                self.mqtt.publish_json(self.mqtt_topic, payload, qos=self.mqtt_qos)
            except Exception as e:
                print(f"[WARN] publish mqtt failed: {e}")
