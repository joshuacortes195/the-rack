# the red dot and the light for the little pistols, plus the thin plate one of them needs. x runs to the muzzle, y up, z to the right,
# in millimetres. the dot sits on y = 0 with its back at x = 0, the light hangs from y = 0 with its thumb screw at x = 0.
# use: python smallparts.py folder [names]
import sys

import numpy as np

from kit import Slab, pair, torx
from plain import glue, skin, write
from addons import pin
from sights import Parts, put, teeth
from solid import Block, bevel, both, curve, cut, join, ramp

LONG, TALL, HALF = 40.6, 24.1, 12.45


# ---- holosun 507k x2. 1.6 by 0.95 by 0.98 inches, shape read off the maker's side photos ----
def dot507k(m):
    s = Slab((-3, -3), (44, 28), 0.08)
    slope = curve([(10.2, 7.3), (15.4, 12.5), (19.4, 16.0), (21.6, 18.8), (22.8, 21.6), (23.1, 24.1)], 30, closed=False)
    front = curve([(36.3, 24.1), (37.3, 21.4), (38.3, 15.6), (39.6, 11.2), (40.6, 8.4)], 20, closed=False)
    side = s.s.outline(np.vstack([[(0.5, 0), (0, 0.6), (0, 7.3)], slope, front, [(40.6, 0.7), (40.0, 0)]]))
    b = Block((-1, -1, -14), (42, 25.4, 14), 0.24)
    az = np.abs(b.z)
    f = both(s.at(b, side), az - HALF, 0.5)
    # the roof is flat with round shoulders
    f = both(f, np.hypot(np.maximum(az - 8.6, 0), np.maximum(b.y - 20.25, 0)) - 3.85, 0.4)
    # the window is open from the back all the way through
    hole = both(both(az - 9.9, 7.6 - b.y, 2.4), b.y - 22.2, 2.6)
    f = cut(f, np.maximum(hole, 9.6 - b.x), 0.3)
    # the floor behind the glass, stepped so it doesn't shine into your eye
    step = (b.x % 1.7) / 1.7
    f = cut(f, both(both(az - 7.4, 5.8 + 0.7 * step - b.y, 0.6), np.maximum(15.5 - b.x, b.x - 35.0), 0.4), 0.2)
    # screw holes, the round pocket for the top adjuster and the notch you aim through without the dot
    f = cut(f, np.maximum(np.hypot(b.x - 11.6, az - 8.0) - 3.1, 3.4 - b.y), 0.15)
    f = cut(f, np.maximum(np.hypot(b.x - 4.4, b.z) - 3.3, 6.2 - b.y), 0.1)
    f = cut(f, both(az - 2.3, np.maximum(5.9 - b.y, b.x - 3.6), 0.2), 0.1)
    # scooped corners at the back
    f = cut(f, np.hypot(np.hypot(b.x + 1.2, az - 13.2), np.maximum(3.6 - b.y, 0) * 1.5) - 3.3, 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - 5.6, b.y - 3.8) - 3.25, 11.9 - b.z), 0.1)
    # a line around the rubber keys on the left
    keys = both(np.abs(b.x - 26.2) - 9.1, np.abs(b.y - 3.6) - 3.1, 0.9)
    f = cut(f, np.maximum(np.abs(keys) - 0.16, b.z + 12.1), 0.05)
    m["hard"].append(skin(b, f, 80000, 0.3))
    # the glass near the front, leaning back a little
    b = Block((33, 6, -11.5), (41, 24, 11.5), 0.22)
    az = np.abs(b.z)
    f = np.maximum(both(both(az - 10.1, 7.4 - b.y, 2.4), b.y - 22.4, 2.6), np.abs(b.x - 36.2 + 0.1 * (b.y - 15)) - 0.6)
    m["window"].append(skin(b, f, 4000, 0.2))
    # battery tray on the right: a long plate with a round boss, and two little tabs over it
    b = Block((20, -0.2, 11.4), (41, 11.4, 14), 0.18)
    boss = np.hypot(b.x - 30.6, b.y - 6.9)
    plate = join(both(np.abs(b.x - 30.4) - 9.0, np.abs(b.y - 3.2) - 2.7, 1.0), boss - 3.3, 1.2)
    f = both(plate, b.z - 13.2, 0.3)
    for x in (24.4, 36.4):
        f = np.minimum(f, both(both(np.abs(b.x - x) - 1.8, np.abs(b.y - 7.4) - 1.2, 0.5), b.z - 12.9, 0.2))
    f = cut(f, np.maximum(np.abs(both(np.abs(b.x - 30.4) - 7.9, np.abs(b.y - 2.8) - 1.6, 0.6)) - 0.15, 12.95 - b.z), 0.05)
    f = cut(f, np.maximum(np.abs(boss - 2.4) - 0.14, 12.95 - b.z), 0.05)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - 30.6) * 0.94 + (b.y - 6.9) * 0.34) - 0.35, np.abs(b.y - 6.9) - 1.5), 12.7 - b.z), 0.05)
    m["hard"].append(skin(b, f, 9000, 0.2))
    # adjusters: a slotted disc with two tiny holes
    b = Block((-4, -4, -1), (4, 4, 1.4), 0.14)
    q = np.hypot(b.x, b.y)
    f = both(q - 3.1, np.abs(b.z) - 0.5, 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x) - 0.35, q - 1.6), -0.2 - b.z), 0.05)
    for w in (1, -1):
        f = cut(f, np.maximum(np.hypot(b.x - w * 2.2, b.y) - 0.3, -b.z), 0.03)
    disc = skin(b, f, 3000, 0.2)
    up = {**disc, "pos": disc["pos"][:, [0, 2, 1]] * [1, 1, -1], "nor": disc["nor"][:, [0, 2, 1]] * [1, 1, -1]}
    m["button"] += [put(disc, 5.6, 3.8, 12.0), put(up, 4.4, 6.4, 0)]
    # plus and minus, one rubber pad with two round keys
    b = Block((16, -0.4, -14), (36.4, 7.6, -11.8), 0.16)
    f = both(both(np.abs(b.x - 26.2) - 8.7, np.abs(b.y - 3.6) - 2.7, 0.8), np.abs(b.z + 12.2) - 0.55, 0.2)
    for x in (20.9, 31.7):
        q = np.hypot(b.x - x, b.y - 3.6)
        f = cut(f, np.maximum(np.abs(q - 2.35) - 0.16, b.z + 12.5), 0.05)
        sign = np.maximum(np.abs(b.y - 3.6) - 0.18, np.abs(b.x - x) - 1.4)
        if x > 30:
            sign = np.minimum(sign, np.maximum(np.abs(b.x - x) - 0.18, np.abs(b.y - 3.6) - 1.4))
        f = cut(f, np.maximum(sign, b.z + 12.5), 0.03)
    m["button"].append(skin(b, f, 7000, 0.2))
    # two screws hold it down
    m["screws"] += [laid(torx(0, 0, 0, 2.5, 1), 11.6, 4.2, z) for z in (8.0, -8.0)]


# turns something that faces sideways so it faces up
def laid(p, x, y, z):
    return put({**p, "pos": p["pos"][:, [0, 2, 1]] * [1, 1, -1], "nor": p["nor"][:, [0, 2, 1]] * [1, 1, -1]}, x, y, z)


# the thin plate between that dot and a slide cut for another pattern
def plate507k(m):
    b = Block((-1, -0.6, -13), (42, 1.8, 13), 0.2)
    f = both(both(np.abs(b.x - 20.3) - 20.3, np.abs(b.z) - 11.6, 1.0), np.abs(b.y - 0.6) - 0.62, 0.15)
    m["hard"].append(skin(b, f, 2500, 0.2))


# ---- streamlight tlr-7 x sub, the one with jaws for a 1913 rail. 2.51 inches long, the rest scaled off that ----
K = 0.0884
X, Y = (lambda v: (379 - v) * K), (lambda v: (82 - v) * K)
MID, R = Y(220), 11.75


def tlr7x(m):
    s = Slab((-37, -30), (32, 8), 0.08)
    q = lambda *a: [(X(x), Y(y)) for x, y in a]
    # the tube, pinched in on both sides so it stays slim, with a fat battery end that drops lower
    b = Block((X(562), Y(388), -14), (X(116), 1.2, 14), 0.24)
    az, up = np.abs(b.z), b.y - MID
    r = np.hypot(up, b.z)
    tube = both(r - R, np.maximum(b.x - X(118), X(562) - b.x), 0.5)
    low = s.draw(q((562, 80), (245, 80), (230, 140), (400, 300), (470, 352), (520, 384), (562, 384)), [0.3, 0.5, 3, 6, 6, 1.5, 0.3])
    f = join(tube, both(s.at(b, low), np.hypot(np.maximum(az - 7.2, 0), np.maximum(np.abs(b.y + 14) - 9.5, 0)) - 4.2, 0.6), 1.0)
    # the scoops on both sides
    pinch = s.draw(q((186, 150), (172, 210), (186, 280), (200, 330), (330, 300), (420, 292), (524, 300), (527, 190), (505, 155), (240, 150)), [6, 8, 6, 4, 9, 9, 6, 4, 3, 4])
    f = cut(f, both(s.at(b, pinch), 9.7 - az, 1.6), 1.4)
    # flat on top where the rail sits
    f = both(f, b.y - 0.0, 0.3)
    f = cut(f, np.maximum(np.abs(b.x) - 2.3, np.maximum(-1.6 - b.y, az - 9)), 0.15)
    m["hard"].append(skin(b, f, 52000, 0.3))
    # the head: a smooth ring, a bright seam behind it and a dished front
    b = Block((X(112), MID - 13, -13), (X(40), MID + 13, 13), 0.24)
    r = np.hypot(b.y - MID, b.z)
    f = both(r - R, np.maximum(X(110) - b.x, b.x - X(41)), 0.7)
    f = cut(f, np.maximum(np.abs(b.x - X(46)) - 0.15, R - 0.35 - r), 0.05)
    a = np.arctan2(b.y - MID, b.z)
    f = np.maximum(f, np.where(np.abs(b.x - X(78)) < 3.2, r - R + 0.18 * ramp(0.2, 0.32, np.abs((a / np.pi * 3) % 1 - 0.5)), -9))
    f = cut(f, np.maximum(r - 9.7, X(100) - b.x), 0.35)
    m["hard"].append(skin(b, f, 20000, 0.3))
    b = Block((X(121), MID - 12, -12), (X(106), MID + 12, 12), 0.22)
    r = np.hypot(b.y - MID, b.z)
    m["polished"].append(skin(b, both(r - 11.3, np.abs(b.x - X(113.5)) - 0.55, 0.1), 2500, 0.2))
    # reflector, led and glass
    b = Block((X(108), MID - 11, -11), (X(44), MID + 11, 11), 0.24)
    r = np.hypot(b.y - MID, b.z)
    cone = X(96) + 3.6 * np.clip(r / 9.7, 0, 1) ** 1.8
    m["polished"].append(skin(b, both(np.maximum(b.x - cone, cone - 0.8 - b.x), r - 9.75, 0.1), 5000, 0.3))
    m["gold"].append(skin(b, both(r - 1.5, np.abs(b.x - X(91)) - 0.6, 0.2), 500, 0.3))
    m["lens"].append(skin(b, both(np.abs(b.x - X(50)) - 0.5, r - 9.75, 0.1), 1500, 0.3))
    # the back cap, cut down at a slant for the paddles
    cap = s.draw(q((560, 80), (617, 80), (619, 118), (634, 126), (684, 170), (700, 300), (696, 360), (640, 364), (634, 376), (560, 383)), [0.3, 1, 1.5, 1, 2, 4, 0.6, 1, 0.6, 0.3])
    b = Block((X(706), Y(388), -13), (X(558), 1, 13), 0.24)
    az = np.abs(b.z)
    f = both(s.at(b, cap), np.hypot(np.maximum(az - 7.2, 0), np.maximum(np.abs(b.y + 14) - 9.5, 0)) - 4.2, 0.5)
    f = cut(f, np.maximum(np.abs(b.x - X(562)) - 0.14, 9 - np.maximum(az, np.abs(b.y + 13))), 0.05)
    # a little button that lets the cap swing open
    f = np.minimum(f, both(np.abs(b.x - X(626)) - 0.7, np.maximum(np.abs(b.y - Y(100)) - 1.4, az - 6), 0.2))
    m["poly"].append(skin(b, f, 14000, 0.3))
    m["screws"].append(pair(pin(X(649), Y(193), 0.75, 10.6, 11.75, 0.15, 400)))
    # one paddle on each side, ribbed at the top and leaning out
    paddle = s.draw(q((673, 172), (690, 173), (706, 192), (755, 209), (763, 314), (742, 331), (710, 333)), [0.5, 1, 1.5, 1.2, 1.5, 1.5, 0.6])
    b = Block((X(766), Y(336), 1.4), (X(670), Y(168), 15), 0.2)
    lean = 8.2 + 0.16 * (X(673) - b.x)
    f = both(s.at(b, paddle), np.maximum(3.0 - b.z, np.abs(b.z - lean) - 3.2), 0.6)
    f = cut(f, np.maximum(np.abs(((b.x - X(700)) / 1.25) % 1 - 0.5) * 1.25 - 0.28, np.maximum(np.maximum(Y(214) - b.y, b.x - X(700)), -0.55 - s.at(b, paddle))), 0.08)
    m["poly"].append(pair(skin(b, f, 7000, 0.3)))
    # the jaws. each one stands up past the rail with a ridge that hooks into its groove
    jaw = s.draw(q((280, 23), (498, 23), (500, 80), (511, 134), (500, 142), (256, 142), (248, 130), (262, 78)), [1.6, 1.6, 2, 1, 1, 1, 1, 2])
    for w in (1, -1):
        b = Block((X(514), Y(146), 6.5), (X(244), Y(18), 15), 0.2)
        rail = np.maximum(b.z - 12.5, -b.y)
        nib = both(np.abs(b.y - 3.1) - 0.75, 10.1 - b.z, 0.2)
        f = both(both(s.at(b, jaw), b.z - 14.0 + 0.35 * np.maximum(b.y - 3.6, 0), 0.4), 7.5 - b.z, 0.2)
        f = cut(f, cut(rail, nib, 0.2), 0.15)
        if w < 0:
            f = cut(f, np.maximum(np.hypot(b.x, b.y - Y(97)) - 5.3, 13.0 - b.z), 0.1)
            for x in (286, 470):
                f = cut(f, np.maximum(np.hypot(b.x - X(x), b.y - Y(104)) - 2.1, 12.6 - b.z), 0.1)
        else:
            f = cut(f, np.maximum(join(np.hypot(b.x, b.y - Y(97)) - 2.7, both(np.abs(b.x) - 2.6, np.abs(b.y - Y(82)) - 1.5, 0.2)), 12.7 - b.z), 0.1)
        p = skin(b, f, 11000, 0.25)
        m["hard"].append(p if w > 0 else flip(p))
    m["steel"].append(pin(0, Y(97), 1.3, 11, 13.5, 0.4, 900))
    for x in (286, 470):
        m["screws"].append(flip(torx(X(x), Y(104), 12.7, 1.8, 1)))
    # the big thumb screw with its toothed edge and coin slot
    b = Block((-6, Y(97) - 6, 12.4), (6, Y(97) + 6, 17.4), 0.16)
    q_, a = np.hypot(b.x, b.y - Y(97)), np.arctan2(b.y - Y(97), b.x)
    f = bevel(q_ - 5.0 + 0.35 * (1 - np.clip(teeth(a, 5.0, 36) / 0.45, 0, 1)), np.maximum(12.8 - b.z, b.z - 16.4), 0.3)
    f = cut(f, np.maximum(np.abs(b.y - Y(97)) - 0.9, 15.1 - b.z), 0.1)
    m["steel"].append(flip(skin(b, f, 9000, 0.2)))


# the same piece on the left side
def flip(p):
    return {"pos": p["pos"] * [1, 1, -1], "nor": p["nor"] * [1, 1, -1], "tri": np.asarray(p["tri"])[:, ::-1], "ao": p["ao"]}


NAMES = {"dot507k": dot507k, "plate507k": plate507k, "tlr7x": tlr7x}

if __name__ == "__main__":
    for name in sys.argv[2:] or NAMES:
        m = Parts()
        NAMES[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        spots = np.concatenate([p["pos"] for v in m.values() for p in v])
        print("box", np.round(spots.min(0), 1), np.round(spots.max(0), 1))
