# a sako trg 22 a1 in black: folding skeleton stock, long m-lok front, short barrel.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np
from scipy import ndimage

from plain import glue, skin, tube, write
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp, rod
from stock import smooth

# the photo was traced a hair small, this brings it to the maker's 1020 mm
SIZE = 1.0167
RAIL, MLOK = 10.007 / SIZE, 40 / SIZE

# ---- outlines traced off the side photo ----
RECEIVER = draw([(357, 32), (529, 32), (529, 23), (512, 23), (512, -34), (366, -34), (366, 5), (363, 11), (354.5, 11), (355, 16)], [0.6, 0.2, 0.2, 0.2, 0.2, 0.2, 1, 1, 0.4, 0.4])
PORT = draw([(401, 12.5), (472.6, 12.5), (472.6, 0), (401, 0)], 6.1)
WINDOWS = [draw([(a, 27.4), (b, 27.4), (b, 17.8), (a, 18.6)], [2, 2, 3, 3]) for a, b in ((371.6, 418), (420.6, 463), (465.6, 504))]
CHASSIS = draw([(288.6, -14.4), (302, -13.2), (320, -8.4), (331, -6.4), (366, -6.4), (366, -9.4), (481, -9.4), (489, -7), (498, 1), (505, 10), (510.6, 22.6), (524, 22.6), (524, -28), (491, -28), (490, -40), (486.4, -56), (490, -57.6), (499, -53.6), (493, -61.6), (487, -69), (483, -70.6),
                 (398, -76.4), (391.6, -76), (389.6, -72), (387.4, -62), (382.6, -55.6), (342, -55.6), (342, -42.4), (322, -39.8), (305, -36), (288.6, -33)],
                [0.4, 6, 8, 3, 0.4, 0.4, 14, 16, 30, 0.3, 0.3, 0.3, 0.3, 4, 3, 1, 1, 6, 3, 4, 3, 3, 2, 8, 6, 0.4, 3, 8, 8, 0.3, 0.3], 10)
PANEL = draw([(300, -21), (330, -10.6), (340, -9.6), (450, -9.6), (454, -13.8), (454, -17.4), (450.4, -24.4), (305, -24.4)], [2, 3, 1, 0.6, 1, 1, 2, 1])
PADS = [draw(p, 3) for p in (
    [(386, -34), (425, -34), (425, -49), (396, -50.4), (386.6, -43)], [(427.4, -34), (454.6, -34), (454.6, -48.4), (427.4, -49.4)], [(456.4, -34), (481, -34), (481, -47.8), (456.4, -48.6)],
    [(398, -52.4), (425, -52), (425, -66.6), (401.4, -68.6)], [(427.4, -51.8), (454.6, -51.4), (454.6, -64.8), (427.4, -66.6)], [(456.4, -51.2), (479, -50.6), (478, -63.2), (456.4, -65)],
    [(326, -35.4), (382.4, -35.4), (382.4, -43.4), (326, -43.4)])]
ARCH = draw([(330, -45), (378, -45), (389, -49), (396, -59), (398.6, -70), (398.6, -90), (330, -90)], [1, 10, 14, 14, 6, 1, 1])
SIDE_SCREWS = ((311, -30), (408, -29.6), (466.4, -29.6))
GRIP = draw([(270, -34), (289, -33), (305, -36), (322, -39.8), (342, -42.4), (342, -56), (333, -57.4), (326, -64), (323.6, -74), (311, -73.4), (303, -80), (300.8, -96), (299, -120), (297.6, -137), (293, -141), (264, -141), (247.4, -135.6), (246.4, -118), (248, -101), (253.6, -86), (263, -69), (267.6, -54), (266.4, -46), (266, -39)],
            [0.4, 1, 20, 10, 0.4, 1, 5, 8, 2, 10, 10, 40, 60, 5, 5, 8, 2, 30, 30, 40, 30, 14, 8, 1])
SKIN = draw([(252, -131), (249.6, -112), (253, -96), (262, -76), (268, -66.4), (284, -61.4), (292, -63), (295.4, -68), (295, -104), (290, -138), (272, -138), (270, -131.4)], [4, 30, 30, 20, 6, 4, 6, 4, 30, 4, 2, 2])
SEAM = curve([(281.4, -35.6), (286, -46), (287, -62), (285.4, -90), (283, -112), (279, -123), (270, -132)], 60, False)
GUARD = draw(np.vstack([curve([(398, -77.4), (392.6, -78.2), (387, -82), (380, -87.6), (371, -90.6), (355, -90), (341, -88.6), (333, -84.6), (326.4, -78), (322.6, -71)], 90, False), [(324, -64), (331, -57), (342, -55), (386, -55), (390, -64), (392, -77)]]), 0.1, 2)
HOLE = draw(np.vstack([curve([(388, -64), (387.2, -71), (384, -78), (378, -83.8), (369, -86.2), (355, -85.6), (342, -84.4), (335.4, -80.8), (330.4, -74.6), (328.8, -67.6), (331, -60.6), (336, -56.4), (342, -55)], 110, False), [(378, -55), (383, -56.4), (386.6, -59.6)]]), 0.1, 2)
TRIGGER = draw([(343.4, -54), (351, -54), (350, -61), (347.4, -67), (347.2, -75), (350.4, -83.4), (348, -84), (346.6, -82.4), (343, -82.2), (342, -70)], [0.4, 0.4, 3, 8, 12, 0.6, 0.6, 1, 0.5, 14])
PADDLE = draw([(376, -54), (382, -55), (386.6, -64), (385.6, -72), (383, -72), (380.4, -62)], [1, 2, 6, 0.8, 0.8, 5])
STEM = draw([(355.6, -1.6), (362, -1.4), (366.4, -5), (365.4, -11), (357.4, -38), (354, -45), (343.6, -44), (345.4, -35), (351.4, -10), (352, -4.6)], [1.4, 1, 1, 2, 3, 3, 3, 3, 3, 2])
REST = draw([(491.4, -28), (593.6, -28), (594.6, -36), (590, -39), (562, -42), (520, -46.8), (504, -49.6), (497.4, -55.4), (490, -58), (486.6, -56), (490.4, -40)], [1, 0.8, 2, 3, 40, 30, 8, 8, 2, 2, 10])
FRONT = draw([(511.4, 22.6), (899, 22.6), (899, 19), (894, 16.6), (891.4, 10), (891.2, 8.6), (882.6, -11), (879.8, -17), (880.4, -21), (883.4, -23.6), (882.2, -26.4), (511.4, -26.4)], [0.3, 0.8, 0.6, 5, 4, 1, 3, 3, 3, 0.4, 0.4, 0.3])
MOUNT = draw([(500, -13), (562, -13), (572, -14), (586, -18.6), (592.6, -24), (594, -28.2), (500, -28.2)], [1, 10, 10, 10, 6, 0.6, 1])
MAG = draw([(400.6, -34), (478, -34), (476.6, -78.4), (479.8, -78.8), (480, -81.4), (476, -82.4), (400.8, -89)], [1, 1, 0.4, 0.4, 0.4, 0.4, 0.4])
BUTT = draw(np.vstack([curve([(10, 4), (5.4, 1.8), (2.2, -4), (0.6, -14), (0.3, -28), (0.9, -52), (2.8, -86), (5.2, -108), (7, -118), (10.6, -122.4), (16, -123)], 120, False), [(31, -123.6), (45, -123.4), (47.4, -122), (49.2, -118), (50.6, -104), (52, -60), (50.4, -14), (48.8, -1), (47.6, 2.6), (45, 4.2)]]), 0.1, 2)
CHEEK = draw(curve([(83, 15.7), (120, 15.8), (153, 15.7), (187, 13.2), (193, 8), (196.6, -4), (191, -14.4), (185, -18), (165, -20), (142, -21.8), (110, -21.4), (76, -21), (69, -18), (65.8, -12), (67.4, -2), (71, 6), (76.6, 12.4)], 160), 0.1, 2)
LOBE = draw([(76, 15.7), (153, 15.7), (189, 13), (198, 4), (201.6, -5), (192.4, -14.4), (186, -18), (142, -21.8), (71, -21.6), (65, -14), (68, 2)], [12, 40, 6, 12, 3, 3, 4, 40, 8, 12, 16])
PLATE = draw([(99, -30.6), (176, -30.6), (175.4, -36), (168.4, -41), (165.6, -50), (165.4, -82), (163, -89.6), (100, -89.6), (100.4, -87), (105, -82), (106.4, -76), (106.4, -46), (104.6, -40), (99.6, -35.6)], [0.6, 0.6, 1, 8, 10, 14, 3, 1, 1, 6, 6, 6, 6, 1])
EDGE = draw([(152.6, -26), (190, -26), (190, -95), (160, -95), (157, -76), (153, -58), (153, -44), (160, -36), (168, -33.6)], [1, 1, 1, 4, 30, 20, 8, 8, 4])
WEB = draw([(52, -26), (182, -26), (166.6, -44), (166.6, -78), (168, -96), (52, -96)], [1, 1, 12, 10, 4, 1])
GAPS = [draw(p, r) for p, r in (([(46, -34), (54, -34), (60.4, -40), (60.8, -78), (57, -85), (46, -85)], [1, 6, 7, 7, 6, 1]),
        ([(83, -34), (120, -34), (120, -54), (101, -54), (90, -51), (83, -49.6), (78.4, -45), (78.6, -38)], [5, 1, 1, 8, 8, 5, 5, 5]),
        ([(84, -68.6), (95, -67), (103, -64), (120, -64), (120, -85.4), (86, -85.4), (79, -80), (79, -73)], [5, 4, 8, 1, 1, 6, 6, 5]),
        ([(98, -50), (120, -50), (120, -70), (98, -70)], 1))]
ARM = draw([(160, -88), (170, -100), (221, -130.6), (228, -132), (262, -132.6), (262, -140.6), (222, -140.6), (212, -137), (173, -111), (160, -111)], [1, 6, 8, 6, 0.3, 0.3, 8, 10, 8, 1])
BELLOWS = draw([(166, -80), (168.6, -81), (173, -91), (183.6, -105.4), (181, -106.6), (166.4, -98), (164.4, -90)], [1, 1, 8, 1, 1, 6, 4])
UNDER = draw([(57, -101), (168, -101), (168, -108), (165, -111.6), (118, -112.4), (102, -111), (58.6, -110)], [2, 0.6, 1, 2, 8, 4, 1])
HOOK = draw(curve([(59.6, -109), (62, -119), (66, -131), (71.6, -141), (80, -146.4), (92, -147.6), (105, -146.6), (110.6, -143.4), (110, -140), (106, -135), (104.4, -128), (106.4, -120), (112, -114.4), (121, -111.6), (112, -106), (80, -104), (62, -104)], 160), 0.1, 2)
SCOOP = draw([(83, -113), (125, -109), (110, -150), (98, -147), (78, -131), (74.4, -122)], [4, 2, 2, 4, 14, 8])
PLATE_SCREWS = ((121.6, -37.4), (155.2, -37.4), (122.4, -84), (153.6, -84))

# how far each spot is from the nearest of a run of evenly spaced marks
wave = lambda v, pitch: np.abs((v / pitch + 0.5) % 1 - 0.5) * pitch
# pebbled skin, small bumps about a quarter millimetre high
def pebble(shape, step, seed=7):
    bump = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), 0.27 / step)
    return np.clip(bump / bump.std() * 0.7 + 0.45, 0, 1)


# a plain rod lying along the gun
def bar(a, c, y, z, r):
    x = np.array([a, a + 0.001, a + 0.4, c - 0.4, c - 0.001, c])
    return tube(np.column_stack([x, 0 * x + y, 0 * x + z]), [0.01, r - 0.4, r, r, r - 0.4, 0.01], 40)


# rail teeth along the top, shared by the receiver and the front half
def rail(b, x0, x1):
    az = np.abs(b.z)
    f = both(both(b.y - 33.7, az - line(b.y, [27.6, 28.8, 30.4, 32.2, 33.7], [7.9, 7.9, 10.4, 10.4, 8.8]), 0.25), np.maximum(np.maximum(x0 - b.x, b.x - x1), 24 - b.y), 0.4)
    gap = 2.58 - wave(b.x - 526.4, RAIL)
    return cut(f, np.maximum(np.maximum(gap, b.x - 878), 30.7 - b.y), 0.2)


def receiver(m):
    b = Block((353, -34, -19), (531, 36, 19), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # flat rail block on top, a shallow step, then slanted shoulders down to flat sides
    half = line(y, [-34, 1.4, 14, 14.3, 15.8, 16.1, 28.6, 31.6], [18.2, 18.2, 12.2, 11.6, 11.6, 13.4, 13.0, 10.2])
    for w in WINDOWS:
        half = half - np.clip(-flat(b, w) * 0.9, 0, 1.5)
    f = both(flat(b, RECEIVER), (az - half) * 0.85, 0.3)
    f = np.minimum(f, rail(b, 358.6, 529))
    # round tunnel for the bolt, the opening on the right, a hole under it for the magazine
    f = cut(f, np.maximum(np.hypot(y, b.z) - 10.6, x - 485), 0.3)
    f = cut(f, np.maximum(flat(b, PORT), -b.z), 0.5)
    f = cut(f, both(np.maximum(np.maximum(402 - x, x - 477), y), az - 12, 1), 0.3)
    # long slot with a small slide in it, and a pin hole up front
    slot = rod(x, y, 0 * b.z, (371.4, -3.5, 0), (387.4, -3.5, 0), 3.1, flat=False)
    f = cut(f, np.maximum(slot, 17.0 - b.z), 0.2)
    f = cut(f, np.maximum(np.hypot(x - 496.6, y + 1) - 1.3, 14 - az), 0.2)
    m["receiver"].append(skin(b, f, 58000))
    b = Block((367, -8, 15), (380, 1, 21), 0.24)
    f = both(both(rod(b.x, b.y, 0 * b.z, (371.4, -3.5, 0), (376, -3.5, 0), 2.7, flat=False), b.x - 377, 0.3), b.z - 18.9, 0.3)
    f = cut(f, np.maximum(np.maximum(wave(b.x - 372.4, 1.6) - 0.35, b.x - 376), 18.2 - b.z), 0.1)
    m["knobs"].append(skin(b, f, 4000))


def chassis(m):
    b = Block((287, -78, -25), (513, 24, 25), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    outline, panel_ = flat(b, CHASSIS), flat(b, PANEL)
    # wide below, stepping in twice on the way up
    half = line(y, [-90, -31.9, -31.2, -24.9, -24.2, 30], [23.4, 23.4, 22.4, 22.4, 21.4, 21.4])
    # the raised side panel ends in a slanted step. in front of it the top edge is beveled wide, all the way up the arm
    ahead = np.where(x > 480, 20.8 - np.clip(5.0 + outline, 0, 5), line(y, [-24.4, -17.4, -16.4, -13.8, -9.6], [20.8, 20.8, 20.0, 20.0, 16.6]))
    half = np.where((x > 450) & (y > -24.4), np.maximum(ahead, 21.4 - np.clip(panel_ + 0.2, 0, 9)), half)
    # the back of the panel slopes away toward the hinge
    half = np.where((x < 345) & (y > -24.4), 21.4 - np.clip(panel_, 0, 6) * 0.55, half)
    half = half - np.clip((300 - x) * 0.3, 0, 4)
    for p in PADS:
        half = half - np.clip(-flat(b, p) * 0.9, 0, 2.0)
    # it narrows around the trigger and rolls under along the bottom edge
    half = half - np.clip(-flat(b, ARCH) * 0.8, 0, 6.4)
    under = -70.2 + (x - 398) * 0.066
    half = np.where(x > 398, half - np.clip((under - y) * 0.8, 0, 6), half)
    f = both(np.maximum(outline, x - 511), (az - half) * 0.8, 0.45)
    # boss with the screw at the front of the guard
    ring = np.hypot(x - 395, y + 71)
    f = cut(join(f, both(ring - 5.0, az - 19.6, 0.8), 0.8), np.maximum(ring - 2.7, 15.4 - az), 0.2)
    # the bed the receiver sits in, the magazine well, room for the trigger and the bolt handle
    f = cut(f, np.maximum(az - 18.3, np.where(x > 366, -34, -12.0) - y), 0.3)
    f = cut(f, both(np.maximum(399.6 - x, x - 481), az - 13.8, 1), 0.4)
    f = cut(f, np.maximum(np.maximum(344 - x, x - 384), az - 8), 0.4)
    f = cut(f, both(np.maximum(355.4 - x, x - 367), np.maximum(-18.4 - y, 12 - b.z), 1), 0.4)
    # seats for the side screws, a window with a rod in it, a seam
    for x0, y0 in SIDE_SCREWS:
        f = cut(f, np.maximum(np.hypot(x - x0, y - y0) - 3.7, 19 - az), 0.25)
    f = cut(f, np.maximum(both(np.maximum(486 - x, x - 520), np.abs(y + 20) - 4.6, 0.6), 13.4 - az), 0.3)
    f = cut(f, np.maximum(np.abs(x - 482.9) - 0.2, np.maximum(22.9 - az, y + 27)), 0.1)
    f = cut(f, np.maximum(np.hypot(x - 346, y + 21) - 3.6, 20.4 - az), 0.2)
    m["coated"].append(skin(b, f, 112000))
    for w in (1, -1):
        for x0, y0 in SIDE_SCREWS:
            m["screws"].append(stud((x0, y0, 20.0 * w), 3.4, w, 1.5))
        m["screws"].append(stud((346, -21, 19.8 * w), 3.2, w, 1.5))
        m["screws"].append(stud((395, -71, 15.8 * w), 2.4, w, 1.2))
        # the rod and its collar in the window
        m["steel"].append(bar(489, 512, -20, 15.6 * w, 3.8))
        m["knobs"].append(bar(485.8, 491, -20, 16.6 * w, 4.4))


def bolt(m):
    # bright bolt, seen through the opening and behind the receiver
    m["stainless"].append(tube(np.array([(352, 0, 0), (478, 0, 0)]), 9.7, 128))
    b = Block((329, -13, -13), (356, 13, 13), 0.3)
    r = np.hypot(b.y, b.z)
    f = both(r - line(b.x, [330.6, 332.6, 354.6], [5.4, 6.7, 11.3]), np.maximum(330.6 - b.x, b.x - 354.8), 0.4)
    f = both(f, -6.6 - 0.12 * (b.x - 331) - b.y, 0.4)
    f = cut(f, np.maximum(r - 2.6, b.x - 333), 0.2)
    m["shroud"].append(skin(b, f, 14000))
    # flat sided handle, bent out, with a screw in its root
    b = Block((341, -47, 6), (369, 1, 46), 0.32)
    out = line(b.y, [-46, -28, -12, 0], [36, 28, 19.6, 17.6])
    f = both(flat(b, STEM), np.abs(b.z - out + 3.4) * 0.88 - 3.4, 1.0)
    f = both(f, (b.x - line(b.y, [-34, -4], [354.6, 361.6])) * 0.5 + (b.z - out) * 0.8, 0.4)
    f = join(f, both(both(np.abs(b.x - 360) - 5.4, np.abs(b.y + 4) - 3.4, 1), np.maximum(8 - b.z, b.z - 17), 0.6), 1)
    f = cut(f, np.maximum(np.hypot(b.x - 357.2, b.y + 9.6) - 3.6, 16.0 - b.z), 0.3)
    m["handle"].append(skin(b, f, 14000))
    m["screws"].append(stud((357.2, -9.6, 16.4), 3.2, 1, 1.5))
    # the round knob with a screw in its end
    b = Block((324, -66, 20), (358, -30, 62), 0.36)
    a, d = np.array([346.6, -39, 31.0]), np.array([-7.6, -11.4, 14.0])
    d = d / np.linalg.norm(d)
    s = (b.x - a[0]) * d[0] + (b.y - a[1]) * d[1] + (b.z - a[2]) * d[2]
    off = np.sqrt(np.maximum((b.x - a[0]) ** 2 + (b.y - a[1]) ** 2 + (b.z - a[2]) ** 2 - s ** 2, 0))
    shape = curve([(-3, 5.4), (0, 6.2), (4, 8.6), (8, 11.0), (12, 12.4), (16, 12.4), (20, 10.6), (23.4, 7.6), (25.6, 5.0)], 80, False)
    f = both((off - line(s, shape[:, 0], shape[:, 1])) * 0.8, np.maximum(-2.4 - s, s - 25.4), 1.2)
    f = cut(f, np.maximum(off - 4.9, 24.6 - s), 0.2)
    m["knobs"].append(skin(b, f, 20000))
    f = both(off - 4.7, np.maximum(s - 25.2, 20 - s), 0.4)
    f = cut(f, np.maximum(off - 1.9, 22.8 - s), 0.2)
    m["screws"].append(skin(b, f, 3000))


def trigger(m):
    b = Block((321, -92, -14), (400, -53, 14), 0.42)
    half = line(b.x, [322, 334, 372, 388, 399], [13.0, 9.6, 9.6, 12.6, 12.6])
    f = both(cut(flat(b, GUARD), flat(b, HOLE), 0.8), np.abs(b.z) - half, 1.0)
    f = cut(f, np.maximum(np.hypot(np.maximum(np.abs(b.x - 356) - 5, 0), b.z) - 2.6, b.y + 60), 0.4)
    m["guard"].append(skin(b, f, 24000))
    b = Block((340, -86, -6), (353, -52, 6), 0.26)
    f = both(flat(b, TRIGGER), np.abs(b.z) - 4.4, 0.7)
    f = cut(f, np.maximum(np.abs(b.x - 345.3) - 0.2, np.maximum(4.1 - np.abs(b.z), b.y + 64)), 0.1)
    m["trigger"].append(skin(b, f, 8000))
    # wide safety paddle at the front of the guard, pebbled on its two wings
    b = Block((374, -74, -11), (389, -52, 11), 0.26)
    f = both(flat(b, PADDLE), np.abs(b.z) - line(b.y, [-73, -68, -60, -54], [6, 9.4, 9.4, 5]), 0.7)
    f = cut(f, np.maximum(np.abs(b.z) - 2.6, b.x - 383), 0.8)
    f = f + 0.35 * np.clip(1.4 * np.minimum(wave(b.y, 1.5), wave(b.z, 1.5)), 0, 0.6) * (np.abs(b.z) > 4) * (b.x < 384)
    m["hard"].append(skin(b, f, 14000))
    # plate over the trigger with its small set screws
    b = Block((344, -60, -9), (386, -50, 9), 0.36)
    f = both(both(np.maximum(344.6 - b.x, b.x - 384), np.maximum(b.y + 51, -54.6 - b.y), 0.4), np.abs(b.z) - 7.9, 0.4)
    for x0, r, low in ((365.4, 2.2, -58.6), (370.6, 2.4, -58.2)):
        f = np.minimum(f, both(np.hypot(b.x - x0, b.z) - r, np.maximum(low - b.y, b.y + 54), 0.4))
    m["knobs"].append(skin(b, f, 7000))
    # magazine catch
    b = Block((391, -91, -12), (401, -68, 12), 0.32)
    f = both(both(np.maximum(393 - b.x + np.maximum(-86 - b.y, 0) * 0.6, b.x - 398.6), np.maximum(b.y + 70, -88.8 - b.y), 0.4), np.abs(b.z) - 9.4, 0.8)
    f = cut(f, np.maximum(np.maximum(394.6 - b.x, b.x - 397.4), np.maximum(-86 - b.y, 7.6 - np.abs(b.z))), 0.2)
    m["hard"].append(skin(b, f, 6000))


def grip(m):
    b = Block((243, -143, -24), (344, -32, 24), 0.45)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, GRIP)
    # oval below, squaring up into the block that meets the chassis
    half = smooth((-142, 15.6), (-132, 16.2), (-112, 17.2), (-90, 17.0), (-68, 15.4), (-52, 15.0), (-42, 17.4), (-33, 18.6))(y)
    ahead = smooth((-76, 15.4), (-56, 16.6), (-50, 17.6), (-43, 21.6), (-36, 22.4))(y)
    half = half + (ahead - half) * ramp(286, 318, x) * ramp(-78, -66, y)
    soft = np.maximum(line(y, [-142, -120, -70, -50, -38], [11, 13, 13, 11, 5]) - 7 * ramp(300, 330, x), 2)
    t = np.clip(-d / soft, 0, 1)
    f = both(d, (az - half + half * 0.42 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.78, 1.2)
    f = both(f, -140.8 - y, 1.4)
    # finger grooves cut across the front and back edges
    ribs = np.where(x < 275, wave(y + 72 + 0.14 * (x - 250), 5.0), wave(y + 85.2 - 0.18 * (x - 298), 5.0))
    on = np.where(x < 275, (y < -66) & (y > -132), (y < -80) & (y > -137))
    f = f + 0.75 * np.clip(1 - ribs / 0.7, 0, 1) * ramp(-5.4, -3.6, d) * on
    # pebbled side panel inside a fine line, and the seam between the two shells
    s = flat(b, SKIN)
    f = f + 0.5 * np.clip(1 - np.abs(s) / 0.55, 0, 1) + 0.22 * (1 - pebble(f.shape, b.step)) * ramp(-0.6, -1.4, s)
    seam, u, v = 1e9, x[:, :, 0], y[:, :, 0]
    for p, q in zip(SEAM[:-1], SEAM[1:] - SEAM[:-1]):
        k = np.clip(((u - p[0]) * q[0] + (v - p[1]) * q[1]) / (q @ q), 0, 1)
        seam = np.minimum(seam, np.hypot(u - p[0] - k * q[0], v - p[1] - k * q[1]))
    f = f + 0.55 * np.clip(1 - seam[:, :, None] / 0.55, 0, 1)
    # notch at the bottom for the pivot of the stock
    f = cut(f, np.maximum(np.hypot(x - 266.4, b.z) - 7.2, y + 132.6), 0.4)
    f = cut(f, np.maximum(x - 263, np.maximum(y + 131.6, az - 7.4)), 0.4)
    m["grip"].append(skin(b, f, 72000))


def hinge(m):
    # black block at the back of the chassis with two round headed screws on top
    b = Block((272, -40, -20), (291, -9, 20), 0.36)
    y, az = b.y, np.abs(b.z)
    half = line(y, [-34, -24.8, -24.2, -19.8, -14], [17.4, 17.4, 18.6, 18.6, 14.0])
    f = both(both(np.maximum(275 - b.x, b.x - 288.4), np.maximum(y + 14.4, -34 - y), 0.4), az - half, 0.4)
    m["knobs"].append(skin(b, f, 16000))
    for x0, y0, z0 in ((283, -13, 7), (285.4, -12.2, -7)):
        b = Block((x0 - 6, y0 - 3, z0 - 6), (x0 + 6, y0 + 3, z0 + 6), 0.26)
        q = np.hypot(b.x - x0, b.z - z0)
        f = cut(both(q - 4.3, np.abs(b.y - y0) - 1.5, 0.5), np.maximum(q - 1.8, y0 - b.y), 0.2)
        m["screws"].append(skin(b, f, 3000))
    # sling loops standing on the left
    b = Block((266, -16, -22), (299, 8, -2), 0.32)
    x, y, w = b.x, b.y, b.z + 13
    f = both(join(np.hypot(x - 287, y + 1) - 7.0, np.maximum(np.abs(x - 287) - 6.6, np.maximum(y + 1, -14.6 - y)), 1), np.abs(w) - 3.6, 1.2)
    f = cut(f, np.hypot(x - 287, y + 1.6) - 4.3, 0.9)
    f = join(f, both(np.hypot(y + 9.4, w) - 3.2, np.abs(x - 287.6) - 9.4, 0.8), 0.5)
    q = np.hypot(x - 273.6, w)
    f = np.minimum(f, cut(both(q - 5.8, np.abs(y + 8.6) - 2.6, 1.0), q - 3.2, 0.9))
    m["hard"].append(skin(b, f, 18000))


def rest(m):
    # the slanted black rest under the front
    b = Block((485, -60, -23), (596, -27, 23), 0.45)
    y, az, d = b.y, np.abs(b.z), flat(b, REST)
    half = line(y, [-58, -48, -40, -32.2, -31.6, -28], [15, 18.6, 21.4, 22.4, 20.4, 19.0]) - 6.4 * ramp(540, 596, b.x)
    f = both(d, (az - half + 3.6 * ramp(-7, 0, d) ** 2 * (y < -34)) * 0.8, 0.9)
    f = f + 1.0 * np.clip(1.4 - wave(b.x - 503.4, 5.76), 0, 1) * ramp(-4.4, -3.4, d) * (y < -34) * (b.x < 577) * (b.x > 498)
    # the notches where the front half reaches down
    f = cut(f, np.maximum(both(np.abs(b.x - 542) - 16, -32 - y, 0.5), 15 - az), 0.3)
    m["poly"].append(skin(b, f, 26000))


def barrel(m):
    # plain steel barrel, thick at the back, threaded under the cap
    x = np.array([484, 512, 540, 700, 900, 987, 987.4, 987.8, 992.6, 993])
    r = np.array([13.6, 13.6, 13.2, 12.0, 10.8, 10.6, 10.35, 10.6, 10.6, 10.2])
    m["barrel"].append(tube(np.column_stack([x, 0 * x, 0 * x]), r, 144))
    b = Block((991, -12, -12), (1003.4, 12, 12), 0.26)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    thread = np.abs((b.x * SIZE / 1.058 + a / (2 * np.pi)) % 1 - 0.5) * 2
    f = both(q - np.where(b.x < 993, 10.5, 7.75 - 0.5 * thread), np.maximum(991.4 - b.x, b.x - 1002.4), 0.4)
    m["steel"].append(skin(b, cut(f, q - 3.9, 0.4), 14000))
    b = Block((994, -5, -5), (1001, 5, 5), 0.3)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 4.0, np.abs(b.x - 997.6) - 1.6), 800))


def protector(m):
    # round cap over the threads
    b = Block((991.6, -12, -12), (1004.4, 12, 12), 0.24)
    q = np.hypot(b.y, b.z)
    f = both(q - line(b.x, [993.3, 993.8, 1000, 1001.2, 1002.2, 1002.8, 1003.2], [10.1, 10.6, 10.6, 10.3, 9.6, 8.8, 7.8]), np.maximum(993.3 - b.x, b.x - 1003.2), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - 997.4) - 0.22, 10.3 - q), 0.1)
    f = cut(f, q - np.where(b.x > 1002.6, 5.2, 7.9), 0.4)
    m["steel"].append(skin(b, f, 14000))


def forend(m):
    b = Block((510, -30, -28), (901, 35.5, 28), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # one long extrusion: slanted top and bottom faces, flat sides, a shallow groove at each corner
    half = line(y, [-26.4, -11.6, -11.4, -10.6, -10.4, 7.4, 8.8, 9.0, 22.6], [12.4, 26.0, 25.4, 25.4, 26.4, 26.4, 25.0, 25.6, 13.0])
    inner = line(y, [-26, -12, 9, 22], [6.6, 21.8, 21.8, 9.0])
    f = both(flat(b, FRONT), (az - half) * 0.76, 0.35)
    f = cut(f, np.maximum((az - inner) * 0.76, np.maximum(y - 19.2, -23 - y)), 0.5)
    # rail on top, it slopes off at the front
    nose = np.maximum(b.x - 893.6, (y - 28.4) * 0.94 + (x - 883) * 0.33)
    base = both(both(y - 30.7, az - line(y, [22, 28.6, 30.7], [11.4, 11.0, 9.0]), 0.3), np.maximum(529.4 - x, np.maximum(nose, 21 - y)), 0.4)
    f = join(f, np.minimum(base, both(rail(b, 529.4, 893), nose, 0.3)), 0.2)
    # wider mount at the back with a rod along its top
    f = join(f, both(flat(b, MOUNT), np.maximum(az - 25.8, 12 - az), 0.5), 0.3)
    f = cut(f, np.maximum(np.abs(y + 13.4) - 1.5, np.maximum(x - 562, 24.4 - az)), 0.2)
    f = np.minimum(f, both(np.hypot(y + 13.4, az - 24.3) - 1.3, np.maximum(511.6 - x, x - 561.6), 0.2))
    for x0 in (526, 567):
        f = cut(f, np.maximum(np.hypot(x - x0, y + 21.4) - 5.8, 25.0 - az), 0.2)
    # slots on the flat sides, and on the slanted faces above and below
    row = lambda s, v, n: both(both(wave(s, MLOK) - 15.8, np.abs(s) - n, 1), np.abs(v) - 3.5, 2.4)
    side = row(x - 735, y + 1.5, 3.5 * MLOK)
    high = np.minimum(row(x - 714, (y - 15.6) * 1.42, 3.5 * MLOK), both(np.abs(x - 868) - 10.6, np.abs(y - 15.6) * 1.42 - 3.5, 2.4))
    low = np.minimum(both(both(wave(x - 734 + MLOK / 2, MLOK) - 15.8, np.abs(x - 734) - 3 * MLOK, 1), np.abs(y + 17.6) * 1.42 - 3.5, 2.4), both(np.abs(x - 863.6) - 6.0, np.abs(y + 17.6) * 1.42 - 3.3, 2.0))
    f = cut(f, np.maximum(np.minimum(side, np.minimum(high, low)), 5 - az), 0.35)
    m["coated"].append(skin(b, f, 132000))
    for w in (1, -1):
        for x0 in (526, 567):
            m["screws"].append(stud((x0, -21.4, 26.0 * w), 5.0, w, 2.2, 2.0))


def magazine(m):
    # sheet steel box with a rib up its sides, a lip along the bottom and a pin near the back
    b = Block((399, -91, -17), (482, -34, 17), 0.4)
    y, az, d = b.y, np.abs(b.z), flat(b, MAG)
    half = 12.6 + 0.8 * np.clip(2.6 - np.abs(b.x - 437) + (y + 40) * 0.12, 0, 1) * (y > -62)
    f = both(d, az - half, 0.8)
    f = np.minimum(f, both(d, np.maximum(np.abs(y + 85.6 - (b.x - 440) * 0.088) - 0.9, az - 13.1)))
    f = cut(f, np.maximum(np.maximum(403 - b.x, b.x - 474), np.maximum(az - 11, -44 - y)), 0.4)
    m["magazine"].append(skin(b, f, 22000))
    for w in (1, -1):
        b = Block((407, -89, 11 if w > 0 else -16.4), (418, -78, 16.4 if w > 0 else -11), 0.24)
        q, h = np.hypot(b.x - 412.4, b.y + 83.4), b.z * w
        f = cut(both(q - line(h, [12, 13.4, 15.6], [4.0, 3.8, 2.9]), np.maximum(11.6 - h, h - 15.6), 0.4), np.maximum(q - 1.4, 13.6 - h), 0.2)
        m["steel"].append(skin(b, f, 5000))


# ---- the folding stock ----
def frame(m):
    b = Block((45, -142, -11), (265, -13, 11), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # two tubes with a web between them, the top one has a keel that tapers off
    top = both(np.hypot(y + 24.4, b.z) - 9.6, np.maximum(46 - x, x - 251), 0.4)
    low = both(np.hypot(y + 95, b.z) - 9.2, np.maximum(47 - x, x - 168.4), 0.6)
    keel = both(np.maximum(y + 26, line(x, [150, 176, 216, 251], [-39, -38.2, -34.8, -34.4]) - y), np.maximum(az - 6.4, np.maximum(160 - x, x - 251)), 1.5)
    f = join(join(top, low, 0.5), keel, 2.0)
    web = flat(b, WEB)
    for g in GAPS:
        web = cut(web, flat(b, g), 0.5)
    # sling hole in the tab that points forward
    tab = rod(x, y, 0 * b.z, (76, -60, 0), (95, -59.6, 0), 8.6, flat=False)
    web = both(cut(np.minimum(web, tab), np.hypot(x - 94, y + 60) - 4.9, 0.7), az - 4.6, 0.8)
    f = join(f, web, 0.8)
    # the bent arm down to the bottom of the grip
    arm = flat(b, ARM)
    slope = (az - 3.2 + (y - line(x, [170, 221, 228, 262], [-100, -130.6, -132, -132.6])) * 0.86) * 0.74
    f = join(f, both(both(arm, az - 7.0, 0.5), slope, 0.3), 1.0)
    # small pins
    f = cut(f, np.maximum(np.abs(np.hypot(x - 238.4, y + 25.4) - 1.6) - 0.2, 9.0 - az), 0.1)
    f = cut(f, np.maximum(np.hypot(x - 159.2, y + 95.8) - 1.4, 7 - az), 0.2)
    m["coated"].append(skin(b, f, 52000))
    # domed screws where the arm meets the grip
    for x0 in (234.4, 243.4):
        b = Block((x0 - 5, -134, -5), (x0 + 5, -127, 5), 0.26)
        q = np.hypot(b.x - x0, b.z)
        f = cut(both(np.sqrt(q ** 2 + (b.y + 136.4) ** 2) - 7.0, np.maximum(q - 4.0, -133.4 - b.y), 0.3), np.maximum(q - 1.5, -131 - b.y), 0.2)
        m["screws"].append(skin(b, f, 3000))
    b = Block((257, -146, -9), (276, -131, 9), 0.3)
    q = np.hypot(b.x - 266.4, b.z)
    f = both(q - line(b.y, [-144.4, -139, -138.4, -134.4], [6.6, 6.8, 5.6, 4.6]), np.maximum(b.y + 133.2, -144.2 - b.y), 0.5)
    m["knobs"].append(skin(b, f, 7000))


def slider(m):
    for w in (1, -1):
        # long strip with a ribbed thumb piece
        b = Block((60, -98, 3 if w > 0 else -13), (74, -34, 13 if w > 0 else -3), 0.3)
        h = b.z * w
        f = both(rod(b.x, b.y, 0 * h, (66.4, -40, 0), (67.6, -91.6, 0), 4.3, flat=False), np.maximum(h - np.where(b.y < -83, 10.4, 8.4), 4 - h), 0.5)
        thumb = both(rod(b.x, b.y, 0 * h, (66, -40.4, 0), (66.2, -46, 0), 4.1, flat=False), np.maximum(h - 10.4, 4 - h), 0.4)
        f = np.minimum(f, both(thumb, -50 - b.y, 0.4))
        f = cut(f, np.maximum(np.maximum(wave(b.y + 42, 2.1) - 0.42, 9.5 - h), np.abs(b.y + 45) - 5.4), 0.15)
        f = cut(f, np.maximum(np.hypot(b.x - 67.2, b.y + 66) - 1.5, 6 - h), 0.2)
        m["hard"].append(skin(b, f, 10000))
        m["screws"].append(stud((66.6, -54.2, 8.4 * w), 3.1, w, 1.3, 1.6))
        # the round button beside it with a raised thumb bar
        b = Block((70, -68, 3 if w > 0 else -11), (88, -52, 11 if w > 0 else -3), 0.3)
        h = b.z * w
        f = both(np.hypot(b.x - 80, b.y + 60) - 5.8, np.maximum(h - 5.6, 3.6 - h), 0.4)
        f = join(f, both(rod(b.x, b.y, h, (74, -60.4, 5.4), (82, -60.4, 6.2), 2.8, 3.0, flat=False), 4 - h), 0.5)
        m["hard"].append(skin(b, f, 5000))


def panel(m):
    # black shells over the web, stepped down along the front with finger ribs
    b = Block((97, -92, -13), (178, -29, 13), 0.4)
    x, y, az, edge = b.x, b.y, np.abs(b.z), flat(b, EDGE)
    half = 11.6 - 4.2 * ramp(0.4, -1.4, edge) + 1.6 * ramp(-7.6, -8.4, edge)
    f = both(flat(b, PLATE), (az - half) * 0.7, 0.7)
    around = np.where(y > -50, np.arctan2(y + 50, 178 - x) * 21, y + 50)
    ribs = np.clip(1.2 - wave(around, 4.0), 0, 1) * ramp(-2.0, -2.8, edge) * ramp(-8.0, -7.2, edge) * (y > -82)
    f = f - 0.8 * ribs * (az > 5)
    # finger dents along the back edge
    for y0 in (-54.4, -70):
        f = cut(f, np.sqrt((x - 104.4) ** 2 + ((y - y0) * 0.8) ** 2 + (az - 15.6) ** 2) - 7.0, 1)
    # oval thumb recess with a ribbed slide, seats for four screws
    oval = np.hypot((x - 141.6) / 9.4, (y + 43.4) / 6.4) - 1
    f = cut(f, (oval * 7 + np.clip(11.0 - az, 0, 9) * 2.2) * 0.4, 0.4)
    for x0, y0 in PLATE_SCREWS:
        f = cut(f, np.maximum(np.hypot(x - x0, y - y0) - 2.7, 9 - az), 0.25)
    m["poly"].append(skin(b, f, 40000))
    for w in (1, -1):
        for x0, y0 in PLATE_SCREWS:
            m["screws"].append(stud((x0, y0, 9.4 * w), 2.5, w, 1.2))
        c = Block((134, -48, 6 if w > 0 else -12), (148, -39, 12 if w > 0 else -6), 0.24)
        h = c.z * w
        f = both(both(np.abs(c.x - 141) - 5.4, np.abs(c.y + 43.4) - 2.7, 0.4), np.maximum(h - 10.6, 7 - h), 0.3)
        f = cut(f, np.maximum(np.maximum(wave(c.x - 141.4, 1.7) - 0.4, 9.8 - h), 139 - c.x), 0.1)
        m["knobs"].append(skin(c, f, 4000))
    # ribbed corner piece under it
    b = Block((163, -108, -10), (185, -79, 10), 0.32)
    along = (b.x - 166) * 0.55 - (b.y + 84) * 0.83
    f = both(flat(b, BELLOWS), np.abs(b.z) - 8.0 + 0.7 * np.clip(1.2 - wave(along, 3.6), 0, 1) * (along > 1) * (along < 20), 0.7)
    m["poly"].append(skin(b, f, 12000))


def hook(m):
    # rail along the bottom and the hooked hand rest
    b = Block((55, -114, -11), (170, -100, 11), 0.42)
    y, az = b.y, np.abs(b.z)
    f = both(flat(b, UNDER), az - line(y, [-112, -109.4, -109, -104.6], [6.4, 6.4, 9.6, 6.6]), 0.4)
    f = cut(f, np.maximum(both(np.abs(b.x - 116) - 13.4, np.abs(y + 107.6) - 1.3, 0.8), 6 - az), 0.3)
    m["coated"].append(skin(b, f, 20000))
    b = Block((57, -150, -14), (124, -103, 14), 0.42)
    x, y, az, d, s = b.x, b.y, np.abs(b.z), flat(b, HOOK), flat(b, SCOOP)
    half = 12.0 - 3.0 * ramp(0.6, -2.4, s) - 4.6 * ramp(-9, 0, d) ** 2
    half = np.where(y > -110, np.minimum(half, 9.4), half)
    f = both(d, (az - half) * 0.7, 1.2)
    ribs = np.clip(1.3 - wave(y + 121, 4.5), 0, 1) * ramp(-2.6, -3.4, s) * ramp(101, 99.6, x) * (y > -141) * (y < -117)
    m["poly"].append(skin(b, f - 0.9 * ribs * (az > 4), 28000))


def cheek(m):
    # soft cheek piece: rounded over the top with flat facets toward the front
    b = Block((63, -24, -26), (204, 18, 26), 0.5)
    x, y, az, lobe = b.x, b.y, np.abs(b.z), flat(b, LOBE)
    half = smooth((-22, 20.0), (-14, 22.2), (-4, 22.6), (4, 20.8), (11, 16.2), (16.4, 9.0))(y) - 4.0 * ramp(150, 196, x)
    dent = 2.0 * ramp(-1, 7, smooth((140, -22), (152, -14), (164, -7), (176, -5.0), (200, -4.6))(x) - y)
    f = both(lobe, (az - half + dent + 3.2 * ramp(-7, 0, lobe) ** 2) * 0.8, 1.6)
    f = both(f, (az - 11 + flat(b, CHEEK) * 1.5) * 0.55, 1.0)
    f = cut(f, both(az - 9.4, y + 17.6, 2), 0.8)
    m["pad"].append(skin(b, f, 36000))
    # bracket and posts under it
    b = Block((84, -24, -10), (200, -8, 10), 0.42)
    f = both(both(np.maximum(90 - b.x, b.x - 193.6), np.maximum(b.y + 10, -17.4 - b.y), 0.6), np.abs(b.z) - 9.0, 1)
    for x0 in (112, 126, 140):
        f = np.minimum(f, both(np.hypot(b.x - x0, b.z) - 4.6, np.maximum(b.y + 12, -23 - b.y)))
    m["knobs"].append(skin(b, f, 9000))


def butt(m):
    b = Block((-1, -126, -24), (54, 7, 24), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, BUTT)
    wide = 22.6 - 11 * (1 - np.sqrt(1 - np.clip((np.abs(y + 59.6) - 50) / 14.6, 0, 1) ** 2))
    one = line(y, [-124, -110, -86, -40, -20, 4], [30, 27.6, 23.8, 21.4, 22.6, 28.4])
    two = line(y, [-124, -110, -80, -50, -28, -8, 5], [41, 36.6, 30, 26.6, 28, 32.6, 38.6])
    # rubber pad, rounded over at the back
    f = both(both(d, az - wide + 4 * ramp(9, 0, x) ** 2, 4.5), x - one, 0.4)
    m["rubber"].append(skin(b, f, 26000))
    # plastic body in front of it: a flat band, then faces that slant in, with a ridge line down the middle
    half = np.where(x < two, wide - 0.3, np.maximum(wide - 0.3 - np.clip(x - two, 0, 20) * 0.42, 9))
    f = both(both(d, (az - half) * 0.85, 0.6), one - 0.1 - x, 0.3)
    f = cut(f, both(both(np.abs(x - 35.0) - 1.0, np.abs(y + 53) - 44), half - 0.8 - az), 0.2)
    f = cut(f, both(az - 5, 46.6 - x, 0.6), 0.4)
    m["poly"].append(skin(b, f, 32000))
    # dark plate with notches, and the thumb wheel that slides it
    b = Block((44, -106, -11), (62, -32, 11), 0.36)
    f = both(both(np.maximum(45 - b.x, b.x - line(b.y, [-104, -60, -34], [52, 53.4, 52.2])), np.maximum(b.y + 34, -104.6 - b.y), 0.4), np.abs(b.z) - 4.4, 0.6)
    f = cut(f, np.maximum(np.abs(b.x - 47.4) - 1.0, wave(b.y + 48, 7.4) - 1.6), 0.2)
    q, a = np.hypot(b.x - 50.8, b.y + 63.8), np.arctan2(b.y + 63.8, b.x - 50.8)
    f = np.minimum(f, both(q - 7.4 + 0.3 * np.clip(3 * np.sin(a * 20), -1, 1) * (np.abs(b.z) > 7), np.abs(b.z) - 9.6, 1.0))
    f = cut(f, np.maximum(np.hypot(b.x - 52, b.y + 66) - 1.0, 8.6 - np.abs(b.z)), 0.1)
    m["knobs"].append(skin(b, f, 14000))


def knuckle(m):
    # the stock's half of the hinge: a clamp on the tube, two plates and a barrel with a pin through it
    b = Block((247, -41, -15), (276, -10, 19), 0.36)
    x, y, z = b.x, b.y, b.z
    q = np.hypot(x - 267, z - 7)
    f = both(both(np.maximum(249.6 - x, x - 262), np.maximum(y + 21.6, -30.4 - y), 0.5), np.maximum(z - 12.6, -11 - z), 1)
    # the tube tapers off into it
    f = join(f, both(np.hypot(y + 24.4, z) - line(x, [250, 256, 262.6], [9.3, 9.0, 6.6]), np.maximum(250.6 - x, x - 262.4), 0.4), 0.4)
    f = join(f, both(q - 7.6, np.maximum(y + 18.4, -39.8 - y - np.clip(262 - x, 0, 9) * 0.5), 0.5), 0.6)
    plate = both(both(np.maximum(257.6 - x, x - 274.6), np.maximum(y + 18.4, -22.4 - y), 0.5), np.maximum(z - 14.4, -9 - z), 0.8)
    foot = both(both(np.maximum(257.8 - x, x - 274.4), np.maximum(y + 30.8, -36 - y), 0.6), np.maximum(z - 14.0, -9 - z), 1.4)
    f = np.minimum(np.minimum(f, plate), foot)
    # dark gap beside the pin, then the pin with its round head
    f = cut(f, np.maximum(np.abs(x - 272.6) - 0.9, np.maximum(np.abs(y + 26.4) - 3.9, 6 - z)), 0.2)
    f = np.minimum(f, both(q - 5.0, np.maximum(y + 12.0, -20 - y), 0.6))
    f = cut(f, np.maximum(q - 1.8, -15 - y), 0.2)
    m["knobs"].append(skin(b, f, 16000))


FILES = {"body": (receiver, chassis, bolt, trigger, grip, hinge, rest, barrel), "forend": (forend,), "stock": (frame, slider, panel, hook, cheek, butt, knuckle), "mag": (magazine,), "protector": (protector,)}
NAMES = ("receiver", "riser", "action", "coated", "flecked", "rail", "bolt", "stainless", "shroud", "handle", "barrel", "steel", "knobs", "hard", "guard", "trigger", "grip", "poly", "pad", "rubber", "magazine", "screws", "studs", "sights", "bead", "bore")


# writes the files. gun is the name they start with, want picks files or single parts
def build(gun, files, size, out, want):
    for name, parts in files.items():
        todo = [p for p in parts if not want or name in want or p.__name__ in want]
        if not todo:
            continue
        m = {k: [] for k in NAMES}
        for part in todo:
            part(m)
        m = {k: glue(*v) for k, v in m.items() if v}
        for p in m.values():
            p["pos"] = p["pos"] * size
        write(f"{out}/{gun}-{name if len(todo) == len(parts) else '-'.join(p.__name__ for p in todo)}.glb", m)


# trg22.py folder [file or part names]
if __name__ == "__main__":
    build("trg22", FILES, SIZE, sys.argv[1], sys.argv[2:])
