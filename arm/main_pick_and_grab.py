# main_pick_and_grab.py
import cv2, time
from camera_vision import Vision
from arm_controller import ArmController
from utils_vision import pick_center_target, bbox_center, classify_lr
from servo_config import *

def main():
    vision = Vision(MODEL_PATH, IMGSZ, CONF, FRAME_SIZE)
    arm = ArmController()

    W, H = FRAME_SIZE
    state = "SEARCH"  # SEARCH -> LOCK -> STEER -> LOWER -> VERIFY -> (RETRY|LIFT->DONE)
    seen_stable = 0
    pos_stable  = 0
    attempt     = 0
    last_seen_time = time.time()
    current_pos_label = "CENTER"

    # VERIFY(존재/부재) 카운터
    miss_cnt = 0  # 연속 '부재' 프레임 수
    see_cnt  = 0  # 연속 '존재' 프레임 수

    print("[INFO] 시작: ESC로 종료")

    try:
        while True:
            frame = vision.get_frame()
            boxes = vision.detect(frame)
            target = pick_center_target(boxes, W, H)
            now = time.time()

            if target:
                last_seen_time = now
                x1,y1,x2,y2,cls,conf = target
                cx,cy = bbox_center(target)
                pos_label = classify_lr(cx, W, CENTER_BAND_RATIO)
                current_pos_label = pos_label

            # ---- 상태머신 ----
            if state == "SEARCH":
                if target:
                    seen_stable += 1
                    if seen_stable >= DETECT_STABLE_FRAMES:
                        state = "LOCK"
                        pos_stable = 0
                else:
                    seen_stable = 0

            elif state == "LOCK":
                if not target:
                    state = "SEARCH"; seen_stable = 0; continue
                pos_stable += 1
                if pos_stable >= POS_STABLE_FRAMES:
                    state = "STEER"

            elif state == "STEER":
                arm.steer(current_pos_label)  # L/C/R 에 맞춰 B 각도 설정
                attempt = 0
                state = "LOWER"

            elif state == "LOWER":
                # 내려가기(각도는 항상 동일), 닫기까지 수행
                arm.grab_once(drop=DROP_C, grip_close=GRIP_CLOSE)
                # 검증 준비
                state = "VERIFY"
                miss_cnt = 0
                see_cnt  = 0

            elif state == "VERIFY":
                # 존재/부재 방식: 연속 miss → 성공, 연속 see → 실패
                boxes2 = vision.detect(frame)
                if boxes2:      # 뭔가 보이면 실패 카운트 +
                    see_cnt += 1
                    miss_cnt = 0
                else:           # 아무것도 안 보이면 성공 카운트 +
                    miss_cnt += 1
                    see_cnt = 0

                if miss_cnt >= VERIFY_MISS_FRAMES:
                    # 성공: 들어올리기
                    arm.lift(lift=UP_C)
                    state = "DONE"
                    miss_cnt = 0; see_cnt = 0

                elif see_cnt >= VERIFY_SEE_FRAMES:
                    # 실패: 재시도 또는 완전 복구
                    attempt += 1
                    if attempt > MAX_RETRIES:
                        arm.recover_full()
                        state = "SEARCH"; seen_stable = 0; pos_stable = 0
                    else:
                        arm.recover_soft()
                        state = "LOCK"; pos_stable = 0
                    miss_cnt = 0; see_cnt = 0

            elif state == "DONE":
                # 여기서 place() 로직을 붙일 수 있음
                state = "SEARCH"; seen_stable = 0; pos_stable = 0

            # ---- 시야 상실 타임아웃 처리 (집기 중) ----
            if state in ("LOWER", "VERIFY") and (time.time() - last_seen_time) > LOSE_SIGHT_TIMEOUT:
                # 대상 잃어버림 → 소프트 복구 후 다시 LOCK
                arm.recover_soft()
                state = "LOCK"; pos_stable = 0
                miss_cnt = 0; see_cnt = 0

            # ---- 디스플레이 ----
            if target:
                cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)
                cv2.circle(frame, (cx,cy), 4, (0,255,0), -1)
                cv2.putText(frame, f"POS:{current_pos_label}  STATE:{state}  ATT:{attempt}",
                            (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
            else:
                cv2.putText(frame, f"STATE:{state}  ATT:{attempt}",
                            (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

            # L/C/R 경계선 시각화
            left_edge  = int(W * CENTER_BAND_RATIO[0])
            right_edge = int(W * CENTER_BAND_RATIO[1])
            cv2.line(frame, (left_edge, 0),  (left_edge, H),  (255,255,255), 1)
            cv2.line(frame, (right_edge, 0), (right_edge, H), (255,255,255), 1)

            cv2.imshow("inductor pick (presence/absence verify)", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break

    finally:
        vision.stop()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
