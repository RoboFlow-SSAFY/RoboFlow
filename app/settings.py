from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 멀티태스크 / YOLO 모델 설정
    ckpt_path: str = "runs_mt_v2/inductor_mt_best.pt"
    yolo_model_path: str = "best.pt"
    yolo_conf_defect: float = 0.5

    # 불량 임계값 (ckpt 값 override)
    thresh_high: float | None = None   # env: THRESH_HIGH
    thresh_low: float | None = None    # env: THRESH_LOW

    # 스프링 서버 알림
    spring_notify_url: str = ""        # env: SPRING_NOTIFY_URL
    spring_timeout: float = 5.0        # env: SPRING_TIMEOUT

    # MQTT (아두이노)
    mqtt_broker_host: str = ""         # env: MQTT_BROKER_HOST (예: 192.168.0.10)
    mqtt_broker_port: int = 1883       # env: MQTT_BROKER_PORT
    mqtt_topic: str = ""               # env: MQTT_TOPIC (예: ai/inductor/result)
    mqtt_qos: int = 1                  # env: MQTT_QOS (없으면 1)
    mqtt_username: str = ""            # env: MQTT_USERNAME
    mqtt_password: str = ""            # env: MQTT_PASSWORD

    # A/B 코드 및 hold 정책
    hold_is_defect: bool = True        # env: HOLD_IS_DEFECT
    type_code_101: str = "A"           # env: TYPE_CODE_101
    type_code_701: str = "B"           # env: TYPE_CODE_701

    class Config:
        env_file = ".env"


settings = Settings()
