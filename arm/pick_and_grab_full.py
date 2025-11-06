#  pick_and_grab_full.py
#  Picamera2 + YOLOv8 객체 탐지 + Adeept 로봇팔 자동 집기
#  (좌우 정렬 없음 / 1번 서보는 90° 고정 / 3번은 85°)
#  by ChatGPT (2025)
# ==============================================================

import time, cv2, sys
sys.path.append("/home/pi/adeept_picarpro/Server")
from ultralytics import YOLO
from picamera2 import Picamera2
from RPIservo import ServoCtrl


# --------------------------------------------------------------
# [1] 사용자 맞춤 하드웨어 설정
# --------------------------------------------------------------
# 서보 채널 ID (RPiservo.py 기준)
SERVO_A = 0  # 앞바퀴 조향 (이번엔 사용 안 함)
SERVO_B = 1  # 팔 좌우 회전 (90° 고정)
SERVO_C = 2  # 팔 앞/뒤 높이 제어
SERVO_D = 3  # 손목 위/아래 각도 제어
SERVO_E = 4  # 집게 개폐

# 기준 각도
B_NEUTRAL = 90   # 1번: 고정
C_NEUTRAL = 60   # 2번: 중립
D_NEUTRAL = 90   # 3번: 손목
GRIP_OPEN  = 180 # 4번: 열림 (카메라 안 가림)
GRIP_CLOSE =  80 # 4번: 닫힘

# 카메라 및 모델 설정
MODEL_PATH  = "best.pt"
IMGSZ       = 320
CONF        = 0.5
INFER_EVERY = 2
FRAME_SIZE  = (640, 480)

# 동작 파라미터
DROP_C = -5     # 내려가는 각도 (더 내려가야 하면 -25)
UP_C   = +15     # 들어올리는 각도
DETECT_STABLE_FRAMES = 3  # 연속 감지 안정화 프레임 수


# --------------------------------------------------------------
# [2] 보조 함수
# --------------------------------------------------------------
def pick_center_target(boxes, W=640, H=480):
    """가장 중앙에 가까우면서 conf 높은 박스 선택"""
    if not boxes:
        return None
    cx0, cy0 = W // 2, H // 2
    def score(b):
        x1, y1, x2, y2, cls, conf = b
        cx, cy = (x1 + x2)//2, (y1 + y2)//2
        return -((cx - cx0)**2 + (cy - cy0)**2) + 2000 * conf
    return max(boxes, key=score)


# --------------------------------------------------------------
# [3] 메인 함수
# --------------------------------------------------------------
def main():
    W, H = FRAME_SIZE

    # --- 서보 초기화 ---
    sc = ServoCtrl()
    sc.start()
    # 초기 자세 (1번=90°, 2번=65°, 3번=85°)
    sc.initConfig(SERVO_B, B_NEUTRAL, True)
    sc.initConfig(SERVO_C, C_NEUTRAL, True)
    sc.initConfig(SERVO_D, D_NEUTRAL, True)
    sc.moveInit()
    time.sleep(0.5)

    # 집게 최대 개방 (카메라 시야 확보)
    sc.setPWM(SERVO_E, GRIP_OPEN)

    # --- 카메라/모델 ---
    model = YOLO(MODEL_PATH)
    names = model.names

    picam2 = Picamera2()
    config = picam2.create_preview_configuration(
        main={"size": (W, H), "format": "RGB888"}
    )
    picam2.configure(config)
    try:
        picam2.set_controls({"FrameRate": 30})
    except:
        pass
    picam2.start()
    time.sleep(0.1)

    last_boxes = []
    frame_id = 0
    state = "SEARCH"   # SEARCH → LOWER → GRASP → LIFT → DONE
    seen_stable = 0    # 감지 안정화 카운트

    print("[INFO] 시스템 준비 완료. ESC 누르면 종료.")

    try:
        while True:
            frame = picam2.capture_array()  # RGB

            # 일정 프레임마다 YOLO 추론
            if frame_id % INFER_EVERY == 0:
                results = model.predict(source=frame, imgsz=IMGSZ, conf=CONF, verbose=False)[0]
                last_boxes = []
                for box, cls, conf in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.conf):
                    x1, y1, x2, y2 = map(int, box.tolist())
                    last_boxes.append((x1, y1, x2, y2, int(cls), float(conf)))

            target = pick_center_target(last_boxes, W, H)

            # === 상태머신 ===
            if state == "SEARCH":
                # 객체가 연속 감지되면 집기 시작
                if target:
                    seen_stable += 1
                    if seen_stable >= DETECT_STABLE_FRAMES:
                        print("[STATE] 객체 인식 완료 → 팔 내려가기")
                        state = "LOWER"
                        time.sleep(0.1)
                else:
                    seen_stable = 0

            elif state == "LOWER":
                sc.moveAngle(SERVO_C, DROP_C)
                time.sleep(0.4)
                print("[STATE] 팔 내려감 → 집기 중")
                state = "GRASP"

            elif state == "GRASP":
                sc.setPWM(SERVO_E, GRIP_CLOSE)
                print("[ACTION] 집게 닫기")
                time.sleep(0.5)
                state = "LIFT"

            elif state == "LIFT":
                sc.moveAngle(SERVO_C, UP_C)
                print("[STATE] 물건 들어올림")
                time.sleep(0.4)
                state = "DONE"

            elif state == "DONE":
                # 필요하면 여기서 이동 후 놓기 로직 추가 가능
                pass

            # === 디스플레이 ===
            if target:
                x1, y1, x2, y2, cls, conf = target
                cx, cy = (x1 + x2)//2, (y1 + y2)//2
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
                cv2.circle(frame, (cx, cy), 4, (0,255,0), -1)
                cv2.putText(frame, f"{names[cls]} {conf:.2f}",
                            (x1, max(20, y1 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

            cv2.putText(frame, f"STATE: {state}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

            cv2.imshow("pick_and_grab_full", frame)
            if cv2.waitKey(1) & 0xFF == 27:  # ESC 누르면 종료
                break

            frame_id += 1

    finally:
        print("[INFO] 정리 중...")
        picam2.stop()
        cv2.destroyAllWindows()


# --------------------------------------------------------------
# [4] 실행
# --------------------------------------------------------------
if __name__ == "__main__":
    main()