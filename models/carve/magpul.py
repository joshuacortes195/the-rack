# magpul parts for an ar: the moe carbine stock, the moe-k2 grip and a 30 round pmag. outlines come off their own photos,
# scaled with the sizes they publish: the stock is 7.0 x 5.2 x 1.7 in, the grip 4.1 in tall and 1.2 in thick, the magazine 7.5 in long
import numpy as np
from scipy.interpolate import PchipInterpolator

import ar
from plain import skin
from solid import Block, Sheet, both, cut, join, ramp, rounded
from stock import screw

s = Sheet((-6, -230), (440, 40), 0.25)
# soft grooves, one every so often. 1 in the middle of a groove and 0 between them
groove = lambda at, every, wide=0.5: np.clip((np.cos(at / every * 2 * np.pi) - 1 + 2 * wide) / (2 * wide), 0, 1)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
draw = lambda pts, r=1.0: s.outline(rounded(pts, r))

# ---- the stock ----
SHELL = draw([(12, 17), (184, 17), (184, -31), (178, -36), (163, -36), (150, -27), (12, -27)], [3, 2, 3, 3, 3, 14, 1])
FRAME = draw([(12, -20), (178, -22), (176, -37), (166, -40), (62, -107), (57, -115), (40, -115), (24, -112), (18, -100), (12, -40)], [1, 1, 3, 6, 8, 4, 5, 8, 10, 14])
HOLE = draw([(40, -34), (128, -34), (118, -45), (48, -90), (41, -90), (38, -80)], [4, 5, 6, 5, 4, 10])
STEP = draw([(30, -31), (36, -31), (36, -92), (32, -94), (29, -80)], [2, 2, 2, 2, 6])
PAD = draw([(8, 14), (12, 18), (24, 18), (21, 8), (18, -28), (20, -70), (27, -110), (24, -114), (16, -108), (8, -70), (5, -28)], [4, 4, 2, 12, 20, 20, 2, 3, 12, 30, 24])
LEVER = draw([(70, -46), (74, -50), (96, -47), (118, -41), (122, -34), (112, -30), (100, -32)], [2, 3, 8, 4, 3, 4, 10])


def stock(m):
    b = Block((8, -40, -23), (188, 20, 23), 0.5)
    az = np.abs(b.z)
    # round on top, slab sides that come in toward the bottom
    half = PchipInterpolator([-41, -37, -30, -24, -14, -4, 4, 10, 14, 16.4, 17.2, 21], [8, 9, 11, 15.4, 20, 21.6, 20.6, 17, 12.4, 7, 2, 1])(b.y)
    f = both(flat(b, SHELL), (az - half) * 0.9, 1.2)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 15.2, 40 - b.x), 0.5)
    # the channel under the tube where the pin runs
    f = cut(f, np.maximum(np.maximum(az - 6.4, b.y + 8), np.maximum(-33 - b.y, 150 - b.x)), 0.8)
    # two long slots on each side
    pill = lambda x0, y0, w, h: np.hypot(np.maximum(np.abs(b.x - x0) - w, 0), np.maximum(np.abs(b.y - y0) - h, 0)) - 2.2
    f = cut(f, np.maximum(np.minimum(pill(36, -17, 9.6, 0.4), pill(119, -17, 11, 0.4)), 17.4 - az), 0.6)
    # a thin line where the two halves of the mold meet the name
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 77) - 17, np.abs(b.y + 17) - 1.5), 20.2 - az), 0.2)
    m["poly"].append(skin(b, f, 90000))
    # the open triangle under it: stiff lips around a thin wall
    b = Block((14, -118, -13), (182, -18, 13), 0.5)
    az = np.abs(b.z)
    d = np.maximum(flat(b, FRAME), -flat(b, HOLE))
    f = both(d, az - 4.6 - 5.4 * ramp(-3.2, -2.2, d) - 0.6 * ramp(-60, -110, b.y), 0.8)
    # slots along the slanted leg, and the sling loop at the toe
    along, over = (b.x - 112) * 0.84 + (b.y + 66) * 0.54, (b.x - 112) * -0.54 + (b.y + 66) * 0.84
    f = cut(f, np.hypot(np.maximum(np.abs(along + 4) - 13, 0), over) - 2.6, 0.6)
    f = cut(f, np.hypot(np.maximum(np.abs(b.x - 44) - 6, 0), b.y + 106) - 2.4, 0.6)
    m["poly"].append(skin(b, f, 90000))
    # the lever sits inside the triangle, out of the way
    b = Block((66, -54, -11), (126, -26, 11), 0.4)
    d = flat(b, LEVER)
    f = both(d, np.abs(b.z) - 8.4, 1.4)
    f = f + 0.5 * (np.abs((b.x / 2.6) % 1 - 0.5) < 0.24) * (d > -1.6) * (b.x < 92) * (b.y < -42)
    m["poly"].append(skin(b, f, 18000))
    m["studs"] += [screw((116, -38, w * 9.4), 2.4, w, 0.8, 0.8) for w in (1, -1)] + [screw((122, -56, w * 9.6), 1.7, w, 0.8, 0.8) for w in (1, -1)]
    # the pad on the back
    b = Block((3, -117, -20), (28, 20, 20), 0.45)
    lim = np.interp(b.y, [-114, -100, -60, -20, 6, 14, 18], [11, 13.6, 16, 18.4, 18, 13, 6])
    f = both(flat(b, PAD), np.abs(b.z) - lim, 1.8)
    # fine lines across the back only, and the seam that runs around the side
    f = f + 0.3 * groove(b.y, 4.2, 0.3) * ramp(2.6, 1.6, -flat(b, PAD)) * ramp(13, 11, np.abs(b.z)) * (b.x < 18)
    m["rubber"].append(skin(b, f, 30000))


# ---- the grip ----
# the photo leans the grip a few degrees more than it sits on a rifle
def photo(pts, lean=np.radians(5)):
    out = []
    for px, py in pts:
        x, y = (px - 400) / 5.2, -(py - 730) / 5.2
        out.append((266 + x * np.cos(lean) - y * np.sin(lean), -46 + x * np.sin(lean) + y * np.cos(lean)))
    return out


GRIP = draw(photo([(236, 700), (262, 680), (308, 690), (334, 736), (460, 727), (488, 748), (495, 880), (456, 905), (440, 950), (405, 1060), (370, 1140), (378, 1184), (360, 1220), (138, 1162), (128, 1126), (172, 1036), (262, 830), (283, 790), (276, 755), (240, 722)]),
            [5, 5, 6, 5, 2, 4, 3, 8, 12, 20, 8, 3, 3, 3, 4, 20, 20, 10, 8, 4])
ROUGH = draw(photo([(285, 850), (400, 850), (398, 900), (345, 1080), (215, 1110), (205, 1070), (268, 900)]), [5, 6, 8, 6, 6, 8, 12])


# where the pits go: a grid with every spot nudged and turned a little
def pits():
    r = np.random.default_rng(4)
    out = np.zeros(s.shape, np.float32)
    for i, x in enumerate(np.arange(222, 282, 1.9)):
        for y in np.arange(-146, -62, 2.1) + (i % 2) * 1.05:
            cx, cy, t = x + r.uniform(-0.5, 0.5), y + r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.9)
            a, c = (int((k - l) / s.step) for k, l in zip((cx, cy), s.low))
            box = (slice(a - 7, a + 8), slice(c - 7, c + 8))
            u, v = s.a[box] - cx, s.b[box] - cy
            far = np.hypot((u * np.cos(t) + v * np.sin(t)) / 0.95, (v * np.cos(t) - u * np.sin(t)) / 0.55)
            out[box] = np.maximum(out[box], np.clip(1.25 - far, 0, 1))
    return out


PITS = pits()


def grip(m):
    b = Block((212, -156, -17), (292, -30, 17), 0.4)
    d = flat(b, GRIP)
    half = np.interp(b.y, [-152, -130, -100, -75, -55, -42, -34], [15.0, 14.6, 14.0, 13.6, 13.0, 12.0, 10.6])
    t = np.clip(-d / 9.0, 0, 1)
    f = both(d, (np.abs(b.z) - half + half * 0.4 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.84, 1.0)
    p = flat(b, ROUGH)
    # how far above the slanted bottom edge
    up = b.y + 140.5 + 0.168 * (b.x - 266.5)
    # tiny pits scattered over the middle, no two lined up, and shallow grooves down the front and the back
    f = f + 0.42 * flat(b, PITS) * ramp(0.4, -1.2, p) * (np.abs(b.z) > 6)
    f = f + 0.55 * groove(b.y, 3.1, 0.6) * ramp(-7.5, -5.0, d) * ramp(0.6, 1.8, p) * ramp(-76, -79, b.y) * ramp(4, 7, up)
    m["poly"].append(skin(b, f, 90000))
    # the little door in the bottom
    b = Block((222, -146, -13), (268, -128, 13), 0.4)
    up = b.y + 140.5 + 0.168 * (b.x - 266.5)
    m["rubber"].append(skin(b, both(both(np.abs(up - 0.6) - 1.1, np.abs(b.z) - 9.6, 0.6), np.abs(b.x - 245) - 16, 0.6), 6000))


# ---- the magazine ----
# the front and back edge both follow the same big circle once they're out of the rifle
def magazine(m):
    b = Block((330, -222, -14), (436, -20, 14), 0.5)
    drop = np.maximum(-86 - b.y, 0)
    x = b.x - 0.00125 * drop ** 2 - 0.045 * drop
    az = np.abs(b.z)
    low = -210 + 0.30 * (b.x - 390)
    # it steps out by a hair right under the rifle and stays one piece all the way
    out = ramp(-83, -86, b.y)
    f = both(both(np.abs(x - 376.6) - 29.2 - 0.4 * out, az - 11.0 - 0.5 * out, 2.0), np.maximum(low - b.y, b.y + 24), 0.8)
    # two columns of shallow square panels, one half a step lower than the other. plain near the bottom
    left, right = np.abs(x - 363.4) - 10.6, np.abs(x - 389.6) - 10.6
    step = lambda move: np.abs((drop + move) % 24.0 - 12.0) - 9.6
    room = lambda top, end: np.maximum(top - drop, drop - end)
    panel = np.minimum(both(left, np.maximum(step(-5), room(5, 77)), 2.0), both(right, np.maximum(step(-17), room(17, 89)), 2.0))
    f = f + 0.75 * ramp(0.25, -0.45, panel) * (az > 7)
    # a few grips along the front and back edge
    f = f + 0.35 * groove(drop, 12.0, 0.25) * ramp(26.5, 28, np.abs(x - 376.6)) * out * (b.y > low + 14)
    m["poly"].append(skin(b, f, 90000))
    # the floor plate sticks out a little all the way around
    b = Block((334, -228, -16), (440, -188, 16), 0.45)
    drop = np.maximum(-86 - b.y, 0)
    x = b.x - 0.00125 * drop ** 2 - 0.045 * drop
    low = -210 + 0.30 * (b.x - 390)
    f = both(both(np.abs(x - 376.6) - 31.6, np.abs(b.z) - 12.8, 2.4), np.maximum(low - 4 - b.y, b.y - low - 7), 1.2)
    m["poly"].append(skin(b, f, 20000))
