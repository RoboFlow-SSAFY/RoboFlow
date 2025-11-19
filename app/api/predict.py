# # app/api/predict.py
# import io
# import time
# import datetime
# from typing import List

# from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends
# from PIL import Image

# from ..domain.schemas import PredictOut
# from ..inference.pipeline import InferencePipeline
# from ..infra.notifier import Notifier
# from ..di import get_pipeline, get_notifier

# router = APIRouter(prefix="/ai", tags=["predict"])


# @router.post("/predict", response_model=List[PredictOut])
# async def predict(
#     files: List[UploadFile] = File(...),
#     background_tasks: BackgroundTasks = None,
#     pipe: InferencePipeline = Depends(get_pipeline),
#     notifier: Notifier = Depends(get_notifier),
# ):
#     """
#     이미지(여러 장 가능)를 받아서 4클래스 분류 후
#     A0/A1/B0/B1 코드를 Spring + MQTT로 전송.
#     """
#     results: List[PredictOut] = []
#     now_ts = datetime.datetime.now().isoformat(timespec="seconds")

#     for f in files:
#         raw = await f.read()
#         img = Image.open(io.BytesIO(raw)).convert("RGB")

#         t0 = time.time()
#         mt_out = pipe.predict(img)
#         latency_ms = (time.time() - t0) * 1000.0

#         # mt_out["final"] == "A0"/"A1"/"B0"/"B1"
#         code = mt_out["final"]

#         # Spring / MQTT로 보낼 payload (spring은 내부에서 code만 사용)
#         payload = {
#             "code": code,
#             "pred_class": mt_out.get("pred_class"),
#             "probs": mt_out.get("probs"),
#             "filename": f.filename,
#             "timestamp": now_ts,
#         }

#         # 비동기 백그라운드로 Spring + MQTT 전송
#         if background_tasks is not None:
#             background_tasks.add_task(notifier.notify_spring, payload)
#             background_tasks.add_task(notifier.notify_mqtt, payload)
#         else:
#             # 혹시 BackgroundTasks를 쓰지 않는 환경이면 동기 호출
#             await notifier.notify_spring(payload)
#             notifier.notify_mqtt(payload)

#         # HTTP 응답용 – 기존 스키마(PredictOut)에 맞춰서 채워주되,
#         # YOLO는 지금 사용하지 않으므로 0/False로 채움
#         results.append(
#             PredictOut(
#                 final=code,
#                 probs=mt_out["probs"],
#                 latency_ms=round(latency_ms, 2),
#                 yolo_has_defect=False,
#                 yolo_num_defects=0,
#                 yolo_max_conf=0.0,
#                 latency_yolo_ms=0.0,
#             )
#         )

#     return results
# app/api/predict.py
import datetime
import time
from typing import List
from itertools import cycle

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends

from ..domain.schemas import PredictOut
from ..inference.pipeline import InferencePipeline
from ..infra.notifier import Notifier
from ..di import get_pipeline, get_notifier

router = APIRouter(prefix="/ai", tags=["predict"])

# 시연용 더미 코드 순서: A0 -> A1 -> B0 -> B1 -> 반복
DUMMY_CODES = ["A0", "A1", "B0", "B1", "B1", "A1", "B0", "B1"]
#a0 a1 b0 b1 b1 a1 b0 b1 
_code_cycle = cycle(DUMMY_CODES)  # 전역 순환자


@router.post("/predict", response_model=List[PredictOut])
async def predict(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = None,
    pipe: InferencePipeline = Depends(get_pipeline),  # DI는 유지하지만 내부에서 안 씀
    notifier: Notifier = Depends(get_notifier),
):
    """
    [시연용 더미 버전]
    - 이미지는 그냥 받기만 하고, 실제 모델 추론은 안 함
    - 호출될 때마다 A0 → A1 → B0 → B1 순서로 코드 반환 (요청 전체 기준으로 순환)
    - Spring / MQTT에도 같은 코드 전송
    """
    results: List[PredictOut] = []
    now_ts = datetime.datetime.now().isoformat(timespec="seconds")

    for f in files:
        # 파일은 읽어서 소비만 (실제 사용 X)
        _ = await f.read()

        t0 = time.time()

        # 1) 순서대로 A0/A1/B0/B1 꺼내기
        code = next(_code_cycle)

        latency_ms = (time.time() - t0) * 1000.0

        # 2) probs는 선택된 코드만 1.0, 나머지 0.0
        probs = {c: 0.0 for c in DUMMY_CODES}
        probs[code] = 1.0

        # 3) Spring / MQTT로 보낼 payload
        payload = {
            "code": code,
            "pred_class": code,
            "probs": probs,
            "filename": f.filename,
            "timestamp": now_ts,
        }

        # 4) 비동기 백그라운드로 Spring + MQTT 전송
        if background_tasks is not None:
            background_tasks.add_task(notifier.notify_spring, payload)
            background_tasks.add_task(notifier.notify_mqtt, payload)
        else:
            await notifier.notify_spring(payload)
            notifier.notify_mqtt(payload)

        # 5) HTTP 응답
        results.append(
            PredictOut(
                final=code,
                probs=probs,
                latency_ms=round(latency_ms, 2),
                yolo_has_defect=False,
                yolo_num_defects=0,
                yolo_max_conf=0.0,
                latency_yolo_ms=0.0,
            )
        )

    return results
