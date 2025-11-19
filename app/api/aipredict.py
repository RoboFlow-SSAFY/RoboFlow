# app/api/predict.py
import io
import time
import datetime
from typing import List

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends
from PIL import Image

from ..domain.schemas import PredictOut
from ..inference.pipeline import InferencePipeline
from ..infra.notifier import Notifier
from ..di import get_pipeline, get_notifier

router = APIRouter(prefix="/ai", tags=["aipredict"])


@router.post("/aipredict", response_model=List[PredictOut])
async def predict(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = None,
    pipe: InferencePipeline = Depends(get_pipeline),
    notifier: Notifier = Depends(get_notifier),
):
    """
    이미지(여러 장 가능)를 받아서 4클래스 분류 후
    A0/A1/B0/B1 코드를 Spring + MQTT로 전송.
    """
    results: List[PredictOut] = []
    now_ts = datetime.datetime.now().isoformat(timespec="seconds")

    for f in files:
        raw = await f.read()
        img = Image.open(io.BytesIO(raw)).convert("RGB")

        t0 = time.time()
        mt_out = pipe.predict(img)
        latency_ms = (time.time() - t0) * 1000.0

        # mt_out["final"] == "A0"/"A1"/"B0"/"B1"
        code = mt_out["final"]

        # Spring / MQTT로 보낼 payload (spring은 내부에서 code만 사용)
        payload = {
            "code": code,
            "pred_class": mt_out.get("pred_class"),
            "probs": mt_out.get("probs"),
            "filename": f.filename,
            "timestamp": now_ts,
        }

        # 비동기 백그라운드로 Spring + MQTT 전송
        if background_tasks is not None:
            background_tasks.add_task(notifier.notify_spring, payload)
            background_tasks.add_task(notifier.notify_mqtt, payload)
        else:
            # 혹시 BackgroundTasks를 쓰지 않는 환경이면 동기 호출
            await notifier.notify_spring(payload)
            notifier.notify_mqtt(payload)

        # HTTP 응답용 – 기존 스키마(PredictOut)에 맞춰서 채워주되,
        # YOLO는 지금 사용하지 않으므로 0/False로 채움
        results.append(
            PredictOut(
                final=code,
                probs=mt_out["probs"],
                latency_ms=round(latency_ms, 2),
                yolo_has_defect=False,
                yolo_num_defects=0,
                yolo_max_conf=0.0,
                latency_yolo_ms=0.0,
            )
        )

    return results