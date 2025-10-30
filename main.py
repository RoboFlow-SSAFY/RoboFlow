# app.py
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import io, os, time

import torch
from torch import nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import timm

# ===================== Config =====================
CKPT_PATH = os.getenv("CKPT_PATH", "runs_mt_v2/inductor_mt_best.pt")  # 새로 학습한 멀티태스크 ckpt
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ===================== Model ======================
class InductorMT(nn.Module):
    """멀티태스크: type(101/701) + defect(불량)"""
    def __init__(self, backbone: str):
        super().__init__()
        self.backbone = timm.create_model(backbone, pretrained=False, num_classes=0, global_pool="avg")
        f = self.backbone.num_features
        self.head_type = nn.Linear(f, 2)    # 101/701
        self.head_def  = nn.Linear(f, 1)    # defect logit

    def forward(self, x):
        h = self.backbone(x)
        return self.head_type(h), self.head_def(h).squeeze(1)

def load_ckpt(path: str):
    try:
        # torch>=2.4 안전 로딩
        ckpt = torch.load(path, map_location="cpu", weights_only=True)
    except TypeError:
        ckpt = torch.load(path, map_location="cpu")
    return ckpt

ckpt = load_ckpt(CKPT_PATH)
BACKBONE = ckpt.get("backbone", "efficientnet_b2")
IMG_SIZE = int(ckpt.get("img", 384))
# ckpt에 threshold_defect가 없으면 0.5 사용
BASE_T_DEF = float(ckpt.get("threshold_defect", 0.5))

# 환경변수로 임계값 오버라이드 (없으면 ckpt 기준에서 파생)
THRESH_HIGH = float(os.getenv("THRESH_HIGH", BASE_T_DEF))                       # 불량 확정 임계값
THRESH_LOW  = float(os.getenv("THRESH_LOW",  max(0.0, BASE_T_DEF - 0.02)))      # 보류 하한(기본: HIGH-0.02)

model = InductorMT(BACKBONE)
_ = model.load_state_dict(ckpt["state_dict"], strict=True)
model.to(DEVICE).eval()

# ===================== Preprocess & TTA =====================
class SquarePad:
    def __call__(self, img: Image.Image):
        w, h = img.size
        if w == h:
            return img
        pad = abs(h - w)
        if w < h:
            # 좌우 여백
            return transforms.functional.pad(img, [pad // 2, 0, pad - pad // 2, 0], fill=0)
        else:
            # 상하 여백
            return transforms.functional.pad(img, [0, pad // 2, 0, pad - pad // 2], fill=0)

def build_tf_center(img_size: int):
    return transforms.Compose([
        transforms.Resize(int(img_size * 1.15)),
        transforms.CenterCrop(img_size),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225]),
    ])

def build_tf_square(img_size: int):
    return transforms.Compose([
        SquarePad(),
        transforms.Resize(img_size),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225]),
    ])

TF_LIST = [build_tf_center(IMG_SIZE), build_tf_square(IMG_SIZE)]

@torch.inference_mode()
def infer_pil(img: Image.Image) -> Dict:
    img = img.convert("RGB")
    type_logits_sum = None
    def_logit_sum = 0.0
    # 전처리 2종 × 좌우반전 TTA
    for tf in TF_LIST:
        x = tf(img).unsqueeze(0).to(DEVICE, non_blocking=True)
        for flip in (False, True):
            xi = torch.flip(x, dims=[3]) if flip else x
            with torch.cuda.amp.autocast(enabled=(DEVICE.type == "cuda")):
                type_logits, def_logit = model(xi)
            type_logits_sum = type_logits if type_logits_sum is None else (type_logits_sum + type_logits)
            def_logit_sum += def_logit
    n = len(TF_LIST) * 2
    type_logits = type_logits_sum / n
    def_logit = def_logit_sum / n

    p_def = torch.sigmoid(def_logit)[0].item()
    p_type = F.softmax(type_logits, dim=1)[0]

    # 최종 판정: defect / hold / 101/701
    if p_def >= THRESH_HIGH:
        final = "defect"
    elif p_def >= THRESH_LOW:
        final = "hold"  # 재촬영/수동검수 큐로 분기
    else:
        idx = int(torch.argmax(p_type).item())
        final = "101_top" if idx == 0 else "701_top"

    probs = {
        "defect": float(p_def),
        "101_top": float(p_type[0].item()),
        "701_top": float(p_type[1].item())
    }
    return {"final": final, "probs": probs}

# ===================== FastAPI =====================
app = FastAPI(
    title="Inductor 101/701 + Defect (Multitask)",
    version="3.1.0",
    description="timm EfficientNet backbone with defect thresholding + hold zone + TTA"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

@app.on_event("startup")
def _startup():
    try:
        torch.set_num_threads(1)
    except Exception:
        pass
    # GPU 워밍업(선택)
    try:
        with torch.inference_mode():
            x = torch.zeros(1, 3, IMG_SIZE, IMG_SIZE, device=DEVICE)
            _ = model(x)
    except Exception:
        pass

@app.get("/health")
def health():
    return {
        "status": "ok",
        "device": str(DEVICE),
        "backbone": BACKBONE,
        "img_size": IMG_SIZE,
        "threshold_defect_base": BASE_T_DEF,
        "threshold_high": THRESH_HIGH,
        "threshold_low": THRESH_LOW,
        "ckpt_path": CKPT_PATH,
        "tta": {"transforms": ["center", "squarepad"], "flip": True},
    }

class PredictOut(BaseModel):
    final: str
    probs: Dict[str, float]
    latency_ms: float

@app.post("/predict", response_model=PredictOut)
async def predict(file: UploadFile = File(...)):
    b = await file.read()
    start = time.perf_counter()
    img = Image.open(io.BytesIO(b))
    out = infer_pil(img)
    elapsed = (time.perf_counter() - start) * 1000
    return {
        "final": out["final"],
        "probs": out["probs"],
        "latency_ms": round(elapsed, 2),
    }

@app.post("/predict_batch", response_model=List[PredictOut])
async def predict_batch(files: List[UploadFile] = File(...)):
    results: List[PredictOut] = []
    for f in files:
        b = await f.read()
        start = time.perf_counter()
        img = Image.open(io.BytesIO(b))
        out = infer_pil(img)
        elapsed = (time.perf_counter() - start) * 1000
        results.append({
            "final": out["final"],
            "probs": out["probs"],
            "latency_ms": round(elapsed, 2),
        })
    return results
