# turns a light photo (.hdr) into a small jpg the page can turn back into light.
# use: python room.py photo.hdr out.jpg [width] [quality] [how much color to take out, in percent]
import sys

import numpy as np
from PIL import Image


# reads the packed rows of an .hdr file: three colors that share one brightness
def read(path):
    raw = open(path, "rb").read()
    head = raw.index(b"\n\n") + 2
    end = raw.index(b"\n", head)
    _, h, _, w = raw[head:end].split()
    h, w = int(h), int(w)
    at, out = end + 1, np.zeros((h, 4, w), np.uint8)
    for y in range(h):
        # every row starts with a small marker, then each channel is runs and plain bytes
        at += 4
        for c in range(4):
            x = 0
            while x < w:
                n = raw[at]
                if n > 128:
                    out[y, c, x:x + n - 128] = raw[at + 1]
                    x, at = x + n - 128, at + 2
                else:
                    out[y, c, x:x + n] = np.frombuffer(raw, np.uint8, n, at + 1)
                    x, at = x + n, at + 1 + n
    e = out[:, 3].astype(np.float32)
    return out[:, :3].transpose(0, 2, 1) * np.where(e > 0, 2.0 ** (e - 136), 0)[..., None]


# c / (1 + c) squeezes any brightness under one, so a lamp still comes back brighter than white
def pack(src, out, width=2048, quality=86, calm=25):
    a = read(src).astype(np.float32)
    h, w = a.shape[:2]
    k = w // width
    a = a.reshape(h // k, k, width, k, 3).mean((1, 3))
    # shop lamps are greenish on camera. balance the room by the light it gives, calm the colors, and turn lamps plain white
    glow = np.clip(a, 0, 4).mean((0, 1)) * 0.5 + np.median(a.reshape(-1, 3), axis=0) * 0.5
    a *= glow.mean() / glow
    b = a.mean(axis=2, keepdims=True)
    a += (b - a) * np.clip(calm / 100 + (b - 0.5) / 0.7, 0, 1)
    print("brightest", a.max(), "middle", np.median(a))
    v = (a / (1 + a)) ** (1 / 2.2)
    Image.fromarray(np.round(v * 255).astype(np.uint8)).save(out, quality=quality, subsampling=0)


if __name__ == "__main__":
    pack(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]))
