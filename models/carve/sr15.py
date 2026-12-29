# the knight's armament sr-15 ks-4: its own receivers, slim eight sided rail, three prong muzzle, stock, grip and flip up sights.
# it sits on the same spots as the other ar rifles so their parts swap with it. use: python sr15.py folder [names]
import sys
from collections import defaultdict

import numpy as np

import ar
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, cut, join, ramp, rod, rounded
from stock import screw


# tools for measuring in pixels on a photo and carving in millimetres. x0 is the pixel that sits at x = at, y0 the pixel of the barrel's middle.
# tall is for a photo that got stretched, with its own scale going up
def photo(x0, y0, scale, at=0.0, tall=None):
    tall = tall or scale
    X = lambda p: at + (p - x0) / scale
    Y = lambda p: (y0 - p) / tall
    mm = 1 / scale

    # an outline drawn on the photo, as a field on the side of a block
    def draw(b, pts, r=1.0):
        s = Sheet([l[0] - 1 for l in b.line[:2]], [l[-1] + 1 for l in b.line[:2]], 0.25)
        o = s.outline(rounded([(X(x), Y(y)) for x, y in pts], r))
        return s.read(o, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]

    # a block of space around a box on the photo
    def room(x0, x1, y0, y1, z0, z1, step):
        return Block((X(x0), Y(y1), z0), (X(x1), Y(y0), z1), step)

    # how far outside a box, going sideways and up
    def off(b, x0, x1, y0, y1):
        return np.abs(b.x - (X(x0) + X(x1)) / 2) - (x1 - x0) / scale / 2, np.abs(b.y - (Y(y0) + Y(y1)) / 2) - (y1 - y0) / tall / 2

    def box(b, x0, x1, y0, y1, r=0.5):
        return both(*off(b, x0, x1, y0, y1), r)

    # a box with fully round ends
    def pill(b, x0, x1, y0, y1):
        r = min((x1 - x0) / scale, (y1 - y0) / tall) / 2
        dx, dy = off(b, x0, x1, y0, y1)
        return np.hypot(np.maximum(dx + r, 0), np.maximum(dy + r, 0)) - r

    # how far from a spot
    def dot(b, x, y):
        return np.hypot(b.x - X(x), b.y - Y(y))
    return X, Y, mm, draw, room, box, pill, dot


# the maker's side photo is 1.887 pixels a millimetre, going by the notches on the rail
X, Y, mm, draw, room, box, pill, dot = photo(1036, 230, 1.887, 424)


# a flat round spot facing sideways, for the dark at the bottom of a hole
def disc(x, y, z, r, sides=28):
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    pos = np.vstack([[x, y, z], np.column_stack([x + r * np.cos(a), y + r * np.sin(a), np.full(sides, z)])])
    k = np.arange(sides)
    tri = np.column_stack([np.zeros(sides, int), 1 + k, 1 + (k + 1) % sides])[:, ::1 if z > 0 else -1]
    return {"pos": pos, "nor": np.tile([0, 0, np.sign(z)], (sides + 1, 1)).astype(float), "tri": tri, "ao": np.ones(sides + 1)}


# ---- the receivers ----
# where the back of the upper meets the lower
BACK = lambda y: 246 - np.interp(y, [-16, -13, -9, -2, 2, 12, 18], [-7, -1, 4, 9, 11, 11, 4])


def upper(m):
    b = Block((230, -18, -21), (426, 33, 30), 0.5)
    az = np.abs(b.z)
    r = np.hypot(b.y, b.z)
    f = r - 16.8
    foot = both(np.maximum(b.y, -15.6 - b.y), az - 12.6, 0.4)
    f = join(f, foot, 5)
    # the flat slab along the top of each side, with a slanted front end
    slab = both(np.maximum(b.y - 22, 12.8 - b.y), az - 13.6, 0.5)
    slab = both(slab, np.maximum(243 - b.x, b.x - 412.6 - 0.4 * (b.y - 17)), 0.6)
    f = join(f, slab, 0.6)
    # the back rounds off over the lower
    back = BACK(b.y) - b.x
    f = both(both(f, np.maximum(back, b.x - 424), 0.6), -15.4 - b.y, 0.4)
    # a groove just behind the handguard
    f = cut(f, np.maximum(np.abs(b.x - 420.6) - 0.5, np.maximum(16.2 - r, b.y - 12)), 0.2)
    # the rail runs all the way back over the charging handle
    f = join(f, ar.rail(b, 242, 424, ((230, 268.5), (409.8, 430))), 0.3)
    f = cut(f, np.maximum(b.x - 268, np.maximum(16.6 - b.y, b.y - 26.9)), 0.3)
    # the door, a curved plate with a seam around it
    door = np.maximum(both(np.abs(b.x - X(933)) - 39.8, np.maximum(b.y - 12.2, -7.4 - b.y), 1.6), -b.z)
    f = cut(f, np.maximum(np.abs(door) - 0.45, 15.6 - r), 0.15)
    # two arched panels on it, each with a raised rim
    for x0, x1 in ((864, 919), (950, 1006)):
        p = both(np.abs(b.x - (X(x0) + X(x1)) / 2) - (x1 - x0) * mm / 2, np.maximum(b.y - Y(211.6), Y(241) - b.y), 3.0)
        rim = np.maximum(np.maximum(np.abs(p) - 0.55, Y(239) - b.y), np.maximum(r - 17.5, 9 - b.z))
        f = join(f, rim, 0.3)
        f = cut(f, np.maximum(np.maximum(p + 0.9, 16.3 - r), -b.z), 0.3)
    # the latch between them
    f = cut(f, np.maximum(np.maximum(box(b, 923, 945, 212, 238, 0.6), 16.1 - r), -b.z), 0.2)
    f = join(f, np.maximum(both(box(b, 924, 944, 227, 233.6, 0.6), r - 17.6, 0.3), 9 - b.z), 0.2)
    # the hinge under it and the shiny ledge below that
    f = join(f, both(np.hypot(b.y - Y(245.4), b.z - 15.8) - 1.9, np.abs(b.x - X(933)) - 42.4, 0.4), 0.4)
    f = join(f, both(np.abs(b.x - X(935)) - 39.8, np.maximum(np.abs(b.y - Y(253.6)) - 2.3, np.abs(b.z - 8) - 7.6), 0.5), 0.6)
    # the bump that throws cases clear
    d = draw(b, [(822, 190), (854, 190), (863, 201), (861, 222), (852, 233), (820, 235), (816, 206)], [3, 5, 5, 5, 4, 2, 3])
    top = np.interp(b.x, [306, 312, 327, 333], [15, 25.0, 22.0, 16]) - 7.5 * ramp(8, 21, b.y) - 4 * ramp(3, -3, b.y)
    f = join(f, np.maximum(both(d, (b.z - top) * 0.8, 1.2), 8 - b.z), 0.8)
    # the tube the forward assist sits in, slanted in toward the front
    f = join(f, rod(b.x, b.y, b.z, (243.6, 0, 17.6), (298, -0.4, 8.6), 9.0, 8.0, flat=False) + 9 * (b.x < 243.2), 0.8)
    m["riser"].append(skin(b, f, 95000))
    # the spring on the hinge
    b = room(918, 954, 241, 250, 12.6, 19, 0.25)
    coil = 0.25 * np.cos(b.x * 2 * np.pi / 1.3)
    m["steel"].append(skin(b, both(np.hypot(b.y - Y(245.4), b.z - 15.8) - 2.2 - coil, np.abs(b.x - X(936)) - 8.4, 0.2), 6000))
    # the forward assist's button: a neck, a groove and a round cap
    b = Block((227, -10, 8), (248, 10, 31), 0.35)
    ax = np.array([-54.4, 0.4, 9.0]) / np.linalg.norm([-54.4, 0.4, 9.0])
    t = (b.x - 243.6) * ax[0] + b.y * ax[1] + (b.z - 17.6) * ax[2]
    q = np.sqrt(np.maximum((b.x - 243.6) ** 2 + b.y ** 2 + (b.z - 17.6) ** 2 - t ** 2, 0))
    f = both(q - 5.4, np.abs(t - 4) - 6, 0.3)
    f = join(f, both(q - 6.6, np.abs(t - 10.6) - 3.4, 0.8), 0.3)
    m["knobs"].append(skin(b, both(f, np.maximum(-t - 2, t - 14), 0.4), 7000))


# the handle you pull back, with a round ended latch on each side
def charging(m):
    b = Block((232, 15, -1), (272, 29, 33), 0.35)
    plan = Sheet((230, -4), (274, 36), 0.15)
    xz = lambda pts, r: plan.read(plan.outline(rounded(pts, r)), *np.broadcast_arrays(b.x[:, 0, :], b.z[:, 0, :]))[:, None, :]
    d = xz([(234.6, -4), (234.6, 27), (237, 30.6), (243, 30.6), (247.4, 26), (252, 14), (270, 9.4), (270, -4)], [1, 3, 2, 2, 3, 4, 1, 1])
    f = both(d, np.abs(b.y - 22.0) - 5.0, 1.0)
    # a pocket and a screw where the latch turns
    f = cut(f, both(np.hypot(b.x - 247, b.z - 13.4) - 3.6, 22.6 - b.y, 0.3), 0.3)
    f = cut(f, np.maximum(np.abs(b.y - 21.4) - 1.7, np.maximum(243 - b.x, 11.4 - b.z)), 0.3)
    # ribs where your fingers go
    f = f + 0.5 * (np.abs(((b.z - 0.9 * b.x) / 2.2) % 1 - 0.5) < 0.22) * (d > -1.4) * (b.z > 20)
    m["knobs"].append(ar.pair(skin(b, f, 18000)))
    b = Block((254, 17, 6), (266, 27, 14), 0.25)
    m["studs"].append(ar.pair(skin(b, both(np.hypot(b.x - X(724), b.y - Y(190)) - 2.2, np.abs(b.z - 10.4) - 1.6, 0.4), 1600)))


# the finger hole, with a straight dip along the bottom
HOLE = [(800, 323), (866, 323), (884, 338), (884, 362), (874, 377), (829, 384.4), (822, 383.6), (800, 375), (785, 362), (785, 338)], [14, 14, 14, 10, 7, 4, 4, 16, 14, 14]


def lower(m):
    b = Block((X(636), Y(394), -20), (426, 19, 20), 0.5)
    az = np.abs(b.z)
    d = draw(b, [(672, 258.6), (1030, 258.6), (1036, 264), (1036, 276), (1030, 284), (1016, 291), (1013, 302), (1013, 344), (1019.6, 348), (1020, 356), (1016, 358.6), (890, 381.6), (880, 383), (827, 392.4), (820, 391), (804, 384), (776, 383), (776, 327), (772, 323), (708, 323), (704, 306), (688, 296), (672, 295.6), (640, 295.6), (638, 292), (638, 264), (650, 262), (668, 262)],
             [0.5, 3, 3, 4, 5, 6, 6, 1, 2, 2, 1.5, 1, 4, 3, 5, 8, 0.6, 2, 2, 1, 9, 9, 8, 2, 2, 1, 1, 1])
    lip = b.y - np.interp(b.x, [X(886), X(1020)], [Y(382), Y(357)])
    # wide at the magazine, slimmer behind it, thin around the trigger and at the sling loop
    half = 11.8 + 3.0 * ramp(X(884), X(890), b.x)
    half = half - 5.6 * ramp(Y(323), Y(327), b.y) * ramp(X(886), X(884), b.x) * ramp(X(784), X(790), b.x)
    half = half - 2.0 * ramp(Y(323), Y(327), b.y) * ramp(X(788), X(784), b.x)
    half = half - 6.6 * ramp(X(676), X(669), b.x)
    # a rolled lip around the bottom of the magazine well
    half = half + 1.5 * ramp(8.4, 5.8, lip) * ramp(X(885), X(888), b.x)
    f = both(d, az - half, 0.6)
    f = cut(f, draw(b, *HOLE), 0.8)
    # the ring the stock's tube screws into
    r = np.hypot(b.y, b.z)
    f = join(f, both(r - 17.4, np.maximum(X(653.6) - b.x, b.x - X(672)), 0.6), 4)
    # behind the upper it closes up against its curved back
    f = join(f, both(r - 16.6, np.maximum(X(670) - b.x, b.x - BACK(b.y) + 0.3), 0.2), 0.3)
    f = join(f, both(r - 15.8, np.maximum(X(670) - b.x, b.x - BACK(b.y) - 2), 0.2))
    f = cut(f, np.maximum(np.abs(b.x - X(669)) - 0.35, np.maximum(16.7 - r, -13 - b.y)), 0.1)
    f = cut(f, np.maximum(r - 15.4, 246 - b.x) + 9 * (b.y < -15), 0.3)
    f = cut(f, box(b, 643, 657.4, 271, 283.4, 2.2), 0.4)
    # where the magazine goes
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 377.1) - 29.5, b.y + 20), az - 11.6), 0.5)
    # the ridge that runs from the front pin and wraps around the magazine button
    ridge = draw(b, [(842, 262), (886, 262), (900, 267), (1012, 267), (1012, 278.6), (912, 279.4), (905.6, 286), (905.6, 306), (898, 320), (880, 328), (861, 328), (861, 316.6), (886, 316.6), (893, 310), (893, 287), (888, 281), (861, 279), (842, 279)],
                 [2, 5, 5, 1, 1, 4, 4, 8, 8, 3, 1, 1, 3, 3, 3, 3, 1, 2])
    f = join(f, both(ridge, np.maximum(b.z - 16.8, 6 - b.z), 1.4), 0.8)
    # the pocket it wraps, and the groove the bolt lever swings in
    f = cut(f, np.maximum(box(b, 863, 893, 281, 316.6, 1.6), 11.0 - b.z), 0.3)
    f = join(f, both(pill(b, 818.4, 843, 257, 297.4), np.maximum(b.z - 13.6, 6 - b.z), 0.6), 0.6)
    f = cut(f, np.maximum(pill(b, 822, 839, 240, 293.4), 11.4 - b.z), 0.3)
    # the left side has a groove for the catch and a fence around the second magazine button
    left = both(box(b, 858, 898, 278, 320, 4), np.maximum(-b.z - 16.4, 6 + b.z), 1.0)
    f = join(f, left, 0.8)
    f = cut(f, np.maximum(box(b, 864, 892, 283, 315, 2.4), b.z + 11.4), 0.3)
    m["riser"].append(skin(b, f, 85000))
    # trigger
    b = room(803, 832, 312, 376, -7, 7, 0.35)
    f = draw(b, [(810, 312), (811, 330), (809, 340), (811, 352), (816, 362), (824.4, 372), (827.4, 370), (820, 358), (817, 345), (819, 333), (826, 325), (826, 312)], [1, 2, 6, 10, 10, 0.6, 0.6, 10, 10, 6, 1, 1])
    m["trigger"].append(skin(b, both(f, np.abs(b.z) - 3.6, 1.0), 7000))


# the levers, buttons and pins on the lower
def controls(m):
    # a domed pin at each end
    for x, y, r, z in ((718.6, 271.4, 5.2, 11), (1025, 272.4, 5.0, 14.6)):
        b = Block((X(x) - 7, Y(y) - 7, z - 4), (X(x) + 7, Y(y) + 7, z + 5), 0.3)
        q = dot(b, x, y)
        m["knobs"].append(ar.pair(skin(b, both(q - r, b.z - z - 2.6 + 0.045 * q ** 2, 0.5), 3500)))
    # two small pins
    for x, y in ((811.6, 304), (852, 288.4)):
        m["studs"] += [screw((X(x), Y(y), w * 11.4), 1.9, w, 0.6, 0.6) for w in (1, -1)]
    # safety lever on both sides
    b = room(720, 774, 282, 306, 9, 19, 0.3)
    f = both(dot(b, 761, 294) - 5.0, np.abs(b.z - 12.8) - 2.4, 0.4)
    arm = np.hypot(np.maximum(np.maximum(b.x - X(760), X(731) - b.x), 0), b.y - Y(294)) - np.interp(b.x, [X(731), X(742), X(758)], [2.2, 1.7, 4.4])
    f = join(f, both(arm, np.abs(b.z - 14) - 2.0, 0.5), 0.5)
    f = join(f, both(box(b, 724.6, 737, 288.4, 299.6, 0.8), np.abs(b.z - 14.6) - 2.6, 0.5), 0.6)
    f = cut(f, both(np.max([(b.x - X(761)) * np.cos(k) + (b.y - Y(294)) * np.sin(k) for k in np.arange(6) * np.pi / 3], axis=0) - 1.7, 13.6 - b.z, 0.1), 0.2)
    m["knobs"].append(ar.pair(skin(b, f, 7000)))
    # the magazine button, a stretched ring with a dimple. there's one on each side
    b = room(864, 892, 280, 318, 9, 19, 0.3)
    f = both(pill(b, 870, 886.6, 286, 311), b.z - 14.4, 0.6)
    f = join(f, both(dot(b, 878, 300) - 3.6, b.z - 15.8, 0.5), 0.3)
    f = cut(f, both(dot(b, 878, 300) - 1.7, 14.6 - b.z, 0.2), 0.3)
    m["knobs"].append(ar.pair(skin(b, f, 6000)))
    # the bolt lever: a wide ribbed paddle on a thin arm
    b = room(816, 846, 232, 294, 9, 23, 0.3)
    f = both(box(b, 820.6, 839.6, 237, 262, 5), np.abs(b.z - 18.4) - 1.8, 0.6)
    f = join(f, both(pill(b, 824.6, 836, 250, 290.6), np.abs(b.z - 14.6 - 0.12 * np.maximum(b.y - Y(275), 0)) - 1.9, 0.5), 0.8)
    f = join(f, both(box(b, 822, 838, 252, 261, 2), np.abs(b.z - 16.4) - 2.6, 0.5), 0.6)
    f = f + 0.5 * (np.abs(((b.y - Y(249)) / 3.2) % 1 - 0.5) > 0.42) * (b.z > 19) * (b.y > Y(258))
    m["knobs"].append(skin(b, f, 9000))
    # the usual bolt catch on the left
    b = Block((318, -34, -23), (346, -4, -9), 0.35)
    f = both(both(np.abs(b.x - 331.6 + 0.3 * (b.y + 12)) - 9.4, np.abs(b.y + 11.6) - 4, 1.4), np.abs(b.z + 18.6) - 1.6, 0.6)
    f = join(f, both(both(np.abs(b.x - 335) - 6.6, np.abs(b.y + 26.0) - 3, 1.2), np.abs(b.z + 14.6) - 2.4, 0.5), 0.4)
    f = join(f, both(both(np.abs(b.x - 333) - 3, np.abs(b.y + 18.6) - 9, 0.8), np.abs(b.z + 14.6 + 0.16 * (b.y + 26)) - 1.8, 0.5), 1.0)
    f = f + 0.4 * (np.abs((b.y / 2.0) % 1 - 0.5) < 0.24) * (b.z < -19.4)
    m["knobs"].append(skin(b, f, 6000))


# the tube the stock slides on with the track under it, its threads and the notched nut
def buffer(m):
    xs = [(48, 0.01), (48.1, 13.2), (49, 14.2), (X(624.6), 14.2)]
    for p in (626, 630, 634):
        xs += [(X(p) - 0.3, 13.4), (X(p) + 0.5, 13.4), (X(p) + 0.9, 14.3), (X(p) + 1.5, 14.3)]
    xs += [(X(640), 14.3)]
    m["action"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 72))
    b = Block((47, -23, -7), (192, -10, 7), 0.4)
    f = both(np.maximum(-21.4 - b.y, b.y + 11), np.abs(b.z) - 5.0, 0.8)
    m["action"].append(skin(b, both(f, np.maximum(48 - b.x, (b.x - X(570)) * 0.55 - (b.y + 21.4) * 0.83), 0.6), 5000))
    b = Block((X(636), -20, -20), (X(655), 20, 20), 0.42)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 16.8, np.maximum(X(638) - b.x, b.x - X(653.6)), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs((a / np.pi * 2 + 0.25) % 1 - 0.5) * 24 - 2.6, b.x - X(643)), 14.8 - r), 0.3)
    m["knobs"].append(skin(b, f, 10000))


# the thin barrel and the ring on it you can see through the slots
def barrel(m):
    xs = [(424, 14), (428, 14), (429, 10.4), (470, 10.2), (480, 9.2), (690, 8.6), (813.4, 8.0)]
    m["barrel"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 64))
    b = Block((X(1566), -14, -13), (X(1594), 17, 13), 0.45)
    f = join(both(np.hypot(b.y, b.z) - 11.4, np.abs(b.x - X(1580)) - 6.4, 0.5), both(np.hypot(b.y - 11.6, b.z) - 4.0, np.abs(b.x - X(1580)) - 6.4, 0.5), 2)
    m["barrel"].append(skin(b, f, 7000))
    m["barrel"].append(tube(np.array([(424, 11.6, 0), (X(1580), 11.6, 0)]), 2.4, 16))
    m["bore"].append(tube(np.array([(812, 0, 0), (814, 0, 0)]), 5.0, 24))
    m["bore"].append(tube(np.array([(813.5, 0, 0), (813.6, 0, 0)]), np.array([4.6, 0.01]), 24))


def body(m):
    upper(m)
    charging(m)
    lower(m)
    controls(m)
    buffer(m)
    barrel(m)


# ---- the handguard: a rail on top of a slim tube with eight flat sides ----
def guard(m):
    b = Block((422, -22, -21), (805, 32, 21), 0.55)
    az = np.abs(b.z)
    # the flat on the side drops by a hair right after the back end
    move = 2.6 * ramp(X(1074), X(1070), b.x) * np.clip((X(1072) - b.x) / 18, 0, 1)
    side = az - 19.0
    over = (az - 19.0 + b.y - 9.2 - move) * 0.70711
    under = (az - 19.0 - b.y - 8.6 + move) * 0.70711
    f = both(both(side, over, 0.2), both(under, np.maximum(-20.8 - b.y, b.y - 21.4), 0.25), 0.2)
    f = both(f, np.maximum(424.6 - b.x, b.x - 802.6 + 0.0022 * (b.y - 4) ** 2), 0.5)
    f = join(f, ar.rail(b, 424.6, X(1750), ((400, 429), (X(1739), 830))), 0.3)
    # hollow inside
    inner = both(both(az - 16.2, (az + np.abs(b.y) - 25.0) * 0.70711, 0.5), np.abs(b.y) - 17.8, 0.5)
    f = cut(f, inner, 0.4)
    # one row of long slots on each flat side, and more on the slanted and bottom faces in between
    slot = lambda x0, x1, v: np.hypot(np.maximum(np.abs(b.x - (X(x0) + X(x1)) / 2) - (x1 - x0) * mm / 2 + 2.6, 0), np.maximum(np.abs(v) - 0.9, 0)) - 2.6
    for i in range(7):
        f = cut(f, np.maximum(slot(1223 + 75.6 * i, 1284 + 75.6 * i, b.y), 11 - az), 0.35)
    # measured along the slanted faces
    ends = [(1146, 1169.4)] + [(1184 + 75.6 * i, 1244.6 + 75.6 * i) for i in range(7)] + [(1713.6, 1735)]
    for x0, x1 in ends:
        f = cut(f, np.maximum(slot(x0, x1, (b.y - 15.0 - az + 13.2) * 0.70711), np.maximum(-over - 6, 6 - b.y)), 0.35)
        f = cut(f, np.maximum(slot(x0, x1, (b.y + 14.4 + az - 13.2) * 0.70711), np.maximum(-under - 6, 6 + b.y)), 0.35)
        f = cut(f, np.maximum(slot(x0, x1, b.z), b.y + 10), 0.35)
    # a window through the base of the rail near the front
    f = cut(f, pill(b, 1507, 1576, 182.6, 191.6), 0.3)
    m["riser"].append(skin(b, f, 200000))
    # the piece you see in that window
    y0 = Y(187.4)
    way = [(X(1513), 1.1), (X(1520), 1.1), (X(1521), 2.4), (X(1541), 2.4), (X(1542), 1.6), (X(1544), 1.6), (X(1545), 2.4), (X(1561), 2.4), (X(1569), 0.6)]
    m["steel"].append(tube(np.array([(x, y0, 0) for x, _ in way]), np.array([r for _, r in way]), 24))


# a sling socket bolted into the first side slot
def socket(m):
    b = room(1142, 1211, 214, 247, 17, 27, 0.3)
    q = dot(b, 1177, 231)
    f = both(pill(b, 1145.6, 1208.4, 219.6, 242.4), np.maximum(b.z - 21.6, 18.6 - b.z), 0.5)
    f = join(f, both(q - 6.4, np.maximum(b.z - 25.0, 18.6 - b.z), 0.6), 0.6)
    f = cut(f, np.maximum(q - 4.8, 19.6 - b.z), 0.3)
    for x in (1158, 1196):
        f = cut(f, np.maximum(dot(b, x, 231) - 3.6, 20.4 - b.z), 0.2)
    m["hard"].append(skin(b, f, 9000))
    m["bore"].append(disc(X(1177), Y(231), 19.8, 4.7))
    for x in (1158, 1196):
        b = room(x - 9, x + 9, 222, 240, 18, 24, 0.25)
        hexa = np.max([(b.x - X(x)) * np.cos(k) + (b.y - Y(231)) * np.sin(k) for k in np.arange(6) * np.pi / 3], axis=0) - 1.5
        m["studs"].append(skin(b, cut(both(dot(b, x, 231) - 3.3, np.maximum(b.z - 22.2, 19 - b.z), 0.4), np.maximum(hexa, 20.8 - b.z), 0.15), 2600))


# a short toothed rail bolted under the front
def underrail(m):
    b = room(1594, 1742, 268, 290, -12, 12, 0.35)
    az = np.abs(b.z)
    y = Y(287.6)
    f = both(np.maximum(b.y - Y(269.4), y - b.y), az - np.interp(b.y - y, [0, 2.7, 5.3, 6.3, 7.0, 9.6], [8.6, 10.6, 10.6, 8.0, 8.0, 9.0]), 0.3)
    f = both(f, np.maximum(b.x - X(1738), draw(b, [(1597, 268), (1744, 268), (1744, 290), (1636, 290), (1597, 273)], 0.5)), 0.4)
    gap = 2.6 - np.abs((b.x - 747.6 + 5.005) % 10.01 - 5.005)
    f = cut(f, np.maximum(np.maximum(gap, b.y - y - 3.0), 744 - b.x), 0.25)
    m["hard"].append(skin(b, f, 12000))


# ---- the muzzle: a collar with a latch, a ribbed body and three open prongs ----
def muzzle(m):
    b = Block((X(1768), -13, -13), (X(1877), 13, 13), 0.3)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 10.3, np.maximum(X(1770) - b.x, b.x - X(1797.6)), 0.6)
    f = cut(f, np.maximum(np.abs(b.x - X(1783)) - 0.35, 9.8 - r), 0.1)
    ribs = 0.55 * ramp(0.30, 0.12, np.abs(((b.x - X(1801)) / 2.32) % 1 - 0.5)) * (b.x < X(1855))
    f = join(f, both(r - np.where(b.x < X(1856), 9.0, 8.5) + ribs, np.maximum(X(1796) - b.x, b.x - X(1874.6)), 0.4), 0.3)
    # a square flat on each side of the collar and a row of holes around it
    f = join(f, both(box(b, 1770.6, 1781, 219.6, 239.6, 0.4), np.abs(b.z) - 10.7, 0.3), 0.2)
    for k in np.arange(8) * np.pi / 4 - 0.16:
        n = np.cos(k) * b.z + np.sin(k) * b.y
        f = cut(f, np.maximum(np.hypot(b.x - X(1788.6), -np.sin(k) * b.z + np.cos(k) * b.y) - 1.6, 9.0 - n), 0.2)
    # three slots, all the way out the front
    for k in (np.pi / 2, np.pi + 0.3, -0.3):
        u, n = -np.sin(k) * b.z + np.cos(k) * b.y, np.cos(k) * b.z + np.sin(k) * b.y
        f = cut(f, np.maximum(np.hypot(np.maximum(X(1808) + 1.9 - b.x, 0), u) - 1.9, -n), 0.25)
    f = cut(f, np.maximum(r - 5.2, X(1800) - b.x), 0.4)
    # a scoop on each side of the tip
    f = cut(f, np.maximum(np.hypot(np.maximum(X(1861) - b.x, 0), b.y - 4.8) - 1.7, 6.2 - np.abs(b.z)), 0.3)
    # the little latch that sticks up
    f = join(f, both(np.maximum(np.abs(b.x - X(1777)) - 3.4, np.abs(b.z) - 3.4), np.maximum(b.y - 11.2, 7 - b.y), 0.4), 0.3)
    m["barrel"].append(skin(b, f, 42000))
    m["studs"].append(tube(np.array([(X(1774.6), 9, 0.01), (X(1774.6), 14.0, 0), (X(1774.6), 14.7, 0), (X(1774.6), 14.71, 0)]), np.array([1.3, 1.3, 0.9, 0.01]), 16))
    m["bore"].append(tube(np.array([(X(1801), 0, 0), (X(1801) + 0.2, 0, 0)]), np.array([5.2, 0.01]), 24))


# ---- the stock ----
# half as wide as its back end is, from the toe up to the top
WIDE = lambda y: np.interp(y, [Y(400), Y(340), Y(280), 0, 6, 10, 13, 15.4, 17.2, 18], [11, 14, 17.6, 19.6, 18.6, 16.2, 13.4, 10.2, 6, 3])


def stock(m):
    # the part around the tube: round on top, flat sides that turn in along a sharp crease
    b = room(238, 537, 194, 276, -22, 22, 0.45)
    az = np.abs(b.z)
    crease = Y(np.interp(b.x, [X(470), X(533)], [243, 232]))
    half = np.interp(b.y, [-20, 0, 6, 10, 13, 15.4, 17.2, 17.7], [19.6, 19.6, 18.4, 16.0, 13.2, 9.8, 5.0, 2])
    half = half - 0.5 * np.maximum(crease - b.y, 0)
    d = draw(b, [(238, 197), (530, 197), (533.6, 202), (533.6, 268), (528, 276), (238, 276)], [1, 1.5, 2, 1, 1, 1])
    f = both(both(d, (az - half) * 0.9, 0.5), Y(264) - b.y - 99 * (b.x < X(251)), 0.5)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 14.9, X(300) - b.x), 0.4)
    f = cut(f, np.maximum(np.maximum(az - 5.6, b.y + 8), X(300) - b.x), 0.3)
    m["poly"].append(skin(b, f, 56000))
    # the panel under it with a stiff lip along its edge
    b = room(238, 537, 254, 404, -17, 17, 0.45)
    az = np.abs(b.z)
    d = draw(b, [(238, 258), (533.6, 258), (533.6, 270), (520, 299), (508, 307.6), (322, 333), (312, 338), (277, 397), (268, 401.6), (238, 399)], [1, 1, 3, 5, 5, 10, 6, 4, 3, 2])
    f = both(d, az - 6.6, 0.4)
    f = join(f, both(np.maximum(np.maximum(d, -3.6 - d), b.y - Y(272)), az - 9.6, 0.5), 0.3)
    # a rib, a clip and the front pocket
    f = join(f, both(np.maximum(box(b, 420, 446, 262, 312, 0.5), d), az - 9.6, 0.6), 0.5)
    f = cut(f, np.maximum(pill(b, 428, 437.6, 270, 298), 7.4 - az), 0.4)
    f = join(f, both(np.hypot(b.x - X(432.4), b.y - Y(313)) - 3.6, az - 10.4, 0.5), 0.5)
    f = join(f, both(np.maximum(box(b, 251, 534, 272, 276, 0.4), d), az - 9.6, 0.5), 0.4)
    f = cut(f, box(b, 263.6, 278, 293, 355.6, 1.8), 0.5)
    f = cut(f, dot(b, 398, 291) - 5.6, 0.4)
    f = join(f, both(dot(b, 394, 290) - 4.4, az - 9.4, 0.5), 0.2)
    m["poly"].append(skin(b, f, 50000))
    # the tall frame behind both of them that the pad sits on
    b = room(236, 272, 193, 404, -21, 21, 0.45)
    d = draw(b, [(240.6, 196), (252, 196), (252.4, 300), (256, 362), (268, 401.6), (240.6, 400)], [0.5, 1, 10, 10, 1, 0.5])
    f = both(d, (np.abs(b.z) - WIDE(b.y) + 0.5) * 0.95, 0.6)
    f = cut(f, np.maximum(np.abs(b.x - X(246.6) - 0.1 * np.maximum(Y(362) - b.y, 0)) - 0.3, WIDE(b.y) - 1.0 - np.abs(b.z)), 0.1)
    f = cut(f, box(b, 263.6, 278, 293, 355.6, 1.8), 0.5)
    m["poly"].append(skin(b, f, 16000))
    m["studs"] += [screw((X(432.4), Y(313), w * 10.0), 1.5, w, 0.8, 0.8) for w in (1, -1)]
    # the long lever, a squared head with a ribbed tail
    b = room(300, 442, 254, 308, -20, 20, 0.4)
    d = draw(b, [(406, 262), (409, 258.4), (431, 258.4), (435, 264), (436, 278), (403, 288), (352, 296.4), (307, 304.4), (303.6, 303), (303.6, 297.6), (350, 289.6), (394, 268), (404, 266)], [1, 1.5, 2, 3, 2, 2, 3, 1, 1, 1, 2, 2, 1])
    az = np.abs(b.z)
    f = both(d, az - np.interp(b.x, [X(352), X(356), X(402), X(406)], [10.6, 12.6, 12.6, 17.4]), 0.8)
    f = f + 0.4 * (np.abs((b.x / 2.3) % 1 - 0.5) < 0.24) * (d > -1.0) * (b.x < X(351)) * (b.y < Y(296))
    m["poly"].append(skin(b, f, 14000))
    # the rubber pad with a tooth every four millimetres
    b = room(219, 250, 193, 404, -21, 21, 0.42)
    d = draw(b, [(225, 200), (234, 195.6), (241, 195), (241, 401), (239, 399), (228, 370), (225, 330), (222, 240)], [4, 3, 0.4, 0.4, 2, 3, 10, 10])
    tooth = 1.1 * ramp(0.34, 0.1, np.abs(((b.y - Y(212)) / 5.3) % 1 - 0.5)) * (b.y < Y(208)) * (b.y > Y(368))
    f = both(d + tooth * (b.x < X(234)), np.abs(b.z) - WIDE(b.y), 1.0)
    m["rubber"].append(skin(b, f, 28000))


# ---- the grip: one bump under the first finger and fine crossed lines on the sides ----
def grip(m):
    b = room(612, 779, 320.6, 509, -17, 17, 0.36)
    d = draw(b, [(708, 322.4), (767, 322.4), (776.4, 330), (776.4, 381), (767, 382), (755.6, 405), (754, 416), (762.4, 426), (758, 429), (749, 427), (742, 431), (722, 465), (713.6, 482), (714, 489), (720.4, 498), (716, 504.6), (707, 506.4), (690, 503), (617, 485.6), (614.6, 481.4), (640, 445), (670, 398), (706, 344), (708, 334)],
             [1, 4, 3, 0.8, 1, 8, 5, 1.2, 1, 4, 5, 20, 5, 4, 2, 2, 3, 10, 2, 1, 20, 20, 8, 4])
    half = np.interp(b.y, [Y(505), Y(480), Y(430), Y(380), Y(345), Y(324)], [15.0, 14.2, 13.6, 13.2, 12.4, 11.6])
    # the edges round off, but not where it sits against the receiver
    k = ramp(Y(372), Y(340), b.y)
    e = d * (1 - k) + np.minimum(d, X(706) - b.x) * k
    t = np.clip(-e / 9.0, 0, 1)
    f = both(d, (np.abs(b.z) - half + half * 0.44 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 0.4)
    p = draw(b, [(706, 363), (716, 364), (748, 388), (744, 398), (694, 488), (640, 474), (652, 452)], [2, 2, 2, 3, 2, 2, 8])
    # one set of lines stands up straight, the other follows the front edge
    u, v = b.x / 1.5, ((b.x - X(720)) * 0.87 + (b.y - Y(440)) * 0.50) / 1.6
    line = np.minimum(np.abs(u % 1 - 0.5), np.abs(v % 1 - 0.5))
    f = f + (0.1 + 0.42 * ramp(0.24, 0.10, line)) * ramp(0.1, -0.3, p) * (np.abs(b.z) > 5)
    m["grip"].append(skin(b, f, 64000))


# ---- the magazine: a 30 round one with a window down its side ----
def magazine(m):
    b = room(878, 1048, 322, 600, -14, 14, 0.45)
    az = np.abs(b.z)
    d = draw(b, [(889, 322), (1004.6, 322), (1004.6, 370), (1010, 376), (1011.6, 392), (1015.6, 420), (1023, 472), (1029.6, 510), (1035, 541), (1041, 566), (921, 598), (914, 548), (907, 510), (902, 480), (897, 436), (892.6, 406), (884.6, 392), (884, 385), (889, 383)],
             [1, 1, 1, 2, 10, 20, 20, 20, 10, 1, 1, 10, 20, 20, 20, 8, 3, 1, 1])
    low = b.y - (Y(587) + (b.x - X(921)) * 0.258)
    # the front corner reaches down into a step in the floor plate
    low = low + 4.4 * (b.x > X(1018))
    f = both(both(d, az - 11.2 - 0.6 * ramp(Y(382), Y(388), b.y), 1.2), -low, 0.3)
    # rounded panels in three columns, each one a thin line cut around it
    lines = [[(940, 391), (986, 388), (990, 425), (946, 430)], [(945, 440), (992, 434), (997, 468), (952, 477)], [(953, 487), (1000, 480), (1007, 516), (961, 526)],
             [(998, 387), (1024, 382), (1024, 420), (1005, 423)], [(1002, 434), (1034, 428), (1034, 464), (1010, 468)], [(1010, 480), (1040, 473), (1040, 508), (1017, 513)], [(1020, 524), (1046, 517), (1046, 546), (1026, 553)],
             [(880, 394), (909, 393), (913, 432), (880, 436)], [(880, 446), (916, 444), (920, 480), (880, 486)], [(880, 497), (925, 494), (932, 533), (880, 538)],
             [(900, 552), (1009, 526), (1017, 556), (900, 588)]]
    cuts = np.min([np.abs(draw(b, p, 2.0)) for p in lines], axis=0) - 0.32
    f = cut(f, np.maximum(np.maximum(cuts, 11.3 - az), np.maximum(b.y - Y(386), -low + 0.6)), 0.15)
    # a patch of tiny dots near the bottom
    u, v = b.x - X(935), b.y - Y(556) - 0.258 * (b.x - X(935))
    dots = np.maximum(np.hypot((u / 1.7 % 1 - 0.5) * 1.7, (v / 2.2 % 1 - 0.5) * 2.2) - 0.55, np.maximum(np.abs(u - 17.4) - 17.6, np.abs(v) - 6.4))
    f = cut(f, np.maximum(dots, 11.4 - az), 0.1)
    # ribs down the front and back edges
    f = f + 0.35 * (np.abs((b.y / 2.4) % 1 - 0.5) < 0.24) * (d > -1.2) * (az < 9) * (b.y < Y(392)) * (low > 2)
    # the window goes all the way through
    slot = draw(b, [(919.4, 386), (934, 386), (943, 460), (952.6, 517), (953, 530), (937, 531), (934, 510), (925, 450)], [3.8, 3.8, 20, 20, 3.8, 3.8, 20, 20])
    f = cut(f, slot, 0.4)
    m["poly"].append(skin(b, f, 72000))
    # clear plastic in it
    b = room(916, 956, 384, 534, -11, 11, 0.45)
    slot = draw(b, [(919.4, 386), (934, 386), (943, 460), (952.6, 517), (953, 530), (937, 531), (934, 510), (925, 450)], [3.8, 3.8, 20, 20, 3.8, 3.8, 20, 20])
    m["window"].append(ar.pair(skin(b, both(slot - 0.4, np.abs(b.z - 10.2) - 0.5, 0.2), 4000)))
    # the coils you see through it
    way = [(X(926 + 0.158 * i * 10.6 + (9 if i % 2 else -9)), Y(392 + i * 10.6), 6.0 * (1 if i % 4 < 2 else -1)) for i in range(14)]
    m["steel"].append(tube(np.vstack([np.linspace(a, c, 6, endpoint=False) for a, c in zip(way[:-1], way[1:])]), 0.6, 8))
    # the floor plate
    b = room(914, 1048, 545, 602, -15, 15, 0.42)
    d = draw(b, [(918, 584), (1018, 558), (1021, 565), (1040, 552), (1044, 561), (1039, 567.6), (930, 597.6), (922, 595)], [1.5, 1, 1, 1.5, 2, 2, 2, 2])
    m["poly"].append(skin(b, both(d, np.abs(b.z) - 12.8, 1.0), 20000))


# ---- the flip up sights, both standing ----
def clamp(b, x0, x1):
    az = np.abs(b.z)
    f = both(np.maximum(b.y - Y(155), 24.6 - b.y), az - np.interp(b.y, [24.6, 27.8, 30.7, 34, 40], [9.0, 12.2, 12.2, 9.4, 6.4]), 0.3)
    f = both(f, np.maximum(X(x0) - b.x, np.maximum(b.x - X(x1), (b.x - X(x1 - 9)) * 0.70711 + (b.y - Y(155)) * 0.70711)), 0.3)
    f = join(f, both(box(b, x0 + 1, x0 + 15, 167, 180, 0.5), az - 12.9, 0.3), 0.2)
    # it hugs the rail
    return cut(f, np.maximum(az - np.interp(b.y, [24.4, 25.4, 28.0, 30.8], [8.2, 10.8, 10.8, 8.8]), b.y - 30.8), 0)


def rear(m):
    b = room(742, 796, 142, 186, -15, 15, 0.3)
    f = clamp(b, 773.6, 792)
    f = join(f, both(box(b, 751, 780, 164, 172, 0.5), np.abs(b.z) - 7.4, 0.4), 0.4)
    f = join(f, both(dot(b, 757.6, 162.4) - 5.2, np.abs(b.z) - 6.0, 0.4), 0.4)
    m["sights"].append(skin(b, f, 13000))
    # the bolt head on the clamp
    for w in (1, -1):
        m["studs"].append(screw((X(781.6), Y(173.4), w * 13.0), 2.3, w, 0.4, 0.8))
    # the round knob on each side with ticks around it
    b = room(742, 773, 148, 178, 5, 13, 0.25)
    q, a = dot(b, 757.6, 162.4), np.arctan2(b.y - Y(162.4), b.x - X(757.6))
    f = both(q - 5.9 + 0.2 * (np.cos(a * 30) > 0.3), np.abs(b.z - 8.6) - 3.0, 0.4)
    # a ring of tiny dots and a small screw in the middle
    f = cut(f, np.maximum(np.hypot(q - 4.4, (a * 3 / np.pi % 1 - 0.5) * 4.6) - 0.45, 11.1 - b.z), 0.1)
    f = cut(f, both(np.abs(q - 1.9) - 0.3, 10.9 - b.z, 0.1), 0.1)
    f = cut(f, np.maximum(q - 0.7, 10.6 - b.z), 0.1)
    m["knobs"].append(ar.pair(skin(b, f, 7000)))
    # the post: two legs, a numbered drum, and the ring you look through on top
    b = room(744, 776, 91, 164, -9, 9, 0.25)
    f = both(box(b, 749.6, 770, 143, 158, 0.6), np.abs(b.z) - 5.4, 0.5)
    r = np.hypot(b.x - X(759.4), b.z)
    f = join(f, both(r - 5.7, np.maximum(b.y - Y(119), Y(144) - b.y), 0.4), 0.3)
    knurl = 0.35 * (np.cos(np.arctan2(b.z, b.x - X(759.4)) * 28) > 0.2) * (b.y > Y(130.6)) * (b.y < Y(119.8))
    f = f + knurl * (r > 4.4)
    f = cut(f, np.maximum(np.abs(b.y - Y(131.4)) - 0.35, 5.2 - r), 0.1)
    f = join(f, both(r - 3.6, np.maximum(b.y - Y(114.6), Y(121) - b.y), 0.4), 0.3)
    ring = np.hypot(b.y - Y(103.4), b.z)
    f = join(f, both(np.minimum(ring - 5.0, np.maximum(np.abs(b.z) - 2.6, np.abs(b.y - Y(110)) - 3)), np.abs(b.x - X(757.8)) - 2.1, 0.4), 0.3)
    f = cut(f, ring - np.where(b.x < X(757.8), 1.5 + 0.5 * (X(757.8) - b.x), 1.5), 0.2)
    m["sights"].append(skin(b, f, 18000))


def front(m):
    b = room(1690, 1744, 150, 186, -15, 15, 0.3)
    f = clamp(b, 1713, 1737.6)
    f = join(f, both(box(b, 1702, 1722, 156, 170, 0.6), np.abs(b.z) - 4.6, 0.4), 0.6)
    m["sights"].append(skin(b, f, 12000))
    for w in (1, -1):
        m["studs"].append(screw((X(1721.4), Y(173.4), w * 13.0), 2.3, w, 0.4, 0.8))
        m["studs"].append(screw((X(1703), Y(162.4), w * 7.4), 2.0, w, 1.2, 0.8))
    # a tall ear on each side of the post, with a scooped back
    b = room(1688, 1716, 100, 174, -9, 9, 0.28)
    d = draw(b, [(1696, 103.4), (1709, 103.4), (1711, 108), (1711, 150), (1710, 168), (1706, 171), (1697, 171), (1694, 166), (1695, 158), (1693, 146), (1693.6, 116)], [2, 2, 2, 4, 2, 2, 2, 2, 5, 10, 10])
    az = np.abs(b.z)
    f = both(d, np.maximum(az - 7.0, 4.4 - az), 0.4)
    f = join(f, both(np.maximum(d, np.maximum(b.y - Y(142), Y(157) - b.y)), az - 5, 0.3), 0.4)
    # long shallow grooves down the outside
    for x in (1700, 1705.4):
        f = cut(f, np.maximum(pill(b, x - 1.3, x + 1.3, 109, 140), 6.6 - az), 0.2)
    m["sights"].append(skin(b, f, 16000))
    # the post itself
    y = np.array([Y(150), Y(134), Y(133.9), Y(118), Y(117.9)])
    m["steel"].append(tube(np.array([(X(1703) + 0.001 * i, v, 0) for i, v in enumerate(y)]), np.array([2.2, 2.2, 1.0, 1.0, 0.01]), 20))


PARTS = {
    "sr15-body": body, "sr15-guard": guard, "sr15-muzzle": muzzle, "sr15-stock": stock, "sr15-grip": grip, "sr15-mag": magazine,
    "sr15-sight-rear": rear, "sr15-sight-front": front, "sr15-sling-socket": socket, "sr15-underrail": underrail,
}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
