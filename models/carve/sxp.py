# the winchester sxp defender: a black pump shotgun with an 18 inch barrel, a round topped receiver with a red line on each side,
# a plastic stock with rough grip panels and a ribbed fore end. use: python sxp.py folder [names]
import sys
from collections import defaultdict

import numpy as np

import ar
import plain
from benellim4 import lathe, muzzle, span
from plain import glue, tube, write
from solid import Block, both, curve, cut, join, ramp
from sr15 import photo
from stock import screw

# the right side photo is 2.979 pixels a millimetre, off the 38.5 inch length. the 18 inch barrel lands right on it too
X, Y, mm, draw, room, box, pill, dot = photo(43, 90, 2.979)

TUBE = Y(181)
WIDE = 17.0


# the mesh of a part, with the whole gun kept under 900 thousand triangles
def skin(b, f, count):
    return plain.skin(b, f, int(count * 0.9))


# a smooth line through spots on the photo
def line(*spots, n=60):
    return curve([(X(x), Y(y)) for x, y in spots], n, closed=False)


# how far each spot is from a line, looking from the side
def near(b, way):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    out = np.full(x.shape, 99.0)
    for (x0, y0), (x1, y1) in zip(way[:-1], way[1:]):
        dx, dy = x1 - x0, y1 - y0
        s = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        out = np.minimum(out, np.hypot(x - x0 - s * dx, y - y0 - s * dy))
    return out[:, :, None]


# ---- the receiver ----
ROOF = lambda x: np.interp(x, [X(p) for p in (940, 963, 980, 1000, 1030, 1060, 1100, 1140, 1170, 1240, 1594)], [Y(p) for p in (108, 96, 88, 79.4, 68, 60, 52.4, 49, 47.8, 46.8, 43)])
FOLD = lambda x: np.interp(x, [X(p) for p in (940, 969, 1000, 1040, 1080, 1120, 1594)], [Y(p) for p in (150, 134, 117.6, 101, 91.4, 86, 81.4)])


# flat sides that roll over the top. the roll starts at an angle so the fold shows as a clean edge
SHARP = 0.42
LIFT = lambda b: SHARP + (1 - SHARP) * (b.y - FOLD(b.x)) / np.maximum(ROOF(b.x) - FOLD(b.x), 1)
REACH = WIDE / (1 - SHARP ** 2.2) ** (1 / 2.2)


def rolled(b):
    up = np.clip(LIFT(b), 0, 3)
    return np.maximum(((up ** 2.2 + (np.abs(b.z) / REACH) ** 2.2) ** (1 / 2.2) - 1) * 13, np.abs(b.z) - WIDE)


def receiver(m):
    b = room(955, 1608, 38, 244, -20, 20, 0.6)
    az = np.abs(b.z)
    roof = [(x, float(90 - ROOF(X(x)) * 2.979)) for x in np.linspace(963, 1594, 60)]
    d = draw(b, roof + [(1594, 105), (1603, 105), (1603, 239), (1537, 239), (1531, 233), (1530, 226), (1300, 229.4), (1000, 232)], 0.02)
    f = both(d, rolled(b), 0.4)
    # the long thin line down each side
    f = cut(f, np.maximum(pill(b, 1003, 1495, 167.4, 170.4), WIDE - 0.6 - az), 0.15)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(221.6)) - 0.25, WIDE - 0.4 - az), b.x - X(1500)), 0.1)
    # the opening on the right, and the one for loading underneath
    port = draw(b, [(1352, 66.6), (1526, 66.6), (1537, 78), (1537, 126), (1525, 137), (1346, 137), (1330, 127), (1327, 112), (1338, 76)], [4, 4, 4, 4, 4, 4, 5, 6, 4])
    f = cut(f, np.maximum(port, 2 - b.z), 0.6)
    f = cut(f, np.maximum(both(np.maximum(X(1310) - b.x, b.x - X(1522)), az - 12.6, 3), b.y - Y(200)), 0.5)
    # the bright red line sits in a groove right on the fold
    way = line((998.6, 117.4), (1040, 100.6), (1080, 91), (1120.6, 85.6))
    f = cut(f, np.maximum(near(b, way) - 0.95, 10 - az), 0.2)
    m["receiver"].append(skin(b, f, 200000))
    b = room(990, 1128, 78, 124, 11, 18.4, 0.32)
    f = both(near(b, way) - 0.8, rolled(b) - 0.05, 0.3)
    m["orange"].append(ar.pair(skin(b, np.maximum(f, 13.2 - b.z), 9000)))
    # the bolt behind the opening, two flats with a slant between them
    b = room(1318, 1545, 58, 146, 0, 16.6, 0.5)
    r = np.hypot(b.y + 1.0, b.z)
    f = both(both(r - 14.6, np.maximum(X(1320) - b.x, b.x - X(1543)), 0.4), 1 - b.z, 0.2)
    low = Y(np.interp(b.x, [X(p) for p in (1346, 1392, 1540)], [104, 93.6, 92]))
    f = both(f, np.where(b.y < low, b.z - 13.6, b.z - 13.6 + 0.62 * (b.y - low)), 0.5)
    f = cut(f, np.maximum(np.abs(b.y - Y(113)) - 0.3, np.maximum(12.9 - b.z, X(1480) - b.x)), 0.1)
    m["bolt"].append(skin(b, f, 24000))
    # the lifter that closes the bottom
    b = room(1304, 1526, 196, 236, -12.4, 12.4, 0.5)
    f = both(box(b, 1310, 1520, 212, 225.4, 0.5), np.abs(b.z) - 11.4, 0.6)
    f = join(f, both(draw(b, [(1460, 222), (1512, 222), (1512, 233), (1504, 233)], [0.4, 0.4, 0.4, 1]), np.abs(b.z) - 6, 0.4), 0.2)
    m["steel"].append(skin(b, f, 9000))
    # a pin with a dimple on both sides
    b = room(1068, 1094, 195, 221, 14, 18.4, 0.22)
    q = dot(b, 1081.4, 208)
    f = both(q - 3.0, np.maximum(b.z - WIDE - 0.3, 15 - b.z), 0.4)
    f = cut(f, np.maximum(np.abs(q - 1.9) - 0.25, WIDE - 0.2 - b.z), 0.1)
    f = cut(f, np.sqrt(q ** 2 + (b.z - WIDE - 0.6) ** 2) - 1.3, 0.2)
    m["studs"].append(ar.pair(skin(b, f, 3000)))


def trigger(m):
    b = room(994, 1304, 222, 342, -14, 14, 0.5)
    az = np.abs(b.z)
    d = draw(b, [(1000, 226), (1297, 226), (1297.6, 238.6), (1286, 240), (1228, 272), (1217, 283), (1196, 321), (1184, 333), (1166, 336), (1150, 334), (1062, 315), (1046, 302), (1031, 259), (1024, 245), (1012, 240.6), (1001, 240.4)],
             [0.4, 0.4, 0.4, 1, 3, 5, 6, 7, 6, 5, 6, 7, 6, 4, 2, 0.4])
    half = np.interp(b.y, [Y(330), Y(300), Y(262), Y(244), Y(236)], [7.6, 5.6, 5.8, 8.0, 12.6])
    f = both(d, (az - half) * 0.94, 0.8)
    hole = draw(b, [(1063, 239), (1172, 239), (1179, 243), (1194.6, 276), (1194.6, 287), (1181, 314), (1168, 321.4), (1152, 320), (1068, 302.6), (1058, 291), (1051.6, 273)], [0.6, 2, 3, 3, 3, 4, 4, 4, 4, 4, 5])
    f = cut(f, hole, 0.9)
    # thinner web in the front corner with a slanted step
    f = cut(f, np.maximum(draw(b, [(1246, 243), (1290, 243), (1226, 282), (1222, 270)], [1, 1, 1, 1]), 4.4 - az), 0.3)
    f = cut(f, np.maximum(np.maximum(X(1068) - b.x, b.x - X(1168)), np.maximum(az - 4, Y(246) - b.y)), 0.3)
    m["guard"].append(skin(b, f, 56000))
    # the big slotted pin
    for w in (1, -1):
        m["studs"].append(screw((X(1210), Y(248.6), w * 8.6), 4.6, w, 1.5, 1.0))
    b = room(1062, 1168, 228, 302, -5, 5, 0.26)
    d = draw(b, [(1080, 232), (1158, 232), (1158, 239.4), (1112, 246), (1094, 250.6), (1083, 262), (1078.6, 280), (1078, 297), (1074, 298), (1069.6, 282), (1070.6, 262), (1076, 246)], [1, 0.4, 0.4, 6, 5, 6, 8, 0.7, 0.7, 8, 8, 5])
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 3.3, 1.0), 13000))
    # the button behind the trigger that locks it, it stands out on the left
    b = room(1018, 1050, 228, 260, -13, 11, 0.26)
    q = dot(b, 1033, 244.6)
    f = both(q - 3.2, np.maximum(-b.z - 11.4, b.z - 3.0), 0.6)
    f = cut(f, np.sqrt(q ** 2 + (b.z + 12.6) ** 2) - 2.4, 0.2)
    f = join(f, both(q - 4.4, np.maximum(-b.z - 8.4, b.z - 3.0), 0.5), 0.2)
    m["knobs"].append(skin(b, f, 7000))


# ---- barrel, the tube under it and everything that hangs on them ----
def barrel(m):
    xs = [(1590, 14.7), (1644, 14.7), (1648, 14.2), (1652, 13.1), (1760, 12.4), (1900, 11.6), (2060, 11.05), (2200, 10.85), (2940, 10.85)]
    m["barrel"].append(tube(np.array([(X(x), 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 112))
    muzzle(m, X(2939), X(2956), 10.85, 9.2)
    m["barrel"].append(tube(np.array([(X(1598), TUBE, 0), (X(2700), TUBE, 0)]), 12.1, 96))
    m["barrel"].append(lathe([(X(1600), 13.0), (X(1609), 13.0), (X(1609.5), 12.1)], TUBE, 96))
    # the two bars that slide with the fore end, taller toward the front
    b = room(1590, 1945, 128, 172, 9, 17, 0.4)
    low = np.where(b.x < X(1694), Y(155), Y(164))
    f = both(both(np.abs(b.z - 13.6) - 1.4, np.maximum(b.y - Y(134.6), low - b.y), 0.3), np.maximum(X(1592) - b.x, b.x - X(1940)), 0.3)
    m["steel"].append(ar.pair(skin(b, f, 7000)))
    # the ring that ties the barrel to the tube, its back edge cut on a slant
    b = room(2586, 2692, 96, 232, -17, 17, 0.45)
    az = np.abs(b.z)
    side = draw(b, [(2592, 100), (2684, 100), (2686, 227), (2652, 227), (2646, 215), (2620, 147), (2616, 133.6), (2598, 133.6), (2592, 124)], [0.4, 0.4, 0.4, 1, 2, 5, 3, 1, 1])
    ring = np.hypot(b.y - TUBE, b.z) - 15.3
    neck = both(az - np.interp(b.y, [TUBE, Y(150), Y(122), 0], [15.3, 11.6, 9.4, 9.4]), np.maximum(TUBE - b.y, b.y), 0.4)
    f = both(join(ring, neck, 2), side, 0.5)
    f = cut(f, np.hypot(b.y, b.z) - 10.6, 0.1)
    m["barrel"].append(skin(b, f, 34000))
    # the cap: twelve scooped flutes, a cone and a stem with a hole for a sling
    b = room(2684, 2752, 132, 230, -16.4, 16.4, 0.32)
    r, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.z, b.y - TUBE)
    size = np.interp(b.x, [X(p) for p in (2686, 2690, 2700, 2742, 2748)], [14.8, 14.8, 14.7, 13.6, 12.4])
    f = both((r - size) * 0.96, np.maximum(X(2686.4) - b.x, b.x - X(2748)), 0.5)
    t = ((a / (np.pi / 6) + 0.5) % 1 - 0.5) * np.pi / 6
    groove = np.hypot(r * np.sin(t), np.maximum(X(2706) - b.x, 0)) - 2.0
    f = cut(f, np.maximum(groove, size - 0.9 - r * np.cos(t)), 0.35)
    f = cut(f, np.maximum(np.abs(b.x - X(2689)) - 0.25, 14.4 - r), 0.1)
    m["shroud"].append(skin(b, f, 44000))
    b = room(2742, 2780, 160, 202, -6, 6, 0.28)
    r = np.hypot(b.y - TUBE, b.z)
    f = both(r - np.interp(b.x, [X(2752), X(2753)], [5.0, 4.2]), b.x - X(2775), 1.0)
    f = cut(f, np.hypot(b.x - X(2764), b.z) - 1.4, 0.3)
    m["steel"].append(skin(b, f, 9000))
    # brass bead
    b = Block((X(2920) - 3, 10, -3), (X(2920) + 3, 15, 3), 0.16)
    f = join(np.sqrt((b.x - X(2920)) ** 2 + (b.y - 12.9) ** 2 + b.z ** 2) - 1.35, both(np.hypot(b.x - X(2920), b.z) - 1.0, np.abs(b.y - 11.4) - 1, 0.1), 0.3)
    m["brass"].append(skin(b, f, 2600))


def body(m):
    receiver(m)
    trigger(m)
    barrel(m)


# ---- the fore end: a plain cuff, fifteen sharp ribs, then a nose that narrows to a collar ----
def forend(m):
    b = room(1922, 2420, 118, 258, -25.4, 25.4, 0.62)
    x = (b.x - X(0)) * 2.979
    pitch = 18.5
    n = (x - 2014) / pitch
    wave = np.abs(n % 1 - 0.5) * 2
    rib = 2.7 * (1 - wave) ** 1.15 * (n > 0) * (n < 15)
    size = np.interp(x, [1928, 1932, 2010, 2296, 2384, 2384.5, 2388, 2411, 2414], [22.6, 23.4, 23.4, 23.0, 23.0, 15.6, 15.9, 15.7, 15.0])
    size = size - 5.8 * np.clip((x - 2296) / 88, 0, 1) ** 2.1 * (x < 2384.2)
    y = b.y - TUBE
    rho = (np.abs(y) ** 2.35 + np.abs(b.z / 0.99) ** 2.35) ** (1 / 2.35)
    f = both((rho - size + rib) * 0.72, np.maximum(1928 - x, x - 2414) * mm, 0.6)
    # flat on top either side of the barrel
    f = both(f, b.y - Y(np.interp(x, [1928, 2300, 2384], [133, 128, 133])), 0.8)
    # a thin seam before the collar and a small notch in the collar
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(163)) - 1.0, X(2407) - b.x), 14.4 - rho), 0.2)
    # room for the barrel, the tube and the bars
    f = cut(f, np.hypot(np.minimum(b.y, 0), b.z) - 12.9, 0.4)
    f = cut(f, np.hypot(y, b.z) - 12.4, 0.2)
    m["poly"].append(skin(b, f, 170000))


# ---- the stock ----
_top = [(113, 183.4), (190, 181), (280, 178), (450, 173), (610, 168), (725, 165), (742, 166.6), (768, 174), (786, 175.4), (806, 172), (860, 150), (903, 129), (963, 96)]
_low = [(1001, 241), (960, 251.6), (920, 265.6), (890, 283), (865, 306), (846, 333), (835, 358), (828, 385), (824.6, 410)]
_heel = [(660, 352), (330, 459), (134, 525), (108, 531.6), (86, 536), (73, 529), (66, 510), (65, 440), (62, 370), (54, 310), (44.6, 256), (43, 226), (51, 204), (72, 188), (92, 184.6)]
SEAM = [(113, 178), (109, 215), (112, 360), (121, 440), (134, 532)]
WIDEAT = lambda x: np.interp(x, [X(p) for p in (43, 110, 300, 500, 650, 760, 860, 950, 1000)], [18.6, 20.0, 20.4, 19.0, 17.8, 16.4, 16.2, 16.8, WIDE])


def outline(b, loose=False):
    # the loose one runs on past the receiver so only the outside edges roll over
    tip = [(1300, 40), (1300, 160)] if loose else [(973, 91.6), (1007, 240)]
    top = [(p[0], p[1]) for p in curve(_top, 90, closed=False)]
    low = [(p[0], p[1]) for p in curve(_low, 60, closed=False)]
    back = _heel[:3] + [(p[0], p[1]) for p in curve(_heel[2:], 70, closed=False)][1:]
    return draw(b, top + tip + low + [(821, 420), (808, 420), (780, 410.6), (740, 393), (700, 374)] + back, 0.02)


def stockhalf(b, d):
    # it steps in behind the wrist where the thumb goes, along a curved edge
    edge = X(np.interp(b.y, [Y(p) for p in (400, 352, 300, 240, 210, 190, 176)], [640, 662, 676, 682, 694, 712, 760]))
    wide = WIDEAT(b.x) - 1.5 * ramp(edge - 2, edge + 16, b.x) * ramp(X(900), X(820), b.x)
    return wide * np.sqrt(np.clip(1 - (1 - np.clip(-d / 13.5, 0, 1)) ** 2.3, 0.0004, 1))


def stock(m):
    b = room(38, 1006, 92, 540, -21.4, 21.4, 0.62)
    az = np.abs(b.z)
    tight, loose = outline(b), outline(b, True)
    half = stockhalf(b, loose)
    # near the receiver it takes on the receiver's own shape
    k = ramp(X(900), X(985), b.x)
    up = np.clip(LIFT(b), 0, 1)
    half = half * (1 - k) + np.minimum(half + 4, np.minimum(WIDE, REACH * np.maximum(1 - up ** 2.2, 0.0004) ** (1 / 2.2))) * k
    f = both(tight, (az - half) * 0.8, 0.8)
    f = np.maximum(f, b.x - X(963) - (Y(96) - b.y) * (37 / 136) - 0.4)
    # fine seams: the comb piece, the long crossing lines and the curve by the pad
    lines = [line((113, 221), (190, 214.6), (224, 211), (244, 203), (257, 190), (268, 176)), line((131, 222), (130, 280), (140, 340), (160, 420), (201, 504)), line((903, 126), (914, 144), (934, 148.6), (954, 142.6), (970, 133))]
    f = cut(f, np.maximum(np.min([near(b, l) for l in lines], axis=0) - 0.4, -0.7 - f), 0.2)
    for l, w in ((line((266, 190), (460, 272), (660, 352)), 0.55), (line((145, 235), (325, 217.6)), 0.4), (line((180, 405), (330, 342), (474, 282)), 0.6)):
        f = cut(f, np.maximum(near(b, l) - w, -0.6 - f), 0.35)
    # the rough grip panels, sunk in a little with a clean edge
    p = draw(b, [(703, 330), (708, 316), (730, 290), (762, 264), (800, 240), (880, 202), (930, 184), (985, 174), (998, 223), (960, 231), (920, 242), (880, 262), (850, 286), (826, 316), (808, 346), (789, 396), (760, 380), (726, 357), (706, 343)],
             [4, 3, 10, 14, 20, 20, 14, 0.5, 0.5, 10, 14, 16, 16, 16, 12, 1.6, 10, 10, 4])
    noise = np.sin(b.x * 2.6 + 1.3 * np.sin(b.y * 1.4)) * np.sin(b.y * 2.5 + 1.2 * np.sin(b.x * 1.2 + 0.7))
    f = f + (az > 4) * (0.75 * ramp(0.35, -0.25, p) - 0.4 * np.clip(noise + 0.2, 0, 0.8) * ramp(-0.6, -1.2, p))
    f = cut(f, np.maximum(dot(b, 717, 332.4) - 3.4, 11 - az), 0.2)
    # a raised rim along the grip's bottom edge
    f = cut(f, np.maximum(near(b, line((660, 340), (700, 361), (740, 381), (786, 400), (826, 409))) - 0.35, -0.6 - f), 0.2)
    seam = X(np.interp(b.y, [Y(y) for _, y in reversed(SEAM)], [x for x, _ in reversed(SEAM)])) - b.x
    m["poly"].append(skin(b, np.minimum(both(f, seam + 0.2, 0.25), np.maximum(f + 0.9, np.abs(seam) - 2)), 210000))
    # the small round badges
    c = room(704, 730, 319, 346, 8, 19, 0.3)
    top = float(stockhalf(c, outline(c, True))[c.shape[0] // 2, c.shape[1] // 2, 0])
    q = dot(c, 717, 332.4)
    m["bead"].append(ar.pair(skin(c, both(q - 3.1, np.abs(c.z - top + 1.5) - 1.1, 0.3), 2600)))
    pad(m)
    # sling loop underneath
    b = room(284, 342, 440, 490, -6, 6, 0.32)
    d = draw(b, [(288, 470), (300, 452), (338, 452), (334, 460), (324, 478), (312, 485), (302, 482)], [1, 1, 1, 2, 3, 3.4, 3])
    f = both(d, np.abs(b.z) - 3.4, 0.7)
    m["poly"].append(skin(b, cut(f, dot(b, 311, 471) - 2.0, 0.4), 8000))


# the rubber pad, with slits cut into each side
def pad(m):
    b = room(38, 142, 176, 542, -21.4, 21.4, 0.55)
    az = np.abs(b.z)
    d = outline(b)
    f = both(d, (az - stockhalf(b, outline(b, True))) * 0.8, 1.6)
    seam = X(np.interp(b.y, [Y(y) for _, y in reversed(SEAM)], [x for x, _ in reversed(SEAM)]))
    f = both(f, b.x - seam + 0.15, 0.3)
    # the raised ring near the back face
    f = cut(f, np.maximum(near(b, line((72, 188), (62, 212), (60, 250), (70, 330), (76, 420), (76, 500), (90, 533))) - 0.45, -0.7 - f), 0.25)
    for x0, y0, x1, y1 in ((60, 226, 92, 243), (66, 309, 92, 322), (74, 390, 97, 398), (74, 452, 104, 467), (76, 512, 97, 525)):
        u = np.clip((b.x - X(x0)) / (X(x1) - X(x0)), 0, 1)
        mid = Y(y0) + (Y(y1) - Y(y0)) * u
        f = cut(f, np.maximum(np.maximum(np.abs(b.y - mid) - 1.7 * (1 - u) - 0.1, np.maximum(X(x0) - b.x, b.x - X(x1))), -1.5 - f), 0.2)
    m["pad"].append(skin(b, f, 56000))


PARTS = {"sxp-body": body, "sxp-stock": stock, "sxp-forend": forend}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
