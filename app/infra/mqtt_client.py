# infra/mqtt_client.py
import json
import paho.mqtt.client as mqtt


def parse_mqtt_url(url: str) -> tuple[str, int]:
    assert url.startswith("tcp://"), "MQTT URL must start with tcp://"
    host_port = url[6:]
    if ":" in host_port:
        host, port = host_port.split(":", 1)
        return host, int(port)
    return host_port, 1883


class MqttClient:
    def __init__(self, url: str, username: str = "", password: str = ""):
        self.url = url
        self.username = username
        self.password = password
        self.client: mqtt.Client | None = None
    def publish_text(self, topic: str, text: str, qos: int = 1):
        if self.client and text:
            # 문자열 그대로(UTF-8) 전송
            self.client.publish(topic, text, qos=qos)
    def connect(self):
        if not self.url:
            return
        try:
            host, port = parse_mqtt_url(self.url)
            c = mqtt.Client(client_id="fastapi-infer", clean_session=True)
            if self.username:
                c.username_pw_set(self.username, self.password or None)
            # 비동기 접속 + loop_start: 안 붙어도 FastAPI 안 죽게
            c.connect_async(host, port, keepalive=30)
            c.loop_start()
            self.client = c
        except Exception:
            self.client = None

    def publish_json(self, topic: str, payload: dict, qos: int = 1):
        if not self.client:
            return
        try:
            msg = json.dumps(payload).encode("utf-8")
            self.client.publish(topic, msg, qos=qos)
        except Exception:
            pass

    def close(self):
        if self.client:
            try:
                self.client.loop_stop()
                self.client.disconnect()
            except Exception:
                pass
            self.client = None
