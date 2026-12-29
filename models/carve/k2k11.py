# a kimber 2k11 comp in stainless, 5 inch, traced off the store photos of both sides. x runs from the tip of the beavertail to the muzzle,
# y up with zero at the middle of the barrel, z toward the right hand side. millimetres. use: python k2k11.py folder [names]
import sys

import numpy as np

from caniksfx import lathe
from plain import mirror, skin
from solid import Block, both, curve, cut, join, ramp, rounded
from staccatop import arc, build, button, flat, grit, hold, pillow, pin, plug

SIDE, TOP = 11.6, 10.95


# a straight cut edge seen from the end of the gun, through two spots given as (z, y)
def edge(b, p, q):
    (z0, y0), (z1, y1) = p, q
    far = np.hypot(z1 - z0, y1 - y0)
    return ((np.abs(b.z) - z0) * (y0 - y1) + (b.y - y0) * (z1 - z0)) / far


# ---- slide ----
ENDS = np.vstack([[(26.5, -14.1), (26.6, -10), (27.6, -5), (28.6, 0), (29.6, 4), (30.5, 6.6), (88.7, 6.6), (89.3, 14), (198.3, 14), (198.3, 10.95)],
                  arc((198.3, 10.95), (200.6, 10.1), (203.4, 9.5), (207, 9.4), (210, 9.8), (212, 10.7), (213, 10.95), n=24),
                  [(213.4, 10.8), (214.7, 9.7), (216.9, 5.4), (216.9, -7.3), (215.7, -8.8), (215.4, -19)], arc((215.1, -21.4), (214.2, -23.5), (212.8, -24.7), (211, -25.3), n=8), [(122, -25.3), (122, -14.1)]])
# the wide part ends early under the nose, in a curve
WIDE = np.vstack([[(20, -14.1), (20, 20), (220, 20), (220, -7.25), (201.2, -7.25)], arc((201.2, -7.25), (199, -7.7), (197.4, -9.2), (196.2, -11.8), (194.8, -14.1), n=14)])
PORT = rounded([(96.6, 20), (96.6, -5), (126.7, -5), (126.7, 20)], [0.2, 2.6, 6, 0.2])
# one honeycomb channel of the grip cuts. they repeat along the slide
CELL = np.array([(47.6, 12), (51.2, 2.1), (48, -4.6), (43.4, -4.7), (41.3, -8.4), (43.6, -12.4), (51.1, -12.4), (51.6, -11.7), (50.1, -8.3), (53.8, -1.7), (58.3, -1.5), (60.1, 2.3), (56.2, 9), (54.4, 12)])


# where a spot sits along the slanted slots of the comp: along, across and how deep under the skin
def slant(b, x):
    a, e = np.array([x - 1.1, 10.6, 5.6]), np.array([x + 5.2, 2.6, 11.7])
    d = (e - a) / np.linalg.norm(e - a)
    n = np.array([0, 0.62, 0.785])
    n = n - d * (n @ d)
    n /= np.linalg.norm(n)
    w = np.cross(d, n)
    p = (b.x - a[0], b.y - a[1], np.abs(b.z) - a[2])
    return [sum(q * r for q, r in zip(p, v)) for v in (d, w, n)] + [np.linalg.norm(e - a)]


def slide(m):
    b = Block((25, -27, -13), (218, 12, 13), 0.42)
    az = np.abs(b.z)
    # two flats down each side of the top, one flat behind the opening where the cover plate carries on
    two = np.maximum(edge(b, (6.3, TOP), (9.8, 7.4)), edge(b, (9.8, 7.4), (SIDE, 4.4)))
    one = edge(b, (6.3, TOP), (SIDE, 6.9))
    t = ramp(90, 94.5, b.x)
    top = np.maximum(np.maximum(az - SIDE, b.y - TOP), one * (1 - t) + two * t)
    f = both(top, flat(b, WIDE), 0.3)
    f = both(join(f, np.maximum(np.hypot(b.y + 15.7, b.z) - 9.6, 122 - b.x), 0.6), flat(b, ENDS), 0.25)
    # the sides of the nose are cut back
    f = np.maximum(f, ((az - 10.4) + (b.x - 216.9)) * 0.707 - 99 * (b.y < -7.6))
    # shallow honeycomb channels behind and in front
    for first, step in ((0, 12.15), (110.7, 11.75)):
        for i in range(3):
            f = cut(f, np.maximum(np.maximum(flat(b, CELL + [first + i * step, 0]), -0.4 - top), 6 - az), 0.06)
    # slanted slots that open the comp up
    for i in range(3):
        u, v, w, far = slant(b, 161.7 + i * 11.75)
        f = cut(f, np.maximum(np.hypot(u - np.clip(u, 0.4, far - 1.2), v) - 2.25, np.maximum(-7 - w, 1.6 - az)), 0.2)
    # the big opening on top near the muzzle
    f = cut(f, np.maximum(both(np.abs(b.x - 207.4) - 4.9, az - 5.7, 3), 1 - b.y), 0.25)
    # the opening on the right, and the shallow scoop behind it
    f = cut(f, both(flat(b, PORT), -5.8 - b.z, 0.5), 0.2)
    f = cut(f, both(flat(b, [(90, -2.6), (97.5, -2.6), (97.5, -5), (95, -4.7)]), SIDE - 0.35 * (b.x - 90) - b.z, 0.2), 0.1)
    # a round ended slot for the dark strip
    f = cut(f, np.maximum(np.hypot(b.x - np.clip(b.x, 64, 100), b.y + 0.2) - 2.6, 9 - b.z), 0.05)
    # holes in the nose
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 8.7, 110 - b.x), 0.15)
    f = cut(f, np.maximum(np.hypot(b.y + 15.7, b.z) - 6.7, 140 - b.x), 0.2)
    # a slot for the front sight's foot
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 189) - 8.2, 9.9 - b.y), az - 2.05), 0.05)
    # little notches along the bottom on the left
    for d in (np.hypot(b.x - 114.6, b.y + 14.9) - 1.7, flat(b, [(81.4, -13.2), (83.6, -14.3), (83.6, -16), (81.4, -16)])):
        f = cut(f, np.maximum(d, b.z + 9.6), 0.1)
    # the plate in the back with the firing pin in it
    back = b.x - np.interp(b.y, [-14.1, -10, -5, 0, 4], [26.5, 26.6, 27.6, 28.6, 29.6])
    f = cut(f, np.maximum(np.abs(both(az - 4.9, np.abs(b.y + 3.6) - 8.4, 0.4)) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 82000))


# the dark strip along the right side
def strip(m):
    b = Block((60, -4, 8), (98, 4, 13), 0.24)
    f = both(np.hypot(b.x - np.clip(b.x, 64, 120), b.y + 0.2) - 2.45, np.maximum(np.maximum(b.z - SIDE - 0.05 + 0.12 * np.clip(b.x - 90, 0, None), 8.6 - b.z), b.x - 96.7), 0.15)
    m["hard"].append(skin(b, f, 4000))


# the bright barrel with its rounded flutes, the flared muzzle, and the cap of the spring under it
def barrel(m):
    b = Block((93, -11, -11), (130, 12, 12), 0.3)
    f = both(both(np.hypot(b.y, b.z) - 9.5, np.maximum(96.9 - b.x, b.x - 129), 0.4), -5.4 - b.y, 0.2)
    for a in np.radians([-5, 45, 135]):
        across = b.y * np.cos(a) - b.z * np.sin(a)
        out = b.y * np.sin(a) + b.z * np.cos(a)
        run = b.x - np.clip(b.x, 102, 120.8)
        f = cut(f, np.sqrt(run ** 2 + across ** 2 + ((out - 11.2) * 1.1) ** 2) - 3.3, 0.25)
    m["stainless"].append(skin(b, f, 11000))
    # the front is turned in two pieces, with a short carved one between them under the opening on top
    m["stainless"].append(lathe([(150, 8.5), (202, 8.5)]))
    m["stainless"].append(lathe([(212.8, 8.5), (216.8, 8.5), (217.1, 8.2), (217.14, 7.7), (213, 4.5), (212.4, 4.5)]))
    b = Block((200.5, -10, -10), (214.5, 10, 10), 0.3)
    r = np.hypot(b.y, b.z)
    f = np.maximum(np.maximum(r - 8.47, 4.7 - r), np.abs(b.x - 207.4) - 5.7)
    f = cut(f, np.maximum(both(np.abs(b.x - 207.4) - 4.9, np.abs(b.z) - 5.7, 3), 1 - b.y), 0.1)
    m["stainless"].append(skin(b, f, 16000))
    m["bore"].append(plug((182, 201), 0, 4.7))
    # dark lining under the opening on top
    m["bore"].append(lathe([(212.6, 4.3), (200.5, 4.3)]))
    b = Block((203, -24, -8), (217, -7, 8), 0.28)
    r = np.hypot(b.y + 15.7, b.z)
    f = both(r - 6.4, np.maximum(b.x - 214.6, 204 - b.x), 0.5)
    f = cut(f, np.maximum(np.abs(r - 4.7) - 0.3, 213.9 - b.x), 0.1)
    m["steel"].append(skin(b, f, 7000))


# ---- cover plate with the adjustable sight ----
BASE = [(32.4, 6.75), (88.5, 6.75), (89.1, 10.9), (73, 10.95), (70.6, 11.6), (68.2, 14.6), (67.6, 14.95), (43.2, 15.05), (42.5, 14.6), (42.5, 11.9), (41.5, 11.2), (40.9, 8), (32.4, 8)]


def plate(m):
    b = Block((31, 5, -13), (91, 16.5, 13), 0.3)
    az = np.abs(b.z)
    # flat in front, slanted sides further back
    ahead = edge(b, (6.3, TOP), (SIDE, 6.9))
    behind = np.maximum(edge(b, (8.2, 15.0), (9.4, 11.6)), edge(b, (9.4, 11.6), (SIDE, 9.2)))
    f = both(flat(b, BASE), np.maximum(az - SIDE, np.where(b.x > 71.5, ahead, behind)), 0.12)
    # its middle reaches down into the slide so no light comes through the seam
    f = np.minimum(f, both(np.abs(b.x - 60.5) - 27.6, np.maximum(az - 10.4, np.abs(b.y - 7.2) - 1.2)))
    f = np.minimum(f, both(flat(b, [(40, 7), (40.6, 10.6), (41.6, 11.9), (44, 11.9), (44, 7)]), az - 8))
    f = np.minimum(f, both(flat(b, BASE) - 0.35, np.maximum(az - 5.5, b.y - 10.4)))
    # room for the long leaf in the middle, wider behind round shoulders
    leaf = np.minimum(both(np.abs(b.x - 54) - 14.4, az - 5.65, 0.3), both(np.abs(b.x - 40) - 8.3, az - 8.6, 2.4))
    f = cut(f, np.maximum(leaf, 11.2 - b.y), 0.1)
    # two pins on each side
    f = cut(f, np.maximum(np.hypot(b.x - 52.6, b.y - 9.2) - 1.35, 9 - az), 0.12)
    f = cut(f, np.maximum(np.abs(np.hypot(b.x - 65.6, b.y - 13.2) - 1.1) - 0.13, 7.4 - az), 0.05)
    m["hard"].append(skin(b, f, 18000))


LEAF = [(33.2, 11.4), (68.3, 11.4), (68.3, 13.6), (67.2, 14.9), (42, 15.35), (33.2, 15.4)]


# the leaf, the block with a slotted screw on its side, and the tall blade
def rear(m):
    b = Block((29, 6, -11), (70, 20, 11), 0.28)
    az = np.abs(b.z)
    half = np.interp(b.x, [45, 46, 47, 47.6, 48], [8.35, 8.1, 7.3, 6.4, 5.45])
    f = both(flat(b, LEAF), az - half, 0.15)
    f = np.minimum(f, both(flat(b, [(32.2, 8.1), (40.6, 8.1), (41.2, 10.6), (42.1, 11.6), (42.1, 15.45), (32.2, 15.45)]), az - 8.9, 0.15))
    blade = flat(b, [(30.3, 7.4), (32.6, 6.8), (32.7, 18.4), (32.2, 19), (30.6, 19)])
    f = np.minimum(f, both(blade, az - 9.3 + 0.35 * np.clip(b.y - 15.5, 0, None), 0.15))
    f = np.minimum(f, both(flat(b, [(32, 15), (35, 15), (34.4, 17), (32, 17.4)]), az - 6.5, 0.2))
    f = cut(f, np.maximum(az - 1.35, 15.7 - b.y) + 9 * (b.x > 35.6), 0.05)
    # fine lines across the back
    f = cut(f, np.maximum(np.abs((b.y / 0.8) % 1 - 0.5) * 0.8 - 0.18, b.x - 30.6) + 9 * ((b.y < 8.2) | (b.y > 18.4)), 0.05)
    # the screws: one on the side, one on top
    r, u = np.hypot(b.x - 36.2, b.y - 11.8), (b.x - 36.2) * 0.62 - (b.y - 11.8) * 0.78
    f = cut(f, np.maximum(np.minimum(np.abs(r - 3.1) - 0.16, np.maximum(np.abs(u) - 0.3, r - 3.1)), 8.3 - b.z), 0.04)
    r = np.hypot(b.x - 54.6, b.z)
    f = cut(f, np.maximum(np.minimum(np.abs(r - 2.9) - 0.16, np.maximum(np.abs(b.z) - 0.3, r - 2.9)), 14.4 - b.y), 0.04)
    m["sights"].append(skin(b, f, 24000))


def front(m):
    b = Block((178, 9, -4), (199, 17, 4), 0.2)
    shape = [(179.8, 10.9), (180.9, 14.7), (181.7, 15.5), (183.7, 15.4), (183.9, 13.3), (184.6, 12.7), (186.4, 12.9), (187.4, 15.1), (188.8, 15.1), (189.1, 13.2), (189.9, 12.7), (191.6, 13), (192.4, 14.8), (196.9, 14.7), (197, 10.9), (196.6, 10.9), (196.6, 9.95), (181.4, 9.95), (181.4, 10.9)]
    f = both(flat(b, shape), np.abs(b.z) - 1.95, 0.12)
    rod = np.hypot(b.y - 13.7, b.z) - 0.95
    m["sights"].append(skin(b, cut(f, np.maximum(rod, b.x - 193), 0.05), 12000))
    m["fiber"].append(skin(b, both(rod + 0.04, np.abs(b.x - 186.6) - 6.3, 0.25), 3500))


# ---- frame ----
FRONT = [(89.3, -14.1), (194.1, -14.1), (185.4, -28.2), (184.4, -28.7), (133, -28.8), (90.5, -29.35), (90.5, -28.5), (89.3, -28.5)]
BACK = np.vstack([[(26, -14.1), (90, -14.1), (90, -28.5), (60, -28.5), (60, -44.5), (31, -44.5), (30.8, -42)], arc((29.8, -38), (27, -34.8), (21.6, -32.4), n=8), [(17.4, -30.2)],
                  arc((15.1, -27.4), (14.6, -25.2), (15.4, -22.9), n=8), [(18, -21.9), (21.4, -20.6), (24, -18.8), (25.4, -16.6)]])
# everything under this line stands out a little
LEDGE = [(116.6, -29.5), (123.4, -17.2), (200, -16.7), (200, -40), (116.6, -40)]


def frame(m):
    b = Block((13, -46, -13), (195, -13, 13), 0.4)
    az = np.abs(b.z)
    # the front half: slim on top, a ledge, then the rail with its long groove and slots
    half = 11.5 + 0.6 * np.clip(0.5 - flat(b, LEDGE) / 0.4, 0, 1)
    start = np.clip((b.x - 127.8) / 4.4, 0, 1)
    deep = np.interp(b.y, [-26.3, -25.1, -22.9, -20.7], [1.3, 2.5, 2.5, 0]) * start
    low = np.interp(b.y, [-28.8, -26.3], [3.0, 1.3]) * np.clip((b.x - 127 + (b.y + 26.3)) / 4, 0, 1)
    f = both(flat(b, FRONT), (az - half + np.where(b.y > -26.3, deep, low)) * 0.8, 0.12)
    # the slots are narrower in the middle
    for x in (150.4, 160.3, 170.2):
        f = cut(f, np.maximum(np.abs(b.x - x - 2.6) - 2.6, b.y + 26.7) + 9 * ((az < 7) & (b.x > x + 2.4)), 0.05)
    # behind that it's slimmer, and narrows into the tang
    wide = np.interp(b.x, [15, 22, 32], [8.6, 10.2, 11.0])
    back = pillow(flat(b, BACK), b.z, wide, 2.4, 0.22 * ramp(32, 24, b.x), 0.25)
    back = cut(back, both(az - wide + 2.4, np.interp(b.x, [14, 20, 26], [-25.4, -22.6, -17]) - b.y, 1.4), 0.4)
    f = np.minimum(f, back)
    f = np.minimum(f, both(az - 9.8, np.maximum(np.abs(b.x - 109) - 81, np.abs(b.y + 14.4) - 0.9)))
    f = cut(f, np.maximum(np.hypot(b.y + 15.7, b.z) - 9.85, 110 - b.x), 0.15)
    # a slot for the hammer, and the hole that carries on down into the grip
    f = cut(f, both(np.maximum(az - 4.3, b.x - 46), -24 - b.y, 0.6), 0.3)
    f = cut(f, both(az - 9, np.abs(b.x - 48 - 0.3 * (b.y + 44)) - 14, 3) + 99 * (b.y > -31), 0.4)
    # the round line behind the grip on the right, and a seat for the round pin
    f = cut(f, np.maximum(np.abs(np.hypot(b.x - 26.8, b.y + 21.4) - 17.4) - 0.18, 10.6 - b.z) + 9 * ((b.y < -39) | (b.x < 30) | (b.y > -19)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 108.7, b.y + 19.9) - 3.6, 10.6 - b.z), 0.15)
    # a pocket for the slide stop on the left
    f = cut(f, np.maximum(flat(b, STOP) - 0.4, b.z + 9.9), 0.05)
    m["receiver"].append(skin(b, f, 58000))
    b = Block((104, -25, 9), (113, -15, 14), 0.2)
    r = np.hypot(b.x - 108.7, b.y + 19.9)
    f = both(r - 3.1, np.maximum(b.z - 12.1, 9.6 - b.z), 0.4)
    m["stainless"].append(skin(b, cut(f, np.maximum(r - 2.2, 11.7 - b.z), 0.1), 4000))
    m["hard"].append(pin((41.3, -27.1, 11.0), 1.35, 0.5, 1))


# ---- hammer, safeties, slide stop ----
HAMMER = [(29, 2.2), (27.6, 2.9), (25.9, 5.3), (24.6, 6.1), (19.7, 6), (18.2, 4.4), (17.9, 2), (17.9, -1), (19, -2.6), (26.9, -7.5), (25, -12), (24, -18), (27, -21), (33, -21), (33, -10), (31, 0), (30.6, 2)]
LOOP = curve([(29.6, -0.2), (27.4, 0.2), (25.8, 1.2), (24.3, 2.8), (22.2, 3.2), (20.8, 2.2), (20.6, 0.4), (21.6, -1), (24.6, -2.6), (28, -4.4), (30, -5)], 80)


def hammer(m):
    b = Block((16, -23, -5), (35, 8, 5), 0.24)
    f = cut(both(flat(b, rounded(HAMMER, 0.5)), np.abs(b.z) - 3.6, 0.3), flat(b, LOOP), 0.3)
    # teeth around the thumb end
    f = cut(f, np.maximum(np.abs((b.x / 1.15) % 1 - 0.5) * 1.15 - 0.27, 5.4 - b.y) + 9 * ((b.x > 25.2) | (b.x < 19.2)), 0.08)
    m["hard"].append(skin(b, f, 14000))


TAIL = np.vstack([[(17.4, -22)], arc((14.6, -23), (10, -22.7), (5.6, -21.2), (2.6, -19.1), (1.2, -18), (0.4, -17.9), (0.05, -18.6), (0.8, -20.6), (3.5, -23.9), (7.5, -26.8), (12, -28.8), (17.4, -30.6), n=70), arc((15.2, -28), (14.3, -25.3), (15.1, -22.9), n=8)])
PALM = np.vstack([arc((18.4, -31), (23.4, -33.8), (25.9, -38.2), (26.8, -43.5), (26.1, -48.8), (23.8, -53.6), (20.6, -57.2), n=24), [(17, -64.4), (17.1, -65.4), (17.9, -66), (24, -66.1), (25.6, -64), (31, -50), (38, -48), (38, -38), (30, -34)]])


def beavertail(m):
    b = Block((-1, -32, -11), (19, -17, 11), 0.26)
    half = np.interp(b.x, [0, 1.5, 3.5, 7, 11, 16], [1.2, 3.8, 5.6, 7.4, 8.4, 8.8])
    f = pillow(flat(b, TAIL), b.z, half, 2.6, 0.3, 0.5)
    # a square cornered bowl in its top
    floor = np.interp(b.x, [2, 6, 11, 15], [-20, -23.6, -25.6, -26.4])
    f = cut(f, both(both(np.abs(b.z) - 4.6, floor - b.y, 0.6), np.maximum(2.4 - b.x, b.x - 20), 0.4), 0.2)
    # carries on inside the frame, behind the gap
    f = np.minimum(f, both(flat(b, [(12, -28.7), (12, -23.1), (18, -22.2), (18, -30.3)]), np.abs(b.z) - 6.4))
    m["hard"].append(skin(b, f, 14000))
    b = Block((14, -68, -11), (40, -29, 11), 0.3)
    f = pillow(flat(b, PALM), b.z, np.interp(b.y, [-66, -50, -32], [7.6, 8.4, 9.4]), 6, 0.45, 0.5)
    m["hard"].append(skin(b, f, 14000))


PADDLE = arc((22, -25.2), (30, -23.7), (36, -21.8), (40, -20.3), (46, -19), (52, -18.3), (56, -17.8), (57.6, -16.7), (57.3, -15.4), (55.5, -14.9), (50, -15.4), (44, -16.5), (38, -18.2), (33, -19.9), (27, -22.2), (22, -24.4), n=60)
WING = rounded([(18.4, -25.4), (19.8, -27.9), (34.4, -29.3), (36.2, -27.8), (39.2, -21.2), (38, -19), (31.4, -17.2), (28.6, -17.6)], 0.9)
# the one on the left is bigger
SHIELD = rounded([(17.2, -25), (19.4, -27.6), (26.6, -33), (28.8, -36.8), (31.8, -37), (37, -34.6), (40.4, -30.6), (42, -25), (41.8, -16.2), (40, -14.2), (37.6, -10.2), (36.4, -10.2), (31.4, -14), (29, -17.6)], 0.9)


def safety(m, wing=WING, side=1):
    b = Block((16, -38, 9), (59, -9, 20), 0.24)
    body = flat(b, wing)
    f = both(body, np.maximum(b.z - 13.0, (10.6 if side > 0 else 11.7) - b.z), 0.25)
    f = np.minimum(f, both(body + 1.4, np.maximum(b.z - 12.6, 10.4 - b.z)) + 99 * (b.y > -15))
    # the thumb ledge leans out, with fine steps along its top
    drop = np.interp(b.x, [20, 27, 33, 38, 44, 50, 55.5], [-25, -22.2, -19.9, -18.2, -16.5, -15.4, -14.9]) - b.y
    out = np.interp(b.x, [19, 26, 42, 55], [13.4, 14.6, 18.4, 18.4]) - 0.5 * np.clip(2.0 - drop, 0, None)
    f = join(f, both(flat(b, PADDLE), np.maximum((b.z - out) * 0.9, 11.7 - b.z), 0.5), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs((drop / 0.62) % 1 - 0.5) * 0.62 - 0.13, out - 0.3 - b.z), np.maximum(np.abs(drop - 0.7) - 1.2, 28 - b.x)), 0.05)
    p = skin(b, f, 11000)
    m["hard"].append(p if side > 0 else mirror(p, 2))


def shield(m):
    safety(m, SHIELD, -1)


STOP = np.vstack([[(77.8, -14.5), (108, -14.5)], arc((110.4, -15.2), (112, -17.4), (112.4, -20), (111.4, -22.8), (109.6, -24.4), (107.6, -24.9), n=16), [(92, -23.6), (78.6, -22.6), (77.8, -21.8)]])


# only on the left: the lever that holds the slide back, nearly flush, with a small ridged ledge
def leftside(m):
    b = Block((76, -26, -16), (114, -13, -9), 0.22)
    f = both(flat(b, STOP), np.maximum(-b.z - 11.75, b.z + 9.6), 0.3)
    # a scoop under the ledge
    f = cut(f, both(np.hypot((b.y + 21.6) * 0.9, b.z + 13.4) - 2.7, b.x - 91, 1.5), 0.3)
    top = flat(b, [(78.2, -14.9), (95.2, -14.9), (91, -18.2), (88.6, -18.8), (78.2, -18.8)])
    along, off = 0.786 * (b.x - 91) + 0.618 * (b.y + 18.2), 0.618 * (b.x - 91) - 0.786 * (b.y + 18.2)
    ledge = both(top, np.maximum(-b.z - 14.2, b.z + 10), 0.3)
    f = np.minimum(f, cut(ledge, np.maximum(np.abs((along / 0.95) % 1 - 0.5) * 0.95 - 0.2, -0.7 - off) + 9 * ((along < 0) | (along > 5.2)), 0.04))
    m["stainless"].append(skin(b, f, 11000))


# ---- trigger ----
BLADE = np.vstack([[(91.5, -31.1), (97.7, -31), (98, -53.6), (95.2, -53.4)], arc((90.6, -50.6), (87, -46.4), (85.4, -42), (86.2, -36.8), (88.2, -33.2), n=20)])
HOLES = ([(90.2, -39.9), (90.2, -35.6), (92.6, -33.2), (95.6, -33.1), (95.6, -35), (91.3, -39.9)], [(91.4, -42.1), (94.5, -39.1), (95.7, -39.1), (95.7, -45.1), (94.5, -45.1)], [(90.2, -44.2), (91.3, -44.2), (95.7, -49.1), (95.7, -50.9), (93.2, -50.9), (90.2, -48)])


def trigger(m):
    b = Block((84, -55, -5), (100, -29, 5), 0.24)
    f = both(flat(b, BLADE), np.abs(b.z) - 3.6, 0.3)
    # it reaches back into the grip, so there's no gap behind it
    f = np.minimum(f, both(flat(b, BLADE) - 1.0, np.maximum(np.abs(b.z) - 2.9, b.x - 95.4)))
    # a thin line down behind the flat face
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 96.6) - 0.15, np.abs(b.y + 42) - 9.6), 3.35 - np.abs(b.z)), 0.03)
    for h in HOLES:
        f = cut(f, flat(b, rounded(h, 0.5)), 0.15)
    m["trigger"].append(skin(b, f, 14000))


# ---- grip ----
OUTER = np.vstack([arc((45.6, -22.4), (47.2, -20.8), (50, -19.8), (54.6, -19.4), (57.6, -18.6), (59.4, -17.3), (62.4, -17), (67, -17.2), (71, -18), (74, -19.9), (75.8, -22.8), (76.5, -25.6), (78, -27.6), (80.3, -28.4), n=50), [(90.6, -28.4), (90.6, -29.2), (133.6, -28.7), (132, -29.3)],
                   arc((129.4, -30.5), (126.5, -33), (125, -36), (124.5, -39.5), n=10), [(124.2, -49.3), (118.4, -55.6), (117.2, -56.2), (96, -56.2), (91.4, -55.6)],
                   arc((86, -55), (82, -55.1), (79, -56.4), (76.7, -59.6), (75.4, -64), (74.7, -69), n=16), [(74.4, -72.6), (73.6, -74.2), (62.6, -113.6), (61, -118), (8.6, -107.5), (8.3, -104), (21.8, -66.6), (25, -62.6), (28.2, -55.5), (31, -49), (31, -44.6), (38.7, -44.6)]])
LIP = [(38.2, -46), (38.4, -44.2), (45.6, -22.6), (52, -20.4), (52, -46)]
BOW = np.vstack([arc((85.9, -42), (86.6, -37), (88.6, -33.2), (92, -30.6), (96, -30), n=16), [(111.4, -30)], arc((115.4, -31.6), (118.2, -34.5), (119.6, -37.8), (120, -41), n=8), [(120, -48.8), (119.3, -50.1), (116, -53), (114.8, -53.6), (97, -53.7)], arc((92.4, -52.2), (88.4, -48.5), (86.6, -45), n=8)])
# the rough patches: six on each side, then the front and back of the grip
PATCHES = [[(50, -22.3), (54, -22.2), (57.5, -21.2), (60, -20), (64, -19.8), (69, -20.6), (71.6, -22), (73, -24.5), (74.5, -27.5), (75.6, -30), (75.2, -34), (73.6, -38.6), (66, -40.2), (52, -43.7), (43.4, -46.2), (41.6, -45.8), (41.6, -43.6), (44, -37), (48.7, -24)],
           [(44.6, -47.5), (55, -44.6), (70, -41), (71.7, -41.5), (72, -43.6), (69.6, -47.6), (69.4, -50), (69.7, -52.5), (68.4, -56), (52.4, -63.9), (51, -63.8), (49.5, -60.5), (44.2, -48.9)],
           [(39.7, -47.8), (41.6, -47.5), (42.8, -49.3), (49.3, -64), (49, -65.7), (33, -91.5), (31.7, -92.4), (24.5, -93.6), (21, -95), (15, -104.4), (13.2, -105), (11.2, -102.6), (11.6, -100), (28, -57), (30, -55.2), (33.5, -53.5), (37.3, -49.5)],
           [(52.3, -64.9), (58.8, -62.2), (60.7, -62.8), (61.1, -67.3), (65.3, -72.4), (65.5, -75.5), (63.2, -81.3), (61.4, -81.8), (44, -79.1), (42.9, -77.8), (44, -75.5), (51, -66.2)],
           [(41, -81.4), (43, -81), (61.6, -83.4), (62.6, -85), (59.6, -97), (57.8, -97.9), (35.5, -93.1), (34.3, -91.8), (35.5, -89.5)],
           [(32.5, -94.2), (34.5, -93.7), (57, -98.9), (57.9, -101), (55.1, -112.4), (52.6, -113.8), (26, -108), (24.5, -106.2), (25.5, -104)],
           [(66.4, -74.6), (80, -73.2), (69, -114.6), (57.2, -113.8), (56.6, -112), (65, -81)], [(15, -66.8), (23.4, -66.8), (10.4, -101.5), (9.6, -104.4), (0, -104)]]
# a smooth plate inside the second one
NAME = rounded([(52, -58), (64, -52.1), (67, -55.7), (53.4, -62.7)], 0.8)
CATCH = curve([(70.4, -49), (70.7, -46.8), (72.6, -45.8), (76.8, -46.3), (80, -45.9), (82.1, -47.2), (83, -49.6), (82.3, -52), (80, -53.6), (77.3, -53), (75.3, -51.5), (72.4, -51.3), (70.9, -50.5)], 60)
GRIP = dict(outer=OUTER, ends=np.vstack([OUTER[:-9], [(50, -155), (-10, -155)], OUTER[-7:]]), lip=LIP, bow=BOW, move=0, wide=10.0)
UPPER = [(134, -28.6), (90.5, -29.15), (90.5, -28.3), (60, -28.3), (60, -44.3), (0, -44.3), (0, -200), (134, -200)]
SCREW, LOCK, GUARD, PUSH = (60.6, -29.4), (80.3, -50.1), (122.2, -32.4), (77.8, -50)


# the smooth grip, with a round collar for the button on the left
def shape(b):
    collar = np.hypot(b.x - PUSH[0], b.y - PUSH[1]) - 5.0
    ear = both(np.hypot(b.x - GUARD[0], b.y - GUARD[1]) - 3.2, np.abs(b.z) - 5.4, 0.3)
    return join(join(hold(b, GRIP), both(collar, np.maximum(-b.z - 11.6, b.z + 4), 0.8), 1.2), ear, 0.4)


def rough(b):
    d = np.min([flat(b, rounded(p, 0.7)) for p in PATCHES], axis=0)
    d = np.maximum(d, -flat(b, NAME))
    return np.maximum(d, 5.6 - np.hypot(b.x - SCREW[0], b.y - SCREW[1]))


def grip(m):
    b = Block((5, -119, -18), (135, -16, 18), 0.46)
    az = np.abs(b.z)
    f = shape(b)
    f = cut(f, np.maximum(rough(b), -1.2 - f), 0.1)
    # room for the metal frame on top and the magazine from below
    f = cut(f, np.maximum(az - 11.2, -flat(b, UPPER)), 0.1)
    f = cut(f, both(both(az - 11.6, np.abs(b.x - 39.5 - 0.31 * (b.y + 112)) - 17.6, 4), b.y + 42, 0.4), 0.5)
    f = cut(f, both(az - 4.2, np.abs(b.x - 88) - 7, 0.4) + 99 * (np.abs(b.y + 42) > 12), 0.4)
    # seats for the screws and the magazine catch
    f = cut(f, np.maximum(np.hypot(b.x - SCREW[0], b.y - SCREW[1]) - 4.9, 13.4 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - GUARD[0], b.y - GUARD[1]) - 2.4, 4.4 - az), 0.15)
    f = cut(f, np.maximum(flat(b, CATCH), 7 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - PUSH[0], b.y - PUSH[1]) - 3.95, 7 + b.z), 0.1)
    m["poly"].append(skin(b, f, 48000))
    # fine grain, each side carved on its own so they don't mirror
    for low, high in ((0, 17.6), (-17.6, 0)):
        b = Block((8, -116, low), (78, -18, high), 0.3)
        f = shape(b)
        m["grip"].append(skin(b, both(f + 0.1 + grit(b, 0.15, 0.12), np.maximum(rough(b) - 0.03, -1.6 - f), 0.1), 62000))
    # the catch itself, flush in its seat
    lx, ly = LOCK
    c = Block((69, -55, 6), (85, -44, 17), 0.24)
    seat, skin_ = flat(c, CATCH), shape(c)
    f = both(seat + 0.35, np.maximum(skin_ + 0.4, 7 - c.z), 0.3)
    f = np.minimum(f, both(seat - 0.3, np.abs(c.z - 8) - 0.9))
    m["hard"].append(skin(c, cut(f, np.maximum(np.hypot(c.x - lx, c.y - ly) - 2.3, -skin_ - 1.8), 0.1), 5000))
    m["screws"].append(button((lx, ly, 6.0 + GRIP["wide"] * float(ramp(92, 66, np.float64(80))) - 1.4), 2.0, 0.6, 0.9))
    for w in (1, -1):
        m["screws"].append(button((*SCREW, 15), 4.6, 1.5, 1.75, w, 6000))
        m["screws"].append(button((*GUARD, 5.0), 2.1, 0.5, 0.9, w, 3000))


# the round button on the left, with a hex hole. it stays with the grip
def release(m):
    m["hard"].append(button((*PUSH, 12.2), 3.7, 1.0, 1.4, -1, 6000))


# ---- magwell and magazine ----
FUNNEL = np.vstack([arc((8.4, -103.4), (6.3, -105.2), (5.5, -107.6), (5.5, -110), (6.4, -113), (8, -115.8), (10, -117.7), (12.4, -118.8), n=20), [(20, -120.8), (50, -126.8)], arc((56, -127.4), (60, -127), (62.6, -125.5), (64, -122.5), (64.8, -119.2), (64, -116.6), (62.4, -114.4), n=20), [(56, -115.6), (36, -111.4), (14, -106.8), (9.4, -104.8)]])


def magwell(m):
    b = Block((3, -129, -20), (67, -101, 20), 0.32)
    az = np.abs(b.z)
    low = -106 - 0.2 * (b.x - 9) - b.y
    # leans out from the grip, then drops straight down
    half = 16.6 + 1.9 * ramp(-0.6, 3.4, low) - 0.5 * ramp(7, 12, low)
    ends = np.maximum(np.interp(low, [-2, 1.2, 4, 8, 12], [8.4, 5.6, 5.4, 7.4, 11]) - b.x, b.x - np.interp(low, [-3, -1, 2, 6, 10], [61.4, 63.6, 64.8, 63.8, 61.4]))
    f = pillow(flat(b, FUNNEL), b.z, half, 9, 0.34, 0.4, ends)
    f = cut(f, np.minimum(shape(b) - 0.05, np.maximum(flat(b, [(40, -100), (61.6, -100), (60, -119), (40, -119)]), az - 11)), 0.12)
    # it opens up toward the bottom so a magazine finds its way
    wide = 1.0 + 0.3 * np.clip(low - 5, 0, None)
    f = cut(f, both(az - 11.4 - wide, np.abs(b.x - 39.5 - 0.3 * (b.y + 112)) - 17.2 - wide, 6), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 12.9, b.y + 115) - 2.05, 13 - az), 0.1)
    m["hard"].append(skin(b, f, 26000))
    for w in (1, -1):
        m["screws"].append(pin((12.9, -115, 15.2), 1.85, 0.8, w))


PAD = [(18.7, -124.2), (17.2, -130.3), (17.7, -131.2), (22, -131.7), (44, -135.7), (50, -136.4), (54, -135.9), (56.6, -134.4), (57.4, -131), (58.3, -127.4), (57, -127), (52.5, -128.7), (20.6, -123.7)]


def magazine(m):
    b = Block((8, -130, -13), (62, -46, 13), 0.42)
    az = np.abs(b.z)
    mid = 40.2 + 0.325 * (b.y + 112)
    # the tube, a bit slimmer near the top
    tube = both(both(az - 10.9 + 3.2 * ramp(-66, -50, b.y), np.abs(b.x - mid) - 16.7, 3), np.maximum(b.y + 48 - 0.2 * (b.x - 52), -124.6 - 0.15 * (b.x - 20) - b.y), 0.4)
    m["stainless"].append(skin(b, tube, 9000))
    b = Block((16, -138, -14), (60, -122, 14), 0.24)
    az = np.abs(b.z)
    f = pillow(flat(b, PAD), b.z, 12.6, 6, 0.4, 0.4, np.maximum(16 - b.x, b.x - 58))
    # its front reaches up into the magwell
    f = np.minimum(f, both(flat(b, [(44, -124.5), (56.4, -124.5), (56.4, -131), (44, -131)]), az - 9.5, 0.4))
    # long lines along each side, in a shallow scoop
    down = -b.y - 124.6 - 0.185 * (b.x - 20)
    scoop = both(np.maximum(b.x - 44 - 0.5 * down, 18.6 - b.x), np.abs(down - 4) - 2.7, 0.6)
    f = cut(f, np.maximum(scoop, 12 - az), 0.15)
    f = cut(f, np.maximum(np.maximum(scoop + 0.3, np.abs(((down - 1.9) / 1.4) % 1 - 0.5) * 1.4 - 0.3), 11.5 - az), 0.05)
    m["magazine"].append(skin(b, f, 16000))


FILES = {"body": [slide, strip, barrel, frame, hammer, beavertail, safety, shield, leftside, trigger], "grip": [grip, release], "magwell": [magwell], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("k2k11", FILES, sys.argv[1], sys.argv[2:])
