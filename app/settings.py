from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 4클래스 분류 모델 설정 (새 모델 경로)
    ckpt_path: str = "inductor_4cls_best.pt"

    # YOLO 모델 설정 (필요하면 그대로 사용)
    yolo_model_path: str = "best.pt"
    yolo_conf_defect: float = 0.5

    # 불량 임계값 (예전 MT 모델용 – 지금은 안 써도 됨)
    thresh_high: float | None = None   # env: THRESH_HIGH
    thresh_low: float | None = None    # env: THRESH_LOW

    # 스프링 서버 알림
    spring_notify_url: str = "api/kpi/event"        # env: SPRING_NOTIFY_URL
    spring_timeout: float = 5.0        # env: SPRING_TIMEOUT

    # MQTT 설정 (실제 코드에서는 env로 채워 넣을 것)
    mqtt_broker_host: str = "localhost"  # env: MQTT_BROKER_HOST
    mqtt_broker_port: int = 1883         # env: MQTT_BROKER_PORT
    mqtt_topic: str = "ai/inductor/result"  # env: MQTT_TOPIC
    mqtt_qos: int = 1                     # env: MQTT_QOS (없으면 1)
    mqtt_username: str = ""               # env: MQTT_USERNAME
    mqtt_password: str = ""               # env: MQTT_PASSWORD

    # A/B 코드 및 hold 정책
    hold_is_defect: bool = True        # env: HOLD_IS_DEFECT
    type_code_101: str = "A"           # env: TYPE_CODE_101
    type_code_701: str = "B"           # env: TYPE_CODE_701

    class Config:
        env_file = ".env"


settings = Settings()
