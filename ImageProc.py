import cv2
import numpy as np
def imread_unicode(path, flags=cv2.IMREAD_COLOR):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), flags)

def locate(source, wanted, accuracy=0.90):
    wanted_cv = imread_unicode(wanted)
    result = cv2.matchTemplate(source, wanted_cv, cv2.TM_CCOEFF_NORMED, mask=None)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    if max_val >= accuracy:
        return max_loc
    else:
        return None

def locate_all(source, wanted, accuracy=0.92):
    loc_pos = []
    wanted_cv = imread_unicode(wanted)
    result = cv2.matchTemplate(source, wanted_cv, cv2.TM_CCOEFF_NORMED, mask=None)
    location = np.where(result >= accuracy)

    h, w = wanted_cv.shape[:2]
    ex, ey = 0, 0
    for pt in zip(*location[::-1]):
        x = pt[0]
        y = pt[1]

        if (x - ex) < w and y - ey < h:  # 去掉距形重叠的点
            continue
        ex, ey = x, y

        loc_pos.append([int(x), int(y)])
    return loc_pos
def match_diff(img1, img2):
    prev_gray = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(prev_gray, gray)

    _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, np.ones((1, 1), np.uint8))
    thresh = cv2.dilate(thresh, None, iterations=1)  # 膨胀让轮廓更完整

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    res = None
    area_base = 30
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > area_base:
            area_base = area
            x, y, w, h = cv2.boundingRect(cnt)
            res = (x, y, w, h)

    return res

def find_color_count(img, target_color, tolerance=(10, 20, 30)):

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    h, s, v = hsv_to_opencv(*target_color)
    dh, ds, dv = hsv_to_opencv(*tolerance)

    lower = np.array([max(0, h - dh), max(0, s - ds), max(0, v - dv)])
    upper = np.array([min(179, h + dh), min(255, s + ds), min(255, v + dv)])

    mask = cv2.inRange(hsv, lower, upper)

    count = cv2.countNonZero(mask)
    total = img.shape[0] * img.shape[1]
    ratio = count / total

    return count, ratio, mask

def hsv_to_opencv(h, s, v):
    H = int(h / 2)  # 0~360 -> 0~179
    S = int(s * 255) if s <= 1 else int(s * 2.55)  # 0~1 或 0~100 -> 0~255
    V = int(v * 255) if v <= 1 else int(v * 2.55)
    return (H, S, V)

def opencv_to_hsv(H, S, V):
    h = H * 2
    s = S / 255
    v = V / 255
    return (h, s, v)
