
# Minimal CUDA image is optional; use python for CPU-only
FROM python:3.10-slim

# (Optional) for GPU, you would base on nvidia/cuda image and install torch-cuda wheels
# See: https://pytorch.org/get-started/locally/

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY main.py /app/main.py

# Default model path can be overridden via env
ENV MODEL_PATH=/workspace/model_efficientnet_101vs701.pth

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
