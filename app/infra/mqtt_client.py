# infra/mqtt_client.py
import json
import logging
import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)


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
        # 여기부터 로그 추가
        if not self.client:
            logger.warning(
                f"[MQTT] publish_text skipped (client is None) topic={topic} text={text!r}"
            )
            return
        if not text:
            logger.warning("[MQTT] publish_text skipped (empty text)")
            return

        try:
            logger.info(
                f"[MQTT] publish_text topic={topic} payload={text!r} qos={qos}"
            )
            info = self.client.publish(topic, text, qos=qos)
            # 비동기지만, 최소한 결과코드는 확인
            logger.info(
                f"[MQTT] publish_text result mid={info.mid} rc={info.rc}"
            )
        except Exception as e:
            logger.exception(f"[MQTT] publish_text failed: {e}")

    def connect(self):
        if not self.url:
            logger.warning("[MQTT] connect skipped (empty url)")
            return
        try:
            host, port = parse_mqtt_url(self.url)
            logger.info(
                f"[MQTT] connect try url={self.url} host={host} port={port} username={self.username}"
            )

            c = mqtt.Client(client_id="fastapi-infer", clean_session=True)
            if self.username:
                c.username_pw_set(self.username, self.password or None)
            # 비동기 접속 + loop_start
            c.connect_async(host, port, keepalive=30)
            c.loop_start()
            self.client = c
            logger.info("[MQTT] connect_async called, loop_start() done")

        except Exception as e:
            logger.exception(f"[MQTT] connect failed: {e}")
            self.client = None

    def publish_json(self, topic: str, payload: dict, qos: int = 1):
        if not self.client:
            logger.warning(
                f"[MQTT] publish_json skipped (client is None) topic={topic} payload={payload}"
            )
            return
        try:
            msg = json.dumps(payload).encode("utf-8")
            logger.info(
                f"[MQTT] publish_json topic={topic} payload={payload} qos={qos}"
            )
            info = self.client.publish(topic, msg, qos=qos)
            logger.info(
                f"[MQTT] publish_json result mid={info.mid} rc={info.rc}"
            )
        except Exception as e:
            logger.exception(f"[MQTT] publish_json failed: {e}")

    def close(self):
        if self.client:
            try:
                logger.info("[MQTT] closing client")
                self.client.loop_stop()
                self.client.disconnect()
            except Exception as e:
                logger.exception(f"[MQTT] close failed: {e}")
            self.client = None
