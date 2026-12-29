# a daniel defense dd5 v4: big frame ar receivers, a 15 inch m-lok front held by four bolts, and the same stock and grip as the ddm4.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

import ar
import ddm4
from plain import glue, mirror, skin, tube
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp, rod
from stock import smooth
from trg22 import bar, build, wave

RAIL = 10.007

# ---- outlines traced off the store's side photos ----
UPPER = draw([(198, 13), (204, 18.6), (212, 22.4), (447, 22.4), (447, 14), (424, 14), (438.6, 6), (439.6, -9.4), (437, -12), (437, -19.6), (240, -19.6), (226, -9.6), (214, 2), (205, 13)], [1, 4, 0.6, 0.4, 0.4, 3, 2, 1.5, 1, 0.3, 0.3, 4, 4, 3])
LOWER = draw([(198, 14), (204.6, 14), (214, 1.6), (226, -10), (240, -19.8), (436, -19.8), (437, -23.6), (425.4, -39), (423.6, -46), (423.6, -58), (428.2, -68.6), (425.6, -71), (343, -87.2), (338.4, -86), (322, -89.4), (308, -91.4), (296, -89.2), (285, -85.8), (268, -85.6), (268, -52.6), (240, -52.6), (236.6, -45), (229.4, -37.4), (220, -34.6), (198, -34.6)],
              [1, 2, 4, 4, 0.3, 0.6, 2, 6, 10, 3, 1.4, 1, 1, 3, 20, 20, 14, 10, 0.4, 0.4, 1, 14, 10, 8, 0.8], 10)
TRIGGER = draw(np.vstack([curve([(293.6, -48), (292.8, -56), (293.2, -63), (295.6, -71), (300, -79.6)], 40, False), curve([(301.4, -78.8), (298.8, -71), (297.6, -63), (298.8, -56), (302.6, -48)], 40, False)]), 0.1, 2)
DOOR = draw([(333.6, -9.6), (333.6, 15), (421, 15), (423.4, 12), (423.4, -9.6)], [0.6, 8, 6, 3, 0.6])
FRAME = draw([(335.6, -3), (335.6, 13.2), (421.4, 13.2), (421.4, -3)], [1.4, 7, 7, 1.4])
FRONT = draw([(468.6, 24), (811, 24), (809, 19.6), (813.4, 0), (821.4, -12), (820, -19.6), (468.6, -19.6)], [0.3, 1, 2, 4, 3, 1, 0.3])
MAG = draw([(343, -30), (420.8, -30), (421, -74), (424.4, -112), (429, -151), (430.4, -158), (429, -162.6), (357, -174.6), (349.4, -175.2), (346.6, -172.4), (347.6, -165), (344.4, -128), (342.2, -96)], [1, 1, 20, 60, 6, 3, 2, 4, 3, 2, 3, 60, 20])
MAG_PADS = [draw(p, 2.6) for p in ([(338, -91), (367, -90.4), (367.6, -112), (338, -114.6)], [(372.6, -90), (406.6, -88), (408, -109), (374, -112.4)], [(412.4, -87.6), (430, -87), (430, -106.6), (414, -108.4)],
            [(338, -118), (367.8, -115.6), (368.6, -138.4), (338, -142)], [(374.4, -115.8), (408.4, -112.4), (410, -134), (376, -138)], [(414.4, -111.8), (432, -110), (432, -131), (416, -133.4)])]

slab = lambda x, a, c: np.maximum(a - x, x - c)
pair = lambda p: glue(p, mirror(p, 2))
# the opening around the trigger, a squarish oval
finger = lambda b: ((np.abs(b.x - 311) / 29.2) ** 2.3 + (np.abs(b.y + 69.8) / 17.4) ** 2.3) ** (1 / 2.3) - 1


# takes a part made for another ar and puts it where this rifle has it
def moved(part, m, x=(1, 0), y=(1, 0), only=None):
    got = {}
    part(Bins(got))
    for name, pieces in got.items():
        for p in pieces:
            p["pos"] = p["pos"] * [x[0], y[0], 1] + [x[1], y[1], 0]
            m[only or name].append(p)


# a set of part lists that makes a new one when it's asked for
class Bins(dict):
    def __init__(self, inside):
        self.inside = inside

    def __getitem__(self, name):
        return self.inside.setdefault(name, [])


def rail(b, x0, x1, solid):
    az = np.abs(b.z)
    f = both(both(b.y - 33.0, az - line(b.y, [20, 26, 27.2, 28.8, 31, 33.0], [9.0, 8.4, 9.2, 10.6, 10.6, 8.8]), 0.25), np.maximum(slab(b.x, x0, x1), 19 - b.y), 0.4)
    gap = 2.45 - wave(b.x - 531.4, RAIL)
    for a, c in solid:
        gap = np.maximum(gap, np.minimum(b.x - a, c - b.x))
    return cut(f, np.maximum(gap, 30.0 - b.y), 0.2)


# the four round lugs the front bolts through, pointed at the back
def lugs(b, x0, x1):
    q = np.hypot(np.abs(b.y + 0.4) - 14, np.abs(b.z) - 11.6)
    grow = np.sqrt(np.clip((b.x - x0) / 16, 0, 1))
    return both((q - 7.0 * grow) * 0.8, slab(b.x, x0, x1), 0.4)


def upper(m):
    b = Block((196, -22, -25), (468, 35, 30), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # round over the top, flat down the sides
    half = smooth((-20, 17.6), (-12, 19.2), (-2, 19.8), (4, 19.6), (10, 17.8), (16, 14.4), (20, 11.0), (22.6, 9.4))(y)
    f = both(flat(b, UPPER), (az - half) * 0.85, 0.5)
    f = join(f, rail(b, 212, 465.4, ((200, 252), (452, 480))), 0.6)

    # lugs and the ring between them
    f = join(f, both(lugs(b, 411, 465.4), x - 465.4), 0.8)
    f = join(f, both(np.hypot(y, b.z) - 15.6, slab(x, 430, 465.4), 0.4), 1.0)
    # forward assist: a round housing on the right that sinks into the side
    lean = (x - 240) * 0.02
    house = both(np.hypot(y + 1.0 - lean, b.z - 19.4 + np.clip(x - 252, 0, 40) * 0.26) - 8.4, slab(x, 233.4, 284), 0.6)
    f = join(f, house, 1.2)
    # hidden tongue that reaches into the lower, so no light gets through the seam
    f = np.minimum(f, np.maximum(np.maximum(flat(b, UPPER) - 1.6, az - 12), np.maximum(slab(x, 212, 436), y - 6)))
    # opening behind the dust cover, with the edge that throws cases clear
    f = cut(f, np.maximum(both(slab(x, 313.6, 334), slab(y, -6.4, 20), 1.4), 13.4 - b.z), 0.5)
    # step the door sits in
    f = cut(f, np.maximum(both(slab(x, 332.8, 424), slab(y, -10.4, 15.8), 2), 18.0 - b.z), 0.3)
    m["riser"].append(skin(b, f, 80000))
    # polished wedge in that opening
    b = Block((312, -8, 8), (336, 22, 25), 0.34)
    wedge = np.maximum(b.z - 21.6 + np.abs(b.x - 324) * 0.7, b.z - 24 + 0.22 * np.abs(b.y - 8))
    f = both(both(slab(b.x, 314, 333.6), slab(b.y, -6, 19.6), 1), np.maximum(wedge, 9 - b.z), 0.5)
    m["hard"].append(skin(b, both(f, np.hypot(b.y + 1, b.z) - 23.4, 0.4), 10000))
    # button of the forward assist
    b = Block((219, -13, 9), (240, 12, 31), 0.32)
    q = np.hypot(b.y + 1.4, b.z - 19.6)
    f = both(q - line(b.x, [221.6, 223, 227.4, 228, 239], [6.6, 7.9, 7.9, 6.2, 6.2]), slab(b.x, 221.4, 238), 0.4)
    m["knobs"].append(skin(b, cut(f, np.maximum(np.abs(b.x - 233.6) - 0.5, 5.6 - q), 0.2), 9000))


def door(m):
    # dust cover: a stamped panel with a raised frame, hinge knuckles along the bottom
    b = Block((331, -14, 14), (426, 17, 25), 0.36)
    x, y, z = b.x, b.y, b.z
    skin_ = line(y, [-12, -2, 4, 10, 15], [20.6, 20.8, 20.6, 19.2, 17.0])
    ridge = flat(b, FRAME)
    out = skin_ + 0.6 * np.clip(1.4 - np.abs(ridge + 0.6), 0, 1)
    f = both(flat(b, DOOR), np.maximum(z - out, out - 2.4 - z), 0.4)
    pin = np.hypot(y + 9.0, z - 20.4)
    f = join(f, both(pin - 2.0, slab(x, 333.6, 437), 0.3), 0.3)
    for x0, x1 in ((341, 349.6), (358, 366.4), (374.6, 393.6), (404, 413.6)):
        f = cut(f, np.maximum(both(slab(x, x0, x1), slab(y, -8.2, -5.6), 0.3), 15 - z), 0.2)
    m["hard"].append(skin(b, f, 28000))


def lower(m):
    b = Block((197, -93, -21), (439, 16, 21), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    lip = y - (-86.6 + (x - 343) * 0.192)
    half = 16.0 + 0.8 * ramp(336, 344, x)
    # the bottom of the magazine well flares out
    half = half + 2.6 * ramp(11, 5, lip) * ramp(341, 344, x)
    half = half - np.clip((-50 - y) * 0.6, 0, 4.4) * ramp(342, 336, x)
    f = both(flat(b, LOWER), (az - half) * 0.9, 0.9)
    f = cut(f, finger(b) * 17, 0.9)
    f = both(f, np.where((y < -76) & (x < 341), az - 8.6, az - half), 0.6)
    # round end the stock's tube screws into
    f = join(f, both(np.hypot(y, b.z) - 18.6, slab(x, 198, 206), 0.8), 3)
    f = cut(f, np.maximum(np.hypot(y, b.z) - 15.4, np.where(y > 0, 216, 228) - x) + 9 * (y < -18), 0.3)
    f = cut(f, both(slab(x, 344.6, 419.8), np.maximum(az - 13.6, y + 24), 0.8), 0.6)
    # bar along the top of the well with a step in it, on both sides
    bar_ = np.minimum(both(slab(x, 342.4, 374), slab(y, -27.4, -23.4), 0.4), both(slab(x, 372.6, 425), slab(y, -29.6, -22.0), 0.6))
    f = join(f, both(bar_, az - 18.8, 0.6), 0.2)
    # fence around the magazine button
    f = join(f, both(both(np.abs(x - 332.6) - 7.8, np.abs(y + 41.2) - 10.4, 4), az - 17.2, 0.8), 0.8)
    f = cut(f, np.maximum(both(np.abs(x - 332.6) - 5.8, np.abs(y + 41.2) - 8.6, 3.4), 13.4 - az), 0.4)
    # raised plate behind the catch on the left
    f = join(f, both(both(slab(x, 351, 368.6), slab(y, -75, -21), 0.8), slab(b.z, -17.7, -14), 0.4), 0.2)
    m["riser"].append(skin(b, f, 60000))
    b = Block((290, -81, -5), (304, -46, 5), 0.24)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.6, 1.0), 8000))


def controls(m):
    # the two big pins with rounded heads
    for x0, y0 in ((248, -25), (430, -26.6)):
        b = Block((x0 - 7, y0 - 7, 10), (x0 + 7, y0 + 7, 22), 0.3)
        q = np.hypot(b.x - x0, b.y - y0)
        m["knobs"].append(pair(skin(b, both(q - 5.6, np.maximum(b.z - 19.6 + 0.02 * q ** 2, 11 - b.z), 0.7), 2600)))
    for x0, y0, r in ((294.6, -42.2, 1.9), (316.2, -35.4, 2.4)):
        m["studs"] += [stud((x0, y0, w * 15.6), r, w, 0, 0.9) for w in (1, -1)]
    # safety with a lever on both sides
    b = Block((243, -47, 11), (276, -31, 22), 0.28)
    x, y, z = b.x, b.y, b.z
    f = both(np.hypot(x - 266, y + 39) - 5.6, slab(z, 12, 18.0), 0.6)
    f = join(f, both(rod(x, y, 0 * z, (264, -38.6, 0), (248.6, -38.2, 0), 3.4, 2.8, flat=False), slab(z, 14.6, 19.6), 0.8), 0.6)
    f = join(f, both(rod(x, y, 0 * z, (268, -39, 0), (273.6, -39.2, 0), 3.4, 0.8, flat=False), slab(z, 13, 16.6), 0.5), 0.4)
    f = cut(f, np.maximum(np.hypot(x - 266, y + 39) - 2.2, 16.8 - z), 0.2)
    m["knobs"].append(pair(skin(b, f, 5000)))
    # magazine button on both sides, grooved in rings
    b = Block((325, -51, 11), (340, -31, 20), 0.28)
    q = np.hypot(b.x - 332.6, np.maximum(np.abs(b.y + 41.2) - 2.8, 0))
    f = both(q - 4.6, b.z - 16.8 + 0.35 * (wave(q, 1.8) < 0.4), 0.5)
    m["knobs"].append(pair(skin(b, f, 5000)))
    # bolt release on both sides: ribbed pad on top, a stem, and a foot that reaches forward
    b = Block((310, -33, 13), (345, -5, 25), 0.3)
    x, y, z = b.x, b.y, b.z
    f = both(both(slab(x, 312.6, 324.4), slab(y, -19.4, -8.4), 1.6), slab(z, 19.0, 22.6 + 0.4 * (wave(y, 1.7) < 0.45)), 0.5)
    f = join(f, both(both(slab(x, 315.6, 321.4), slab(y, -29, -16), 1), slab(z, 16.6, 20.6), 0.6), 0.8)
    f = join(f, both(both(slab(x, 313.4, 341), slab(y, -27.8, -22), 1), slab(z, 15.6, 19.4), 0.6), 0.6)
    f = join(f, both(both(slab(x, 333, 341), slab(y, -29.6, -21.4), 0.8), slab(z, 15.6, 20.2), 0.6), 0.4)
    m["knobs"].append(pair(skin(b, f, 7600)))
    # arm of the magazine catch on the left
    b = Block((336, -48, -22), (371, -33, -14), 0.3)
    f = both(both(rod(b.x, b.y, 0 * b.z, (341, -42, 0), (362, -40.4, 0), 3.8, 2.6, flat=False), slab(b.z, -20.4, -15), 0.7), 336.6 - b.x)
    f = join(f, both(both(slab(b.x, 358, 368), slab(b.y, -44.6, -37.6), 1), slab(b.z, -20.8, -15), 0.6), 0.4)
    m["knobs"].append(skin(b, f, 6000))


def rear(m):
    # charging handle, and the tube and notched nut the stock mounts on
    moved(ar.charging, m, (1, -21.8), (1, 2.0))
    moved(ar.buffer, m, (1, -24.0), (1, 0))
    b = Block((195, -37, -20), (200, 20, 20), 0.34)
    f = both(both(np.minimum(np.hypot(b.y, b.z) - 18.4, np.maximum(np.abs(b.z) - 10, slab(b.y, -33.6, 0))), slab(b.x, 196.2, 198.6), 0.4), np.abs(b.z) - 18)
    m["action"].append(skin(b, f, 6000))


def barrel(m):
    # stainless looking gray barrel, a step where the front half's ring sits, threads at the end
    x = np.array([430, 470, 500, 640, 760, 879.6, 880])
    r = np.array([14.0, 14.0, 12.6, 9.8, 8.6, 8.5, 8.1])
    m["barrel"].append(tube(np.column_stack([x, 0 * x, 0 * x]), r, 128))
    # low gas block and its tube, seen through the slots
    b = Block((722, -13, -13), (752, 22, 13), 0.5)
    f = join(both(np.hypot(b.y, b.z) - 11.6, slab(b.x, 724, 750), 0.6), both(both(np.abs(b.z) - 5, slab(b.y, 6, 18.4), 1), slab(b.x, 724, 750), 0.6), 1.5)
    m["hard"].append(skin(b, f, 5000))
    m["steel"].append(bar(440, 730, 15.0, 0, 2.4))
    b = Block((878, -10, -10), (897, 10, 10), 0.26)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    thread = np.abs((b.x / 1.058 + a / (2 * np.pi)) % 1 - 0.5) * 2
    f = both(q - 7.9 + 0.5 * thread, slab(b.x, 878.6, 895.6), 0.4)
    m["steel"].append(skin(b, cut(f, q - 3.6, 0.4), 12000))
    b = Block((888, -5, -5), (895, 5, 5), 0.3)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 3.7, np.abs(b.x - 891) - 1.6), 800))


def muzzle(m):
    # flats for a wrench, three rings, then four slots that run out the front with three holes behind each
    b = Block((879, -12, -12), (942, 12, 12), 0.3)
    x = b.x
    q, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(q - line(x, [879.8, 881, 891, 891.8, 893, 893.6, 894.8, 895.4, 896.6, 897.2, 898.4, 899, 906, 939, 940.4], [8.8, 10.2, 10.2, 8.9, 8.9, 10, 10, 8.9, 8.9, 10, 10, 9.4, 10.5, 10.5, 9.6]), slab(x, 879.8, 940.4), 0.35)
    f = both(f, np.where(np.abs(x - 886) < 4.2, np.maximum(np.abs(b.y), np.abs(b.z)) - 9.5, -9), 0.3)
    f = cut(f, np.maximum(q - 5.6, 903 - x), 0.4)
    f = cut(f, q - 3.6, 0.3)
    side = np.minimum(np.abs(b.y), np.abs(b.z))
    slot = both(np.hypot(np.maximum(909 - x, 0), side) - 2.1, 3.0 - q, 0.3)
    f = cut(f, slot, 0.35)
    f = cut(f, np.maximum(np.hypot(wave(x - 913.4, 9.2), side) - 3.0, np.maximum(slab(x, 906, 936), np.maximum(3 - q, q - 9.0))), 0.4)
    m["steel"].append(skin(b, f, 54000))


def forend(m):
    b = Block((466, -21, -22), (823, 35, 22), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # flat sides, slanted faces above and below, a tall neck under the rail
    half = line(y, [-19.6, -8.2, -8.0, 7.2, 7.4, 19.4, 19.6, 24], [10.4, 19.6, 20.0, 20.0, 19.6, 11.4, 8.4, 8.4])
    # behind the first slot the sides dip in between the lugs
    dip = both(np.abs(y + 0.4) - 8.2, x - 531 + ((y + 0.4) * 0.42) ** 2, 4)
    half = half - np.clip(-dip * 0.45, 0, 3.6)
    f = both(flat(b, FRONT), (az - half) * 0.82, 0.35)
    f = join(f, rail(b, 465.8, 810.6, ((440, 474), (801, 830))), 0.3)
    f = join(f, both(lugs(b, 440, 488.6), 465.8 - x), 1.2)
    # hollow inside
    f = cut(f, np.maximum(both((az - line(y, [-17, -8, 7, 17], [7.4, 16.8, 16.8, 9.0])) * 0.82, slab(y, -17, 17), 0.8), 467 - x), 0.5)
    # line where it meets the clamping ring
    f = cut(f, np.maximum(np.abs(x - 470.4) - 0.3, 16.5 - az), 0.1)
    # slots: long ones on the sides and up top, short ones below, windows over the bolts
    pill = lambda s, w, v, r: np.hypot(np.maximum(np.abs(s) - w + r, 0), np.maximum(np.abs(v) - 3.5 + r, 0)) - r
    row = lambda x0, n, step, w, v, r: np.maximum(pill(wave(x - x0, step), w, v, r), slab(x, x0 - step / 2, x0 + (n - 0.5) * step))
    f = cut(f, np.maximum(row(550, 7, 40, 16, y + 0.8, 1.6), 10 - az), 0.35)
    f = cut(f, np.maximum(np.maximum(row(550, 7, 40, 16, (y - 12.8) * 1.26, 2.4), 6 - az), 6 - y), 0.35)
    f = cut(f, np.maximum(np.maximum(row(545, 9, 32.3, 11.4, (y + 14) * 1.26, 2.8), 6 - az), y + 7), 0.35)
    f = cut(f, np.maximum(np.maximum(pill(x - 507.6, 17.6, (np.abs(y) - 14.0) * 1.3, 3.0), 4 - az), 488.8 - x), 0.3)
    # holes through the neck
    f = cut(f, np.maximum(np.hypot(wave(x - 496.2, RAIL), y - 24.0) - 3.1, slab(x, 490, 798)), 0.3)
    m["riser"].append(skin(b, f, 124000))
    # the four bolts, shiny heads and shanks showing in the windows
    for w in (1, -1):
        for y0 in (13.6, -14.4):
            c = Block((486, y0 - 6, 11.6 * w - 6), (528, y0 + 6, 11.6 * w + 6), 0.3)
            q, a = np.hypot(c.y - y0, c.z - 11.6 * w), np.arctan2(c.y - y0, c.z - 11.6 * w)
            f = both(q - np.where(c.x < 493.6, 4.0 - 0.3 * (np.cos(18 * a) > 0.2), 2.3), slab(c.x, 488, 526), 0.4)
            m["stainless"].append(skin(c, f, 4000))
    # gray ring where it clamps to the receiver
    c = Block((462, -23, -21), (471, 20, 21), 0.36)
    ring = np.minimum(lugs(c, 420, 480) - 0.25, np.hypot(c.y, c.z) - 16)
    m["knobs"].append(skin(c, cut(both(ring, slab(c.x, 463.6, 469.4), 0.3), np.hypot(c.y, c.z) - 13.8, 0.3), 9000))


def stock(m):
    moved(ddm4.stock, m, (1.06, -12.4), (1.02, 1.0))


def grip(m):
    moved(ddm4.grip, m, (1.04, -20.5), (1.0, -3.2))


def magazine(m):
    b = Block((340, -177, -16), (432, -29, 16), 0.45)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, MAG)
    base = y + 165.4 - (x - 351) * 0.165
    half = 12.6 + 1.0 * ramp(1.2, 0.2, base)
    f = both(d, az - half, 1.0)
    # thin lines around the panels, a step above the floor plate
    panels = np.min([np.abs(flat(b, p)) for p in MAG_PADS], axis=0) - 0.42
    f = cut(f, np.maximum(np.maximum(panels, 11.9 - az), np.maximum(1 - base, y + 86)), 0.15)
    f = cut(f, np.maximum(np.abs(base - 0.6) - 0.35, np.minimum(half - az, -d) - 0.7), 0.1)
    # six small patches of dots near the bottom
    u, v = x - 384.4, y + 151.6 - (x - 384.4) * 0.11
    dots = np.hypot(wave(u, 2.0), wave(v - 1, 2.6)) - 0.66
    f = cut(f, np.maximum(np.maximum(dots, np.maximum(np.abs(u) - 25, np.abs(v) - 7.4)), np.maximum(11.9 - az, 1.2 - wave(u, 8.4))), 0.1)
    # ribs down the front and back edges
    f = f + 0.5 * (wave(y, 2.9) < 0.7) * (d > -1.4) * (az < 9.5) * (y < -92) * (base > 3)
    m["poly"].append(skin(b, f, 56000))


FILES = {"body": (upper, door, lower, controls, rear, barrel), "forend": (forend,), "stock": (stock,), "grip": (grip,), "mag": (magazine,), "muzzle": (muzzle,)}

# dd5v4.py folder [file or part names]
if __name__ == "__main__":
    build("dd5v4", FILES, 1, sys.argv[1], sys.argv[2:])
