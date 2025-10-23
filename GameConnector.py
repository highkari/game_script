import time

from paddleocr import PaddleOCR
import winhelper
import numpy as np
import ImageProc

MAX_SCREEN_SIZE = (1920, 1080)
class GameConnector:
    def __init__(self):
        self._mouse_x = 0
        self._mouse_y = 0
        self.ocrBlock = PaddleOCR(
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False)

    def connect(self):
        hwnd = winhelper.GetHwnd("", "ArkEngine")  # ArkEngine
        res = winhelper.BindHwnd(hwnd,False)
        print("Bind hwnd result:", res)
        winhelper.SetScale(MAX_SCREEN_SIZE[0],MAX_SCREEN_SIZE[1])

    def setForeGround(self):
        winhelper.SetForeground()

    def getCursorPos(self):
        return self._mouse_x, self._mouse_y

    def mouseReset(self):
        winhelper.MouseMove(0, 0)

    def moveTo(self, x: int, y: int):
        winhelper.MouseMove(x, y)
        self._mouse_x, self._mouse_y = x, y

    def keyPress(self, key: str):
        winhelper.KeyPress(key_to_vk(key))

    def leftClick(self):
        winhelper.MouseClick(1)  # 左键

    def rightClick(self):
        winhelper.MouseClick(3)  # 右键

    def screen_rect(self, x1: int, y1: int, x2: int, y2: int):
        result = winhelper.Capture_gdi()
        return result[y1:y2+1, x1:x2+1, :]

    def findPic(self, x1: int, y1: int, x2: int, y2: int, wanted: str = None, accuracy=0.90):
        # self.mouseReset()
        img = self.screen_rect(x1, y1, x2, y2)
        for template in wanted.split("|"):
            res = ImageProc.locate(img, template, accuracy)
            if res is not None:
                return x1 + res[0], y1 + res[1], img
        return None

    def findPicDiff(self,x1: int, y1: int, x2: int, y2: int, frame_interval = 0.3):
        time1 = time.perf_counter()
        img1 = self.screen_rect(x1, y1, x2, y2)
        time2 = time.perf_counter()
        if time2 - time1 < frame_interval:
            time.sleep(frame_interval - time2 + time1)
        img2 = self.screen_rect(x1, y1, x2, y2)
        return ImageProc.match_diff(img1, img2)

    def findColorCount(self, x1: int, y1: int, x2: int, y2: int, target_hsv_color=(0,0,0),color_tolerance=(10,20,30)):
        img = self.screen_rect(x1, y1, x2, y2)
        return ImageProc.find_color_count(img, target_hsv_color, color_tolerance)

    def ocrMulti(self, x1: int, y1: int, x2: int, y2: int):
        '''
        Returns:
            res["rec_texts"]
            res["rec_boxes"]
        '''
        img = self.screen_rect(x1, y1, x2, y2)
        result = self.ocrBlock.predict(img)
        if len(result) > 0:
            return result[0]
        else:
            return None



def key_to_vk(key: str) -> int:
    key = key.lower()
    return VK_CODE.get(key, -1)

VK_CODE = {
    '`': 0xC0,
    'backspace': 0x08,
    'tab': 0x09,
    'enter': 0x0D,
    'shift': 0x10,
    'ctrl': 0x11,
    'alt': 0x12,
    'pause': 0x13,
    'caps_lock': 0x14,
    'esc': 0x1B,
    'space': 0x20,
    'page_up': 0x21,
    'page_down': 0x22,
    'end': 0x23,
    'home': 0x24,
    'left_arrow': 0x25,
    'up_arrow': 0x26,
    'right_arrow': 0x27,
    'down_arrow': 0x28,
    'insert': 0x2D,
    'delete': 0x2E,
    '0': 0x30,
    '1': 0x31,
    '2': 0x32,
    '3': 0x33,
    '4': 0x34,
    '5': 0x35,
    '6': 0x36,
    '7': 0x37,
    '8': 0x38,
    '9': 0x39,
    'a': 0x41,
    'b': 0x42,
    'c': 0x43,
    'd': 0x44,
    'e': 0x45,
    'f': 0x46,
    'g': 0x47,
    'h': 0x48,
    'i': 0x49,
    'j': 0x4A,
    'k': 0x4B,
    'l': 0x4C,
    'm': 0x4D,
    'n': 0x4E,
    'o': 0x4F,
    'p': 0x50,
    'q': 0x51,
    'r': 0x52,
    's': 0x53,
    't': 0x54,
    'u': 0x55,
    'v': 0x56,
    'w': 0x57,
    'x': 0x58,
    'y': 0x59,
    'z': 0x5A,
    'kp0': 0x60,
    'kp1': 0x61,
    'kp2': 0x62,
    'kp3': 0x63,
    'kp4': 0x64,
    'kp5': 0x65,
    'kp6': 0x66,
    'kp7': 0x67,
    'kp8': 0x68,
    'kp9': 0x69,
    'multiply': 0x6A,
    'add': 0x6B,
    'separator': 0x6C,
    'subtract': 0x6D,
    'decimal': 0x6E,
    'divide': 0x6F,
    'f1': 0x70,
    'f2': 0x71,
    'f3': 0x72,
    'f4': 0x73,
    'f5': 0x74,
    'f6': 0x75,
    'f7': 0x76,
    'f8': 0x77,
    'f9': 0x78,
    'f10': 0x79,
    'f11': 0x7A,
    'f12': 0x7B,
    'num_lock': 0x90,
    'scroll_lock': 0x91,
}
