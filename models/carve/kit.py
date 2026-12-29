# what goes on the super duty: sight and magnifier on their risers, laser, light, switch, grip, suppressor and sling.
# everything sits where it belongs on the rifle, so x runs to the muzzle, y up from the middle of the barrel and z to the right
import sys

import numpy as np

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, bevel, both, curve, cut, join, ramp, rod, rounded
from stock import screw

TOP = 30.7
EYE = TOP + 57.4
pair = lambda p: glue(p, mirror(p, 2))


# spots read off a side photo, turned into millimetres on the rifle
class Photo:
    def __init__(self, x0, px, y0, py, scale, way=-1):
        self.x = lambda p: x0 + way * (np.asarray(p, float) - px) * scale
        self.y = lambda p: y0 + (py - np.asarray(p, float)) * scale
        self.k = scale

    def __call__(self, *spots):
        return [(float(self.x(a)), float(self.y(b))) for a, b in spots]


# a drawing pushed through sideways, from z0 to z1
class Slab:
    def __init__(self, low, high, step=0.2):
        self.s = Sheet(low, high, step)

    def draw(self, pts, r=1.0):
        return self.s.outline(rounded(pts, r))

    def at(self, b, o):
        return self.s.read(o, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]


# room for the rail under a mount
def seat(b):
    h = b.y - TOP
    return np.maximum(h, np.abs(b.z) - np.interp(h, [-6.4, -5.2, -2.6, 0], [8.0, 10.6, 10.6, 8.6]))


def box(b, x, y, z, k=1.0):
    f = both(np.abs(b.x - (x[0] + x[1]) / 2) - (x[1] - x[0]) / 2, np.abs(b.y - (y[0] + y[1]) / 2) - (y[1] - y[0]) / 2, k)
    return both(f, np.abs(b.z - (z[0] + z[1]) / 2) - (z[1] - z[0]) / 2, k)


# a six point screw head facing sideways
def torx(x, y, z, r, way):
    b = Block((x - r - 1, y - r - 1, z - 2), (x + r + 1, y + r + 1, z + 2), 0.22)
    q, a = np.hypot(b.x - x, b.y - y), np.arctan2(b.y - y, b.x - x)
    return skin(b, cut(both(q - r, np.abs(b.z - z) - 1.2, 0.3), np.maximum(q - r * 0.5 - 0.35 * np.cos(6 * a), 0.2 - (b.z - z) * way), 0.1), 1600, 0.3)


# ---- eotech exps3 on a unity fast riser ----
def exps3(out):
    m = {k: [] for k in ("hard", "button", "lens", "label", "screws", "tab")}
    p = Photo(385, 450, TOP, 674, 0.125)
    s = Slab((330, 14), (438, 108))
    body = s.draw(p((286, 548), (286, 428), (345, 305), (372, 274), (722, 274), (792, 345), (794, 584), (566, 586), (492, 548)), [2, 4, 5, 3, 3, 4, 2, 3, 3])
    hood = s.draw(p((398, 107), (712, 107), (711, 150), (698, 222), (740, 300), (352, 300), (386, 215)), [1.6, 1.6, 4, 9, 3, 3, 9])
    b = Block((333, 38, -28), (411, 104, 28), 0.46)
    az = np.abs(b.z)
    # the hood is a rounded arch when you look through it
    arch = lambda w, top, r: both(az - w, b.y - top, r)
    f = both(s.at(b, body), az - 22.6 - 1.2 * ramp(62, 56, b.y), 2.2)
    f = join(f, both(both(s.at(b, hood), arch(22.4, float(p.y(107)), 9), 0.8), -99, 0), 2.0)
    # the window goes all the way through
    f = cut(f, both(arch(18.2, float(p.y(127)), 6), float(p.y(268)) - b.y, 3), 0.8)
    f = cut(f, np.maximum(np.abs(s.at(b, body) + 3) - 0.35, 22.9 - az) + 99 * (b.y > float(p.y(300))), 0.2)
    m["hard"].append(skin(b, f, 90000))
    for x in (float(p.x(420)), float(p.x(690))):
        b = Block((x - 5, float(p.y(272)), -20), (x + 5, float(p.y(122)), 20), 0.5)
        lean = b.x - x + 0.10 * (b.y - EYE)
        m["lens"].append(skin(b, both(np.abs(lean) - 0.8, both(np.abs(b.z) - 18.3, b.y - float(p.y(126.5)), 6), 0.1), 4000))
    # battery tube across the front, with its slotted cap and the cord that holds it
    x, y = float(p.x(178)), float(p.y(440))
    b = Block((x - 15, y - 15, -26), (x + 24, y + 15, 27), 0.45)
    q = np.hypot(b.x - x, b.y - y)
    f = both(q - 12.3, np.maximum(-23 - b.z, b.z - 17.6), 2.0)
    f = join(f, both(box(b, (x - 24 + 8, x), (y - 12, y + 12), (-22, 16), 3), -99, 0) + 0, 2)
    f = join(f, box(b, (x - 14, x + 2), (y - 12, y + 9), (-21, 16), 2), 3)
    m["hard"].append(skin(b, f, 20000))
    b = Block((x - 15, y - 15, 16), (x + 15, y + 15, 27), 0.32)
    q, a = np.hypot(b.x - x, b.y - y), np.arctan2(b.y - y, b.x - x)
    f = both(q - 12.7 + 0.5 * (np.abs((a / (2 * np.pi) * 34) % 1 - 0.5) < 0.2), np.maximum(18.2 - b.z, b.z - 24.4), 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - x) * 0.4 + (b.y - y) * 0.92) - 0.9, 22.8 - b.z), q - 11), 0.2)
    m["hard"].append(skin(b, f, 14000))
    loop = curve([(x + 3, y + 11.6, 20), (x + 1, y + 17, 21), (x - 8, y + 20, 21), (x - 16, y + 17, 20.5), (x - 19, y + 9, 22)], 50, closed=False)
    m["button"].append(tube(loop, 0.55, 8))
    # buttons on the left: two arrows and night vision
    for a0, a1, b0, b1 in ((590, 668, 465, 528), (682, 760, 465, 528)):
        (x1, y1), (x0, y0) = p((a0, b0), (a1, b1))
        b = Block((x0 - 4, y0 - 4, -27), (x1 + 4, y1 + 4, -20), 0.3)
        f = box(b, (x0, x1), (y0, y1), (-25.6, -21), 0.9)
        u, v = b.x - (x0 + x1) / 2, (b.y - (y0 + y1) / 2) * (1 if a0 > 600 else -1)
        arrow = np.minimum(np.maximum(np.abs(u) - 1.0, np.abs(v + 1) - 1.6), np.maximum(np.abs(u) + (v - 2.6) * 0.9, 0.2 - v))
        m["button"].append(skin(b, cut(f, np.maximum(arrow, b.z + 25.3), 0.1), 3000, 0.3))
        b = Block((x0 - 5, y0 - 5, -26), (x1 + 5, y1 + 5, -20), 0.35)
        rim = np.abs(box(b, (x0 - 1.6, x1 + 1.6), (y0 - 1.6, y1 + 1.6), (-40, 40), 1.6)) - 1.0
        m["hard"].append(skin(b, both(rim, np.abs(b.z + 22.6) - 1.9, 0.6), 4000, 0.3))
    x, y = float(p.x(710)), float(p.y(380))
    b = Block((x - 7, y - 7, -27), (x + 7, y + 7, -20), 0.3)
    q = np.hypot(b.x - x, b.y - y)
    m["button"].append(skin(b, np.minimum(both(q - 3.7, np.abs(b.z + 23) - 2.4, 0.8), both(np.abs(q - 5.2) - 0.8, np.abs(b.z + 22.4) - 1.7, 0.5)), 4000, 0.3))
    m["screws"] += [torx(float(p.x(a)), float(p.y(520)), -23.6, 2.9, -1) for a in (337, 520)]
    # the plain yellow warning plate
    (x1, y1), (x0, y0) = p((468, 338), (636, 410))
    b = Block((x0 - 1, y0 - 1, -24.4), (x1 + 1, y1 + 1, -21), 0.25)
    m["label"].append(skin(b, box(b, (x0, x1), (y0, y1), (-22.95, -21.5), 0.1), 1500, 0.2))
    # quick release base and its lever
    base = s.draw(p((266, 552), (478, 548), (560, 590), (775, 590), (775, 640), (266, 640)), [1, 2, 2, 1, 1, 1])
    b = Block((343, 33, -29), (411, 50, 22), 0.42)
    f = both(s.at(b, base), np.abs(b.z) - 15.6, 0.8)
    (x1, y1), (x0, y0) = p((288, 574), (366, 650))
    f = join(f, box(b, (x0, x1), (y0, y1), (-26.4, -15), 1.2), 0.6)
    (x1, y1), (x0, y0) = p((384, 570), (466, 610))
    f = join(f, box(b, (x0, x1), (y0, y1), (-19, -14), 1.6), 0.4)
    m["hard"].append(skin(b, f, 26000))
    # the riser: a rail held up by a wedge, with a clamp on each side
    wedge = s.draw(p((145, 587), (806, 594), (826, 640), (826, 676), (430, 690), (258, 664), (145, 642)), [0.6, 1, 3, 1, 4, 8, 2])
    b = Block((334, 18, -19), (424, 44, 19), 0.42)
    az = np.abs(b.z)
    top = float(p.y(587))
    f = both(s.at(b, wedge), az - np.interp(b.y - top, [-11, -7, -5.2, -2.6, 0], [9.6, 8.2, 10.6, 10.6, 8.6]), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - 409) % 10.01 - 5) - 2.6, top - 2.8 - b.y), 404 - b.x), 0.2)
    plate = s.draw(p((422, 690), (440, 664), (806, 664), (826, 690), (826, 735), (808, 752), (440, 752), (422, 735)), 1.4)
    waist = 15.4 - 1.8 * ramp(24, 17, np.abs(b.x - float(p.x(624)))) * ramp(18, 26, b.y)
    f = join(f, both(both(s.at(b, plate), az - waist, 1.0), 9 - az, 0.4), 0.6)
    f = cut(f, seat(b), 0.2)
    m["hard"].append(skin(b, f, 44000))
    for a in (466, 776):
        x, y = float(p.x(a)), float(p.y(706))
        m["screws"] += [torx(x, y, w * 15.2, 2.2, w) for w in (1, -1)]
    write(f"{out}/exps3.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- eotech g45 five power magnifier on a unity fast omni mount ----
def g45(out):
    m = {k: [] for k in ("hard", "armor", "button", "lens", "screws")}
    p = Photo(316, 1010, EYE, 270, 0.125)
    # the legs get squeezed a little so the glass sits at the same height as the sight
    leg = lambda *spots: [(float(p.x(a)), float(np.interp(c, [390, 674, 770], [EYE - 15, TOP, TOP - 11]))) for a, c in spots]
    s = Slab((290, 12), (340, 90))
    # front tube and the flat plate over it
    b = Block((292, EYE - 21, -21), (326, EYE + 30, 21), 0.5)
    r = np.hypot(b.y - EYE, b.z)
    x0, x1 = float(p.x(1190)), float(p.x(955))
    f = both(r - 17.0, np.maximum(x0 - 3 - b.x, b.x - x1), 0.8)
    f = join(f, box(b, (x0 - 3, x1), (EYE + 6, float(p.y(118))), (-15, 15), 1.5), 2)
    f = cut(f, np.maximum(r - 14.6, x1 - 5 - b.x), 0.4)
    m["hard"].append(skin(b, f, 24000))
    # the flat plate it hangs from, with long pockets milled into the top
    M = Photo(316, 360, EYE, 509, 0.0793)
    b = Block((272, EYE + 16, -18), (328, EYE + 31, 24), 0.42)
    f = bevel(np.maximum(float(M.x(875)) - b.x, b.x - float(M.x(270))), np.maximum(-15.6 - b.z, b.z - 21.6), 1.0)
    f = bevel(f, np.maximum(float(M.y(242)) - b.y, b.y - float(M.y(140))), 0.9)
    f = np.minimum(f, bevel(np.maximum(np.maximum(float(M.x(822)) - b.x, b.x - float(M.x(280))), np.abs(b.z) - 13), np.maximum(EYE + 14 - b.y, b.y - float(M.y(240))), 0.4))
    for k in range(5):
        pill = np.hypot(b.x - (282.5 + 8.7 * k), np.maximum(np.abs(b.z) - 6.4, 0)) - 2.5
        f = cut(f, np.maximum(pill, float(M.y(140)) - 2.2 - b.y), 0.15)
    f = cut(f, np.hypot(b.y - EYE, b.z) - 16.4)
    m["hard"].append(skin(b, f, 16000))
    # the rubber covered body with long raised pads around it
    b = Block((232, EYE - 23, -23), (298, EYE + 23, 23), 0.44)
    q, a = np.hypot(b.y - EYE, b.z), np.arctan2(b.z, b.y - EYE)
    sq = ((np.abs(b.y - EYE)) ** 3.2 + np.abs(b.z) ** 3.2) ** (1 / 3.2)
    X = lambda v: float(p.x(v))
    body = np.interp(b.x, [X(1644), X(1630), X(1420), X(1395), X(1200), X(1180)], [17.6, 19.4, 19.6, 18.4, 18.2, 16.6])
    f = both(np.where(b.x > X(1405), sq, q) - body, np.maximum(X(1646) - b.x, b.x - X(1180)), 1.6)
    long = np.abs(b.x - X(1515)) - 12
    wide = np.abs((a / (2 * np.pi) * 6 + 0.25) % 1 - 0.5) * 2 * np.pi / 6 * 19.6 - 7.4
    pad = both(long, wide, 2.2)
    f = np.minimum(f, both(both(q - 20.6, pad, 1.2), 15 - q, 0.5))
    f = cut(f, np.maximum(q - 14.8, X(1600) - b.x) - 99 * (b.x < 0), 0.4)
    m["armor"].append(skin(b, f, 70000))
    b = Block((222, EYE - 19, -19), (240, EYE + 19, 19), 0.4)
    q, a = np.hypot(b.y - EYE, b.z), np.arctan2(b.z, b.y - EYE)
    f = both(q - 16.6, np.maximum(X(1742) - b.x, b.x - X(1658)), 1.0)
    f = cut(f, np.maximum(np.maximum(np.abs((a / (2 * np.pi) * 18) % 1 - 0.5) * 5.8 - 1.0, 15.6 - q), X(1735) - b.x), 0.5)
    f = np.minimum(f, both(q - 15.4, np.maximum(X(1700) - b.x, b.x - X(1640)), 0.3))
    f = cut(f, np.maximum(q - 13.2, b.x - X(1690)), 0.6)
    m["hard"].append(skin(b, f, 34000))
    for x, r0, dome in ((x1 - 4.4, 14.7, 1), (X(1700), 13.3, -1)):
        b = Block((x - 4, EYE - 16, -16), (x + 4, EYE + 16, 16), 0.45)
        q = np.hypot(b.y - EYE, b.z)
        m["lens"].append(skin(b, both(np.abs(b.x - x - dome * (1.6 - q * q / 130)) - 0.9, q - r0, 0.2), 4000))
    # dials on the left and underneath
    for way in ("side", "under"):
        x = X(1277)
        lo, hi = ((x - 11, EYE - 13, -31), (x + 11, EYE + 9, -15)) if way == "side" else ((x - 11, EYE - 31, -11), (x + 11, EYE - 15, 11))
        b = Block(lo, hi, 0.34)
        t, v = (-b.z, b.y - EYE + 1.9) if way == "side" else (EYE - b.y, b.z)
        q, a = np.hypot(b.x - x, v), np.arctan2(v, b.x - x)
        f = both(q - 8.8 + 0.8 * (np.abs((a / (2 * np.pi) * 10) % 1 - 0.5) < 0.17), np.maximum(16 - t, t - 27), 1.2)
        f = cut(f, both(q - 6.4, 25.6 - t, 0.4), 0.3)
        f = np.minimum(f, both(np.minimum(np.abs(b.x - x + v), np.abs(b.x - x - v)) * 0.707 - 1.1, np.maximum(q - 6.6, np.abs(t - 25) - 1.6), 0.3))
        m["button"].append(skin(b, f, 9000, 0.3))
    # ---- the mount, read off a side photo: a wide clamp, two legs that end in hinge ears, and an arm that swings over the far side ----
    s2 = Slab((290, 12), (342, 92), 0.1)
    d = lambda pts, r=0.8: s2.draw(M(*pts), r)
    frame = d(((118, 1236), (118, 1200), (160, 1120), (160, 900), (116, 812), (116, 634), (146, 602), (205, 602), (217, 632), (217, 880), (500, 880), (500, 715), (590, 715), (590, 802), (554, 872), (554, 1120), (602, 1200), (602, 1236)), [0.4, 1, 5, 5, 1, 0.8, 0.8, 0.8, 0.8, 0.6, 0.6, 0.8, 0.8, 1, 5, 5, 1, 0.4])
    window = d(((243, 865), (468, 865), (468, 1157), (243, 1157)), [3.6, 3.6, 2.8, 2.8])
    b = Block((294, 26, -15), (338, 82, 17), 0.42)
    # the legs lean in a little toward the top
    wide = np.interp(b.y, [30, 40, 60, 84], [13.4, 11.2, 10.4, 10.4])
    f = bevel(s2.at(b, frame), np.abs(b.z - 1) - wide, 0.8)
    f = cut(f, s2.at(b, window))
    # the window's rim is cut back at a slant
    f = np.maximum(f, -(s2.at(b, window) - 1.3 + np.maximum(wide - np.abs(b.z - 1), 0) * 1.0))
    f = cut(f, np.hypot(b.y - EYE, b.z) - 17.6)
    f = cut(f, seat(b), 0.1)
    m["hard"].append(skin(b, f, 30000))
    # the link inside the window
    for a0, a1, w in ((315, 392, 5.4), (268, 300, 7.4), (412, 444, 7.4)):
        b = Block((float(M.x(a1)) - 1, 34, -w - 1), (float(M.x(a0)) + 1, 64, w + 1), 0.4)
        f = bevel(np.maximum(float(M.x(a1)) - b.x, b.x - float(M.x(a0))), np.abs(b.z) - w, 0.5)
        m["button"].append(skin(b, np.maximum(f, np.maximum(35.4 - b.y, b.y - float(M.y(880)))), 2000))
    # the arm: a barrel between the ears, out to the right and up to the plate
    b = Block((299, float(M.y(872)), -10), (330, float(M.y(236)), 23), 0.42)
    y0, x0, x1 = float(M.y(778)), float(M.x(497)), float(M.x(220))
    f = np.maximum(np.hypot(b.y - y0, b.z - 1) - 7.2, np.maximum(x0 - b.x, b.x - x1))
    f = np.minimum(f, bevel(np.maximum(np.maximum(y0 - 6.4 - b.y, b.y - y0 - 7), np.maximum(1 - b.z, b.z - 21.6)), np.maximum(x0 - b.x, b.x - x1), 0.6))
    arm = d(((220, 860), (206, 600), (206, 465), (244, 350), (271, 236), (480, 236), (497, 420), (497, 860)), [1, 1, 6, 6, 0.4, 0.4, 6, 1])
    f = np.minimum(f, bevel(s2.at(b, arm), np.maximum(17.4 - b.z, b.z - 21.6), 0.8))
    f = cut(f, np.hypot(b.y - EYE, b.z) - 17.3)
    m["hard"].append(skin(b, f, 24000))
    # the hinge pin, seen from the front and the back
    for x, w in ((float(M.x(116)), 1), (float(M.x(590)), -1)):
        b = Block((x - 3, y0 - 5, -4), (x + 3, y0 + 5, 6), 0.25)
        r = np.hypot(b.y - y0, b.z - 1)
        f = bevel(r - 3.6, (b.x - x) * w - 0.7, 0.3)
        m["screws"].append(skin(b, cut(np.maximum(f, -2 - (b.x - x) * w), np.maximum(r - 1.7, 0.0 - (b.x - x) * w)), 2400))
    # the clamp on each side of the rail: cut corners, a scoop in the middle and a big nut
    plate = d(((115, 1250), (140, 1224), (582, 1224), (607, 1250), (607, 1332), (574, 1371), (150, 1371), (115, 1332)), 0.3)
    b = Block((294, 17, 5), (338, 34, 20), 0.36)
    scoop = 1.9 * ramp(9.6, 7.0, np.abs(b.x - 316))
    f = bevel(s2.at(b, plate), np.maximum(b.z - 17.4 + scoop, 7 - b.z), 1.3)
    m["hard"].append(pair(skin(b, cut(f, seat(b), 0.1), 12000)))
    x, y = 316.0, float(M.y(1302))
    b = Block((x - 7, y - 7, 13), (x + 7, y + 7, 21), 0.3)
    six = np.maximum.reduce([np.abs((b.x - x) * np.cos(k) + (b.y - y) * np.sin(k)) for k in (np.pi / 6, np.pi / 2, 5 * np.pi / 6)])
    r = np.hypot(b.x - x, b.y - y)
    f = bevel(six - 5.0, np.maximum(b.z - 18.6, 14 - b.z), 0.6)
    f = np.maximum(f, (r + b.z - 23.4) * 0.7071)
    f = cut(f, np.maximum(np.maximum(r - 2.7, 2.2 - r), 17.6 - b.z))
    f = cut(f, np.maximum(np.maximum.reduce([np.abs((b.x - x) * np.cos(k) + (b.y - y) * np.sin(k)) for k in (0, np.pi / 3, 2 * np.pi / 3)]) - 1.3, 16.4 - b.z))
    m["screws"].append(pair(skin(b, f, 6000)))
    write(f"{out}/g45.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- unity axon, the switch for the light and the laser ----
def axon(out):
    m = {k: [] for k in ("poly", "button", "screws", "cable")}
    p = Photo(655, 340, TOP, 446, 0.144, 1)
    s = Slab((610, 15), (700, 66), 0.16)
    side = s.draw(p((95, 380), (122, 357), (288, 346), (352, 326), (440, 243), (462, 247), (584, 366), (590, 436), (530, 449), (95, 449)), [1, 1.6, 4, 8, 1, 1.4, 2, 1, 0.5, 1])
    b = Block((617, 28, -18), (694, 63, 18), 0.32)
    az = np.abs(b.z)
    # wide at the bottom, closing in toward the tip, with cut corners
    wide = np.interp(b.y, [30, 40, 46, 60], [15.6, 15.2, 13.4, 7.2])
    f = both(s.at(b, side), az - wide, 1.2)
    # the slanted face: how far along it, and how far off it
    c = np.array([float(p.x(398)), float(p.y(286))])
    t = np.array([88, 83.0]) / np.hypot(88, 83)
    along = (b.x - c[0]) * t[0] + (b.y - c[1]) * t[1]
    off = -(b.x - c[0]) * t[1] + (b.y - c[1]) * t[0]
    octo = lambda r: np.maximum(np.maximum(np.abs(along), az), (np.abs(along) + az) * 0.76) - r
    f = cut(f, both(octo(8.2), -3.2 - off, 0.8), 0.7)
    # the flat one in front of it
    x0, y0 = float(p.x(206)), float(p.y(352))
    flat = lambda w, h, k: both(np.abs(b.x - x0) - w, az - h, k)
    f = cut(f, np.maximum(flat(13.2, 9.8, 3), y0 - 2.4 - b.y), 0.7)
    # teeth up the front slope
    slope = (b.x - float(p.x(523))) * 0.716 - (b.y - float(p.y(306))) * -0.698
    down = (b.x - float(p.x(523))) * 0.698 - (b.y - float(p.y(306))) * 0.716
    f = cut(f, np.maximum(np.abs((down / 3.1) % 1 - 0.5) * 3.1 - 0.55, -1.0 - slope) + 99 * (np.abs(down) > 11), 0.4)
    f = cut(f, seat(b), 0.2)
    m["poly"].append(skin(b, f, 60000, 0.35))
    dish = off + 1.4 + 1.6 * (1 - np.clip(np.hypot(along, b.z) / 7.4, 0, 1) ** 2)
    press = both(both(dish, octo(7.2), 0.5), -5 - off, 0.3)
    press = np.minimum(press, both(flat(11.6, 8.2, 2.4), np.abs(b.y - y0 + 2.6) - 1.9 + 0.4 * ramp(9.4, 8.6, np.abs(b.x - x0)) * ramp(6.2, 5.4, az), 0.5))
    m["button"].append(skin(b, press, 16000, 0.35))
    # clamps
    clamp = s.draw(p((138, 432), (172, 402), (488, 402), (530, 432), (530, 478), (512, 495), (156, 495), (138, 474)), 1.0)
    b = Block((622, 20, 8), (686, 40, 21), 0.3)
    bump = 16.4 + 1.8 * ramp(14, 11, np.abs(b.x - float(p.x(334)))) * ramp(27, 31, b.y)
    f = both(both(s.at(b, clamp), b.z - bump, 1.0), 9.4 - b.z, 0.4)
    f = cut(f, seat(b), 0.2)
    for a in (294, 373):
        f = cut(f, np.maximum(box(b, (float(p.x(a)) - 2.9, float(p.x(a)) + 2.9), (float(p.y(480)), float(p.y(469))), (0, 40), 0.2), -99), 0.2)
    m["poly"].append(pair(skin(b, f, 16000, 0.35)))
    m["screws"] += [torx(float(p.x(a)), float(p.y(463)), w * 16.4, 2.5, w) for a in (215, 453) for w in (1, -1)]
    # two leads: one to the laser, one to the light
    x, y = float(p.x(588)), float(p.y(393))
    m["cable"].append(tube(np.array([(x - 2, y, -3), (x + 5, y, -3)]), 2.6, 20))
    m["cable"].append(tube(np.array([(x - 2, y, 3), (x + 5, y, 3)]), 2.6, 20))
    m["cable"].append(tube(curve([(x + 4, y, -3), (x + 12, y - 1, -6), (x + 18, y - 1, -12), (x + 23, TOP + 14, -13.5)], 60, closed=False), 1.5, 12))
    m["cable"].append(tube(curve([(x + 4, y, 3), (x + 11, y, 6), (x + 10, y - 1, 15), (x - 6, y - 3, 22), (x - 28, y - 5, 28), (x - 46, y - 6, 35), (x - 46, 34, 41), (x - 36, 34, 42)], 120, closed=False), 1.5, 12))
    write(f"{out}/axon.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- l3harris ngal at the end of the rail: 3.6 x 2.0 x 1.25 in ----
def ngal(out):
    m = {k: [] for k in ("poly", "hard", "button", "lens", "label", "screws")}
    lo, hi = TOP + 4.4, TOP + 31.4
    back, front = 727.0, 803.0
    b = Block((back - 4, TOP - 1, -28), (front + 3, hi + 3, 28), 0.42)
    az = np.abs(b.z)
    edge = both(np.maximum(lo - b.y, b.y - hi), az - 24.6, 5.5)
    f = both(edge, np.maximum(back - b.x, b.x - front + 5), 1.8)
    # two noses at the front, the left one holds two lenses
    nose = np.minimum(both(np.abs(b.z + 14.4) - 8.4, np.abs(b.y - lo - 13) - 12.2, 5), both(np.abs(b.z - 14.6) - 8.0, np.abs(b.y - lo - 11.4) - 11.4, 6))
    f = join(f, both(nose, np.maximum(front - 16 - b.x, b.x - front), 1.2), 0.8)
    for z, y, r in ((-14.4, lo + 19, 4.2), (-14.4, lo + 8, 4.2), (14.6, lo + 13, 4.8)):
        f = cut(f, np.maximum(np.hypot(b.z - z, b.y - y) - r, front - 5 - b.x), 0.5)
    # a waist on each side and a shallow panel on top
    f = cut(f, both(np.abs(b.x - 762) - 17, 24.0 - az, 1.0) + 9 * (np.abs(b.y - lo - 13) > 7), 1.2)
    f = cut(f, np.maximum(both(np.abs(b.x - 776) - 8.4, np.abs(b.z) - 11.0, 3), hi - 0.7 - b.y), 0.5)
    for x, z in ((742, 9), (757, 11), (757, -12)):
        f = join(f, both(np.hypot(b.x - x, b.z - z) - 5.0, b.y - hi - 0.9, 0.6), 0.6)
    m["poly"].append(skin(b, f, 90000))
    # base with its thumb nut
    b = Block((745, TOP - 9.6, -25), (789, lo + 2, 25), 0.42)
    az = np.abs(b.z)
    f = both(both(np.abs(b.x - 767) - 19, np.maximum(b.y - lo - 1, TOP - 8.4 - b.y), 1.4), az - np.interp(b.y, [TOP - 8, TOP, lo], [14.4, 14.8, 17]), 1.0)
    f = cut(f, seat(b), 0.2)
    m["hard"].append(skin(b, f, 14000))
    b = Block((757, TOP - 14, -27), (777, TOP + 7, -13), 0.36)
    q, a = np.hypot(b.x - 767, b.y - TOP + 3.4), np.arctan2(b.y - TOP + 3.4, b.x - 767)
    m["hard"].append(skin(b, both(q - 8.2 + 0.7 * (np.abs((a / (2 * np.pi) * 12) % 1 - 0.5) < 0.2), np.abs(b.z + 19.6) - 4.4, 0.8), 7000))
    # buttons, dials and ports on top
    def knob(x, z, r, y1, name="button", hole=0.0):
        b = Block((x - r - 1, hi - 2, z - r - 1), (x + r + 1, y1 + 1, z + r + 1), 0.26)
        q = np.hypot(b.x - x, b.z - z)
        f = both(q - r, np.maximum(hi - 1.6 - b.y, b.y - y1), 0.6)
        if hole:
            f = cut(f, np.maximum(q - hole, y1 - 1.1 - b.y), 0.2)
        m[name].append(skin(b, f, 3000, 0.3))
    knob(776, 0, 6.2, hi + 0.7)
    for x, z in ((742, 9), (757, 11), (757, -12)):
        knob(x, z, 3.4, hi + 1.5, "screws", 1.5)
    b = Block((733, hi - 1, -16), (751, hi + 6, 2), 0.3)
    q = np.hypot(b.x - 742, b.z + 7)
    bar = both(np.abs((b.x - 742) * 0.8 + (b.z + 7) * 0.6) - 2.0, q - 7.2, 0.8)
    m["button"].append(skin(b, np.minimum(both(q - 6.6, np.maximum(hi - 0.6 - b.y, b.y - hi - 1.4), 0.4), both(bar, np.maximum(hi - b.y, b.y - hi - 4.4), 0.8)), 5000, 0.3))
    # battery cap and the round selector at the back
    for z, y, r, x0, teeth in ((13.4, lo + 13, 10.4, 714.6, 22), (-13.6, lo + 13, 6.8, 716, 10)):
        b = Block((x0 - 1, y - r - 1, z - r - 1), (back + 3, y + r + 1, z + r + 1), 0.34)
        q, a = np.hypot(b.y - y, b.z - z), np.arctan2(b.y - y, b.z - z)
        f = both(q - r + 0.6 * (np.abs((a / (2 * np.pi) * teeth) % 1 - 0.5) < 0.22) * (b.x < back - 4), np.maximum(x0 - b.x, b.x - back - 2), 0.8)
        m["hard"].append(skin(b, f, 9000))
    for z, y, r in ((-14.4, lo + 19, 4.3), (-14.4, lo + 8, 4.3), (14.6, lo + 13, 4.9)):
        b = Block((front - 6, y - 6, z - 6), (front - 2, y + 6, z + 6), 0.3)
        q = np.hypot(b.y - y, b.z - z)
        m["lens"].append(skin(b, both(q - r, np.abs(b.x - front + 4.2 + q * q * 0.03) - 0.5, 0.1), 1200, 0.3))
    # plain plates where the printed labels go
    for lo_, hi_ in (((785, hi - 0.4, 8), (794, hi + 0.12, 20)),):
        b = Block(np.array(lo_) - 1, np.array(hi_) + 1, 0.24)
        m["label"].append(skin(b, box(b, (lo_[0], hi_[0]), (lo_[1], hi_[1]), (lo_[2], hi_[2]), 0.1), 900, 0.2))
    write(f"{out}/ngal.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- surefire m640df scout light, on an offset mount 45 degrees off the top ----
def scout(out):
    m = {k: [] for k in ("hard", "button", "lens", "bright", "screws")}
    Y, Z = 33.4, 42.6
    x0, x1 = 652.0, 793.0
    xs = [(x0, 9.4), (x0 + 1, 11.4), (x0 + 15, 11.6), (x0 + 16, 12.4), (x0 + 27, 12.7), (x0 + 96, 12.7), (x0 + 99, 12.2), (x0 + 106, 12.4), (x0 + 111, 14.2), (x1 - 1, 14.3), (x1, 13.6)]
    b = Block((x0 - 2, Y - 16, Z - 16), (x1 + 2, Y + 16, Z + 16), 0.44)
    q, a = np.hypot(b.y - Y, b.z - Z), np.arctan2(b.z - Z, b.y - Y)
    f = both(q - np.interp(b.x, *np.array(xs).T), np.maximum(x0 - b.x, b.x - x1), 0.5)
    # knurling on the body and the tail, rings where the pieces screw together
    turn = a * 12.7 / 1.5
    cross = np.minimum(np.abs((b.x / 1.5 + turn) % 1 - 0.5), np.abs((b.x / 1.5 - turn) % 1 - 0.5))
    rough = ((b.x > x0 + 32) & (b.x < x0 + 90)) | ((b.x > x0 + 2.5) & (b.x < x0 + 13.5))
    f = f + 0.42 * (cross < 0.2) * rough * (q > 10)
    for x in (x0 + 28.5, x0 + 94, x0 + 104, x0 + 116, x0 + 120):
        f = cut(f, np.maximum(np.abs(b.x - x) - 0.45, np.interp(x, *np.array(xs).T) - 0.8 - q), 0.2)
    # flats and small scallops around the head
    f = cut(f, np.maximum(np.maximum(np.abs((a / (2 * np.pi) * 8) % 1 - 0.5) * 11 - 2.6, 13.4 - q), np.abs(b.x - x1 + 14) - 6), 0.6)
    f = cut(f, np.maximum(q - 11.8, x1 - 13 - b.x), 0.4)
    m["hard"].append(skin(b, f, 120000, 0.35))
    b = Block((x1 - 15, Y - 13, Z - 13), (x1, Y + 13, Z + 13), 0.36)
    q = np.hypot(b.y - Y, b.z - Z)
    cone = x1 - 12.6 + 9.6 * np.clip(q / 11.8, 0, 1) ** 2
    m["bright"].append(skin(b, both(both(b.x - cone, cone - 0.8 - b.x, 0.1), q - 11.8, 0.1), 6000, 0.3))
    m["lens"].append(skin(b, both(np.abs(b.x - x1 + 2.4) - 0.7, q - 11.9, 0.1), 2400, 0.3))
    # the plug the lead goes into
    m["button"].append(tube(np.array([(x0 - 9, Y, Z), (x0 - 8, Y, Z), (x0 + 1, Y, Z)]), np.array([3.0, 4.6, 5.2]), 28))
    # a plate on the slanted face of the rail, an arm out from it, and a cradle around the light
    b = Block((692, 4, 8), (750, 50, 58), 0.42)
    n = (b.y - 15.0) * 0.69 + (b.z - 14.8) * 0.72
    e = (b.y - 15.0) * 0.72 - (b.z - 14.8) * 0.69
    plate = both(both(np.abs(b.x - 720.6) - 26, np.abs(e) - 5.4, 2.4), np.abs(n - 3.2) - 3.0, 0.8)
    arm = rod(b.x * 0, b.y, b.z, (0, 18.5, 18.2), (0, Y - 3, Z - 7), 5.0, 6.0, flat=False)
    f = join(plate, both(arm, np.abs(b.x - 720.6) - 13, 1.4), 2.5)
    q = np.hypot(b.y - Y, b.z - Z)
    f = join(f, both(q - 15.4, np.abs(b.x - 720.6) - 9.5, 1.2), 2)
    f = cut(f, q - 12.75, 0.2)
    f = cut(f, both(np.abs(b.x - 720.6) - 5, np.abs(e) - 2.4, 1.6) + 9 * (n > 11), 0.8)
    m["hard"].append(skin(b, f, 36000))
    for x in (700.6, 740.6):
        b = Block((x - 5, 12, 11), (x + 5, 27, 27), 0.28)
        n = (b.y - 15.0) * 0.69 + (b.z - 14.8) * 0.72
        q = np.hypot(b.x - x, (b.y - 15.0) * 0.72 - (b.z - 14.8) * 0.69)
        a = np.arctan2((b.y - 15.0) * 0.72 - (b.z - 14.8) * 0.69, b.x - x)
        m["screws"].append(skin(b, cut(both(q - 3.5, np.maximum(4 - n, n - 7.2), 0.3), np.maximum(q - 1.7 - 0.2 * np.cos(6 * a), 6 - n), 0.1), 1800, 0.3))
    write(f"{out}/scout.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- die free co tiger claw under the rail ----
def claw(out):
    m = {"poly": [], "screws": []}
    # the scooped side faces the muzzle and the ribbed one the shooter. drawn the way the photo shows it, then flipped
    p = Photo(640, 330, -20.6, 238, 0.235, way=1)
    s = Slab((600, -72), (680, -8), 0.16)
    shape = s.draw(p((222, 240), (411, 240), (413, 262), (398, 292), (397, 330), (414, 358), (436, 368), (443, 420), (434, 434), (322, 434), (239, 366), (222, 276)), [1.4, 1.4, 4, 9, 10, 6, 2, 3, 1.4, 5, 5, 5])
    patch = s.draw(p((246, 262), (346, 262), (350, 298), (384, 306), (386, 340), (424, 384), (424, 414), (326, 416), (252, 360), (246, 300)), 2)
    b = Block((610, -70, -15), (670, -18, 15), 0.34)
    az = np.abs(b.z)
    d = s.at(b, shape)
    f = both(d, az - 12.4 + 1.6 * ramp(-40, -20, b.y), 2.4)
    # the pressed in squiggles on both sides
    u, v = b.x * 0.92, b.y * 0.92
    noise = np.sin(u * 1.9 + 2.1 * np.sin(v * 1.3)) + np.sin(v * 2.1 + 2.3 * np.sin(u * 1.1))
    f = f + 0.55 * ramp(0.5, 0.2, np.abs(noise)) * ramp(0.2, -0.6, s.at(b, patch)) * (az > 8)
    f = cut(f, np.maximum(np.abs(s.at(b, patch)) - 0.3, 10.9 - az), 0.2)
    # ribs down the back edge
    f = cut(f, np.maximum(np.maximum(np.abs((b.y / 2.6) % 1 - 0.5) * 2.6 - 0.5, -1.0 - d), az - 9) + 99 * (b.x > 623) + 99 * (np.abs(b.y + 34) > 9), 0.3)
    m["poly"].append(skin(b, f, 80000, 0.35))
    b = Block((612, -24, -8), (668, -17, 8), 0.36)
    m["poly"].append(skin(b, box(b, (617, 663), (-22, -19.4), (-6, 6), 0.6), 3000))
    write(f"{out}/tigerclaw.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- huxwrx flow 556k, 5.5 x 1.6 in, locked over its muzzle brake ----
def can(out):
    m = {"can": [], "hard": [], "bore": []}
    x0, x1 = 819.0, 958.7
    k = 0.2563
    R = 20.3
    X = lambda py: x1 - (py - 40) * k
    b = Block((x0 - 1, -22, -22), (x1 + 1, 22, 22), 0.4)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    eight = np.max([b.y * np.cos(t) + b.z * np.sin(t) for t in np.arange(8) * np.pi / 4], axis=0)
    edge = np.interp(b.x, [x0, X(545), X(505), X(98), X(90), X(48), X(40)], [18.2, 18.4, R, R, R - 0.6, 7.4, 6.4])
    f = both(r - edge, np.maximum(x0 - b.x, b.x - x1), 0.6)
    f = both(f, np.where(b.x < X(540), eight - 17.0, -9), 1.0)
    # gas leaves through a ring of slanted scoops around the nose
    turn = ((a + (b.x - X(70)) * 0.035) / (2 * np.pi) * 22) % 1 - 0.5
    scoop = both(np.abs(turn) * 2 * np.pi / 22 * np.maximum(r, 6) - np.interp(r, [8, 14, 20], [0.8, 1.6, 2.0]), np.abs(b.x - X(72)) - 6.2, 1.4)
    f = cut(f, np.maximum(scoop, edge - 3.4 - r), 0.8)
    # short ribs in staggered rows toward the back
    for row, (py, n) in enumerate(((388, 12), (418, 12), (452, 12), (486, 12), (520, 12))):
        t = np.abs(((a / (2 * np.pi) * n) + 0.5 * (row % 2)) % 1 - 0.5) * 2 * np.pi / n * R
        f = np.minimum(f, both(np.hypot(np.maximum(np.abs(b.x - X(py)) - 4.2, 0), t) - 0.75, np.maximum(r - edge - 0.55, edge - 1.5 - r), 0.3))
    f = cut(f, r - 3.6, 0.6)
    m["can"].append(skin(b, f, 150000, 0.35))
    m["bore"].append(tube(np.array([(x1 - 9, 0, 0), (x1 - 8.6, 0, 0)]), 3.7, 24))
    m["bore"].append(tube(np.array([(x1 - 9.2, 0, 0), (x1 - 9, 0, 0)]), np.array([0.01, 3.7]), 24))
    # the end of the brake you can see behind it: a collar with wrench flats
    b = Block((805, -16, -16), (821, 16, 16), 0.34)
    r = np.hypot(b.y, b.z)
    six = np.max([b.y * np.cos(t) + b.z * np.sin(t) for t in np.arange(6) * np.pi / 3], axis=0)
    f = np.minimum(both(both(r - 14.6, six - 13.6, 0.4), np.abs(b.x - 810.6) - 3.6, 0.5), both(r - 13.4, np.abs(b.x - 816) - 4.6, 0.4))
    f = cut(f, r - 8, 0.3)
    m["hard"].append(skin(b, f, 9000))
    write(f"{out}/flow556k.glb", {k: glue(*v) for k, v in m.items() if v})


# ---- blue force gear vickers sling, hanging from the left side ----
def sling(out):
    m = {k: [] for k in ("web", "padding", "poly", "steel", "swivel")}
    ends = np.array([(492.4, 16, -27), (48.6, -62, -20)])
    line = curve([(492, 8, -29), (486, -30, -34), (462, -92, -40), (400, -156, -46), (310, -190, -48), (210, -190, -46), (124, -164, -40), (70, -118, -32), (50, -76, -25)], 700, closed=False)
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    # it lies flat at both ends and leans over at the bottom of the loop
    lean = 0.95 * np.sin(np.clip(s / s[-1], 0, 1) * np.pi) ** 0.8
    side = np.cross(d, [0, 0, 1.0])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    across = side * np.cos(lean)[:, None] + np.array([0, 0, 1.0]) * np.sin(lean)[:, None]
    out_ = np.cross(across, d)

    # a strap along part of the line, w wide and t thick, with rounded edges
    def strap(a, c, w, t, lift=0.0, soft=0.4):
        k = np.where((s >= a) & (s <= c))[0]
        n = 12
        u = np.linspace(-1, 1, n)
        fat = t / 2 * np.sqrt(np.clip(1 - np.abs(u) ** (2 / soft), 0.12, 1))
        ring = [(q * w / 2, h) for q, h in zip(u, fat)] + [(q * w / 2, -h) for q, h in zip(u[::-1], fat[::-1])]
        ring = np.array(ring)
        cap = np.ones(len(k))
        v = line[k][:, None] + across[k][:, None] * ring[None, :, :1] + out_[k][:, None] * (ring[None, :, 1:] * cap[:, None, None] + lift)
        g = np.gradient(ring, axis=0)
        nn = np.column_stack([g[:, 1], -g[:, 0]])
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        if (nn * ring).sum() < 0:
            nn = -nn
        nor = across[k][:, None] * nn[None, :, :1] + out_[k][:, None] * nn[None, :, 1:]
        r = len(ring)
        i, j = np.meshgrid(np.arange(len(k) - 1), np.arange(r), indexing="ij")
        at = lambda i, j: i * r + j % r
        tri = np.concatenate([np.stack([at(i, j), at(i, j + 1), at(i + 1, j)], -1).reshape(-1, 3), np.stack([at(i + 1, j), at(i, j + 1), at(i + 1, j + 1)], -1).reshape(-1, 3)])
        p, q = v.reshape(-1, 3), nor.reshape(-1, 3)
        c_ = p[tri[len(tri) // 3]]
        if np.cross(c_[1] - c_[0], c_[2] - c_[0]) @ q[tri[len(tri) // 3][0]] < 0:
            tri = tri[:, ::-1]
        return {"pos": p, "nor": q, "tri": tri, "ao": np.ones(len(p))}
    L = s[-1]
    m["web"] += [strap(6, L * 0.44, 31.8, 2.0), strap(L * 0.86, L - 6, 31.8, 2.0)]
    # the doubled part with the pull tab for making it longer or shorter
    m["web"] += [strap(L * 0.10, L * 0.34, 31.8, 1.8, 2.6)]
    m["padding"].append(strap(L * 0.43, L * 0.87, 50.8, 7.0, 0, 0.28))
    m["web"].append(strap(L * 0.42, L * 0.88, 31.8, 1.6, 4.3))

    # a buckle: a frame with a bar across, sitting flat on the strap
    def buckle(at, w, h, t):
        i = int(np.searchsorted(s, at))
        b = Block((-h / 2 - 1, -w / 2 - 1, -t - 1), (h / 2 + 1, w / 2 + 1, t + 1), 0.4)
        f = both(both(np.abs(b.x) - h / 2, np.abs(b.y) - w / 2, 3), np.abs(b.z) - t / 2 - 1, 1.0)
        for x in (-h / 4 + 0.4, h / 4 - 0.4):
            f = cut(f, both(np.abs(b.x - x) - h / 4 + 2.6, np.abs(b.y) - w / 2 + 4, 1), 0.5)
        p = skin(b, f, 5000)
        turn = np.stack([d[i], across[i], out_[i]])
        return {**p, "pos": p["pos"] @ turn + line[i] + out_[i] * 1.6, "nor": p["nor"] @ turn}
    m["poly"] += [buckle(L * 0.10, 41, 23, 4), buckle(L * 0.345, 41, 23, 4), buckle(L * 0.42, 41, 17, 4), buckle(L * 0.88, 41, 17, 4)]

    # push button swivels: a round base in the socket and a wire loop the strap goes through
    for (x, y, z), n, i in (((492.4, 17.0, -16.0), np.array([0, 0.69, -0.72]), 0), ((48.6, -62.4, -9.0), np.array([0, 0, -1.0]), -1)):
        base = np.array([x, y, z])
        # the back button is a part of its own, some stocks have a slot instead of a socket
        m["swivel" if i else "steel"].append(tube(np.array([base + n * t for t in (0, 5.4, 6.4, 6.5)]), np.array([6.2, 6.2, 5.2, 0.01]), 36))
        o = line[i]
        w = across[i] * 17.6
        down = d[i] * (1 if i == 0 else -1)
        hub = base + n * 4
        loop = curve([hub, hub * 0.6 + (o - w) * 0.4, o - w - down * 1, o - w + down * 7, o + w + down * 7, o + w - down * 1, hub * 0.6 + (o + w) * 0.4], 120)
        m["steel"].append(tube(np.vstack([loop, loop[:2]]), 1.7, 14))
    write(f"{out}/vickers.glb", {k: glue(*v) for k, v in m.items() if v})


KIT = {"exps3": exps3, "g45": g45, "axon": axon, "ngal": ngal, "scout": scout, "tigerclaw": claw, "flow556k": can, "vickers": sling}

if __name__ == "__main__":
    for name in sys.argv[2:] or KIT:
        KIT[name](sys.argv[1])
