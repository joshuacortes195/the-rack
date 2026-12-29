# the fn ps90: a tan shell with two finger holes, a black frame on top with the rail over it, a long see through magazine lying
# along the top and a slotted muzzle. both sides match. use: python ps90.py folder [names]
import sys
from collections import defaultdict

import numpy as np

import ar
import plain
from plain import glue, tube, write
from solid import Block, both, curve, cut, join, ramp
from sr15 import disc, photo

# the right side photo is 2.585 pixels a millimetre, off the length and the notches on the rail
X, Y, mm, draw, room, box, pill, dot = photo(4, 244, 2.585)


# the mesh of a part, with the whole gun kept under 900 thousand triangles
def skin(b, f, count):
    return plain.skin(b, f, int(count * 0.8))


# two faces with a true round edge between them, r can change along the way
def soft(a, c, r):
    return np.hypot(np.maximum(a + r, 0), np.maximum(c + r, 0)) + np.minimum(np.maximum(a, c) + r, 0) - r


# a step up or down along the photo, in photo pixels
def along(b, px, vals):
    return np.interp(b.x, [X(p) for p in px], vals)


def down(b, px, vals):
    return np.interp(-b.y, [-Y(p) for p in px], vals)


# ---- the tan shell ----
# corners stay as drawn, bend() runs a smooth curve through its spots
bend = lambda *p: [tuple(q) for q in curve(p, 10 * len(p), closed=False)]
OUT = [(-60, 146), (396, 146), (408, 149), (415, 158), (416, 208), (746, 208), (750, 216), (750, 226), (757, 239), (768, 245), (841, 245), (841, 277), (1186, 277), (1205, 306), (1196, 407), (1172, 407), (1164, 398)]
OUT += bend((1164, 374), (1156, 357), (1140, 349.4), (1112, 349), (1093, 356), (1083, 373), (1080, 402), (1069, 438), (1045, 470), (1008, 494), (960, 506), (930, 507.6))
OUT += [(884, 507.6), (877, 500), (879, 489)] + bend((892.6, 440), (888, 427), (875, 416), (858, 412)) + bend((838, 412), (818, 418.6), (801, 436), (771, 460), (731, 481), (688, 497), (640, 506), (600, 508))
OUT += [(534, 508), (524, 495), (368, 447.6), (346, 447), (340, 455), (-60, 455)]
THUMB = bend((676, 297), (701, 304), (715, 324), (716, 346), (706, 366), (686, 380)) + bend((640, 402), (613, 413), (590, 416), (564, 409), (544, 390), (534, 364), (534, 340), (543, 318), (563, 303), (594, 297))
FRONT = bend((940, 297), (962, 302), (974, 312), (980, 321), (992, 328), (1003, 341), (1006.4, 360), (1002, 378), (990, 392), (972, 400.6), (955, 402), (940, 397), (928, 386), (921, 378)) + [(921, 392.6), (857.6, 392.6)]
FRONT += bend((857.6, 374), (847, 363), (840.6, 345), (842, 328), (850, 314), (864, 303), (884, 297))


# how wide the shell is on each side: full up top, slimmer under the long crease, out again around the grip
def girth(b):
    out = np.maximum(ramp(Y(291), Y(304), b.y), ramp(X(836), X(858), b.x))
    low = 21.4 + 2.6 * ramp(X(354), X(368), b.x) * out
    k = ramp(Y(274), Y(294), b.y)
    top = 25.6 - 1.2 * ramp(X(843), X(858), b.x)
    return top * (1 - k) + np.minimum(low, top) * k


def shell(m):
    b = room(20, 1210, 142, 512, -27, 27, 0.8)
    az = np.abs(b.z)
    out = draw(b, OUT, 1.0)
    holes = np.minimum(draw(b, THUMB, 1.0), draw(b, FRONT, 0.5))
    half = girth(b)
    # soft molded edges down low and along the back, crisp ones where the frame sits
    r = 8.0 - 6.6 * ramp(Y(300), Y(284), b.y) * ramp(X(400), X(425), b.x)
    r = np.minimum(r, 8.0 - 5.6 * ramp(X(1120), X(1170), b.x))
    f = soft(out, (az - half) * 0.94, r)
    f = soft(f, -holes, np.minimum(6.4, 2 + 4.4 * ramp(Y(296), Y(312), b.y)))
    f = np.maximum(f, X(25) - b.x)
    # the sunk box where the magazine locks in, and the deeper hole the latch sits in
    f = cut(f, np.maximum(box(b, 342.6, 484, 161, 238.6, 1.0), 24.0 - az), 0.4)
    f = cut(f, np.maximum(box(b, 345, 430, 171, 210, 0.8), 13.5 - az), 0.4)
    # a round boss beside it
    f = join(f, both(both(np.abs(b.x - X(449)) - 11.8, az - 25.5, 5.0), np.maximum(b.y - Y(211), Y(242) - b.y), 0.6), 0.5)
    # sling slot near the toe
    f = cut(f, np.maximum(pill(b, 58.6, 130, 436, 444.4), 8 - az), 0.4)
    # sockets for the screws and one tiny hole
    for x, y in SCREWS:
        f = cut(f, np.maximum(dot(b, x, y) - 3.5, seat(x, y) - 1.6 - az), 0.25)
    f = cut(f, np.maximum(dot(b, 502, 322) - 1.3, 15 - az), 0.2)
    # room inside for the trigger
    f = cut(f, np.maximum(box(b, 836, 932, 280, 372, 1), az - 9.4), 0.3)
    # a fine seam where the two halves meet
    f = cut(f, np.maximum(az - 0.25, np.abs(out) - 0.4), 0.1)
    m["coated"].append(skin(b, f, 330000))
    for x, y in SCREWS:
        z = seat(x, y) - 0.5
        c = Block((X(x) - 4, Y(y) - 4, z - 2), (X(x) + 4, Y(y) + 4, z + 1.2), 0.22)
        q, a, h = dot(c, x, y), np.arctan2(c.y - Y(y), c.x - X(x)), c.z - z
        s = both(q - 3.25, np.abs(h + 0.6) - 1.2, 0.35)
        s = cut(s, np.maximum(q * np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 1.35, -0.9 - h), 0.12)
        m["screws"].append(ar.pair(skin(c, s, 2400)))


SCREWS = [(52, 222), (212, 207.4), (141, 425), (336, 404), (556, 457), (711, 444), (767, 322), (960, 457.4), (1067, 321), (1193, 323)]


# how far out the shell is where a screw goes in
def seat(x, y):
    p = SPOT(x, y)
    return float(girth(p)[0, 0, 0]) - (0.5 if y in (425, 457, 457.4) else 0)


class SPOT:
    def __init__(self, x, y):
        self.x, self.y = np.full((1, 1, 1), X(x)), np.full((1, 1, 1), Y(y))


# the rubber on the back, with a hook on top
def pad(m):
    b = room(0, 50, 140, 460, -27, 27, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(6, 150), (10, 145), (28, 143.6), (45, 143.6), (42, 152), (39.6, 161), (35.6, 161), (34, 151), (30, 156), (27, 180), (27, 420), (30, 448), (36, 451.6), (46, 452), (46, 455.6), (14, 455.6), (6, 450), (7, 432), (12, 372), (14, 300), (12, 250), (8, 200)],
             [2, 2, 3, 0.4, 2, 0.6, 0.6, 2, 2, 8, 8, 2, 1, 0.3, 0.3, 2, 2, 6, 20, 20, 20, 20])
    wide = 25.6 - 3.6 * ramp(Y(274), Y(294), b.y) + 0.35
    tall = both(b.y - Y(143.6), Y(455.6) - b.y, 0)
    f = soft(d, (az - wide) * 0.95, 1.6)
    f = np.maximum(f, soft(tall, az - wide, 8.0))
    # two thin lines all the way round
    for x in (18.6, 23.4):
        f = cut(f, np.maximum(np.abs(b.x - X(x) - 0.5 * np.sin((b.y + 20) / 40)) - 0.3, -0.5 - f), 0.1)
    m["rubber"].append(skin(b, f, 34000))


# the latch that lets the magazine out
def latch(m):
    b = room(370, 420, 166, 212, -26, 26, 0.45)
    az = np.abs(b.z)
    f = both(draw(b, [(374, 175), (380, 172), (415, 172), (415, 206), (408, 207), (374, 206)], [1, 1.4, 0.5, 0.5, 1, 1]), az - 23.4, 0.6)
    f = f + 0.35 * (np.abs(((b.x - X(407)) / 1.3) % 1 - 0.5) < 0.24) * (b.x > X(404)) * (az > 21)
    f = cut(f, np.maximum(np.abs(b.y - Y(177.6)) - 0.3, 22.8 - az), 0.1)
    m["button"].append(skin(b, f, 12000))


def stock(m):
    shell(m)
    pad(m)


# ---- the black frame ----
def frame(m):
    b = room(744, 1210, 34, 280, -29, 29, 0.7)
    az = np.abs(b.z)
    d = draw(b, [(812, 36), (900, 36), (960, 47), (1015, 57), (1104, 57), (1136, 38), (1166, 38), (1186, 47), (1194, 62), (1201, 112), (1204, 160), (1203, 223), (1186, 224), (1186, 276), (842, 276), (842, 244.6), (768, 244.6), (757, 238), (750, 225), (750, 196), (757, 152), (782, 98)],
             [1.4, 6, 10, 6, 1, 1, 1, 2, 5, 20, 20, 0.6, 0.4, 0.4, 0.3, 0.3, 4, 8, 12, 60, 60, 60])
    # the back leg spreads out to go around the magazine, the front block stays slimmer
    leg = down(b, [36, 92, 98, 116, 150, 206, 214], [12.6, 14.0, 15.4, 24.6, 26.2, 26.2, 27.0])
    beam = down(b, [36, 70, 120, 150, 206], [11.6, 12.6, 14.6, 20.6, 22.4])
    front = down(b, [36, 100, 156, 276], [15.4, 17.4, 21.6, 22.8])
    k, q = ramp(X(862), X(905), b.x - 0.25 * (Y(100) - b.y)), ramp(X(1096), X(1112), b.x)
    half = (leg * (1 - k) + beam * k) * (1 - q) + front * q
    f = both(d, (az - half) * 0.82, 0.8)
    # the big opening the magazine lies in
    gap = draw(b, [(872, 120), (884, 109), (906, 105), (1058, 133), (1108, 131), (1116, 137), (1118, 214), (1109, 225), (1080, 225), (1058, 209), (842, 208), (846, 182), (858, 146)], [2, 5, 8, 4, 2, 3, 3, 4, 4, 2, 0.4, 5, 10])
    f = cut(f, gap, 0.7)
    # and the leg is hollow so it slides through
    f = cut(f, both(box(b, 730, 1118, 141, 208, 0.4), az - 23.0, 1.0), 0.3)
    # the window up high in the leg, with a sloped roof
    f = cut(f, draw(b, [(816, 70), (892, 70), (892, 92), (804, 92)], [1, 1.4, 1.4, 1.4]), 0.4)
    f = cut(f, np.maximum(draw(b, [(816, 51), (889, 51), (894, 56), (894, 91), (889, 95), (803, 95), (799, 90)], [2, 2, 2, 2, 2, 2, 2]), 7.6 - az), 0.4)
    # two holes right through and a fine seam up the beam
    for x, y, r in ((921.4, 83, 2.4), (1082, 84, 2.5)):
        f = cut(f, dot(b, x, y) - r, 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - X(926)) - 0.25, np.maximum(b.y - Y(42), Y(113) - b.y)), 10.6 - az), 0.1)
    # flat shelf under the magazine, a step in it, and the square pocket in the front
    f = cut(f, np.maximum(box(b, 924, 1070, 209, 226, 0.4), 21.4 - az), 0.2)
    f = cut(f, np.maximum(box(b, 1128, 1199, 156, 208, 2.4), 15.4 - az), 0.6)
    f = join(f, both(np.maximum(box(b, 1124.6, 1201, 152.6, 211.6, 2.8), -box(b, 1128, 1199, 156, 208, 2.4)), az - 22.3, 0.4), 0.2)
    # the soft bump behind the front edge
    f = join(f, both(rodlike(b, (1184, 80), (1178, 98), 3.4), az - 18.6, 1.6), 1.2)
    # the round socket on the right, a plain boss with a screw on the left
    ring = dot(b, 1141.4, 76)
    f = join(f, both(ring - 11.6, az - 19.0, 0.8), 0.6)
    f = join(f, both(np.abs(ring - 10.0) - 0.9, np.maximum(b.z - 20.0, 8 - b.z), 0.4), 0.2)
    f = cut(f, np.maximum(ring - 8.6, 6 - b.z), 0.5)
    # a groove along the bottom that the handle runs in
    f = cut(f, np.maximum(box(b, 836, 1112, 245, 279, 0.2), 20.0 - az), 0.2)
    m["hard"].append(skin(b, f, 200000))
    # steps down inside the socket
    m["bore"].append(disc(X(1141.4), Y(76), 7.0, 5.0))
    b = room(1114, 1170, 48, 104, 4, 17, 0.35)
    q = dot(b, 1141.4, 76)
    f = both(both(q - 8.6, np.interp(b.z, [6, 11, 11.1, 14.6, 14.7], [4.8, 4.8, 6.4, 6.4, 7.4]) - q, 0.2), np.abs(b.z - 10.6) - 5.2, 0.3)
    m["hard"].append(skin(b, f, 9000))
    m["screws"].append(stud(X(1141.4), Y(76), -19.4, -1, 2.0, 0.9))


# a stadium between two spots on the photo
def rodlike(b, p, q, r):
    ax, ay, bx, by = X(p[0]), Y(p[1]), X(q[0]), Y(q[1])
    s = np.clip(((b.x - ax) * (bx - ax) + (b.y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    return np.hypot(b.x - ax - s * (bx - ax), b.y - ay - s * (by - ay)) - r


# a round head with a small socket
def stud(x, y, z, way, r, hole):
    b = Block((x - r - 0.8, y - r - 0.8, z - 2.5), (x + r + 0.8, y + r + 0.8, z + 2.5), 0.22)
    q, h = np.hypot(b.x - x, b.y - y), (b.z - z) * way
    return skin(b, cut(both(q - r, np.abs(h) - 1.0, 0.35), np.maximum(q - hole, 0.1 - h), 0.15), 1800)


# the grey cover along the side and the ring you pull, the same on both sides
def handle(m):
    b = room(838, 1062, 242, 280, 14, 26, 0.45)
    f = both(box(b, 843, 1058, 246, 275, 0.4), np.abs(b.z - 19.6) - np.interp(b.y, [Y(275), Y(264), Y(254), Y(246)], [3.2, 4.2, 4.2, 3.2]), 0.4)
    m["action"].append(ar.pair(skin(b, f, 12000)))
    b = room(1052, 1130, 232, 292, 14, 36, 0.4)
    out = join(box(b, 1057.6, 1080, 243.4, 281, 0.8), dot(b, 1099.6, 262.4) - 9.8, 4.0)
    inner = join(dot(b, 1097, 262.4) - 6.2, box(b, 1068, 1094, 256.4, 268.4, 1.0), 3.0)
    f = both(out, np.maximum(b.z - along(b, [1056, 1076, 1090, 1126], [25.0, 27.0, 30.4, 32.0]), 18 - b.z), 1.0)
    f = cut(f, np.maximum(inner, 23.6 - b.z), 0.6)
    f = cut(f, np.maximum(dot(b, 1073.6, 261.6) - 2.3, 22 - b.z), 0.3)
    m["knobs"].append(ar.pair(skin(b, f, 24000)))


def firing(m):
    # the wide trigger with a curved front
    b = room(836, 936, 284, 382, -11, 11, 0.45)
    d = draw(b, [(841, 344), (842, 326), (851, 312), (866, 300), (886, 290), (934, 290), (934, 298), (916, 304), (903, 317), (897, 334), (897, 352), (902, 376), (866, 378), (850, 368)], [5, 6, 5, 5, 2, 0.5, 0.5, 6, 6, 8, 8, 1, 1, 4])
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 8.6, 1.2), 22000))
    # the flat round dial under it
    b = room(852, 926, 370, 398, -14, 14, 0.35)
    r, a = np.hypot(b.x - X(888), b.z), np.arctan2(b.z, b.x - X(888))
    teeth = 0.45 * (np.cos(a * 34) > 0) * (np.abs(a) < 1.25)
    f = both((r - 12.0 + teeth) * 0.9, np.maximum(b.y - Y(376), Y(391.6) - b.y), 0.6)
    f = join(f, both(np.abs(r - 11.2) - 0.8, np.maximum(b.y - Y(374.6), Y(380) - b.y), 0.3), 0.2)
    m["knobs"].append(skin(b, f, 20000))


# ---- the barrel ----
def barrel(m):
    xs = [(1150, 9.1), (1231, 9.2), (1231.4, 8.0), (1234, 8.0), (1234.4, 10.4), (1243, 10.4), (1250, 9.1), (1300, 8.75), (1528, 8.7), (1543, 9.8), (1556, 9.9), (1556.4, 6.4), (1580, 6.3)]
    m["barrel"].append(tube(np.array([(X(x), 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 96))
    m["barrel"].append(tube(np.array([(X(1580), 0, 0), (X(1580.4), 0, 0)]), np.array([6.3, 2.9]), 72))
    m["bore"].append(tube(np.array([(X(1580), 0, 0), (X(1580.2), 0, 0)]), np.array([3.1, 0.01]), 24))
    # a small tab on top behind the ring and the pin hole near the end
    b = room(1218, 1234, 212, 236, -5, 5, 0.3)
    m["barrel"].append(skin(b, both(box(b, 1221, 1231.6, 216, 232, 0.8), np.abs(b.z) - 3.4, 0.5), 2500))
    for w in (1, -1):
        m["bore"].append(disc(X(1523), Y(262), w * 5.3, 0.9, 16))


def body(m):
    frame(m)
    handle(m)
    firing(m)
    latch(m)
    barrel(m)


# ---- the muzzle: thin rings, then six long slots ----
def muzzle(m):
    b = Block((X(1553), -11.4, -11.4), (X(1732), 11.4, 11.4), 0.32)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    edge = along(b, [1555.6, 1557, 1724, 1728.6], [9.6, 9.95, 9.95, 9.0])
    f = both(r - edge, np.maximum(X(1556.4) - b.x, b.x - X(1728.6)), 0.3)
    for x in (1560, 1568, 1573):
        f = cut(f, np.maximum(np.abs(b.x - X(x)) - 0.35, 9.5 - r), 0.1)
    # each slot has a deeper groove set in a shallow one
    t = ((a / (np.pi / 3) + 0.5) % 1 - 0.5) * np.pi / 3
    side, up = r * np.sin(t), r * np.cos(t)
    run = lambda x0, x1, w: np.hypot(np.maximum(np.abs(b.x - (X(x0) + X(x1)) / 2) - (x1 - x0) * mm / 2 + w, 0), side) - w
    f = cut(f, np.maximum(run(1597, 1712, 2.0), 7.8 - up), 0.3)
    f = cut(f, np.maximum(run(1601, 1708, 1.5), 3 - up), 0.3)
    f = cut(f, np.maximum(r - 5.8, X(1596) - b.x), 0.4)
    m["barrel"].append(skin(b, f, 56000))
    m["bore"].append(tube(np.array([(X(1596.4), 0, 0), (X(1596.6), 0, 0)]), np.array([5.7, 0.01]), 24))


# ---- the grey rail that runs over the top, it reaches down in front ----
def top(m):
    b = room(780, 1236, 0, 106, -15, 15, 0.5)
    az, peak = np.abs(b.z), Y(2)
    d = draw(b, [(785, 12), (1230.6, 12), (1230.6, 86), (1224, 97), (1212, 102.6), (1196, 102.6), (1160, 102.6), (1110, 60), (1052, 60), (1048, 46), (795, 46), (785, 38)], [0.3, 0.3, 4, 5, 3, 1, 1, 2, 2, 3, 3, 2])
    f = both(d, az - down(b, [12, 22, 25, 46, 102], [8.4, 8.4, 11.6, 11.6, 11.6]), 0.4)
    teeth = both(both(np.maximum(b.y - peak, Y(16) - b.y), az - np.interp(b.y - peak, [-6.3, -5.3, -2.7, 0], [8.0, 10.6, 10.6, 8.6]), 0.3), np.maximum(X(785) - b.x, b.x - X(1230.6)), 0.3)
    gap = 2.6 - np.abs((b.x - X(823.4) + 4.985) % 9.97 - 4.985)
    f = join(f, cut(teeth, np.maximum(gap, peak - 3.0 - b.y), 0.2), 0.2)
    # room for the frame that reaches up into it
    f = cut(f, np.maximum(draw(b, [(811, 35), (902, 35), (962, 46), (1016, 56), (1104, 56), (1136, 37), (1168, 37), (1188, 46), (1196, 62), (1204, 120), (770, 120)], 0.5), az - 21), 0)
    f = cut(f, pill(b, 968, 1056, 47, 60), 0.3)
    m["rail"].append(skin(b, f, 60000))


# ---- the magazine: a long clear box with the rounds lying across it, and a round turret at the back ----
def magazine(m):
    b = room(412, 1118, 144, 212, -24, 24, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(416, 152), (422, 149), (1090, 151), (1090, 203), (506, 203), (500, 199), (418, 199)], [1, 2, 0.5, 0.5, 2, 2, 1])
    full = both(d, az - 21.8, 1.6)
    full = np.where(b.x < X(462), np.maximum(full, np.hypot(b.x - X(462), b.z) - 21.8), full)
    f = np.maximum(full, -(full + 1.7))
    # long thin ribs down the side and short ones across
    f = join(f, both(np.min([np.abs(b.y - Y(p)) for p in (161, 176, 193)], axis=0) - 0.3, np.maximum(np.abs(az - 21.7) - 0.4, np.maximum(X(506) - b.x, b.x - X(1086))), 0.1), 0.1)
    f = join(f, both(np.min([np.abs(b.x - X(538 + 30.6 * i)) for i in range(7)], axis=0) - 0.35, np.maximum(np.abs(az - 21.6) - 0.5, np.abs(b.y - Y(181)) - 6.4), 0.1), 0.1)
    m["window"].append(skin(b, f, 90000))
    # fifteen rounds in each of two rows
    for i in range(30):
        x, y = X(520) + 4.15 * i, Y(177) + (3.35 if i % 2 else -3.35)
        way = 1 if i % 2 else -1
        zs = np.array([-19.6, -19.5, -18.4, -18.3, -17.4, -17.3, 5.2, 7.4, 10.6, 13.0, 16.0, 18.6, 19.4])
        rs = np.array([0.01, 3.7, 3.9, 3.3, 3.3, 3.95, 3.9, 2.9, 2.85, 2.8, 2.2, 1.0, 0.01])
        m["brass"].append(tube(np.column_stack([np.full(13, x), np.full(13, y), zs]), rs, 20))
    # the dark filler in the front half
    b = room(876, 1088, 150, 206, -22, 22, 0.6)
    m["poly"].append(skin(b, both(box(b, 882, 1086, 156, 199, 0.8), np.abs(b.z) - 19.4, 0.8), 6000))
    # the follower and the ramp inside the turret
    b = room(440, 516, 150, 206, -21, 21, 0.55)
    f = both(draw(b, [(466, 158), (504, 158), (506, 197), (470, 197)], [3, 1, 1, 3]), np.abs(b.z) - 18.0, 1.0)
    m["poly"].append(skin(b, f, 6000))
    # the cap on the front with a lip above and below
    b = room(1078, 1118, 142, 214, -24, 24, 0.45)
    az = np.abs(b.z)
    f = both(box(b, 1084, 1104, 150, 205, 0.6), az - 22.4, 0.6)
    f = join(f, both(draw(b, [(1086, 153), (1089, 147), (1101, 145.6), (1108, 148), (1108, 206), (1102, 209.6), (1090, 208), (1086, 203)], [1, 2, 2, 1, 1, 2, 1, 1]), az - 17, 0.6), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - X(1100)) - 0.35, 21.8 - az), 0.1)
    m["poly"].append(skin(b, f, 12000))
    # dark strips that close the top and bottom edges
    b = room(496, 1092, 146, 208, -24, 24, 0.6)
    az = np.abs(b.z)
    f = both(both(np.abs(b.y - Y(151.6)) - 0.8, np.abs(az - 20.4) - 1.9, 0.4), np.maximum(X(520) - b.x, b.x - X(1086)), 0.4)
    f = np.minimum(f, both(both(np.abs(b.y - Y(202)) - 0.8, az - 21.8, 0.4), np.maximum(X(504) - b.x, b.x - X(1086)), 0.4))
    m["poly"].append(skin(b, f, 16000))
    # the foot under the turret
    b = room(410, 520, 192, 212, -24, 24, 0.45)
    r = np.hypot(b.x - X(462), b.z)
    f = both(r - np.interp(b.y, [Y(206), Y(203), Y(197)], [22.6, 22.6, 19.0]), np.maximum(np.maximum(b.y - Y(197), Y(206) - b.y), X(415) - b.x), 0.4)
    m["poly"].append(skin(b, f, 14000))


PARTS = {"ps90-body": body, "ps90-stock": stock, "ps90-mag": magazine, "ps90-rail": top, "ps90-muzzle": muzzle}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
