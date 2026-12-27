# an olympic recurve: a wiawis atf-ex riser with plain black limbs that come off it.
# x runs from the front to the string, y up, z toward the side the arrow sits on. drawn around the grip, then moved so the string is at x zero
import sys
from types import SimpleNamespace

import numpy as np

from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import screw
from trad import layer, smooth, strung, twisted

s = Sheet((-60, -326), (75, 326), 0.2)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
line = lambda *p: curve(np.array(p, float), 40 * len(p), closed=False)

# the whole side of the riser. the grip fills the notch behind it
FRONT_UP = [(-42.6, 27), (-41.6, 48), (-39, 70), (-33.4, 100), (-30, 115), (-24.8, 124)]
SIDE = s.outline(np.vstack([
    line((-24.8, 124), (-18, 142), (-11, 158), (-5, 171), (-2.2, 184), (-1.6, 196), (-3.4, 206), (-5.6, 213)), [(-5.4, 222), (0, 237)], [(47, 318)], line((50, 318.4), (56, 316), (59, 309), (60.6, 299), (59.4, 290), (56, 284.4)),
    line((57, 275), (58.4, 256), (58.4, 230), (56.6, 221)), line((57.6, 215), (60, 209), (58, 202), (53, 192), (45.4, 175), (38.6, 152), (32.6, 134), (22, 115), (17.4, 103), (16.1, 90), (17.8, 74), (20.8, 58), (20.8, 42), (19.6, 24), (20.6, 19)),
    [(20.6, 14.8), (-26, 14.8)], line((-26, 6), (-25, -4), (-20.6, -20), (-14, -38), (-5.6, -53), (6, -65), (14, -74)), [(25, -75)],
    line((27.4, -81.5), (26.4, -91), (23.8, -98), (23.4, -106), (26.6, -115), (31, -126), (40, -145), (51, -167), (59, -186), (62, -204), (61.4, -213)), line((58, -220), (56.4, -227), (56.4, -248), (58, -270), (57, -282)),
    line((58.6, -289), (61.4, -297), (62.2, -305), (60.6, -314), (56, -318.4), (50, -319)), [(47, -318)], [(0, -237), (-5, -222), (-5.6, -212)],
    line((-1, -207), (3, -201), (5.4, -192), (4, -177), (-1, -161), (-6, -146), (-11.4, -131), (-17, -117), (-21.6, -104)), line((-24.4, -99.4), (-26.6, -92), (-24.4, -85), (-20, -79.6), (-17.4, -72), (-17, -62), (-18.6, -52), (-22.4, -42), (-27, -31), (-31, -20), (-33.6, -8), (-35, 2), (-38, 8), (-42, 15), (-42.8, 21), (-42.6, 27)),
    line(*FRONT_UP)[1:-1]]))
# the heights a drawing covers, with a little to spare
span = lambda p: (min(y for _, y in p) - 6, max(y for _, y in p) + 6)
# windows through the arms, traced off the photo
HOLES = [(s.outline(curve(np.array(p), 160)), span(p)) for p in (
    [(1.4, 183), (3.7, 189.4), (7.1, 191.5), (10.5, 190.3), (14.8, 184.2), (17.7, 180.2), (16.4, 176.6), (8.4, 173.4), (1.1, 169.8), (-1.6, 171.6), (-0.6, 177)],
    [(-4.1, 156), (-2.6, 160), (0.9, 163.2), (8.1, 167.8), (17.9, 172.9), (27.9, 178), (34.7, 178.9), (38.4, 176), (37.4, 168.7), (35.2, 162), (31, 158.4), (20.9, 156.3), (7.9, 153.6), (0, 150.4), (-3.4, 152)],
    [(-7.2, 134.7), (-6.3, 138.6), (-2.8, 142.7), (1.3, 146.4), (8.5, 150.1), (15.5, 152.8), (25, 155), (30.1, 153.6), (31.5, 150.6), (30.4, 145), (27.6, 139.6), (22, 136.8), (12.6, 134), (8.6, 134.8), (5.1, 136.6), (2.1, 135.7), (0.4, 131.4), (-3.4, 130.4), (-6.2, 132)],
    [(-23, 106), (-21.6, 110), (-18.5, 114), (-13, 118.4), (-6, 122.4), (2, 126), (5.8, 126), (8.2, 120.5), (10.4, 115), (8.6, 112), (0.9, 109.9), (-9.4, 106.6), (-18.5, 103), (-22, 103.2)],
    [(-30.7, 82.1), (-29.8, 88), (-27.6, 92.4), (-20, 97.4), (-11.9, 101.6), (-5, 103.8), (-2.4, 103), (0.9, 96), (3.2, 90.6), (1.6, 88.6), (-9.4, 84.8), (-22, 78.9), (-27, 77), (-30, 78.4)],
    [(-33.7, 63.6), (-32.6, 67.8), (-29.6, 71.4), (-22, 75.4), (-10, 80.6), (3.5, 84.8), (8.6, 84.4), (11, 80), (11, 75.6), (8, 71.8), (0.9, 68.8), (-9.4, 64), (-19.5, 58.2), (-25, 55.4), (-29.5, 57)],
    [(-10.6, 56.6), (-9.6, 60.2), (-5.4, 63.6), (1, 66.4), (7, 68.3), (11.6, 68), (13.5, 63), (13.2, 57.4), (10.6, 54.3), (2, 53.6), (-7, 53.6)],
    [(-5.8, -105), (-6, -100), (-3.8, -94), (1.4, -91.6), (10, -95.6), (15.2, -100.2), (16.9, -106.5), (15.4, -112.4), (10, -113), (2.5, -111)],
    [(-10.6, -118.8), (-8.8, -114.8), (-5, -113.6), (8, -116.8), (18.4, -119.6), (23.2, -124.5), (26.6, -131.2), (28, -136), (25.6, -139), (18, -138), (9, -134), (-1, -129.4), (-7.6, -125)],
    [(-1.8, -139), (0, -135.8), (6, -136.6), (20, -140), (31, -143.4), (36.2, -149.2), (39.6, -156), (40.2, -160), (37, -162.4), (29, -160.6), (17, -155.2), (5.1, -148.1), (-0.4, -143.4)],
    [(5.7, -159.6), (8, -156.6), (16, -158.6), (30, -162.8), (41.6, -166.8), (46.8, -172.3), (50.6, -180.4), (50.6, -185), (46.8, -187), (38, -184.6), (24.9, -177.3), (13.5, -169.9), (7.4, -164.4)],
    [(10, -177), (13, -177), (22, -180), (28, -183.4), (29.4, -187), (26, -191.4), (17, -197.4), (12.6, -197), (10.8, -191)],
    [(21.5, 250), (22, 258), (24.6, 266), (31, 271), (42, 275.4), (50.4, 275.6), (52.2, 271), (50.8, 262), (45.6, 258), (34, 253.6), (24.6, 249)],
    [(21.5, -250), (22, -258), (24.6, -266), (31, -271), (42, -275.4), (50.4, -275.6), (52.2, -271), (50.8, -262), (45.6, -258), (34, -253.6), (24.6, -249)])]
# shallow pockets that don't go through
DENTS = [(s.outline(curve(np.array(p), 140)), span(p)) for p in (
    [(1.5, 125.6), (10, 129), (17, 132), (21.6, 131.4), (22.8, 127.6), (20.4, 122.4), (16.4, 117), (11, 112.8), (4, 111.4)], [(-6, 103), (3, 106), (9, 107.6), (12, 105.4), (11.6, 100), (10, 92), (6, 88.6), (0, 88)],
    [(18, 238), (29.9, 246), (41.2, 251.6), (48.3, 251.6), (51, 246), (50.8, 238), (48, 234), (40, 231.4), (21, 224.4), (17, 229)], [(18, -238), (29.9, -246), (41.2, -251.6), (48.3, -251.6), (51, -246), (50.8, -238), (48, -234), (40, -231.4), (21, -224.4), (17, -229)],
    [(-5, -80), (-6, -72), (-3.4, -68.6), (1.4, -72), (4.8, -77), (5, -83), (0, -84.4)])]
GRIP = s.outline(np.vstack([[(18.8, 14.4), (18.8, 11.6)], line((13, 10.6), (5.4, 8), (-0.4, 3), (-3, -3.6), (-1.4, -10.4), (4, -18.4), (12, -27)), [(55, -72.6)], [(52, -75), (25, -77)], line((17, -77.2), (11, -75.4), (2, -65.6), (-9.4, -52.2), (-17.8, -37.5), (-24.6, -18.6), (-28.8, -2), (-29.8, 6), (-28.4, 11.6), (-24, 14.2))]))
CORE = s.outline(rounded([(-34, 14), (-10, 14), (-8, -4), (6, -30), (24, -60), (24, -80), (-14, -80), (-14, -60), (-24, -30)], 3))
# how far the riser reaches to each side
near = smooth((-318, 20.4), (-240, 18), (-206, 13), (-172, 7), (-112, 7), (-92, 12.4), (-78, 13), (15, 13), (19.4, 13), (20.6, -3), (150, -3), (178, 4), (204, 13), (240, 18), (318, 20.4))
far = smooth((-318, 20.4), (-240, 18), (-206, 13), (-172, 7), (-112, 7), (-92, 12.4), (-70, 12.6), (24, 15.4), (150, 15.4), (178, 14), (204, 14), (240, 18), (318, 20.4))
# direction out of the slanted face the limb sits on, up top. the lower one is a mirror of it
OUT = np.array([-0.86, 0.51])
OUT = OUT / np.linalg.norm(OUT)
SEAT = np.array([2.0, 241.0])


# a round thing that sits on an axis: how far along it and how far from it
def about(b, at, way, sign):
    dx, dy = b.x - at[0], b.y - sign * at[1]
    t = dx * way[0] + dy * way[1] * sign
    return t, np.sqrt(np.maximum(dx * dx + dy * dy + b.z ** 2 - t * t, 0))


# both, with a rounded corner that can be a different size from spot to spot
def soft(a, b, r):
    a, b = a + r, b + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r + np.minimum(np.maximum(a, b), 0)


# a short round part with a hole in its front, pointing along way
def ring(at, way, r, hole, length, step=0.3):
    e = r + length
    b = Block((at[0] - e, at[1] - e, -r - 1), (at[0] + e, at[1] + e, r + 1), step)
    t, q = about(b, at, way, 1)
    f = both(q - r, np.maximum(t, -length - t), 0.8)
    return skin(b, cut(f, np.maximum(q - hole, -length * 0.6 - t), 0.4), 7000)


# a dark disc to close the bottom of a hole
plug = lambda at, way, r, length: ring(at, way, r, -9, length, 0.35)


# just the part of a block between two heights, so small cuts stay quick
def slice_of(b, low, high):
    y = b.y.ravel()
    k = slice(max(np.searchsorted(y, low) - 1, 0), np.searchsorted(y, high) + 1)
    return k, SimpleNamespace(x=b.x, y=b.y[:, k], z=b.z)


def riser(b):
    y = b.y.ravel()
    wide = lambda v: v[None, :, None].astype(np.float32)
    a, c = wide(near(y)), wide(far(y))
    d = flat(b, SIDE)
    side = np.maximum(b.z - a, -b.z - c)
    # the front edges are much rounder than the back ones, most of all beside the grip
    edge = np.interp(y, [-190, -115, -92, -60, -20, 12, 30, 125, 185], [14, -8, -14, -10, -24, -32, -34, -18, 6])
    big = np.interp(y, [-200, -186, -114, -100, -80, -20, 8, 24, 34, 176, 190], [1.6, 5.0, 5.0, 2.4, 7, 7, 6, 3, 5, 5, 1.6])
    k = 1.6 + (wide(big) - 1.6) * ramp(4, -3, b.x - wide(edge))
    f = np.minimum(soft(d, side * 0.96, k), both(flat(b, CORE), np.abs(b.z) - 8))
    for h, (low, high) in HOLES:
        m, q = slice_of(b, low, high)
        f[:, m] = cut(f[:, m], flat(q, h), 1.0)
    for h, (low, high) in DENTS:
        m, q = slice_of(b, low, high)
        f[:, m] = cut(f[:, m], np.maximum(flat(q, h), np.minimum(a[:, m] - 3.4 - q.z, q.z + c[:, m] - 3.4)), 0.8)
    for sign in (1, -1):
        t, r = about(b, SEAT, OUT, sign)
        up = (b.x - SEAT[0]) * 0.505 + (sign * b.y - SEAT[1]) * 0.863
        # the trough between the cheeks, and a round pocket under the bolt
        f = cut(f, both(np.abs(b.z) - 15.2 - 0.6 * ramp(20, 70, up), np.maximum(-9.4 - t, -1.6 - up), 1.6), 0.8)
        f = cut(f, both(np.abs(b.z) - 12, np.maximum(np.abs(up - 22) - 6.6, -34 - t), 2), 0.8)
        f = cut(f, both(r - 14.6, np.maximum(-7 - t, up - 6), 1.0), 0.6)
        # a round hole for the damper, wider at its mouth
        hole = np.hypot(b.x - (34 if sign > 0 else 38.6), b.y - sign * 203.6)
        f = cut(f, hole - 16.4, 1.4)
    f = cut(f, both(np.maximum(np.abs(b.x + 11) - 26.2, np.abs(b.y - 39.4) - 12.4), wide(near(y)) - 1.2 - b.z, 0.2), 0.3)
    for x0, y0 in ((-27.6, 114.4), (-28.8, 106.6)):
        f = cut(f, np.maximum(np.hypot(b.x - x0, b.y - y0) - 1.5, a - 4 - b.z), 0.3)
    return f


def atfex(out):
    parts = {k: [] for k in ("riser", "magazine", "knobs", "steel", "pad", "rods", "limbs", "core", "tips", "grip", "studs")}
    b = Block((-46, -322, -23), (66, 322, 23), 0.62)
    parts["riser"].append(skin(b, riser(b), 170000))
    # the plate the rest sticks to
    b = Block((-40, 25, -8), (18, 54, 1), 0.3)
    plate = both(both(np.abs(b.x + 11) - 25.8, np.abs(b.y - 39.4) - 12.0, 2.2), np.maximum(b.z + 2.4, -5.6 - b.z), 0.5)
    for x0 in (-20.4, 0.6):
        plate = cut(plate, np.maximum(np.hypot(b.x - x0, b.y - 38.4) - 3.6, -4.2 - b.z), 0.3)
    for k, w in enumerate((3.4, 3.4, 5.2, 3.4)):
        plate = cut(plate, np.maximum(np.maximum(np.abs(b.x + 10) - w, np.abs(b.y - 43.4 + 2.6 * k) - 0.45), -2.9 - b.z), 0.1)
    parts["pad"].append(skin(b, plate, 9000))
    # the plunger barrel, threaded, out the far side
    b = Block((-26, 32, -67), (-14, 45, -13), 0.24)
    f = both(np.hypot(b.x + 20.4, b.y - 38.4) - 4.1 - 0.35 * np.sin((b.z + np.arctan2(b.y - 38.4, b.x + 20.4) / (2 * np.pi) * 1.4) / 1.4 * 2 * np.pi), np.maximum(-66 - b.z, b.z + 14), 0.8)
    parts["knobs"].append(skin(b, f, 24000))
    b = Block((-40, 0, -24), (0, 80, -14), 0.35)
    parts["knobs"].append(skin(b, both(np.maximum(np.abs(b.x + 20.4) * 0.866 + np.abs(b.y - 38.4) * 0.5, np.abs(b.y - 38.4)) - 5.8, np.abs(b.z + 17.6) - 2.0, 0.6), 2500))
    # grip, flat on the sides and round where the hand goes
    b = Block((-34, -80, -17), (58, 17, 17), 0.5)
    d = flat(b, GRIP)
    f = soft(d, np.abs(b.z) - 14.4, 1.6 + 7.0 * ramp(6, 22, b.x + 26 + 0.494 * b.y) * ramp(9, 2, b.y))
    f = cut(f, np.hypot(b.x + 2.8, b.y + 37.4) - 4.4 + 99 * (np.abs(b.z) < 12), 0.4)
    parts["grip"].append(skin(b, f, 26000))
    parts["studs"].append(screw((-2.8, -37.4, 11.8), 4.0, 1, 0.8, 1.0))
    # bushing for the long rod
    parts["steel"].append(ring((-28.0, -92), (-1, 0), 9.2, 4.6, 8))
    parts["knobs"].append(plug((-27.2, -92), (-1, 0), 5.0, 6))

    # ---- the limbs, strung: they leave the riser leaning back, then curl forward at the tips ----
    lean = smooth((236, 0.585), (330, 0.565), (430, 0.48), (540, 0.39), (620, 0.315), (680, 0.225), (725, 0.10), (757, -0.06), (785, -0.27), (812, -0.48), (826, -0.54))
    ys = np.linspace(236, 824, 1200)
    run = np.concatenate([[0], np.cumsum((lean(ys[1:]) + lean(ys[:-1])) / 2 * np.diff(ys))])
    # it lies a little below the edge of the cheeks
    start = SEAT + OUT * -5.2
    path = start[0] + run - np.interp(start[1], ys, run)
    front = lambda y: np.interp(np.abs(y), ys, path)
    thick = smooth((236, 9.0), (330, 9.0), (372, 8.6), (460, 6.2), (600, 5.0), (720, 4.2), (800, 5.4), (824, 5.0))
    half = smooth((236, 13.4), (316, 14.0), (352, 20.4), (372, 21.6), (480, 20.6), (620, 17.4), (740, 13.0), (790, 10.6), (806, 9.4), (816, 6.2), (824, 3.6))
    deep, wide = (lambda y: thick(np.abs(y))), (lambda y: half(np.abs(y)))
    zero, g = (lambda y: np.zeros(len(y))), 1.1
    for sign in (1, -1):
        y = np.linspace(*sorted((sign * 252, sign * 824)), 420)
        parts["limbs"] += [layer(y, front, wide, zero, lambda v: zero(v) + g), layer(y, front, wide, lambda v: deep(v) - g, deep)]
        parts["core"].append(layer(y, front, lambda v: wide(v) - 0.05, lambda v: zero(v) + g, lambda v: deep(v) - g, 0.1))
        t = np.linspace(*sorted((sign * 796, sign * 825)), 30)
        up = lambda v: 1.9 * ramp(796, 808, np.abs(v))
        parts["tips"].append(layer(t, lambda v: front(v) - up(v), wide, zero, lambda v: zero(v) + up(v) + 0.1, 0.6))
        # the fork under the bolt
        n = np.array([OUT[0], OUT[1] * sign])
        at = np.array([SEAT[0], SEAT[1] * sign])
        b = Block((-26, min(sign * 226, sign * 262), -17), (16, max(sign * 226, sign * 262), 17), 0.36)
        q, r = about(b, SEAT, OUT, sign)
        a = np.arctan2(b.z, (b.x - SEAT[0]) * 0.51 + (sign * b.y - SEAT[1]) * 0.86)
        # its big washer: a cone with scallops around it
        cone = both(r - np.interp(q, [-6, 0, 3, 12], [13.6, 13.6, 13.0, 6.6]), np.maximum(-6 - q, q - 12), 0.7)
        cone = cut(cone, both(np.abs((a / (np.pi / 3)) % 1 - 0.5) * r * 1.047 - 2.4, np.interp(q, [0, 12], [11.6, 5.4]) - r, 0.6) + 99 * (q < 2.5), 0.4)
        parts["steel"].append(skin(b, cut(cone, both(r - 4.8, 8 - q, 0.2), 0.3), 16000))
        parts["steel"].append(ring(at + n * 15.2, n, 5.4, 2.9, 7))
        parts["knobs"].append(plug(at + n * 12.4, n, 3.2, 3))
        # the small round bushing under it
        at, n = np.array([-8.2, 219.6 * sign]), np.array([-0.93, 0.36 * sign])
        parts["steel"].append(ring(at, n, 7.6, 4.4, 8))
        parts["knobs"].append(plug(at - n * 1.4, n, 4.8, 5))
        # what the limb rests on at the end of the riser
        b = Block((0, min(sign * 255, sign * 322), -17), (62, max(sign * 255, sign * 322), 17), 0.5)
        q, _ = about(b, SEAT, OUT, sign)
        u = (b.x - SEAT[0]) * 0.505 + (sign * b.y - SEAT[1]) * 0.863
        block = both(both(np.abs(b.z) - 15.0, np.abs(q + 18.6) - 4.2, 0.6), np.maximum(32 - u, np.maximum(u - 91, 0.24 * b.x + sign * b.y - 330)), 0.6)
        parts["magazine"].append(skin(b, block, 5000))
        parts["studs"] += [screw((48.6, sign * 292, w * 20.2), 3.6, w, 0.8, 0.8) for w in (1, -1)]
        # rubber damper: a wheel of curved spokes with a weight in the middle
        cx, cy = (34 if sign > 0 else 38.6), 203.6 * sign
        b = Block((cx - 18, cy - 18, -16), (cx + 18, cy + 18, 20), 0.4)
        r, a = np.hypot(b.x - cx, b.y - cy), np.arctan2(b.y - cy, b.x - cx)
        spokes = np.abs(((a + 0.07 * r) / (2 * np.pi / 14)) % 1 - 0.5) * r * 0.449 - 1.0
        wheel = both(np.maximum(np.minimum(np.minimum(np.abs(r - 15.2) - 1.3, np.abs(r - 8.8) - 1.0), np.maximum(spokes, r - 15)), r - 16.5), np.abs(b.z) - 5.0, 0.5)
        parts["rods"].append(skin(b, wheel, 12000))
        weight = both(r - np.interp(b.z, [-14, 4, 17], [8.4, 9.0, 8.4]), np.maximum(b.z - 16.5, -13 - b.z), 1.2)
        weight = cut(weight, np.maximum(np.abs(r - 6.9) - 0.3, 15.9 - b.z), 0.1)
        parts["magazine"].append(skin(b, weight, 6000))
    # string, loops and the wrapped middle
    belly = float((path + thick(ys)).max())
    middle, loops = strung(front, deep, wide, (-808, 808), (-752, 752), 2.2, 1.25)
    a, c = twisted(middle, 1.25)
    parts["strings"] = [a, c]
    parts["servings"] = [tube(np.array(e), 1.2, 8) for e in loops]
    mid = np.array(middle)
    parts["servings"].append(tube(np.array([(np.interp(y, mid[:, 1], mid[:, 0]), y, 0) for y in np.linspace(-60, 95, 30)]), 1.65, 12))
    print("brace", belly + 3.0, "tips", 2 * 824 / 25.4)
    parts = {k: glue(*v) for k, v in parts.items()}
    for p in parts.values():
        p["pos"] = p["pos"] - np.array([belly + 1.0, 17.0, 0])
    write(f"{out}/atfex.glb", parts)


if __name__ == "__main__":
    atfex(sys.argv[1])
