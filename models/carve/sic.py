# a seekins sic in flat dark earth: folding skeleton stock, long m-lok front, carbon wrapped barrel.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np
from scipy import ndimage

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, cut, join, ramp, rod, rounded



# an outline on its own little sheet, as how far each spot is from its edge, 14 mm at most. only looks near each edge so it's quick
class Shape:
    def __init__(self, pts, step=0.25, reach=14):
        p = np.asarray(pts, float)
        low = p.min(axis=0) - 6
        self.sheet = Sheet(low, p.max(axis=0) + 6, step)
        far, odd = np.full(self.sheet.shape, reach ** 2, np.float32), np.zeros(self.sheet.shape, bool)
        for a, c in zip(p, np.roll(p, -1, axis=0)):
            d = c - a
            i0, j0 = np.maximum((np.minimum(a, c) - reach - low) / step, 0).astype(int)
            i1, j1 = ((np.maximum(a, c) + reach - low) / step).astype(int) + 2
            u, v = self.sheet.a[i0:i1, j0:j1] - a[0], self.sheet.b[i0:i1, j0:j1] - a[1]
            k = np.clip((u * d[0] + v * d[1]) / max(d @ d, 1e-12), 0, 1)
            far[i0:i1, j0:j1] = np.minimum(far[i0:i1, j0:j1], (u - k * d[0]) ** 2 + (v - k * d[1]) ** 2)
            if a[1] != c[1]:
                j = np.where((a[1] > self.sheet.b[0]) != (c[1] > self.sheet.b[0]))[0]
                odd[:, j] ^= self.sheet.a[:, j] < d[0] * (self.sheet.b[:, j] - a[1]) / d[1] + a[0]
        self.field = np.where(odd, -1, 1) * np.sqrt(far)


flat = lambda b, shape: shape.sheet.read(shape.field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
draw = lambda pts, r=1.0, n=8: Shape(rounded(pts, r, n))
pair = lambda p: glue(p, mirror(p, 2))
line = lambda x, a, b: np.interp(x, a, b).astype(np.float32)

# ---- outlines traced off the side photo ----
STOCK = draw([(64, -30), (72, -16), (124.5, -16), (124.5, -9), (168, -9), (178, -12.7), (251, -12.7), (251, -41), (217, -41), (207, -44.4), (165, -81), (157.6, -88), (157, -96), (161, -101.4), (171, -104.6), (171, -109), (64, -109)],
             [1, 2, 0.4, 0.6, 14, 14, 0.4, 0.4, 14, 14, 10, 8, 8, 8, 3, 0.6, 0.6])
HOLES = [draw(p, r) for p, r in (
    ([(126.4, -19.5), (138, -19.5), (152, -34), (155.2, -53), (141, -78), (131, -78), (131, -66), (123, -66), (123, -40)], [2, 3, 4, 6, 1.5, 3, 2.5, 3, 20]),
    ([(153, -19.5), (187, -19.5), (169, -39.6)], [3, 3, 1.6]),
    ([(201, -19.5), (225.6, -19.5), (225, -26.4), (186, -56.4), (172.6, -42)], [1.5, 5, 6, 1.4, 1.6]),
    ([(166, -51), (171.4, -51), (178.4, -61), (170, -69.4), (164, -61)], [3, 3, 2, 3, 5]),
    ([(96.6, -83.5), (135.4, -83.5), (135.4, -92), (99, -102)], [1, 4, 4, 3]))]
# the parts of the frame that are milled thinner
WEB = draw([(150, -34), (165, -48), (179, -62), (158, -80), (139, -80), (155, -54)], 2)
SCOOP = draw([(86, -83.4), (146, -83.4), (143.4, -92), (147, -105.6), (88.6, -106)], [3, 4, 3, 4, 3])
TRUSS = draw([(136, -17), (300, -17), (300, -130), (150, -130), (150, -82), (136, -80)], 2)

BODY = draw([(251, -12.7), (318, -12.7), (335, -4.6), (346.6, 8.6), (381, 14.6), (381, 22), (578, 22), (578, -33.4), (528, -33.4), (525, -37), (525, -67.5), (486, -67.5), (470.6, -60), (420, -60), (409, -70.6), (404, -73.4), (392, -75.4),
             (386, -85), (378, -91), (369, -93), (360, -91.8), (347, -86.4), (336, -83), (324.5, -84), (324.5, -52.5), (290, -52.5), (288.6, -48.4), (284.6, -44.2), (279.4, -41.6), (272, -41), (251, -41)],
            [0.4, 12, 8, 6, 4, 0.2, 0.2, 0.2, 2, 2, 2, 6, 6, 3, 2, 4, 3, 12, 12, 14, 14, 20, 10, 1, 1, 1, 6, 8, 8, 8, 0.4])
GUARD = draw([(353, -55), (386, -55), (391.4, -72), (384, -86), (369, -90), (350, -81), (342, -70)], [10, 9, 14, 12, 16, 14, 12])
# where the receiver sits on top of the chassis
UPPER = draw([(316, -13.4), (343, -7.6), (343, -14), (328, -25), (340, -42.6), (394.6, -42.6), (407.4, -30.2), (580, -30.2), (580, 38), (300, 38)], [1, 0.6, 2, 4, 1, 1, 1, 0.2, 0.2, 0.2])
THUMB = draw([(279, -40), (302, -18.6), (319, -16.4), (343.6, -8), (360, -8), (360, -43), (300, -43), (292, -52)], [2, 14, 14, 2, 1, 1, 2, 1])
PORT = draw([(410.6, 12.6), (509, 12.6), (509, -5.6), (414, -6.6), (408, 8)], [2.4, 3.4, 7, 4, 3])
POCKET = draw([(401.6, 0.8), (406.6, 14.4), (510, 14.4), (517.4, 7.4), (511.6, 0.8)], [0.6, 0.6, 0.6, 0.6, 0.6])
WINDOW = [draw([(599.7 + 30.62 * i, 7.4), (608.4 + 30.62 * i, 14.8), (628.6 + 30.62 * i, 14.8), (628.2 + 30.62 * i, 11.6), (619.6 + 30.62 * i, 5.4), (599.7 + 30.62 * i, 5.4)], [1, 1, 1.4, 1.4, 2, 2], 5) for i in range(12)]
GRIP = draw([(290, -52.8), (324.2, -52.8), (324.2, -84), (325.6, -88), (323.8, -97), (326.8, -104), (324.2, -113), (327.6, -124.6), (324.6, -136), (328.8, -146), (328.6, -154), (314, -156.6), (275.4, -156.6), (276.6, -138), (274.8, -116), (276, -101), (285.4, -68)],
            [2, 5, 1, 3, 8, 3, 9, 3, 9, 6, 4, 14, 4, 30, 30, 30, 26])
ROUGH = draw([(268, -98), (281, -84.6), (290, -79.4), (302, -79.6), (321, -88.4), (336, -100), (336, -154), (268, -154)], [2, 8, 8, 14, 4, 2, 2, 2])
TRIGGER = draw([(372, -53), (372, -55.6), (358.6, -57), (354.6, -62), (354, -79), (355.6, -81.6), (353.6, -82.4), (352, -79), (352.6, -61), (357, -53)], [0.4, 1, 4, 6, 1, 0.5, 0.8, 1, 6, 4])
PLATE = draw([(-9.8, -12.6), (9.8, -12.6), (9.8, -5), (3.8, 16.4), (-3.8, 16.4), (-9.8, -5)], [3.4, 3.4, 8, 3.4, 3.4, 8])
CHEEK = draw([(56, 15.4), (209, 16), (210, 12), (150, 1.6), (138, -1.4), (134, -8), (123, -8), (120, -12), (74, -12), (57, 1.6), (51.4, 8)], [4, 1.5, 1.5, 20, 6, 1, 2, 2, 6, 4, 4])


# a dark screw or pin set in a side: six cornered hole in the middle if it has one
def stud(at, r, way, hole=2.0, tall=1.6):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 - 3), (x0 + r + 1, y0 + r + 1, z0 + 2), 0.24)
    u, v, h = b.x - x0, b.y - y0, (b.z - z0) * way
    q, a = np.hypot(u, v), np.arctan2(v, u)
    f = both(q - r, np.abs(h) - tall, 0.6)
    if hole:
        f = cut(f, np.maximum(q * np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - hole, tall - 1.8 - h), 0.15)
    return skin(b, f, 1500)


# rail teeth along the top, shared by the receiver and the front half
def rail(b, x0, x1):
    az, top = np.abs(b.z), 25.5
    r = both(both(b.y - top, az - line(b.y - top, [-14, -5.4, -4.2, -2.2, 0], [9.0, 8.0, 10.6, 10.6, 8.4]), 0.25), np.maximum(x0 - b.x, b.x - x1), 0.4)
    r = np.maximum(r, 12 - b.y)
    gap = 2.62 - np.abs((b.x - 961.4 + 5.004) % 10.007 - 5.004)
    return cut(r, np.maximum(np.maximum(gap, b.x - 964.2), top - 3.0 - b.y), 0.2)


def body_half(b):
    x, y = b.x, b.y
    # the receiver: slanted shoulders, then a flat side with a step out at the bottom that climbs near the front
    slant = 13.4 + (14.6 - y) * 0.52
    climb = line(x, [511, 530, 548], [-12.2, 4.4, 12])
    side = np.minimum(slant, 20.6 + np.clip((climb - y) * 0.8, 0, 2.4))
    side = np.where(y > 14.6, 12.0, side)
    # under it: slants in over the trigger, opens up again into the magazine well
    trap = 23 - np.clip(np.minimum((-30.6 - y) * 0.75, (x - line(y, [-43, -31], [334, 350])) * 0.86), 0, 10)
    edge = line(y, [-78, -70, -58, -50, -43, -31], [398, 395, 388, 381, 378, 366])
    well = 13 + np.clip((x - edge) * 0.86, 0, 10)
    low = np.maximum(np.where(y > -43, trap, 13), well)
    low = np.minimum(low, line(y, [-93, -86, -72, -58, -42], [7.4, 8.4, 11, 13.6, 30]) + np.clip((x - 387) * 0.86, 0, 12))
    half = np.where(y > -30.6, side, low)
    # the arm behind it, with a scoop for the thumb
    start = line(y, [-43, -34, -26, -14, -7], [334, 330, 328, 343, 343])
    arm = 14.4 - np.clip(-flat(b, THUMB) * 0.75, 0, 3.0)
    back = np.maximum(half - np.clip((start - x) * 0.8, 0, 14), arm)
    return np.where(y < -43, half, np.where(x < start, np.minimum(back, np.maximum(half, 14.4)), half))


def frame(b):
    az, y = np.abs(b.z), b.y
    f = both(both(flat(b, BODY), (az - body_half(b)) * 0.8, 0.5), b.x - np.where(y > 2.6, 578, 528.4), 0.3)
    # square tunnel for the magazine and a round one for the bolt
    f = cut(f, both(both(np.maximum(409.6 - b.x, b.x - 514.6), az - 18.4, 2), y + 24, 1), 0.5)
    f = cut(f, np.maximum(np.hypot(y, b.z) - 11.9, np.maximum(330 - b.x, b.x - 515)), 0.3)
    f = cut(f, flat(b, GUARD), 1.2)
    # clearance around the safety
    f = cut(f, np.maximum(np.hypot(b.x - 334.4, y + 34) - 6.2, 11.4 - az), 0.4)
    # a flat panel in the slanted shoulder on both sides, with the opening in the right one
    f = cut(f, np.maximum(flat(b, POCKET), 15.8 - az), 0.4)
    f = cut(f, np.maximum(flat(b, PORT), -b.z), 0.6)
    # room for the handle to swing
    f = cut(f, np.maximum(both(np.maximum(330 - b.x, b.x - 375.4), -2.0 - y, 2), 0.5 - b.z), 0.5)
    # long slot on the left
    f = cut(f, np.maximum(rod(b.x, y, 0 * b.z, (356.8, -2, 0), (378.2, -2, 0), 2.6, flat=False), 16.6 + b.z), 0.3)
    return f


def receiver(m):
    b = Block((314, -44, -25), (580, 27, 25), 0.6)
    f = np.minimum(frame(b), rail(b, 381.2, 578))
    f = both(f, flat(b, UPPER) + 0.12, 0.35)
    m["coated"].append(skin(b, f, 100000))


def chassis(m):
    b = Block((249, -95, -25), (530, -6, 25), 0.6)
    f = both(frame(b), 0.12 - flat(b, UPPER), 0.35)
    az = np.abs(b.z)
    # sawteeth down both front corners of the magazine well
    corner = (b.x - 525) * 0.5 + (az - 23) * 0.866 + 1.5
    f = both(f, corner, 0.3)
    f = cut(f, np.maximum(-corner - 0.9, np.abs((b.y / 2.0) % 1 - 0.5) * 2.0 - 0.45) + 9 * (np.abs(b.y + 52) > 14), 0.1)
    # small cross pin over the magazine catch, and a tongue the grip slides over
    f = cut(f, np.maximum(np.hypot(b.x - 403.6, b.y + 68) - 1.6, 12 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - 306.2, b.y + 24) - 1.2, 8 - az), 0.2)
    f = join(f, both(both(np.abs(b.x - 306) - 10, np.maximum(b.y + 50, -72 - b.y), 1), az - 7, 1), 0.5)
    # hinge: a slot with a grooved button on the left, the pin barrel on the right
    f = cut(f, np.maximum(both(np.abs(b.x - 258.6) - 6.0, np.abs(b.y + 27) - 8.8, 2.4), b.z + 11.6), 0.3)
    f = join(f, both(np.hypot(b.x - 252.6, b.z - 12.4) - 4.4, np.abs(b.y + 26.8) - 13.8, 0.6), 0.6)
    f = join(f, both(both(np.abs(b.x - 258) - 6.0, np.abs(b.y + 26.8) - 8.2, 0.6), np.abs(b.z - 12) - 4.6, 0.6), 0.3)
    m["coated"].append(skin(b, f, 78000))
    c = Block((251, -38, -17), (267, -16, -8), 0.3)
    f = both(both(np.abs(c.x - 258.6) - 5.4, np.abs(c.y + 27) - 8.2, 2), -14.8 - c.z, 0.8)
    f = cut(f, np.maximum(np.abs((c.y / 3.9) % 1 - 0.5) * 3.9 - 0.7, c.z + 13.8), 0.3)
    m["knobs"].append(skin(c, both(f, c.z + 9, 0.2), 5000))
    m["knobs"].append(stud((275, -25.6, -13.4), 4.6, -1, 0))


def forend(m):
    b = Block((527, -35, -26), (978, 27, 26), 0.6)
    x, y, az = b.x, b.y, np.abs(b.z)
    # one long extrusion: slanted shoulders, flat sides, and a dovetail lip along the bottom
    out = line(x, [545.4, 552.4], [23, 24.6])
    half = line(y, [-33.4, -30.2, -29.2, -24.8, 60], [19.2, 19.2, 16.4, 24.6, 24.6])
    # the dovetail stops short of the front end
    half = half + (np.maximum(half, line(y, [-33.4, -24.8], [19.6, 24.6])) - half) * ramp(963, 966, x)
    half = np.minimum(np.minimum(half, out), np.minimum(21.9 + (2.8 - y) * 0.62, 12.2 + (17.2 - y) * 0.675))
    half = np.where(y > 17.2, 12.2, half)
    d = np.maximum(np.maximum(y - 22, -33.4 - y), np.where(y > 2.6, 578.2, 528.8) - x)
    nose = np.maximum(x - 975.6 + 0.02 * np.maximum(y, 0), (x - 970) * 0.848 + (-33.4 - y) * 0.53)
    f = both(both(d, (az - half) * 0.82, 0.45), nose, 0.6)
    f = both(f, (x - 975.6) * 0.7071 + (az - half) * 0.6 + 1.2, 0.3)
    # hollow inside
    inner = np.minimum(half - 3.4, 21.0)
    f = cut(f, np.maximum(both((az - inner) * 0.82, np.maximum(y - 15.4, -26.4 - y), 1), 533 - x), 0.5)
    f = join(f, rail(b, 578.4, 974.6), 0.2)
    # slots down both sides and the bottom, slanted windows in the shoulders
    mlok = lambda v: both(np.abs((x - 591.2 + 20) % 40 - 20) - 16.0, np.abs(v) - 3.6, 2.6)
    f = cut(f, np.maximum(np.maximum(mlok(y + 15.7), 12 - az), 570 - x), 0.35)
    f = cut(f, np.maximum(np.maximum(mlok(b.z), y + 20), 566 - x), 0.35)
    windows = np.min([flat(b, w) for w in WINDOW], axis=0)
    f = cut(f, np.maximum(windows, 7 - az), 0.35)
    # seats for the screws, every other one empty
    seat = np.hypot((x - 611 + 20) % 40 - 20, y + 4.0)
    f = cut(f, np.maximum(np.maximum(seat - 5.2, np.maximum(21.6 - az, -9.6 - y)), np.maximum(600 - x, x - 942)), 0.3)
    f = cut(f, np.maximum(np.hypot(x - 559, y + 22) - 2.5, 14 - az), 0.2)
    f = cut(f, np.maximum(np.hypot(x - 556, y + 6.6) - 5.1, 23.2 - az), 0.2)
    # two rows of holes under it
    holes = np.hypot((x - 601 + 15) % 30.05 - 15, az - 13.3) - 2.7
    f = cut(f, np.maximum(np.maximum(holes, y + 24), np.maximum(590 - x, x - 945)), 0.25)
    m["coated"].append(skin(b, f, 156000))
    # the screws in the sides and the bottom
    for w in (1, -1):
        for i in range(5):
            m["screws"].append(stud((611 + 80 * i, -4.0, 22.6 * w), 4.9, w))
        m["screws"].append(stud((556, -6.6, 23.4 * w), 4.9, w))
        m["knobs"].append(stud((537, -4.0, 21.8 * w), 4.1, w, 0))
        m["knobs"].append(stud((517.6, -25.8, 21.6 * w), 3.8, w, 1.4))
        m["knobs"].append(stud((388.6, -36.8, 21.4 * w), 3.7, w, 1.4))
    turn = lambda p: {**p, "pos": p["pos"][:, [0, 2, 1]], "nor": p["nor"][:, [0, 2, 1]], "tri": np.asarray(p["tri"])[:, ::-1]}
    for x0, z0, r, hole in ((534.6, 9.8, 4.6, 2), (534.6, -9.8, 4.6, 2), (572.6, 9.8, 4.6, 2), (572.6, -9.8, 4.6, 2), (534, 0, 3.9, 0)):
        m["screws" if hole else "knobs"].append(turn(stud((x0, z0, -32.2), r, -1, hole)))


def bolt(m):
    # bright bolt with wide twisted grooves down to a black core
    b = Block((370, -12.5, -12.5), (516, 12.5, 12.5), 0.45)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 11.3, np.maximum(374 - b.x, b.x - 497), 0.5)
    twist = np.abs(((b.x + a * 13.0) * 1.0 / 18.9 + 0.22) % 1 - 0.5) * 18.9 * 0.7
    f = cut(f, np.maximum(np.maximum(twist - 2.5, 8.7 - r), np.maximum(398 - b.x, b.x - 493)), 0.3)
    m["stainless"].append(skin(b, f, 28000))
    m["knobs"].append(tube(np.array([(390, 0, 0), (500, 0, 0)]), 9.0, 96))
    b = Block((495, -12, -12), (516, 12, 12), 0.3)
    f = both(np.hypot(b.y, b.z) - 10.4, np.maximum(497.2 - b.x, b.x - 514), 0.4)
    f = cut(f, np.maximum(both(np.abs(b.x - 505.6) - 3, np.abs(b.y - 4) - 3, 0.5), 5 - b.z), 0.3)
    m["knobs"].append(skin(b, f, 9000))
    # the shroud at its back end
    b = Block((334, -12, -12), (378, 12, 16), 0.36)
    r = np.hypot(b.y, b.z)
    f = both(r - line(b.x, [335.6, 338, 341, 347, 349, 378], [5.4, 7.6, 8.6, 9.0, 10.4, 10.4]), np.maximum(335.8 - b.x, b.x - 376), 0.6)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 348.6) - 0.5, 9.0 - r), -b.z), 0.15)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 363) - 0.4, 9.8 - r), -b.z), 0.1)
    m["steel"].append(skin(b, f, 16000))
    # handle: a bent stem that swells into a hollow ended knob
    b = Block((350, -68, 4), (379, 11, 48), 0.36)
    way = [((369.4, 1, 12), 5.6), ((369.6, -7, 20), 5.0), ((368.6, -19, 25), 5.0), ((366.4, -33, 28.4), 5.3), ((364, -46, 33), 7.2), ((361.8, -58.6, 38), 8.2)]
    f = None
    for (p, ra), (q, rb) in zip(way[:-1], way[1:]):
        one = rod(b.x, b.y, b.z, p, q, ra, rb, flat=False)
        f = one if f is None else join(f, one, 1.2)
    f = join(f, both(both(np.abs(b.x - 369.4) - 5.8, np.abs(b.y - 1.4) - 6.4, 1.6), np.maximum(4.5 - b.z, b.z - 15), 1), 1.5)
    d = np.array([-2.2, -12.6, 5.0]) / np.linalg.norm([2.2, 12.6, 5.0])
    along = (b.x - 361.8) * d[0] + (b.y + 58.6) * d[1] + (b.z - 38) * d[2]
    across = np.sqrt(np.maximum((b.x - 361.8) ** 2 + (b.y + 58.6) ** 2 + (b.z - 38) ** 2 - along ** 2, 0))
    f = both(f, along - 3.0, 1.0)
    f = cut(f, np.maximum(across - 5.9, -5 - along), 0.6)
    ring = np.abs((along / 1.9) % 1 - 0.5) * 1.9 - 0.3
    f = cut(f, np.maximum(np.maximum(ring, 7.5 - across), np.maximum(-13 - along, along + 3)), 0.15)
    m["handle"].append(skin(b, f, 26000))


def small(m):
    # safety levers, one per side
    b = Block((301, -42, 9), (342, -26, 25), 0.32)
    f = both(np.hypot(b.x - 334.4, b.y + 34) - 5.3, np.maximum(b.z - 24.0, 10 - b.z), 0.8)
    lever = rod(b.x, b.y, 0 * b.z, (332, -34, 0), (307.4, -32.6, 0), 4.2, 1.7, flat=False)
    lever = both(lever, np.maximum(b.z - 22.0 + (334 - b.x) * 0.14, 13.0 - b.z), 0.8)
    f = join(f, lever, 0.8)
    f = cut(f, np.maximum(np.abs(b.x - 325) - 0.8, 19.6 - b.z), 0.3)
    f = cut(f, np.maximum(np.hypot(b.x - 334.4, b.y + 34) - 2.4, 21.8 - b.z), 0.2)
    m["knobs"].append(pair(skin(b, f, 9000)))
    # grooved catch in the slot on the left
    b = Block((353, -6, -21), (382, 2, -14), 0.28)
    f = both(rod(b.x, b.y, 0 * b.z, (356.8, -2, 0), (378.2, -2, 0), 2.2, flat=False), np.maximum(-20.0 - b.z, b.z + 15), 0.4)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x / 2.0) % 1 - 0.5) * 2.0 - 0.4, b.x - 373), b.z + 19.3), 0.1)
    m["steel"].append(skin(b, f, 5000))
    # trigger, and the magazine catch in front of the guard
    b = Block((350, -84, -5), (374, -51, 5), 0.3)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.6, 0.7), 7000))
    b = Block((380, -98, -19), (403, -70, 19), 0.35)
    way = rod(b.x, b.y, 0 * b.z, (397, -74, 0), (386.6, -93.4, 0), 3.4, 3.6, flat=False)
    f = both(way, np.abs(b.z) - line(b.y, [-96, -90, -84, -74], [17.6, 17.6, 14, 8]), 1.2)
    m["hard"].append(skin(b, f, 9000))


def barrel(m):
    # carbon sleeve from inside the front half out to the bare steel end
    b = Block((526, -19, -19), (642, 19, 19), 0.6)
    r = np.hypot(b.y, b.z)
    m["coated"].append(skin(b, both(both(r - np.where(b.x < 604, 14.8, 13.9), np.maximum(527 - b.x, b.x - 634), 0.5), 6 - r), 14000))
    xs = np.array([633, 760, 900, 1020, 1135.6, 1136, 1136])
    m["forged"].append(tube(np.column_stack([xs + np.arange(7) * 0.002, 0 * xs, 0 * xs]), np.array([13.3, 13.2, 13.05, 12.9, 12.8, 12.5, 11.8]), 128))
    # steel end with six long flats, a shoulder and the threads
    b = Block((1134, -14, -14), (1208, 14, 14), 0.36)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 12.4, np.maximum(1135.8 - b.x, b.x - 1192), 0.4)
    q = r * np.cos((a - np.pi / 6 + np.pi / 6) % (np.pi / 3) - np.pi / 6)
    ends = np.maximum(np.abs(b.x - 1164.6) - 19.6, 0)
    f = cut(f, 11.7 + ends * 0.55 - q, 0.25)
    m["coated"].append(skin(b, both(f, 4.3 - r, 0.3), 26000))
    thread = np.abs((b.x / 1.06 + a / (2 * np.pi)) % 1 - 0.5) * 1.06
    f = both(r - 9.4 + 0.55 * np.clip(1 - thread * 2.4, 0, 1) * (b.x > 1194), np.maximum(1191 - b.x, b.x - 1206), 0.6)
    m["steel"].append(skin(b, both(f, 4.3 - r, 0.5), 16000))
    b = Block((1196, -6, -6), (1203, 6, 6), 0.4)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 4.5, np.abs(b.x - 1199) - 1.6), 600))


def protector(m):
    b = Block((1190.5, -14, -14), (1209.5, 14, 14), 0.28)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 12.4, np.maximum(1192.2 - b.x, b.x - 1207.6), 0.8)
    u, v = a * 12.4 / 1.623, b.x / 1.623
    f = f + 0.42 * np.clip(1 - 4 * np.minimum(np.abs((u + v) % 1 - 0.5), np.abs((u - v) % 1 - 0.5)), 0, 1) * ramp(0, 0.4, 5.0 - np.abs(b.x - 1199.8))
    m["coated"].append(skin(b, cut(f, r - np.where(b.x > 1206.2, 6.4, 9.5), 0.3), 24000))


def suppressor(m):
    # the ring at the back with slanted grips, a grooved middle, a smooth front
    b = Block((1191, -24, -24), (1238, 24, 24), 0.42)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - line(b.x, [1192.6, 1195, 1198, 1204, 1236], [19.6, 21.6, 22.3, 22.5, 22.5]), np.maximum(1192.6 - b.x, b.x - 1236), 0.8)
    f = cut(f, np.maximum(r - 15, b.x - 1199), 1.2)
    f = cut(f, np.maximum(r - 12.9, b.x - 1204), 0.3)
    t = np.abs((a * 14 / (2 * np.pi) + (1217 - b.x) * 0.028) % 1 - 0.5) * 9.8
    f = cut(f, both(np.maximum(t - 2.6, 21.6 - r), np.abs(b.x - 1217) - 11.4, 0.6), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 1217, b.z - 3) - 2.4, 19 - b.y), 0.3)
    m["coated"].append(skin(b, f, 50000))
    b = Block((1235, -23.4, -23.4), (1485, 23.4, 23.4), 0.6)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - line(b.x, [1236, 1240, 1330, 1356, 1366, 1369, 1480], [21.9, 21.7, 21.8, 22.3, 22.2, 21.4, 21.2]), np.maximum(1234 - b.x, b.x - 1482), 0.9)
    f = cut(f, np.maximum(np.abs(np.abs(b.x - 1238.6) - 1.8) - 0.4, 20.9 - r), 0.1)
    f = cut(f, np.maximum(np.abs(b.x - 1371.4) - 0.35, 20.8 - r), 0.1)
    t = np.abs((a * 24 / (2 * np.pi) + (b.x - 1322) * 0.0345) % 1 - 0.5) * 5.7
    f = cut(f, both(np.maximum(t - 1.3, 21.2 - r), np.abs(b.x - 1322) - 43.5, 0.8), 0.4)
    f = cut(f, np.maximum(r - 5.4, 1476 - b.x), 0.6)
    m["coated"].append(skin(b, f, 100000))
    b = Block((1470, -7, -7), (1479, 7, 7), 0.4)
    m["bore"].append(skin(b, both(np.hypot(b.y, b.z) - 5.8, np.abs(b.x - 1474.6) - 1.8), 600))


def magazine(m):
    # sheet steel box with a step in it, on a thick base
    b = Block((404, -129, -23), (521, -40, 23), 0.55)
    az, y = np.abs(b.z), b.y
    half = 16.8 - 1.6 * ramp(471.8, 473.4, b.x) * ramp(480, 474, b.x) - 0.8 * (b.x > 477)
    f = both(both(np.maximum(411.4 + 0.02 * (-y - 70) - b.x, b.x - 509.8), np.maximum(y + 42, -104 - y), 0.6), az - half, 1.2)
    f = join(f, both(both(np.abs(b.x - 470.9) - 1.3, np.maximum(y + 44, -103 - y), 0.4), az - 17.6, 0.5), 0.3)
    m["magazine"].append(skin(b, f, 24000))
    ends = np.maximum(np.maximum(406 - b.x, 406 + (y + 106.6) * 0.62 - b.x), np.maximum(b.x - 516, b.x - 516 + (y + 106.6) * 0.5))
    base = both(both(ends, np.maximum(y + 101.2, -127.6 - y), 0.8), az - 20.6, 1.6)
    base = both(base, (az - 20.6) * 0.7071 + (y + 107.4) * 0.7071, 0.4)
    base = cut(base, np.maximum(np.abs((b.x - 408.8) * 0.8) - 0.5, 20.0 - az), 0.1)
    base = cut(base, np.maximum(np.abs(b.x - 512.6) - 0.5, 20.0 - az), 0.1)
    # button at the front of the base
    base = join(base, both(both(np.maximum(512 - b.x, b.x - 519.4 + 0.5 * np.maximum(np.abs(y + 113.6) - 8.6, 0)), np.maximum(y + 100, -124.6 - y), 0.8), az - 9, 1.2), 0.2)
    m["poly"].append(skin(b, base, 20000))


def grip(m):
    b = Block((272, -158, -20), (331, -51.5, 20), 0.42)
    d, y = flat(b, GRIP), b.y
    # soft oval section, squarer at the top where it meets the frame
    t = np.clip(-d / line(y, [-90, -56], [13, 6]), 0, 1)
    half = line(y, [-157, -145, -120, -95, -75, -52], [17.6, 17.2, 16.2, 15.6, 14.6, 13.4])
    f = both(d, (np.abs(b.z) - half + half * 0.46 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.8, 1.0)
    f = both(f, -156.4 - y, 1.2)
    # pebbled skin below the thumb rest
    bump = ndimage.gaussian_filter(np.random.default_rng(7).standard_normal(f.shape).astype(np.float32), 0.48 / b.step)
    bump /= bump.std()
    f = f + (0.75 - 0.34 * np.clip(bump * 0.7 + 0.45, 0, 1)) * ramp(0.7, -0.7, flat(b, ROUGH))
    f = cut(f, both(both(np.abs(b.x - 306) - 10.6, -73 - y, 1), np.abs(b.z) - 7.6, 1), 0.3)
    f = cut(f, both(both(np.abs(b.x - 301) - 15, y + 134, 3), np.abs(b.z) - 11, 4), 0.8)
    m["grip"].append(skin(b, f, 52000))


def stock(m):
    b = Block((62, -111, -15.5), (253, -7, 15.5), 0.5)
    az, d = np.abs(b.z), flat(b, STOCK)
    truss = flat(b, TRUSS)
    half = 14.0 - 3.6 * ramp(0.5, -4.5, truss)
    half = np.where(b.x > 226, 10.4 + 4.0 * ramp(226, 229, b.x), half)
    f = both(d, az - half, 0.6)
    f = cut(f, np.maximum(flat(b, WEB) + 0.2 * (half - az), 5.0 - az), 0.6)
    f = cut(f, np.maximum(flat(b, SCOOP), 8.6 - az), 0.8)
    for h in HOLES:
        f = cut(f, flat(b, h), 0.9)
    f = cut(f, np.maximum(flat(b, HOLES[0]) - (az - 8.4), b.x - 134), 0.6)
    # hinge end: a square hole for the latch, open on the right
    f = cut(f, np.maximum(both(np.abs(b.x - 237) - 6.6, np.abs(b.y + 27.4) - 8.6, 1.6), 4 - b.z), 0.5)
    f = cut(f, np.maximum(np.hypot(b.x - 252.6, b.z - 12.4) - 4.9, -b.z), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - 229) - 0.4, 13.8 - az), 0.1)
    # seats for the plates and the knobs
    f = cut(f, np.maximum(tri(b, 80, -66.6, 1, 1.6), 12.4 - b.z), 0.4)
    f = cut(f, np.maximum(tri(b, 98, -31.4, 0, 1.6), 12.4 + b.z), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 76, b.y + 101) - 4.4, 8 - az), 0.5)
    m["coated"].append(skin(b, f, 76000))
    # flush plate on one side with a clamp knob right behind it on the other
    for x0, y0, up, w in ((80, -66.6, 1, 1), (98, -31.4, 0, -1)):
        c = Block((x0 - 24, y0 - 24, 11.6 if w > 0 else -14.6), (x0 + 24, y0 + 24, 14.6 if w > 0 else -11.6), 0.36)
        f = both(tri(c, x0, y0, up, 0), np.maximum(c.z * w - 13.7, 12 - c.z * w), 0.6)
        m["knobs"].append(skin(c, f, 5000))
        m["screws"].append(stud((x0 if up else x0 + 3, y0 + (3 if up else 0), 12.6 * w), 3.4, w))
        c = Block((x0 - 20, y0 - 20, -27 if w > 0 else 13), (x0 + 20, y0 + 20, -13 if w > 0 else 27), 0.36)
        turn = 0.0 if up else -0.62
        u, v = -(c.x - x0) * np.sin(turn) + (c.y - y0) * np.cos(turn), (c.x - x0) * np.cos(turn) + (c.y - y0) * np.sin(turn)
        if not up:
            u, v = v, u
        h = -c.z * w
        f = both(both(np.abs(u) - 15.4, np.maximum(np.abs(v) - 6.6, (np.abs(v) + np.abs(u) * 0.36 - 9.0) * 0.94), 1), np.maximum(h - 25.4, 16.4 - h), 1)
        f = join(f, both(np.hypot(u, v) - 6, np.maximum(h - 17, 13.4 - h)), 0.4)
        m["knobs"].append(skin(c, f, 5000))
    wedge(m)
    butt(m)
    cheek(m)


# the clamp plate, a triangle with fat round corners. up stands it on its base, otherwise it lies on its side
def tri(b, x0, y0, up, more):
    u, v = (b.x - x0, b.y - y0) if up else (b.y - y0, b.x - x0)
    return PLATE.sheet.read(PLATE.field, *np.broadcast_arrays(u[:, :, 0], v[:, :, 0]))[:, :, None] - more


# the slanted black rest along the bottom edge
def wedge(m):
    b = Block((64, -123, -13), (173, -107, 13), 0.5)
    f = both(both(np.maximum(65 - b.x, b.x - 171), np.maximum(b.y + 109.1, -121.0 + (b.x - 64) * 0.087 - b.y), 0.5), np.abs(b.z) - 11.6, 1.4)
    m["poly"].append(skin(b, f, 12000))


def butt(m):
    # ribbed rubber pad
    b = Block((-2, -130, -24), (24, 5, 24), 0.5)
    y, az = b.y, np.abs(b.z)
    back = line(y, [-128, -120, -90, -50, -25, -10, 0, 4], [2.4, 1.2, 0.8, 0.2, 0, 1.6, 4.6, 8])
    front = line(y, [-128, -100, -50, 0], [23.6, 21.8, 20.4, 20.6])
    side = lambda w: line(y, [-129, -118, -100, -30, -8, 4], [w - 5, w - 1, w, w, w - 2, w - 7])
    f = both(both(np.maximum(back - b.x, b.x - front), np.maximum(y - 3.4, -128.4 + 0.30 * np.maximum(b.x - 9, 0) - y), 3), az - side(21.4), 3)
    rib = np.abs(((b.x - front) / 3.5) % 1 - 0.5) * 3.5
    f = cut(f, np.maximum(np.maximum(rib - 0.95, -f - 1.8), 5.0 + back - b.x), 0.9)
    m["rubber"].append(skin(b, f, 36000))
    # the body behind it in three plates, with two thumb wheels set into it
    b = Block((18, -124, -22.5), (66, 4, 22.5), 0.5)
    y, az = b.y, np.abs(b.z)
    front = line(y, [-122, -100, -50, 0], [23.0, 21.2, 19.9, 20.0])
    one = line(y, [-122, -100, -50, 0], [44.6, 41.6, 38.8, 40.0])
    two = line(y, [-122, -100, -50, 0], [52.6, 50.0, 48.0, 49.0])
    top, low = y - 1.6, -121.4 - y
    f = both(both(np.maximum(front - b.x, b.x - two), np.maximum(top, low), 1.2), az - side(20.4), 2.6)
    f = cut(f, np.maximum(np.abs(b.x - one) - 0.55, side(20.4) - 1.6 - az), 0.2)
    f = cut(f, np.maximum(np.abs(b.x - front - 5.4) - 0.35, side(20.4) - 0.9 - az), 0.2)
    f = cut(f, both(both(np.abs(b.x - 30.4) - 5.6, np.abs(y + 65.4) - 18.6, 0.8), 10 - az, 0.5), 0.4)
    # neck between the plates and the frame, with slanted pockets in its sides
    neck = both(both(np.maximum(46 - b.x, b.x - 64.4), np.maximum(y - 1.0 + np.maximum(b.x - 57, 0) * 0.3, low), 0.6), az - 17.6, 1)
    zig = line(np.abs((y + 41 + 20) % 40 - 20), [0, 8.4, 14, 20], [0, 0, 1, 1])
    pocket = np.maximum(np.abs((y + 41 + 20) % 40 - 20) - 13.4 + (b.x - 51) * 0.44, np.maximum(51.4 - b.x, b.x - 62.6))
    pocket = np.maximum(pocket, np.maximum(y + 22, -98 - y))
    neck = cut(neck, np.maximum(pocket, 13.4 - az), 0.4)
    neck = both(neck, (az - 17.6 + 3.4 * zig * ramp(50, 63, b.x)) * 0.9, 0.3)
    m["poly"].append(skin(b, np.minimum(f, neck), 50000))
    b = Block((22, -86, 8), (39, -45, 21.5), 0.32)
    q, a = np.hypot(b.x - 30.4, b.z - 13), np.arctan2(b.z - 13, b.x - 30.4)
    f = None
    for y0 in (-56, -74.8):
        one = both(q - 5.0 - 0.3 * np.clip(3 * np.sin(a * 12), -1, 1), np.abs(b.y - y0) - 4.4, 0.6)
        f = one if f is None else np.minimum(f, one)
    f = np.minimum(f, both(q - 2.6, np.abs(b.y + 65.4) - 18.4))
    m["steel"].append(pair(skin(b, f, 12000)))


def cheek(m):
    # one bent carbon plate: flat on top, folded down on both sides
    b = Block((49, -14, -27), (212, 18, 27), 0.45)
    y, az, d = b.y, np.abs(b.z), flat(b, CHEEK)
    half = line(y, [-14, -1.6, 3, 8, 13, 16], [14.8, 14.8, 16.0, 17.6, 18.4, 17.0]) * (1 - 0.25 * ramp(150, 212, b.x))
    f = both(d, (az - half) * 0.8, 0.8)
    f = cut(f, both((az - half + 2.6) * 0.8, y - line(b.x, [50, 212], [12.6, 13.4]), 1.5), 0.3)
    m["weave"].append(skin(b, f, 24000))
    for x0 in (80.4, 111.4):
        for w in (1, -1):
            m["screws"].append(stud((x0, -6.2, 14.4 * w), 3.2, w, 1.7, 1.4))
    # the block under it and its two posts
    b = Block((59, -30, -13), (136, 12, 13), 0.5)
    y, az = b.y, np.abs(b.z)
    f = both(both(np.maximum(72 - b.x, b.x - 124), np.maximum(y - 1.6, -15.9 - y), 0.5), az - 11.8, 0.6)
    f = join(f, both(np.hypot(b.x - 128.4, b.z) - 4.6, np.maximum(y - 12, -8.8 - y), 0.4), 0.4)
    f = join(f, both(both(np.abs(b.x - 64.6) - 3.6 , np.maximum(y - 6, -28 + 1.4 * (b.x - 62) - y), 0.6), az - 9, 1), 0.2)
    m["knobs"].append(skin(b, f, 16000))


FILES = {"body": (receiver, chassis, forend, bolt, small, barrel), "stock": (stock,), "grip": (grip,), "mag": (magazine,), "protector": (protector,), "suppressor": (suppressor,)}


# sic.py folder [file or part names]
def sic(out, want):
    for name, parts in FILES.items():
        todo = [p for p in parts if not want or name in want or p.__name__ in want]
        if not todo:
            continue
        m = {}
        for part in todo:
            got = {k: [] for k in ("coated", "forged", "weave", "stainless", "steel", "handle", "knobs", "hard", "screws", "trigger", "grip", "poly", "rubber", "magazine", "bore")}
            part(got)
            for k, v in got.items():
                m.setdefault(k, []).extend(v)
        whole = len(todo) == len(parts)
        write(f"{out}/sic-{name if whole else '-'.join(p.__name__ for p in todo)}.glb", {k: glue(*v) for k, v in m.items() if v})


if __name__ == "__main__":
    sic(sys.argv[1], sys.argv[2:])
