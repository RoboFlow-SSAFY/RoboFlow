# arm_controller.py
import time, sys
sys.path.append("/home/pi/adeept_picarpro/Server")
from RPIservo import ServoCtrl
from servo_config import *

class ArmController:
    def __init__(self):
        self.sc = ServoCtrl()
        self.sc.start()
        self.reset()

    def reset(self):
        # 초기 자세 세팅
        self.sc.initConfig(SERVO_B, B_NEUTRAL, True)
        self.sc.initConfig(SERVO_C, C_NEUTRAL, True)
        self.sc.initConfig(SERVO_D, D_NEUTRAL, True)
        self.sc.moveInit()
        time.sleep(0.5)
        # 집게 오픈
        self.sc.setPWM(SERVO_E, GRIP_OPEN)

    def steer(self, label: str):
        """좌/중/우 레이블에 맞춰 B 서보 각도 세팅"""
        if label == "LEFT":
            self.sc.setPWM(SERVO_B, B_LEFT_ANGLE)
        elif label == "RIGHT":
            self.sc.setPWM(SERVO_B, B_RIGHT_ANGLE)
        else:
            self.sc.setPWM(SERVO_B, B_CENTER_ANGLE)
        time.sleep(0.1)

    def grab_once(self, drop=DROP_C, grip_close=GRIP_CLOSE):
        """한 번의 집기 동작 (각도는 항상 동일 유지)"""
        self.sc.moveAngle(SERVO_C, drop)      # 내려가기
        time.sleep(0.35)
        self.sc.setPWM(SERVO_E, grip_close)   # 닫기
        time.sleep(0.35)

    def lift(self, lift=UP_C):
        self.sc.moveAngle(SERVO_C, lift)
        time.sleep(0.35)

    def recover_soft(self):
        """실패 시 소프트 복구: 열고, C 중립 복귀"""
        self.sc.setPWM(SERVO_E, GRIP_OPEN)
        time.sleep(0.2)
        self.sc.setPWM(SERVO_C, C_NEUTRAL)
        time.sleep(0.2)

    def recover_full(self):
        """최종 실패 시 완전 복귀"""
        self.sc.setPWM(SERVO_E, GRIP_OPEN)
        time.sleep(0.2)
        self.sc.setPWM(SERVO_C, C_NEUTRAL)
        self.sc.setPWM(SERVO_B, B_NEUTRAL)
        time.sleep(0.3)
