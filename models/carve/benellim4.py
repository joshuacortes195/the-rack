# a benelli m4 tactical with the fixed pistol grip stock, ghost ring sights and the plain black fore end.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side. millimetres.
# use: python benellim4.py folder [names]
import sys
from collections import defaultdict

import numpy as np

from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import smooth

# middle of the tube under the barrel, and half the width of the receiver
TUBE = -30.3
WIDE = 18.2


# an outline drawn on its own snug sheet, the first time a part asks for it
class Shape:
    def __init__(self, points, step=0.15):
        self.points, self.step, self.sheet = np.asarray(points, float), step, None

    def __call__(self, b):
        if self.sheet is None:
            self.sheet = Sheet(self.points.min(axis=0) - 3, self.points.max(axis=0) + 3, self.step)
            self.field = self.sheet.outline(self.points)
        return self.sheet.read(self.field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]


arc = lambda *p, n=22: curve(list(p), n, closed=False)
span = lambda v, a, c: np.maximum(a - v, v - c)

# ---- outlines off the photo ----
# receiver
SHELL = Shape(rounded([(327.2, 1.4), (355, 14.5), (550, 14.5), (550, -48.2), (527.6, -48.2), (522, -43.6), (340, -43.6)], [0.5, 6, 0.8, 0.8, 1.5, 2, 0.8]))
TOP = lambda x: np.minimum(14.5, 1.4 + (x - 327.2) * 0.4712)
# trigger guard with the tail behind it, and the hole for the finger
BOW = Shape(np.vstack([[(339.6, -42), (340, -47), (345, -71.6), (356, -71.4)], arc((358, -72.2), (366, -74.4), (377, -74.8), (390, -72.8), (400, -69), (406, -63.6), (412, -56.4), (420, -51), (432, -47.6)), [(432.6, -47), (432.6, -42)]]))
FINGER = Shape(curve([(353, -54.4), (352.6, -59), (355.2, -65.4), (360.6, -69.8), (370, -72), (380, -71.8), (390, -69.6), (397, -65), (399.8, -58.6), (398.4, -52.6), (394, -48.4), (386, -46.9), (372, -47), (362, -48.6), (356, -51)], 90))
TRIGGER = Shape(np.vstack([arc((370, -44), (365.4, -49.6), (363, -55), (362.8, -60.6), (364.2, -65.4), (367, -69.4)), [(366, -70)], arc((362.6, -67.6), (359.6, -62), (359, -56), (357, -52.6), (354, -50)), [(354, -44)]]))
SAFETY = Shape(rounded([(344.6, -44.6), (355.2, -44.6), (355.6, -47.4), (351.6, -54.6), (348, -54.6), (343.8, -47.4)], 1))
# rear sight, one ear from the side
EAR = Shape(np.vstack([[(355, 14.2)], arc((355.8, 20), (358, 27), (362, 31), (366, 35.2), (370, 37), (374, 36.4), (378, 33.4), (383, 29.8), (390, 27.2), (398, 26.4)), rounded([(398.4, 26.4), (406.4, 26.2), (409, 14.2)], [0.1, 1.6, 0.1])]))
# front sight: the bridge on the barrel, and the blade screwed onto it
BRIDGE = Shape(rounded([(958.2, 9), (958.4, 13), (961, 14), (964.4, 20.4), (964.4, 22.8), (989.6, 22.8), (989.6, 20.4), (993.6, 14.6), (998, 13.4), (998.4, 9)], [0.1, 0.6, 1, 2, 0.4, 0.4, 2, 3, 0.8, 0.1]), 0.1)
SPAN = Shape(rounded([(962.8, 14), (990.6, 14), (985.4, 20.6), (967.4, 20.6)], [1, 1, 3, 3]), 0.1)
BLADE = Shape(rounded([(965.4, 24), (968.4, 33.6), (973.4, 34), (984, 30.8), (986.2, 27), (986.2, 24)], [0.1, 1.4, 2, 2.4, 1.5, 0.1]), 0.1)

# stock from the side. LOFT runs on past both ends, so only the long edges round over
_top = [(18, -42.4), (60, -37.6), (150, -27.4), (250, -16.3), (280, -12.4), (300, -8.4), (314, -4), (327.2, 1.4)]
_neck = [(343, -73.6), (339.4, -77), (336.4, -84), (329, -101), (319, -126), (316.8, -135), (318.4, -141.4), (325, -147.6), (326.4, -151), (323, -153.6), (310, -151), (289, -146.2), (267, -143.6), (263, -140.4)]
_web = [(264, -135), (285, -92), (289.4, -82.6), (290, -76), (287, -67), (281, -62), (274, -60.2), (268, -60.8), (262, -63)]
_low = [(250, -67.4), (200, -88.4), (150, -109.6), (100, -131)]
BUTT = Shape(np.vstack([arc((0, -53), (1, -48), (4.4, -44.4), (10, -43.3), n=24), _top, [(340, -43.6), (346.4, -73)], arc(*_neck, n=90), arc(*_web, n=50), _low, arc((22, -164.8), (16.6, -167), (13, -166), (11.4, -161), n=24)]), 0.25)
LOFT = Shape(np.vstack([[(-39, -49)], _top, [(350, 9), (360, -60), (346.4, -73.4)], arc(*_neck[:9], n=50), [(328, -186), (246, -186)], arc(*_web, n=50), _low, [(18, -166), (-39, -184)]]), 0.25)
# where the soft grip starts, and the pocket for a sling
SOFT = Shape(np.vstack([[(256, -68), (262, -62)], arc((262.6, -60), (266.4, -51), (280, -44.4), (293, -40.4), (304, -41.4), (312.6, -47), (316.6, -57), (320, -65), (328, -71.6), (347, -74)), [(360, -100), (340, -170), (250, -170), (250, -100)]]), 0.25)
POCKET = Shape(rounded([(86.8, -65), (124.8, -55), (134, -89.4), (97.4, -99.4)], [1, 1, 4, 1]), 0.25)
PAD = lambda y: np.interp(y, [-162, -95, -60, -41], [35, 27, 23.4, 22.4])
_across = smooth((-40, 16.4), (4, 18.6), (30, 20), (90, 19.8), (160, 18.4), (230, 17.2), (290, 17.4), (330, WIDE))


# half the width of the receiver at each height: flat sides, a slanted face up top and another at the bottom
def girth(b):
    return WIDE - 0.92 * np.maximum(0, 9.4 - (TOP(b.x) - b.y)) - 0.62 * np.maximum(0, -35.2 - b.y)


# a round part along the gun, from its radius along the way
def turned(b, spots, y=TUBE):
    x, r = np.array(spots, float).T
    return both(np.hypot(b.y - y, b.z) - np.interp(b.x, x, r), span(b.x, x[0], x[-1]), 0.4)


# a plain round part spun from its profile, with crisp corners. going forward faces out, coming back faces in
def lathe(spots, y=0.0, sides=120):
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    c, d = np.cos(a), np.sin(a)
    out = []
    for (x0, r0), (x1, r1) in zip(spots[:-1], spots[1:]):
        far = np.hypot(x1 - x0, r1 - r0)
        nx, nr = (r0 - r1) / far, (x1 - x0) / far
        pos = np.concatenate([np.column_stack([np.full(sides, x), y + r * c, r * d]) for x, r in ((x0, r0), (x1, r1))])
        nor = np.tile(np.column_stack([np.full(sides, nx), nr * c, nr * d]), (2, 1))
        i, j = np.arange(sides), (np.arange(sides) + 1) % sides
        tri = np.concatenate([np.column_stack([i, i + sides, j]), np.column_stack([j, i + sides, j + sides])])
        t = pos[tri[0]]
        if np.cross(t[1] - t[0], t[2] - t[0]) @ nor[0] < 0:
            tri = tri[:, ::-1]
        out.append({"pos": pos, "nor": nor, "tri": tri, "ao": np.ones(2 * sides)})
    return glue(*out)


# the open end of a barrel: a slightly rounded lip, then back down the inside to where it goes dark
def muzzle(m, x0, x1, r, inside):
    lip = [(x1 - 1.2 + 1.2 * np.sin(k), r - 1.2 + 1.2 * np.cos(k)) for k in np.linspace(0, np.pi / 2, 7)]
    m["barrel"].append(lathe([(x0, r)] + lip + [(x1, inside + 0.5), (x1 - 0.5, inside), (x0, inside)]))
    m["bore"].append(tube(np.array([(x0, 0, 0), (x0 + 0.1, 0, 0)]), np.array([inside + 0.3, 0.02]), 48))


# a round pin head flat on a side, with a dimple
def pin(x, y, r, z, way=1, tall=0.5, dimple=0.4):
    b = Block((x - r - 1, y - r - 1, z - 3), (x + r + 1, y + r + 1, z + 3), 0.25)
    d, h = np.hypot(b.x - x, b.y - y), (b.z - z) * way
    return skin(b, cut(both(d - r, np.abs(h) - tall, 0.4), np.maximum(d - r * dimple, -h), 0.2), 1800)


def receiver(m):
    b = Block((325, -50, -20), (552, 16, 20), 0.62)
    az = np.abs(b.z)
    f = both(SHELL(b), (az - girth(b)) * 0.8, 0.5)
    # the opening on the right with the bolt in it, and the slot behind it for the handle
    port = both(span(b.x, 460, 537), span(b.y, -9.6, 13), 4.5)
    square = np.maximum(span(b.x, 460, 470), span(b.y, -9.6, 0))
    f = cut(f, np.maximum(np.minimum(port, square), 1 - b.z), 0.4)
    slot = np.hypot(np.maximum(405 - b.x, 0), b.y + 5.7) - 3.9
    f = cut(f, np.maximum(np.maximum(slot, b.x - 462), 9 - b.z), 0.3)
    # open underneath
    f = cut(f, np.maximum(both(span(b.x, 434, 524), az - 11.2, 2), b.y + 33), 0.4)
    m["receiver"].append(skin(b, f, 100000))

    # the bolt, round and smooth with a flat top, and a lug at the back
    b = Block((452, -17, -2), (540, 16, 18), 0.4)
    f = both(both(np.hypot(b.y + 1.8, b.z) - 14.8, b.y - 8.6, 0.6), span(b.x, 461.4, 537.4), 0.5)
    f = np.maximum(f, -1 - b.z)
    f = join(f, both(both(span(b.x, 453, 463), span(b.y, -9, -2.4), 1.2), span(b.z, 4, 13.6), 0.5), 0.5)
    f = join(f, both(np.hypot(b.x - 457, b.y + 5) - 2, span(b.z, 4, 14.6), 0.4), 0.3)
    m["bolt"].append(skin(b, f, 34000))
    # charging handle: a short spool with an open end
    b = Block((506, -9, 12), (519, 5, 38), 0.26)
    r = np.hypot(b.x - 512.6, b.y + 2)
    size = np.interp(b.z, [14, 18.4, 19.4, 22, 22.6, 23.6, 24.2, 27, 27.6, 28.6, 29.2, 34.6, 35.4], [3.5, 3.5, 4.8, 4.8, 4.1, 4.1, 4.8, 4.8, 4.1, 4.1, 4.8, 4.8, 4.3])
    f = both((r - size) * 0.9, span(b.z, 13, 35.4), 0.3)
    m["handle"].append(skin(b, cut(f, np.maximum(r - 3.0, 26 - b.z), 0.4), 12000))
    # round button on the right, and the pin through both sides
    m["knobs"].append(pin(512.6, -25.4, 3.6, WIDE + 0.5, tall=1.5, dimple=0.72))
    m["studs"] += [pin(430.4, -26, 2.2, w * WIDE, w) for w in (1, -1)]
    # the plate you see from below
    b = Block((432, -49, -12), (528, -38, 12), 0.35)
    low = np.interp(b.x, [434, 450, 500, 518, 525], [-43.4, -44.4, -46.8, -47.2, -45])
    f = both(both(np.abs(b.y - low - 0.9) - 0.9, np.abs(b.z) - 10.2, 0.5), span(b.x, 435, 523.4), 1.5)
    m["steel"].append(skin(b, cut(f, both(np.abs(b.z) - 4.4, 505 - b.x, 2), 0.4), 9000))


def trigger(m):
    b = Block((338, -77, -11), (436, -40, 11), 0.38)
    az = np.abs(b.z)
    half = 9.2 - 3.6 * ramp(-44, -68, b.y) * ramp(346, 358, b.x) + 1.4 * ramp(-68, -73, b.y) * ramp(352, 362, b.x)
    f = both(BOW(b), az - half, 0.9)
    f = cut(f, FINGER(b), 0.7)
    # a thin line down the tail
    tail = np.abs((b.x - 345.6) + 0.28 * (b.y + 58)) - 0.35
    f = cut(f, np.maximum(tail, 8.6 - az), 0.15)
    m["guard"].append(skin(b, f, 42000))
    b = Block((352, -72, -5), (373, -42, 5), 0.24)
    m["trigger"].append(skin(b, both(TRIGGER(b), np.abs(b.z) - 3.6, 1.1), 14000))
    # the safety is a wide wedge on the right and a round button on the left
    b = Block((342, -57, 5), (358, -42, 14), 0.22)
    m["shroud"].append(skin(b, both(SAFETY(b), span(b.z, 6, 12.4), 0.6), 5000))
    m["shroud"].append(pin(350, -49.4, 3.9, -9.8, -1, tall=1.4, dimple=0.66))
    # little tab in front of the guard
    b = Block((399, -51, 6), (415, -42, 13), 0.22)
    f = both(both(span(b.y, -48, -42.6), b.x - 412 - 1.1 * (b.y + 43), 0.4), np.maximum(401.4 - b.x - 0.35 * (b.y + 43), span(b.z, 7, 11.4)), 0.5)
    m["steel"].append(skin(b, f, 3000))


def barrel(m):
    # from the collar at the receiver to just behind the muzzle
    spots = [(549, 13.1), (563.6, 12.7), (564.2, 12.1), (600, 11.3), (680, 9.95), (740, 9.8), (890, 9.9), (930, 10.6), (960, 11.2), (988, 11.2)]
    xs = np.unique(np.concatenate([[x for x, _ in spots], np.linspace(549, 988, 60)]))
    m["barrel"].append(tube(np.array([(x, 0, 0) for x in xs]), np.interp(xs, *np.array(spots).T), 96))
    muzzle(m, 988, 1016, 11.2, 9.3)
    # plate behind the fore end, against the receiver
    b = Block((549, -52, -22), (558, -5, 22), 0.32)
    f = both(both(np.hypot(np.maximum(-28 - b.y, 0), b.z) - 20.2, span(b.y, -49.8, -7.8), 0.6), span(b.x, 550, 556.9), 0.4)
    m["steel"].append(skin(b, f, 9000))

    # in front of the fore end: a fat ring, a waist and a flat bridge up to the barrel
    b = Block((742, -51, -21), (782, 1, 21), 0.4)
    az = np.abs(b.z)
    f = turned(b, [(743, 19.2), (758.6, 19.2), (761.6, 16.5), (780.4, 16.5)])
    bridge = both(both(span(b.y, -10.2, -5), az - 9.6, 0.5), span(b.x, 743, 780.4), 0.5)
    neck = both(both(span(b.y, -20, -7), az - 5.4, 0.5), span(b.x, 743, 779), 0.5)
    f = cut(join(np.minimum(f, neck), bridge, 0.5), np.hypot(b.y, b.z) - 9.6, 0.1)
    m["barrel"].append(skin(b, f, 36000))
    # sling ring: two steps with a groove between, sloping down to the tube, and ears for the loop
    b = Block((779, -52, -21), (792, -9, 21), 0.3)
    f = turned(b, [(780.4, 18), (782.4, 18), (782.6, 16.6), (783.4, 16.6), (783.6, 18.6), (786.2, 18.2), (787.6, 16.4), (788, 15), (789.6, 14.4)])
    ear = both(np.hypot(b.x - 783.6, b.y + 45) - 2.6, np.abs(np.abs(b.z) - 11.4) - 1.8, 0.5)
    # a flat strap down each side
    strap = both(span(np.hypot(b.y - TUBE, b.z), 17, 19.8), np.maximum(span(b.x, 782.4, 785.8), 11.5 - np.abs(b.z)), 0.4)
    m["steel"].append(skin(b, join(np.minimum(f, strap), ear, 0.8), 26000))
    way = rounded([(-45, 11.4), (-58.4, 10.4), (-58.4, -10.4), (-45, -11.4)], [0.1, 2.6, 2.6, 0.1], 8)
    m["steel"].append(tube(np.array([(783.6 + 0.12 * (y + 45), y, z) for y, z in way]), 1.35, 16))

    # the tube: plain, a thicker sleeve, two thin rings, plain again
    spots = [(788, 11.9), (831.6, 11.9), (833, 12.7), (892, 12.7), (895.6, 11.4), (895.6, 7.6)]
    for x in (900.8, 910.2):
        spots += [(x, 7.6), (x, 11.2), (x + 0.7, 11.9), (x + 4, 11.9), (x + 4.7, 11.2), (x + 4.7, 7.6)]
    m["barrel"].append(lathe(spots + [(920.2, 7.6), (920.2, 11.2), (920.8, 11.8), (972, 11.8)], TUBE))
    # what's under the fore end when it's off
    m["barrel"].append(tube(np.array([(556, TUBE, 0), (744, TUBE, 0)]), 12, 72))
    # the ring that ties the barrel to the tube, with a long saddle
    b = Block((952, -48, -18), (1000, -3, 18), 0.36)
    az = np.abs(b.z)
    f = turned(b, [(969.6, 15.4), (987.6, 15.4)])
    saddle = both(both(b.y + 5.6, -b.y - np.interp(b.x, [954, 969, 988, 997.4], [10.4, 12.4, 12, 10.4]), 0.3), np.maximum(az - 10.2, span(b.x, 954, 997.4)), 0.6)
    neck = both(both(span(b.y, -22, -9), az - 7.4, 0.5), span(b.x, 971, 986.4), 0.5)
    f = join(f, join(saddle, neck, 2.4), 1.2)
    m["barrel"].append(skin(b, cut(f, np.hypot(b.y, b.z) - 11.0, 0.1), 34000))

    nose = smooth((1003, 16), (1005, 15.8), (1007, 15.1), (1010, 13.2), (1012.6, 10.8), (1014.6, 8), (1015.7, 5.4))
    # cap: a toothed collar, then ribs, a round nose and three scoops
    b = Block((986, -48, -18), (1018, -13, 18), 0.26)
    r, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.z, b.y - TUBE)
    size = np.where(b.x < 1003, np.interp(b.x, [987.4, 991.8, 992, 993.2, 993.4, 994.6], [15, 15, 14.2, 14.2, 15.5, 16]), nose(b.x))
    f = both((r - size) * 0.8, span(b.x, 987.4, 1015.6), 0.6)
    teeth = np.abs((a / (2 * np.pi) * 54) % 1 - 0.5) * r * 2 * np.pi / 54 - 0.5
    f = cut(f, np.maximum(np.maximum(teeth, 14 - r), b.x - 990.6), 0.15)
    groove = np.abs((a / (2 * np.pi) * 18) % 1 - 0.5) * r * 2 * np.pi / 18 - 0.75
    f = cut(f, np.maximum(np.maximum(groove, 15 - r), 996 - b.x), 0.3)
    for k in range(3):
        c, d = np.cos(k * 2 * np.pi / 3), np.sin(k * 2 * np.pi / 3)
        u, v = (b.y - TUBE) * c + b.z * d, b.z * c - (b.y - TUBE) * d
        # each scoop is a shallow slice lying against the slope of the nose
        f = cut(f, 27.3 - (b.x - 982 + u) * 0.7071 + 0.02 * v ** 2, 0.5)
    m["shroud"].append(skin(b, f, 52000))

    # the bridge the front sight sits on
    b = Block((956, 8, -8), (1000, 25, 8), 0.26)
    half = np.interp(b.y, [9, 13.4, 15, 20, 21], [6.4, 6.4, 4.2, 4.2, 5.6])
    f = cut(both(BRIDGE(b), np.abs(b.z) - half, 0.4), SPAN(b), 0.4)
    m["barrel"].append(skin(b, cut(f, np.hypot(b.y, b.z) - 11.0, 0.1), 16000))


# rear ghost ring: two ears on a base, with the ring standing between them
def rear(m):
    b = Block((353, 13, -14), (411, 39, 14), 0.3)
    az = np.abs(b.z)
    ears = both(both(EAR(b), span(az, 8.6, 12.2), 0.4), 14.5 - b.y, 0.2)
    base = both(both(EAR(b), span(b.y, 14.5, 18.4), 0.3), az - 12.2, 0.4)
    f = join(ears, base, 0.8)
    hole = np.hypot(b.x - 369.5, np.maximum(np.abs(b.y - 25.4) - 2.6, 0)) - 4.1
    f = cut(f, np.maximum(hole, 6 - az), 0.3)
    f = cut(f, np.maximum(np.hypot(b.x - 395.6, b.y - 23.8) - 1.4, 11.7 - az), 0.2)
    m["sights"].append(skin(b, f, 40000))
    # the part with the ring in it
    b = Block((364, 17, -9), (375, 39, 9), 0.2)
    r = np.hypot(b.y - 30.6, b.z)
    f = join(r - 5.6, both(span(b.y, 26.8, 32.4), np.abs(b.z) - 8.2, 0.4), 0.3)
    f = join(both(f, np.abs(b.x - 369.6) - 1.9, 0.3), both(both(span(b.y, 18, 28), np.abs(b.z) - 6.6, 0.6), np.abs(b.x - 369.6) - 3.8, 0.6), 0.3)
    m["sights"].append(skin(b, cut(f, r - 3.4, 0.4), 16000))
    # the screw across it, slotted on both ends
    b = Block((364, 20, -13), (375, 31, 13), 0.26)
    f = both(np.hypot(b.x - 369.5, b.y - 25.4) - 3.1, np.abs(b.z) - 11, 0.4)
    f = cut(f, np.maximum(np.abs((b.x - 369.5) * 0.8 - (b.y - 25.4) * 0.6) - 0.5, 9.9 - np.abs(b.z)), 0.1)
    m["screws"].append(skin(b, f, 7000))
    dot = lambda x, y, z, r: tube(np.array([(x - 0.1, y, z), (x, y, z), (x + 0.6, y, z)]), np.array([0.02, r, r]), 20)
    m["bead"] += [dot(367.6, 30.4, z, 0.8) for z in (6.6, -6.6)]


# front blade on its little foot, with the screw under it
def front(m):
    b = Block((962, 14, -8), (992, 36, 8), 0.2)
    az = np.abs(b.z)
    foot = both(both(span(b.y, 22.8, 25), az - 5.6, 0.4), span(b.x, 965, 986.6), 1.2)
    f = join(foot, both(BLADE(b), az - 2.5, 0.35), 0.8)
    q = np.hypot(b.x - 972.6, b.z)
    f = join(f, both(q - 2.7, span(b.y, 18, 24), 0.4), 0.2)
    f = np.minimum(f, both(q - 1.5, span(b.y, 15.8, 19), 0.3))
    m["sights"].append(skin(b, f, 22000))
    # white dot on the face you look at
    m["bead"].append(tube(np.array([(967.0, 30.2, 0), (967.1, 30.2, 0), (968.6, 30.2, 0)]), np.array([0.02, 1.1, 1.1]), 24))


# the short rail on top of the receiver
def rail(m):
    b = Block((413, 13, -12), (550, 27, 12), 0.55)
    f = both(span(b.y, 14.6, 25.6), np.abs(b.z) - np.interp(b.y, [14.6, 16.7, 16.8, 20.4, 23.1, 23.6, 25.6], [7.0, 7.0, 8.0, 8.0, 10.6, 10.6, 8.6]), 0.25)
    f = both(f, span(b.x, 414.4, 548.8), 0.4)
    # fourteen teeth
    gap = np.abs((b.x - 416.2) % 10.05 - 5.025) - 3.2
    f = cut(f, np.maximum(gap, 22.8 - b.y), 0.25)
    # screws down through it
    spots = (431.3, 481.5, 531.8)
    for x in spots:
        f = cut(f, np.maximum(np.hypot(b.x - x, b.z) - 3.4, 19.6 - b.y), 0.2)
    m["rail"].append(skin(b, f, 50000))
    for x in spots:
        b = Block((x - 4, 18, -4), (x + 4, 24, 4), 0.2)
        q, a = np.hypot(b.x - x, b.z), np.arctan2(b.z, b.x - x)
        f = cut(both(q - 3.1, span(b.y, 19, 22), 0.3), np.maximum(q * np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 1.4, 20.6 - b.y), 0.1)
        m["screws"].append(skin(b, f, 3000))


# how thick the stock is before the front takes the receiver's shape. it rounds over toward every long edge
def pillow(b):
    hand = ramp(-48, -72, b.y) * ramp(246, 276, b.x)
    wide, deep = _across(b.x) * (1 - hand) + 15.4 * hand, 17 * (1 - hand) + 14 * hand
    return wide * np.sqrt(np.clip(1 - (1 - np.clip(-LOFT(b) / deep, 0, 1)) ** 2.2, 0.0004, 1))


# the stock before it's split up
def whole(b):
    az, x, y = np.abs(b.z), b.x, b.y
    side = BUTT(b)
    blend = ramp(292, 328, x) * ramp(-60, -36, y)
    half = pillow(b) * (1 - blend) + (WIDE - 0.92 * np.maximum(0, 9.4 + LOFT(b))) * blend
    # a step along the side, and a slanted face down the front corner
    half = half - 0.8 * ramp(-35.8, -36.5, y) * ramp(262, 290, x)
    lead = 340 - 0.2177 * (y + 43.6) - x
    half = half - 0.32 * np.clip(11 - lead, 0, 11) * ramp(-37, -41, y)
    f = both(side, (az - half) * 0.8, 0.8)
    # pocket for a sling with a bar across it, the floor comes up toward the front
    u, v = (x - 86.8) * 0.967 + (y + 65) * 0.2545, (y + 65) * 0.967 - (x - 86.8) * 0.2545
    pocket = POCKET(b)
    f = cut(f, np.maximum(pocket, half - np.interp(u, [0, 15, 37], [10, 10, 0]) - az), 0.3)
    bar = np.maximum(np.abs(u - 14.4 - 0.03 * v) - 1.2, pocket - 0.5)
    f = np.minimum(f, both(bar, np.maximum(az - half + 0.5, half - 11 - az), 0.4))
    # little screw hole
    f = cut(f, np.maximum(np.hypot(x - 326, y + 41) - 1.7, half - 3 - az), 0.2)
    return f


# the stock is one shape, split into hard plastic, the soft grip and the rubber pad
def stock(m):
    b = Block((-2, -170, -22), (348, 4, 22), 0.6)
    f, grip = whole(b), SOFT(b)
    seam = PAD(b.y) + 0.2 - b.x
    # the plastic carries on just under the joints, so they read as lines and not slits
    under = np.maximum(f + 0.9, np.minimum(np.abs(seam), np.abs(grip)) - 2)
    m["poly"].append(skin(b, np.minimum(both(both(f, seam, 0.25), 0.15 - grip, 0.25), under), 72000))
    # rows of shallow grooves around the front and sides of the grip
    b = Block((254, -156, -19), (350, -37, 19), 0.55)
    row = (-b.y - 69 - 0.07 * (b.x - 300)) / 5.75
    groove = np.maximum(np.abs((row + 0.5) % 1 - 0.5) * 5.75 - 0.9, 5.75 * np.maximum(-0.3 - row, row - 12.3))
    groove = np.maximum(groove, 299 + 0.43 * (b.y + 69) - b.x)
    f = both(whole(b), SOFT(b) + 0.15, 0.25)
    m["grip"].append(skin(b, cut(f, np.maximum(groove, -f - 0.75), 0.3), 84000))
    b = Block((-2, -170, -22), (37, -38, 22), 0.42)
    f = both(BUTT(b), (np.abs(b.z) - pillow(b)) * 0.8, 2)
    m["pad"].append(skin(b, both(f, b.x - PAD(b.y) + 0.2, 0.25), 30000))


# fore end: flat upper sides that break into a round belly, with a scooped middle full of grooves
def forend(m):
    b = Block((550, -54, -25), (752, 2, 25), 0.55)
    az = np.abs(b.z)
    low = np.interp(b.x, [551, 556, 594, 700, 749], [-50.2, -50.6, -51.6, -51.2, -49.6])
    line = np.interp(b.x, [551, 557, 594, 706, 726, 750], [-34, -33.4, -18.4, -17.6, -26, -28])
    # below the break it curves under
    k = np.clip((line - b.y) / (line - low), 0, 1)
    belly = (16.6 - line * 0.17) * np.sqrt(np.clip(1 - k ** 2.3, 0.0004, 1))
    scoop = 1.3 * ramp(566, 598, b.x) * ramp(728, 702, b.x) * ramp(0.02, 0.12, k)
    half = np.where(b.y > line, 16.6 - b.y * 0.17, belly - scoop)
    f = both(both((az - half) * 0.75, low - b.y, 1), b.y + 0.2, 0.4)
    f = both(f, span(b.x, 551.4, 749.4), 0.6)
    # it steps back around the plate at the receiver
    f = cut(f, np.maximum(b.x - 556.8, b.y + 7.4), 0.2)
    # eighteen grooves
    n = (b.x - 597.2) / 6.14
    groove = np.maximum(np.abs((n + 0.5) % 1 - 0.5) * 6.14 - 1.55, 6.14 * np.maximum(-0.4 - n, n - 17.4))
    groove = both(groove, span(b.y, -49.4, -17), 0.5)
    f = cut(f, np.maximum(groove, -f - 1.5), 0.3)
    # room for the barrel and the tube
    f = cut(f, np.hypot(b.y, b.z) - np.interp(b.x, [551, 600, 690, 750], [13.3, 11.8, 10.5, 10.4]), 0.3)
    f = cut(f, np.hypot(b.y - TUBE, b.z) - 13.4, 0.3)
    m["poly"].append(skin(b, f, 96000))


def body(m):
    receiver(m)
    trigger(m)
    barrel(m)


PARTS = {"body": body, "stock": stock, "forend": forend, "rail": rail, "rear": rear, "front": front}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/benellim4-{name}.glb", {k: glue(*v) for k, v in m.items()})
