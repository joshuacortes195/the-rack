# a springfield 1911 operator aos, traced off the maker's photos of both sides. x runs from the tip of the beavertail to the muzzle, y up with
# zero at the middle of the barrel, z toward the right hand side. millimetres. use: python operator1911.py folder [names]
import sys

import numpy as np

from plain import mirror, skin
from solid import Block, both, cut, join, ramp, rod, rounded
from staccatop import arc, build, flat, pillow, pin, plug


# the photo was taken from a little above, so what's out on the side sits lower in it. this puts it back up. z is how far out it is
def near(points, z=11.7):
    return [(x, y + 0.13 * z) for x, y in points]


# ---- slide ----
SIDE, ROUND, MID = 11.7, 11.95, 0.55
crown = lambda b: np.hypot(np.maximum(b.y - MID, 0), b.z) - ROUND
ENDS = [(24.4, -14.5), (24.4, -9.5), (24.9, -4.6), (26.2, 0.6), (27.9, 5), (28.8, 8), (30, 14), (212, 14), (212.9, 12), (213.8, 10.8), (214.5, 3), (214.2, -8.5), (213.7, -10), (213.6, -21), (213.2, -22.6), (212.4, -23.5), (120, -23.6), (120, -14.5)]
# the wide part ends early under the nose, in a curve
WIDE = np.vstack([[(20, -14.4), (20, 20), (220, 20), (220, -8.5), (185.6, -8.5)], arc((183.6, -8.8), (181.4, -9.8), (179.8, -11.6), (178.4, -13.4), (176, -14.4), n=14)])
PORT = rounded([(93.2, 20), (93.2, -4.6), (122.4, -4.6), (122.4, 20)], [0.2, 5.6, 5, 0.2])
RELIEF = rounded([(89.9, 2.9), (94.2, -1.6), (99, -1.6), (99, 6.6), (92.3, 6.0)], [0.3, 1, 0.3, 0.3, 1.5])
DECK = [(20, 6.1), (32.6, 6.1), (33.0, 3.8), (85.0, 3.8), (85.0, 20), (20, 20)]


# straight slanted cuts for grip. first is where the middle of the first one crosses the height of the barrel
def lines(b, f, first, pitch, count, top, wide=2.0):
    u = (b.x - 0.3 * b.y - first) / pitch
    k = np.clip(np.round(u), 0, count - 1)
    d = (np.abs(u - k) * pitch - wide / 2) / np.hypot(1, 0.3)
    return cut(f, both(both(d, b.y - top, 0.7), SIDE - 0.55 - np.abs(b.z), 0.12), 0.1)


def slide(m):
    b = Block((23, -25, -13), (216, 14, 13), 0.42)
    az = np.abs(b.z)
    wide = both(both(az - SIDE, crown(b), 0.15), flat(b, WIDE), 0.3)
    tunnel = np.maximum(np.hypot(b.y + 14.75, b.z) - 8.8, 120 - b.x)
    f = both(join(wide, tunnel, 0.6), flat(b, ENDS), 0.5)
    f = lines(b, f, 46.4, 3.36, 11, 20)
    f = lines(b, f, 175.9, 3.38, 9, 4.6)
    f = cut(f, flat(b, DECK), 0.1)
    # the opening on the right, and the notch in the top behind it
    f = cut(f, both(flat(b, PORT), -6.7 - b.z, 0.5), 0.25)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 92.6) - 3.7, 9.6 - b.y), -6.7 - b.z), 0.15)
    f = cut(f, both(flat(b, RELIEF), SIDE - 0.62 * (b.x - 89.6) - b.z, 0.3), 0.15)
    # holes in the nose
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 8.9, 110 - b.x), 0.2)
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 6.6, 140 - b.x), 0.2)
    f = cut(f, flat(b, near([(201.4, 8.7), (209.8, 8.7), (209.1, 12), (209.1, 15), (202.1, 15), (202.1, 12)], 8.6)), 0.05)
    # little notches along the bottom on the left
    for d in (flat(b, [(30.4, -14.6), (34.6, -11.3), (37.2, -11.3), (39.4, -14.6)]), flat(b, [(124.8, -14.6), (125.6, -12.4), (129.8, -12.4), (131.2, -14.6)]), np.hypot(b.x - 113, b.y + 14.8) - 1.8):
        f = cut(f, np.maximum(d, b.z + 9.6), 0.1)
    # the plate in the back with the firing pin in it
    back = b.x - np.interp(b.y, [-14.5, -9.5, -4.6, 0.6, 5], [24.4, 24.4, 24.9, 26.2, 27.9])
    stop = both(az - 4.9, np.abs(b.y + 3.6) - 8.4, 0.4)
    f = cut(f, np.maximum(np.abs(stop) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 76000))


# the bright barrel, the bushing it sticks out of and the checkered plug below
def barrel(m):
    b = Block((88, -10, -10), (126, 13, 11), 0.5)
    r = np.hypot(b.y, b.z)
    m["stainless"].append(skin(b, both(r - 8.9, np.abs(b.x - 109) - 15.6, 0.4), 9000))
    m["hard"].append(skin(b, both(np.abs(b.x - 91.6) - 2.2, both(np.abs(b.y - 10.2) - 1.7, np.abs(b.z + 4) - 2.2, 0.3), 0.3), 900))
    b = Block((205, -22, -11), (220, 11, 11), 0.34)
    r = np.hypot(b.y, b.z)
    f = both(r - 7.35, np.maximum(b.x - 218.3, 206 - b.x), 0.9)
    m["stainless"].append(skin(b, cut(f, r - np.interp(b.x, [216.6, 218.3], [5.75, 6.7]), 0.15), 12000))
    low = np.hypot(b.y + 14.75, b.z)
    f = both(np.where(b.y > -1.4, r - 9.4, np.abs(b.z) * 0.995 - 9.32 + 0.1 * (-1.4 - b.y)), np.maximum(np.maximum(b.x - 216.3 + 0.02 * b.y, 212 - b.x), -14.6 - b.y), 0.35)
    f = cut(cut(f, r - 7.5, 0.1), low - 6.5, 0.1)
    m["stainless"].append(skin(b, f, 12000))
    f = both(low - 6.3, np.maximum(b.x - 215.4 + 0.02 * low ** 2, 206 - b.x), 0.3)
    for v in (b.y + b.z, b.y - b.z):
        f = cut(f, np.maximum(np.maximum(np.abs((v / 1.5) % 1 - 0.5) * 1.06 - 0.2, 214.5 - b.x), low - 5.6), 0.05)
    m["hard"].append(skin(b, f, 9000))
    m["bore"].append(plug((200, 214.5), 0, 5.9))


# ---- optic plate and sights ----
PLATE = [(28.35, 6.25), (32.75, 6.25), (33.2, 3.95), (84.85, 3.95), (84.85, 14), (31, 14), (28.9, 9.2)]
SIGHT = [(29.5, 9.3), (30.6, 14.2), (31.6, 19.4), (32.3, 20.2), (38.7, 20.2), (39.1, 19.6), (39.3, 17.4), (40.2, 15.6), (41.9, 14.5), (52, 14.4), (53, 13.8), (53.8, 12.4), (54.7, 6.3), (42.3, 6.3), (43.3, 8.6)]


def plate(m):
    b = Block((27, 3, -13), (86, 13.4, 13), 0.3)
    f = both(both(flat(b, PLATE), np.abs(b.z) - SIDE, 0.2), crown(b) - 0.2, 0.3)
    # its middle reaches down into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(np.maximum(flat(b, PLATE) - 0.35, np.abs(b.z) - 10), crown(b) + 0.6))
    f = cut(f, flat(b, [(42.5, 6.4), (54.6, 6.4), (53.7, 12.4), (53.7, 14), (43.4, 14), (43.4, 8.6)]), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 65.6, np.abs(b.z) - 8.8) - 2.7, 5.6 - b.y), 0.15)
    m["receiver"].append(skin(b, f, 16000))
    b = Block((28, 5, -12), (56, 21.4, 12), 0.3)
    az = np.abs(b.z)
    # a tower with slanted shoulders at the back, a low rounded nose in front
    tower = 8.7 - 0.75 * np.clip(b.y - 16.9, 0, None) - 0.5 * np.clip(31.6 - b.x + 0.19 * (b.y - 13), 0, None)
    nose = np.where(b.y > 11.4, np.sqrt(np.maximum(15.8 ** 2 - (b.y + 1.4) ** 2, 0)) * 0.95 - 1.2, 9.9 - 1.0 * np.clip(b.y - 10.2, 0, None))
    half = nose + (tower - nose) * ramp(41.4, 37.6, b.x - 0.45 * np.clip(13.4 - b.y, 0, 3))
    f = both(flat(b, SIGHT), np.maximum((az - half) * 0.8, crown(b) - 0.1 - 99 * (b.y > 10.2)), 0.3)
    f = cut(f, both(az - 1.7, 16.9 - b.y, 0.1), 0.1)
    back = b.x - np.interp(b.y, [9.3, 14.2, 19.4], [29.5, 30.6, 31.6])
    f = cut(f, both(back - 0.35, np.abs((b.y / 0.9) % 1 - 0.5) * 0.9 - 0.2, 0.1) + 9 * ((b.y < 10) | (b.y > 19)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 49, b.z) - 1.9, 12.6 - b.y), 0.15)
    m["sights"].append(skin(b, f, 16000))


def front(m):
    b = Block((197, 8, -10), (214, 20, 10), 0.3)
    az = np.abs(b.z)
    f = both(flat(b, rounded([(198.3, 11.9), (200.1, 18.4), (209.8, 17.8), (212, 16), (212, 11.9)], [0.3, 0.3, 1.5, 1.6, 0.3])), az - 2.4, 0.3)
    f = np.minimum(f, both(flat(b, near([(201.3, 8.6), (209.9, 8.6), (209.2, 12), (202, 12)], 8.6)), np.maximum(az - 9, crown(b)), 0.1))
    # the glowing dot faces the back
    face = b.x - 198.3 - 0.277 * (b.y - 11.9)
    dot = np.hypot((b.y - 16.2) * 1.04, b.z)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.45, face - 0.6), 0.05), 9000))
    ring = both(both(dot - 1.42, face - 0.25, 0.1), -0.05 - face)
    m["bead"].append(skin(b, cut(ring, np.maximum(dot - 0.75, face - 0.45), 0.05), 2500))
    m["fiber"].append(skin(b, both(both(dot - 0.72, face - 0.35, 0.1), 0.02 - face), 900))


# ---- frame ----
UPPER = np.vstack([[(24.4, -14.6), (178.2, -14.6), (174.9, -23.4), (173.6, -27.2), (172.4, -28), (121.8, -28), (121, -29.6), (120.7, -32), (120.5, -40)],
                   arc((120.3, -41.8), (119.5, -44.2), (118.3, -46.5), (115.4, -49.9), (113.4, -51.2), (110.6, -52.2), (107.3, -52.7), n=24), [(84, -53)],
                   arc((80.8, -53.2), (77.5, -54.2), (74.8, -55.9), (73.1, -57.9), (72.2, -60), n=12), [(57.1, -108.8), (56.4, -110), (54.4, -111.4), (50.6, -112.6), (10, -107.4), (8.2, -104.4), (21.6, -65.6), (23, -62.6)],
                   arc((24.4, -60.4), (27.8, -53), (30.6, -46.6), (31.2, -42.6), (29.6, -38.6), (26.6, -34.8), (22, -31.6), n=24), [(18.2, -30.6)], arc((15.4, -28.4), (14.8, -25.8), (16.2, -21.9), n=10), [(20.4, -20.2), (22.9, -18.2), (24, -16.6)]])
# where the grip part rolls over: only its front edge
STRAP = [(178, 20), (178, -20), (124, -20), (84, -40), (74.8, -55.9), (72.2, -60), (52, -125.4), (-20, -125), (-10, 20)]
BOW = np.vstack([arc((83.4, -38.6), (84.6, -33.8), (87.4, -30.6), (91, -28.4), (96, -27.8), n=20), [(106.7, -27.8)], arc((108.8, -28.1), (113, -30), (116.1, -33.4), (117.8, -38.7), (116.5, -43.5), (112.6, -47.6), (107.7, -49.4), n=30), [(97, -49.9)], arc((92, -50), (87.4, -47.4), (84.4, -43.4), n=10)])
# everything around the trigger is thinner, with a curved edge
THIN = np.vstack([[(98, -24.2), (107, -24.1)], arc((109.6, -24.5), (112, -25.6), (114.4, -26.7), n=8), [(140, -26.7), (140, -60), (82, -60)], arc((80.4, -53), (80.6, -48), (79.6, -41.4), (77.4, -38), (76.4, -34.4), (77.4, -30.2), (80.4, -27), (86, -25), n=30)])
CATCH = arc((66.9, -45.4), (67.6, -43.2), (69.6, -42.3), (73.6, -43), (75.6, -42.6), (78, -43.8), (79.4, -46.4), (78.4, -49), (75.6, -50), (73.2, -49.4), (71.4, -47.9), (68.4, -47.2), n=60)


def frame(m):
    b = Block((7, -114.5, -13), (180, -13, 13), 0.46)
    az = np.abs(b.z)
    # wider in front of the step, slimmer toward the tail
    half = 10.1 + 1.6 * ramp(95.6, 98.2, b.x)
    half = np.where(b.x < 30, np.interp(b.x, [14, 22, 30], [8.4, 9.6, 10.1]), half)
    f = pillow(flat(b, UPPER), b.z, half, 6.0, 0.42 * ramp(-46, -58, b.y), 0.5, flat(b, STRAP))
    f = np.minimum(f, both(az - 9.4, np.maximum(np.abs(b.x - 101) - 73, np.abs(b.y + 14.8) - 0.9)))
    f = cut(f, flat(b, BOW), 0.8)
    f = cut(f, both(flat(b, THIN), 5.2 - az, 3.4), 0.3)
    # the rail: a long groove, a slanted lower edge and three slots across
    deep = 2.4 * ramp(118.4, 121.5, b.x)
    groove = az - SIDE + deep - 1.2 * np.clip(np.abs(b.y + 24) - 0.9, 0, None)
    f = cut(f, both(-groove, 118.4 - b.x, 0.2), 0.12)
    f = both(f, np.where(b.x > 122, (az - 10.4) * 0.7 + (-26.6 - b.y) * 0.71, -9), 0.1)
    f = cut(f, np.maximum(np.min([np.abs(b.x - x) - 2.65 for x in (146.7, 156.5, 166.4)], axis=0), b.y + 26.5), 0.1)
    # hollow for the spring, the hammer and the magazine
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 9.1, 104 - b.x), 0.2)
    f = cut(f, both(np.maximum(az - 4.2, b.x - 44), -23 - b.y, 0.5), 0.3)
    wide = 0.28 * np.clip(-108.4 - 0.13 * (b.x - 20) - b.y, 0, None)
    f = cut(f, both(both(az - 7.0 - wide, np.abs(b.x - 36.4 - 0.31 * (b.y + 112)) - 17.2 + 4.5 * ramp(-64, -54, b.y) - wide, 1.6), b.y + 24, 0.4), 0.3)
    f = cut(f, both(az - 3.95, np.abs(b.x - 86.5) - 6, 0.3) + 99 * (np.abs(b.y + 39) > 9.4), 0.3)
    # seats for the pins and the magazine catch
    f = cut(f, np.maximum(np.hypot(b.x - 104.9, b.y + 19.8) - 2.75, 10.4 - az), 0.1)
    f = cut(f, np.maximum(flat(b, CATCH), 5 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 75.3, b.y + 46.3) - 3.7, 5 + b.z), 0.15)
    for x, y, r in ((29.5, -19.2, 2.2), (39, -26.2, 1.6), (13.9, -105, 1.95)):
        f = cut(f, np.maximum(np.abs(np.hypot(b.x - x, b.y - y) - r + 0.14) - 0.16, 8 - az), 0.05)
    m["receiver"].append(skin(b, f, 80000))
    m["hard"].append(pin((104.9, -19.8, 11.2), 2.45, 1.0, 1))
    # the catch in its seat with a slotted screw, and its button on the other side
    b = Block((65, -52, -13), (81, -40, 12), 0.24)
    lock = np.hypot(b.x - 76.8, b.y + 46.7)
    f = both(flat(b, CATCH) + 0.3, np.maximum(b.z - 9.8, 5 - b.z), 0.3)
    f = cut(f, np.maximum(np.abs(lock - 2.05) - 0.16, 9 - b.z), 0.05)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - 76.8) * 0.96 - (b.y + 46.7) * 0.28) - 0.4, lock - 1.9), 9 - b.z), 0.05)
    m["hard"].append(skin(b, f, 6000))
    r = np.hypot(b.x - 75.3, b.y + 46.3)
    f = both(r - 3.4, np.maximum(-b.z - 11.4, b.z + 5), 0.4)
    f = cut(f, np.maximum(np.abs(((b.x - 75.3 - 0.25 * b.y) / 1.05) % 1 - 0.5) * 1.05 - 0.2, 11 + b.z), 0.05)
    m["hard"].append(skin(b, f, 6000))


# the block down the back of the grip, covered in sharp little teeth
HOUSING = [(20.2, -61.6), (3.9, -102.4), (4.5, -104), (6.6, -106.2), (9.8, -107.4), (8.0, -104.4), (21.4, -65.6), (24, -62)]


def housing(m):
    b = Block((2, -109, -10), (30, -60, 10), 0.26)
    f = pillow(flat(b, HOUSING), b.z, 8.4, 5, 0.5, 0.4, flat(b, HOUSING[:4] + [(16, -106), (34, -62)]))
    # two sets of slanted cuts across the back leave diamonds
    out = -((b.x - 3.9) * 0.929 - (b.y + 102.4) * 0.371)
    along = (b.y + 102.4) * 0.929 + (b.x - 3.9) * 0.371
    for v in (along + b.z, along - b.z):
        f = cut(f, np.maximum(2.6 * np.abs((v / 4.0) % 1 - 0.5) - 0.85 - 0.6 * (out + 0.5), np.where(b.y > -104, -1.05 - out, 9)), 0.05)
    m["hard"].append(skin(b, f, 20000))


# ---- hammer, safeties, slide stop ----
HAMMER = [(28.4, 6), (24.8, 6.1), (22, 6.6), (19.4, 6.6), (17.4, 5.8), (15.9, 4), (14.9, 1.4), (15.1, -0.3), (15.8, -2.1), (17.5, -3.9), (22.3, -6.8), (23.5, -8), (24.3, -10), (24.2, -12.6), (23, -15.4), (23.6, -19), (28, -22), (33, -20), (33, -14), (30, -8), (30, 0)]
LOOP = arc((28, -2.6), (24.4, -4), (20.6, -1.8), (17.9, 0.2), (17.5, 1.8), (18.4, 3), (20.2, 3.3), (24, 2.9), (28, 2.2), n=50)


def hammer(m):
    b = Block((13, -24, -5), (35, 8, 5), 0.32)
    d = flat(b, HAMMER)
    f = cut(both(d, np.abs(b.z) - 3.6, 0.4), flat(b, LOOP), 0.4)
    # ridges around the thumb end
    turn = np.arctan2(b.y - 1, b.x - 21)
    f = cut(f, np.maximum(np.abs((turn / 0.17) % 1 - 0.5) * 1.1 - 0.22, -0.5 - d) + 9 * ((b.x > 24.4) | (b.y < 0)), 0.1)
    m["hard"].append(skin(b, f, 16000))


TAIL = np.vstack([[(17.2, -20.6), (13.8, -20.8), (10.4, -20.2), (7.1, -18.9), (3.6, -16.8), (1.6, -15.3), (0.7, -15.4), (0, -16.4), (0, -18.4), (0.7, -21), (1.9, -23.1), (3.5, -24.9), (5.9, -26.5), (14.8, -30.2)], arc((14.2, -28), (14.2, -25.6), (15.7, -21.6), n=8)])
PALM = np.vstack([arc((17.6, -31.6), (20.3, -33.4), (22, -35.1), (23.4, -37.2), (24.4, -40), (24.6, -42.8), (23.8, -46.6), (21.9, -50.4), n=30), [(18.6, -52), (15.2, -59.5), (15.4, -60.8), (16.1, -61.8), (25.4, -61.8), (31, -51), (37, -50), (37, -34), (26, -34)]])


def beavertail(m):
    b = Block((-1, -32, -12), (19, -14, 12), 0.32)
    half = np.interp(b.x, [0, 4, 10, 16], [5.2, 7.2, 8.2, 8.6])
    f = pillow(flat(b, TAIL), b.z, half, 3.6, 0.4, 0.5)
    # a bowl in the top with a lip all around
    floor = np.interp(b.x, [1.6, 3, 6, 10, 15], [-15, -18.6, -22, -24, -24.6])
    f = cut(f, both(both(np.abs(b.z) - half + 1.9, floor - b.y, 1.2), np.maximum(1.9 - b.x, b.x - 14.8), 0.8), 0.3)
    # carries on inside the frame, behind the gap
    f = np.minimum(f, both(flat(b, [(13, -25), (19, -24), (19, -30), (13, -28.5)]), np.abs(b.z) - 6.2))
    m["hard"].append(skin(b, f, 15000))
    b = Block((14, -63.5, -10), (39, -30, 10), 0.28)
    f = pillow(flat(b, PALM), b.z, np.interp(b.y, [-62, -50, -34], [7.6, 8.2, 8.6]), 6, 0.5, 0.5)
    m["hard"].append(skin(b, f, 14000))


PADDLE = near(np.vstack([arc((20.5, -29.8), (18.2, -29), (17, -27.2), (17.4, -25.4), (19.5, -24.4), n=14), arc((26, -22.6), (31, -21), (36, -19.5), (40, -18.2), (44, -17.4), (47, -17.3), (50, -18), (52.4, -19.4), n=30), [(53.7, -20.6), (52, -21)], arc((46, -21.1), (42, -21.8), (36.5, -24.2), (30, -26.8), (24, -28.6), n=16)]), 14.5)
WING = [(28, -24), (41.6, -20.8), (42, -22.3), (40, -25.8), (39.4, -29.4), (38, -32.8), (36, -34.8), (31.4, -36), (28.2, -34.4), (24, -28)]


def safety(m):
    b = Block((15, -30, 8.5), (56, -13.6, 20), 0.24)
    drop = np.interp(b.x, [17, 26, 36, 44, 47, 52, 54], [-24, -20.8, -17.7, -15.5, -15.4, -17, -18.6]) - b.y
    out = np.interp(b.x, [17, 27, 36, 44, 54], [12.6, 13.6, 16.2, 17.6, 17.2]) - 0.5 * np.clip(2.6 - drop, 0, None)
    f = both(flat(b, PADDLE), np.maximum((b.z - out) * 0.9, 9.6 - b.z), 0.5)
    # fine steps along the top where the thumb rests
    f = cut(f, np.maximum(np.maximum(np.abs((drop / 0.62) % 1 - 0.5) * 0.62 - 0.13, out - 0.3 - b.z), np.maximum(drop - 2.5, 30 - b.x)), 0.05)
    # the right one has a flat sunk into it further back
    patch = both(np.abs(b.x - 31.8) - 3.4, np.abs(b.y + 21.7 - 0.12 * (b.x - 31.8)) - 1.5, 0.3)
    m["hard"].append(skin(b, cut(f, np.maximum(patch, out - 0.5 - b.z), 0.1), 9000))
    m["hard"].append(mirror(skin(b, f, 9000), 2))
    # the plate the left one hangs on
    b = Block((23, -37, -13), (43, -19, -8), 0.26)
    m["hard"].append(skin(b, both(flat(b, WING), np.abs(b.z + 10.4) - 1.2, 0.3), 3500))


STOP = np.vstack([[(75, -14.7), (81, -14.7), (81.2, -16), (90, -16.3), (103.6, -15.8)], arc((106.6, -16.2), (108.6, -18.2), (109, -20.4), (108.2, -23), (106, -24.2), n=14), [(90, -23.1), (75, -22.2)]])


# only on the left: the slide stop with its ridged pad, and the little tube behind it
def leftside(m):
    b = Block((73, -26, -19), (111, -13, -9), 0.24)
    out = -b.z - 12.9 - 3.9 * ramp(90.4, 86.6, b.x - 0.5 * (b.y + 18))
    f = both(flat(b, STOP), np.maximum(out, b.z + 9.8), 0.4)
    # each ridge ends a bit sooner than the one above it
    f = cut(f, np.maximum(np.maximum(np.abs(((b.y + 14.7) / 1.12) % 1 - 0.5) * 1.12 - 0.3, -0.5 - out), np.maximum(-20.2 - b.y, b.x - 91.6 - 0.62 * (b.y + 16))), 0.06)
    m["hard"].append(skin(b, f, 12000))
    b = Block((38, -21.5, -14), (75, -14.4, -8), 0.26)
    f = join(rod(b.x, b.y, b.z, (40.4, -18.2, -11.2), (73.8, -18.2, -11.2), 1.8), both(np.abs(b.x - 57) - 16.4, np.maximum(np.abs(b.y + 18.2) - 2.4, np.abs(b.z + 9.9) - 0.9), 0.3), 0.6)
    m["hard"].append(skin(b, f, 5000))


# ---- trigger ----
BLADE = np.vstack([[(97.8, -28.1)], arc((96.5, -30.2), (95, -33), (94.1, -36), (93.7, -39), (94, -42.4), (94.9, -45.4), (96.4, -48), (98.4, -50.2), n=30), [(91, -50.4)], arc((87.6, -48.2), (85, -44.6), (83.7, -40.4), (84.2, -35.8), (86.2, -32.2), (89.4, -29.2), n=20), [(91.4, -28.4)]])


def trigger(m):
    b = Block((82, -52, -5), (100, -27, 5), 0.32)
    d = flat(b, BLADE)
    f = both(d, np.abs(b.z) - 3.7, 0.4)
    for x, y in ((91.5, -33.1), (90.7, -39.2), (91.9, -45.2)):
        f = cut(f, np.hypot(b.x - x, b.y - y) - 2.45, 0.15)
    # fine lines down the front
    f = cut(f, np.maximum(np.abs((b.z / 0.95) % 1 - 0.5) * 0.95 - 0.18, np.where((b.x > 93) & (b.y < -29), -0.25 - d, 9)), 0.05)
    m["stainless"].append(skin(b, f, 14000))


# ---- grip panels ----
PANEL = near([(43.8, -21.6), (45, -21), (52.6, -20.8), (54.4, -19.6), (57, -19.6), (62, -20.2), (68, -21.8), (73.5, -24.2), (74.3, -25.4), (70.2, -40), (69.4, -42), (67, -43.9), (66.2, -46), (66.6, -49), (66, -54), (47.2, -113), (46, -114), (18.3, -110.4), (17, -109.2), (15.6, -105.5), (13.6, -103.4), (12.9, -101.2)], 12)
THUMB = rounded([(50.4, -36), (62, -37), (68.6, -40), (66, -50), (45, -47.6), (46.4, -41)], 2)


# rows of scooped cuts that bend down toward the front, in slanted columns
def waves(b):
    t = b.x - 0.37 * (b.y + 70)
    bend = 0.10 * np.clip(t - 31, 0, None) + 0.24 * np.clip(t - 39, 0, None) + 0.012 * np.clip(t - 45, 0, None) ** 2
    cols = np.interp(t, [18, 24, 32, 40, 51, 58, 66], np.arange(7))
    k = np.floor(cols)
    row = ((b.y + bend) / 2.03 + 0.1 * (k % 2)) % 1
    return 0.45 * (1 - (2 * row - 1) ** 2) + 0.7 * (1 - (2 * (cols - k) - 1) ** 2) ** 0.8


def panel(w, thumb):
    b = Block((11, -114, 8), (76, -16, 18), 0.4)
    d = flat(b, PANEL)
    ends = flat(b, [(43.8, 10), (80, 10), (74.3, -23.8), (69.6, -41), (66, -52.4), (42, -128), (2.6, -127), (12.9, -99.6), (43.8, -20)])
    f = both(pillow(d, b.z, 16.6, 9, 0.3, 0.6, ends), 9.75 - b.z, 0.2)
    deep = waves(b) * ramp(0.2, 1.6, -d) * ramp(-110.5, -107.5, b.y + 0.13 * (b.x - 18))
    if thumb:
        # a smooth dished spot to reach the button
        spot = ramp(0.6, -1.2, flat(b, THUMB))
        deep = deep * (1 - spot) + spot * (1.3 + 0.9 * ramp(48, 68, b.x))
    f = np.maximum(f + np.where(b.z > 11, deep, 0), 9.75 - b.z)
    for x, y in ((55.7, -31.9), (30.6, -99.8)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - 3.6, 12.6 - b.z), 0.1)
    p = skin(b, f, 58000)
    return p if w > 0 else mirror(p, 2)


# a flat screw head with a six pointed star in it
def star(at, r, w):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 - 4), (x0 + r + 1, y0 + r + 1, z0 + 2), 0.26)
    u, v = b.x - x0, b.y - y0
    d, a = np.hypot(u, v), np.arctan2(v, u)
    f = both(d - r, np.maximum(b.z - z0 + 0.12 * np.clip(d - 1.9, 0, None), z0 - 3.4 - b.z), 0.4)
    p = skin(b, cut(f, np.maximum(d - 1.62 - 0.3 * np.cos(6 * a), z0 - 1.5 - b.z), 0.1), 4500)
    return p if w > 0 else mirror(p, 2)


def grips(m):
    m["grip"].append(panel(1, False))
    m["grip"].append(panel(-1, True))
    for w in (1, -1):
        for x, y in ((55.7, -31.9), (30.6, -99.8)):
            m["screws"].append(star((x, y, 14.6), 3.3, w))


# ---- magazine ----
PAD = [(18.6, -110.2), (17, -115.9), (17.5, -116.6), (41.6, -119.9), (47.3, -120.4), (52.6, -120.4), (54.6, -119.6), (55.7, -118), (55.9, -110.6), (54, -112.6), (52, -113.2), (36, -112.4)]


def magazine(m):
    b = Block((12, -117, -9), (66, -40, 9), 0.4)
    az = np.abs(b.z)
    mid = 36.4 + 0.31 * (b.y + 112)
    tube = both(both(az - 6.8, np.abs(b.x - mid) - 16.4, 2.5), np.maximum(b.y + 44 - 0.25 * (b.x - 56), -115 - b.y), 0.3)
    m["magazine"].append(skin(b, tube, 7000))
    b = Block((15, -122, -13), (58, -109, 13), 0.26)
    f = pillow(flat(b, PAD), b.z, 11.2, 5, 0.35, 0.5, np.maximum(12 - b.x, b.x - 56))
    # the top is scooped a little on the sides
    f = cut(f, np.maximum(9.6 - np.abs(b.z), -113.6 - 2.2 * np.sin(np.clip((b.x - 18) / 38, 0, 1) * np.pi) - b.y), 0.3)
    m["magazine"].append(skin(b, f, 14000))


FILES = {"body": [slide, barrel, frame, housing, hammer, beavertail, safety, leftside, trigger], "grips": [grips], "mag": [magazine], "plate": [plate], "sight": [front]}

if __name__ == "__main__":
    build("operator1911", FILES, sys.argv[1], sys.argv[2:])
