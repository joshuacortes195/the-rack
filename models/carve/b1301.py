# a beretta 1301 tactical mod 2 in black: round shouldered receiver, sporting stock, long tube with a barrel clamp, ghost ring sights.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import glue, mirror, skin, tube
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp
from stock import smooth
from trg22 import build, wave

RAIL, TUBE = 10.007, -31.0

# ---- outlines traced off the store's side photos ----
trace = lambda *runs: draw(np.vstack(runs), 0.1, 2)
soft = lambda pts, n=80: curve(pts, n, False)
RECEIVER = trace(soft([(297, 1), (310, 7.4), (326, 12.4), (345, 15.4), (366, 16.6), (384, 16.6)]), [(498, 16.6), (498, -51.6), (476, -50.6)], soft([(440, -48.6), (420, -48.8), (402, -50.6), (386, -50.6), (372, -46), (356, -45), (330, -45), (309.6, -44)]), [(306, -30), (300, -10)])
STOCK = trace([(100, -22.4), (180, -17.2)], soft([(196, -16.1), (203, -16.1), (208.6, -18), (217, -22.6), (227, -24.6), (240, -23), (260, -16), (280, -7.6), (297, 1)]), [(330, 14), (330, -45)], soft([(309.6, -44), (291, -45.8), (275, -49), (262, -56.8), (253, -67), (246.6, -81), (243.6, -98), (243, -107)]),
              soft([(242, -107.2), (222, -106.8), (200, -105.4), (182, -102.4), (166, -99.4), (145, -102), (121, -110), (82, -129.6), (46, -145.4), (29, -150.6)]), soft([(27, -151.2), (15, -154), (11.4, -153), (10.4, -149), (8.6, -118), (5, -80), (2.2, -42), (2, -34), (4.4, -30.8), (9, -29.6)]))
CHECKER = trace(soft([(202.4, -93), (199.6, -84), (203, -72), (224, -58), (250, -42.6), (270, -34.6), (292, -28.6), (305, -28)]), [(320, -28), (320, -60), (262, -70)], soft([(256, -84), (250, -99), (226, -99.6), (210, -98)], 40))
PORT = draw([(415, 10), (483, 10), (488, 3), (488, -4), (481, -12.8), (415, -12.8)], [5, 5, 6, 8, 5, 1.4])
GUARD = trace(soft([(319, -44), (323.4, -47), (324.2, -53), (324.8, -61), (330, -69), (341, -74.6), (354, -75.7), (366, -73.6), (376, -67), (390, -57), (403, -50)], 160), [(403, -44), (319, -42)])
HOLE = trace(curve([(327.4, -53), (331.6, -47), (344, -44.8), (357, -45.2), (365.6, -48.6), (370.6, -55), (371.4, -62), (366, -69.8), (354, -73.3), (341, -72), (331, -66.2), (327.4, -59)], 140))
TRIGGER = trace(soft([(332.6, -40), (333.8, -48), (333.6, -57), (336.4, -69)], 40), soft([(338.6, -68), (336.6, -57), (337.6, -48), (341.6, -40)], 40))
EAR = trace(soft([(361.2, 15), (361.6, 22), (364.2, 29), (370, 35.8), (376.4, 37.8), (383, 36.8), (388, 32.6), (394, 29.6), (401, 28.6), (408, 27.6), (413, 24), (416, 17), (416, 15)], 140))
# front half: the scooped flats along the barrel, the panel with the slots, the checkered strip
FORE = draw([(497.95, -0.4), (757, -0.4), (757, -6), (823, -6), (825.8, -9), (825.8, -30), (822.4, -33), (822.4, -55.8), (752, -55.8), (748, -52), (497.95, -52)], [0.3, 0.3, 0.4, 2, 2, 3, 2, 2, 3, 2, 0.3])
FACET = trace(soft([(546, 4), (551, -2), (557, -10), (565, -15), (574, -16.6)], 50), [(742, -16.6), (757, -5.6), (826, -5.6), (826, 4)])
FRONT = draw([(742, -17), (753, -8), (757, -6), (840, -6), (840, -28), (757, -28)], [2, 2, 1, 1, 1, 3])
STRIP = draw([(543, -37), (546, -34.4), (793, -34.4), (805.6, -43), (798, -50.6), (546, -50.6), (543, -48)], 1)
CLAMP = draw([(870.6, 13), (907.6, 13), (909, 9), (904.6, -12), (901.6, -30), (899, -49), (881, -49), (878, -30), (871.6, -4), (869, 9)], [2, 2, 3, 6, 8, 5, 5, 8, 6, 3])
WING = draw([(906.6, 9.4), (909, 13.4), (916, 31), (919, 36.6), (924, 37.8), (932, 36.6), (936, 30), (940, 23.4), (950, 12.6), (950, 9.4)], [0.6, 2, 6, 3, 3, 4, 6, 6, 2, 0.6])
WINDOW = draw([(913, 14.2), (917, 23), (936, 23), (943.6, 14.2)], [1.4, 2.4, 2.4, 1.4])

slab = lambda x, a, c: np.maximum(a - x, x - c)
pair = lambda p: glue(p, mirror(p, 2))
# little raised diamonds, 1 along the grooves between them
grooves = lambda u, v, p: np.clip(1 - np.minimum(wave(u + v, p), wave(u - v, p)) / (0.3 * p), 0, 1)


# something round turned from (x, radius) spots
def lathe(spots, y=0.0, sides=128):
    x, r = np.array(spots, float).T
    return tube(np.column_stack([x + np.arange(len(x)) * 1e-4, 0 * x + y, 0 * x]), r, sides)


def receiver(m):
    b = Block((295, -53, -20), (500, 18, 20), 0.46)
    x, y, az = b.x, b.y, np.abs(b.z)
    # a flat panel on each side, round over the top, tucked in underneath. thin lines mark where the panel ends
    high = smooth((296, -12), (312, -5.4), (330, 0.2), (350, 3.8), (380, 4.6), (498, 4.8))(x)
    low = smooth((296, -31.6), (340, -31.6), (356, -33.6), (374, -37.2), (400, -38.2), (498, -39.6))(x)
    t = np.clip((y - high) / np.maximum(17 - high, 1), 0, 1)
    under = np.clip((low - y) / 13, 0, 1)
    half = 17.6 - 9.6 * (1 - np.sqrt(1 - t ** 2)) - 1.0 * (t > 0) - 0.8 * (under > 0) - 6.0 * under ** 2
    f = both(flat(b, RECEIVER), (az - half) * 0.85, 0.5)
    # opening on the right, the slot the handle runs back in, hollow behind them
    f = cut(f, np.maximum(flat(b, PORT), -b.z), 0.4)
    f = cut(f, np.maximum(both(slab(x, 348, 420), slab(y, -12.6, -5.8), 1.6), 6 - b.z), 0.3)
    f = cut(f, both(np.hypot(y + 1.4, b.z) - 13.4, 344 - x, 1), 0.3)
    # loading port underneath
    f = cut(f, both(both(slab(x, 398, 486), y + 40, 3), az - 11.4, 2), 0.5)
    # recess for the bolt release
    f = cut(f, np.maximum(both(slab(x, 455, 490.4), slab(y, -35.6, -25.6), 1.6), 16.7 - b.z), 0.3)
    # seat of the safety, a pin above it
    f = cut(f, np.maximum(np.hypot(x - 372, y + 46.8) - 7, 9.4 - az), 0.3)
    f = cut(f, np.maximum(np.hypot(x - 371.4, y + 34.8) - 2, 16 - az), 0.2)
    m["receiver"].append(skin(b, f, 110000))
    m["studs"] += [stud((371.4, -34.8, w * 16.6), 1.8, w, 0) for w in (1, -1)]


def trigger(m):
    b = Block((317, -77, -12), (405, -41, 12), 0.36)
    f = both(cut(flat(b, GUARD), flat(b, HOLE), 0.8), np.abs(b.z) - line(b.y, [-76, -66, -52, -46], [6.0, 6.0, 8.4, 9.8]), 1.0)
    m["guard"].append(skin(b, f, 34000))
    b = Block((331, -71, -5), (343, -39, 5), 0.24)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.4, 1), 8000))
    # big round safety across the front of the guard
    b = Block((364, -55, -15), (380, -39, 15), 0.3)
    q = np.hypot(b.x - 372, b.y + 46.8)
    f = both(q - 6.5, np.abs(b.z) - 12.4 + 0.02 * q ** 2, 0.7)
    m["knobs"].append(skin(b, cut(f, np.maximum(np.abs(q - 4.6) - 0.3, 11.2 - np.abs(b.z)), 0.1), 8000))
    # gate that lifts under the loading port
    b = Block((398, -50, -12), (486, -40, 12), 0.45)
    f = both(both(slab(b.x, 400, 484), np.abs(b.y + 45) - 1.0, 0.6), np.abs(b.z) - 10.6, 2)
    m["hard"].append(skin(b, f, 7000))


def bolt(m):
    # dark bolt behind the opening with a thin bright ring near its nose, and a bright link in the slot
    m["bolt"].append(lathe([(346, 0.1), (346, 12), (474, 12), (476, 10.6), (476, 0.1)], -1.4))
    m["stainless"].append(lathe([(475, 0.1), (475, 10), (478, 10), (478, 0.1)], -1.4))
    m["bolt"].append(lathe([(477, 0.1), (477, 9.4), (490, 9.4), (490, 0.1)], -1.4))
    b = Block((380, -13, 8), (402, -4, 15), 0.3)
    m["stainless"].append(skin(b, both(both(slab(b.x, 383, 399), slab(b.y, -11.2, -6.4), 0.6), slab(b.z, 10, 14), 0.4), 2000))
    # hollow round handle that sticks out to the side
    b = Block((444, -20, 8), (464, 1, 38), 0.3)
    q = np.hypot(b.x - 454, b.y + 9.4)
    f = both(q - line(b.z, [10, 18, 19, 33, 35.6], [5, 5, 8.2, 8.2, 7.4]), slab(b.z, 9, 35.6), 0.6)
    f = cut(f, np.maximum(q - 5.6, 24 - b.z), 0.6)
    m["handle"].append(skin(b, f, 18000))
    b = Block((449, -15, 21), (459, -4, 27), 0.3)
    q = np.hypot(b.x - 454, b.y + 9.4)
    m["screws"].append(skin(b, cut(both(q - 3.0, slab(b.z, 22, 25.6), 0.5), np.maximum(q - 1.3, 24.4 - b.z), 0.2), 3000))
    # bolt release: a long pad with a dished middle
    b = Block((454, -37, 14), (492, -24, 21), 0.28)
    f = both(both(slab(b.x, 456, 489.6), slab(b.y, -34.8, -26.4), 1.4), slab(b.z, 15, line(b.x, [456, 462, 489], [17.2, 18.6, 18.6])), 0.5)
    f = cut(f, np.maximum(both(slab(b.x, 463.6, 487.6), slab(b.y, -33, -28), 1.6), 17.6 - b.z), 0.5)
    m["knobs"].append(skin(b, f, 9000))


def barrel(m):
    # sleeve where it leaves the receiver, then a long plain barrel
    m["barrel"].append(lathe([(488, 0.1), (488, 12.6), (511, 12.6), (512, 12.2), (512.4, 11.4), (560, 10.7), (700, 10.2), (880, 10.0), (941, 10.0)]))
    b = Block((939, -12, -12), (960, 12, 12), 0.26)
    q = np.hypot(b.y, b.z)
    f = both(q - 10.0, slab(b.x, 940, 958.5), 0.8)
    m["barrel"].append(skin(b, cut(f, np.maximum(q - 8.7, 942 - b.x), 0.4), 14000))
    m["bore"].append(skin(b, both(q - 8.8, slab(b.x, 941, 943), 0.2), 3000))
    # magazine tube
    m["barrel"].append(lathe([(700, 13.6), (827, 13.6), (827.2, 14.6), (831.6, 14.6), (832, 14.2), (907, 14.2)], TUBE))
    # its long cap, with grooves cut along it
    b = Block((904, TUBE - 16, -16), (956, TUBE + 16, 16), 0.36)
    q, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.y - TUBE, b.z)
    f = both(q - 14.8, slab(b.x, 906, 954.4), 1.2)
    slot = np.hypot(np.maximum(np.abs(b.x - 929.6) - 17.6, 0), wave(a, np.pi / 4) * 14.8) - 1.5
    f = cut(f, np.maximum(slot, 13.4 - q), 0.4)
    f = cut(f, np.maximum(q - 9, 952 - b.x), 0.6)
    m["knobs"].append(skin(b, f, 30000))


def rail(m):
    b = Block((415, 14, -12), (499, 26, 12), 0.36)
    f = both(both(slab(b.y, 15.4, 24.2), np.abs(b.z) - line(b.y, [15.4, 18.6, 20, 22.4, 24.2], [8.2, 8.2, 10.5, 10.5, 8.8]), 0.25), slab(b.x, 416.6, 497), 0.4)
    f = cut(f, np.maximum(2.6 - wave(b.x - 442, RAIL), 21.4 - b.y), 0.2)
    # screws that hold it down
    for x0 in (427, 487):
        q = np.hypot(b.x - x0, b.z)
        f = cut(f, np.maximum(q - 3.2, 19.4 - b.y), 0.2)
        m["screws"].append(skin(b, cut(both(q - 3.0, slab(b.y, 18, 20.8), 0.3), np.maximum(q - 1.3, 19.8 - b.y), 0.1), 2000))
    m["rail"].append(skin(b, f, 34000))


def rear(m):
    # ghost ring between two rounded ears
    b = Block((359, 13, -14), (418, 39, 14), 0.34)
    y, az, d = b.y, np.abs(b.z), flat(b, EAR)
    f = both(d, az - 12.2, 0.5)
    f = cut(f, np.maximum(az - 8.8, 19 - y), 0.4)
    m["sights"].append(skin(b, f, 28000))
    b = Block((371, 17, -9), (382, 39, 9), 0.24)
    r = np.hypot(b.y - 30.8, b.z)
    f = both(join(r - 5.6, both(slab(b.y, 18, 28), np.abs(b.z) - 6.6, 0.5), 0.4), np.abs(b.x - 376) - 2.0, 0.3)
    m["sights"].append(skin(b, cut(f, r - 3.4, 0.4), 12000))
    # windage knob on the right with its end showing on the left, a small screw further front
    b = Block((369, 19, -14), (383, 33, 16), 0.28)
    u, v = b.x - 375.8, b.y - 26
    f = both(np.hypot(u, v) - np.where(b.z > 11, 5.0 - 0.3 * (np.cos(20 * np.arctan2(v, u)) > 0.3), 3.0), slab(b.z, -12.8, 14.8), 0.4)
    f = np.where(np.abs(b.z) < 8.4, np.maximum(f, 24 - b.y), f)
    m["screws"].append(skin(b, cut(f, np.maximum(np.abs(v) - 0.6, 13.8 - b.z), 0.1), 9000))
    m["screws"] += [stud((401.4, 24.4, w * 11.6), 1.5, w, 0.7, 0.8) for w in (1, -1)]


def front(m):
    # post between two winged guards, all on one foot that sits on the barrel
    b = Block((905, 6, -11), (952, 39, 11), 0.34)
    x, y, az = b.x, b.y, np.abs(b.z)
    f = both(cut(flat(b, WING), flat(b, WINDOW), 0.4), slab(az, 5.8 + 0.06 * (y - 12), 8.2 + 0.06 * (y - 12)), 0.4)
    f = join(f, both(both(slab(x, 907, 949.6), slab(y, 8, 13.4), 0.6), az - 8.2, 0.6), 0.6)
    f = join(f, both(both(slab(x, 919, 931 - (y - 12) * 0.12), slab(y, 12, 34.6), 0.3), az - 1.3, 0.3), 0.6)
    f = cut(f, np.hypot(y, b.z) - 9.9, 0.2)
    m["sights"].append(skin(b, f, 30000))
    # the dot you look at
    m["bead"].append(lathe([(918.6, 0.02), (918.6, 1.1), (920.4, 1.1)], 32.4, 24))


def clamp(m):
    # wraps the barrel and the tube, with a round sling socket on each side
    b = Block((867, -51, -21), (911, 15, 21), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, CLAMP)
    around = np.minimum(np.minimum(np.hypot(y, b.z) - 13.2, np.hypot(y - TUBE, b.z) - 17.4), np.maximum(az - 14.4, slab(y, TUBE, 0)))
    f = both(d, around, 0.7)
    # raised plate with grooves over the barrel, two screws below it
    f = join(f, both(both(d + 2, slab(y, -9.4, 6.4), 1), az - 15.0, 0.5), 0.4)
    f = cut(f, np.maximum(np.minimum(np.abs(y - 1.4), np.abs(y + 4.4)) - 0.6, np.maximum(14.3 - az, d + 3.6)), 0.2)
    ring = np.hypot(x - 890, y + 32)
    f = join(f, both(ring - 9.4, az - 19.2, 0.8), 0.6)
    f = cut(f, np.maximum(ring - 5.0, 15 - az), 0.5)
    f = cut(f, np.minimum(np.hypot(y, b.z) - 9.9, np.hypot(y - TUBE, b.z) - 14.1), 0.2)
    screws = (884.6, 896.4)
    for x0 in screws:
        f = cut(f, np.maximum(np.hypot(x - x0, y + 14) - 2.6, 13.2 - az), 0.2)
    m["hard"].append(skin(b, f, 46000))
    m["screws"] += [stud((x0, -14, 13.6 * w), 2.4, w, 1.2) for x0 in screws for w in (1, -1)]
    # steel lining of the socket
    b = Block((883, -39, 13), (897, -25, 21), 0.3)
    q = np.hypot(b.x - 890, b.y + 32)
    m["steel"].append(pair(skin(b, cut(both(q - 6.4, slab(b.z, 14.4, 19.6), 0.5), np.maximum(q - 4.8, 15.4 - b.z), 0.3), 5000)))


def forend(m):
    b = Block((496, -57, -25), (827, 1, 25), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # starts as wide as the receiver and swells out, round belly below
    belly = np.clip((-31 - y) / 25, 0, 1)
    half = smooth((497, 17.8), (520, 18.6), (550, 21.6), (580, 22.4), (826, 22.4))(x) - 10.0 * (1 - np.sqrt(1 - belly ** 2)) - 0.7 * ramp(-31.6, -32.6, y)
    # the long scoop beside the barrel, then the block with the slots stands proud
    into = -flat(b, FACET)
    half = half - np.clip(into, 0, 2.4) * 0.7 - np.clip(into - 1, 0, 20) * 0.26
    half = np.maximum(half, 21.6 - np.clip(flat(b, FRONT) + 0.2, 0, 14))
    # checkered strip, set in a little
    s = flat(b, STRIP)
    half = half - 0.6 * ramp(0.4, -0.2, s) + 0.45 * (1 - grooves(x * 0.8, y, 2.3)) * ramp(-0.6, -1.0, s)
    f = both(flat(b, FORE), (az - half) * 0.82, 0.7)
    # room for the barrel and the magazine tube
    f = cut(f, np.hypot(y, b.z) - 12.7, 0.4)
    f = cut(f, np.hypot(y - TUBE, b.z) - 14.9, 0.4)
    # one long and one short slot on each side
    for x0, x1 in ((762, 794), (804, 818.6)):
        f = cut(f, np.maximum(both(slab(x, x0, x1), np.abs(y + 15.2) - 3.5, 2), 13 - az), 0.4)
    m["poly"].append(skin(b, f, 150000))


# the stock as one solid, softly rounded toward its edges, up to the slanted joint with the receiver
def whole(b, d, edge):
    x, y = b.x, b.y
    half = smooth((0, 18.6), (60, 19.6), (150, 20.2), (190, 19.0), (225, 16.2), (255, 15.6), (285, 16.6), (300, 17.4), (330, 17.4))(x)
    # a soft shoulder runs down from the comb, in front of it the grip is slimmer
    ahead = (x - 206) * 0.82 + (y + 20) * 0.57
    half = half - 2.6 * ramp(-5, 1.5, ahead) * ramp(262, 232, x)
    # the lower tip of the grip tucks in
    half = half - 2.4 * ramp(-96, -108, y) * ramp(160, 185, x)
    deep = smooth((0, 13), (120, 17), (200, 17), (240, 15), (290, 15), (310, 12))(x)
    t = np.clip(-d / deep, 0, 1)
    half = half * (1 - 0.62 * (1 - np.sqrt(1 - (1 - t) ** 2.2)))
    joint = line(y, [-45, -30, -10, 2], [309.6, 306, 300, 297]) - 0.05
    return both(np.maximum(d, x - joint), (np.abs(b.z) - half) * 0.8, edge)


pad_end = lambda y: smooth((-156, 29.4), (-120, 24.2), (-90, 20.0), (-60, 17.2), (-26, 15.4))(y)


def stock(m):
    b = Block((13, -157, -23), (312, 5, 23), 0.6)
    f = whole(b, flat(b, STOCK), 1.2)
    # smooth plastic, sunk where the checkered part sits
    f = np.maximum(f, np.minimum(0.1 - flat(b, CHECKER), f + 1.4))
    # hidden tongue that reaches into the receiver, so no light gets through the joint
    f = np.minimum(f, np.maximum(np.maximum(flat(b, STOCK) + 0.8, np.abs(b.z) - 9), slab(b.x, 290, line(b.y, [-45, -30, -10, 2], [311, 307.4, 301.4, 298.4]))))
    m["poly"].append(skin(b, both(f, pad_end(b.y) - 0.05 - b.x, 0.3), 90000))
    b = Block((198, -109, -21), (311, -26, 21), 0.42)
    c = flat(b, CHECKER)
    f = whole(b, flat(b, STOCK), 1.2)
    u, v = b.x * 0.86 + b.y * 0.5, b.y * 0.86 - b.x * 0.5
    m["grip"].append(skin(b, both(f + 0.2 + 0.4 * grooves(u * 0.75, v, 2.2) * ramp(-0.8, -1.4, c), c, 0.3), 90000))
    # rubber pad, with a thin line around it near the stock
    b = Block((0, -157, -23), (31, -27, 23), 0.42)
    f = both(whole(b, flat(b, STOCK), 2.5), b.x - pad_end(b.y), 0.3)
    m["rubber"].append(skin(b, cut(f, np.maximum(np.abs(b.x - pad_end(b.y) + 2.0) - 0.3, -f - 0.8), 0.1), 28000))


FILES = {"body": (receiver, trigger, bolt, barrel), "stock": (stock,), "forend": (forend,), "rail": (rail,), "rear": (rear,), "front": (front,), "clamp": (clamp,)}

# b1301.py folder [file or part names]
if __name__ == "__main__":
    build("b1301", FILES, 1, sys.argv[1], sys.argv[2:])
