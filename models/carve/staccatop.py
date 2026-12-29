# a staccato p, traced off the maker's straight photo. x runs from the back of the magwell to the muzzle, y up with zero at the middle of the
# barrel, z toward the right hand side. millimetres. use: python staccatop.py folder [names]
import sys

import numpy as np
from scipy import ndimage

from plain import glue, mirror, skin, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded

arc = lambda *p, n=30: curve(list(p), n, closed=False)
pair = lambda p: glue(p, mirror(p, 2))


# how far every spot of a block is from an outline seen from the side
def flat(b, points):
    s = Sheet.__new__(Sheet)
    s.a, s.b = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    s.shape = s.a.shape
    return s.outline(points)[:, :, None]


# a shape from the side whose edges roll over. half is how thick, deep how far in the roll starts, much how far it goes.
# ends is the outline to roll over when that's not all of them
def pillow(d, z, half, deep, much=1.0, soft=0.4, ends=None):
    t = np.clip(1 + np.minimum(d if ends is None else ends, 0) / deep, 0, 1)
    return both(d, (np.abs(z) - half * (1 - much * (1 - np.sqrt(np.maximum(1 - t * t, 0))))) * 0.85, soft)


# little random bumps like sprayed on grit
def grit(b, size=0.27, tall=0.16):
    n = np.random.default_rng(4).standard_normal(b.shape, dtype=np.float32)
    n = ndimage.gaussian_filter(n, size / b.step)
    return -tall * np.tanh(1.8 * n / n.std())


# a round button head screw lying on a side, with a hex socket or a star shaped one
def button(at, r, tall, sock, w=1, count=4000, star=False):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 * w - 3), (x0 + r + 1, y0 + r + 1, z0 * w + 3), 0.26)
    u, v = b.x - x0, b.y - y0
    d, h = np.hypot(u, v), b.z * w - z0
    f = both(d - r, np.maximum(h - tall * (1 - 0.5 * (d / r) ** 2.4), -2 - h), 0.25)
    hexa = np.max([np.abs(u * np.cos(a) + v * np.sin(a)) for a in np.radians([0, 60, 120])], axis=0) - sock
    if star:
        hexa = d - sock - 0.17 * sock * np.cos(6 * np.arctan2(v, u))
    return skin(b, cut(f, np.maximum(hexa, tall - 1.6 - h), 0.12), count)


# ---- slide ----
SIDE, TOP, NOSE = 11.6, 12.4, 10.4
SLIDE = [(27.9, -14.2), (28.2, -9.5), (28.6, -6), (30.2, 0), (31.8, 4), (33.2, 7), (33.8, 10), (34.2, 12), (203.4, 12), (204.8, 11.2), (205.5, 7.5), (205.7, 6), (205.7, -8.5), (205.3, -14), (205.2, -19.1), (204.9, -22.3), (204.3, -23.8), (203.4, -24.1), (125, -24.1), (125, -14.2)]
PORT = rounded([(95.7, 16), (95.7, -4.1), (125.6, -4.1), (125.6, 16)], [0.2, 2.6, 3.8, 0.2])
RELIEF = rounded([(91.4, 4.2), (91.4, -1), (94, -4.1), (99, -4.1), (99, 16), (92.6, 16), (92.6, 11), (94.8, 9.8), (95, 6.4)], [0.6, 2, 3, 0.2, 0.2, 0.2, 0.6, 1, 1])
# what the optic plate fills
DECK = [(30, 7.0), (42.7, 7.0), (43.1, 5.3), (88.5, 5.3), (89.6, 13), (89.6, 20), (30, 20)]


# how far a spot is from the round top. below the middle the sides just run straight down
crown = lambda b: np.hypot(np.maximum(b.y + 1, 0), b.z) - TOP


# the slanted pocket with deeper round ended slots in it. at is where the pocket's lower left corner sits, on the slant
def scallops(b, f, u0, u1, low, first, count, top=6.4, side=SIDE, pitch=7.33, lean=0.3):
    u, az = b.x - lean * b.y, np.abs(b.z)
    tilt = 1 / np.hypot(1, lean)
    pocket = both(both((np.abs(u - (u0 + u1) / 2) - (u1 - u0) / 2) * tilt, np.maximum(low - b.y, b.y - top + 1.2), 2.4), side - 0.6 - az, 0.7)
    f = cut(f, pocket, 0.25)
    mids = first + pitch * np.arange(count)
    # thin raised lines between the slots
    for m in np.append(mids, mids[-1] + pitch) - pitch / 2:
        line = both((np.abs(u - m) - 0.62) * tilt, np.maximum(low + 3.5 - b.y, b.y - top + 1.2), 0.2)
        f = np.minimum(f, both(np.maximum(line, side - 2 - az), np.maximum(az - side + 0.12 + 0.5 * np.abs(u - m), crown(b)), 0.1))
    for m in mids:
        # straight sides with a round bottom end, flat at the top
        x = (u - m) * tilt
        slot = np.where(b.y > low + 3.3, np.abs(x) - 2.75, np.hypot(x, b.y - low - 3.3) - 2.75)
        f = cut(f, both(both(slot, b.y - top, 1.2), side - 1.25 - az, 0.5), 0.2)
    return f


def slide(m):
    b = Block((26, -26, -13), (207, 14, 13), 0.42)
    az, r = np.abs(b.z), np.hypot(b.y, b.z)
    upper = both(both(az - SIDE, crown(b), 0.15), np.maximum(-14.2 - b.y, b.y - 11.4), 0.2)
    # the nose steps in, on a slant
    upper = cut(upper, both(NOSE - az, 191.2 + 0.3 * b.y - b.x, 1.4), 0.2)
    tunnel = np.maximum(np.hypot(b.y + 15.1, b.z) - 9.0, 125 - b.x)
    f = both(join(upper, tunnel, 0.5), flat(b, SLIDE), 0.4)
    f = scallops(b, f, 45.1, 83.0, -11.6, 53.4, 4)
    f = scallops(b, f, 156.1, 186.6, -11.0, 163.8, 3)
    # room for the optic plate, and the opening on the right
    f = cut(f, flat(b, DECK), 0.1)
    f = cut(f, both(flat(b, PORT), -5.4 - b.z, 0.6), 0.25)
    f = cut(f, both(flat(b, RELIEF), SIDE - 0.62 * (b.x - 91.2) - b.z, 0.4), 0.2)
    # holes in the nose for the barrel and the spring
    f = cut(f, np.maximum(r - 8.2, 110 - b.x), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 15.1, b.z) - 7.0, 150 - b.x), 0.3)
    # the slot under the front sight
    f = cut(f, both(flat(b, [(194, 9.75), (201.4, 9.75), (200.3, 13), (195.1, 13)]), az - 20, 0), 0.05)
    # the plate in the back with the firing pin in it
    back = b.x - np.interp(b.y, [-14.2, -9.5, -6, 0, 4, 7], [27.9, 28.2, 28.6, 30.2, 31.8, 33.2])
    stop = both(az - 4.9, np.abs(b.y + 3.4) - 8.6, 0.4)
    f = cut(f, np.maximum(np.abs(stop) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 76000))


# the bright barrel where it shows in the opening
def hood(m):
    b = Block((94, -10, -10), (130, 11, 11), 0.34)
    r = np.hypot(b.y, b.z)
    f = both(r - 9.25, np.maximum(np.where(b.y > 4.2, 95.9, 97.1) - b.x, b.x - 129), 0.4)
    m["stainless"].append(skin(b, f, 9000))


# the ring at the muzzle and the end of the spring rod
def muzzle(m):
    b = Block((184, -9, -9), (207, 9, 9), 0.36)
    r = np.hypot(b.y, b.z)
    f = both(r - 8.0, np.maximum(b.x - 205.5, 185 - b.x), 0.5)
    f = cut(f, np.maximum(r - np.interp(b.x, [203.6, 205.5], [4.55, 7.0]), 186 - b.x), 0.15)
    m["stainless"].append(skin(b, f, 12000))
    m["bore"].append(plug((187, 202.6), 0, 4.7))
    b = Block((190, -23, -8), (206, -7, 8), 0.36)
    r = np.hypot(b.y + 15.1, b.z)
    f = both(r - 5.7, np.maximum(b.x - 204.0, 191 - b.x), 0.7)
    f = cut(f, np.maximum(np.abs(r - 4.6) - 0.25, 203.4 - b.x), 0.1)
    m["stainless"].append(skin(b, f, 5000))
    m["bore"].append(plug((191, 199), -15.1, 7.2))


# a plain black disc deep inside a hole
def plug(x, y, r):
    b = Block((x[0] - 1, y - r - 1, -r - 1), (x[1] + 1, y + r + 1, r + 1), 0.4)
    return skin(b, both(np.hypot(b.y - y, b.z) - r, np.abs(b.x - sum(x) / 2) - (x[1] - x[0]) / 2, 0.1), 1200)


# ---- optic plate and sights ----
PLATE = [(33.35, 7.15), (42.8, 7.15), (43.3, 5.42), (88.35, 5.42), (89.3, 11.2), (88.9, 11.6), (45, 11.8), (45, 10), (34, 10), (33.7, 9)]


def plate(m, shape=PLATE, move=0):
    b = Block((32 + move, 4, -13), (91 + move, 13, 13), 0.3)
    f = both(both(flat(b, shape), np.abs(b.z) - SIDE, 0.2), crown(b) - 0.25, 0.4)
    # its middle reaches down into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(np.maximum(flat(b, shape) - 0.35, np.abs(b.z) - 10), crown(b) + 0.6))
    f = cut(f, flat(b, [(x + move, y) for x, y in ((45.8, 7.65), (57.6, 7.65), (56.2, 11.7), (56.2, 13), (47.7, 13), (47.7, 10.1))]), 0.05)
    m["receiver"].append(skin(b, f, 14000))


# the rear sight: a tall block with a square notch and a long nose that slopes down
def rear(m):
    shape = [(34, 10.15), (35.3, 14.7), (37.1, 20), (38.2, 21), (45.8, 21), (46.7, 20.2), (46.6, 16.2), (47, 15.7), (55.6, 12.3), (56.3, 11.7), (57.7, 7.6), (45.7, 7.6), (47.6, 10.15)]
    b = Block((33, 7, -10), (59, 22, 10), 0.3)
    az = np.abs(b.z)
    line = np.interp(b.x, [34, 46, 57.5], [16.2, 15, 9.0])
    half = 8.6 - 0.75 * np.clip(b.y - line, 0, None) * np.interp(b.x, [44, 48], [0.35, 1]) - 0.9 * np.clip(b.y - 19.4, 0, None)
    f = both(flat(b, shape), (az - half) * 0.85, 0.25)
    f = cut(f, both(az - 1.6, 17.6 - b.y, 0.1), 0.1)
    # fine lines across the back, and the lock screw in the nose
    back = b.x - np.interp(b.y, [10, 14.7, 20], [34, 35.3, 37.1])
    f = cut(f, both(back - 0.35, np.abs((b.y / 0.9) % 1 - 0.5) * 0.9 - 0.2, 0.1) + 9 * ((b.y < 10.8) | (b.y > 19.6)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 51.6, b.z) - 1.7, 12 - b.y), 0.15)
    m["sights"].append(skin(b, f, 14000))


def front(m):
    shape = np.vstack([[(190.1, 11.4), (190.2, 14), (190.7, 17.7), (191, 18.1), (192, 18.1)], arc((192.6, 17.5), (194, 16.6), (196.8, 16.2), (199.6, 16.5), (201.2, 17.4), n=12), [(201.9, 17.7), (202.9, 17.4), (203.3, 16.5), (203.1, 14.4), (203.2, 11.4)]])
    b = Block((189, 8.5, -6), (205, 19, 6), 0.3)
    az = np.abs(b.z)
    f = both(flat(b, shape), az - np.interp(b.y, [13, 14.4], [3.1, 1.75]), 0.2)
    f = np.minimum(f, both(flat(b, [(193.9, 9.7), (201.5, 9.7), (200.4, 12), (195, 12)]), np.maximum(az - 5.2, crown(b)), 0.1))
    rod = np.hypot(b.y - 16.9, b.z) - 0.8
    m["sights"].append(skin(b, cut(f, rod, 0.05), 9000))
    m["fiber"].append(skin(b, both(rod + 0.04, np.abs(b.x - 196.8) - 6.3, 0.1), 2500))


# ---- frame ----
FRONT = [(90.4, -14.35), (186.6, -14.35), (186.6, -26.9), (186, -27.7), (185.2, -28.2), (90.4, -28.6)]
REAR = np.vstack([[(28.1, -14.35), (91, -14.35), (91, -28.6), (62, -28.6), (62, -43.8), (31.7, -43.8), (31, -40)], arc((29.6, -36.4), (27.2, -33), (23, -31.8), n=8), [(18.6, -29.5)], arc((17.3, -27), (17.0, -24.6), (18.3, -21.3), n=8), [(20, -20.9), (23.7, -20), (25.6, -19.2), (27.2, -17.2)]])


# the front half with its rail. start is where the groove begins, tip where its end is cut wider, slot the cut across
def rail(b, front, start, tip, slot):
    az = np.abs(b.z)
    dust = both(both(flat(b, front), az - 12.0, 0.4), (az - 12) * 0.6 + (-26.4 - b.y) * 0.8, 0.3)
    # the long groove a light clamps to, pointed at the back
    deep = 2.5 * ramp(start, start + 6.4, b.x)
    groove = az - 12.0 + deep - 1.45 * np.maximum(np.clip(b.y + 24.6, 0, None), np.clip(-24.6 - b.y, 0, None) * 1.1)
    dust = cut(dust, np.maximum(-groove, start - b.x), 0.15)
    dust = cut(dust, np.maximum(np.maximum(tip - b.x + 0.7 * np.abs(b.y + 25.9), np.abs(b.y + 25.8) - 1.5), 10.2 - az), 0.4)
    return cut(dust, np.maximum(np.abs(b.x - slot) - 2.55, b.y + 26.6), 0.1)


def frame(m):
    b = Block((15, -46, -13), (188, -13, 13), 0.42)
    az = np.abs(b.z)
    dust = rail(b, FRONT, 131.6, 181.2, 170.2)
    # behind that it's a bit slimmer, and narrows into the tang
    d = flat(b, REAR)
    half = np.interp(b.x, [17, 24, 32], [8.6, 10.2, 11.0])
    back = pillow(d, b.z, half, 2.4, 0.22 * ramp(34, 26, b.x), 0.4)
    # the scoop on the tail carries on into it
    back = cut(back, both(az - half + 2.4, np.interp(b.x, [16, 22, 28], [-24.2, -22, -17]) - b.y, 1.4), 0.4)
    # the notch between the two
    back = cut(back, np.maximum(np.abs(b.x - 89.2) - 1.2, 9.4 - az), 0.15)
    f = join(dust, back, 0.1)
    f = np.minimum(f, both(az - 9.8, np.maximum(np.abs(b.x - 107.5) - 76.5, np.abs(b.y + 14.6) - 0.9)))
    f = cut(f, np.maximum(np.hypot(b.y + 15.1, b.z) - 9.3, 110 - b.x), 0.2)
    # a slot for the hammer, and the hole that carries on down into the grip
    f = cut(f, both(np.maximum(az - 4.3, b.x - 48), -24 - b.y, 0.6), 0.3)
    f = cut(f, both(az - 9, np.abs(b.x - 50 - 0.3 * (b.y + 44)) - 14, 3) + 99 * (b.y > -31), 0.4)
    # a seat for the round pin, and the small one behind the safety
    f = cut(f, np.maximum(np.hypot(b.x - 108.3, b.y + 19.9) - 2.95, 10.8 - az), 0.1)
    m["receiver"].append(skin(b, f, 46000))
    for w in (1, -1):
        m["hard"].append(pin((32.4, -19.2, 11.2), 1.9, 0.5, w))
    m["hard"].append(pin((108.3, -19.9, 11.6), 2.6, 1.0, 1))


# a pin head with a soft dome
def pin(at, r, tall, w=1):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 * w - 2.5), (x0 + r + 1, y0 + r + 1, z0 * w + 2.5), 0.3)
    d, h = np.hypot(b.x - x0, b.y - y0), b.z * w - z0
    return skin(b, both(d - r, np.maximum(h - tall * (1 - 0.6 * (d / r) ** 2), -1.6 - h), 0.3), 1600)


# ---- hammer, safeties, slide stop ----
HAMMER = [(28.4, -9.5), (27.2, -7.4), (26.3, -6.5), (20.8, -3), (19.3, -1.3), (19, 0.5), (19.2, 2.9), (20.1, 4.3), (21.1, 4.9), (22.4, 5.6), (24.2, 5.8), (26, 5.6), (28.4, 4.3), (30.3, 4.4), (31.3, 5.2), (32.2, 5.1), (33.6, 0), (33.4, -14), (36, -17), (35.6, -21.6), (31, -23), (26.6, -21), (25.6, -18), (26.4, -15.4), (28.2, -13.2)]
LOOP = curve([(28.4, -4.9), (25, -3), (22.1, -1.1), (20.8, 0.6), (21.1, 2.6), (22.8, 4), (24.8, 3.9), (27.6, 2.2), (30, 0.7), (29.6, -1.8)], 60)


def hammer(m):
    b = Block((17, -24, -5), (38, 7, 5), 0.32)
    d = flat(b, HAMMER)
    f = cut(both(d, np.abs(b.z) - 3.7, 0.5), flat(b, LOOP), 0.4)
    # teeth around the thumb end
    turn = np.arctan2(b.y - 1.4, b.x - 24.4)
    f = cut(f, np.maximum(np.abs((turn / 0.3) % 1 - 0.5) * 1.6 - 0.4, -0.3 - d) + 9 * ((b.x > 26.5) | (b.y < -1.5)), 0.2)
    m["hard"].append(skin(b, f, 14000))


TAIL = np.vstack([[(17.4, -20.8), (14, -20.8), (9.8, -20.2), (6.4, -19.9), (5, -20.6), (4.8, -22.4), (5.3, -23.3), (7.4, -24.7), (18, -29.3)], arc((16.7, -27), (16.4, -24.6), (17.5, -21.4), n=8)])
PALM = np.vstack([arc((23.4, -32.4), (26.2, -35.3), (27.8, -39), (28.2, -42.4), (27.2, -47.2), (24.8, -51.2), n=24), [(22.4, -52.3), (16.8, -63.2), (17, -64.2), (18.5, -64.9), (22.6, -65), (24.6, -63.8), (32, -50), (40, -50), (40, -36), (32, -31)]])


def beavertail(m):
    b = Block((3, -31, -11), (21, -18, 11), 0.26)
    half = np.interp(b.x, [5, 10, 17], [6.4, 7.6, 8.8])
    f = pillow(flat(b, TAIL), b.z, half, 2.6, 0.3, 0.5)
    # a scoop along the top with a lip on both sides
    floor = np.interp(b.x, [5, 8, 13, 18], [-20.6, -22.2, -23.6, -24.6])
    f = cut(f, both(np.abs(b.z) - half + 2.4, floor - b.y, 1.4), 0.4)
    # carries on inside the frame, behind the gap
    f = np.minimum(f, both(flat(b, [(15, -22.8), (20, -22.4), (20, -29.2), (15, -28)]), np.abs(b.z) - 6.4))
    m["hard"].append(skin(b, f, 14000))
    b = Block((15, -67, -11), (42, -30, 11), 0.3)
    f = pillow(flat(b, PALM), b.z, np.interp(b.y, [-65, -50, -34], [7.6, 8.4, 9.4]), 6, 0.45, 0.5)
    m["hard"].append(skin(b, f, 14000))


PADDLE = np.vstack([arc((22.4, -28), (20.6, -26.8), (20.2, -25), (21.2, -23.3), (24, -22), n=16), arc((30, -19.9), (36, -18), (41, -16.3), (45, -15.6), n=12), [(57.4, -15.6), (58.4, -16.2), (57.6, -18.2), (56, -19.8)], arc((46, -19.8), (42, -20.5), (34, -23.4), (26, -26.5), n=14)])
WING = [(22, -27.6), (21.4, -24), (44.8, -17), (45, -22), (44.6, -26), (43.4, -29.4), (40.7, -32.4)]


def safety(m):
    b = Block((18, -34, 9), (61, -14, 20.5), 0.26)
    f = both(flat(b, WING), np.maximum(b.z - 13.2, 10.6 - b.z), 0.3)
    # the ledge for a thumb leans out, with fine steps along its top
    drop = np.interp(b.x, [21.2, 24, 30, 36, 41, 45, 57.4], [-23.3, -22, -19.9, -18, -16.3, -15.6, -15.6]) - b.y
    out = np.interp(b.x, [20, 26, 44, 58], [14.6, 15.6, 19, 19]) - 0.5 * np.clip(2.6 - drop, 0, None)
    f = join(f, both(flat(b, PADDLE), np.maximum((b.z - out) * 0.9, 11 - b.z), 0.6), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs((drop / 0.62) % 1 - 0.5) * 0.62 - 0.13, out - 0.3 - b.z), np.maximum(drop - 2.5, 31 - b.x)), 0.05)
    m["hard"].append(pair(skin(b, f, 9000)))


STOP = np.vstack([arc((112.2, -19.9), (110.6, -16.6), (107, -15.6), n=8), [(98, -15.1), (79.4, -15.0), (78.6, -15.8), (78.6, -20), (79.6, -21), (88.4, -21), (90, -20)], arc((98, -20.4), (103.4, -21.6), (106.2, -23.4), (109, -23.7), (111.4, -22.2), n=10)])


# only on the left: the lever that holds the slide back
def leftside(m):
    b = Block((76, -26, -19), (115, -13, -10), 0.24)
    out = -b.z - np.interp(b.x, [88, 92], [16.2, 13.8])
    f = both(flat(b, STOP), np.maximum(out, b.z + 10.8), 0.35)
    f = cut(f, both(np.abs((b.x / 1.25) % 1 - 0.5) * 1.25 - 0.32, -out - 0.45, 0.05) + 9 * (b.x > 88), 0.05)
    m["hard"].append(skin(b, f, 9000))
    m["hard"].append(pin((108.3, -19.9, 13.6), 2.7, 0.7, -1))


# the round checkered magazine button on the left. it stays with the grip
def release(m):
    b = Block((70, -54, -19), (83, -41, -9), 0.22)
    r = np.hypot(b.x - 76.4, b.y + 47.3)
    f = both(r - 4.7, np.maximum(-b.z - 16.6, b.z + 10), 0.5)
    for v in (b.x + b.y, b.x - b.y):
        f = cut(f, both(np.abs((v / 1.7) % 1 - 0.5) * 1.2 - 0.2, 16.2 + b.z, 0.05) + 9 * (r > 3.9), 0.05)
    m["hard"].append(skin(b, f, 7000))


# ---- trigger ----
BLADE = np.vstack([[(102.0, -29.3)], arc((100.1, -32.4), (98.4, -35.8), (97.5, -40), (97.7, -43.6), (99, -47.6), (102.3, -52.4), n=24), [(95, -52.6), (92.6, -51), (90.8, -48.9), (88.6, -45.4), (88.6, -37.4), (90.6, -33.2), (93.4, -30.6), (96, -29.6)]])
HOLES = ([(95.8, -36.5), (89.9, -36.5), (90.9, -33.8), (93.2, -31.7), (95.1, -30.8), (98.3, -30.8), (97.3, -33)], [(95.5, -43.9), (89.4, -43.9), (89.4, -38), (95.5, -38)], [(98.3, -50.8), (95.1, -50.8), (92.3, -49), (91.3, -47.6), (89.8, -45.2), (95.8, -45.2), (97, -48)])


def trigger(m):
    b = Block((86, -54, -5), (104, -28, 5), 0.32)
    f = both(flat(b, BLADE), np.abs(b.z) - 3.6, 0.5)
    for h in HOLES:
        f = cut(f, flat(b, rounded(h, 0.5)), 0.2)
    m["trigger"].append(skin(b, f, 16000))


# ---- grip ----
OUTER = np.vstack([arc((48.6, -21.4), (55, -18.6), (62, -17.3), (68, -17.7), (72.6, -18.8), (75.4, -21), (76.4, -24), (77.6, -27.2), (80, -28.4), n=40), [(90.6, -28.4), (132, -28.45), (131.4, -28.8)],
                   arc((129.5, -29.8), (126.6, -32.8), (125.1, -36), (124.9, -39), n=10), [(125.1, -53), (124.3, -55), (122.8, -56.2), (118, -56.3), (115.4, -55.2), (112.9, -54.8), (97.3, -55), (92.5, -54.1)],
                   arc((88.8, -53.9), (84.5, -54.1), (80, -55.6), (76, -59.8), (74.3, -64.7), (72.9, -69.3), (72.4, -73.4), (71.2, -77.4), n=30), [(60.8, -112.4), (58.6, -119.4), (6.4, -108.4), (5, -106), (21.1, -65.2), (24.4, -63.4), (28.6, -54), (31, -48.4), (32, -43.9), (39.8, -43.8)]])
LIP = np.vstack([[(39, -46), (36.4, -43.9), (36.4, -36.4)], arc((40.4, -33), (43.6, -29), (45.2, -23), n=10), [(46, -21), (52, -21), (42, -46)]])
BOW = np.vstack([arc((86, -41), (87.2, -36), (90.2, -32.3), (94.4, -29.7), (98, -29), n=16), [(110.1, -29)], arc((113.8, -30), (117.4, -32.3), (120.2, -36.2), (121.2, -41), (119.8, -46.5), (116.1, -50.5), (111.1, -52.3), n=30), [(97, -52.6)], arc((93.6, -51.5), (89, -47.6), (86.6, -44), n=8)])
PANEL = rounded([(50.4, -23.6), (52.6, -21.5), (56, -20.6), (62, -20.1), (67, -20.5), (71, -21.5), (73.2, -23.2), (73.7, -25.6), (72.4, -30.8), (71, -32.1), (67, -32.9), (63, -34.6), (60.5, -36.8), (60, -38.8), (61, -40.6), (64, -42.2), (66.4, -43.2), (67.2, -45), (67.4, -48), (69.2, -50.4), (69.8, -52.4), (69.2, -54.3), (67.6, -55.1), (63.8, -55.5), (61.6, -56.8), (60, -60), (58.4, -64), (57.9, -67), (59, -69.6), (61.8, -72.6), (63.4, -74.4), (63.4, -76.4), (52.6, -113), (50.4, -114.4), (16.4, -107), (14.2, -103.6), (33.8, -51.6), (35.4, -49.8), (39.4, -49.4), (40.8, -47.6)], 0.9)
# the rough strips down the back and front of the grip
STRIPS = ([(18, -65.4), (23.4, -65.4), (7.8, -105.4), (0, -105.4)], [(68.4, -77.3), (76, -77.3), (64, -113.4), (57.2, -113.4), (66.6, -79.4)])
CATCH = np.vstack([arc((70.7, -46.6), (71.4, -44.8), (74, -44), (76.8, -44.7), (79.8, -44.3), (82, -45.8), (83.2, -48.2), (82.4, -51), (80, -52.6), (77.4, -51.8), (75.2, -50.2), (72.4, -49.2), n=60)])


# everything a grip is traced from. ends is the outline without its bottom, so only the front and back roll over
GRIP = dict(outer=OUTER, ends=np.vstack([OUTER[:-9], [(48, -155), (-14, -155)], OUTER[-7:]]), lip=LIP, bow=BOW, panel=PANEL, strips=STRIPS, catch=CATCH, lock=(80.3, -48.8), screw=(61, -29.2), pin=(122.3, -31.9), move=0, wide=10.2, star=False,
            top=[(133, -28.5), (62, -28.5), (62, -43.8), (0, -43.8), (0, -200), (133, -200)], well=(32.5, 19.2), low=(3, -121, -18), high=(133, -16, 18))


# the grip without its rough patches
def hold(b, g=GRIP):
    x = b.x - g["move"]
    # thick where the hand goes, thin around the trigger
    hand = ramp(92, 66, x - 0.27 * np.clip(b.y + 50, None, 6))
    half = 6.0 + g["wide"] * hand + 0.6 * ramp(-40, -20, b.y) * hand
    half = np.where(b.y > -34, np.maximum(half, 11.8 * ramp(-34, -28.5, b.y)), half)
    deep = 2 + 9 * hand * ramp(-30, -58, b.y)
    f = pillow(flat(b, g["outer"]), b.z, half, deep, 0.12 + 0.56 * hand * ramp(-30, -58, b.y), 0.9, flat(b, g["ends"]))
    f = join(f, both(flat(b, g["lip"]), np.abs(b.z) - 12.6, 0.3), 0.2)
    f = cut(f, flat(b, g["bow"]), 0.8)
    # a shallow scoop for the fingers under the button
    return cut(f, np.sqrt((x - 70) ** 2 + ((b.y + 66) * 0.7) ** 2 + (np.abs(b.z) - 28) ** 2) - 14.4, 2)


def grip(m, g=GRIP, shape=hold):
    b = Block(g["low"], g["high"], 0.46)
    az = np.abs(b.z)
    f = shape(b, g)
    side = np.maximum(flat(b, g["panel"]), 6 - az)
    rough = np.min([side] + [np.broadcast_to(flat(b, s), side.shape) for s in g["strips"]], axis=0)
    hole = np.hypot(b.x - g["screw"][0], b.y - g["screw"][1]) - 4.9
    # the rough patches sit in shallow pockets of their own
    patch = both(f + 0.12 + grit(b), np.maximum(rough + 0.04, -1.6 - f), 0.1)
    m["grip"].append(skin(b, cut(patch, hole, 0.1), 125000))
    f = cut(f, np.maximum(rough, -1.2 - f), 0.1)
    # room for the metal frame on top and the magazine from below
    f = cut(f, np.maximum(az - 11.2, -flat(b, g["top"])), 0.1)
    mid, long = g["well"]
    f = cut(f, both(both(az - 11.6, np.abs(b.x - mid - 0.325 * (b.y + 112)) - long, 4), b.y + 42, 0.4), 0.5)
    f = cut(f, both(az - 4.2, np.abs(b.x - 88 - g["move"]) - 7, 0.4) + 99 * (np.abs(b.y + 41) > 11), 0.4)
    # seats for the screws and the magazine catch
    lx, ly = g["lock"]
    f = cut(f, np.maximum(hole, g["wide"] + 3.4 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - g["pin"][0], b.y - g["pin"][1]) - 2.7, 3.6 - az), 0.2)
    f = cut(f, np.maximum(flat(b, g["catch"]), 7 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - lx + 3.9, b.y - ly - 1.5) - 4.95, 7 + b.z), 0.1)
    m["poly"].append(skin(b, f, 60000))
    # the catch itself, flush in its seat
    c = Block((lx - 11.3, ly - 5.2, 6), (lx + 4.7, ly + 5.8, 17), 0.24)
    seat, skin_ = flat(c, g["catch"]), shape(c, g)
    f = both(seat + 0.3, np.maximum(skin_ + 0.5, 7 - c.z), 0.3)
    f = np.minimum(f, both(seat - 0.3, np.abs(c.z - 8) - 0.9))
    m["hard"].append(skin(c, cut(f, np.maximum(np.hypot(c.x - lx, c.y - ly) - 2.3, -skin_ - 1.8), 0.1), 5000))
    m["screws"].append(button((lx, ly, 6.0 + g["wide"] * float(ramp(92, 66, np.float64(80))) - 1.4), 2.0, 0.6, 0.9))
    for w in (1, -1):
        m["screws"].append(button((*g["screw"], g["wide"] + 5.2), 4.0, 1.4, 1.75, w, 5000, g["star"]))
        m["screws"].append(button((*g["pin"], 4.6), 1.6, 0.6, 0.8, w, 2000))


# ---- magwell and magazine ----
FUNNEL = np.vstack([arc((8, -105.4), (4.9, -106.2), (2.7, -107.4), (1.2, -110), (0, -115.4), (1.4, -117.5), (4.1, -119.1), n=20), [(14, -122.5), (27.6, -125.9), (29, -125.8), (31.4, -124.6)], arc((33, -124), (36, -123.8), (41, -125), (44.4, -127), (47, -129.8), (49, -130.8), n=20), [(55, -131), (60, -130.4)], arc((64.8, -129.2), (66.3, -127.6), (66.8, -125), (66.4, -121.4), (64.6, -118.4), (62.4, -115.6), (60.4, -114.2), n=20), [(56, -118)]])


def magwell(m):
    b = Block((-2, -133, -20), (69, -103, 20), 0.34)
    az = np.abs(b.z)
    low = -105.4 - 0.262 * (b.x - 8) - b.y
    # only the front and back are round, the top and bottom are cut straight across
    ends = np.maximum(np.interp(low, [0, 0.6, 2.8, 7.9, 10.4], [5, 2.7, 1.2, 0, 1.4]) - b.x, b.x - np.interp(low, [-5.5, -4.3, -1.8, 0.7, 4.3, 7, 9], [60.4, 62.4, 64.6, 66.4, 66.8, 66.3, 65]))
    f = pillow(flat(b, FUNNEL), b.z, 17.6 + 1.4 * ramp(0, 13, low), 15, 0.62, 0.8, ends)
    # fine steps that run around the upper half
    f = f + 0.26 * np.where((low > 0.8) & (low < 9.4), np.abs(((low - 0.8) / 1.23) % 1 - 0.5) * 2, 0)
    f = cut(f, np.minimum(hold(b) - 0.05, np.maximum(flat(b, [(40, -100), (62.6, -100), (62.2, -117), (40, -117)]), az - 11)), 0.15)
    # it opens up toward the bottom so a magazine finds its way
    wide = 1.0 + 0.32 * np.clip(low - 7, 0, None)
    f = cut(f, both(az - 11.4 - wide, np.abs(b.x - 32.5 - 0.3 * (b.y + 112)) - 19.4 - wide, 6), 0.5)
    f = cut(f, np.maximum(np.hypot(b.x - 14.5, b.y + 112.8) - 1.95, 14 - az), 0.1)
    m["hard"].append(skin(b, f, 32000))
    for w in (1, -1):
        m["screws"].append(pin((14.5, -112.8, 16.8), 1.7, 0.7, w))


PAD = rounded([(14, -119), (14, -124.4), (45, -132), (50.6, -132.3), (53.4, -131), (56, -127)], [0.4, 1.0, 5, 3, 2, 0.4])


def magazine(m):
    b = Block((8, -134, -13), (62, -46, 13), 0.42)
    az = np.abs(b.z)
    mid = 32.5 + 0.325 * (b.y + 112)
    # the tube, a bit slimmer near the top
    tube = both(both(az - 10.9 + 3.2 * ramp(-66, -50, b.y), np.abs(b.x - mid) - 17.6, 3), np.maximum(b.y + 48 - 0.2 * (b.x - 50), -120 - 0.25 * (b.x - 14) - b.y), 0.4)
    m["stainless"].append(skin(b, tube, 9000))
    b = Block((12, -134, -15), (58, -117, 15), 0.26)
    az = np.abs(b.z)
    f = pillow(flat(b, PAD), b.z, 12.6, 7, 0.4, 0.7, np.maximum(14 - b.x, b.x - 54))
    grooves = both(np.abs((b.x / 1.6) % 1 - 0.5) * 1.6 - 0.35, np.maximum(12.0 - az, np.abs(b.x - 39) - 6), 0.05)
    f = cut(f, np.maximum(grooves, np.abs(b.y + 125.8 + 0.25 * (b.x - 38)) - 2.4), 0.1)
    m["magazine"].append(skin(b, f, 14000))


class Parts(dict):
    # makes room for a kind of part the first time it shows up
    def __missing__(self, k):
        self[k] = []
        return self[k]


# builds each file out of its pieces. a piece's own name works too, for a quick look at just that
def build(gun, files, out, names):
    pieces = {p.__name__: [p] for ps in files.values() for p in ps}
    for name in names or files:
        m = Parts()
        for piece in files.get(name) or pieces[name]:
            piece(m)
        write(f"{out}/{gun}-{name}.glb", {k: glue(*v) for k, v in m.items()})


FILES = {"body": [slide, hood, muzzle, frame, hammer, beavertail, safety, leftside, trigger], "grip": [grip, release], "magwell": [magwell], "mag": [magazine], "plate": [plate, rear], "sight": [front]}

if __name__ == "__main__":
    build("staccatop", FILES, sys.argv[1], sys.argv[2:])
