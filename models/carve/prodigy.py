# a springfield 1911 ds prodigy 4.25, traced off the maker's photos of both sides. x runs from the tip of the beavertail to the muzzle, y up
# with zero at the middle of the barrel, z toward the right hand side. millimetres. use: python prodigy.py folder [names]
import sys

import numpy as np

from plain import mirror, skin
from solid import Block, both, curve, cut, join, ramp, rounded
from staccatop import CATCH, arc, build, flat, grip as double, grit, hold, pillow, pin, plug, rail


# the photo looks down a little, so what's out on the side sits lower in it. points were read at the slide's side, this moves them to depth z
def deep(points, z):
    return [(x, y - 0.1317 * (11.7 - z)) for x, y in points]


# ---- slide ----
SIDE, ROUND, MID = 11.7, 12.1, 0.55
crown = lambda b: np.hypot(np.maximum(b.y - MID, 0), b.z) - ROUND
ENDS = [(25.3, -14.7), (25.2, -10), (25.6, -5), (26.7, 0), (28.4, 3.2), (29.8, 6.6), (31, 14), (195.8, 14), (196.8, 12.2), (197.6, 8), (198.1, 3), (198, -7), (197.5, -14), (197.2, -20), (196.7, -22.4), (195.8, -23.5), (122, -23.6), (122, -14.7)]
# the wide part ends early under the nose, in a curve
WIDE = np.vstack([[(20, -14.5), (20, 20), (210, 20), (210, -7.4), (198, -7.4)], arc((195.6, -7.7), (193.4, -8.9), (191.4, -11.2), (190.1, -14.5), n=14)])
PORT = rounded([(95, 20), (95, -3.9), (124.6, -3.9), (124.6, 20)], [0.2, 6, 5.6, 0.2])
RELIEF = rounded([(91, 3.6), (96, -1.6), (99, -1.6), (99, 8.4), (94.4, 8.4), (91, 6.6)], [0.8, 0.5, 0.3, 0.3, 1.8, 1.6])
DECK = [(20, 6.6), (34.2, 6.6), (34.3, 4.2), (86.9, 4.2), (86.9, 20), (20, 20)]
LEAN = 0.39


# wide slanted cuts that get deeper toward the front and end in a step. first is where the back edge of the first one crosses y zero
def steps(b, f, first, count, top):
    u = b.x - LEAN * b.y - first
    u = u - 8.42 * np.clip(np.floor(u / 8.42), 0, count - 1)
    side = SIDE - 0.12 - 0.2 * np.clip(u, 0, 5.8)
    band = np.maximum(np.abs(u - 2.9) - 2.9, b.y - top) * 0.93
    return cut(f, np.maximum(band, side - np.abs(b.z)), 0.06)


def slide(m):
    b = Block((24, -25, -13), (200, 14, 13), 0.42)
    az = np.abs(b.z)
    wide = both(both(az - SIDE, crown(b), 0.12), flat(b, WIDE), 0.3)
    tunnel = np.maximum(np.hypot(b.y + 14.75, b.z) - 8.8, 122 - b.x)
    f = both(join(wide, tunnel, 0.6), flat(b, ENDS), 0.4)
    f = steps(b, f, 44.0, 5, 20)
    f = steps(b, f, 159.5, 4, 4.4)
    f = cut(f, flat(b, DECK), 0.1)
    # the opening on the right, the notch behind it, and the shallow scoop
    f = cut(f, both(flat(b, PORT), -5 - b.z, 0.5), 0.25)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 93.4) - 2.6, 10.1 - b.y), np.abs(b.z) - 5), 0.15)
    f = cut(f, both(flat(b, RELIEF), SIDE - 0.5 * (b.x - 91) - b.z, 0.3), 0.15)
    # holes in the nose
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 9.2, 110 - b.x), 0.2)
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 6.6, 140 - b.x), 0.2)
    f = cut(f, flat(b, [(184.6, 10.2), (193.4, 10.2), (192.2, 13.2), (192.2, 15), (185.4, 15), (185.4, 13.2)]), 0.05)
    # little notches along the bottom on the left
    for d in (flat(b, [(30.6, -14.8), (34.8, -11.4), (36.8, -11.4), (39, -14.8)]), flat(b, [(118.4, -14.9), (119.2, -12.3), (123.4, -12.3), (124.6, -14.9)]), np.hypot(b.x - 106.6, b.y + 15.2) - 1.6):
        f = cut(f, np.maximum(d, b.z + 9.6), 0.1)
    # the plate in the back with the firing pin in it
    back = b.x - np.interp(b.y, [-14.7, -10, -5, 0, 3.2], [25.3, 25.2, 25.6, 26.7, 28.4])
    f = cut(f, np.maximum(np.abs(both(az - 4.9, np.abs(b.y + 3.6) - 8.4, 0.4)) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 84000))


# the bright barrel, thick all the way to the muzzle, and the cap of the spring under it
def barrel(m):
    b = Block((93, -11, -11), (128, 12, 12), 0.34)
    r = np.hypot(b.y, b.z)
    f = both(both(r - 9.7, np.abs(b.x - 111) - 15.8, 0.4), -1.9 - b.y, 0.2)
    m["stainless"].append(skin(b, f, 9000))
    b = Block((180, -10, -10), (200, 10, 10), 0.32)
    r = np.hypot(b.y, b.z)
    f = both(r - 9.05, np.maximum(b.x - 198.3, 181 - b.x), 0.7)
    f = cut(f, np.maximum(r - np.interp(b.x, [196.6, 198.3], [4.55, 6.6]), 182 - b.x), 0.15)
    m["stainless"].append(skin(b, f, 12000))
    m["bore"].append(plug((183, 195.4), 0, 4.7))
    b = Block((186, -23, -8), (199, -7, 8), 0.3)
    r = np.hypot(b.y + 14.75, b.z)
    f = both(r - 6.3, np.maximum(b.x - 196.2, 187 - b.x), 0.6)
    f = cut(f, np.maximum(np.abs(r - 4.4) - 0.25, 195.6 - b.x), 0.1)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 1.7, 194.6 - b.x), 0.1), 6000))


# ---- optic plate and sights ----
PLATE = [(29.9, 6.75), (34.35, 6.75), (34.45, 4.35), (86.75, 4.35), (86.75, 14), (32, 14)]
REAR = np.vstack([[(31.1, 9.3), (32.6, 14.2), (34.2, 20.2), (34.7, 20.6), (40.7, 20.6), (41, 20.2), (41.1, 17)], arc((41.5, 15.4), (42.5, 14.1), (44.2, 13.4), n=6), [(53.4, 13.3), (54.6, 12.3), (56.3, 6.5), (44.5, 6.5), (45.3, 9.0)]])


def plate(m):
    b = Block((29, 3, -13), (88, 13.6, 13), 0.3)
    f = both(both(flat(b, PLATE), np.abs(b.z) - SIDE, 0.2), crown(b) - 0.05, 0.12)
    # its middle reaches down into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(np.maximum(flat(b, PLATE) - 0.35, np.abs(b.z) - 10), crown(b) + 0.6))
    # the slot the rear sight slides in, and two deep screw holes
    f = cut(f, flat(b, [(44.4, 6.4), (56.4, 6.4), (54.8, 12.4), (54.8, 14), (29, 14), (30.2, 8.9), (45.4, 8.9)]), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 67.6, np.abs(b.z) - 8.7) - 2.75, 5.7 - b.y), 0.15)
    m["receiver"].append(skin(b, f, 18000))
    for w in (1, -1):
        m["screws"].append(bolt((67.6, 5.9, 8.7 * w), 2.5))


# a screw head that faces up
def bolt(at, r):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - 1.4, z0 - r - 1), (x0 + r + 1, y0 + 1.6, z0 + r + 1), 0.24)
    u, v = b.x - x0, b.z - z0
    hexa = np.max([np.abs(u * np.cos(a) + v * np.sin(a)) for a in np.radians([0, 60, 120])], axis=0) - 1.1
    return skin(b, cut(both(np.hypot(u, v) - r, np.abs(b.y - y0) - 0.8, 0.25), np.maximum(hexa, y0 - 0.4 - b.y), 0.05), 1800)


def rear(m):
    b = Block((30, 5, -11), (58, 21.6, 11), 0.28)
    az = np.abs(b.z)
    # a tower with slanted shoulders at the back, a low nose in front with its edges cut off
    line = np.interp(b.x, [32, 41, 42.5, 45, 55], [18.4, 18.4, 13.2, 11.6, 11.4])
    half = 9.0 - 0.85 * np.clip(b.y - line, 0, None) - 0.5 * np.clip(33.4 - b.x + 0.26 * (b.y - 14), 0, 1.4)
    f = both(flat(b, REAR), np.maximum((az - half) * 0.8, crown(b) - 0.1 - 99 * (b.y > 10.2)), 0.15)
    f = cut(f, both(az - 1.7, 17.2 - b.y, 0.1), 0.08)
    back = b.x - np.interp(b.y, [9.3, 14.2, 20.2], [31.1, 32.6, 34.2])
    f = cut(f, both(back - 0.3, np.abs((b.y / 0.8) % 1 - 0.5) * 0.8 - 0.18, 0.1) + 9 * ((b.y < 10) | (b.y > 19.4)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 50.7, b.z) - 1.9, 11.6 - b.y), 0.12)
    m["sights"].append(skin(b, f, 22000))


def front(m):
    b = Block((181, 9, -9), (199, 20, 9), 0.24)
    az = np.abs(b.z)
    shape = [(182.7, 11.9), (184.5, 18.1), (185, 18.8), (185.7, 18.7), (186.1, 17.0), (194.5, 16.7), (194.8, 18), (195.5, 18.2), (196.1, 17.3), (196.2, 11.9)]
    f = both(flat(b, shape), az - 1.85, 0.15)
    f = np.minimum(f, both(flat(b, [(184.7, 10.3), (193.3, 10.3), (192.2, 13), (185.5, 13)]), np.maximum(az - 8.4, crown(b)), 0.1))
    f = cut(f, np.maximum(np.abs((b.y / 0.8) % 1 - 0.5) * 0.8 - 0.18, b.x - np.interp(b.y, [11.9, 18.1], [182.7, 184.5]) - 0.3) + 9 * ((b.y < 12.6) | (b.y > 17.8)), 0.05)
    rod = np.hypot(b.y - 16.7, b.z) - 0.95
    m["sights"].append(skin(b, cut(f, rod, 0.05), 13000))
    m["fiber"].append(skin(b, both(rod + 0.04, np.abs(b.x - 190.4) - 6.4, 0.25), 3500))


# ---- frame ----
FRONT = [(86.9, -14.55), (190.1, -14.55), (187.3, -21), (185.6, -24.6), (184.2, -27.2), (181.6, -28.1), (126.4, -28.4), (123, -29.2), (86.9, -29.2)]
BACK = np.vstack([[(25.4, -14.55), (89, -14.55), (89, -29.2), (60, -29.2), (60, -44.3), (34.4, -44.3), (34.3, -43.2), (30.4, -43.2), (30, -41)], arc((28.6, -38), (25.4, -33.4), (20.6, -29.7), n=8), [(16.4, -27.7)], arc((14.8, -25.6), (14.6, -23.6), (15.8, -20.8), n=8), [(20.6, -19.6), (23.2, -18), (24.6, -16.4)]])


def frame(m):
    b = Block((13, -46, -13), (191, -13, 13), 0.42)
    az = np.abs(b.z)
    dust = rail(b, FRONT, 123.8, 181.4, 170.7)
    # behind that it's slimmer under a ledge, and narrows into the tang
    half = np.where(b.x < 32, np.interp(b.x, [15, 22, 32], [8.6, 10.2, 11.0]), 11.0 + 0.8 * ramp(-17, -16, b.y))
    back = pillow(flat(b, BACK), b.z, half, 2.4, 0.22 * ramp(32, 24, b.x), 0.3)
    back = cut(back, both(az - half + 2.4, np.interp(b.x, [14, 20, 26], [-24, -21.6, -16.6]) - b.y, 1.4), 0.4)
    f = np.minimum(both(dust, (az - 11 - (b.x - 87) * 0.6) * 0.86, 0.1), back)
    f = np.minimum(f, both(az - 9.8, np.maximum(np.abs(b.x - 107) - 79, np.abs(b.y + 14.9) - 0.9)))
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 9.1, 110 - b.x), 0.2)
    # a slot for the hammer, and the hole that carries on down into the grip
    f = cut(f, both(np.maximum(az - 4.3, b.x - 46), -24 - b.y, 0.6), 0.3)
    f = cut(f, both(az - 9, np.abs(b.x - 48 - 0.3 * (b.y + 44)) - 14, 3) + 99 * (b.y > -31), 0.4)
    # a dished seat for the round pin
    pinned = np.hypot(b.x - 106.7, b.y + 20.4)
    f = cut(f, np.maximum(pinned - np.interp(b.z, [10.4, 12], [2.9, 3.7]), 9.8 - b.z), 0.1)
    f = cut(f, np.maximum(pinned - 2.95, 10.6 - az), 0.1)
    m["receiver"].append(skin(b, f, 56000))
    m["hard"].append(pin((106.7, -20.4, 11.0), 2.6, 1.0, 1))
    for w in (1, -1):
        m["hard"].append(pin((30.3, -19.6, 11.0), 1.9, 0.4, w))


# ---- hammer, safeties, slide stop ----
HAMMER = deep([(28.8, 7.6), (25.5, 7.7), (21.4, 8.1), (18.6, 6.9), (17, 5.1), (16.3, 3), (16.3, 1), (17, -1), (18.6, -2.7), (23, -5.5), (24.6, -7.1), (25.4, -9), (25.2, -12), (24.6, -14), (24, -18), (27, -21), (33, -21), (33, -10), (30.6, 0), (30.2, 7)], 3.6)
LOOP = deep(curve([(27.6, 4.6), (24, 4.8), (20.4, 5.1), (18.3, 4.2), (17.6, 2.5), (17.9, 0.8), (19.6, -1), (23, -3.1), (25.8, -4.6), (27.4, -3)], 60), 3.6)


def hammer(m):
    b = Block((14, -23, -5), (35, 9, 5), 0.28)
    d = flat(b, HAMMER)
    f = cut(both(d, np.abs(b.z) - 3.6, 0.3), flat(b, LOOP), 0.3)
    # teeth around the thumb end
    turn = np.arctan2(b.y - 1.4, b.x - 21.6)
    f = cut(f, np.maximum(np.abs((turn / 0.15) % 1 - 0.5) * 1.15 - 0.27, -0.75 - d) + 9 * ((b.x > 25.6) | (b.y < 1.2)), 0.08)
    m["hard"].append(skin(b, f, 16000))


TAIL = deep(np.vstack([[(16.4, -21), (14.4, -19.4), (11, -19.1), (8.4, -18.7), (5, -17.6), (2.2, -16.4), (0.9, -16.3), (0, -17), (0, -17.8), (1.2, -19.4), (3.2, -21), (6.2, -23), (10, -25), (15.4, -27.3)], arc((14.5, -25.4), (14.4, -23.8), (15.6, -20.9), n=8)]), 8)
PALM = np.vstack([arc((19.8, -29.6), (23.4, -32.2), (25.4, -35.2), (26.4, -39), (26.3, -43), (25.1, -47), (23, -50), n=24), [(20.5, -51.8), (16.6, -60), (16.6, -61.4), (17.9, -62.6), (23, -62.6), (24.8, -61.4), (31, -50), (38, -48), (38, -36), (30, -30)]])


def beavertail(m):
    b = Block((-1, -30, -11), (19, -15, 11), 0.26)
    half = np.interp(b.x, [0, 4, 10, 16], [5.4, 7.2, 8.2, 8.8])
    f = pillow(flat(b, TAIL), b.z, half, 2.6, 0.3, 0.5)
    # a square cornered bowl in its top
    floor = np.interp(b.x, [2, 6, 11, 15], [-18.4, -21.4, -23, -23.6])
    f = cut(f, both(both(np.abs(b.z) - half + 1.6, floor - b.y, 0.6), np.maximum(2.4 - b.x, b.x - 13.4), 0.4), 0.2)
    # carries on inside the frame, behind the gap
    f = np.minimum(f, both(flat(b, [(13, -24.6), (18, -24), (18, -28), (13, -27)]), np.abs(b.z) - 6.4))
    m["hard"].append(skin(b, f, 14000))
    b = Block((14, -65, -11), (40, -28, 11), 0.3)
    f = pillow(flat(b, PALM), b.z, np.interp(b.y, [-63, -50, -32], [7.6, 8.4, 9.4]), 6, 0.45, 0.5)
    m["hard"].append(skin(b, f, 14000))


PADDLE = np.vstack([arc((21.6, -28), (19.6, -26.6), (19.2, -24.8), (20.4, -23), (24, -21.6), n=16), arc((29, -19.9), (35, -17.8), (40, -15.9), (44, -14.9), n=12), arc((48, -14.6), (51.6, -15.1), (54.4, -16.8), n=8), [(55, -17.6), (54, -18.4), (47, -18.3)], arc((42.6, -18.9), (38, -20.7), (34, -22.6), (30, -24.6), (24, -27.2), n=14)])
WING = [(21, -27.4), (22, -24), (42.6, -18), (42.4, -24.4), (41, -29), (38.4, -33.4), (29, -31)]


def safety(m):
    b = Block((17, -35, 9), (58, -13, 20), 0.24)
    f = both(flat(b, WING), np.maximum(b.z - 13.0, 10.6 - b.z), 0.25)
    # the thumb ledge leans out, with fine steps along its top
    drop = np.interp(b.x, [20, 24, 29, 35, 40, 44, 48, 51.6, 54.4], [-23, -21.6, -19.9, -17.8, -15.9, -14.9, -14.6, -15.1, -16.8]) - b.y
    out = np.interp(b.x, [19, 26, 42, 55], [14.0, 15.0, 18.6, 18.6]) - 0.5 * np.clip(2.4 - drop, 0, None)
    f = join(f, both(flat(b, PADDLE), np.maximum((b.z - out) * 0.9, 11 - b.z), 0.5), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs((drop / 0.62) % 1 - 0.5) * 0.62 - 0.13, out - 0.3 - b.z), np.maximum(drop - 2.4, 30 - b.x)), 0.05)
    # a flat sunk into the ledge near the back
    patch = both(np.abs(b.x - 32.6) - 3.5, np.abs(b.y + 21.4 - 0.32 * (b.x - 32.6)) - 1.3, 0.2)
    f = cut(f, np.maximum(patch, out - 0.45 - b.z), 0.08)
    # room for the round pin behind it
    f = cut(f, np.maximum(np.hypot(b.x - 41.4, b.y + 26.6) - 4, 10 - b.z), 0.1)
    p = skin(b, f, 12000)
    m["hard"] += [p, mirror(p, 2)]
    for w in (1, -1):
        m["hard"].append(pin((40.2, -26.6, 11.4), 1.4, 0.35, w))


STOP = np.vstack([[(75.6, -14.9), (80.4, -14.9), (81, -16), (104, -16)], arc((107.4, -16.6), (109.8, -18.6), (110.3, -21), (109, -23.8), (106, -24.9), n=14), [(98, -24.5), (86, -23.7), (75.4, -22.8)]])


# only on the left: the lever that holds the slide back, with a ridged pad
def leftside(m):
    b = Block((73, -27, -19), (113, -13, -10), 0.24)
    out = -b.z - 13.2 - 3.4 * ramp(90, 86.4, b.x + 0.55 * (b.y + 18))
    f = both(flat(b, STOP), np.maximum(out, b.z + 10.6), 0.35)
    ribs = np.abs(((b.y + 15.2 + 0.03 * (b.x - 76)) / 1.12) % 1 - 0.5) * 1.12 - 0.28
    f = cut(f, np.maximum(np.maximum(ribs, -0.55 - out), np.maximum(-20.4 - b.y, b.x - 90.8 + 0.55 * (b.y + 18))), 0.06)
    m["hard"].append(skin(b, f, 12000))


# ---- trigger ----
BLADE = np.vstack([[(98.8, -27)], arc((97.4, -31.8), (96.2, -35.6), (95.7, -39.6), (96, -44), (97, -47), (98.7, -49.4), (100.7, -51), n=30), [(100, -51.7), (95.2, -51.4)], arc((91.2, -49.6), (87.6, -46.2), (85.5, -42), (85.4, -38), (86.8, -34), (89.2, -31.4), n=20), [(92, -28)]])


def trigger(m):
    b = Block((83, -53, -5), (103, -26, 5), 0.28)
    f = both(flat(b, BLADE), np.abs(b.z) - 3.6, 0.35)
    for x, y in ((93.1, -34.3), (91.9, -40.3), (93.2, -46.4)):
        f = cut(f, np.hypot(b.x - x, b.y - y) - 2.45, 0.2)
    m["trigger"].append(skin(b, f, 16000))


# ---- grip ----
OUTER = np.vstack([arc((46.4, -22.4), (50, -20.4), (55, -19.2), (61, -18.5), (66, -18.6), (71, -20), (74, -22.6), (75.2, -26), (77, -28.6), n=40), [(88.6, -29.0), (129.4, -29.05), (128.6, -29.4)],
                   arc((126.6, -31.4), (125, -34.4), (124.4, -37.4), n=10), [(124.9, -43), (125, -50), (123.6, -52.4), (121.2, -54.4), (119.4, -55.2), (117.4, -54.9), (115, -54.1), (97, -54), (94.4, -54.8), (91.4, -53.7)],
                   arc((86.6, -52.5), (83.6, -52.8), (80.4, -53.8), (77, -54.6), n=14), [(73.1, -67.6), (72.9, -70), (62.0, -108.6), (59, -117.4), (4.6, -106.4), (4.5, -104.6), (19.6, -64.2), (22.6, -62.6), (27, -53.4), (29.4, -47.8), (30.4, -43.3), (38, -43.2)]])
LIP = np.vstack([[(37.2, -45.4), (34.6, -44.3), (34.4, -37)], arc((38.6, -33.4), (41.6, -29), (43.2, -23), n=10), [(44, -21), (50, -21), (40, -45.4)]])
BOW = np.vstack([arc((87, -40.4), (87.9, -35.8), (90, -32), (93, -29.6), (97, -29.05), n=16), [(115.5, -29.1)], arc((118.4, -31.2), (119.8, -34), (120, -37), n=8), [(120, -46.6)], arc((119.2, -49), (117.5, -50.8), (115, -51.3), n=8), [(96, -51.4)], arc((92.6, -50.2), (89, -46.8), (87.4, -43.4), n=8)])
PANEL = rounded([(46.8, -23), (50, -21.4), (55, -20.2), (61, -19.5), (66, -19.6), (70.6, -20.8), (73.4, -23.4), (74.4, -26.6), (76.4, -29.2), (79.4, -30.1), (85.6, -30.2), (84, -31.8), (80.8, -34.2), (79, -37.4), (78.2, -41.4), (76.8, -43.2), (74, -43.8), (70, -43.9), (67.8, -45.5), (67.3, -48.3), (69.2, -51.3), (68.8, -53.3), (66.5, -54.4), (63.8, -55.4), (62.5, -57.5), (59.5, -66.2), (60, -68.4), (64, -71.4), (66.6, -72.2), (56.4, -108.2), (46.4, -108.3), (44, -108.9), (41, -110.1), (30, -107.8), (18, -104.8), (9.4, -100.6), (15.9, -84.8), (23.9, -66.4), (27.4, -57.8), (28.3, -54.4), (31, -53.6), (34, -51.2), (36.5, -47.2), (38.5, -43.2), (42, -35.2)], 0.8)
# the rough front of the grip
STRIPS = ([(66, -72), (76, -71.4), (64, -108.4), (55.8, -108.2)],)
GRIP = dict(outer=OUTER, ends=np.vstack([OUTER[:-9], [(46, -155), (-16, -155)], OUTER[-7:]]), lip=LIP, bow=BOW, panel=PANEL, strips=STRIPS, catch=CATCH - [2.0, 0.1], lock=(78.3, -48.9), screw=(59.2, -29.9), pin=(120.8, -30.9), move=-2, wide=10.2, star=False,
            top=[(131, -29.1), (60, -29.1), (60, -44.4), (0, -44.4), (0, -200), (131, -200)], well=(30.5, 19.2), low=(2, -119, -18), high=(131, -17, 18))
SPINE = [(17.6, -66.2), (21.6, -66.2), (6.6, -104.4), (0, -104.4)]


# the grip, with a round collar for the button
def shape(b, g=GRIP):
    collar = np.hypot(b.x - 75.4, b.y + 48.4) - 5.4
    return join(hold(b, g), both(collar, np.maximum(-b.z - 12.4, b.z + 4), 0.8), 1.2)


def grip(m):
    double(m, GRIP, shape)
    # finer grain than the shared one, carved on one side and mirrored
    m["grip"].clear()
    b = Block((8, -111, 0), (78, -18, 17.6), 0.3)
    f = shape(b)
    rough = np.minimum(np.maximum(flat(b, PANEL), 6 - np.abs(b.z)), flat(b, STRIPS[0]))
    patch = both(f + 0.1 + grit(b, 0.14, 0.12), np.maximum(rough + 0.04, -1.6 - f), 0.1)
    p = skin(b, cut(patch, np.hypot(b.x - 59.2, b.y + 29.9) - 4.9, 0.1), 80000)
    m["grip"] += [p, mirror(p, 2)]
    # slanted ridges down its back
    b = Block((2, -106, -9), (24, -64, 9), 0.24)
    f = shape(b)
    along = b.y * 0.93 + b.x * 0.37 + 0.55 * np.abs(b.z)
    ribs = 0.65 * np.clip(np.abs((along / 1.5) % 1 - 0.5) * 2.6 - 0.35, 0, 1)
    m["poly"].append(skin(b, both(f - 0.35 + ribs, np.maximum(np.maximum(flat(b, SPINE), np.abs(b.z) - 6.8), -1.2 - f), 0.1), 26000))


# the round button on the left with straight grooves. it stays with the grip
def release(m):
    b = Block((69, -55, -17), (82, -42, -8), 0.22)
    r = np.hypot(b.x - 75.4, b.y + 48.4)
    f = both(r - 3.7, np.maximum(-b.z - 14.6, b.z + 9), 0.4)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - 0.12 * b.y) % 1 - 0.5) - 0.2, 14.2 + b.z), r - 3.3), 0.05)
    m["hard"].append(skin(b, f, 7000))


# ---- magwell and magazine ----
FUNNEL = np.vstack([arc((4.4, -103.6), (4.0, -105.4), (4.8, -106.9), (8.6, -109.9), (12, -111.9), (16, -113.2), n=14), [(44, -119.3), (53.6, -120.9)], arc((57, -120.5), (60.4, -118.9), (62.1, -116.8), (62.8, -113.6), (62.3, -111.4), (61.4, -109.6), n=14), [(61.9, -106.6), (55, -107.9), (46.2, -108.1), (44, -108.7), (41, -109.9), (30, -107.6), (18, -104.6), (9.2, -100.3)]])


def magwell(m):
    b = Block((2, -123, -19), (65, -98, 19), 0.32)
    az = np.abs(b.z)
    low = -106.8 - 0.21 * (b.x - 5) - b.y
    # slim at the top, flaring out toward the bottom
    half = 16.7 + 1.0 * ramp(-5, 6.5, low)
    f = pillow(flat(b, FUNNEL), b.z, half, 9, 0.42, 0.6, np.maximum(4.0 - b.x + 0.4 * np.clip(low - 1, 0, None), b.x - 62.8))
    # a long shallow slit on each side
    slit = both(np.abs(b.y + 113.1 + 0.208 * (b.x - 32)) - 0.85 + 0.05 * np.abs(b.x - 32), half - 1.0 - az, 0.2)
    f = cut(f, slit + 9 * (np.abs(b.x - 32) > 15), 0.2)
    f = cut(f, np.minimum(hold(b, GRIP) - 0.05, np.maximum(flat(b, [(38, -98), (60.4, -98), (60.0, -115), (38, -115)]), az - 11)), 0.12)
    # it opens up toward the bottom so a magazine finds its way
    wide = 1.0 + 0.3 * np.clip(low - 4, 0, None)
    f = cut(f, both(az - 11.4 - wide, np.abs(b.x - 30.6 - 0.3 * (b.y + 112)) - 19.2 - wide, 6), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 14.2, b.y + 109.2) - 2.0, 15.6 - az), 0.1)
    m["hard"].append(skin(b, f, 34000))
    for w in (1, -1):
        m["screws"].append(pin((14.2, -109.2, 16.6), 1.75, 0.6, w))


PAD = [(20.4, -114.6), (19.4, -118.8), (18.6, -121.9), (19.2, -122.6), (34, -125.8), (49.6, -129.1), (53, -129.2), (55.6, -128.3), (57, -126.2), (57.6, -122), (57.8, -118)]


def magazine(m):
    b = Block((8, -124, -13), (62, -46, 13), 0.42)
    az = np.abs(b.z)
    mid = 30.5 + 0.325 * (b.y + 112)
    # the tube, a bit slimmer near the top
    tube = both(both(az - 10.9 + 3.2 * ramp(-66, -50, b.y), np.abs(b.x - mid) - 17.6, 3), np.maximum(b.y + 48 - 0.2 * (b.x - 48), -111.6 - 0.218 * (b.x - 16) - b.y), 0.4)
    m["steel"].append(skin(b, tube, 9000))
    b = Block((17, -131, -14), (60, -113, 14), 0.24)
    az = np.abs(b.z)
    f = pillow(flat(b, PAD), b.z, 12.4, 6, 0.4, 0.5, np.maximum(18 - b.x, b.x - 57.8))
    # a finger scoop on each side
    scoop = flat(b, [(24.6, -120.9), (28.4, -119.9), (36, -120.6), (42.4, -122.2), (45.8, -125), (43.6, -127.6), (30, -124.8)])
    f = cut(f, np.maximum(scoop, 12.4 - 0.9 * np.clip(-scoop / 1.6, 0, 1) - az), 0.1)
    m["magazine"].append(skin(b, f, 20000))


FILES = {"body": [slide, barrel, frame, hammer, beavertail, safety, leftside, trigger], "grip": [grip, release], "magwell": [magwell], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("prodigy", FILES, sys.argv[1], sys.argv[2:])
