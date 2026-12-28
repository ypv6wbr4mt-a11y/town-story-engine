"""Fill in the frames the renderer skipped ("--twos": every 2nd frame of each shot is drawn, plus its last one).
Each missing frame is made from the drawn frame before and after it by optical flow (OpenCV DIS): both are moved
half-way and blended. Never across a cut: the renderer always draws a shot's first and last frame.

    python bounce/tools/inbetween.py <segment_dir>        (reads twos.json + frames/, writes the missing frames)"""
import json
import os
import sys

import cv2
import numpy as np


def middle(a, b, dis, u=0.5):
    h, w = a.shape[:2]
    s = 0.5
    ga, gb = [cv2.cvtColor(cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)]
    up = lambda f: cv2.resize(f, (w, h), interpolation=cv2.INTER_LINEAR) / s  # noqa: E731
    fab, fba = up(dis.calc(ga, gb, None)), up(dis.calc(gb, ga, None))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wa = cv2.remap(a, xx - u * fab[..., 0], yy - u * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, xx - (1 - u) * fba[..., 0], yy - (1 - u) * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # where the two guesses disagree (something appeared / flashed), use the earlier drawing instead of a ghost
    d = np.abs(wa.astype(np.float32) - wb.astype(np.float32)).mean(2)
    k = np.clip((cv2.GaussianBlur(d, (0, 0), 3) - 14) / 22, 0, 1)[..., None]
    out = (wa * 0.5 + wb * 0.5) * (1 - k) + a * k
    return np.clip(out, 0, 255).astype(np.uint8)


def fill(out):
    tw = json.load(open(os.path.join(out, "twos.json")))
    drawn, fd = tw["drawn"], os.path.join(out, "frames")
    cv2.setNumThreads(2)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    rd = lambda f: cv2.imread(os.path.join(fd, "%04d.png" % f))  # noqa: E731
    prev, img = None, None
    for f in drawn:
        cur = rd(f)
        if prev is not None and f - prev > 1 and tw["cuts"][f - 1] == tw["cuts"][prev - 1]:
            for m in range(prev + 1, f):
                cv2.imwrite(os.path.join(fd, "%04d.png" % m), middle(img, cur, dis, (m - prev) / (f - prev)),
                            [cv2.IMWRITE_PNG_COMPRESSION, 2])
        prev, img = f, cur


if __name__ == "__main__":
    fill(sys.argv[1])
