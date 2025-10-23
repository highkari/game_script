import sys
import time

import cv2
from PyQt5.QtWidgets import (QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QApplication)

import GameConnector
import ImageProc

PLAYER_CENTER_COORDINATE = (960, 540)
PANEL_MAP_AREA = (1736, 51, 1898, 204)

class App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Robot GUI")
        self.resize(200, 200)

        hbox1 = QHBoxLayout()
        self.connect_btn = QPushButton("Connect first")
        self.connect_btn.clicked.connect(self.connect)
        hbox1.addWidget(self.connect_btn)
        hbox1.addStretch()

        hbox2 = QHBoxLayout()
        self.farming_btn = QPushButton("Farming")
        self.farming_btn.clicked.connect(self.doFarming)
        hbox2.addWidget(self.farming_btn)
        hbox2.addStretch()

        vbox = QVBoxLayout()
        vbox.addLayout(hbox1)
        vbox.addLayout(hbox2)
        self.setLayout(vbox)
        self.game_conn = None
    def connect(self):
        self.game_conn = GameConnector.GameConnector()
        self.game_conn.connect()

    def doFarming(self):
        time.sleep(2)
        for i in range(2):
            self.coordinate(234, 135)
            self.autoFight()
            self.coordinate(263,135)
            self.autoFight()

    def coordinate(self, x1, y1):
        self.game_conn.mouseReset()
        while True:
            print(f"Moving to [{x1}, {y1}] ...")
            kax = 0.866 * 3
            kbx = 0.866 * 3
            kay = 0.5 * 3
            kby = -0.5 * 3
            x0, y0 = self.getCurrPos()
            if x0 == x1 and y0 == y1:
                print(f"Reached [{x1}, {y1}]")
                return
            if abs(x0 - x1) < 5 and abs(y0 - y1) < 5:  # 距离目标很接近，直接在屏幕移动
                x, y = PLAYER_CENTER_COORDINATE
                magnify_ratio = 30
                x = x + (x1 - x0) * kax * magnify_ratio
                y = y + (x1 - x0) * kay * magnify_ratio
                x = x + (y1 - y0) * kbx * magnify_ratio
                y = y + (y1 - y0) * kby * magnify_ratio
                self.game_conn.moveTo(int(x), int(y))
                self.game_conn.rightClick()
            else:
                x, y = 0, 0
                while True:
                    dm_ret = self.game_conn.findPic(0, 0, GameConnector.MAX_SCREEN_SIZE[0], GameConnector.MAX_SCREEN_SIZE[1],
                                              "img/世界地图.bmp")
                    if dm_ret is not None:
                        self.game_conn.keyPress("m")
                        time.sleep(0.2)
                    self.game_conn.keyPress("m")
                    img1_res = self.game_conn.findPic(0, 0, GameConnector.MAX_SCREEN_SIZE[0], GameConnector.MAX_SCREEN_SIZE[1],
                                                       "img/世界地图.bmp")
                    if img1_res is None:
                        print("未找到地图，2秒后重试。。。")
                        time.sleep(2)
                        continue
                    PointerAreaX1, PointerAreaY1, PointerAreaX2, PointerAreaY2 = (
                        img1_res[0] - 320, img1_res[1] + 60, img1_res[0] + 540, img1_res[1] + 535)
                    frame2 = self.game_conn.screen_rect(PointerAreaX1, PointerAreaY1, PointerAreaX2, PointerAreaY2)
                    frame1 = img1_res[2][PointerAreaY1:PointerAreaY2 + 1, PointerAreaX1: PointerAreaX2 + 1, :]
                    pointer_match_res = ImageProc.match_diff(frame1, frame2)
                    if pointer_match_res is not None:
                        x, y, w, h = pointer_match_res
                        x, y = PointerAreaX1 + x + w // 2, PointerAreaY1 + y + h // 2
                        print(f"Pointer location: {x}, {y}")
                        break
                    else:
                        time.sleep(0.5)
                        continue
                if abs(x0 - x1) > 4 and abs(y0 - y1) > 4:
                    x = x + (x1 - x0) * kax
                    y = y + (x1 - x0) * kay
                    x = x + (y1 - y0) * kbx
                    y = y + (y1 - y0) * kby
                else:
                    if abs(x0 - x1) > 4:  # x大于4 ， y小于4
                        x = x + (x1 - x0) * kax
                        y = y + (x1 - x0) * kay
                    else:
                        x = x + (y1 - y0) * kbx
                        y = y + (y1 - y0) * kby

                self.game_conn.moveTo(int(x), int(y))
                self.game_conn.rightClick()
                time.sleep(0.2)
                self.game_conn.keyPress("m")
                time.sleep(0.2)
                self.inMoving()
            currPos = self.getCurrPos()
            if abs(currPos[0] - x1) <= 2 and currPos[1] - y1 <= 2:
                print(f"Reached [{x1}, {y1}]")
                return
            continue

    def getCurrPos(self):
        while True:
            try:
                img = self.game_conn.screen_rect(1779, 180, 1816, 202)
                img2 = self.game_conn.screen_rect(1816, 180, 1853, 202)
                combine = cv2.vconcat([img, img2])
                res = self.game_conn.ocrBlock.predict(combine)[0]
                x = res["rec_texts"][0]
                x = x.replace(",", "")
                x = x.replace(".", "")
                x = x.replace("，", "")
                y = res["rec_texts"][1]
                y = y.replace(",", "")
                y = y.replace(".", "")
                y = y.replace("，", "")
                return int(x), int(y)
            except Exception as e:
                print(e)
                time.sleep(1)
                continue
        return 0, 0
    def inMoving(self):
        x1, y1 = self.getCurrPos()
        while True:
            time.sleep(0.5)
            x2, y2 = self.getCurrPos()
            if x1 == x2 and y1 == y2:
                return
            x1, y1 = x2, y2

    def autoFight(self, scope=20):
        position_org = self.getCurrPos()
        while True:
            position_curr = self.getCurrPos()
            if (position_curr[0] - position_org[0]) ** 2 + (
                    position_curr[1] - position_org[1]) ** 2 > scope ** 2:  # distance judge
                break
            self.game_conn.keyPress("tab") #select target
            time.sleep(0.5)
            if self.targetExist():
                self.attack()
            centerX, centerY = (PANEL_MAP_AREA[2] - PANEL_MAP_AREA[0]) // 2, (
                        PANEL_MAP_AREA[3] - PANEL_MAP_AREA[1]) // 2
            img = self.game_conn.screen_rect(*PANEL_MAP_AREA)
            locs = ImageProc.locate_all(img, wanted="img/红点.bmp", accuracy=0.9)
            if len(locs) > 0:
                sorted_points = sorted(locs, key=lambda p: (p[0] - centerX) ** 2 + (
                        p[1] - centerY) ** 2)
                target_p = sorted_points.pop(0)
                self.game_conn.moveTo(PANEL_MAP_AREA[0] + target_p[0], PANEL_MAP_AREA[1] + target_p[1])
                self.game_conn.rightClick()
                self.inMoving()
                continue
            break

    def attack(self):
        while True:
            status = self.getPlayerstatus()
            if status[0] < 0.35:
                self.game_conn.keyPress("9")
            if status[2] >= 50:
                self.game_conn.keyPress("2")
                time.sleep(2)
            else:
                self.game_conn.keyPress("1")
                time.sleep(0.5)
            if not self.targetExist():
                break

    def targetExist(self):
        dm_ret = self.game_conn.findPic(532, 68, 635, 135, "img/目标检测.bmp")
        if dm_ret is None:
            return False
        return True
    def getPlayerstatus(self):
        hp_base = 0.60
        mp_base = 0.80
        res_base = 0.68
        count, hp_ratio, mask = self.game_conn.findColorCount(68, 43, 244, 57, (6, 81, 89), (10, 30, 40))
        count, mp_ratio, mask = self.game_conn.findColorCount(86, 61, 243, 68, (205, 70, 80), (10, 30, 40))
        count, resource_ratio, mask = self.game_conn.findColorCount(100, 74, 216, 80, (24, 86, 91), (10, 30, 40))
        return hp_ratio / hp_base, mp_ratio / mp_base, int(resource_ratio / res_base * 100)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec_())
