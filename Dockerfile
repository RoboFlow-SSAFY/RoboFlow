FROM python:3.10-slim

# OpenCV, ultralytics 돌릴 때 필요한 시스템 라이브러리
RUN apt-get update && \
    apt-get install -y libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 파이썬 패키지 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 앱 코드 + 모델 체크포인트 복사
COPY app.py .
COPY runs_mt_v2 ./runs_mt_v2

# 코드에서 env를 쓸 거면 이렇게
ENV CKPT_PATH=/app/runs_mt_v2/inductor_mt_best.pt

# 실제 서비스 포트에 맞추기 (6000으로 쓸 거면 6000)
EXPOSE 6000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "6000"]
