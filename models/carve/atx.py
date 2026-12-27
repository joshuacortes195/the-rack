# an accuracy international at-x in factory red, with the plain 24 inch barrel.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, cut, join, ramp, rod, rounded
from stock import screw

# the photo leans a little, this puts what was measured on it level
up = lambda x, y=0.0: y + 0.006 * (1080 - x)
s = Sheet((-6, -172), (930, 40), 0.25)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
draw = lambda pts, r=1.0, n=10: s.outline(rounded([(x, up(x, y)) for x, y in pts], r, n))
pair = lambda p: glue(p, mirror(p, 2))

STOCK = draw([(224, -21.4), (203, -21.4), (181, -30), (143, -70.6), (94.4, -71), (92, -18), (60.6, -18), (60.6, -96.6), (145, -96.6), (193, -51.6), (224, -51.6)], [1, 16, 14, 8, 9, 1, 1, 1, 22, 14, 1], 16)
MID = draw([(251, -21.2), (350, -20.6), (364, -22.5), (402, -12.4), (459, -12.4), (473, 1.5), (474, 1.5), (474, -33.8), (481, -34), (481, -66.4), (372, -82.6), (364, -92), (358, -97.4), (351, -97), (320, -92.2), (313, -96), (310, -96), (310, -66), (283, -65.6), (278, -58), (272, -51.6), (251, -51.6)],
           [1, 4, 10, 10, 1, 2, 1, 1, 1, 1, 4, 6, 6, 3, 6, 3, 1, 1, 1, 6, 6, 1])
HOLE = draw([(315.6, -61), (367, -62.4), (370.4, -72), (359.6, -94.4), (321, -89.2), (317.4, -86), (314, -67)], [3, 5, 8, 5, 4, 3, 5])
FORE = draw([(471, 1.4), (918, 4.6), (918, -12), (915.4, -24), (911, -31.4), (471, -34)], [1, 10, 12, 8, 6, 1])
CHEEK = draw([(44.4, 10.6), (183, 12), (180, 9), (170, 8), (155, -6), (103, -7.6), (92, -11.4), (60, -11.6), (53, -8), (49, 1.4), (43.4, 5)], [3, 1, 2, 6, 8, 8, 6, 8, 8, 6, 3])
GRIP = draw([(252, -53.6), (257, -51.6), (267, -50.6), (274, -53), (279, -59), (283, -64), (310, -64), (310, -95.6), (303, -99), (295, -117), (285, -141), (279.4, -152), (279, -160), (282.4, -164), (281.4, -168.4), (262, -164), (245, -158), (230.6, -149), (238, -132), (250, -111), (262, -97.6), (271, -88), (272.8, -75), (270, -66), (262, -58)],
            [1, 4, 8, 8, 6, 3, 1, 3, 4, 20, 14, 6, 4, 2, 2, 12, 12, 2, 20, 20, 12, 10, 12, 10, 8])
ROUGH = draw([(279, -103), (300, -102), (290, -127), (277, -150), (278, -160), (264, -158), (247.6, -151), (258, -128), (270, -110)], [6, 1, 20, 8, 2, 8, 3, 14, 14])
TRIGGER = draw([(334, -58), (348, -58), (343.6, -71), (344, -79), (348.6, -87.6), (345, -87.2), (340, -81), (337.4, -72)], [1, 4, 12, 12, 0.8, 2, 12, 12])
MAG = draw([(386, -60), (460.6, -60), (460.6, -88), (390, -100.6), (387, -100)], [1, 1, 1, 2, 1])


# a big round hole with a thin slot running out of it
def keyslot(b, x0, y0, dx, dy):
    return np.minimum(np.hypot(b.x - x0, b.y - y0) - 5.0, rod(b.x, b.y, 0 * b.z, (x0, y0, 0), (x0 + dx, y0 + dy, 0), 2.7, flat=False))


def chassis(m):
    # ---- the long front half: an open channel with a dovetail along the bottom ----
    b = Block((466, -36, -25), (922, 14, 25), 0.72)
    az = np.abs(b.z)
    half = np.interp(b.y, [-31.2, -29.6, -26.6, -25.4, -18.6, 20], [18.4, 19.0, 15.6, 15.6, 21.6, 21.6])
    f = both(both(flat(b, FORE), (az - half) * 0.82, 0.6), -30.6 - b.y, 0.5)
    f = both(f, (az - 21.6) * 0.7071 + (b.y - up(b.x) - 0.0072 * (b.x - 471) - 0.2) * 0.7071, 0.4)
    f = cut(f, both(az - 17.0, np.maximum(-22 - b.y, b.x - 912), 5), 0.6)
    for i in range(22):
        x0 = 482 + 19.67 * i
        f = cut(f, np.maximum(keyslot(b, x0, -10.8, 6.4, 7.0), 12 - az), 0.5)
    for i in range(9):
        q = np.hypot(b.x - 551 - 39.32 * i, b.y + 14.2)
        f = cut(f, np.maximum(q - 2.7, 12 - az), 0.2)
        f = cut(f, np.maximum(q - 5.0, 19.4 - az), 0.3)
    f = cut(f, np.maximum(np.hypot(b.x - 508, b.y + 18.6) - 2.6, 12 - az), 0.3)
    m["coated"].append(skin(b, f, 150000))

    # ---- the middle: narrow around the trigger, wide around the magazine ----
    b = Block((249, -94, -24), (503, 7, 24), 0.62)
    az, d = np.abs(b.z), flat(b, MID)
    y = b.y - up(b.x)
    # where the narrow part turns into the wide one, bent like an arrow
    turn = b.x - np.interp(y, [-82, -58, -48, -36], [369, 379, 379.6, 373])
    shelf = np.interp(b.x, [262, 272, 372, 398, 470], [-33, -29.6, -33.4, -28, -28])
    thin = 13.6 + 2.6 * ramp(-1.2, 2.4, y - shelf)
    wide = np.interp(y, [-84, -61, -60, -45, -44, -36.5, -31.5, -27], [16.4, 21.0, 21.6, 21.6, 21.0, 18.6, 18.6, 21.6])
    k = ramp(-0.6, 7.6, turn)
    half = thin * (1 - k) + wide * k
    half = np.where(b.x < 262, 14.8, half)
    f = both(d, (az - half) * 0.88, 0.8)
    f = both(f, (az - half) * 0.7071 + (d + 1.6) * 0.7071, 0.4)
    f = cut(f, flat(b, HOLE), 1.2)
    for x0 in (392.6, 412.4, 432, 451.8):
        f = cut(f, np.maximum(keyslot(b, x0, up(x0, -53.2), 9.4, 0), 13 - az), 0.5)
    f = cut(f, np.maximum(both(np.abs(b.x - 423.4) - 38.4, az - 11.8, 1), y + 30), 0.5)
    # a bed for the action
    f = cut(f, np.maximum(np.maximum(az - 14.4, 306 - b.x), -16.6 - y), 0.5)
    f = cut(f, np.maximum(np.abs(b.x - 262.4) - 0.4, half - 0.7 - az), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 278, y + 38.6) - 7.0, 10.6 - az), 0.4)
    m["coated"].append(skin(b, f, 90000))
    for w in (1, -1):
        c = Block((269, -45, 8 if w > 0 else -14.6), (287, -24, 14.6 if w > 0 else -8), 0.35)
        q, h = np.hypot(c.x - 278, c.y - up(278, -38.6)), c.z * w
        a = np.arctan2(c.y - up(278, -38.6), c.x - 278)
        m["studs"].append(skin(c, cut(both(q - 6.4, h - 12.8, 0.8), np.maximum(q * np.maximum(np.abs(np.cos(a)), np.maximum(np.abs(np.cos(a - np.pi / 3)), np.abs(np.cos(a + np.pi / 3)))) - 2.6, 9.6 - h), 0.2), 3500))


def stock(m):
    b = Block((58, -94, -17), (226, -10, 17), 0.55)
    az, d = np.abs(b.z), flat(b, STOCK)
    half = 8.6 + 5.0 * np.clip(-d / 7.5, 0, 1)
    half = np.where(b.x > 214, np.maximum(half, 14.0 * ramp(214, 219, b.x)), half)
    half = np.where(b.x < 88, np.maximum(half, 13.2), half)
    f = both(d, (az - half) * 0.84, 0.9)
    f = cut(f, np.hypot(b.x - 184.6, b.y - up(184, -38)) - 3.9, 0.8)
    m["coated"].append(skin(b, f, 60000))
    # the joint a folding hinge can go in place of
    b = Block((217, -50, -17), (254, -12, 17), 0.5)
    az, y = np.abs(b.z), b.y - up(b.x)
    f = both(both(np.abs(b.x - 235.4) - 16.4, np.abs(y + 36.4) - 15.2, 0.8), az - 14.6, 1.6)
    f = cut(f, np.maximum(np.min([np.abs(b.x - x0) - 0.4 for x0 in (228.8, 239.6)], axis=0), 13.6 - az), 0.1)
    f = cut(f, np.maximum(np.maximum(np.hypot((b.x - 219) / 9.4, (y + 37) / 10.6) - 1, 0) * 9 + np.where(np.hypot((b.x - 219) / 9.4, (y + 37) / 10.6) < 1, -1.5, 0), 8.4 - az), 0.6)
    m["coated"].append(skin(b, f, 16000))
    for w in (1, -1):
        m["studs"].append(tube(np.array([(x, up(224, -37), w * 11) for x in (221.6, 222.2, 228.6)]), np.array([3.4, 4.4, 4.4]), 28))
    # two wing shaped clamps on the right
    b = Block((57, -103, 10), (90, -16, 21), 0.4)
    for x0, y0, along in ((72.8, -30.8, True), (76, -84.6, False)):
        u, v = (b.x - x0, b.y - up(x0, y0)) if along else (b.y - up(x0, y0), b.x - x0)
        f = both(both(np.abs(u) - 13.8, np.abs(v) - 4.6 - 1.9 * (u / 13.8) ** 2, 2.4), np.maximum(b.z - 19.4, 11 - b.z), 1.4)
        f = cut(f, np.maximum(both(np.abs(u) - 11.4, np.abs(v) - 3.0 - 1.4 * (u / 13.8) ** 2, 2), 18.6 - b.z), 0.5)
        f = cut(f, np.maximum(np.hypot(u, v) - 2.0, 16 - b.z), 0.3)
        m["knobs"].append(skin(b, f, 5000))
    # a socket for a sling, and the toothed rail under the stock
    b = Block((49, -56, -10), (68, -30, 10), 0.4)
    y = b.y - up(58.6, -47.6)
    f = both(np.minimum(np.hypot(b.x - 58.6, y) - 7.8, both(np.abs(b.x - 54.6) - 4.2, np.abs(y) - 7.8, 0.4)), np.abs(b.z) - 8.8, 0.8)
    m["knobs"].append(skin(b, cut(f, np.hypot(b.x - 58.6, y) - 5.0, 0.5), 6000))
    b = Block((58, -102, -12), (144, -88, 12), 0.45)
    y, az = b.y - up(b.x), np.abs(b.z)
    f = both(both(np.abs(b.x - 101) - 40.4, np.maximum(y + 95.6, -106.2 - y), 0.6), az - np.interp(y, [-106.2, -103, -101, -99, -96], [8.6, 10.6, 10.6, 8, 8]), 0.4)
    f = cut(f, np.maximum(2.6 - np.abs((b.x - 66.6 + 5.005) % 10.01 - 5.005), y + 103.0), 0.25)
    m["knobs"].append(skin(b, f, 14000))


# four layers at the back: rubber, two shells and the slide, then the cheek rest on top
def butt(m):
    b = Block((-4, -131, -24), (26, 6, 24), 0.55)
    y, az = b.y - up(b.x), np.abs(b.z)
    back = np.interp(y, [-134, -122, -100, -60, -30, -12, -2.6], [-1.4, 2, 5.4, 6, 3.6, 5, 8])
    front = np.interp(y, [-131, -110, -50, -3], [24.4, 22.4, 20.6, 22])
    side = lambda w: np.interp(y, [-132, -122, -100, -30, -10, -2], [w - 4, w - 1, w, w, w - 2, w - 7])
    f = both(both(np.maximum(back - b.x, b.x - front), np.maximum(y + 2.6, -129.8 + -0.17 * (24 - b.x) - y), 1.6), az - side(21.4), 3)
    f = cut(f, np.maximum(np.abs((y / 11.2) % 1 - 0.5) * 11.2 - 0.9, b.x - back - 2.2) + 9 * (y < -56), 0.5)
    m["rubber"].append(skin(b, f, 26000))
    b = Block((19, -128, -23), (66, 6, 23), 0.55)
    y, az = b.y - up(b.x), np.abs(b.z)
    one = both(both(np.maximum(21.0 + np.interp(y, [-131, -110, -50, -3], [3.8, 1.8, 0, 1.4]) - b.x, b.x - np.interp(y, [-130, -60, -3], [42, 39, 38.4])), np.maximum(y + 3.4, -130 - y), 1.4), az - side(20.6), 3)
    one = cut(one, np.maximum(np.abs(b.x - np.interp(y, [-130, -60, -3], [33, 31, 30])) - 0.45, side(20.6) - 1.0 - az), 0.2)
    one = cut(one, both(both(np.abs(b.x - 26.4) - 5.2, np.abs(y + 69) - 17.6, 1), 9.6 - az, 1), 0.6)
    two = both(both(np.maximum(np.interp(y, [-130, -60, -3], [43, 40, 39.4]) - b.x, b.x - np.interp(y, [-128, -100, -60, -6], [51, 49, 46.6, 43.4])), np.maximum(y + 5, -128 - y), 1.6), az - side(19.4), 2)
    m["pad"].append(skin(b, np.minimum(one, two), 46000))
    three = both(both(np.maximum(np.interp(y, [-128, -100, -60, -6], [51.6, 49.6, 47.2, 44]) - b.x, b.x - np.interp(y, [-128, -108, -100, -16], [62, 64, 60.2, 60.2])), np.maximum(y + 15.4, -128 - y), 1.4), az - np.interp(y, [-128, -100, -30, -16], [13, 15, 13, 12]), 1.6)
    m["knobs"].append(skin(b, three, 16000))
    # the little wheel you turn to move the pad
    b = Block((20, -82, 8), (33, -48, 22), 0.35)
    y0, a = b.y - up(26.4, -69.4), np.arctan2(b.z - 14, b.x - 26.4)
    q = np.hypot(b.x - 26.4, b.z - 14)
    f = both(q - 4.2 + 0.8 * (np.abs((y0 / 5.2) % 1 - 0.5) > 0.36) + 0.35 * (np.abs((a / np.pi * 6) % 1 - 0.5) < 0.2), np.abs(y0) - 11.6, 0.8)
    m["knobs"].append(pair(skin(b, f, 6000)))
    # cheek rest: one bent plate over a block
    b = Block((41, -8, -24), (186, 22, 24), 0.55)
    y, az = b.y - up(b.x), np.abs(b.z)
    half = np.interp(y, [-12, -4, 2, 7, 10, 12.4], [21, 20.6, 19, 15.6, 11.6, 4])
    f = both(flat(b, CHEEK), (az - half) * 0.8, 1.2)
    f = cut(f, both(az - half + 3.2, y - 6.6, 2), 0.5)
    m["pad"].append(skin(b, f, 36000))
    b = Block((58, -14, -13), (102, 14, 13), 0.5)
    y, az = b.y - up(b.x), np.abs(b.z)
    f = both(both(np.abs(b.x - 79.6) - 19.4, np.maximum(y - 7, -18.6 - y), 0.8), az - 10, 1)
    m["knobs"].append(skin(b, f, 5000))


def action(m):
    b = Block((304, -20, -20), (529, 28, 20), 0.5)
    y, az = b.y - up(b.x), np.abs(b.z)
    # flat sides, slanted in toward the rail
    f = both(both(np.maximum(y - 10.8, -22 - y), az - 17.2, 0.8), (az - 17.2) * 0.86 + (y - 1.6) * 0.5, 0.4)
    f = both(f, np.maximum(341 + 0.35 * np.maximum(y, 0) - b.x, b.x - 526.6), 0.6)
    tail = both(both(np.maximum(y + 12.4, -23 - y), az - 13.8, 0.8), np.maximum(307 - b.x, b.x - 350), 0.6)
    f = np.minimum(f, tail)
    # rail, a hair higher at the back
    top = 24.1 + 0.0058 * (525 - b.x)
    r = both(both(np.maximum(b.y - top, 8 - y), az - np.interp(b.y - top, [-14, -6.4, -5.2, -2.6, 0], [11.4, 8.0, 10.6, 10.6, 8.6]), 0.3), np.maximum(343.4 - b.x, b.x - 526.4), 0.5)
    gap = 2.65 - np.abs((b.x - 366.8 + 5.005) % 10.01 - 5.005)
    gap = np.maximum(gap, np.maximum(349.4 - b.x, b.x - 514))
    r = cut(r, np.maximum(gap, top - 2.9 - b.y), 0.25)
    f = join(f, r, 0.5)
    # the opening on the right and the slot for the handle
    port = both(np.abs(b.x - 427) - 33.2, np.abs(y + 1.6) - 9.4, 2.6)
    f = cut(f, np.maximum(port, 1 - b.z), 0.6)
    f = cut(f, np.maximum(both(np.maximum(340 - b.x, b.x - 363.8), np.maximum(y - 6.4, -16 - y), 2), 4 - b.z), 0.5)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 11.6, 330 - b.x), 0.3)
    m["receiver"].append(skin(b, f, 100000))
    # the bolt: dark steel with long grooves
    b = Block((340, -13, -13), (526, 13, 13), 0.5)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 11.0, np.abs(b.x - 433) - 91, 0.6)
    f = cut(f, np.maximum(np.maximum(np.abs((a + 0.02) / (np.pi / 3) % 1 - 0.5) * 11.4 - 1.5, 9.8 - r), np.abs(b.x - 410) - 36) + 9 * (np.abs(a) > 1.2), 0.3)
    m["steel"].append(skin(b, f, 22000))
    # the block at its back end with the safety on it
    b = Block((305, -14, -16), (345, 14, 18), 0.42)
    y, az = b.y - up(b.x), np.abs(b.z)
    f = both(both(np.abs(b.x - 323.6) - 15.4, np.maximum(y - 6.8, -11.8 - y), 0.8), az - 13, 1.2)
    f = cut(f, np.maximum(both(np.abs(b.x - 331) - 11.4, np.abs(y + 5) - 5.8, 0.6), 8.6 - b.z), 0.4)
    f = cut(f, np.maximum(np.maximum(np.abs(y - 1.2) - 0.5, 316 - b.x), 12 - az), 0.2)
    m["knobs"].append(skin(b, f, 14000))
    f = both(both(np.maximum(319.6 - b.x, b.x - 342.6), np.maximum(y - 0.4, -11 - y), 0.6), np.maximum(b.z - 14.8, 8 - b.z), 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 339) - 2.8, np.abs((b.x / 2.1) % 1 - 0.5) * 2.1 - 0.4), 14.2 - b.z), 0.1)
    m["studs"].append(skin(b, f, 5000))
    # handle: a bent neck and a big round polished knob
    b = Block((320, -34, 6), (366, 6, 56), 0.5)
    way = [(357, 0, 13), (358, -8, 22), (358, -17, 29), (353, -23.6, 35), (341, -31, 42), (331, -36.6, 47)]
    f = None
    for i, (p, q) in enumerate(zip(way[:-1], way[1:])):
        one = rod(b.x, b.y, b.z, p, q, 4.6 - 0.16 * i, 4.44 - 0.16 * i, flat=False)
        f = one if f is None else join(f, one, 1.6)
    f = join(f, both(both(np.abs(b.x - 357) - 5.6, np.abs(b.y + 0.4) - 7, 1), np.abs(b.z - 13) - 5.4, 1), 2)
    m["knobs"].append(skin(b, f, 9000))
    b = Block((316, -52, 32), (346, -22, 62), 0.5)
    m["polished"].append(skin(b, np.sqrt((b.x - 330.6) ** 2 + (b.y + 37.0) ** 2 + (b.z - 47.4) ** 2) - 12.4, 9000))


def rest(m):
    # barrel, with two flats near the end and a knurled cap over the threads
    b = Block((985, -13, -13), (1072, 13, 13), 0.42)
    f = both(np.hypot(b.y, b.z) - np.interp(b.x, [980, 1072], [11.3, 11.1]), np.maximum(986 - b.x, b.x - 1068.6), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - 1024.6) - 12.6, 9.0 - np.abs(b.z)), 0.4)
    m["barrel"].append(skin(b, f, 16000))
    xs = [(524, 13.6), (560, 13.5), (700, 12.4), (860, 11.6), (987, 11.3)]
    m["barrel"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 80))
    b = Block((1067, -13, -13), (1088, 13, 13), 0.3)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 11.2, np.maximum(1069.4 - b.x, b.x - 1085.8), 1.6)
    u, v = a * 11.2 / 1.9, b.x / 1.9
    f = f + 0.35 * np.clip(1 - 5 * np.minimum(np.abs((u + v) % 1 - 0.5), np.abs((u - v) % 1 - 0.5)), 0, 1) * (np.abs(b.x - 1077) < 6.6)
    f = cut(f, np.hypot(b.x - 1078, np.abs(b.y - 7.4)) - 1.9 + 9 * (b.z < 0), 0.3)
    f = cut(f, np.maximum(r - 5.4, 1080 - b.x), 0.5)
    m["barrel"].append(skin(b, f, 26000))
    m["bore"].append(tube(np.array([(1080, 0, 0), (1081.4, 0, 0)]), 5.3, 24))
    # grip
    b = Block((228, -166, -18), (313, -44, 18), 0.48)
    d = flat(b, GRIP)
    y = b.y - up(b.x)
    t = np.clip(-d / 10.0, 0, 1)
    half = np.interp(y, [-168, -158, -120, -95, -70, -52], [16.6, 15.6, 15.2, 14.4, 13.4, 11])
    f = both(d, (np.abs(b.z) - half + half * 0.42 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 1.0)
    p = flat(b, ROUGH)
    noise = np.sin(b.x * 3.0 + 1.7 * np.sin(b.y * 2.2)) * np.sin(b.y * 2.8 + 1.3 * np.sin(b.x * 2.6))
    f = f + (0.9 - 0.55 * np.clip(noise + 0.1, 0, 0.6)) * ramp(0.4, -0.4, p) * (np.abs(b.z) > 5)
    m["grip"].append(skin(b, f, 56000))
    # trigger, magazine and the lever that holds it
    b = Block((332, -86, -5), (351, -52, 5), 0.32)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.4, 1.0), 5000))
    b = Block((384, -99, -14), (463, -56, 14), 0.5)
    f = both(flat(b, MAG), np.abs(b.z) - 11.0, 1.2)
    f = join(f, both(both(np.abs(b.x - 429.6) - 1.7, np.abs(b.y - up(429, -80)) - 9.6, 0.8), np.abs(b.z) - 11.9, 0.4), 0.6)
    m["magazine"].append(skin(b, f, 14000))
    b = Block((371, -96, -7), (381, -68, 7), 0.32)
    m["knobs"].append(skin(b, both(both(np.abs(b.x - 376 - 0.07 * (b.y + 78)) - 1.3, np.abs(b.y + 83) - 10.4, 0.5), np.abs(b.z) - 5.2, 0.6), 2500))


def atx(out):
    m = {k: [] for k in ("coated", "receiver", "barrel", "steel", "polished", "knobs", "studs", "trigger", "grip", "pad", "rubber", "magazine", "bore")}
    for part in (chassis, stock, butt, action, rest):
        part(m)
    write(f"{out}/atx.glb", {k: glue(*v) for k, v in m.items()})


if __name__ == "__main__":
    atx(sys.argv[1])
