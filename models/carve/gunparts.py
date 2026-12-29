# the red dot for the full size pistols, drawn where it sits on the glock.
# x runs to the muzzle, y up from the middle of the barrel and z to the right, in millimetres. use: python gunparts.py folder [names]
import sys

import numpy as np

from plain import glue, skin, write
from sights import Parts, put
from solid import Block, Sheet, both, curve, cut, join, ramp


def flat(b, s, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return s.read(field, x, y)[:, :, None]


# ---- holosun 507c x2 on a plate in the slide of the glock ----
# 1.78 by 1.15 by 1.15 inches, the shape read off the maker's side photos
def dot(m):
    s = Sheet((-3, -3), (49, 34), 0.08)
    side = s.outline(np.vstack([[(0.2, 0), (0, 2.4), (0.4, 7.0), (2.6, 9.2), (12.6, 9.2)], curve([(13.0, 9.6), (17.4, 13.2), (21.2, 18.4), (23.4, 24.4), (24.2, 28.8)], 24, closed=False), [(24.8, 29.2), (42.0, 29.2), (42.6, 28.8), (43.4, 18.4), (45.0, 9.6), (45.2, 0)]]))
    b = Block((-1, -1.2, -16.4), (46.4, 30.4, 16.4), 0.26)
    az = np.abs(b.z)
    f = both(flat(b, s, side), az - 14.6 + 0.9 * ramp(8.6, 11.4, b.y), 0.5)
    # the roof is a wide arch
    f = both(f, np.hypot(np.maximum(az - 5.4, 0), np.maximum(b.y - 20.9, 0)) - 8.3, 0.6)
    # open from the back all the way through, with a wide window
    window = both(both(az - 11.6, 9.0 - b.y, 2.0), np.hypot(np.maximum(az - 4.4, 0), np.maximum(b.y - 18.0, 0)) - 7.2, 0.6)
    f = cut(f, np.maximum(window, 12.0 - b.x), 0.3)
    under = np.hypot(np.maximum(az - 4.6, 0), np.maximum(b.y - 19.4, 0)) - 7.2
    f = cut(f, np.maximum(np.maximum(np.maximum(az - 11.6, under), 6.4 - b.y), np.maximum(13.6 - b.x, b.x - 38.4)), 0.4)
    # steps on the floor inside, and the slanted corners at the back
    f = np.minimum(f, np.maximum(np.maximum(az - 12, np.maximum(16 - b.x, b.x - 38)), np.abs(b.y - 5.6 - 0.5 * ((b.x % 2.0) / 2.0)) - 0.8))
    f = np.maximum(f, (az * 0.62 - b.x * 0.55 + b.y * 0.56 - 11.8))
    # flutes along both sides and a shallow bed for the solar cell
    for y0, x0, x1 in ((18.4, 25.6, 41.0), (12.6, 22.6, 42.0)):
        f = cut(f, np.hypot(np.hypot(np.maximum(np.abs(b.x - (x0 + x1) / 2) - (x1 - x0) / 2, 0), b.y - y0), np.maximum(az - 15.0, 0) - np.maximum(14.4 - az, 0)) - 1.0, 0.3)
    roof = np.hypot(np.maximum(az - 5.4, 0), np.maximum(b.y - 20.9, 0)) - 8.3
    bed = both(np.abs(b.x - 33.2) - 5.6, az - 9.8, 0.8)
    f = cut(f, np.maximum(np.maximum(bed, -0.7 - roof), 20 - b.y), 0.1)
    # round pockets for the adjusters, and the buttons on the left
    f = cut(f, np.maximum(np.hypot(b.x - 9.6, b.y - 4.2) - 3.4, 14.0 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 5.6, b.z) - 3.2, 8.6 - b.y), 0.1)
    keys = both(np.abs(b.x - 31.4) - 8.8, np.abs(b.y - 3.9) - 3.0, 0.9)
    f = cut(f, np.maximum(np.abs(keys) - 0.14, b.z + 14.3), 0.05)
    parts = [("hard", skin(b, f, 90000, 0.3))]
    # the solar cell itself: squares under glass
    b = Block((27, 19, -11), (39.6, 30, 11), 0.2)
    roof = np.hypot(np.maximum(np.abs(b.z) - 5.4, 0), np.maximum(b.y - 20.9, 0)) - 8.3
    bed = both(np.abs(b.x - 33.2) - 5.4, np.abs(b.z) - 9.6, 0.8)
    f = np.maximum(np.maximum(bed, np.abs(roof + 0.8) - 0.4), 20 - b.y)
    lines = np.minimum(np.abs(b.x - 33.2) - 0.14, np.abs((np.abs(b.z) + 1.55) % 3.1 - 1.55) - 0.14)
    parts.append(("glass", skin(b, cut(f, np.maximum(lines, -0.65 - roof), 0.03), 16000, 0.2)))
    # the lens leans back a little
    b = Block((38.4, 5.6, -13), (43.6, 27, 13), 0.24)
    az = np.abs(b.z)
    f = np.maximum(both(both(az - 11.8, 8.2 - b.y, 2.0), np.hypot(np.maximum(az - 4.4, 0), np.maximum(b.y - 18.0, 0)) - 7.5, 0.6), np.abs(b.x - 41.4 + 0.06 * (b.y - 16)) - 0.7)
    parts.append(("window", skin(b, f, 5000, 0.2)))
    # battery tray on the right: a raised plate with a round screw boss
    b = Block((20.6, -0.4, 13.2), (42, 12, 16.4), 0.2)
    plate = join(both(np.abs(b.x - 31.4) - 9.0, np.abs(b.y - 3.3) - 2.9, 1.0), np.hypot(b.x - 31.2, b.y - 6.6) - 3.2, 1.2)
    f = both(plate, b.z - 15.7, 0.4)
    f = cut(f, np.maximum(np.abs(both(np.abs(b.x - 31.4) - 7.9, np.abs(b.y - 2.7) - 1.7, 0.6)) - 0.16, 15.4 - b.z), 0.05)
    f = cut(f, np.maximum(np.abs(np.hypot(b.x - 31.2, b.y - 6.6) - 2.3) - 0.14, 15.4 - b.z), 0.05)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - 31.2) * 0.97 - (b.y - 6.6) * 0.24) - 0.4, np.abs(b.y - 6.6) - 1.7), 15.0 - b.z), 0.05)
    parts.append(("hard", skin(b, f, 9000, 0.2)))
    # adjusters: a slotted disc with two tiny holes
    b = Block((-4, -4, -1), (4, 4, 1.4), 0.14)
    q = np.hypot(b.x, b.y)
    f = both(q - 3.25, np.abs(b.z) - 0.5, 0.1)
    f = cut(f, np.maximum(np.abs(q - 1.9) - 0.1, 0.25 - b.z), 0.03)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x * 0.57 - b.y * 0.82) - 0.35, q - 1.7), -0.2 - b.z), 0.05)
    for w in (1, -1):
        f = cut(f, np.maximum(np.hypot(b.x - w * 2.1, b.y - w * 1.5) - 0.3, 0 - b.z), 0.03)
    disc = skin(b, f, 3000, 0.2)
    up = lambda p: {**p, "pos": p["pos"][:, [0, 2, 1]] * [1, 1, -1], "nor": p["nor"][:, [0, 2, 1]] * [1, 1, -1]}
    parts += [("button", put(disc, 9.6, 4.2, 14.2)), ("button", put(up(disc), 5.6, 8.8, 0))]
    for x in (28.0, 35.0):
        b = Block((x - 3.4, 0.4, -15.4), (x + 3.4, 7.4, -13.6), 0.16)
        q = np.hypot(b.x - x, b.y - 3.9)
        f = both(q - 2.5, np.abs(b.z + 14.3) - 0.7, 0.3)
        sign = np.maximum(np.abs(b.y - 3.9) - 0.16, np.abs(b.x - x) - 1.3)
        if x < 30:
            sign = np.minimum(sign, np.maximum(np.abs(b.x - x) - 0.16, np.abs(b.y - 3.9) - 1.3))
        parts.append(("button", skin(b, cut(f, np.maximum(sign, b.z + 14.75), 0.03), 2500, 0.2)))
    # the plate under it fills the cut in the slide
    b = Block((-0.6, -2.6, -13.4), (46, 0.6, 13.4), 0.3)
    parts.append(("hard", skin(b, both(both(np.abs(b.x - 22.6) - 22.3, np.abs(b.z) - 12.2, 1.4), np.abs(b.y + 1.0) - 1.1, 0.3), 3000)))
    for kind, p in parts:
        m[kind].append(put(p, 21.6, 9.3))


# ---- hogue grips for the python ----
# rounds a flat outline over its edge, so it's full in the hand
def palm(b, d, half, deep, edge=0.42):
    t = np.clip(-d / deep, 0, 1)
    return both(d, (np.abs(b.z) - half * (1 - edge) - half * edge * np.sqrt(1 - (1 - t) ** 2)) * 0.7, 1.0)


PARTS = {"dot507": dot}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        path = f"{sys.argv[1]}/{name}.glb"
        m = Parts()
        PARTS[name](m)
        write(path, {k: glue(*v) for k, v in m.items()})
