# a tikka t1x upr in .22: one piece speckled stock with a tall cheek, small steel action, 20 inch barrel.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import skin, tube
from sic import draw, flat, line, stud
from solid import Block, both, curve, cut, join, ramp, rod
from stock import smooth
from trg22 import build, wave

# ---- outlines traced off the side photo ----
STOCK = draw(np.vstack([curve([(36, -18.7), (100, -18.2), (190, -17.4), (201, -18.2), (212, -22.6), (218.4, -28.6), (220.4, -36), (222, -45), (226, -52), (232, -58), (238, -61.4), (244, -62.7), (251, -61.8), (259, -57), (269, -46.4), (280, -35.4), (291, -27.4), (302, -20), (312, -14.4), (321, -11), (331, -9.2), (345, -8.8)], 260, False),
                        [(494, -8.7)], curve([(498, -7.8), (504, -5.2), (509, -3.4), (515, -2.4), (525, -2)], 30, False),
                        curve([(788, -1.6), (793, -2.4), (797, -5), (801, -10.4), (804, -16), (804.8, -20.4), (802.8, -25), (797, -28.4), (788, -29.9)], 60, False), [(750, -32), (690, -35.2), (600, -40.3), (500, -46.8), (454, -50), (400, -53.3)],
                        curve([(340, -55.8), (328, -56), (319, -57.4), (311.4, -62), (307, -70), (304.4, -84), (303, -100), (302, -118), (301, -130), (298.8, -134.6), (293, -135.7), (272, -132.8), (256, -129.8), (246, -126.4), (238, -120), (230, -113), (221, -107.8), (211, -105.2), (198, -105), (160, -105.4), (127, -106.2), (116, -108), (109.6, -112.8), (106.6, -121), (103.4, -132), (98, -139.8), (89, -144), (76, -144.5)], 330, False), [(20, -144.8), (20, -18.9)]]), 0.1, 2)
PAD = draw([(66.4, -10), (66, -19), (64.8, -24), (65.6, -29.6), (70, -32.6), (99, -42.8), (107, -44.7), (165, -44.4), (173, -41), (188, -27), (191.4, -17), (192, -10)], [0.3, 1, 10, 4, 3, 8, 12, 6, 8, 12, 0.6, 0.3])
BUTT = draw(np.vstack([curve([(12, -20.6), (6, -21.6), (2.6, -25), (1, -33), (0.4, -50), (0.4, -80), (1.8, -104), (4, -124), (5.8, -135), (8.6, -140.8), (14, -142.4)], 110, False), [(30, -143.6), (42, -144.6), (42, -18.5), (26, -19)]]), 0.1, 2)
ACTION = draw([(321, -10), (330, -1.2), (371.6, -1.2), (371.6, 11.4), (493.6, 11.4), (493.6, 4), (497, 0.4), (504, -1), (522, -1.9), (512, -3.4), (500, -8.4), (494, -9), (494, -25), (321, -25)], [1, 1, 0.2, 0.4, 0.8, 3, 5, 8, 0.3, 2, 6, 1, 0.3, 0.3])
PORT = draw([(415.2, 14), (456.6, 14), (456.6, -3.6), (415.2, -3.6)], [0.2, 0.2, 3.6, 3.6])
SHROUD = draw([(320.6, -9.4), (332.6, 6.8), (357.6, 9.6), (371.4, 9.8), (371.4, -9), (330, -9.4)], [0.8, 2.4, 6, 0.3, 0.3, 0.3])
SAFETY = draw([(336.8, -4.8), (343, -3.4), (347.4, -0.6), (355.4, -2.6), (355.4, -4.2), (347, -3.8), (341, -5.8), (337.4, -5.9)], [0.8, 2, 1, 0.8, 0.8, 2, 2, 0.6])
GUARD = draw(np.vstack([curve([(402.8, -52.6), (398, -58.6), (392, -68), (386, -78), (380.4, -82.8), (372, -85.2), (360, -85.4), (350.4, -84.4), (343.4, -80.4), (339.4, -74), (338, -66), (336.6, -59), (333, -55.8)], 120, False), [(327, -55), (327, -51), (403, -49)]]), 0.1, 2)
HOLE = draw(curve([(349, -55.8), (344, -57.6), (341.7, -64), (342.2, -73), (345.8, -79), (352.4, -82), (362, -82.6), (373, -81.9), (380, -78.4), (385, -71), (387.2, -64), (385.6, -58), (380, -54.4), (364, -55)], 140), 0.1, 2)
TRIGGER = draw(np.vstack([curve([(356, -50), (353.4, -56.4), (350.4, -62), (349.3, -67.6), (350.2, -74), (352.4, -79.4)], 40, False), curve([(354, -78.6), (352, -72.6), (351.7, -66.6), (353.2, -61.4), (356.6, -56.6), (361, -50)], 40, False)]), 0.1, 2)
MAG = draw([(406.8, -48), (407, -54), (408.4, -61), (413.6, -67.3), (421, -66.8), (437.4, -64.6), (450.8, -58.6), (454.2, -53), (454.6, -48)], [0.3, 6, 8, 5, 10, 12, 4, 6, 0.3])
INSET = draw([(414, -52.6), (447.4, -51.6), (445, -55), (437.4, -60), (430, -60.8), (416, -61.4)], [1, 1, 2, 6, 6, 1.4])


# how far out the sides of the stock are, before its edges get rounded
def side(b):
    x, y = b.x, b.y
    half = smooth((20, 20.4), (60, 21.0), (120, 21.4), (190, 20.8), (215, 18.4), (243, 16.4), (270, 17.8), (300, 21.0), (330, 22.8), (400, 23.2), (520, 22.8), (700, 22.2), (765, 21.8), (786, 20.0), (798, 16.0), (806, 10.0))(x)
    # palm swell on the grip, a little waist above it
    half = half + 2.0 * np.exp(-((x - 280) / 22) ** 2 - ((y + 96) / 26) ** 2) - 1.4 * np.exp(-((x - 262) / 18) ** 2 - ((y + 60) / 14) ** 2)
    # a flat bevel runs along both top edges past the action
    top = line(x, [330, 494, 512, 800], [-8.8, -8.8, -2.4, -1.6])
    edge = line(x, [494, 512, 780, 800], [16.4, 13.6, 13.0, 12.4])
    ledge = edge + (top - y) * 0.9
    return np.where(x > 300, np.minimum(half, ledge + 14 * ramp(330, 300, x)), half)


# the stock is flat on its sides with big soft edges, except along the bevel up top
def rounded_side(b, d):
    x, y, half = b.x, b.y, side(b)
    soft = smooth((20, 9), (120, 11), (200, 13), (250, 15), (290, 15), (330, 13), (500, 12), (770, 12), (800, 17), (806, 17))(x)
    much = 0.44 * (1 - ramp(-34, -18, y) * ramp(296, 330, x))
    t = np.clip(-d / soft, 0, 1)
    return half * (1 - much * (1 - np.sqrt(1 - (1 - t) ** 2)))


def stock(m):
    b = Block((28, -147, -26), (807, 0, 26), 0.62)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, STOCK)
    f = both(d, (az - rounded_side(b, d)) * 0.8, 1.6)
    f = both(f, seam(y) - x, 0.3)
    # notch for the cheek pad, with a thin gap around it
    f = cut(f, flat(b, PAD) - 0.4, 0.5)
    # channel for the barrel, bed for the action, slot for the handle, holes through the bottom
    f = cut(f, np.maximum(np.hypot(y, b.z) - 10.0, 490 - x), 0.4)
    f = cut(f, np.maximum(np.maximum(az - 15.4, -26 - y), np.maximum(321 - x, x - 494.4)), 0.4)
    f = cut(f, both(np.maximum(357.6 - x, x - 371.4), np.maximum(-24 - y, 6 - b.z), 2.4), 0.8)
    f = cut(f, both(np.maximum(405.6 - x, x - 455.8), az - 12.4, 1.6), 0.4)
    f = cut(f, np.maximum(np.maximum(343 - x, x - 401), az - 8.6), 0.4)
    f = cut(f, np.maximum(np.hypot(x - 131.4, y + 60.6) - 8, 17.4 - b.z), 0.4)
    m["flecked"].append(skin(b, f, 170000))


# where the stock ends and the butt spacers start, a slow curve
seam = lambda y: smooth((-146, 40.4), (-125, 36.4), (-100, 33.4), (-70, 31.8), (-45, 32.2), (-28, 34), (-17, 36.6))(y)


def cheek(m):
    b = Block((62, -47, -25), (195, -14, 25), 0.45)
    d = flat(b, STOCK)
    f = both(np.maximum(d - 0.4, flat(b, PAD)), (np.abs(b.z) - rounded_side(b, d) - 0.5) * 0.8, 1.6)
    # a core that reaches under the stock's edge so no light gets through the gap
    f = np.minimum(f, both(np.maximum(d + 2, flat(b, PAD) - 0.7), np.abs(b.z) - 14))
    m["pad"].append(skin(b, f, 32000))
    # seven sided thumb knob that holds it
    b = Block((118, -74, 16), (145, -47, 30), 0.28)
    u, v = b.x - 131.4, b.y + 60.6
    q, a = np.hypot(u, v), np.arctan2(v, u)
    f = both(q - 10.7 - 0.9 * np.cos(7 * (a - 1.2)), np.maximum(20 - b.z, b.z - 27.6), 1.2)
    f = cut(f, np.maximum(np.abs(q - 7.4) - 0.5, 26.8 - b.z), 0.3)
    f = np.minimum(f, both(q - 6, np.maximum(17 - b.z, b.z - 22)))
    m["knobs"].append(skin(b, f, 14000))


def butt(m):
    b = Block((-1, -147, -24), (43, -16, 24), 0.42)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, BUTT)
    wide = 20.6 - 10 * (1 - np.sqrt(1 - np.clip((np.abs(y + 81.6) - 50) / 14.4, 0, 1) ** 2))
    one = smooth((-146, 31), (-125, 26.4), (-100, 23), (-70, 21.4), (-45, 21.4), (-28, 23.6), (-17, 27))(y)
    last = seam(y) + 0.1
    f = both(both(d, az - wide + 3 * ramp(9, 0, x) ** 2, 3), x - one, 0.4)
    m["rubber"].append(skin(b, f, 28000))
    # smooth black spacers, with the lines where they stack
    f = both(both(d, az - wide, 1.2), np.maximum(one - 0.1 - x, x - last), 0.3)
    for s in (0.46, 0.60):
        f = cut(f, np.maximum(np.abs(x - one - (last - one) * s) - 0.22, np.minimum(wide - az, -d) - 0.7), 0.1)
    m["poly"].append(skin(b, f, 24000))


def studs(m):
    # sling studs: a round foot and a flat tab with a hole through it
    for x0, y0 in ((67.6, -144.4), (692.4, -35.1), (755.6, -31.8)):
        b = Block((x0 - 6, y0 - 10.4, -6), (x0 + 6, y0 + 2, 6), 0.24)
        x, y = b.x - x0, b.y - y0
        f = both(both(np.abs(x) - 4.1, np.maximum(y, -8.8 - y), 1.6), np.abs(b.z) - 2.7, 0.8)
        f = join(f, both(np.hypot(x, b.z) - 4.6, np.abs(y + 0.2) - 1.0, 0.4), 0.4)
        f = cut(f, np.hypot(x, y + 5.8) - 2.2, 0.7)
        m["studs"].append(skin(b, f, 6000))


def action(m):
    b = Block((319, -26, -17), (523, 13, 17), 0.4)
    x, y, az = b.x, b.y, np.abs(b.z)
    # flat sides, slanted shoulders, then the grooved strip on top that mounts clamp onto
    half = line(y, [-26, -1.3, 9.4, 9.6, 10.3, 10.9, 11.4], [15.0, 15.0, 9.6, 7.8, 7.8, 9.0, 9.0])

    f = both(flat(b, ACTION), (az - half) * 0.85, 0.25)
    # flat groove along the top, tunnel for the bolt, the opening on the right
    f = cut(f, np.maximum(az - 3.4, 10.7 - y), 0.15)
    f = cut(f, np.maximum(np.hypot(y, b.z) - 8.4, x - 462), 0.3)
    f = cut(f, np.maximum(flat(b, PORT), -b.z - 4.4), 0.4)
    # room for the shroud at the back, a hole up from the magazine
    f = cut(f, np.maximum(np.maximum(az - 11.4, -7.4 - y), x - 372), 0.3)
    f = cut(f, both(np.maximum(np.maximum(409 - x, x - 453), y + 2), az - 6, 1), 0.3)
    f = cut(f, np.maximum(np.hypot(x - 461, y + 2.2) - 1.5, 13 - az), 0.2)
    # slot on the left for the bolt catch
    f = cut(f, np.maximum(rod(x, y, 0 * b.z, (389, -3.6, 0), (408, -3.6, 0), 3.2, flat=False), b.z + 13.4), 0.3)
    m["action"].append(skin(b, f, 70000))
    b = Block((384, -9, -18), (413, 2, -12), 0.26)
    f = both(rod(b.x, b.y, 0 * b.z, (389, -3.6, 0), (408, -3.6, 0), 2.8, flat=False), np.maximum(-16.4 - b.z, b.z + 12.8), 0.5)
    f = cut(f, np.maximum(np.maximum(wave(b.x - 389, 1.6) - 0.35, b.x - 395.6), b.z + 15.8), 0.1)
    m["knobs"].append(skin(b, f, 6000))


def bolt(m):
    # bright bolt with a slot in its side
    b = Block((364, -9, -9), (464, 9, 9), 0.36)
    f = both(np.hypot(b.y, b.z) - 8.0, np.maximum(365 - b.x, b.x - 462), 0.3)
    f = cut(f, both(np.maximum(433 - b.x, b.x - 455), np.maximum(np.abs(b.y + 2.4) - 1.5, 4 - b.z), 0.5), 0.2)
    m["stainless"].append(skin(b, f, 18000))
    # black shroud: flat top and shoulders, the back slants down
    b = Block((319, -11, -14), (373, 11, 14), 0.32)
    x, y, az = b.x, b.y, np.abs(b.z)
    f = both(flat(b, SHROUD), az - np.minimum(line(y, [-9, -1, 3, 10], [11.2, 11.2, 10.6, 6.4]), 5.4 + (x - 320) * 0.7), 0.6)
    f = cut(f, both(np.maximum(357.8 - x, y - 7.2), 3 - b.z, 0.6), 0.3)
    m["shroud"].append(skin(b, f, 20000))
    # wing shaped safety with fine ribs along its top
    b = Block((335, -7, 9), (357, 1, 17), 0.24)
    f = both(flat(b, SAFETY), np.maximum(b.z - 15.4, 10 - b.z), 0.5)
    f = cut(f, np.maximum(np.maximum(wave(b.x, 1.3) - 0.3, b.x - 354.6), np.maximum(343.4 - b.x, 14.8 - b.z)), 0.1)
    m["steel"].append(skin(b, f, 7000))
    # handle: a square root, a faceted stem and a ball that's hollow at the end
    b = Block((350, -47, 4), (375, 9, 50), 0.36)
    x, y, z = b.x, b.y, b.z
    f = both(both(np.abs(x - 364.6) - 6.3, np.maximum(y - 6.8, -3.6 - y), 0.6), np.maximum(5 - z, z - 15.0 + np.clip(y, 0, 9) * 0.5), 0.6)
    out = smooth((-40, 38), (-28, 31.5), (-20, 26.6), (-12, 21.6), (-4, 16.4), (4, 14))(y)
    w = smooth((-34, 8.4), (-28, 6.6), (-24, 4.6), (-20, 3.7), (-13, 4.1), (-6, 5.2), (0, 5.8))(y)
    mid = line(y, [-30, -4], [363, 364.6])
    stem = np.maximum(np.maximum(np.abs(x - mid) - w, np.abs(z - out + 2.4) * 0.86 - 3.6), (np.abs(x - mid) + np.abs(z - out + 2.4) * 0.86 - w - 1.9) * 0.76)
    f = join(f, both(stem, np.maximum(y - 0.4, -30 - y), 0.6), 0.8)
    a, d = np.array([363, -34.8, 35.4]), np.array([-0.4, -5.8, 7.4])
    d = d / np.linalg.norm(d)
    s = (x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]
    off = np.sqrt(np.maximum((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2 - s ** 2, 0))
    f = join(f, both(np.hypot(off, s) - 9.2, s - 7.0, 0.6), 4)
    f = cut(f, np.maximum(off - 4.7, 1 - s), 0.4)
    m["handle"].append(skin(b, f, 24000))


def guard(m):
    b = Block((325, -87, -13), (405, -47, 13), 0.4)
    x, y, az = b.x, b.y, np.abs(b.z)
    f = both(cut(flat(b, GUARD), flat(b, HOLE), 0.8), az - line(y, [-86, -70, -57, -54], [7.6, 7.6, 9.6, 10.4]), 1.2)
    m["guard"].append(skin(b, f, 26000))
    b = Block((347, -81, -4), (363, -49, 4), 0.22)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.0, 0.8), 9000))
    # the housing between the action and the guard, and the sleeve the magazine slides into
    b = Block((342, -55, -13), (457, -22, 13), 0.5)
    x, y, az = b.x, b.y, np.abs(b.z)
    f = both(both(np.maximum(344 - x, x - 400), np.maximum(y + 24, -52.6 - y), 0.5), az - 7.6, 0.6)
    well = both(both(np.maximum(400 - x, x - 455.4), np.maximum(y + 24, -49.4 + (x - 406) * 0.06 - y), 0.5), az - 12.0, 0.8)
    f = np.minimum(f, cut(well, both(np.maximum(407 - x, x - 454), az - 10.6, 0.6), 0.2))
    m["knobs"].append(skin(b, f, 14000))


def barrel(m):
    x = np.array([462, 494, 528, 545, 570, 760, 945.6, 946, 946.4])
    r = np.array([9.4, 9.4, 9.4, 9.15, 8.85, 8.8, 8.85, 8.6, 8.2])
    m["barrel"].append(tube(np.column_stack([x, 0 * x, 0 * x]), r, 144))
    b = Block((945, -8, -8), (959, 8, 8), 0.22)
    q, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    thread = np.abs((b.x / 1.27 + a / (2 * np.pi)) % 1 - 0.5) * 2
    f = both(q - 6.3 + 0.6 * thread, np.maximum(945.4 - b.x, b.x - 958), 0.4)
    m["steel"].append(skin(b, cut(f, q - 2.9, 0.4), 20000))
    b = Block((950, -4, -4), (957, 4, 4), 0.25)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 3.0, np.abs(b.x - 953) - 1.6), 800))


def protector(m):
    # plain cap over the threads
    b = Block((945, -10, -10), (961, 10, 10), 0.24)
    q = np.hypot(b.y, b.z)
    f = both(q - line(b.x, [946.2, 946.7, 958.6, 959.6, 960], [8.4, 8.85, 8.85, 8.3, 7.6]), np.maximum(946.3 - b.x, b.x - 960), 0.25)
    m["steel"].append(skin(b, cut(f, q - np.where(b.x > 958.4, 3.8, 6.4), 0.3), 20000))


def magazine(m):
    # plastic base with a ribbed panel on both sides, and the box above it
    b = Block((405, -69, -14), (456, -13, 14), 0.36)
    x, y, az, d = b.x, b.y, np.abs(b.z), flat(b, INSET)
    f = both(flat(b, MAG), az - 11.4 + 1.0 * ramp(0.6, -0.4, d), 1.4)
    f = cut(f, np.maximum(np.maximum(wave(y + 57.4, 1.5) - 0.32, d + 0.9), 9.4 - az), 0.1)
    m["poly"].append(skin(b, f, 32000))
    f = both(both(np.maximum(409 - x, x - 452), np.maximum(y + 14, -49 - y), 1), az - 8.2, 1)
    m["magazine"].append(skin(b, f, 9000))


FILES = {"body": (action, bolt, guard, barrel), "stock": (stock, cheek, butt, studs), "mag": (magazine,), "protector": (protector,)}

# t1x.py folder [file or part names]
if __name__ == "__main__":
    build("t1x", FILES, 1, sys.argv[1], sys.argv[2:])
