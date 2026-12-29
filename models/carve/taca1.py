# a tikka t3x tact a1 in black: folding stock with a bent cheek plate, angular chassis, long m-lok front.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import skin, tube
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp, rod
from stock import smooth
from trg22 import build, pebble, wave

RAIL, MLOK = 10.007, 40

# ---- outlines traced off the side photo ----
ACTION = draw([(361.6, 12), (367, 15.6), (536, 15.6), (536, -30), (361.6, -30)], [1, 2, 0.2, 0.2, 0.2])
PORT = draw([(407, 16.4), (488, 16.4), (488.2, 7), (484.6, -2), (410.6, -2), (406, 6)], [0.4, 0.4, 6, 6, 6, 6])
MOUNT = draw([(369.6, 15.4), (375.4, 27), (375.4, 30), (540.8, 30), (540.8, 15.4), (472.6, 15.4), (468.4, 23.4), (452.4, 23.4), (447.8, 15.4)], [0.3, 2, 0.2, 0.2, 0.3, 0.3, 2.4, 2.4, 0.3])
CHASSIS = draw([(299, -10.6), (311, -10.6), (322, -8.2), (333, -6.6), (533, -6.4), (540.4, -10), (540.4, -38), (537, -40.6), (504, -43.6), (497.6, -45.6), (493.6, -53), (411, -67.6), (409.4, -70.6), (398, -77), (388.6, -81.6), (383, -88.6), (356, -87.8), (334, -85), (321.8, -87),
                 (321.8, -63), (313, -55), (289.6, -55), (289.6, -52), (299, -44)],
                [0.3, 8, 12, 6, 1, 1, 0.4, 0.8, 3, 4, 0.8, 0.6, 2, 6, 6, 0.6, 20, 10, 0.3, 7, 0.3, 0.3, 0.3, 0.3])
HOLE = draw([(339, -53), (390, -55.4), (397.4, -57), (396.6, -66), (380.4, -86.6), (341, -83.4)], [4, 3, 6, 3, 9, 8])
WELL = draw([(388.6, -48.6), (414, -32.4), (421, -31), (503.4, -42), (493.6, -53.4), (411, -68), (399, -53)], [1, 8, 10, 1, 0.5, 0.5, 14])
CHIN = draw([(500, -43.6), (521, -31.8), (541, -27.4), (541, -50), (500, -50)], [1, 14, 0.5, 0.5, 0.5])
SHROUD = draw([(325.4, -5.4), (333, 8), (361.8, 12.8), (361.8, -12), (331, -12)], [1, 2.4, 0.3, 0.3, 3])
TRIGGER = draw(np.vstack([curve([(355.4, -52), (353.2, -60), (352.6, -66), (354, -72.6), (357.2, -78.2)], 40, False), curve([(358.8, -77), (356, -71), (355.2, -65.6), (356, -60), (358.6, -52)], 40, False)]), 0.1, 2)
BLOCK = draw([(273.3, -16.6), (277.4, -16.6), (277.4, -11), (299.4, -11), (299.4, -44), (290.4, -52), (282, -52), (273.3, -49)], [0.5, 0.3, 0.5, 0.3, 0.3, 0.5, 3, 2])
CATCH = draw([(400.6, -70), (408, -72), (405, -86), (403.6, -87.4), (398.8, -86)], [1, 1, 1, 0.6, 1.4])
BASE = draw([(411, -72.6), (440, -70.6), (476, -68.4), (488, -70), (493.6, -75), (495.2, -80), (494.4, -83.6), (488, -86), (440, -90.6), (414, -93.2), (411.2, -90)], [1, 40, 12, 6, 4, 4, 2, 4, 60, 3, 2])
FRONT = draw([(540.6, 22.4), (891, 22.4), (893.6, 20.6), (893, 17), (884.4, 10.6), (878.2, -8.6), (880, -14), (879.4, -21.4), (600, -21.4), (585.6, -27.4), (540.6, -27.4)], [0.4, 1, 2, 3, 2, 1, 3, 1, 14, 6, 0.6])
LUG = draw([(530, -8.8), (601, -8.8), (584, -27), (584, -32), (530, -32)], [0.2, 3, 3, 1, 0.2])
GRIP = draw([(278.4, -51.6), (289, -52.8), (290, -55.2), (313, -55.2), (321.6, -62), (321.6, -86.4), (315.6, -90), (311, -98), (309.8, -105.6), (311.6, -109), (308, -112.6), (302, -118), (298, -131), (295, -141), (294.2, -152), (294, -159), (289, -162.2), (262, -155), (241, -145.6), (240.4, -138), (244, -125), (252, -108.6), (264, -91.6), (274.6, -79.6), (280, -66)],
            [0.6, 0.4, 0.4, 7, 1, 3, 8, 6, 2, 2, 8, 20, 20, 10, 6, 3, 30, 3, 6, 30, 40, 40, 14, 20, 24])
PALM = draw([(278, -94), (291, -90.4), (307, -90.4), (302.4, -100), (301.6, -107), (290, -107), (288, -110), (298.4, -115), (293, -128), (288, -143), (287, -152.4), (270, -148.8), (251.4, -139.4), (257, -122), (264, -107)], [4, 14, 1, 10, 1, 2, 2, 2, 30, 30, 1, 30, 2, 40, 30])
CAP = draw([(230, -137.4), (249, -137.4), (270, -149), (300, -154.4), (300, -170), (230, -170)], [1, 3, 30, 1, 1, 1])
FRAME = draw([(20, -14), (207, -14), (214, -18), (214, -40), (209, -48.6), (180, -79.6), (173, -81.6), (102, -81.6), (93, -88), (92.8, -101), (85, -113), (20, -113)], [0.4, 8, 5, 8, 8, 10, 10, 14, 8, 14, 5, 0.4])
GAPS = [draw(p, r) for p, r in (([(40, -31), (54, -31), (60, -37), (60, -91), (54, -97.8), (40, -97.8)], [1, 6, 6, 6, 6, 1]), ([(70.6, -30), (106, -30), (124, -68), (88, -68), (83.6, -64), (70.6, -41)], [3, 6, 5, 3, 6, 4]),
        ([(119, -31), (156, -31), (139, -66)], 5), ([(168, -30), (197.6, -30), (197.6, -43.6), (174, -68), (153, -68)], [5, 5, 4, 8, 5]))]
BUTT = draw(np.vstack([curve([(9, -0.4), (5.4, -1.8), (2.8, -6), (1.4, -14), (0.6, -30), (0.3, -60), (0.8, -95), (2.4, -116), (4.4, -124), (8, -128.2), (13, -129)], 110, False), [(28, -130), (46.4, -129.8), (47.4, -127), (48.6, -116), (47.4, -108), (46.4, -60), (47.4, -18), (50, -12), (48.6, -4), (47, 0.8), (28, 1)]]), 0.1, 2)
WHEEL = draw([(45, -50), (51.6, -50), (55.6, -56), (56.6, -59.6), (55.6, -63.4), (51.6, -69.4), (45, -69.4)], [0.2, 2, 3, 3, 3, 2, 0.2])
# the bent cheek plate: its cross section from the right bottom to the left bottom, then how each side is trimmed
half_bend = curve([(12.4, -72), (12.4, -50), (12.4, -28), (14.4, -17), (18.6, -8), (20.2, 1), (16.6, 8.2), (10.6, 9.4), (4.6, 6.4), (0, 5)], 70, False)
BEND = np.vstack([half_bend, half_bend[-2::-1] * [-1, 1]])
NEAR = draw([(68, 16), (68, 9), (72, 7.4), (90, 7.4), (94.6, 2), (95.4, -40), (96, -60), (106, -70), (166, -70), (176, -60), (175.4, -40), (175.6, 0), (180, 6), (200, 6.6), (210, 11), (210, 16)], [0.4, 2, 2, 5, 6, 20, 6, 10, 10, 10, 20, 8, 6, 14, 2, 0.4])
FAR = draw([(68, 16), (68, 9), (72, 6), (73, -14), (71, -32), (79, -42), (92, -48), (96.4, -54), (97, -62), (106, -70), (166, -70), (176, -62), (178, -52), (194, -45), (206, -34), (211, -16), (212, 0), (210, 16)], [0.4, 2, 4, 20, 6, 10, 6, 4, 6, 8, 10, 8, 6, 14, 14, 20, 14, 0.4])
STARS = (106, 162.6)


def rail(b, x0, x1, low=22):
    # rail teeth along the top, shared by the receiver mount and the front half
    f = both(both(b.y - 31.4, np.abs(b.z) - line(b.y, [22, 25.4, 26.8, 28.2, 29.8, 31.4], [9.4, 9.4, 8.2, 10.5, 10.5, 8.9]), 0.25), np.maximum(np.maximum(x0 - b.x, b.x - x1), low - b.y), 0.4)
    gap = 2.35 - wave(b.x - 551.8, RAIL)
    return cut(f, np.maximum(np.maximum(gap, b.x - 872), 28.5 - b.y), 0.2)


def action(m):
    b = Block((360, -30, -20), (542, 20, 20), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # flat sides, slanted shoulders, a thin dark step under the rail
    half = line(y, [-30, 4.6, 13, 13.4, 15.8], [17, 17, 11.6, 10.4, 10.4])
    half = half + 1.4 * ramp(13.1, 13.5, y) * np.clip(np.where(x < 450, x - 407, 488 - x) + 1, 0, 1)
    f = both(flat(b, ACTION), (az - half) * 0.85, 0.3)
    f = cut(f, np.maximum(np.hypot(y, b.z) - 10.0, x - 498), 0.3)
    # the opening on the right, the notch for the handle, a hole for the magazine
    f = cut(f, np.maximum(flat(b, PORT), -b.z), 0.5)
    f = cut(f, np.maximum(both(x - 374.4, y - 12.6, 2), -b.z), 0.4)
    f = cut(f, both(np.maximum(np.maximum(410 - x, x - 488), y), az - 11.6, 1), 0.3)
    # ring at the front that the barrel and the front half sit on
    f = join(f, both(np.hypot(y, b.z) - 18.4, np.maximum(535 - x, x - 541), 0.8), 0.2)
    m["action"].append(skin(b, f, 56000))


def mount(m):
    # the rail on the receiver, with two long pockets per side and a window through the middle
    b = Block((368, 14, -13), (542, 33, 13), 0.42)
    x, y, az = b.x, b.y, np.abs(b.z)
    f = both(flat(b, MOUNT), az - line(y, [15, 27, 29.4], [9.8, 9.8, 10.2]), 0.4)
    for x0, x1 in ((379.2, 443.6), (476.2, 527.8)):
        slot = rod(x, y, 0 * b.z, (x0, 21.8, 0), (x1, 21.8, 0), 2.8, flat=False)
        f = cut(f, np.maximum(slot, 7.8 - az), 0.4)
    f = np.minimum(f, rail(b, 375.4, 540.4, 27))
    m["rail"].append(skin(b, f, 34000))


def chassis(m):
    b = Block((288, -90, -25), (541, -5, 25), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # the main facets: beveled top edge, a tall flat, a lower face that leans in, then a steep bevel into the thin guard
    v = y + (x - 300) * 0.05 * ramp(-30, -42, y)
    half = line(v, [-49.2, -49, -42.6, -29.6, -12.2, -6.4], [10.6, 13.6, 19.6, 21.6, 21.6, 17.4])
    # flat panel over the magazine with a beveled edge
    half = np.maximum(half, 22.2 - np.clip(flat(b, WELL) + 0.2, 0, 20) * 0.95)
    # chin under the front, the slanted front corner on top, the back edge
    half = half - np.clip(-flat(b, CHIN) * 0.5, 0, 7)
    half = np.minimum(half, 21.6 - np.clip((x - 520) * 0.2 + (y + 8) * 0.4, 0, 5))
    half = half - np.clip((301.6 - x) * 0.8, 0, 4) * (y > -50)
    f = both(flat(b, CHASSIS), (az - half) * 0.76, 0.35)
    # inside the guard
    f = cut(f, flat(b, HOLE) + 0.5 * np.clip(az - 9.4, 0, 2), 0.6)
    # bed for the receiver, magazine well, trigger slot, room for the handle
    f = cut(f, np.maximum(az - 17.1, np.where(x > 361, -30, -11.0) - y), 0.3)
    f = cut(f, both(np.maximum(410 - x, x - 488.4), az - 13.2, 1), 0.4)
    f = cut(f, np.maximum(np.maximum(342 - x, x - 392), np.maximum(az - 5, -57 - y)), 0.4)
    f = cut(f, both(np.maximum(360.6 - x, x - 374.4), np.maximum(-20 - y, 9 - b.z), 1.2), 0.4)
    # thin seam of the hinge plate, pin by the catch
    f = cut(f, np.maximum(both(np.abs(x - 303) - 3.2, np.abs(y + 16) - 7.6, 0.2), 20.9 - az) + 9 * (np.minimum(np.abs(x - 306.2), np.abs(y + 23.6)) > 0.25), 0.1)
    f = cut(f, np.maximum(np.hypot(x - 405.6, y + 68) - 1.7, 9 - az), 0.2)

    m["coated"].append(skin(b, f, 110000))
    for w in (1, -1):
        m["screws"].append(stud((405.6, -68, 9.0 * w), 1.5, w, 0))





def bolt(m):
    # dark bolt in the opening, faceted plastic shroud behind it
    m["bolt"].append(tube(np.array([(358, 0, 0), (494, 0, 0)]), 9.2, 128))
    b = Block((324, -13, -14), (363, 14, 14), 0.32)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    eight = q * np.cos((a + np.pi / 8) % (np.pi / 4) - np.pi / 8)
    f = both(flat(b, SHROUD), np.maximum(q - line(b.x, [326, 334, 361], [8.0, 9.4, 13.0]), eight - line(b.x, [326, 334, 361], [7.4, 8.6, 12.2])), 0.5)
    f = both(f, -5.4 - 0.1 * (b.x - 326) - b.y, 0.4)
    m["shroud"].append(skin(b, f, 14000))
    # safety on the right: a small lever with ribs on its thumb end
    b = Block((337, -8, 7), (362, 4, 18), 0.26)
    f = join(rod(b.x, b.y, 0 * b.z, (341, -2.4, 0), (350, -0.6, 0), 1.5, 2.2, flat=False), rod(b.x, b.y, 0 * b.z, (350, -0.6, 0), (356.6, -0.2, 0), 2.2, 1.5, flat=False), 0.4)
    f = both(f, np.maximum(b.z - 14.6 - 1.4 * ramp(346, 352, b.x), 8 - b.z), 0.6)
    f = cut(f, np.maximum(np.maximum(wave(b.x - 351, 1.5) - 0.35, 350 - b.x), 15.2 - b.z), 0.1)
    f = np.minimum(f, both(both(np.maximum(332 - b.x, b.x - 361), np.abs(b.y + 5.6) - 0.9, 0.3), np.maximum(b.z - 13.4, 8 - b.z), 0.4))
    m["knobs"].append(skin(b, f, 8000))
    # handle: a flat sided root, a thin stem and a big round knob with a hole in its end
    b = Block((343, -64, 6), (377, 9, 60), 0.4)
    root = both(both(np.abs(b.x - 368.6) - 3.8, np.maximum(b.y - 7.4, -8.6 - b.y), 1.6), np.maximum(8 - b.z, b.z - 18.4 + 0.1 * (b.y + 8)), 1.0)
    way = [((368.6, -5, 15), 3.8), ((368.6, -11, 18), 3.5), ((367, -20, 23.4), 3.7), ((364.8, -28, 28.6), 4.9), ((363.2, -33.6, 33), 7.4)]
    stem = None
    for (p, ra), (q, rb) in zip(way[:-1], way[1:]):
        one = rod(b.x, b.y, b.z, p, q, ra, rb, flat=False)
        stem = one if stem is None else join(stem, one, 2)
    d = np.array([-3.6, -12.4, 9.6]) / np.linalg.norm([3.6, 12.4, 9.6])
    mid = np.array([360.0, -45.4, 41.6])
    s = (b.x - mid[0]) * d[0] + (b.y - mid[1]) * d[1] + (b.z - mid[2]) * d[2]
    off = np.sqrt(np.maximum((b.x - mid[0]) ** 2 + (b.y - mid[1]) ** 2 + (b.z - mid[2]) ** 2 - s ** 2, 0))
    ball = np.hypot(off, s) - 13.0
    f = join(join(root, stem, 1.6), ball, 5)
    f = cut(f, np.maximum(off - 2.3, 5 - s), 0.4)
    f = cut(f, np.maximum(np.abs(s + 11.6) - 0.3, np.abs(ball) - 0.6), 0.1)
    m["handle"].append(skin(b, f, 22000))


def small(m):
    # bright curved trigger, ribbed magazine catch
    b = Block((350, -80, -4), (361, -51, 4), 0.24)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.2, 0.8), 7000))
    b = Block((397, -89, -12), (410, -68, 12), 0.3)
    f = both(flat(b, CATCH), np.abs(b.z) - 9.6, 0.8)
    f = cut(f, np.maximum(wave(b.x - 0.12 * (b.y + 80) - 401.4, 1.9) - 0.4, np.maximum(9.0 - np.abs(b.z), np.maximum(b.y + 75, b.x - 405.4))), 0.1)
    m["hard"].append(skin(b, f, 9000))
    # sling loops on the left, behind the receiver
    b = Block((294, -14, -21), (325, 12, -5), 0.3)
    x, y, w = b.x, b.y, np.abs(b.z + 13)
    f = both(np.hypot(x - 301, y + 3) - 5.4, w - 2.2, 0.8)
    f = join(f, both(np.hypot(x - 315.6, y - 3.6) - 7.4, w - 3.4, 1), 0.6)
    f = join(f, both(both(np.maximum(303.6 - x - (y + 9) * 0.5, x - 322.8), np.maximum(y - 3, -12.6 - y), 1), w - 3.4, 0.8), 0.6)
    f = cut(cut(f, np.hypot(x - 301, y + 3) - 4.0, 0.6), np.hypot(x - 315.6, y - 3.8) - 4.8, 0.8)
    m["hard"].append(skin(b, f, 14000))


def hinge(m):
    # the fixed half of the hinge on the back of the chassis
    b = Block((271, -54, -20), (300, -9, 20), 0.4)
    x, y, az = b.x, b.y, np.abs(b.z)
    # flat below, a shallower block above it, all of it slanting in at the corners
    half = np.minimum(line(y, [-52, -46, -30, -29.4, -17, -11], [12.6, 17.6, 17.6, 16.4, 16.4, 11.6]), 16.4 + np.clip((x - 289 - (y + 27) * 0.55) * 0.5, 0, 3) + 3 * (y < -29.6))
    f = both(flat(b, BLOCK), (az - half) * 0.85, 0.35)
    f = cut(f, np.maximum(both(np.abs(x - 282.4) - 4.6, np.abs(y + 14.6) - 1.4, 0.3), 12.5 - az), 0.2)
    f = cut(f, np.maximum(rod(x, y, 0 * b.z, (281, -50.6, 0), (281, -58, 0), 4.0, flat=False), 9 - az), 0.3)
    m["knobs"].append(skin(b, f, 15000))


def barrel(m):
    x = np.array([496, 541, 560, 700, 880, 1005.6, 1006, 1006.5, 1007, 1011.8, 1012, 1013.2, 1013.4])
    r = np.array([14.4, 14.4, 13.0, 11.4, 10.0, 9.8, 9.5, 9.5, 9.8, 9.8, 9.5, 9.5, 9.2])
    m["barrel"].append(tube(np.column_stack([x, 0 * x, 0 * x]), r, 144))
    b = Block((1011, -11, -11), (1021, 11, 11), 0.26)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    thread = np.abs((b.x / 1.058 + a / (2 * np.pi)) % 1 - 0.5) * 2
    f = both(q - np.where(b.x < 1013.2, 9.4, 7.9 - 0.5 * thread), np.maximum(1011.4 - b.x, b.x - 1020), 0.4)
    m["steel"].append(skin(b, cut(f, q - 3.9, 0.4), 14000))
    b = Block((1011, -5, -5), (1019, 5, 5), 0.3)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 4.0, np.abs(b.x - 1015) - 1.6), 800))


def protector(m):
    # thread cap with a diamond knurl
    b = Block((1012, -12, -12), (1023, 12, 12), 0.2)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(q - line(b.x, [1013.5, 1014, 1019.4, 1021, 1021.9], [9.6, 10.0, 10.0, 9.0, 7.4]), np.maximum(1013.5 - b.x, b.x - 1021.8), 0.3)
    u, v = a * 10 / 1.2566, b.x / 1.2566
    f = f + 0.36 * np.clip(1 - 4 * np.minimum(np.abs((u + v) % 1 - 0.5), np.abs((u - v) % 1 - 0.5)), 0, 1) * ramp(1014.2, 1014.6, b.x) * ramp(1020.6, 1020.2, b.x)
    f = cut(f, q - np.where(b.x > 1021, 5.0, 8.0), 0.4)
    m["steel"].append(skin(b, f, 24000))


def forend(m):
    b = Block((539, -30, -27), (896, 33, 27), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    # long eight sided tube, with a deeper mount at the back
    half = line(y, [-21.4, -8.8, -8.6, 9.0, 9.3, 22.4], [12.2, 23.9, 24.4, 24.4, 23.9, 12.0])
    lug = 24.2 - np.clip(-9 - y, 0, 30) * 0.24 - np.clip(flat(b, LUG) + 0.2, 0, 20) * 0.95
    half = np.where(y < -8.8, np.maximum(half, lug), half)
    half = half - np.clip((543.6 - x) * 0.5, 0, 2)
    f = both(flat(b, FRONT), (az - half) * 0.76, 0.35)
    f = cut(f, np.maximum((az - line(y, [-20, -9, 9, 20], [7.6, 20.0, 20.0, 9.0])) * 0.76, np.maximum(y - 18.8, -18 - y)), 0.5)
    f = cut(f, np.maximum(np.hypot(y, b.z) - 18.6, x - 541.4), 0.2)
    # rail on top, it slopes off at the front
    nose = np.maximum(x - 892.4, (y - 28) * 0.96 + (x - 892) * 0.3)
    f = join(f, both(np.maximum(rail(b, 540.8, 893), 20 - y), nose, 0.3), 0.2)
    # slots on the flat sides, and on the slanted faces above and below
    row = lambda c, v, n: both(both(wave(x - c, MLOK) - 16.0, np.abs(x - c) - n, 1), np.abs(v) - 3.5, 2.6)
    side = row(732, y - 0.1, 3.5 * MLOK)
    high = np.minimum(row(719, (y - 15.6) * 1.4, 3.5 * MLOK), both(np.abs(x - 871.6) - 7.0, np.abs(y - 15.6) * 1.4 - 3.5, 2.4))
    low = both(both(wave(x - 719, MLOK) - 16.0, np.abs(x - 739) - 3 * MLOK, 1), np.abs(y + 15.2) * 1.4 - 3.5, 2.6)
    f = cut(f, np.maximum(np.minimum(side, np.minimum(high, low)), 5 - az), 0.35)
    for x0 in (553.4, 578.8):
        f = cut(f, np.maximum(np.hypot(x - x0, y + 19) - 5.0, 19.4 - az), 0.4)
    m["coated"].append(skin(b, f, 140000))
    for w in (1, -1):
        for x0 in (553.4, 578.8):
            m["screws"].append(stud((x0, -19, 20.4 * w), 4.5, w, 2.0, 1.8))


def grip(m):
    b = Block((237, -164, -20), (324, -50, 20), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, GRIP)
    half = smooth((-163, 14.6), (-150, 15.2), (-125, 15.8), (-105, 15.0), (-90, 13.4), (-72, 12.4), (-52, 12.8))(y)
    soft = smooth((-163, 6), (-140, 12), (-95, 12), (-76, 9), (-55, 3.5))(y) * (1 - 0.6 * ramp(300, 318, x) * (y > -92))
    t = np.clip(-d / np.maximum(soft, 2), 0, 1)
    f = both(d, (az - half + half * 0.42 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.78, 1.0)
    palm, cap = flat(b, PALM), flat(b, CAP)
    # fine leather like skin inside a deep line
    f = f + 0.8 * np.clip(1 - np.abs(palm) / 0.7, 0, 1) + 0.24 * (1 - pebble(f.shape, b.step)) * ramp(-0.8, -1.6, palm)
    # line above the end cap
    f = f + 0.7 * np.clip(1 - np.abs(cap) / 0.5, 0, 1)
    # square ribs down the front, split in the middle of each side, and the ledge for the middle finger
    front = (palm > 0.8) & (cap > 0.6) & (y < -89) & (x > 280)
    along = (y + 90) * 0.96 - (x - 300) * 0.28
    ribs = np.clip(1.5 - 2.2 * wave(along, 3.4), 0, 1) * ((y > -105.6) | (y < -115))
    split = np.clip(1.4 - 2 * np.abs(d + 4.4), 0, 1)
    f = f + front * 0.9 * np.maximum(ribs, split * ((y > -105.6) | (y < -115)))
    ledge = both(rod(x, y, 0 * b.z, (291, -109.6, 0), (308, -109.4, 0), 2.4, 3.0, flat=False), az - 15.6, 1.2)
    f = join(f, ledge, 0.8)
    # rows of little bumps down the back strap
    back = (palm > 1.4) & (cap > 1.4) & (y < -80) & (x < 280)
    s = (y + 80) * 0.86 + (x - 274) * 0.5
    side = np.hypot(wave(s, 5.2), wave(d + 3.4, 6.0))
    edge = np.hypot(wave(s + 2.6, 5.2), wave(b.z, 5.0))
    dots = np.where(d < -1.9, side, edge)
    f = f - 0.7 * back * np.sqrt(np.clip(1 - (dots / 1.0) ** 2, 0, 1)) * (np.abs(d) < 7)
    # screw holes
    f = cut(f, np.maximum(np.hypot(x - 304.8, y + 58.8) - 2.7, 8.4 - az), 0.3)
    f = cut(f, np.maximum(np.hypot(x - 281.6, y + 156.4) - 2.5, 9 - az), 0.4)
    m["grip"].append(skin(b, f, 72000))
    for w in (1, -1):
        m["screws"].append(stud((304.8, -58.8, 9.4 * w), 2.4, w, 1.2))


def magazine(m):
    # steel box up top, thick plastic base with framed panels and a round button
    b = Block((409, -78, -14), (489, -34, 14), 0.42)
    f = both(both(np.maximum(410.8 - b.x, b.x - 487.4), np.maximum(b.y + 36, -76 - b.y), 0.4), np.abs(b.z) - 11.8 + 0.5 * (np.abs(b.x - 447.6) < 0.5), 1.0)
    f = cut(f, np.maximum(np.maximum(413 - b.x, b.x - 485), np.maximum(np.abs(b.z) - 10.4, -46 - b.y)), 0.3)
    m["magazine"].append(skin(b, f, 14000))
    b = Block((409, -95, -20), (497, -66, 20), 0.36)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, BASE)
    inset = np.maximum(d + 3.0, np.maximum(415.4 - x, 1.8 - np.abs(x - 447.6)))
    half = 14.0 - 1.1 * ramp(0.5, -0.5, inset) - 3.4 * ramp(484, 496, x)
    f = both(d, az - half, 0.8)
    q = np.hypot(x - 423, y + 83.2)
    f = np.minimum(f, both(q - 6.4, az - 14.6, 0.6))
    f = cut(f, np.maximum(q - 5.2, 13.4 - az), 0.2)
    f = np.minimum(f, cut(both(q - 3.6, az - 16.0, 0.6), np.maximum(q - 1.5, 14.6 - az), 0.2))
    m["poly"].append(skin(b, f, 22000))


# ---- the folding stock ----
def tube_end(m):
    # the round part it folds with: a plain sleeve, a notched ring and the neck of the stock
    b = Block((204, -53, -21), (275, -10, 21), 0.45)
    x, v, z = b.x, b.y + 32, b.z
    q, a = np.hypot(v, z), np.arctan2(v, z)
    f = both(q - line(x, [240, 264, 268], [17.2, 17.2, 16.6]), np.maximum(240 - x, x - 268.4), 0.5)
    plate = both(both(np.abs(v + 1.6) - 17.6, np.abs(z) - 17.0, 5), np.maximum(268.2 - x, x - 273.4), 0.4)
    plate = cut(plate, np.maximum(np.abs(v + 15.8) - 1.6, 11 - np.abs(z)), 0.2)
    m["knobs"].append(skin(b, np.minimum(f, plate), 18000))
    f = both(q - 17.9, np.maximum(233 - x, x - 239.8), 0.6)
    f = cut(f, np.maximum(np.maximum(wave(a * 17.9 + 4, 18.75) - 1.5, 15.6 - q), x - 236.6), 0.3)
    f = np.minimum(f, both(q - line(x, [214, 224.4, 225.4, 233], [14.8, 14.8, 13.4, 13.4]), np.maximum(215.6 - x, x - 234), 0.4))
    m["hard"].append(skin(b, f, 15000))


def frame(m):
    b = Block((45, -115, -15), (222, -12, 15), 0.5)
    x, y, az, out = b.x, b.y, np.abs(b.z), flat(b, FRAME)
    # one open frame, thick around its outside and thin in the middle
    thick = 5.0 + 3.8 * ramp(-9.4, -6.4, out)
    thick = np.minimum(np.maximum(thick, 8.6 * ramp(-30, -27, y)), 8.8)
    top = np.where(y > -21.4, np.sqrt(np.clip(1 - (np.clip(y + 21.4, 0, 7.4) / 7.8) ** 2, 0.02, 1)), 1)
    f = both(np.maximum(out, 46 - x), (az - thick * top) * 0.8, 2.2)
    for g in GAPS:
        f = cut(f, flat(b, g), 1.4)
    # blocks the cheek plate is clamped to, and the round neck
    for x0 in STARS:
        f = join(f, both(both(np.abs(x - x0 - 1.6) - 9.4, np.abs(y + 39) - 11.6, 2), az - 10.4, 0.6), 0.6)
    neck = rod(x, y + 32, b.z, (199, 0, 0), (218, 0, 0), 9.4, 14.8)
    f = join(f, both(neck, x - 216, 0.4), 5)
    # sling hole
    f = cut(f, np.hypot(x - 69, y + 56.4) - 5.0, 0.8)
    m["coated"].append(skin(b, f, 56000))
    for w in (1, -1):
        c = Block((60, -80, 3 if w > 0 else -9), (77, -62, 9 if w > 0 else -3), 0.3)
        f = both(np.sqrt((c.x - 68.4) ** 2 + (c.y + 70.4) ** 2 + (c.z * w + 0.4) ** 2) - 7.4, 4 - c.z * w, 0.3)
        f = cut(f, np.maximum(np.abs(c.y + 69) - 0.9, 5.8 - c.z * w), 0.2)
        m["knobs"].append(skin(c, f, 5000))
    # short rail under the toe
    b = Block((45, -125, -12), (89, -110, 12), 0.36)
    az = np.abs(b.z)
    f = both(both(np.maximum(46.4 - b.x, b.x - 86), np.maximum(b.y + 112, -122.4 - b.y), 0.6), az - line(b.y, [-122.4, -121, -119, -117.4, -113.6], [8.8, 10.4, 10.4, 7.8, 7.8]), 0.4)
    f = cut(f, np.maximum(3.6 - wave(b.x - 51.6, RAIL), b.y + 119.6), 0.2)
    m["rail"].append(skin(b, f, 14000))


def cheek(m):
    b = Block((66, -73, -24), (214, 14, 24), 0.46)
    y, z = b.y[0], b.z[0]
    far = np.full(np.broadcast_shapes(y.shape, z.shape), 1e9)
    for p, q in zip(BEND[:-1], BEND[1:] - BEND[:-1]):
        k = np.clip(((z - p[0]) * q[0] + (y - p[1]) * q[1]) / (q @ q), 0, 1)
        far = np.minimum(far, np.hypot(z - p[0] - k * q[0], y - p[1] - k * q[1]))
    # a bent sheet, cut back on the right
    trim = np.where(b.z > 14.4, flat(b, NEAR), np.where((b.z > 0) & (b.y < 5), flat(b, NEAR), flat(b, FAR)))
    f = both((far[None] - 1.6).astype(np.float32), trim, 0.8)
    for x0 in (108, 164.6):
        slot = rod(b.x, b.y, 0 * b.z, (x0, -36, 0), (x0, -61, 0), 3.8, flat=False)
        f = cut(f, slot, 0.4)

    m["pad"].append(skin(b, f, 56000))
    for w in (1, -1):
        for x0 in STARS:
            c = Block((x0 - 14, -51, 12 if w > 0 else -26), (x0 + 14, -22, 26 if w > 0 else -12), 0.32)
            u, v, h = c.x - x0, c.y + 36.6, c.z * w
            q, a = np.hypot(u, v), np.arctan2(v, u)
            # six pointed knob, hollow in the middle, with the end of its screw showing
            f = both(q - 10.4 - 1.7 * np.cos(6 * (a - 0.42)), np.maximum(14.2 - h, h - 22 + 0.12 * q), 1.2)
            f = cut(f, np.maximum(q - 5.2, 19.6 - h), 0.5)
            f = np.minimum(f, both(q - 3.0, np.maximum(13 - h, h - 21), 0.5))
            m["knobs"].append(skin(c, f, 12000))


def butt(m):
    b = Block((-1, -132, -24), (53, 4, 24), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, BUTT)
    wide = 21.6 - 11 * (1 - np.sqrt(1 - np.clip((np.abs(y + 64.4) - 51) / 15.4, 0, 1) ** 2))
    one = smooth((-131, 28), (-110, 25.4), (-80, 23.4), (-40, 23.2), (-14, 25), (2, 29.4))(y)
    two = smooth((-131, 39), (-118, 36.4), (-100, 35), (-24, 35), (-8, 36.4), (2, 39.6))(y)
    # rubber pad, rounded over at the back
    f = both(both(d, az - wide + 3.4 * ramp(9, 0, x) ** 2, 3.4), x - one, 0.4)
    m["rubber"].append(skin(b, f, 28000))
    # two plastic plates in front of it, the front one slants in
    half = np.where(x < two, wide - 0.2, np.maximum(wide - 0.8 - np.clip(x - two, 0, 20) * 0.5, 8))
    f = both(both(d, (az - half) * 0.85, 0.5), one - 0.1 - x, 0.3)
    f = cut(f, np.maximum(np.abs(x - two) - 0.25, half - 0.8 - az), 0.1)
    f = cut(f, both(az - 5.4, 44 - x, 0.6), 0.4)
    m["poly"].append(skin(b, f, 30000))
    # dark slide plate and its thumb wheel
    b = Block((42, -102, -12), (59, -28, 12), 0.36)
    f = both(both(np.maximum(43 - b.x, b.x - 50.6), np.abs(b.y + 65) - 34.6, 0.4), np.abs(b.z) - 5.0, 0.4)
    wheel = both(flat(b, WHEEL), np.abs(b.z) - 9.0, 2.0)
    m["knobs"].append(skin(b, np.minimum(f, wheel), 12000))


FILES = {"body": (action, mount, chassis, bolt, small, hinge, barrel), "forend": (forend,), "grip": (grip,), "stock": (tube_end, frame, cheek, butt), "mag": (magazine,), "protector": (protector,)}

# taca1.py folder [file or part names]
if __name__ == "__main__":
    build("taca1", FILES, 1, sys.argv[1], sys.argv[2:])
