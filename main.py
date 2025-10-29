from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import io, time, os, glob

import torch
from torch import nn
import torch.nn.functional as F
from torchvision import transforms, models
from PIL import Image

# ---------- Config ----------
MODEL_PATH  = "./efficientnet_gray_fold5.pth"  # 단일 모델
MODELS_DIR  = ""                                # 앙상블 폴더 비활성화
MODEL_PATHS = ""                                # 여러 경로 비활성화

DEFAULT_CLASS_NAMES = ["101_top", "701_top"]
DEFAULT_IMG_SIZE = 224
_transform = None  # 전역 전처리(초기 None)
THRESH = float(os.getenv("THRESH", "0.75"))

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ---------- App ----------
app = FastAPI(
    title="Inductor Classifier (101 vs 701)",
    version="2.0.0",
    description="EfficientNet-B0 classifier for inductor images."
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# ---------- Preprocess ----------
class ToGray3:
    def __call__(self, img):
        gray = transforms.functional.rgb_to_grayscale(img, num_output_channels=1)
        t = transforms.functional.to_tensor(gray)  # (1,H,W)
        return t.repeat(3, 1, 1)  # (3,H,W)

class SquarePad:
    def __call__(self, img):  # PIL.Image
        w, h = img.size
        if w == h:
            return img
        pad = abs(h - w)
        if w < h:
            return transforms.functional.pad(img, [pad//2, 0, pad - pad//2, 0], fill=0)
        else:
            return transforms.functional.pad(img, [0, pad//2, 0, pad - pad//2], fill=0)

def build_transform(img_size: int):
    return transforms.Compose([
        SquarePad(),
        transforms.Resize((img_size, img_size)),
        ToGray3(),
        transforms.Normalize(mean=[0.485]*3, std=[0.229]*3),
    ])

def build_transform_crop(img_size: int):
    return transforms.Compose([
        transforms.Resize(int(img_size * 1.15)),
        transforms.CenterCrop(img_size),
        ToGray3(),
        transforms.Normalize([0.485]*3, [0.229]*3),
    ])

# ---------- Model ----------
def build_model(num_classes: int):
    m = models.efficientnet_b0(weights=None)
    in_feats = m.classifier[1].in_features
    m.classifier[1] = nn.Linear(in_feats, num_classes)
    return m

def load_checkpoint(path: str):
    ckpt = torch.load(path, map_location=DEVICE)
    if isinstance(ckpt, dict) and "model_state" in ckpt:
        state = ckpt["model_state"]
        class_names = ckpt.get("class_names", DEFAULT_CLASS_NAMES)
        img_size = int(ckpt.get("img_size", DEFAULT_IMG_SIZE))
    else:
        state = ckpt
        class_names = DEFAULT_CLASS_NAMES
        img_size = DEFAULT_IMG_SIZE
    return state, class_names, img_size

def discover_model_paths():
    paths = []
    if MODELS_DIR and os.path.isdir(MODELS_DIR):
        paths.extend(sorted(glob.glob(os.path.join(MODELS_DIR, "*.pt"))))
        paths.extend(sorted(glob.glob(os.path.join(MODELS_DIR, "*.pth"))))
    if MODEL_PATHS.strip():
        for p in MODEL_PATHS.split(","):
            p = p.strip()
            if p:
                paths.append(p)
    if (not paths) and MODEL_PATH:
        paths.append(MODEL_PATH)
    uniq, seen = [], set()
    for p in paths:
        if os.path.isfile(p) and p not in seen:
            uniq.append(p); seen.add(p)
    return uniq

# ---------- Globals ----------
models_ensemble: List[nn.Module] = []
CLASS_NAMES: List[str] = DEFAULT_CLASS_NAMES
IMG_SIZE: int = DEFAULT_IMG_SIZE

def _tta_logits(models_list, x: torch.Tensor) -> torch.Tensor:
    # x: (N=1,3,H,W)
    xs = [
        x,
        torch.flip(x, dims=[3]),                 # 좌우반전
        torch.rot90(x, 1, (2, 3)),               # +90°
        torch.rot90(x, 2, (2, 3)),               # 180°
        torch.rot90(x, 3, (2, 3)),               # -90°
    ]
    # 선택: 스케일 TTA (여유 되면 활성화)
    # for s in (0.9, 1.1):
    #     xs.append(torch.nn.functional.interpolate(x, scale_factor=s, mode="bilinear", align_corners=False))

    with torch.no_grad():
        out = 0
        for xi in xs:
            msum = 0
            for m in models_list:               # ✅ 인자로 받은 리스트 사용
                msum = msum + m(xi)
            out = out + msum / max(1, len(models_list))
    return out / len(xs)

def _predict_with_multi_tf(img_pil: Image.Image):
    """SquarePad/CenterCrop 전처리 앙상블 + 공간 TTA 평균"""
    tfs = [
        build_transform(IMG_SIZE),        # SquarePad → Resize
        build_transform_crop(IMG_SIZE),   # Resize → CenterCrop
    ]
    with torch.no_grad():
        logits_sum = None
        for tf in tfs:
            x = tf(img_pil).unsqueeze(0).to(DEVICE)
            l = _tta_logits(models_ensemble, x)       # (1,C)
            logits_sum = l if logits_sum is None else (logits_sum + l)
        logits = logits_sum / len(tfs)
        probs = F.softmax(logits, dim=1).squeeze(0).cpu()
    pred_idx = int(torch.argmax(probs).item())
    pred_prob = float(probs[pred_idx].item())
    return probs, pred_idx, pred_prob

# ---------- Loader ----------
def load_ensemble():
    global models_ensemble, CLASS_NAMES, IMG_SIZE, _transform
    paths = discover_model_paths()
    if not paths:
        raise RuntimeError("모델 파일을 찾지 못했습니다. MODELS_DIR / MODEL_PATHS / MODEL_PATH를 확인하세요.")

    cls_ref, size_ref = None, None
    models_ensemble = []

    for p in paths:
        state, class_names, img_sz = load_checkpoint(p)
        if cls_ref is None:
            cls_ref = class_names
        elif class_names != cls_ref:
            raise ValueError(f"클래스 순서 불일치: {p} -> {class_names} vs ref {cls_ref}")

        size_ref = img_sz if size_ref is None else min(size_ref, img_sz)
        m = build_model(num_classes=len(class_names))
        m.load_state_dict(state, strict=True)
        m.eval().to(DEVICE)
        models_ensemble.append(m)
        print(f"[Ensemble] loaded: {p}")

    CLASS_NAMES = cls_ref or DEFAULT_CLASS_NAMES
    IMG_SIZE = size_ref or DEFAULT_IMG_SIZE
    _transform = build_transform(IMG_SIZE)  # 기본 전처리(디버그 등에서 사용)

    # GPU 워밍업
    with torch.no_grad():
        x = torch.zeros(1, 3, IMG_SIZE, IMG_SIZE, device=DEVICE)
        _ = sum(m(x) for m in models_ensemble) / len(models_ensemble)

# 서버 시작 전 기본 전처리(메타 없을 때 대비)
_transform = build_transform(DEFAULT_IMG_SIZE)

# ---------- FastAPI ----------
@app.on_event("startup")
def _startup():
    try:
        torch.set_num_threads(1)
    except Exception:
        pass
    load_ensemble()

@app.get("/health")
def health():
    return {
        "status": "ok",
        "device": str(DEVICE),
        "models_loaded": len(models_ensemble),
        "class_names": CLASS_NAMES,
        "img_size": IMG_SIZE,
        "models_dir": MODELS_DIR,
    }

def _predict_image_bytes(img_bytes: bytes):
    start = time.perf_counter()
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    probs, pred_idx, pred_prob = _predict_with_multi_tf(img)

    class_name = CLASS_NAMES[pred_idx] if pred_prob >= THRESH else "uncertain"
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "pred_index": pred_idx,
        "class_name": class_name,
        "probabilities": {CLASS_NAMES[i]: float(probs[i].item()) for i in range(len(CLASS_NAMES))},
        "latency_ms": round(elapsed_ms, 2),
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img_bytes = await file.read()
    return _predict_image_bytes(img_bytes)

class PredictResponse(BaseModel):
    pred_index: int
    class_name: str
    probabilities: dict
    latency_ms: float

@app.post("/predict_batch", response_model=List[PredictResponse])
async def predict_batch(files: List[UploadFile] = File(...)):
    results = []
    for f in files:
        b = await f.read()
        img = Image.open(io.BytesIO(b)).convert("RGB")
        start = time.perf_counter()
        probs, pred_idx, pred_prob = _predict_with_multi_tf(img)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        class_name = CLASS_NAMES[pred_idx] if pred_prob >= THRESH else "uncertain"
        results.append({
            "pred_index": pred_idx,
            "class_name": class_name,
            "probabilities": {CLASS_NAMES[j]: float(probs[j].item()) for j in range(len(CLASS_NAMES))},
            "latency_ms": round(elapsed_ms, 2)
        })
    return results

# 전처리 확인용
@app.post("/debug_dump")
async def debug_dump(file: UploadFile = File(...)):
    img_bytes = await file.read()
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    x = _transform(img)  # (3,H,W)
    x_vis = x.clone()
    for c in range(3):
        x_vis[c] = x_vis[c] * 0.229 + 0.485  # 역정규화
    arr = (x_vis.clamp(0,1).permute(1,2,0).cpu().numpy() * 255).astype("uint8")
    Image.fromarray(arr).save("debug_transformed.jpg")
    return {"saved": "debug_transformed.jpg"}
