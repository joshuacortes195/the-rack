# more sights for the ar rifles. each one is carved around its own middle line, then set down at the right height over the rail.
# x runs to the muzzle, y up and z to the right, in millimetres. use: python sights.py folder [names]
import sys

import numpy as np

from kit import EYE, TOP, Slab, box, five, omni, seat, torx
from optic import wrapped
from paint import Art
from plain import glue, skin, tube, write
from solid import Block, bevel, both, cut, join, ramp

# how high the middle of the glass sits over the rail. trijicon prints 1.538 inches for its mount, warne calls its height 1.54
LOW = 39.07


class Parts(dict):
    # makes room for a kind of part the first time it shows up
    def __missing__(self, k):
        self[k] = []
        return self[k]


# moves meshes somewhere else, and turns them half way around the tube when asked
def put(p, x=0.0, y=0.0, z=0.0, over=False):
    k = np.array([1, -1, -1]) if over else np.ones(3)
    return {**p, "pos": p["pos"] * k + [x, y, z], "nor": p["nor"] * k}


# how far a spot is from the nearest of so many lines around a circle, along the circle. shift slides them
def teeth(a, r, count, shift=0.0):
    return np.abs((a / (2 * np.pi) * count + shift) % 1 - 0.5) * 2 * np.pi / count * r


# a hex socket screw facing sideways
def bolt(x, y, z, r, way):
    b = Block((x - r - 1, y - r - 1, z - 3), (x + r + 1, y + r + 1, z + 3), 0.24)
    q, t = np.hypot(b.x - x, b.y - y), (b.z - z) * way
    six = np.maximum.reduce([np.abs((b.x - x) * np.cos(k) + (b.y - y) * np.sin(k)) for k in (0, np.pi / 3, 2 * np.pi / 3)])
    return skin(b, cut(both(q - r, np.abs(t) - 2.2, 0.5), np.maximum(six - r * 0.46, 0.4 - t), 0.1), 2400, 0.3)


# a coated lens across the tube, bulging to one side
def pane(x, r0, way, bulge=1.8):
    b = Block((x - 5, -r0 - 1, -r0 - 1), (x + 5, r0 + 1, r0 + 1), 0.45)
    q = np.hypot(b.y, b.z)
    return skin(b, both(np.abs(b.x - x - way * bulge * (0.5 - (q / r0) ** 2)) - 0.9, q - r0, 0.2), 5000)


# ---- vortex strike eagle 1-8x24 in a warne 8551m mount ----
# vortex prints the lengths: 10.0 inches in all, 2.9 of front tube, 1.9 of tube behind the dials
def scope(m, LOW=LOW, TOP=TOP):
    F = 469.0
    n = Parts()
    b = Block((F - 256, -25, -25), (F + 2, 25, 25), 0.55)
    d = F - b.x
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    prof = [(0, 15.0), (72, 15.0), (160, 15.0), (164, 15.4), (169, 20.4), (171, 21.0), (175, 21.0), (175.2, 20.2), (197, 20.2), (197.3, 20.8), (238, 21.1), (238.4, 20.4), (240, 20.4), (240.4, 21.5), (252.6, 21.5), (254, 20.3)]
    f = both(r - np.interp(d, *np.array(prof).T), np.abs(d - 127) - 127, 0.7) * 0.97
    # the round block the dials grow out of
    ball = both(np.sqrt((np.maximum(np.abs(d - 94) - 7, 0) / 1.0) ** 2 + r ** 2) - 19.6, np.abs(d - 94) - 20.3, 2)
    f = join(f, ball, 6)
    # threads inside the front, and a hollow back
    f = cut(f, np.maximum(r - 12.7 + 0.25 * np.cos(d * 2 * np.pi / 0.9) * (d < 9), d - 14), 0.3)
    f = cut(f, np.maximum(r - np.interp(d, [240, 247, 254], [17.6, 17.6, 19.4]), 243 - d), 0.3)
    m["tube"].append(put(skin(b, f, 120000), y=TOP + LOW))
    # the zoom ring: long flutes in two rows that miss each other
    b = Block((F - 199, -24, -24), (F - 173, 24, 24), 0.42)
    d = F - b.x
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 22.0, np.abs(d - 185) - 9.6, 0.9)
    for row, c in enumerate((179.6, 189.6)):
        f = cut(f, np.maximum(both(teeth(a, 22, 46, 0.5 * row) - 0.75, np.abs(d - c) - 6.6, 0.5), 21.1 - r), 0.3)
    m["knobs"].append(put(skin(b, both(f, 19 - r, 0.2), 60000), y=TOP + LOW))
    # the lever on it: a flat block with a waisted post
    b = Block((F - 197, 18, -11), (F - 173, 42, 11), 0.34)
    d = F - b.x
    f = bevel(np.maximum(np.abs(d - 185) - 8.6, np.abs(b.z) - 9.4 + 0.8 * np.maximum(b.y - 20, 0)), b.y - 25.4, 1.2)
    q = np.hypot(d - 185, b.z)
    f = join(f, both(q - np.interp(b.y, [24, 27, 31, 35, 37, 40], [4.0, 3.3, 2.7, 3.2, 3.6, 3.6]), b.y - 39.6, 0.6), 1.2)
    m["knobs"].append(put(skin(b, np.maximum(f, 20 - np.hypot(b.y, b.z)), 12000, 0.3), y=TOP + LOW))
    # the ring around the eyepiece, with notches that get narrower toward the front
    b = Block((F - 255, -24, -24), (F - 238, 24, 24), 0.42)
    d = F - b.x
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 21.9, np.abs(d - 246) - 5.4, 0.5)
    for row in (0, 1):
        f = cut(f, np.maximum(np.maximum(teeth(a, 22, 40, 0.5 * row) - np.interp(d, [240, 252], [0.2, 1.3] if row else [1.2, 0.2]), np.abs(d - (248.4 if row else 243.6)) - 4), 21.0 - r), 0.2)
    m["knobs"].append(put(skin(b, both(f, 19.6 - r, 0.2), 36000), y=TOP + LOW))

    # one cap: a notched skirt with a smooth, wide lid
    def cap(axis, way, slot):
        lo, hi = ((-17, 15, -17), (17, 36, 17)) if axis == "y" else ((-17, -17, 15 if way > 0 else -36), (17, 17, 36 if way > 0 else -15))
        b = Block(lo, hi, 0.36)
        t, q = (b.y, b.z) if axis == "y" else (b.z * way, b.y)
        r, a = np.hypot(b.x, q), np.arctan2(b.x, q)
        f = both(r - 13.4, np.maximum(16 - t, t - 26), 0.3)
        ring = both(r - 14.6, np.abs(t - 23.2) - 3.0, 0.4)
        for row in (0, 1):
            ring = cut(ring, np.maximum(np.maximum(teeth(a, 14.6, 30, 0.5 * row) - np.interp(t, [20, 26], [1.1, 0.2] if row else [0.2, 1.1]), np.abs(t - (21.6 if row else 24.8)) - 2.4), 13.7 - r), 0.2)
        lid = bevel(r - 14.9, np.maximum(26.6 - t, t - 32.6), 1.5)
        f = np.minimum(np.minimum(f, ring), lid)
        f = cut(f, np.maximum(np.abs(r - 11.6) - 0.3, 32.2 - t), 0.1)
        if slot:
            f = cut(f, both(np.maximum(np.abs(b.x * 0.97 + q * 0.26) - 1.1, r - 8.4), 31.2 - t, 0.3), 0.3)
        return put(skin(b, f, 34000, 0.3), x=F - 94, y=TOP + LOW)
    m["knobs"] += [cap("y", 1, False), cap("z", 1, False), cap("z", -1, True)]
    # zoom numbers on the strip behind the ring, read from the back
    b = Block((-2.6, -21.6, -21.6), (2.6, 21.6, 21.6), 0.24)
    art = Art((-68, 0), (68, 5.2), 22)
    deg = np.pi / 180 * 20.8
    for word, at in (("1", -86), ("2", -32), ("3", -3), ("4", 18), ("5", 38), ("6", 56), ("7", 74), ("8", 92)):
        art.words(word, (at * deg, 2.4), 2.5, "Arial Bold.ttf", turn=90)
    m["marks"].append(put(skin(b, wrapped(b, art, art.sheet(0.03), 20.88, 0.16, -2.6), 7000, 0.2), x=F - 199.4, y=TOP + LOW))
    m["glass"] += [put(pane(F - 13, 12.9, 1), y=TOP + LOW), put(pane(F - 243, 17.8, -1, 2.4), y=TOP + LOW)]


# a scope in the mount for flat top rifles: two rings on one spine, clamped to the rail near the back
def eagle(m):
    scope(m)
    F = 469.0
    front, rear = F - 45, F - 45 - 82.55
    up = TOP + LOW
    for x0, lean in ((front, -1), (rear, 0)):
        b = Block((x0 - 34, -LOW - 1, -24), (x0 + 12, 21, 24), 0.42)
        r, az = np.hypot(b.y, b.z), np.abs(b.z)
        wide = np.abs(b.x - x0) - 9.27
        # round on top, flat on the sides where the screws go
        f = both(both(r - 19.4, wide, 0.9), 0 * r - 9, 0)
        ear = bevel(np.maximum(az - 21.6, np.abs(b.y + 1.0) - 10.4), np.maximum(az * 0.72 + b.y * 0.7 - 20.4, az * 0.72 - b.y * 0.7 - 20.4), 0.5)
        f = join(f, both(ear, wide, 0.9), 1.4)
        # a shallow channel over the top
        f = cut(f, np.maximum(np.abs(b.x - x0) - 3.0 - 0.6 * np.maximum(r - 18.4, 0), np.maximum(18.5 - r, 6 - b.y)), 0.8)
        # the leg narrows to the spine. the front one leans back toward the clamp
        low = -b.y - 12
        mid = x0 + lean * np.clip(low - 2.5, 0, 30) * 1.05
        leg = both(np.abs(b.x - mid + lean * 1.0) - np.interp(low, [0, 10, 22], [9.0, 8.2, 11.0]), np.maximum(az - np.interp(low, [0, 8, 16, 27], [18.5, 14.0, 10.6, 10.6]), np.maximum(-b.y - LOW + 0.8, b.y + 9)), 1.0)
        f = join(f, leg, 3.0)
        f = cut(f, r - 15.05, 0.15)
        f = cut(f, np.maximum(np.abs(b.y) - 0.28, 15 - r), 0.05)
        for s in (1, -1):
            for sx in (4.3, -4.3):
                f = cut(f, np.maximum(np.hypot(b.x - x0 - sx, b.z - s * 18.9) - 2.7, 5.2 - b.y), 0.3)
                c = Block((x0 + sx - 3, 3.6, s * 18.9 - 3), (x0 + sx + 3, 8.4, s * 18.9 + 3), 0.26)
                h, a = np.hypot(c.x - x0 - sx, c.z - s * 18.9), np.arctan2(c.z - s * 18.9, c.x - x0 - sx)
                m["screws"].append(put(skin(c, cut(both(h - 2.4, np.abs(c.y - 5.8) - 1.6, 0.3), np.maximum(h - 1.2 - 0.2 * np.cos(6 * a), 6.0 - c.y), 0.1), 900, 0.3), y=up))
        m["rings"].append(put(skin(b, f, 60000), y=up))
    x0, x1 = 322.0, 386.0
    b = Block((x0 - 2, 19, -21), (front - 15, 44, 21), 0.44)
    h, az = b.y - TOP, np.abs(b.z)
    spine = bevel(az - 10.4, np.maximum(np.maximum(0.8 - h, h - 9.4), np.maximum(x0 + 1 - b.x, b.x - front + 18)), 1.4)
    spine = cut(spine, both(np.maximum(az - 5.0, rear + 13 - b.x), np.maximum(7.6 - h, b.x - front + 26), 0.5), 0.4)
    f = spine
    # the clamp: full height at both ends, cut back in the middle
    side = 17.4 - 3.2 * ramp(23, 19, np.abs(b.x - (x0 + x1) / 2)) * ramp(-7.6, -5.0, h) - 0.7 * np.maximum(h + 0.5, 0)
    clamp = bevel(az - side, np.maximum(np.maximum(-9.2 - h, h - 5.0), np.maximum(x0 - b.x, b.x - x1)), 1.2)
    f = cut(join(f, clamp, 0.8), seat(b), 0.15)
    f = cut(f, np.maximum(np.maximum(np.abs(h + 1.0) - 0.25, az - 30), 13 - b.z), 0.05)
    # small pockets where the spine meets the rings
    for c in (rear - 1, front - 26):
        f = cut(f, both(both(np.abs(b.x - c) - 6.4, np.abs(h - 4.8) - 1.9, 1.6), 9.6 - az, 0.2), 0.3)
    m["rings"].append(skin(b, f, 60000))
    m["screws"] += [bolt(x, TOP - 2.6, 17.6, 4.3, 1) for x in (x0 + 9, x1 - 9)]


# ---- trijicon mro hd on its full co-witness mount ----
# read off trijicon's side photo, which is 2.9 inches long end to end
def mro(m, LOW=LOW, body=True):
    k = 0.1016
    X, Y = lambda p: 339.4 + (p - 1040) * k, lambda p: (339 - p) * k
    up = TOP + LOW
    b = Block((338, -22, -22), (415, 27, 27), 0.42)
    r = np.hypot(b.y, b.z)
    prof = [(1040, 13.8), (1048, 14.1), (1105, 14.1), (1107, 15.3), (1118, 15.6), (1500, 16.0), (1590, 16.4), (1636, 19.0), (1758, 19.2), (1765, 18.7)]
    f = both(r - np.interp(b.x, [X(p) for p, _ in prof], [q for _, q in prof]), np.maximum(X(1040) - b.x, b.x - X(1765)), 0.6) * 0.97
    # the neck under the big dial and the flat topped bump behind it
    x0, x1 = X(1487), X(1270)
    neck = both(np.hypot(b.x - x0, b.z * np.interp(b.y, [8, 18], [0.86, 1.0])) - 13.2, np.maximum(-b.y, b.y - 18.6), 0.5)
    f = join(f, neck, 1.0)
    bump = both(both(np.abs(b.x - x1 - 1) - np.interp(b.y, [12, 22], [12.4, 10.0]), np.abs(b.z) - np.interp(b.y, [8, 22], [12.4, 8.8]), 4), np.maximum(-b.y, b.y - Y(118)), 0.8)
    f = join(f, bump, 1.6)
    # the boss on the right
    yw = Y(395)
    boss = both(np.hypot(b.x - x1, b.y - yw) - np.interp(b.z, [10, 16, 23], [12.4, 9.8, 9.2]), np.maximum(-b.z, b.z - 23.2), 0.7)
    f = join(f, boss, 2.4)
    # the foot it stands on
    foot = both(both(np.maximum(X(1212) - b.x, b.x - X(1570)), np.abs(b.z) - 12.0, 0.8), np.maximum(b.y, Y(537) - b.y), 0.5)
    f = join(f, foot, 1.2)
    # the way through, with threads near the front
    f = cut(f, np.maximum(r - 16.6 + 0.25 * np.cos(b.x * 2 * np.pi / 0.9), X(1690) - b.x), 0.3)
    f = cut(f, np.maximum(r - 11.6, b.x - X(1110)), 0.4)
    # the two adjusters sit in round pockets
    f = cut(f, np.maximum(np.hypot(b.x - x1, b.z) - 7.4, Y(118) - 0.7 - b.y), 0.15)
    f = cut(f, np.maximum(np.hypot(b.x - x1, b.y - yw) - 7.8, 22.2 - b.z), 0.15)
    m["hard"].append(put(skin(b, f, 130000), y=up))

    # an adjuster: a slotted disc with four tiny holes and a ring of lines
    def turn(top):
        b = Block((-9, -9, -1), (9, 9, 2), 0.2)
        q, a = np.hypot(b.x, b.y), np.arctan2(b.y, b.x)
        f = both(q - 7.1, np.abs(b.z) - 0.6, 0.15)
        f = cut(f, np.maximum(np.abs(q - 4.6) - 0.12, 0.3 - b.z), 0.05)
        f = cut(f, np.maximum(np.maximum(np.abs(b.x * 0.42 - b.y * 0.91) - 0.55, q - 4.0), -0.2 - b.z), 0.1)
        for t in np.arange(4) * np.pi / 2 + 0.35:
            f = cut(f, np.maximum(np.hypot(b.x - 5.9 * np.cos(t), b.y - 5.9 * np.sin(t)) - 0.6, -0.3 - b.z), 0.05)
        p = skin(b, f, 5000, 0.2)
        lines = np.maximum(np.maximum(teeth(a, 1, 40) * q - 0.09, np.abs(q - 5.1) - 0.32), np.abs(b.z - 0.62) - 0.08)
        w = skin(b, lines, 2600, 0.1)
        flat = lambda p: {**p, "pos": p["pos"][:, [0, 2, 1]] * [1, 1, -1], "nor": p["nor"][:, [0, 2, 1]] * [1, 1, -1]} if top else p
        spot = dict(x=x1, y=up + Y(118) - 0.3) if top else dict(x=x1, y=up + yw, z=22.6)
        m["button"].append(put(flat(p), **spot))
        m["marks"].append(put(flat(w), **spot))
    turn(True)
    turn(False)

    # the brightness dial: a fluted ring with the settings on it, and a battery cap with a slot
    b = Block((-15.6, 17, -15.6), (15.6, 33, 15.6), 0.3)
    r, a = np.hypot(b.x, b.z), np.arctan2(b.x, b.z)
    f = both(r - 13.6, np.abs(b.y - 19.6) - 0.9, 0.2)
    ring = both(r - 14.2, np.abs(b.y - 24.2) - 3.6, 0.5)
    ring = cut(ring, np.maximum(both(teeth(a, 14.2, 18) - 1.05, np.abs(b.y - 24.2) - 2.8, 0.8), 13.3 - r), 0.4)
    lid = bevel(r - 13.9, np.maximum(28.0 - b.y, b.y - Y(28)), 1.0)
    lid = cut(lid, np.maximum(np.maximum(np.abs(b.z) - 0.8, np.abs(b.x) - 6.4), Y(28) - 1.2 - b.y), 0.1)
    m["button"].append(put(skin(b, np.minimum(np.minimum(f, ring), lid), 44000, 0.3), x=x0, y=up))
    b = Block((-15, 21.6, -15), (15, 26.8, 15), 0.22)
    art = Art((-46, 0), (46, 5.2), 22)
    step = 2 * np.pi * 14.2 / 18
    for i, word in enumerate(("n", "N", "1", "2", "o", "3", "4", "5", "6", "o", "6", "5", "4", "3", "o", "2", "1", "N")):
        at = (i - 9 + 0.0) * step
        art.dot((at, 2.6), 0.55) if word == "o" else art.words(word, (at, 2.6), 2.2, "Arial Bold.ttf")
    m["marks"].append(put(skin(b, wrapped(b, art, art.sheet(0.03), 14.2, 0.12, 21.6, "y"), 9000, 0.2), x=x0, y=up))
    m["ruby"].append(put(pane(X(1695), 16.8, 1, 1.0), y=up))
    m["lens"].append(put(pane(X(1098), 11.9, -1, 0.8), y=up))

    # the mount: a block you can see through, a flat side with two screws and a clamp on the other
    a0, a1 = X(1212), X(1570)
    b = Block((a0 - 1, 20, -20), (a1 + 1, up + Y(537) + 0.6, 18), 0.36)
    h, top = b.y - TOP, LOW + Y(537)
    ends = np.maximum(a0 - b.x, b.x - a1)
    f = bevel(np.abs(b.z) - 14.2, h - top, 3.6)
    f = both(np.maximum(f, -9.0 - h), ends, 0.5)
    if top > 15:
        f = cut(f, both(np.abs(b.z) - 10.2, np.abs(h - 9.4) - 4.6, 2.6), 0.3)
    f = cut(f, both(np.abs(b.z) - 3.4, top - 1.6 - h, 1.0), 0.3)
    f = cut(f, seat(b), 0.15)
    # the low left side is a clamp of its own
    f = np.maximum(f, np.where(h > 1.6, -99, -b.z - 9.4))
    bar = bevel(np.maximum(-b.z - 17.6, b.z + 9.6), np.maximum(h - 1.2, -9.4 - h), 2.6)
    bar = cut(np.maximum(bar, ends), seat(b), 0.15)
    f = np.minimum(f, bar)
    for x in (a0 + 7.6, a1 - 7.6):
        f = cut(f, np.maximum(np.hypot(b.x - x, h + 2.8) - 4.2, 12.2 - b.z), 0.2)
    m["hard"].append(skin(b, f, 40000))
    m["screws"] += [bolt(x, TOP - 2.8, 11.6, 3.7, 1) for x in (a0 + 7.6, a1 - 7.6)]


# ---- eotech g33 three power magnifier, standing up on its own foot ----
# read off eotech's side photo, 4 inches from end to end
def three(m):
    k = 0.1173
    X = lambda p: 323.0 - (p - 22) * k
    # front tube and the flat foot under it
    b = Block((X(400), -21, -18), (X(22) + 1, 18, 18), 0.44)
    r = np.hypot(b.y, b.z)
    f = both(r - 14.7, np.maximum(X(300) - b.x, b.x - X(22)), 0.7)
    f = join(f, both(box(b, (X(375), X(22)), (-19, -4), (-11.6, 11.6), 1.0), -99, 0), 3)
    f = cut(f, np.maximum(r - 12.6, X(80) - b.x), 0.3)
    m["hard"].append(skin(b, f, 26000))
    # the rubber body: a squared off front, then a barrel with six raised pads
    b = Block((X(796), -23, -23), (X(258), 23, 23), 0.42)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    six = np.maximum.reduce([np.abs(b.y * np.cos(t) + b.z * np.sin(t)) for t in (0, np.pi / 3, 2 * np.pi / 3)])
    front = both(both(six - 18.6, r - 20.4, 3), np.maximum(X(500) - b.x + np.maximum(np.abs(b.y) - 9, 0) * 0.5, b.x - X(262)), 2.2)
    barrel = both(r - 18.7, np.maximum(X(790) - b.x, b.x - X(420)), 2.0)
    f = join(front, barrel, 3)
    pad = both(np.abs(b.x - X(646)) - 13.0, teeth(a, 19.5, 6) - 7.2, 2.4)
    rim = np.abs(pad) - 0.9
    f = join(f, both(both(r - 20.2, pad, 1.4), 15 - r, 0.4), 1.2)
    f = cut(f, both(np.maximum(pad + 2.2, 19.7 - r), -99, 0), 0.6)
    # the slot for the tether low on the side
    slot = np.hypot(np.maximum(np.abs(b.x - X(402)) - 4.4, 0), b.y + 15.6) - 2.7
    f = cut(f, np.maximum(slot, 12.4 + 0 * slot - np.abs(b.z)), 0.5)
    f = cut(f, r - 12.4, 0.3)
    m["armor"].append(skin(b, f, 90000))
    for s in (1, -1):
        b = Block((X(400), -20, min(s * 9, s * 16)), (X(330), -11, max(s * 9, s * 16)), 0.3)
        m["button"].append(skin(b, both(np.hypot(b.x - X(372), b.y + 15.6) - 3.2, np.abs(b.z * s - 12.4) - 1.7, 0.4), 2400, 0.3))
    # the ring you focus with
    b = Block((X(890), -19, -19), (X(784), 19, 19), 0.36)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 17.4, np.maximum(X(888) - b.x, b.x - X(796)), 1.0)
    f = cut(f, np.maximum(both(teeth(a, 17.4, 16) - 1.3, X(872) - b.x, 0.6), 16.5 - r), 0.5)
    f = np.minimum(f, both(r - 15.8, np.abs(b.x - X(794)) - 1.6, 0.2))
    f = cut(f, np.maximum(r - 13.6, b.x - X(850)), 0.5)
    m["hard"].append(skin(b, f, 36000))
    m["lens"] += [pane(X(66), 12.8, 1, 1.4), pane(X(856), 13.8, -1, 1.6)]
    # one dial on top and one on the right, lobed with a domed cap
    for top in (True, False):
        x0 = X(366)
        lo, hi = ((x0 - 11, 17, -11), (x0 + 11, 32, 11)) if top else ((x0 - 11, -11, 17), (x0 + 11, 11, 32))
        b = Block(lo, hi, 0.3)
        t, v = (b.y, b.z) if top else (b.z, b.y)
        q, a = np.hypot(b.x - x0, v), np.arctan2(v, b.x - x0)
        f = both(q - 5.6, np.maximum(17.6 - t, t - 21.4), 0.2)
        f = np.minimum(f, both(q - 8.7 + 0.9 * (teeth(a, 1, 10) < 0.11), np.abs(t - 23.4) - 2.8, 0.6))
        dome = both(np.sqrt(q ** 2 + (t - 17.4) ** 2) - 11.6, np.maximum(q - 6.9, 25.6 - t), 0.4)
        dome = cut(dome, np.maximum(np.minimum(np.abs(b.x - x0), np.abs(v)) - 0.7, np.maximum(3.2 - q, 27.4 - t)), 0.3)
        m["button"].append(skin(b, np.minimum(f, dome), 14000, 0.3))


# eotech's own mount: a plate that slides off to the side over a quick release clamp, with its long lever on the left
def sts(m):
    up = TOP + LOW
    k = 0.1173
    X = lambda p: 323.0 - (p - 22) * k
    h0 = LOW - 19
    b = Block((X(385), TOP + h0 - 11.6, -18), (X(18), TOP + h0 + 1.2, 18), 0.38)
    h = b.y - TOP - h0
    ends = np.maximum(X(376) - b.x, b.x - X(22))
    f = bevel(np.maximum(np.abs(b.z) - 13.2, ends + 0.4), np.maximum(h - 0.2, -5.6 - h), 0.5)
    f = np.minimum(f, bevel(np.maximum(np.abs(b.z) - 15.6, ends), np.maximum(h + 5.2, -10.8 - h), 0.8))
    m["hard"].append(skin(b, f, 14000))
    # two posts and the button between them
    b = Block((X(352), TOP + 1, -14), (X(46), TOP + h0 - 10, 14), 0.4)
    f = np.maximum(np.minimum(np.abs(b.x - X(88)) - 4.6, np.abs(b.x - X(306)) - 4.6), np.abs(b.z) - 12.4)
    m["hard"].append(skin(b, np.maximum(f, np.abs(b.y - TOP - (h0 - 9) / 2) - h0 / 2 + 3.4), 4000))
    b = Block((X(270), TOP + 2, -11), (X(120), TOP + h0 - 10, 11), 0.4)
    m["button"].append(skin(b, both(np.maximum(np.abs(b.x - X(195)) - 6.8, np.abs(b.z) - 9.6), np.abs(b.y - TOP - 6.6) - 4, 0.6), 3000))
    # the clamp
    b = Block((X(352), TOP - 11, -17), (X(44), TOP + 6, 18), 0.38)
    h, az = b.y - TOP, np.abs(b.z)
    f = bevel(np.maximum(az - 14.6, np.maximum(X(350) - b.x, b.x - X(48))), np.maximum(h - 4.6, -9.6 - h), 1.0)
    f = cut(f, seat(b), 0.15)
    m["hard"].append(skin(b, f, 22000))
    # the lever lies flat along the side, with ribs at the hinge end
    b = Block((X(502), TOP - 9, -22), (X(44), TOP + 5.4, -13.6), 0.32)
    h = b.y - TOP
    f = bevel(np.maximum(np.maximum(X(498) - b.x, b.x - X(48)), np.maximum(-b.z - np.interp(b.x, [X(498), X(400), X(300)], [20.8, 18.8, 19.4]), b.z + 14.2)), np.maximum(h - 4.4, -7.8 - h), 0.9)
    f = cut(f, both(both(np.abs(b.x - X(205)) - 9.0, np.abs(h + 1.8) - 3.6, 2.6), 17.0 + b.z, 0.2), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - X(78)) % 2.0 - 1.0) - 0.35, X(108) - b.x), 18.8 + b.z), 0.2)
    m["hard"].append(skin(b, f, 16000))
    b = Block((X(280), TOP - 6, -21), (X(142), TOP + 2.4, -15), 0.3)
    m["button"].append(skin(b, both(both(np.abs(b.x - X(212)) - 6.6, np.abs(b.y - TOP + 1.8) - 2.3, 1.6), np.abs(b.z + 17.6) - 1.6, 0.6), 2400))


# ---- magpul mbus pro backup sights, front and rear. they stand up on their own and fold flat under a scope ----
# the hole you look through is 1.42 inches over the rail, and they're 0.38 and 0.43 inches tall folded
def swing(p, x, y, way):
    q = p["pos"] - [x, y, 0]
    turn = lambda v: np.column_stack([-v[:, 1] * way, v[:, 0] * way, v[:, 2]])
    return {**p, "pos": turn(q) + [x, y, 0], "nor": turn(p["nor"])}


def backup(down):
    def make(m):
        k = 0.0572
        X, Y = lambda p: 297.0 + (p - 414) * k, lambda p: TOP + (900 - p) * k
        # rear leaf, drawn from behind: narrow on top and wide at the hinge
        x0, x1, hinge = X(414), X(563), (X(488), TOP + 5.1)
        s = Slab((-14, TOP), (14, TOP + 44), 0.1)
        half = ((0, 41.2), (5.0, 41.2), (7.2, 38.4), (7.2, 30.6), (10.1, 10.8), (9.4, 8.0), (4.8, 8.0), (4.8, 1.6), (0, 1.6))
        whole = [(z, TOP + y) for z, y in half] + [(-z, TOP + y) for z, y in half[-2:0:-1]]
        side = s.draw(whole, 0.7)
        b = Block((x0 - 1, TOP, -12), (x1 + 1, TOP + 43, 12), 0.26)
        h, az = b.y - TOP, np.abs(b.z)
        face = np.broadcast_to(s.s.read(side, b.z[0], b.y[0])[None], np.broadcast_shapes(b.x.shape, b.y.shape, b.z.shape))
        f = bevel(face, np.maximum(x0 - b.x, b.x - x1 + 1.6 * ramp(30, 26, h)), 0.7)
        f = join(f, both(np.hypot(b.x - hinge[0], b.y - hinge[1]) - 3.6, az - 4.8, 0.4), 0.8)
        # hollow behind, with an x of ribs left standing
        rib = np.minimum(np.abs(np.abs(b.z) - np.interp(h, [9.6, 19.5, 29], [5.6, 0.9, 5.2])) - 0.7, np.abs(face) - 1.5)
        well = np.maximum(np.maximum(face + 1.5, np.abs(h - 19.4) - 9.4), 1.0 - rib)
        f = cut(f, np.maximum(well, b.x - x0 - 4.4), 0.4)
        # fine lines around the hole, and the block with the two holes in front
        f = cut(f, np.maximum(np.maximum(np.maximum(np.abs(h % 0.9 - 0.45) - 0.2, np.abs(h - 35.6) - 4.2), az - 5.4), np.maximum(b.x - x0 - 0.4, 3.2 - np.hypot(h - 36.1, b.z))), 0.05)
        f = cut(f, np.maximum(np.maximum(np.abs(h - 32.6) - 6.0, az - 3.4), x0 + 5.0 - b.x), 0.3)
        f = np.minimum(f, both(np.maximum(np.abs(h - 35.4) - 3.4, az - 2.9), np.abs(b.x - x0 - 5.6) - 1.4, 0.4))
        q = np.hypot(h - 36.1, b.z)
        f = cut(f, q - np.interp(b.x, [x0, x0 + 1.4, x0 + 5, x0 + 7], [2.0, 0.9, 0.9, 1.7]), 0.05)
        leaf = [skin(b, f, 44000, 0.3)]
        if down:
            leaf = [swing(p, *hinge, 1) for p in leaf]
        m["sights"] += leaf
        # rear base with its sloped hump, open where the leaf turns
        s = Slab((290, 18), (325, 46), 0.1)
        side = s.draw([(X(u), Y(v)) for u, v in ((450, 1016), (450, 800), (545, 722), (672, 720), (706, 740), (793, 866), (800, 890), (800, 1000), (790, 1016))], [1, 2, 1.2, 1.4, 2, 1.4, 1, 0.8, 0.8])
        b = Block((X(430), TOP - 8, -18), (X(812), TOP + 12, 18), 0.3)
        h, az = b.y - TOP, np.abs(b.z)
        f = bevel(s.at(b, side), az - np.interp(h, [-7, 2, 10.4], [14.0, 14.0, 9.6]), 0.8)
        f = cut(f, np.maximum(np.maximum(az - 5.3, b.x - hinge[0] - 4.4), -h + 0.4), 0.3)
        f = cut(f, np.maximum(np.maximum(az - 10.6, b.x - x1 - 0.5), 8.0 - h), 0.3)
        f = cut(f, seat(b), 0.15)
        m["sights"].append(skin(b, f, 30000, 0.3))
        # hinge pin, windage knob on the right and the rail screw
        m["studs"].append(tube(np.array([(hinge[0], hinge[1], z) for z in (-14.4, -14.2, 14.2, 14.4)]), np.array([0.01, 1.7, 1.7, 0.01]), 28))
        x, y = X(517), Y(864)
        b = Block((x - 7, y - 7, 13), (x + 7, y + 7, 23.4), 0.26)
        q, a = np.hypot(b.x - x, b.y - y), np.arctan2(b.y - y, b.x - x)
        f = both(q - 5.7, np.maximum(13.8 - b.z, b.z - 22.4), 0.9)
        f = cut(f, np.maximum(teeth(a, 5.7, 12) - 0.35, 5.2 - q), 0.2)
        f = cut(f, np.maximum(np.abs(q - 2.4) - 0.2, 22.1 - b.z), 0.05)
        f = cut(f, np.maximum(np.hypot(b.x - x - 0.4, b.y - y + 3.9) - 0.7, 21.2 - b.z), 0.05)
        m["sights"].append(skin(b, f, 14000, 0.3))
        m["screws"] += [bolt(X(690), Y(941), 15.0, 3.5, 1), bolt(X(690), Y(941), -15.0, 3.5, -1)]

        # ---- front: two wings with a post between them, and the wheel that raises it ----
        E = 800.0
        hinge = (E - 7.5, TOP + 6.5)
        x0, x1 = E - 11.9, E - 3.1
        s = Slab((-14, TOP), (14, TOP + 42), 0.1)
        half = ((0, 30.0), (4.4, 30.2), (6.2, 38.0), (7.0, 38.9), (8.2, 38.2), (8.8, 33.0), (8.5, 25.0), (9.7, 13.0), (9.4, 11.0), (5.4, 11.0), (5.4, 3.2), (0, 3.2))
        whole = [(z, TOP + y) for z, y in half] + [(-z, TOP + y) for z, y in half[-2:0:-1]]
        side = s.draw(whole, 0.6)
        b = Block((x0 - 1, TOP + 2, -12), (x1 + 1, TOP + 41, 12), 0.26)
        h, az = b.y - TOP, np.abs(b.z)
        face = np.broadcast_to(s.s.read(side, b.z[0], b.y[0])[None], np.broadcast_shapes(b.x.shape, b.y.shape, b.z.shape))
        f = bevel(face, np.maximum(x0 + 1.8 * ramp(24, 20, h) - b.x, b.x - x1), 0.7)
        f = join(f, both(np.hypot(b.x - hinge[0], b.y - hinge[1]) - 3.3, az - 5.4, 0.4), 0.8)
        # shallow lines down the outside of the wings, the window for the wheel and two pockets
        f = cut(f, np.maximum(np.maximum(np.abs((b.x - x0) % 1.9 - 0.95) - 0.2, 26 - h), 8.2 - az), 0.1)
        f = cut(f, np.maximum(np.maximum(np.abs(h - 23.0) - 4.0, az - 4.5), -99), 0.3)
        f = cut(f, both(np.maximum(np.abs(az - 5.6 + (h - 15) * 0.05) - 1.7, np.abs(h - 15.4) - 3.4), b.x - x0 - 5.0, 0.4), 0.3)
        leaf = [skin(b, f, 40000, 0.3)]
        mid = (x0 + x1) / 2
        b = Block((x0 - 1, TOP + 18, -5), (x1 + 1, TOP + 36, 5), 0.22)
        h = b.y - TOP
        r, a = np.hypot(b.x - mid, b.z), np.arctan2(b.z, b.x - mid)
        wheel = both(r - 4.0 + 0.5 * (teeth(a, 4, 12) < 0.32), np.abs(h - 23.0) - 3.0, 0.4)
        post = np.minimum(both(np.maximum(np.abs(b.z), np.abs(b.x - mid)) - np.interp(h, [29.6, 32.4, 33.4], [1.7, 0.95, 0.9]), np.abs(h - 32.2) - 3.0, 0.1), both(r - 1.6, np.abs(h - 27) - 4, 0.1))
        steel = [skin(b, np.minimum(wheel, post), 12000, 0.3)]
        if down:
            leaf, steel = ([swing(p, *hinge, 1) for p in q] for q in (leaf, steel))
        m["sights"] += leaf
        m["studs"] += steel
        b = Block((E - 26, TOP - 8, -18), (E + 1, TOP + 12, 18), 0.3)
        h, az = b.y - TOP, np.abs(b.z)
        tall = np.interp(b.x, [E - 25, E - 13.6, E - 11.4, E], [4.8, 4.8, 9.6, 9.6])
        f = bevel(np.maximum(E - 25 - b.x, b.x - E), np.maximum(-6.6 - h, h - tall), 0.9)
        f = bevel(f, az - np.interp(h, [-7, 2, 10], [14.0, 14.0, 10.4]), 0.8)
        f = cut(f, np.maximum(np.maximum(az - np.where(b.x < E - 12, 9.9, 5.8), 0.8 - h), -99), 0.3)
        f = cut(f, seat(b), 0.15)
        m["sights"].append(skin(b, f, 26000, 0.3))
        m["studs"].append(tube(np.array([(hinge[0], hinge[1], z) for z in (-12.9, -12.7, 12.7, 12.9)]), np.array([0.01, 1.7, 1.7, 0.01]), 28))
        m["screws"] += [bolt(E - 17.6, TOP - 2.0, 15.4, 5.0, 1), bolt(E - 17.6, TOP - 2.0, -15.0, 3.5, -1)]
    return make


# a magnifier on one of its mounts. hanging from the unity one it's upside down
def pair(body, high):
    def make(m):
        n = Parts()
        body(n)
        for kind, meshes in n.items():
            m[kind] += [put(p, y=EYE if high else TOP + LOW, over=high) for p in meshes]
        (omni if high else sts)(m)
    return make


# the five power one is drawn hanging already, so it gets turned the right way up first
def fifth(m):
    n = Parts()
    five(n)
    for kind, meshes in n.items():
        m[kind] += [put(p, y=EYE, over=True) for p in meshes]


SIGHTS = {"eagle": eagle, "mro": mro, "g33": pair(three, True), "g33-sts": pair(three, False), "g45": pair(fifth, True), "g45-sts": pair(fifth, False), "mbus": backup(False), "mbus-down": backup(True),
          # the same two for rifles with a lower stock: a scope to put in rings, and the red dot on the low mount, 0.985 inches up
          "eagle-scope": lambda m: scope(m, 0, 0), "mro-low": lambda m: mro(m, 25.02)}

if __name__ == "__main__":
    for name in sys.argv[2:] or SIGHTS:
        m = Parts()
        SIGHTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
