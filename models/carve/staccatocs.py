# a staccato cs, the short one, traced off the maker's straight photo. what it shares with the p gets moved over from there. x runs from the tip
# of the beavertail to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side. millimetres. use: python staccatocs.py folder [names]
import sys

import numpy as np

import staccatop as p
from plain import skin
from solid import Block, both, cut, join, ramp, rounded
from staccatop import SIDE, arc, build, crown, flat, pillow, pin, scallops

at = lambda points, dx, dy=0.0: np.asarray(points, float) + (dx, dy)


# a part of the p, moved over, and closer in on both sides if it has to be
def moved(piece, dx, dy=0.0, closer=0.0):
    def part(m):
        own = p.Parts()
        piece(own)
        for name, meshes in own.items():
            m[name] += [{**k, "pos": k["pos"] + np.float32([dx, dy, 0]) - np.sign(k["pos"][:, 2:]) * np.float32([0, 0, closer])} for k in meshes]
    part.__name__ = piece.__name__
    return part


# ---- slide ----
SLIDE = [(24.2, -14.2), (24.5, -9.5), (24.9, -6), (26.5, 0), (28.1, 4), (29.5, 7), (30.1, 10), (30.5, 12), (178.4, 12), (179.7, 11.2), (180.2, 7.4), (180.4, 2), (180.4, -5), (180.2, -13.5), (180.1, -20.3), (179.9, -23.5), (178.6, -24.4), (118, -24.4), (118, -14.2)]
PORT = rounded([(93.5, 16), (93.5, -3.3), (96.2, -3.3), (97.4, -3.8), (123.5, -3.8), (123.5, 16)], [0.2, 0.4, 1, 1, 4.4, 0.2])
RELIEF = rounded([(88.8, 4.4), (88.8, 1.5), (97, 1.5), (97, 16), (90.4, 16), (90.4, 11), (92.4, 10.4), (92.4, 6.8)], [0.4, 0.3, 0.2, 0.2, 0.2, 0.6, 1, 1])
DECK = [(26, 7.0), (39.0, 7.0), (39.4, 5.3), (85.6, 5.3), (86.7, 13), (86.7, 20), (26, 20)]
PLATE = [(29.65, 7.15), (39.1, 7.15), (39.6, 5.42), (85.45, 5.42), (86.4, 11.2), (86, 11.6), (41.3, 11.8), (41.3, 10), (30.3, 10), (30, 9)]


def slide(m):
    b = Block((23, -26, -13), (182, 14, 13), 0.42)
    az, r = np.abs(b.z), np.hypot(b.y, b.z)
    upper = both(both(az - SIDE, crown(b), 0.15), np.maximum(-14.2 - b.y, b.y - 11.4), 0.2)
    # the sides lean in toward the nose
    upper = both(upper, az - SIDE + 0.24 * (b.x - 178.4 - 0.3 * b.y), 0.1)
    tunnel = np.maximum(np.hypot(b.y + 15.1, b.z) - 9.2, 118 - b.x)
    f = both(join(upper, tunnel, 0.5), flat(b, SLIDE), 0.4)
    f = scallops(b, f, 41.4, 80.7, -11.6, 50.2, 4, pitch=7.4)
    f = scallops(b, f, 135.1, 166.5, -11.0, 142.8, 3, pitch=7.4)
    f = cut(f, flat(b, DECK), 0.1)
    # the long claw behind the opening lies across the cuts, on the right only
    x = np.where(b.x < 60.9, np.hypot(b.x - 60.9, b.y + 1.0) - 2.45, np.maximum(np.abs(b.y + 1.0) - 2.45, b.x - 93.3))
    f = cut(f, np.maximum(np.abs(x + 0.02) - 0.2, 10 - b.z) + 99 * (b.x > 93), 0.05)
    f = np.minimum(f, both(both(x + 0.2, b.z - SIDE + 0.15, 0.3), 8 - b.z))
    # the opening on the right
    f = cut(f, both(flat(b, PORT), -5.4 - b.z, 0.6), 0.25)
    f = cut(f, both(flat(b, RELIEF), SIDE - 0.5 * (b.x - 88.6) - b.z, 0.4), 0.2)
    # holes in the nose for the barrel and the spring
    f = cut(f, np.maximum(r - 8.2, 108 - b.x), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 15.1, b.z) - 7.0, 130 - b.x), 0.3)
    f = cut(f, flat(b, [(168.9, 9.85), (176.3, 9.85), (175.2, 13), (170, 13)]), 0.05)
    # the plate in the back with the firing pin in it
    back = b.x - np.interp(b.y, [-14.2, -9.5, -6, 0, 4, 7], [24.2, 24.5, 24.9, 26.5, 28.1, 29.5])
    stop = both(az - 4.9, np.abs(b.y + 3.4) - 8.6, 0.4)
    f = cut(f, np.maximum(np.abs(stop) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 76000))


# the barrel in the opening: a framed window with bright slanted flutes in it
def hood(m):
    b = Block((91, -10, -10), (128, 11, 11), 0.3)
    r, turn = np.hypot(b.y, b.z), 9.25 * np.arctan2(b.y, np.maximum(b.z, 0.01))
    f = both(r - 9.25, np.maximum(np.where(b.y > 4.2, 93.4, 94.5) - b.x, b.x - 127), 0.4)
    window = lambda x0, x1, low, high, soft: both(np.abs(b.x - (x0 + x1) / 2) - (x1 - x0) / 2, np.maximum(low - turn, turn - high), soft) + 99 * (b.z < 0)
    f = cut(f, both(window(95.9, 121.8, -1.9, 13.4, 5), 8.85 - r), 0.1)
    f = cut(f, both(window(97.6, 120.2, -0.2, 12.4, 4), 8.35 - r), 0.1)
    m["stainless"].append(skin(b, f, 14000))
    # thin ridges between the flutes
    u = (b.x - 0.42 * turn - 98.6) / 3.9
    field = window(98.8, 119.2, 1.2, 9.4, 4)
    flute = both(np.maximum(field, 7.6 - r), r - 8.4 - 0.5 * np.clip(1 - np.abs(u - np.round(u)) * 3.9 / 0.9, 0, 1), 0.1)
    m["polished"].append(skin(b, flute, 12000))


def plate(m):
    p.plate(m, PLATE, -3.7)


# ---- frame ----
FRONT = [(84.4, -14.35), (174.2, -14.35), (173.9, -16.6), (172.1, -22), (171.6, -24.8), (170.4, -27.8), (169.2, -28.5), (87.6, -28.8), (84.4, -28.3)]

# the tang sits a hair further back than on the p
REAR = at(p.REAR, -4.0) - np.where(p.REAR[:, :1] < 24, (0.45, 0), (0, 0))


def frame(m):
    b = Block((10.5, -46, -13), (176, -13, 13), 0.42)
    az = np.abs(b.z)
    front = p.rail(b, FRONT, 129.4, 163.2, 152.4)
    # slimmer behind the step, and narrows into the tang
    half = np.interp(b.x, [13, 20, 28], [8.6, 10.2, 11.0])
    back = pillow(flat(b, REAR), b.z, half, 2.4, 0.22 * ramp(30, 22, b.x), 0.4)
    back = cut(back, both(az - half + 2.4, np.interp(b.x, [12, 18, 24], [-24.6, -22.4, -17]) - b.y, 1.4), 0.4)
    f = join(front, back, 0.1)
    f = np.minimum(f, both(az - 9.8, np.maximum(np.abs(b.x - 100) - 71, np.abs(b.y + 14.6) - 0.9)))
    f = cut(f, np.maximum(np.hypot(b.y + 15.1, b.z) - 9.5, 108 - b.x), 0.2)
    # a slot for the hammer, and the hole that carries on down into the grip
    f = cut(f, both(np.maximum(az - 4.3, b.x - 44), -24 - b.y, 0.6), 0.3)
    f = cut(f, both(az - 9, np.abs(b.x - 46 - 0.3 * (b.y + 44)) - 14, 3) + 99 * (b.y > -31), 0.4)
    # the pin sits in a wider dished seat here
    f = cut(f, np.maximum(np.hypot(b.x - 105.2, b.y + 20) - 2.6 - 0.9 * np.clip(az - 11.1, 0, 0.9), 10.6 - az), 0.1)
    m["receiver"].append(skin(b, f, 46000))
    for w in (1, -1):
        m["hard"].append(pin((28.6, -19.2, 11.2), 1.9, 0.5, w))
    m["hard"].append(pin((105.2, -20, 11.5), 2.4, 0.3, 1))


# ---- grip ----
OUTER = np.vstack([arc((44.6, -21), (49.6, -19), (55, -17.6), (59, -16.9), (64, -17), (68, -18.2), (71, -20.2), (72.7, -23), (73.4, -26), (74.8, -28), (76.6, -28.5), n=40), [(129.4, -28.5), (129.2, -29.3)],
                   arc((127.6, -30.3), (125.9, -31.3), (124.4, -33), (122.8, -35.6), (122.2, -38.6), n=12), [(122.2, -46), (122.4, -54.3), (121.9, -56), (120.4, -57.3), (118.8, -57.6), (94, -57.5), (91.3, -57.1), (88.6, -56.2)],
                   arc((85, -55.9), (81.1, -56), (77.5, -56.8), (74.8, -58.3), (72.3, -61.2), (71, -64.2), (69.6, -69.8), (68.3, -75.2), n=30), [(58.4, -107.6)],
                   arc((58.4, -109.8), (60.6, -113), (61.1, -114.8), (60.8, -116.3), (59.5, -117.6), (57, -118.1), (53.6, -117.9), n=16), [(8.2, -107.3)], arc((6.2, -106), (4.7, -103.6), (4.4, -101.4), (5, -99.4), n=8),
                   [(16.8, -68.2), (17.8, -66.9), (20.1, -66.5), (24.4, -57.4), (27, -49), (27.8, -43.9), (35.6, -43.8)]])
ENDS = [(44.6, 20), (150, 20), (150, -80), (84, -80), (81.1, -56), (74.8, -58.3), (71, -64.2), (68.3, -75.2), (59, -105.4), (61.4, -114.8), (52, -160), (-20, -160), (4.2, -101.4), (16.8, -68.2), (24.4, -57.4), (27.8, -43.9), (35.6, -43.8), (44.6, -21)]
BOW = np.vstack([arc((82.4, -42), (83.8, -36.8), (86.8, -33.2), (90.4, -31.1), (95, -30.3), n=16), [(108.8, -30.3)], arc((111.1, -30.6), (114.4, -32.6), (117.4, -36.8), (118.4, -41.8), (117.6, -46.5), (114.4, -51), (110.8, -53.2), (106, -54), n=30), [(94, -54)], arc((90, -52.6), (85.4, -48.8), (83.2, -45.4), n=8)])
PANEL = rounded([(45.4, -23.4), (47.6, -21.2), (52, -20.2), (57, -19.7), (62, -20), (66.4, -21), (69, -23), (70.6, -25.6), (72.8, -29), (72.6, -31.5), (71.2, -35), (70.2, -39.8), (68.8, -41.4), (66, -42.4), (64, -44), (63.6, -46.4), (64.2, -49.4), (66, -52), (66.2, -54), (65.4, -56), (63.4, -56.8), (60, -57.6), (58.4, -60), (56.6, -64), (56.2, -66.5), (57.2, -69.4), (59.2, -71.6), (60, -73), (59.6, -75.6), (51.2, -104), (49.9, -106.2), (48.2, -106.6), (16.4, -99.3), (14.8, -97.8), (14.8, -96.4), (28.6, -60), (36.4, -41)], 0.9)
STRIPS = ([(12, -67.4), (18.8, -67.4), (6.9, -100), (-4, -100)], [(66.6, -76.5), (74, -76.5), (63, -107.4), (54.2, -106.6), (62.6, -79.4)])
GRIP = {**p.GRIP, "outer": OUTER, "ends": ENDS, "lip": at(p.LIP, -4.2, -0.2), "bow": BOW, "panel": PANEL, "strips": STRIPS, "catch": at(p.CATCH, -4.4), "lock": (76.0, -48.9), "screw": (57.4, -29.2), "pin": (119.9, -32.6), "move": -4.4, "wide": 8.7, "star": True,
        "top": [(133, -28.7), (58, -28.7), (58, -43.8), (0, -43.8), (0, -200), (133, -200)], "well": (34.4, 16.6), "low": (2, -120, -18.5), "high": (131, -15.6, 18.5)}


# like the one on the p, but it flares out at the bottom instead of wearing a separate magwell
def hold(b, g=GRIP):
    f = p.hold(b, g)
    low = -101.4 - 0.196 * (b.x - 13) - b.y
    f = f - 0.35 * ramp(-0.1, 0.25, low) - 0.09 * np.clip(low, 0, 7)
    f = both(f, flat(b, OUTER) - 99 * (b.y > -80), 0.8)
    # funnel for the magazine, and a hole through the back corner
    wide = np.clip(0.5 * (low - 4), 0, 3)
    f = cut(f, both(np.abs(b.z) - 11.6 - wide, np.abs(b.x - 34.4 - 0.325 * (b.y + 112)) - 16.6 - wide * 0.8, 4) + 99 * (low < 0), 0.4)
    return cut(f, np.maximum(np.hypot(b.x - 12.7, b.y + 104.2) - 2.05, 9 - np.abs(b.z)), 0.15)


def grip(m):
    p.grip(m, GRIP, hold)
    for w in (1, -1):
        m["hard"].append(pin((12.7, -104.2, 11.4), 1.9, 0.3, w))


# ---- magazine ----
PAD = rounded([(19.6, -109), (17.2, -119.2), (18.3, -121.6), (46, -128.2), (50.4, -128.5), (52.6, -126.4), (54.4, -118.8), (56, -112)], [0.4, 1.6, 2, 4, 2, 2, 0.6, 0.4])


def magazine(m):
    b = Block((10, -122, -13), (62, -46, 13), 0.42)
    az = np.abs(b.z)
    tube = both(both(az - 10.9 + 3.2 * ramp(-66, -50, b.y), np.abs(b.x - 34.6 - 0.325 * (b.y + 112)) - 15.6, 3), np.maximum(b.y + 48 - 0.2 * (b.x - 50), -113 - 0.24 * (b.x - 20) - b.y), 0.4)
    m["stainless"].append(skin(b, tube, 9000))
    b = Block((15, -131, -15), (58, -108, 15), 0.26)
    az = np.abs(b.z)
    f = pillow(flat(b, PAD), b.z, 13.2, 4, 0.3, 0.8, np.maximum(17.4 - b.x - 0.23 * (b.y + 119), b.x - 54.3 - 0.24 * (b.y + 119)))
    # a finger scoop on each side with three steps in it
    down = -114.6 - 0.235 * (b.x - 26) - b.y
    long = np.abs(b.x - 34) - 8.4
    for deep, reach in ((0.7, 4.2), (1.4, 2.8), (2.1, 1.4)):
        f = cut(f, both(both(long - reach + 1.4, down - reach + 0.4, 2.4), 13.2 - deep - az, 0.3), 0.15)
    m["magazine"].append(skin(b, f, 16000))


FILES = {"body": [slide, hood, moved(p.muzzle, -25.3), frame, moved(p.hammer, -3.7), moved(p.beavertail, -4.4, -0.8), moved(p.safety, -3.7, -0.2, 0.6), moved(p.leftside, -3.1, -0.1), moved(p.trigger, -4.9, -1.4)],
         "grip": [grip, moved(p.release, -4.3, -0.1)], "mag": [magazine], "plate": [plate, moved(p.rear, -3.7)], "sight": [moved(p.front, -25.1, 0.1)]}

if __name__ == "__main__":
    build("staccatocs", FILES, sys.argv[1], sys.argv[2:])
