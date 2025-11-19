#!/usr/bin/env python3
# File: Turn_Left_90.py
#
# 목적:
#   - 제자리에서 왼쪽으로 90도 회전
#
# 동작 순서:
#   1) 왼쪽 최대조향 + 후진 (90도 회전)
#   2) 중앙조향 + 정지

import time
from board import SCL, SDA
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import servo, motor

# ----------------------------------------------------
# 1) 모터/서보 핀 (Server/Move.py 방식)
# ----------------------------------------------------
# PCA9685 모터 채널
MOTOR_M1_IN1 = 15
MOTOR_M1_IN2 = 14
MOTOR_M2_IN1 = 12
MOTOR_M2_IN2 = 13

M1_Direction = -1
M2_Direction = -1

# I2C 및 PCA9685 설정
i2c = busio.I2C(SCL, SDA)

# PCA9685 (주소 0x5f) - 서보와 모터 모두 같은 보드 사용
pca = PCA9685(i2c, address=0x5f)
pca.frequency = 50

# 서보 설정 (채널 0)
SERVO_CHANNEL = 0
steer_servo = servo.Servo(
    pca.channels[SERVO_CHANNEL],
    min_pulse=500, max_pulse=2400, actuation_range=180
)

# 모터 설정
motor1 = motor.DCMotor(pca.channels[MOTOR_M1_IN1], pca.channels[MOTOR_M1_IN2])
motor1.decay_mode = motor.SLOW_DECAY
motor2 = motor.DCMotor(pca.channels[MOTOR_M2_IN1], pca.channels[MOTOR_M2_IN2])
motor2.decay_mode = motor.SLOW_DECAY

# ----------------------------------------------------
# 2) 조향/속도 파라미터 (Turn_Left_90.py와 동일한 조향각)
# ----------------------------------------------------
CENTER = 90    # 직진
LEFT   = 50    # 왼쪽 중간 조향 (Turn_Left_90과 동일, 움직이면서 회전)
RIGHT  = 130   # 오른쪽 중간 조향

# 속도/시간 — 90도 복귀 회전용 (전진하면서 회전)
FWD_SPEED = 0.3    # 전진 속도
FWD_TIME  = 2.5    # 전진 시간 (조향이 완만하므로 시간 증가)

# ----------------------------------------------------
# 유틸 함수
# ----------------------------------------------------
def steer(angle):
    steer_servo.angle = angle
    print(f"[STEER] {angle:.1f}°")

def forward(p):
    motor1.throttle = p * M1_Direction
    motor2.throttle = p * M2_Direction
    print(f"[FWD] pwm={p:.2f}")

def stop():
    motor1.throttle = 0
    motor2.throttle = 0
    print("[STOP]")

# ----------------------------------------------------
# 3) 복귀 회전: 오른쪽 90도 회전 (전진하면서 회전)
# ----------------------------------------------------
def turn_return_90():
    print("=== TURN RIGHT 90° (MOVING FORWARD) ===")

    # 0) 초기 정지 & 핸들 중앙
    stop()
    steer(CENTER)
    time.sleep(0.3)

    # 1) 왼쪽 조향 + 전진 (전진하면서 반대 방향으로 복귀)
    #    Turn_Left_90에서 왼쪽 조향 + 후진 했으므로
    #    같은 왼쪽 조향 + 전진으로 원래 방향으로 복귀
    print("LEFT + FORWARD (90° return turn)")
    steer(LEFT)
    time.sleep(0.2)
    forward(FWD_SPEED)
    time.sleep(FWD_TIME)
    stop()
    time.sleep(0.3)

    # 2) 핸들 중앙 복귀
    steer(CENTER)
    time.sleep(0.2)

    print("=== TURN RIGHT 90° DONE ===")

# ----------------------------------------------------
# 4) 메인
# ----------------------------------------------------
if __name__ == "__main__":
    try:
        print("⚠ 테스트 전: 바퀴를 공중에 띄우고 동작 확인 권장!")
        time.sleep(1.5)
        turn_return_90()
    except KeyboardInterrupt:
        pass
    finally:
        stop()
        steer(CENTER)
        pca.deinit()
        print("Clean exit.")
