# app/api/predict.py
import io
import time
import datetime
from typing import List

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends
from PIL import Image

from ..domain.schemas import PredictOut
from ..inference.pipeline import InferencePipeline
from ..inference.model_yolo import YoloDefect
from ..infra.notifier import Notifier
from ..settings import settings
from ..di import get_pipeline, get_yolo, get_notifier

router = APIRouter(prefix="", tags=["predict"])


def _to_ab_code(mt_out: dict) -> str:
    """멀티태스크 결과를 A0/A1/B0/B1 코드로 변환."""
    probs = mt_out.get("probs", {})
    p101 = float(probs.get("101_top", 0.0))
    p701 = float(probs.get("701_top", 0.0))

    # 타입 코드 선택 (기본: 101 -> A, 701 -> B)
    type_code = settings.type_code_101 if p101 >= p701 else settings.type_code_701

    final = mt_out.get("final", "")
    if final == "defect":
        is_defect = True
    elif final == "hold":
        is_defect = settings.hold_is_defect
    else:
        is_defect = False

    # 예: A0, A1, B0, B1
    return f"{type_code}{1 if is_defect else 0}"


def build_payload(mt_out, yolo_out, latency_all, latency_yolo, image_id: str):
    code = _to_ab_code(mt_out)
    return {
        "image_id": image_id,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "final": mt_out["final"],
        "probs": mt_out["probs"],
        "code": code,  # A0/A1/B0/B1
        "latency_ms": round(latency_all, 2),
        "yolo_has_defect": yolo_out["has_defect"],
        "yolo_num_defects": yolo_out["num_defects"],
        "yolo_max_conf": float(yolo_out["max_conf"]),
        "latency_yolo_ms": round(latency_yolo, 2),
    }


@router.post("/predict", response_model=PredictOut)
async def predict(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    pipe: InferencePipeline = Depends(get_pipeline),
    yolo: YoloDefect = Depends(get_yolo),
    notifier: Notifier = Depends(get_notifier),
):
    b = await file.read()
    img = Image.open(io.BytesIO(b))

    t0 = time.perf_counter()
    mt_out = pipe.infer_pil(img)
    t1 = time.perf_counter()
    yolo_out = yolo.infer_pil(img)
    t2 = time.perf_counter()

    latency_all = (t2 - t0) * 1000
    latency_yolo = (t2 - t1) * 1000

    payload = build_payload(
        mt_out, yolo_out, latency_all, latency_yolo, file.filename or "image"
    )

    background.add_task(notifier.notify_spring, payload)
    background.add_task(notifier.notify_mqtt, payload)

    return PredictOut(
        final=mt_out["final"],
        probs=mt_out["probs"],
        latency_ms=round(latency_all, 2),
        yolo_has_defect=yolo_out["has_defect"],
        yolo_num_defects=yolo_out["num_defects"],
        yolo_max_conf=float(yolo_out["max_conf"]),
        latency_yolo_ms=round(latency_yolo, 2),
    )


@router.post("/predict_batch", response_model=List[PredictOut])
async def predict_batch(
    background: BackgroundTasks,
    files: List[UploadFile] = File(...),
    pipe: InferencePipeline = Depends(get_pipeline),
    yolo: YoloDefect = Depends(get_yolo),
    notifier: Notifier = Depends(get_notifier),
):
    results: List[PredictOut] = []

    for f in files:
        b = await f.read()
        img = Image.open(io.BytesIO(b))

        t0 = time.perf_counter()
        mt_out = pipe.infer_pil(img)
        t1 = time.perf_counter()
        yolo_out = yolo.infer_pil(img)
        t2 = time.perf_counter()

        latency_all = (t2 - t0) * 1000
        latency_yolo = (t2 - t1) * 1000

        payload = build_payload(
            mt_out, yolo_out, latency_all, latency_yolo, f.filename or "image"
        )
        background.add_task(notifier.notify_spring, payload)
        background.add_task(notifier.notify_mqtt, payload)

        results.append(
            PredictOut(
                final=mt_out["final"],
                probs=mt_out["probs"],
                latency_ms=round(latency_all, 2),
                yolo_has_defect=yolo_out["has_defect"],
                yolo_num_defects=yolo_out["num_defects"],
                yolo_max_conf=float(yolo_out["max_conf"]),
                latency_yolo_ms=round(latency_yolo, 2),
            )
        )

    return results
