# parts to swap on the pistol, the revolver and the pump shotgun, each drawn where it sits on its gun.
# x runs to the muzzle, y up from the middle of the barrel and z to the right, in millimetres. use: python gunparts.py folder [names]
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, write
from sights import Parts, bolt, put, teeth
from solid import Block, Sheet, bevel, both, curve, cut, join, ramp, rounded
from stock import checker, smooth
from wood import grain, walnut

FLAT = (np.eye(3) * 0.001, np.zeros(3))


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


# rubber, one piece, with a pebbled panel. read off hogue's photo
def rubber(m):
    P = lambda *q: [(59.4 + (1458 - u) * 0.19, 9.4 - (v - 198) * 0.195) for u, v in q]
    s = Sheet((-4, -132), (96, -8), 0.1)
    whole = s.outline(curve(P((1412, 330), (1406, 398), (1372, 438), (1332, 456), (1307, 482), (1301, 530), (1303, 580), (1314, 597), (1345, 592), (1385, 582), (1410, 592), (1424, 616), (1426, 650), (1406, 684), (1410, 694), (1436, 712), (1446, 742), (1441, 775), (1423, 797), (1430, 814), (1445, 832), (1450, 872), (1465, 891), (1590, 894), (1710, 893), (1724, 884), (1715, 830), (1690, 690), (1650, 570), (1600, 468), (1560, 408), (1532, 345), (1500, 326)), 500))
    rough = s.outline(curve(P((1500, 480), (1556, 500), (1600, 580), (1640, 700), (1658, 800), (1660, 868), (1480, 872), (1466, 800), (1470, 730), (1450, 640), (1408, 560), (1440, 510)), 260))
    b = Block((2, -130, -19), (92, -10, 19), 0.4)
    d = flat(b, s, whole)
    half = np.interp(b.y, [-126, -105, -84, -66, -50, -36, -17], [16.6, 16.2, 15.6, 15.4, 14.2, 12.4, 10.6])
    f = palm(b, d, half, 11, 0.6)
    # a round emblem spot left plain, and rows of little pebbles
    ring = np.hypot(b.x - 60.4, b.y + 36.6)
    f = cut(f, np.maximum(np.abs(ring - 5.8) - 0.25, 9 - np.abs(b.z)), 0.1)
    row = np.floor(b.y / 1.3)
    u, v = (b.x / 1.6 + 0.5 * (row % 2)) % 1 - 0.5, b.y / 1.3 % 1 - 0.5
    bump = np.clip(1 - (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) * 8, 0, 1) ** 0.6
    f = f + (0.24 - 0.4 * bump) * ramp(0.4, -1.4, flat(b, s, rough)) * (np.abs(b.z) > 7)
    m["rubber"].append(skin(b, f, 110000))


# checkered pau ferro with finger grooves
def pau(path):
    P = lambda *q: [(59.4 + (465 - u) * 0.11, 9.4 - (v - 145) * 0.11) for u, v in q]
    s = Sheet((-4, -132), (96, -8), 0.1)
    whole = s.outline(curve(P((385, 388), (470, 396), (545, 402), (590, 488), (635, 522), (700, 640), (800, 790), (870, 950), (920, 1180), (954, 1286), (942, 1316), (860, 1350), (740, 1362), (600, 1345), (530, 1312), (505, 1280), (488, 1228), (420, 1187), (455, 1130), (453, 1060), (390, 992), (415, 940), (400, 860), (350, 818), (236, 806), (213, 788), (205, 622), (226, 595), (330, 545), (375, 490)), 600))
    cross = s.outline(curve(P((380, 772), (450, 700), (540, 656), (620, 672), (720, 780), (770, 920), (830, 1120), (904, 1306), (800, 1352), (604, 1342), (560, 1200), (530, 1040), (472, 960), (450, 862)), 300))
    b = Block((2, -128, -20), (92, -14, 20), 0.4)
    d = flat(b, s, whole)
    half = np.interp(b.y, [-126, -105, -84, -66, -50, -36, -17], [17.0, 16.6, 16.0, 16.0, 15.0, 13.0, 11.0])
    f = palm(b, d, half, 12, 0.6)

    def look(p, n, side):
        x, y, z = p.T
        # the grain runs down the handle
        c, pore = walnut(-y + 0.35 * x, x, z, 0.35)
        # browner than walnut, close to chocolate
        c = c * np.array([0.50, 1.02, 1.35])
        k = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(k, np.float32), "rough": (0.36 + 0.03 * grain.read(y, x + z, 3.0)).astype(np.float32), "coat": np.zeros(k, np.float32), "height": (-0.015 * pore).astype(np.float32)}
        checker(paint, s.read(cross, x, y), y, x, (np.abs(n[:, 2]) > 0.25) * 1.0, cell=1.3, deep=0.32, dark=0.6)
        return paint
    part = bake(b, f.astype(np.float32), look, 34000, 2048, front=(0.8, 0.9, 1.25))
    part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
    save(path, {"grip": part}, FLAT)


# ---- magpul for the 870 ----
# spots read off magpul's photo of a whole gun, set by the receiver. the pad comes out at the 5 inches they print
U, V = lambda u: 535.6 - (1612 - u) * 0.3315, lambda v: 15 - (v - 122) * 0.3335
at = lambda *q: [(U(u), V(v)) for u, v in q]


def sga(m):
    s = Sheet((8, -176), (356, 14), 0.2)
    whole = s.outline(rounded(at((1090, 140), (1000, 165), (950, 195), (860, 255), (790, 312), (755, 329), (726, 326), (704, 308), (678, 258), (656, 246), (400, 260), (200, 272), (120, 280), (58, 288), (49, 310), (52, 350), (66, 480), (80, 600), (90, 655), (108, 669), (180, 664), (250, 652), (335, 632), (370, 590), (560, 545), (740, 498), (800, 514), (820, 517), (829, 506), (836, 470), (880, 405), (930, 340), (960, 320), (1034, 308), (1090, 305)),
                              [1, 30, 30, 30, 12, 14, 8, 8, 9, 7, 60, 60, 30, 5, 5, 20, 60, 40, 5, 5, 30, 20, 10, 12, 60, 10, 8, 3, 3, 14, 20, 20, 14, 10, 1]))
    front = lambda y: 334 + np.clip(-y, -6, 60) * 0.262
    # the slanted line between the pad and the rest, and the ones between the spacers
    slant = lambda u0, b: b.x - U(u0) - (V(285) - b.y) * 0.105
    b = Block((9, -172, -21), (352, 8, 21), 0.6)
    d, az = flat(b, s, whole), np.abs(b.z)
    x = b.x
    hold = ramp(U(690), U(770), x)
    half = np.interp(x, [10, 60, 200, U(690), U(770), U(870), U(1000)], [19.0, 18.6, 18.0, 17.6, 15.6, 15.4, 16.4])
    deep = 13 - 3 * hold
    f = palm(b, d, half, deep, 0.5)
    # the underside of the back half is cut away at a slant
    low = np.interp(x, [U(250), U(335), U(370), U(560), U(740), U(800)], [V(652), V(632), V(590), V(545), V(498), V(500)])
    f = both(f, (az - 17.6 + 0.85 * np.maximum(low + 13 - b.y, 0) * ramp(U(330), U(380), x) * (1 - hold)) * 0.76, 1.5)
    f = both(f, x - front(b.y) + 0.4, 0.4)
    # the comb is a cover of its own
    seam = b.y - np.interp(x, [U(190), U(676)], [V(357), V(340)])
    f = cut(f, np.maximum(np.maximum(np.abs(seam) - 0.5, half - 1.6 - az), np.maximum(-slant(188, b), x - U(676))), 0.1)
    for u0 in (150, 188):
        f = cut(f, np.maximum(np.abs(slant(u0, b)) - 0.45, np.minimum(half - 1.2 - az, -1.0 - d)), 0.05)
    # the opening for a sling, with a bar across it on both sides
    hole = both(np.maximum(U(296) + 0.10 * (V(400) - b.y) - x, x - U(474)), np.maximum(b.y - V(382) - 0.12 * (x - U(474)), V(502) - 0.10 * (x - U(474)) - b.y), 2)
    f = cut(f, np.maximum(hole, 7.5 + 0.10 * np.abs(x - U(386)) - az), 0.8)
    bar = both(both(np.abs(x - U(386) - 0.08 * (V(440) - b.y)) - 4.4, np.abs(b.y - V(442)) - 22, 1), np.abs(az - 16.2) - 1.5, 0.6)
    f = np.minimum(f, bar)
    # a round plug
    plug = np.hypot(x - U(517), b.y - V(415))
    f = cut(f, np.maximum(np.abs(plug - 7.0) - 0.3, 12 - az), 0.1)
    for u, v, r in ((257, 452, 4.6), (297, 590, 4.4)):
        f = cut(f, np.maximum(np.hypot(x - U(u), b.y - V(v)) - r, 14.6 - az), 0.3)
    # rough panels on the grip and ribs down its front
    rough = s.outline(rounded(at((875, 262), (938, 298), (925, 332), (838, 438), (818, 466), (762, 452), (750, 436), (752, 362), (768, 342)), 5))
    p = flat(b, s, rough)
    r = np.random.default_rng(7)
    spots = r.normal(size=(64, 64)).astype(np.float32)
    from scipy import ndimage
    crumb = ndimage.map_coordinates(spots, [np.broadcast_to(x / 1.7 % 64, p.shape).ravel(), np.broadcast_to(b.y / 1.7 % 64, p.shape).ravel()], order=1, mode="grid-wrap").reshape(p.shape)
    f = cut(f, np.maximum(np.abs(p) - 0.3, 9 - az), 0.15)
    f = f - 0.34 * np.clip(crumb, -0.6, 0.9) * ramp(0, -1.4, p) * (az > 8)
    ribs = np.abs(((b.x - b.y) * 0.707 / 3.2) % 1 - 0.5) * 3.2
    f = f + 0.5 * ramp(0.7, 0.2, ribs) * ramp(-3.6, -1.6, d) * ramp(U(846), U(860), x) * ramp(U(946), U(930), x) * (b.y < V(326)) * (az < 11)
    body = np.maximum(f, -slant(122, b) + 0.2)
    m["poly"].append(skin(b, body, 170000))
    # the rubber pad with lines across the back
    b = Block((9, -172, -22), (U(170) + 6, V(270), 22), 0.4)
    d, az = flat(b, s, whole), np.abs(b.z)
    half = 19.05 - 0.02 * np.abs(b.y + 100)
    f = both(palm(b, d, half, 14, 0.62), slant(122, b) + 0.2, 0.4)
    f = f + 0.6 * ramp(0.9, 0.3, np.abs((b.y / 4.6) % 1 - 0.5) * 4.6) * ramp(-2.4, -0.8, d) * ramp(16, 14, az) * (b.x < 34)
    for y0 in (V(360), V(590)):
        f = cut(f, np.maximum(np.hypot(b.y - y0, b.z) - 3.6, b.x - 40), 0.6)
    m["rubber"].append(skin(b, f, 50000))
    m["screws"] += [bolt(U(u), V(v), w * 15.4, 3.3, w) for u, v in ((257, 452), (297, 590)) for w in (1, -1)]


# the m-lok fore end, open on top so the barrel sits down in it
def moe(m):
    X, Y = lambda u: 602 + (u - 448) * 0.3315, lambda v: 15 - (v - 972) * 0.3335
    P = lambda *q: [(X(u), Y(v)) for u, v in q]
    s = Sheet((596, -74), (822, 4), 0.14)
    whole = s.outline(rounded(P((448, 1220), (448, 1120), (462, 1088), (503, 1030), (516, 1026), (1052, 1026), (1066, 1036), (1078, 1066), (1090, 1110), (1090, 1212), (1064, 1212), (1056, 1196), (1034, 1190), (484, 1190), (468, 1200), (464, 1220)), [1, 3, 5, 3, 3, 4, 4, 5, 5, 1.5, 1.5, 3, 4, 4, 3, 1]))
    b = Block((599, -71, -28), (818, 0, 28), 0.42)
    az, d = np.abs(b.z), flat(b, s, whole)
    wide = np.interp(b.y, [-68, -57, -36, -30, -4], [13.0, 14.6, 23.4, 24.0, 20.6])
    lip = 1.4 * np.maximum(ramp(X(478), X(458), b.x), ramp(X(1058), X(1078), b.x)) * ramp(-24, -32, b.y)
    # steps for the fingers along the lower half
    step = ((b.x - X(530)) / 22.4) % 1
    hold = ramp(-31, -35, b.y) * ramp(X(520), X(530), b.x) * ramp(X(918), X(910), b.x)
    f = both(d, (az - wide - lip + 1.1 * (1 - step) ** 3 * hold) * 0.92, 1.2)
    # hollow for the barrel and the tube
    inside = np.maximum(az - np.interp(b.y, [-46, -38, -30, -4], [11.6, 18.4, 20.6, 17.4]), -46.4 - b.y)
    f = cut(f, inside, 0.8)
    for u0, u1 in ((650, 752), (778, 882), (905, 1007)):
        slot = both(np.abs(b.x - (X(u0) + X(u1)) / 2) - (X(u1) - X(u0)) / 2, np.abs(b.y - Y(1069)) - 3.7, 1.6)
        f = cut(f, np.maximum(slot, 12 - az), 0.4)
    m["poly"].append(skin(b, f, 110000))
    # the two bars reach further forward into this one
    b = Block((586, -24, -17), (650, -12, 17), 0.4)
    m["steel"].append(skin(b, both(both(np.abs(np.abs(b.z) - 13.6) - 1.2, np.abs(b.y + 18) - 3.6, 0.5), np.abs(b.x - 618) - 30), 3000))


PARTS = {"dot507": dot, "python-rubber": rubber, "python-pau": pau, "sga870": sga, "moe870": moe}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        path = f"{sys.argv[1]}/{name}.glb"
        if name == "python-pau":
            pau(path)
            continue
        m = Parts()
        PARTS[name](m)
        write(path, {k: glue(*v) for k, v in m.items()})
