# live_detect.py
# 카메라에서 인덕터 실시간 감지 후 화면에 박스 표시
import cv2
from ultralytics import YOLO
import time

MODEL_PATH = "best.pt"  # 학습한 모델 파일 경로
model = YOLO(MODEL_PATH)

# 카메라 연결 (/dev/video0)
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    raise RuntimeError("카메라를 찾을 수 없어요. 연결 확인해주세요.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ 프레임을 읽지 못했어요.")
        break

    start = time.time()

    # 탐지 실행
    results = model.predict(source=frame, imgsz=640, conf=0.5, verbose=False)[0]

    # 박스 그리기
    for box, cls, conf in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.conf):
        x1, y1, x2, y2 = map(int, box.tolist())
        label = f"{model.names[int(cls)]} {conf:.2f}"
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, label, (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    fps = 1.0 / (time.time() - start)
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    cv2.imshow("Inductor Detection", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC 키로 종료
        break

cap.release()
cv2.destroyAllWindows()
