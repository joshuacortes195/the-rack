# a barrett mrad in flat dark earth: folding skeleton stock, one long upper with m-lok slots, fluted 26 inch barrel with a brake.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import skin, tube
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp, rod
from stock import smooth
from trg22 import build, pebble, wave

RAIL, MLOK, SMALL = 10.007, 40, 24.92

# ---- outlines traced off the maker's side photo, details off its close-ups ----
UPPER = draw([(236, 9.4), (243.6, 22.6), (344, 22.6), (355.6, 36), (355.6, 40), (930, 40), (930, 31), (949.6, 11.4), (957, 3.4), (957.6, -12), (956, -20.6), (940, -23.2), (626, -23.2), (607, -29), (556, -29), (549, -22), (540, -21), (240, -21), (240, 9.4)],
             [3, 5, 0.6, 0.6, 0.2, 0.2, 0.6, 1, 1, 3, 1.4, 3, 3, 3, 3, 2, 0.3, 0.3, 0.3])
# the wide part of the upper around the bolt, and the lug the two barrel screws go through
BROAD = draw([(200, 50), (533, 50), (548, 9.6), (546, -10), (540, -30), (200, -30)], [1, 1, 8, 8, 1, 1])
LUG = draw([(541, -30), (545, -14), (549, -11.4), (618, -11.4), (628, -20), (628, -34), (541, -34)], [1, 4, 4, 6, 3, 1, 1])
PORT = draw([(425, 18.6), (527, 18.6), (527, -1.6), (425, -1.6)], 2.4)
LOWER = draw([(240, -21), (531, -21), (534.4, -20.6), (545, -26.6), (538, -33), (533.4, -40), (533.4, -47.4), (530, -48.4), (466, -58.6), (455, -62), (447, -69), (440, -79), (434.6, -83.2), (410, -83.2), (407.6, -91), (401.6, -95.4), (357, -95.4), (347.4, -90), (346.6, -58), (313, -57.4), (306, -45.6), (298, -41.4), (287, -41), (262, -43.6), (240, -44.2)],
             [0.3, 0.3, 1, 3, 6, 5, 0.8, 0.8, 24, 14, 20, 14, 4, 1, 6, 4, 6, 4, 0.5, 0.5, 14, 8, 10, 20, 0.6])
GUARD = draw([(350.6, -57.6), (406.6, -57.6), (410.6, -62), (409.4, -84), (402.4, -91.4), (358, -91.4), (350.6, -85)], [6, 6, 5, 6, 5, 7, 8])
# the thicker front of the lower, around the magazine
WELL = draw([(380, -10), (380, -24.6), (404, -25.6), (416, -32), (421.6, -44), (422.4, -92), (560, -92), (560, -10)], [1, 8, 14, 14, 12, 1, 1, 1])
PADS = [draw(p, r) for p, r in (([(431, -24.4), (459, -24.4), (459, -31.6), (431, -31.6)], 3.5), ([(465.4, -24.4), (493.6, -24.4), (493.6, -31.6), (465.4, -31.6)], 3.5), ([(500, -24.4), (528.8, -24.4), (528.8, -31.6), (500, -31.6)], 3.5),
        ([(431, -35.4), (458.8, -35.4), (458.8, -56.4), (431, -56.4)], 3), ([(465.6, -35.4), (493.4, -35.4), (493.4, -49.8), (465.6, -53.8)], 3), ([(500, -35.4), (528.6, -35.4), (528.6, -43), (500, -47.4)], 3),
        ([(431, -60.4), (444.4, -60.4), (436.6, -74.4), (431, -76)], [2.5, 2.5, 3, 2.5]))]
GRIP = draw([(289, -40.6), (298, -40.6), (306, -45), (313.4, -56.8), (346, -56.8), (345.8, -80), (343.6, -87), (338, -92), (329, -112), (317.4, -140), (315.8, -147), (317.4, -152), (316.4, -156), (311, -157.8), (300, -154.4), (283, -146), (266, -138.4), (265, -135), (276, -117), (300, -78), (304, -69), (303.4, -61), (298, -53), (290, -47)],
            [0.4, 8, 14, 0.5, 0.5, 8, 5, 14, 60, 14, 6, 3, 2, 2, 30, 30, 1.4, 1.4, 60, 16, 12, 12, 10, 5])
PALM = draw([(299, -84), (312, -89), (326, -93.6), (327.6, -98), (309, -146), (303, -148.4), (277, -138), (276, -133)], [4, 14, 3, 4, 4, 4, 4, 4])
TRIGGER = draw(np.vstack([curve([(365.4, -52), (365.2, -62), (366, -70), (369, -78), (374.4, -87)], 50, False), curve([(376.2, -85.8), (371.8, -77.6), (369, -70), (368.2, -62), (369, -52)], 50, False)]), 0.1, 2)
CATCH = draw([(417.6, -76), (424, -80), (424, -85), (418.4, -96.6), (416.4, -99), (410, -99.6), (409.6, -97), (415.4, -91), (416.6, -84)], [1, 1, 3, 2, 1.4, 0.8, 0.8, 4, 4])
MAG = draw([(429.8, -30), (529.4, -30), (531.4, -87.4), (534.8, -89), (535.4, -92), (531, -95.6), (438, -110), (431.4, -110.8), (429.8, -109)], [0.5, 0.5, 1, 1.4, 1.4, 2, 6, 1, 0.6])
MAG_PADS = [draw(p, 2.4) for p in ([(449, -65.4), (460.4, -64), (460.4, -76.6), (442.6, -79)], [(467, -61.6), (495.4, -57.4), (495.4, -72.6), (467, -76.6)], [(501.4, -56), (524.4, -50.6), (524.4, -66), (501.4, -69.4)],
            [(433.2, -85), (460.4, -80.8), (460.4, -98.6), (433.2, -102.8)], [(467, -80), (495.4, -75.6), (495.4, -92.8), (467, -97)], [(501.4, -74.8), (524.4, -71), (524.4, -88.4), (501.4, -91.8)])]
STOCK = draw([(56.6, 9.2), (223, 9.2), (223, -44.2), (166, -44.4), (154, -47.4), (145.6, -55), (142.4, -65), (142.4, -80.4), (79.6, -80.4), (74.8, -106), (70.4, -111.6), (56.6, -111.6)], [0.8, 0.4, 0.4, 24, 14, 12, 14, 0.8, 1, 8, 4, 1])
HOLES = [draw(p, r) for p, r in (([(71.6, -22), (96.2, -22), (96.2, -47), (71.6, -47)], 3.6), ([(103, 5.6), (143.4, 5.6), (143.4, -42), (106, -42), (98.4, -34), (98.4, 0)], [5, 2, 3, 7, 7, 5]),
         ([(160.6, 5.8), (206, 5.8), (212.4, -1), (195, -33), (190.6, -41.4), (166, -41.4), (160.6, -36)], [2, 6, 7, 10, 5, 6, 5]), ([(98, -47.6), (136, -47.6), (140.6, -54), (136, -63), (98, -63), (96, -55)], [6, 5, 8, 5, 6, 8]))]
SHALLOW = [draw(p, r) for p, r in (([(63.4, 6), (90.6, 6), (90.6, -9.8), (63.4, -9.8)], 5), ([(64, -13), (96.6, -13), (96.6, -47.6), (64, -47.6)], 6), ([(90, -47), (141, -47), (141, -63.6), (90, -63.6)], 7), ([(70, -66.6), (150, -66.6), (150, -75.4), (70, -75.4)], 4.3))]
BUTT = draw(np.vstack([curve([(12, 23.8), (6, 22.8), (2, 20.4), (0.6, 16), (1.4, 6), (3, -12), (5.2, -36), (5.8, -56), (4.8, -78), (3.8, -93), (5, -98.6), (10, -101)], 120, False), [(26, -101.4), (42.4, -100.8), (42.4, 23.2), (26, 24)]]), 0.1, 2)
# the bent cheek piece: its cross section, and its outline from the side
half_bend = curve([(14.2, -40), (14.2, -12), (14.4, 2), (16, 11), (19.6, 17.4), (21.2, 21.6), (19.6, 25.6), (14, 28.2), (7, 29), (0, 29.1)], 80, False)
BEND = np.vstack([half_bend, half_bend[-2::-1] * [-1, 1]])
CHEEK = draw([(77.4, 34), (227.4, 34), (227.4, 21), (222, 19), (207, 19), (194, 13.6), (178, 4), (167, -5), (161, -16), (159, -30), (155.6, -34.8), (145.4, -34.8), (141.8, -31), (140, -14), (134.6, -5), (120, 5), (108, 13.6), (95, 19), (80, 19), (77.4, 22)],
             [0.4, 0.4, 3, 3, 14, 20, 20, 14, 14, 6, 4, 4, 5, 12, 14, 30, 20, 14, 3, 2])

slab = lambda x, a, c: np.maximum(a - x, x - c)
top = lambda x: 37.6 - 0.01 * (x - 355)


# teeth along the top. the whole rail runs downhill toward the front by 10 mil
def rail(b):
    v = b.y - top(b.x)
    f = both(both(v, np.abs(b.z) - line(v, [-9, -5, -3.4, -1.6, 0], [8.2, 8.2, 10.5, 10.5, 8.9]), 0.25), np.maximum(slab(b.x, 355.8, 929.8), -9 - v), 0.4)
    gap = 2.4 - wave(b.x - 360.5, RAIL)
    return cut(f, np.maximum(gap, -3 - v), 0.2)


def upper(m):
    # carved in two lengths so the edges stay crisp
    for x0, x1, count in ((234, 560, 90000), (559.6, 960, 110000)):
        b = Block((x0, -30, -26), (x1, 39, 26), 0.5)
        x, y, az = b.x, b.y, np.abs(b.z)
        # flat sides, slanted faces above and below, a straight riser under the rail
        half = line(y, [-29, -23.2, -11.5, 9.4, 22.4, 22.8, 32], [9, 12.4, 23.4, 23.4, 13.0, 12.2, 10.6])
        broad = line(y, [-30, -21, -10, 9.4, 22.4, 22.8, 32], [23.4, 23.4, 23.4, 23.4, 13.0, 12.2, 10.6])
        half = np.maximum(half, np.minimum(broad, 23.4 - np.clip(flat(b, BROAD), 0, 12)))
        half = np.where(y < -9, np.maximum(half, 20.4 - np.clip(flat(b, LUG) + 0.2, 0, 12)), half)
        # behind the handle the lower edge slants in to meet the lower receiver
        half = half - np.clip((-9.8 - y) * 0.6, 0, 6) * ramp(393, 384, x)
        f = both(np.maximum(flat(b, UPPER), y - top(x) + 3), (az - half) * 0.76, 0.35)
        f = np.minimum(f, rail(b))
        # tunnel for the bolt and barrel, open at the back and front
        f = cut(f, np.maximum(np.hypot(y, b.z) - np.where(x < 535, 12.6, 16.4), slab(x, 200, 1000)), 0.4)
        # the opening on the right and the long slot the handle runs in
        f = cut(f, np.maximum(flat(b, PORT), 2 - b.z), 0.5)
        f = cut(f, np.maximum(both(slab(x, 243, 407.4), slab(y, 7.2, 14.6), 0.6), 4 - b.z), 0.3)
        f = cut(f, np.maximum(both(slab(x, 393, 407.4), slab(y, -40, 14.6), 1), 6 - b.z), 0.4)
        # hole up from the magazine
        f = cut(f, np.maximum(np.maximum(slab(x, 432, 527), y), az - 13), 0.3)
        # long scoops beside the barrel
        for y0, r, deep, xa, xb in ((-0.5, 5.2, 21.4, 563.8, 622.2), (15.9, 3.2, 17.0, 562.4, 622.8)):
            f = cut(f, both(rod(x, y, 0 * b.z, (xa, y0, 0), (xb, y0, 0), r, flat=False), deep - az, 1.6), 0.4)
        # full slots on the flats, short ones on the slants, the first pair stops short
        f = cut(f, np.maximum(both(both(wave(x - 672.5, MLOK) - 16, slab(x, 650, 932), 1), np.abs(y - 0.2) - 3.6, 2), 10 - az), 0.35)
        short = both(wave(x - 645.4, SMALL) - 8.2, np.abs(np.abs(y) - 15.6) * 1.34 - 3.5, 3.4)
        f = cut(f, np.maximum(np.maximum(short, slab(x, 630, 932)), np.where(x < 658, 15, 6) - az), 0.35)
        for xs in (569.4, 600):
            f = cut(f, np.maximum(np.hypot(x - xs, y + 22.6) - 4.9, 16.6 - az), 0.3)
        # seat of the pivot pin
        f = cut(f, np.maximum(np.hypot(x - 539.6, y + 26.6) - 6.2, 8 - az), 0.3)
        m["coated"].append(skin(b, f, count))
    for w in (1, -1):
        for xs in (569.4, 600):
            m["screws"].append(stud((xs, -22.6, 18.4 * w), 4.5, w, 2.2, 1.4))


def lower(m):
    b = Block((239, -97, -25), (547, -19, 25), 0.5)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, LOWER)
    # thin over the trigger, thick around the magazine, with a slanted step between
    thin = line(y, [-96, -88, -57, -50, -21], [9.6, 11.6, 15.0, 17.2, 17.2])
    half = np.maximum(thin, 22.8 - np.clip(flat(b, WELL), 0, 14) * 0.9)
    for p in PADS:
        half = half - np.clip(-flat(b, p) * 0.9, 0, 1.1)
    # wide bevel along the bottom behind the grip
    bottom = line(x, [240, 262, 287, 298, 306, 313, 330], [-44.2, -43.6, -41, -41.4, -45.6, -57, -120])
    half = half - np.clip((bottom + 6.6 - y) * 0.75, 0, 5)
    f = both(d, (az - half) * 0.78, 0.45)
    f = join(f, both(np.hypot(x - 539.6, y + 26.6) - 5.8, az - 22.8, 0.5), 0.6)
    # inside of the guard, the magazine well, trigger slot, clearance for the handle
    f = cut(f, flat(b, GUARD) + 0.5 * np.clip(az - 8, 0, 3), 0.7)
    f = cut(f, both(slab(x, 431, 528.6), az - 14.6, 1), 0.5)
    f = cut(f, np.maximum(slab(x, 356, 392), np.maximum(az - 5, slab(y, -62, -30))), 0.3)
    f = cut(f, np.maximum(both(slab(x, 388, 407.4), slab(y, -29, 0), 2), 6 - b.z), 0.5)
    # a groove that follows the lower edge over the magazine
    f = cut(f, np.maximum(np.maximum(np.abs(d + 2.6) - 0.35, 446 - x), np.maximum(half - 0.5 - az, y + 46)), 0.1)
    f = cut(f, np.maximum(np.hypot(x - 420.6, y + 75.6) - 2.2, 12 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(x - 274.6, y + 37) - 2.0, 15 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(x - 335.4, y + 40) - 5.2, 16 - az), 0.2)
    m["coated"].append(skin(b, f, 78000))
    for w in (1, -1):
        m["screws"].append(stud((539.6, -26.6, 22.6 * w), 3.8, w, 0))
        m["screws"].append(stud((420.6, -75.6, 13.0 * w), 1.9, w, 0.9))
        m["screws"].append(stud((274.6, -37, 16.2 * w), 1.8, w, 0))
        # raised stops around the safety
        b = Block((316, -56, 13 if w > 0 else -20), (342, -30, 20 if w > 0 else -13), 0.28)
        h = b.z * w
        pads = np.minimum(rod(b.x, b.y, 0 * h, (321.4, -36.4, 0), (324.6, -36.4, 0), 1.8, flat=False), rod(b.x, b.y, 0 * h, (328.4, -52.6, 0), (331, -50.4, 0), 1.8, flat=False))
        m["coated"].append(skin(b, both(pads, slab(h, 14, 18.6), 0.6), 3000))
    # safety: a round face on the right, a lever that points back on the left
    b = Block((314, -47, -26), (342, -33, 19), 0.3)
    q = np.hypot(b.x - 335.4, b.y + 40)
    f = both(q - 4.8, np.maximum(b.z - 17.6, -19.4 - b.z), 0.5)
    lever = both(rod(b.x, b.y, 0 * b.z, (335.4, -40, 0), (319, -39.6, 0), 3.4, 1.9, flat=False), slab(b.z, -21.4, -18.6), 0.6)
    f = join(f, join(lever, both(both(slab(b.x, 317.4, 330), np.abs(b.y + 38.6) - 1.4, 0.8), slab(b.z, -25, -19), 0.6), 0.6), 0.5)
    m["hard"].append(skin(b, f, 9000))
    b = Block((363, -89, -5), (378, -50, 5), 0.24)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.4, 0.9), 9000))
    b = Block((408, -101, -12), (426, -74, 12), 0.32)
    m["hard"].append(skin(b, both(flat(b, CATCH), np.abs(b.z) - line(b.y, [-99, -90, -84], [10.4, 10.4, 7]), 0.8), 8000))


def bolt(m):
    # black bolt, seen through the opening and along the slot
    m["bolt"].append(tube(np.array([(244, 0, 0), (532, 0, 0)]), 11.4, 128))
    # handle: a square root, an arm that bends down and back, a big round knob
    b = Block((366, -52, 6), (409, 16, 62), 0.4)
    x, y, z = b.x, b.y, b.z
    f = both(both(slab(x, 378, 406.6), slab(y, 8.4, 13.8), 0.5), slab(z, 7, 20.4), 0.5)
    f = join(f, both(both(slab(x, 394.4, 406.6), slab(y, -5, 13.6), 0.8), slab(z, 8, 24.6), 0.8), 0.4)
    way = [((400.6, -2, 18), 5.4), ((400.6, -12, 24), 5.4), ((394, -23, 31), 5.0), ((386, -32, 39), 5.4)]
    arm = None
    for (p, ra), (q, rb) in zip(way[:-1], way[1:]):
        one = rod(x, y, z, p, q, ra, rb, flat=False)
        arm = one if arm is None else join(arm, one, 2)
    f = join(f, arm, 1)
    m["handle"].append(skin(b, f, 18000))
    b = Block((367, -50, 30), (396, -21, 60), 0.4)
    m["knobs"].append(skin(b, np.sqrt((b.x - 381.8) ** 2 + (b.y + 35.4) ** 2 + (b.z - 45) ** 2) - 12.5, 16000))


def barrel(m):
    # eight flutes that run out before the brake
    b = Block((946, -14, -14), (1190, 14, 14), 0.42)
    x = b.x
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    r = line(x, [946, 1188], [12.4, 11.2])
    f = both(q - r, slab(x, 947, 1189), 0.3)
    turn = np.pi / 4
    off = r * np.abs((a / turn + 0.5) % 1 - 0.5) * turn
    f = cut(f, both(np.hypot(off, q - r - 1.3) - 3.1, x - 1171 + 1.3 * np.clip(off, 0, 3), 1), 0.4)
    m["barrel"].append(skin(b, f, 36000))
    m["barrel"].append(tube(np.array([(528, 0, 0), (640, 0, 0), (700, 0, 0), (948, 0, 0)]), np.array([16.0, 16.0, 13.6, 12.3]), 128))
    # shoulder and bare threads under the brake
    b = Block((1187, -12, -12), (1214, 12, 12), 0.28)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    thread = np.abs((b.x / 1.4 + a / (2 * np.pi)) % 1 - 0.5) * 2
    f = both(q - np.where(b.x < 1192, 10.6, 8.8 - 0.7 * thread), slab(b.x, 1187.6, 1212), 0.5)
    m["steel"].append(skin(b, cut(f, q - 4.2, 0.4), 22000))
    b = Block((1204, -5, -5), (1211, 5, 5), 0.3)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 4.3, np.abs(b.x - 1207.6) - 1.6), 800))


def brake(m):
    # knurled lock ring, then a squared body with two big windows
    b = Block((1184, -19, -19), (1256, 19, 19), 0.42)
    x, y, z = b.x, b.y, b.z
    q, a = np.hypot(y, z), np.arctan2(y, z)
    f = both(q - line(x, [1186, 1188.4, 1191.6, 1192.4, 1205, 1209.6], [15.0, 17.0, 17.2, 16.6, 16.6, 13.0]), slab(x, 1186.2, 1210), 0.8)
    f = f + 0.35 * np.clip(1 - np.abs((a * 24 / (2 * np.pi)) % 1 - 0.5) * 5, 0, 1) * ramp(1192, 1193, x) * ramp(1205.6, 1204.6, x)
    body = both(np.maximum(q - 13.2, np.maximum(np.abs(y) - 11.8, np.abs(z) - 12.4)), slab(x, 1206, 1254.6), 1.2)
    # each window is cut from both sides, and the wall in front of it leans
    for x0, x1 in ((1211.6, 1227.4), (1231.8, 1247.4)):
        lean = 0.16 * (12.4 - np.abs(z))
        body = cut(body, both(both(slab(x + lean, x0, x1), np.abs(y) - 9.8, 2.6), 1.2 - np.abs(z), 0.2), 0.5)
    f = join(f, body, 0.6)
    f = cut(f, q - np.where(x > 1210, 5.0, 9.0), 0.4)
    m["steel"].append(skin(b, f, 40000))


def rails(m):
    # two short black rails on the flats and one under the front, each held by two screws
    for w in (1, -1):
        b = Block((872, -11.6, 22 if w > 0 else -33), (936, 11.6, 33 if w > 0 else -22), 0.36)
        x, y, h = b.x, b.y, b.z * w
        f = both(both(slab(x, 874, 934), np.abs(y) - line(h, [23.4, 26, 28.4, 30, 31.6], [8.2, 8.2, 10.4, 10.4, 9.0]), 0.4), slab(h, 23.4, 31.6), 0.4)
        f = both(f, both(rod(x, y, 0 * h, (884.6, 0, 0), (923.4, 0, 0), 10.6, flat=False), slab(h, 20, 40)), 0.4)
        f = cut(f, np.maximum(2.6 - wave(x - 904, RAIL), 28.6 - h), 0.2)
        for xs in (884.4, 923.8):
            f = cut(f, np.maximum(np.hypot(x - xs, y) - 5.0, 27.4 - h), 0.2)
        m["hard"].append(skin(b, f, 14000))
        for xs in (884.4, 923.8):
            m["screws"].append(stud((xs, 0, 28.2 * w), 4.2, w, 1.8, 1.8))
    b = Block((869, -34, -12), (931, -22, 12), 0.36)
    v = -b.y
    f = both(both(slab(b.x, 871 + np.maximum(v - 30, 0), 929 - np.maximum(v - 30, 0)), np.abs(b.z) - line(v, [23.2, 26.4, 28.6, 30.4, 32.4], [8.2, 8.2, 10.5, 10.5, 8.9]), 0.3), slab(v, 23.2, 32.4), 0.4)
    f = cut(f, np.maximum(2.6 - wave(b.x - 895, RAIL), 29.4 - v), 0.2)
    m["hard"].append(skin(b, f, 14000))


def grip(m):
    # rubbery polymer ar grip with a pebbled side and ribs down the back
    b = Block((263, -160, -18), (348, -39, 18), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, GRIP)
    half = smooth((-158, 15.6), (-146, 15.0), (-120, 14.6), (-95, 14.0), (-75, 13.6), (-57, 13.8), (-40, 11.0))(y)
    soft = smooth((-158, 8), (-120, 12), (-90, 12), (-70, 9), (-56, 5))(y)
    t = np.clip(-d / soft, 0, 1)
    f = both(d, (az - half + half * 0.4 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.78, 1.0)
    palm = flat(b, PALM)
    f = f + 0.45 * ramp(0.4, -0.4, palm) - 0.28 * pebble(f.shape, b.step) * ramp(-0.4, -1.2, palm)
    along = (x - 300) * 0.53 + (y + 78) * 0.85
    back = ramp(-5.2, -3.6, d) * (y < -77) * (y > -136) * (x < 318 + 0.4 * (y + 90))
    f = f + 0.7 * np.clip(1 - wave(along, 2.6) / 0.6, 0, 1) * back
    # lid in the bottom
    f = cut(f, np.maximum(np.abs(np.abs(x - 291.6 - 0.45 * (y + 149)) - 8.4) - 0.3, np.maximum(-d - 2.6, y + 140)), 0.1)
    m["grip"].append(skin(b, f, 64000))


def magazine(m):
    b = Block((428, -112, -17), (537, -29, 17), 0.46)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, MAG)
    v = y + 88.6 - (x - 531) * 0.155
    half = np.where(v > -3.4, 13.4, 13.4 + np.clip(-3.4 - v, 0, 1.6))
    for p in MAG_PADS:
        half = half - np.clip(-flat(b, p) * 0.9, 0, 0.7)
    f = both(d, (az - half) * 0.85, 0.8)
    # teeth down the front corner
    f = cut(f, np.maximum(529.0 + 0.9 * wave(y + 50, 6.2) - x, slab(y, -86, -47)), 0.4)
    # feed end
    f = cut(f, np.maximum(slab(x, 434, 525), np.maximum(az - 11.6, -42 - y)), 0.4)
    m["magazine"].append(skin(b, f, 38000))


# ---- the folding stock ----
def frame(m):
    b = Block((55, -114, -14), (225, 11, 14), 0.5)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, STOCK)
    half = np.full(np.broadcast_shapes(x.shape, y.shape, az.shape), 12.4, np.float32)
    for s, deep in zip(SHALLOW, (1.8, 2.2, 2.2, 2.2)):
        half = half - np.clip(-flat(b, s) * 1.2, 0, deep)
    f = both(d, (az - half) * 0.8, 0.6)
    for h in HOLES:
        f = cut(f, flat(b, h), 0.7)
    f = cut(f, np.hypot(x - 81, y + 55.8) - 6.4, 0.3)
    f = cut(f, np.hypot(x - 202.4, y + 33) - 6.4, 0.3)
    # open channel down the back for the butt to slide in, a slot for the cheek post
    f = cut(f, np.maximum(np.maximum(x - 62, az - 6.4), slab(y, -106, 6)), 0.4)
    f = cut(f, np.maximum(both(slab(x, 146.4, 157.4), slab(y, -46, 12), 1), 9.6 - az), 0.4)
    # notches along the bottom
    f = cut(f, np.maximum(np.maximum(2.7 - wave(x - 87.4, RAIL), y + 77.4), slab(x, 82, 141)), 0.2)
    # bevel down the front of the toe
    f = both(f, np.where(y < -79, (az - 12.4) * 0.8 + (x - 68 - (80 + y) * 0.16) * 0.6, -9), 0.4)
    m["coated"].append(skin(b, f, 64000))
    # black bushings in the two sling holes
    for x0, y0 in ((81, -55.8), (202.4, -33)):
        ring = Block((x0 - 8, y0 - 8, -13), (x0 + 8, y0 + 8, 13), 0.4)
        q = np.hypot(ring.x - x0, ring.y - y0)
        m["hard"].append(skin(ring, cut(both(q - 6.5, np.abs(ring.z) - 12.2, 0.5), q - 4.9, 0.4), 5000))
    # the two rods the butt slides on, with grooves
    for y0, far in ((-5, 126), (-69, 66)):
        x = np.linspace(40, far, int((far - 40) / 0.5))
        r = 4.4 - 0.7 * np.clip(3 - 4 * wave(x - 46, 6.0), 0, 1) * (x < 62)
        r[0] = r[-1] = 0.05
        m["steel"].append(tube(np.column_stack([x + np.arange(len(x)) * 1e-4, 0 * x + y0, 0 * x]), r, 48))


def hinge(m):
    # hinge at the front of the stock: upright knuckles, and the black release button
    b = Block((214, -46, -16), (242, 11, 19), 0.42)
    x, y, z = b.x, b.y, b.z
    q = np.hypot(x - 231, z - 11)
    f = both(q - 6.6, slab(y, -43.4, 8.8), 0.6)
    f = join(f, both(both(slab(x, 221, 239.6), slab(y, -43.6, 9), 0.4), slab(z, -12.4, 11), 0.6), 0.8)
    for y0 in (1.4, -12.4, -19.4, -33):
        f = cut(f, np.maximum(np.abs(y - y0) - 0.3, 1.4 - q + 4.4), 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(x - 222.6) - 0.3, 11.8 - z), slab(y, -60, 20)), 0.1)
    f = cut(f, np.maximum(q - 2.4, 6 - y), 0.2)
    m["coated"].append(skin(b, f, 24000))
    b = Block((204, -25, 9), (223, -6, 17), 0.3)
    f = both(both(rod(b.x, b.y, 0 * b.z, (214, -15.6, 0), (219, -15.6, 0), 7.6, flat=False), b.x - 221.6, 1), slab(b.z, 10, 14.8), 0.8)
    m["hard"].append(skin(b, f, 5000))
    # pointed latch on the left with a ridge around it
    b = Block((203, -26, -19), (230, -4, -10), 0.3)
    u, v = b.x - 220, np.abs(b.y + 15.2)
    arrow = np.maximum(np.maximum(v - 8.4, -(u + 14.6) * 0.72 + v * 0.7), u - 6)
    f = both(arrow, slab(b.z, -15.4, -11), 0.5)
    f = np.minimum(f, both(arrow + 3, slab(b.z, -17.4, -11), 0.6))
    f = cut(f, np.maximum(np.abs(arrow + 2.4) - 0.4, b.z + 14.4), 0.1)
    m["hard"].append(skin(b, f, 9000))


def cheek(m):
    b = Block((75, -37, -25), (230, 33, 25), 0.46)
    y, z = b.y[0], b.z[0]
    far = np.full(np.broadcast_shapes(y.shape, z.shape), 1e9)
    for p, q in zip(BEND[:-1], BEND[1:] - BEND[:-1]):
        k = np.clip(((z - p[0]) * q[0] + (y - p[1]) * q[1]) / (q @ q), 0, 1)
        far = np.minimum(far, np.hypot(z - p[0] - k * q[0], y - p[1] - k * q[1]))
    # one molded shell that wraps over the stock and tapers to a point on both sides
    f = both((far[None] - 1.5).astype(np.float32), flat(b, CHEEK), 1.0)
    m["pad"].append(skin(b, f, 44000))
    m["screws"].append(stud((148.4, -23.4, 15.4), 2.8, 1, 0, 1.0))
    # post inside, and the notched wheel that locks it on the left
    b = Block((145, -46, -13), (159, 28, 13), 0.42)
    f = both(both(slab(b.x, 146.8, 157), slab(b.y, -45, 26), 0.5), np.abs(b.z) - 9.2, 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs(wave(b.y, 2.4)) - 0.5, 8.6 - np.abs(b.z)), b.y + 36), 0.1)
    m["hard"].append(skin(b, f, 9000))
    b = Block((133, -39, -31), (164, -8, -15), 0.36)
    u, v, h = b.x - 148.4, b.y + 23.4, -b.z
    q, a = np.hypot(u, v), np.arctan2(v, u)
    f = both(q - 13.6 + 1.3 * np.clip(np.cos(8 * a) * 2 - 1, 0, 1), slab(h, 17, 28.4), 1.2)
    f = cut(f, np.maximum(q - 9, 25.6 - h), 1)
    f = np.minimum(f, cut(both(q - 4.4, slab(h, 16, 28.8), 0.6), np.maximum(q - 1.8, 27 - h), 0.2))
    m["knobs"].append(skin(b, f, 18000))


def butt(m):
    b = Block((-1, -103, -24), (44, 26, 24), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, BUTT)
    wide = 21 - 9 * (1 - np.sqrt(1 - np.clip((np.abs(y + 38.8) - 49) / 14, 0, 1) ** 2))
    f = both(both(d, az - wide + 3 * ramp(9, 0, x) ** 2, 3.4), x - 23.2, 0.4)
    m["rubber"].append(skin(b, f, 36000))
    # housing with two sunk panels and a square button on each side
    half = wide - 0.3
    for y0, y1 in ((-34.6, 12.6), (-92.6, -53.4)):
        half = half - np.clip(-both(slab(x, 26, 38), slab(y, y0, y1), 3) * 1.4, 0, 1.6)
    f = both(both(d, (az - half) * 0.85, 0.8), 23.0 - x, 0.3)
    f = cut(f, np.maximum(both(slab(x, 25.4, 39), slab(y, -49.8, -38.6), 1.4), 17.6 - az), 0.3)
    f = np.minimum(f, both(both(slab(x, 26, 38.4), slab(y, -49.2, -39.2), 1.6), az - 19.8, 0.8))
    m["poly"].append(skin(b, f, 36000))
    # dark plate in front of it, with an eye around each rod
    b = Block((41, -101, -13), (53, 25, 13), 0.4)
    f = both(both(slab(b.x, 42, 51.4), slab(b.y, -98.6, 22.8), 0.6), np.abs(b.z) - 11.4, 0.8)
    for y0 in (-5, -69):
        f = cut(f, np.maximum(both(np.abs(b.x - 47.4) - 2.8, np.abs(b.y - y0) - 8.6, 2.4), 8 - np.abs(b.z)), 0.4)
    m["hard"].append(skin(b, f, 12000))


FILES = {"body": (upper, lower, bolt, barrel), "stock": (frame, hinge, cheek, butt), "grip": (grip,), "mag": (magazine,), "brake": (brake,), "rails": (rails,)}

# mrad.py folder [file or part names]
if __name__ == "__main__":
    build("mrad", FILES, 1, sys.argv[1], sys.argv[2:])
