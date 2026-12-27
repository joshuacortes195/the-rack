# an excalibur revx recurve crossbow, cocked with a bolt on the rail. x runs from the butt to the foot loop, y up with zero at the middle of the bolt, z toward the right hand side. millimetres
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

from bake import bake, save
from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import screw, slab, smooth, swap
from wood import cloud, grain

FLAT = (np.eye(3) * 0.001, np.zeros(3))
s = Sheet((-4, -176), (845, 40), 0.25)
arc = lambda *p, n=30: curve(list(p), n, closed=False)

# the stock from the side, all the way around, and the three openings in it
OUT = s.outline(rounded([(1.6, -4), (4, 1.4), (39.4, 1.8), (42.4, 7), (51, 19.6), (66, 16.6), (130, 16.6), (170, 19.8), (203, 20.2), (210, 16), (221, 8.6), (228, 9), (237, 15), (262, 15), (290, -30), (440, -36), (568, -36.6), (588, -41.6), (603, -48), (608, -56), (604.6, -68), (604.6, -88), (600, -92.4), (590, -98), (583, -106), (570, -102.4), (480, -104.4), (469, -101), (461, -92), (455, -82), (446, -79.6), (436, -81.4), (427, -90), (420, -102), (413, -105.4), (404, -102.6), (388, -94.4), (371, -90), (361, -92), (358, -102), (353.6, -108), (354, -116), (343.4, -126), (340.6, -139), (333, -146), (331.6, -161), (328, -164), (317, -164), (304, -160), (290, -155), (250, -139.4), (212, -124), (201, -120.6), (194.4, -123), (187, -125.8), (179.6, -122), (172, -117.6), (151, -120.8), (145, -118.4), (131, -110), (84, -118.4), (80.6, -131), (74, -136), (33, -144.8), (27, -141.6), (21, -131), (8, -130.4), (2.6, -126), (3.8, -80), (3, -40)],
                         [5, 4, 3, 6, 4, 12, 30, 30, 5, 6, 8, 8, 6, 1, 1, 1, 12, 14, 8, 5, 6, 5, 3, 4, 3, 5, 6, 8, 6, 6, 6, 8, 8, 6, 5, 12, 10, 6, 8, 3, 3, 8, 8, 5, 3, 3, 3, 8, 12, 30, 40, 40, 10, 3, 4, 5, 8, 8, 6, 5, 4, 6, 6, 5, 5, 8, 6, 30, 30]))
BUTT = s.outline(curve([(24, -12.6), (50, -12.2), (75, -19), (100, -26), (126, -33), (138, -36.4), (147, -45), (152, -58), (156.6, -71), (161.6, -80), (160.4, -87), (154, -89), (130, -91), (120, -95), (110, -102.4), (90, -105), (60, -108), (30, -111.6), (23, -109), (19.4, -99), (20.6, -84), (18.8, -73), (20.6, -60), (18.8, -48), (20.4, -36), (18.4, -25), (19.2, -16)], 420))
THUMB = s.outline(curve([(222, -60), (250, -60), (280, -60), (306, -60), (318, -62), (326, -69), (327, -78), (318, -90), (303, -108), (293.6, -122), (287, -129.4), (278, -130.6), (262, -125.4), (234, -114.6), (208, -104.8), (201, -98.6), (200.4, -90), (206, -80), (212.6, -68), (216.4, -62.4)], 420))
GUARD = s.outline(curve([(375, -60.6), (396, -60.4), (415, -60.8), (423, -66), (424.6, -76), (419.6, -90), (414, -96), (406, -95), (392, -89.6), (375, -86.8), (367.4, -81), (365.4, -71), (368, -63.4)], 300))
# where it's rubber instead: the cheek piece, the back of the grip and the ribbed fore end
CHEEK = s.outline(np.vstack([[(38, 30), (42.6, 6.8)], arc((50, 4.4), (60, 0.8), (70, -2), (84, -2.2), (97, -2), (106, -0.4), (118, 3.8), (134, 5.6), (152, 7.6), (178, 12.4), (208, 17.6)), [(214, 30)]]))
PALM = s.outline(curve([(333, -79), (349, -79), (361, -86.6), (358.6, -96), (350, -103), (345, -116), (338, -122), (334, -137), (326, -143), (324, -152), (310, -149.6), (295, -146.6), (290, -141), (303, -122), (318, -104), (329, -88)], 300))
FORE = s.outline(rounded([(450, -79), (590, -79), (593, -93), (588, -110), (450, -110)], [1, 3, 2, 1, 1]))
RIBS = s.outline(rounded([(466, -82), (586, -82), (586, -93.6), (472, -93.6)], 1.5))


def flat(b, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return s.read(field, x, y)[:, :, None]


# ---- camo: bark, with branches and dead leaves drawn over it. it repeats, so it can cover anything ----
WIDE, TALL, DOTS = 420, 300, 5


def tangle(seed):
    r = np.random.default_rng(seed)
    size = (WIDE * DOTS, TALL * DOTS)
    twig, edge, leaf, vein = (Image.new("L", size, 0) for _ in range(4))
    pens = [ImageDraw.Draw(i) for i in (twig, edge, leaf, vein)]

    # draws over the sides too, so the pattern has no seams
    def poly(pen, p, ink=255):
        for dx in (-WIDE, 0, WIDE):
            for dy in (-TALL, 0, TALL):
                q = (p + [dx, dy]) * DOTS
                if q[:, 0].max() > 0 and q[:, 0].min() < size[0] and q[:, 1].max() > 0 and q[:, 1].min() < size[1]:
                    pen.polygon([tuple(v) for v in q], fill=ink)

    def branch(at, turn, long, thick, deep):
        n = max(6, int(long / 5))
        way = np.cumsum(r.normal(0, 0.09, n)) + turn
        spots = np.vstack([[at], at + np.cumsum(np.column_stack([np.cos(way), np.sin(way)]) * long / n, axis=0)])
        side = np.column_stack([-np.sin(np.append(way, way[-1])), np.cos(np.append(way, way[-1]))])
        w = np.linspace(thick, thick * 0.35, n + 1)[:, None]
        poly(pens[1], np.vstack([spots + side * w * 0.95 + 0.3, (spots - side * w * 0.95 + 0.3)[::-1]]))
        poly(pens[0], np.vstack([spots + side * w * 0.6, (spots - side * w * 0.6)[::-1]]))
        if deep:
            for k in r.integers(2, n, 3):
                branch(spots[k], way[min(k, n - 1)] + r.choice([-1, 1]) * r.uniform(0.4, 0.9), long * r.uniform(0.25, 0.5), float(w[k, 0]) * 0.6, deep - 1)
    for _ in range(24):
        branch(r.uniform([0, 0], [WIDE, TALL]), r.uniform(-0.6, 0.6) + r.choice([0, np.pi, 1.2]), r.uniform(70, 170), r.uniform(1.0, 2.6), 2)
    # leaves with lobes, like oak
    for _ in range(20):
        at, turn, big = r.uniform([0, 0], [WIDE, TALL]), r.uniform(0, 6.3), r.uniform(8, 14)
        a = np.linspace(0, 2 * np.pi, 90, endpoint=False)
        far = big * (0.62 + 0.24 * np.cos(a) ** 2 + 0.17 * np.cos(7 * a + 0.4) + r.normal(0, 0.012, 90))
        p = np.column_stack([far * np.cos(a) * 1.35, far * np.sin(a) * 0.8])
        c, d = np.cos(turn), np.sin(turn)
        spin = np.array([[c, d], [-d, c]])
        poly(pens[2], p @ spin + at, int(r.uniform(150, 255)))
        poly(pens[3], np.array([(-big * 1.5, -0.3), (big, -0.15), (big, 0.15), (-big * 1.5, 0.3)]) @ spin + at)
    soft = lambda i: np.asarray(i.filter(ImageFilter.GaussianBlur(0.9)), np.float32).T / 255
    return [soft(i) for i in (twig, edge, leaf, vein)]


DRAWN = tangle(21)


def camo(u, v, green=0.25):
    at = [np.asarray(u) * DOTS % (WIDE * DOTS), np.asarray(v) * DOTS % (TALL * DOTS)]
    twig, edge, leaf, vein = (ndimage.map_coordinates(i, at, order=1, mode="grid-wrap")[:, None] for i in DRAWN)
    warp = 5 * cloud(u, v, 40, 60, 2)
    patch = cloud(u + warp, v, 30, 46, 3)
    crack = ramp(0.1, 0.95, cloud(u + warp, v + warp, 5.2, 21, 3) + 0.55 * cloud(u - warp, v, 44, 60, 2))
    fine = cloud(u + 0.4 * warp, v, 1.5, 6.5, 2)
    tan, brown, dark, moss = np.array([0.270, 0.200, 0.148]), np.array([0.112, 0.074, 0.052]), np.array([0.026, 0.021, 0.018]), np.array([0.085, 0.092, 0.030])
    t = np.clip(0.42 + 0.7 * patch, 0, 1)[:, None]
    c = brown + (tan - brown) * t
    c = c * (1 + 0.20 * np.clip(fine, -1.6, 1.6))[:, None]
    c = c + (moss - c) * (green * ramp(0.7, 1.5, cloud(u, v + warp, 34, 30, 2)) * (0.7 + 0.3 * np.clip(fine, -1, 1)))[:, None]
    c = c + (dark - c) * (crack * (0.92 - 0.3 * t[:, 0]))[:, None]
    c = c * (1 - 0.7 * edge)
    rust, pale = np.array([0.33, 0.165, 0.080]), np.array([0.40, 0.285, 0.205])
    blade = (rust + (pale - rust) * np.clip(leaf * 2.4 - 1.35, 0, 1)) * (1 + 0.12 * np.clip(fine, -1.5, 1.5))[:, None]
    c = c + (blade - c) * np.clip(leaf * 2, 0, 1)
    c = c * (1 - 0.45 * vein * np.clip(leaf * 2, 0, 1))
    c = c + (np.array([0.42, 0.33, 0.25]) * (1 + 0.16 * np.clip(fine, -1.6, 1.6))[:, None] - c) * twig
    return np.clip(c, 0.004, 1).astype(np.float32)


def half_stock(b):
    # a slim frame at the back, a belly where the cocking gear sits, and a wide shelf that keeps fingers under the rail
    slim = np.interp(b.x, [0, 40, 130, 165, 235, 270, 330, 440], [14.4, 14.6, 14.8, 21, 22.6, 20, 18.4, 18]).astype(np.float32)
    slim = slim - np.interp(b.y, [-104, -84], [7.4, 0]).astype(np.float32) * ramp(140, 165, b.x) * ramp(290, 262, b.x)
    slim = slim - 3.4 * ramp(-60, -84, b.y) * ramp(362, 372, b.x) * ramp(440, 425, b.x)
    slim = slim - 1.6 * ramp(-70, -84, b.y) * ramp(270, 300, b.x) * ramp(366, 356, b.x)
    shelf = 20 * ramp(456, 484, b.x) * ramp(612, 578, b.x)
    return slim + shelf * np.interp(b.y, [-72, -58, -46, -36], [0, 0.55, 1, 0.92]).astype(np.float32)


def stock(b):
    d = flat(b, OUT)
    hand = ramp(286, 300, b.x) * ramp(368, 356, b.x) * ramp(-62, -84, b.y)
    f = both(d, (np.abs(b.z) - half_stock(b)) * 0.9, 5.0)
    # the grip is rounder than the rest
    round_ = both(d, (np.abs(b.z) - 16.6 + 9 * (1 - np.sqrt(np.clip(1 - (1 - np.clip(-d / 13, 0, 1)) ** 2, 0, 1)))) * 0.85, 2)
    f = f + (np.maximum(f, round_) - f) * hand
    for hole, soft in ((BUTT, 4), (THUMB, 5), (GUARD, 3)):
        f = cut(f, flat(b, hole), soft)
    # room for the rail
    rail = np.maximum(np.abs(b.z) - 17.8, np.maximum(-35.4 - b.y, 247.4 - b.x + 1.02 * np.clip(-13 - b.y, 0, None)))
    f = cut(f, rail, 0.3)
    # rubber stands a little proud, with a rib every few millimetres on the fore end
    soft = np.minimum(np.minimum(flat(b, CHEEK), flat(b, PALM)), flat(b, FORE))
    f = f - 0.7 * np.clip(-soft / 0.5, 0, 1) * (f > -4)
    lean = (b.x + 0.35 * b.y) / 8.3 % 1
    f = f + 1.6 * np.clip(-flat(b, RIBS) / 1, 0, 1) * np.clip(1 - np.abs(lean - 0.5) / 0.16, 0, 1) * (np.abs(b.z) > 10)
    # the little loop for a sling
    return cut(f, np.hypot(b.x - 187.4, b.y + 120.6) - 2.0, 0.4)


# middle line of one limb seen from above, how tall it is and how thick
LIMB = curve([(722, -6), (722, 12), (721.6, 30), (720, 60), (716, 90), (710.6, 114), (701, 137), (686.4, 157), (668, 171.4), (645, 180), (620, 186), (597, 190.4), (578, 197), (563, 208), (551.6, 222), (543, 238), (537.6, 249), (533, 258)], 260, closed=False)
FAR = np.append(0, np.cumsum(np.hypot(*np.diff(LIMB, axis=0).T)))
END = FAR[-1]
tall = smooth((0, 14), (24, 15), (50, 20), (90, 24.6), (190, 24.6), (225, 23), (270, 16.4), (END - 34, 12.4), (END - 28, 12.2), (END, 12.2))
deep = smooth((0, 5), (120, 4.8), (260, 4.2), (END - 40, 4.0), (END - 30, 5.2), (END - 22, 6.8), (END - 5, 6.6), (END, 5.4))


# for every spot seen from above: how far along the limb it is and how far off its middle
def along(x, z):
    far, off = np.zeros(x.shape, np.float32), np.full(x.shape, 1e9, np.float32)
    for (a, b), start in zip(zip(LIMB[:-1], LIMB[1:]), FAR[:-1]):
        d = b - a
        long = np.hypot(*d)
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / long ** 2, 0, 1)
        gone = np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1])
        near = gone < off
        far, off = np.where(near, start + t * long, far), np.where(near, gone, off)
    return far, off


def revx(out):
    def look(p, n, side):
        x, y, z = p.T
        count = len(p)
        c = camo(x + 0.35 * z + np.where(z > 0, 0, 180), y + 0.45 * np.abs(z) + 200)
        fine = grain.read(x * 4, y * 4 + z * 4, 1.0)
        paint = {"color": c, "metal": np.zeros(count, np.float32), "rough": (0.52 + 0.03 * fine).astype(np.float32), "coat": np.zeros(count, np.float32), "height": np.zeros(count, np.float32)}
        soft = np.minimum(np.minimum(s.read(CHEEK, x, y), s.read(PALM, x, y)), s.read(FORE, x, y))
        swap(paint, -soft / 0.2, (0.026, 0.027, 0.029), 0.7)
        paint["height"] += (0.02 * fine * np.clip(-soft, 0, 1)).astype(np.float32)
        paint["color"] *= (1 - 0.5 * np.clip(1 - np.abs(soft) / 0.35, 0, 1))[:, None]
        # the seam where the two halves of the shell meet
        seam = np.clip(1 - np.abs(z) / 0.22, 0, 1) * (soft > 0)
        paint["height"] -= 0.12 * seam.astype(np.float32)
        paint["color"] *= (1 - 0.35 * seam)[:, None]
        return paint
    parts = {}
    for name, x0, x1, y0, y1, wide, a, z, count in (("back", -2, 262, -150, 24, 26, -9e9, 242, 30000), ("front", 228, 612, -168, 18, 42, 242, 9e9, 40000)):
        b = Block((x0, y0, -wide), (x1, y1, wide), 0.7)
        parts[name] = bake(b, stock(b).astype(np.float32), look, count, 2048, front=(0.8, 0.9, 1.25), keep=lambda c, a=a, z=z: (c[:, :, 0].max(axis=1) >= a) & (c[:, :, 0].min(axis=1) <= z))

    # both limbs are one piece here, so the pattern doesn't repeat from side to side
    b = Block((524, -31, -268), (730, 25, 268), 0.75)
    x, z = np.broadcast_arrays(b.x[:, 0, :], b.z[:, 0, :])
    far, off = along(x, np.abs(z))
    far, off = far[:, None, :], off[:, None, :]
    f = both((np.abs(b.y + 3) - tall(far)) * 0.95, off - deep(far), 2.6)
    # the block on the tip steps in twice, with a groove for the string
    step = both(np.abs(far - END + 21) - 5, np.maximum(np.abs(b.y + 3) - 16.6, off - 6.6), 2.4)
    f = join(f, step, 1.0)
    f = cut(f, np.hypot(far - END + 10.5, off - 7.4) - 2.0, 0.6)

    def skinned(p, n, side):
        x, y, z = p.T
        far, _ = along(x, np.abs(z))
        c = camo(far + np.where(z > 0, 90, 260), y * 1.0 + 0.3 * x, 0.7)
        count = len(p)
        return {"color": c * 1.12, "metal": np.zeros(count, np.float32), "rough": np.full(count, 0.42, np.float32), "coat": np.zeros(count, np.float32), "height": np.zeros(count, np.float32)}
    parts["bow"] = bake(b, f.astype(np.float32), skinned, 32000, 2048, front=(1.1, 0.8, 1.1))
    for p in parts.values():
        p["pictures"]["orm"] = p["pictures"]["orm"][::2, ::2]
    print("camo", save(f"{out}/revx-stock.glb", parts, FLAT) // 1024, "KB")

    m = {}
    # ---- the rail, and the scope mount that comes up over the string ----
    body = s.outline(rounded([(248, 4), (255, 12.4), (277, 25.4), (291, 26), (299.4, 30.4), (427, 30.4), (427, 19.4), (423.6, 17.4), (405, 15.6), (363, 15.2), (363, 5.6), (357, 4.2), (341, 3.4), (333, -3.2), (712, -3.2), (712, -31), (703, -33.4), (694.6, -50), (688.6, -56.8), (608.6, -56.8), (607, -48), (590, -39), (572, -35.8), (281, -35.8), (249, -13)],
                              [5, 5, 4, 3, 1, 0.6, 2, 2, 3, 0.6, 1.5, 2, 1.5, 0.6, 0.6, 2, 6, 5, 3, 1, 5, 8, 6, 2, 5]))
    b = Block((245, -59, -20), (714, 32, 20), 0.6)
    half = 17.4 - 4.2 * ramp(12, 17, b.y) - 2.6 * ramp(24.6, 25.6, b.y) - 1.4 * ramp(-3.6, -2.2, b.y)
    f = both(flat(b, body), (np.abs(b.z) - half) * 0.85, 0.9)
    # teeth across the mount
    k = (b.x - 304.4) % 9.72
    f = cut(f, np.maximum(np.maximum(np.abs(k - 4.86) - 2.6, 27.7 - b.y), 300 - b.x), 0.2)
    # the groove the bolt lies in, the space for the string and the long slot in each side
    f = cut(f, np.maximum(np.hypot(b.y - 0.6, b.z) - 5.2, 333 - b.x), 0.4)
    f = cut(f, both(np.maximum(332 - b.x, b.x - 364), np.abs(b.y - 1.2) - 3.9, 1.2), 0.4)
    f = cut(f, both(both(np.abs(b.x - 523.4) - 23.8, np.abs(b.y + 27) - 8.2, 8), 11.4 - np.abs(b.z), 0.4), 0.6)
    # plates let into the sides over the trigger, a round cover, and a thin line down the flat
    plate = s.outline(rounded([(277.4, -2.4), (276, 4), (283, 13), (292, 14.2), (361, 14.2), (361, 6.4), (340, 3.6), (331, -2.4)], [1, 6, 5, 3, 2, 2, 3, 1]))
    f = cut(f, np.maximum(np.abs(flat(b, plate)) - 0.35, half - 0.8 - np.abs(b.z)), 0.2)
    ring = np.hypot(b.x - 639, b.y + 35)
    f = cut(f, np.maximum(np.abs(ring - 7.7) - 0.35, half - 0.8 - np.abs(b.z)), 0.2)
    m["receiver"] = [skin(b, f, 80000)]
    b = Block((267, 0, -19), (277, 14, 19), 0.35)
    m["gold"] = skin(b, both(both(np.abs(b.x - 271.4) - 1.6, np.abs(b.y - 6.6) - 5.2, 0.6), np.abs(b.z) - 17.6, 0.5), 2500)
    m["studs"] = [screw((x0, y0, w * 17.3), r0, w, 0.5, 0.7) for x0, y0, r0 in ((294.6, 8.8, 5), (311.6, 3.4, 3.6), (357.4, 9.8, 3.4), (326.4, 1.2, 2.0), (285.4, 6, 1.8)) for w in (1, -1)]

    # ---- riser: a stepped block that holds the limbs, with a tunnel for the bolt ----
    r = Sheet((664, -4), (736, 86), 0.25)
    top = r.outline(rounded([(676, -3), (676, 21), (683, 40), (688, 62), (689.4, 70), (691, 81.6), (708, 81.6), (715, 76), (716.6, 60), (717, -3)], [1, 1, 2, 2, 1, 2, 2, 1, 1, 1]))
    b = Block((670, -34, -86), (735, 26, 86), 0.7)
    x, z = np.broadcast_arrays(b.x[:, 0, :], np.abs(b.z[:, 0, :]))
    d = r.read(top, x, z)[:, None, :]
    az = np.abs(b.z)
    high = np.interp(az, [0, 24, 25.4, 44, 45.4, 64, 65.4, 86], [21.4, 21.4, 23.4, 23.4, 21.4, 20.4, 18.4, 17]).astype(np.float32)
    f = both(d, np.abs(b.y + 3) - high, 1.4)
    # pockets cut into the back, so it's a frame and not a brick
    for z0, z1 in ((22, 40), (45, 60)):
        f = cut(f, both(np.maximum(z0 - az, az - z1), np.maximum(np.abs(b.y + 3) - 13, b.x - 706), 2.4), 1.0)
    # the caps over the limbs at the front, and the lips that hold them from above and below
    cap = both(both(np.abs(b.x - 729) - 2.6, az - 46, 2), np.abs(b.y + 3) - 13.4, 2)
    lips = both(both(np.abs(b.x - 721) - 8, np.maximum(20 - az, az - 34), 1.6), np.abs(np.abs(b.y + 3) - 20.4) - 2.6, 1)
    f = join(join(f, cap, 0.8), lips, 0.8)
    f = cut(f, np.hypot(b.y - 0.6, b.z) - 11.5, 1.0)
    f = cut(f, np.maximum(np.abs(b.z) - 11.5, 0.6 - b.y), 1.0)
    m["riser"] = [skin(b, f, 42000)]
    # posts with ribbed rubber ends that stop the string
    xs = np.linspace(634, 690, 40)
    post = tube(np.array([(x, 0.6, 65.5) for x in xs]), np.interp(xs, [634, 648, 658, 672, 680, 690], [8.6, 8.4, 6, 5.6, 7.4, 8.6]), 40)
    m["riser"] += [post, mirror(post, 2)]
    b = Block((604, -19, 46), (638, 20, 85), 0.5)
    off = np.hypot(b.y - 0.6, b.z - 65.5)
    wave = np.abs((b.x - 607) / 7.4 % 1 - 0.5) * 2
    f = both(off - 16.4 + 3.4 * ramp(0.72, 1, wave) * (b.x > 611), np.abs(b.x - 621.6) - 14.6, 2.4)
    stop = skin(b, f, 9000)
    m["rubber"] = [stop, mirror(stop, 2)]

    # ---- the foot loop: flat bar bent into a stirrup, leaning down toward the front ----
    q = Sheet((722, -4), (842, 82), 0.25)
    path = curve([(728, 36), (733, 39), (739, 45.6), (748, 54), (762, 63.6), (776, 71), (786, 72.6), (816, 72.6), (826, 70), (831.6, 62), (832, 50), (832, 20), (832, -6)], 200, closed=False)
    b = Block((722, -46, -82), (841, -16, 82), 0.7)
    x, z = np.broadcast_arrays(b.x[:, 0, :], np.abs(b.z[:, 0, :]))
    near = np.min([np.hypot(x - a, z - c) for a, c in path], axis=0)[:, None, :]
    mid = np.interp(b.x, [728, 836], [-27, -35.6])
    grip = 0.7 * np.cos(b.z / 14.5 * 2 * np.pi) * ramp(50, 44, np.abs(b.z)) * (b.x > 815) * (b.x < 832)
    f = both(near - np.interp(b.x, [728, 770, 815, 830], [4.2, 4.4, 4.8, 6]) + grip, np.abs(b.y - mid) - 6.6, 2.4)
    m["knobs"] = [skin(b, f, 16000)]
    b = Block((712, -38, -46), (737, 2, 46), 0.5)
    foot = both(both(np.abs(b.x - 727.6) - 6.4, np.abs(np.abs(b.z) - 35) - 7.4, 2), np.maximum(b.y + 14, -34 - b.y), 2)
    m["riser"].append(skin(b, foot, 5000))
    m["studs"] += [tube(np.array([(x, -3, w * 37) for x in (731, 734.6, 735.4)]), np.array([8.4, 8.4, 7.4]), 32) for w in (1, -1)]
    m["studs"] += [skin(c, both(np.hypot(c.y + 3, np.abs(c.z) - 37) - 8.2, np.abs(c.x - 733) - 2.6, 0.6), 2500) for c in [Block((729, -13, -47), (737, 7, 47), 0.5)]]

    # ---- string, from tip to tip through the latch, wound with thread at the ends and the middle ----
    ends = LIMB[np.searchsorted(FAR, END - 10.5)] - np.array([5.4, 2.0])
    run = lambda t: np.column_stack([344 + (ends[0] - 344) * t, -0.4 - 2.6 * t, 7 + (ends[1] - 7) * t])
    side_ = [tube(run(np.linspace(0.15, 0.8, 30)), 1.35, 14)]
    wound = [tube(run(np.linspace(0, 0.15, 20)), 2.1, 16), tube(run(np.linspace(0.8, 1, 20)), 2.0, 16)]
    m["strings"] = glue(*side_, *[mirror(p, 2) for p in side_])
    m["servings"] = glue(*wound, *[mirror(p, 2) for p in wound], tube(np.array([(344, -0.4, z) for z in np.linspace(-7, 7, 12)]), 2.1, 16))
    # rubber stars on the string that quiet it
    mid = run(np.array([0.41]))[0]
    b = Block(tuple(mid - 17), tuple(mid + 17), 0.45)
    way = (ends - np.array([344, 7])) / np.hypot(*(ends - np.array([344, 7])))
    a, c, d = (b.x - mid[0]) * way[0] + (b.z - mid[2]) * way[1], -(b.x - mid[0]) * way[1] + (b.z - mid[2]) * way[0], b.y - mid[1]
    t = np.arctan2(d, c)
    star = both(np.hypot(c, d) - 5.2 - 9.4 * np.abs(np.cos(2 * t)) ** 5, np.abs(a) - 3.4, 1.4)
    whisk = skin(b, star * 0.6, 5000)
    m["rubber"] += [whisk, mirror(whisk, 2)]

    # rubber bands around the limbs, with two pairs of knobs each
    k = np.searchsorted(FAR, 219)
    at, way = LIMB[k], (LIMB[k + 1] - LIMB[k]) / np.hypot(*(LIMB[k + 1] - LIMB[k]))
    out_ = np.array([-way[1], way[0]]) * -1
    b = Block((at[0] - 42, -36, at[1] - 42), (at[0] + 42, 30, at[1] + 42), 0.6)
    u, v = (b.x - at[0]) * way[0] + (b.z - at[1]) * way[1], (b.x - at[0]) * out_[0] + (b.z - at[1]) * out_[1]
    band = cut(both(both(np.abs(u) - 7.4, np.abs(v) - 8.2, 2), np.abs(b.y + 3) - 27, 3), both(np.abs(v) - 4.2, np.abs(b.y + 3) - 23, 1), 0.3)
    for y0 in (8, -19):
        arm = both(np.hypot(u, b.y - y0) - 4.2, np.abs(v) - 26, 1)
        ball = np.sqrt(u ** 2 + (b.y - y0) ** 2 + (np.abs(v) - 27.4) ** 2) - 9.4
        ball = cut(ball, np.abs(np.abs(v) - 27.4) - 0.9 + 3 * np.clip(9.0 - np.hypot(u, b.y - y0) - 1.6, 0, 1), 1.0)
        band = join(band, cut(join(arm, ball, 1.4), both(np.abs(v) - 4.2, np.abs(b.y + 3) - 23, 1), 0.3), 1.0)
    pair = skin(b, band, 16000)
    m["rubber"] += [pair, mirror(pair, 2)]
    # soft fins inside the curl of each limb
    w = Sheet((528, 156), (616, 212), 0.2)
    fin = w.outline(rounded([(536, 231), (556, 206.4), (580, 194.6), (605, 188.4), (606, 184), (596, 183.6), (579, 167.4), (573.6, 167.6), (568.6, 175.6), (575, 183), (567, 182), (561.6, 185.6), (566, 191.6), (558.4, 191.4), (553.6, 197), (556, 201.6)], [0.5, 1, 6, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1]))
    hole = w.outline(rounded([(577.6, 173), (589.6, 184.6), (579.6, 186.4), (573.6, 176)], 1.4))
    b = Block((534, -15, 160), (612, 9, 212), 0.5)
    x, z = np.broadcast_arrays(b.x[:, 0, :], b.z[:, 0, :])
    f = cut(both(w.read(fin, x, z)[:, None, :], np.abs(b.y + 3) - 9.6, 1.2), w.read(hole, x, z)[:, None, :], 0.6)
    fins = skin(b, f, 7000)
    m["rubber"] += [fins, mirror(fins, 2)]

    # ---- small parts on the stock ----
    b = Block((160, -76, 12), (197, -38, 39), 0.45)
    a = np.hypot(b.x - 178.6, b.y + 57)
    turn = (b.x - 178.6) * 0.82 + (b.y + 57) * 0.57
    f = both(a - 16.4, b.z - 28, 1.0)
    bar = both(both(np.abs(turn) - 8.2, a - 16.2, 1.2), b.z - 37, 1.4)
    f = cut(join(f, bar, 0.6), np.maximum(np.abs(np.abs(turn) - 5.6) - 0.6, 36.2 - b.z), 0.2)
    f = cut(f, np.maximum(a - 2.4, 35 - b.z), 0.3)
    m["knobs"].append(skin(b, both(f, 14 - b.z, 0.2), 9000))
    width = lambda x, y: float(half_stock(type("P", (), {"x": np.array([[[x]]], np.float32), "y": np.array([[[y]]], np.float32), "z": 0})).ravel()[0])
    m["studs"] += [screw((x0, y0, w * (width(x0, y0) - (0.5 if y0 > -90 or x0 < 170 else -0.7))), r0, w, 0.7, 0.9) for x0, y0, r0 in ((9.4, -5.4, 3.7), (12.6, -120, 3.9), (124, -100.2, 4.3), (159.6, -19, 4.1), (235.6, 5.2, 4.4), (183.4, -93, 4.4), (160, -46, 2.2), (196.8, -46.4, 2.2), (178.6, -78.6, 2.2), (251, -46, 2.2), (566, -51.2, 2.8)) for w in (1, -1)]
    # the crank handle parked in the butt, and the arm it folds onto
    grip = s.outline(rounded([(29, -138), (36, -164), (41.6, -170.6), (60, -170), (72, -164), (79, -157.4), (82, -124), (60, -124)], [1, 4, 4, 10, 8, 4, 2, 1]))
    gaps = [s.outline(rounded(p, 1.5)) for p in ([(39, -147), (43.6, -161.6), (48, -162), (44, -146)], [(56, -142), (59.6, -160), (71.6, -156.6), (74.4, -143), (69.6, -136), (57, -136)])]
    b = Block((27, -173, -11), (85, -122, 11), 0.5)
    f = both(flat(b, grip), np.abs(b.z) - 8.8, 2.4)
    for g in gaps:
        f = cut(f, flat(b, g), 1.4)
    m["rubber"].append(skin(b, f, 9000))
    lever = s.outline(rounded([(81, -117), (131, -109.6), (143.4, -117.6), (141.6, -121), (127.6, -127.6), (126, -125.4), (137, -119), (82, -128)], [0.5, 4, 2, 2, 0.8, 0.8, 2, 0.5]))
    b = Block((78, -130, -7), (146, -107, 7), 0.4)
    m["knobs"].append(skin(b, both(flat(b, lever), np.abs(b.z) - 4.6, 0.8), 5000))
    # trigger
    pull = s.outline(np.vstack([arc((392, -58), (384, -63), (380, -70), (380.4, -77), (384, -83.6)), arc((386, -83), (383.8, -76), (385, -70), (390, -65), (400, -58))]))
    b = Block((377, -86, -5), (402, -56, 5), 0.35)
    m["knobs"].append(skin(b, both(flat(b, pull), np.abs(b.z) - 3.6, 1.2), 4000))

    # ---- the bolt: white at the back, carbon in front, three vanes and a broadhead ----
    line = lambda a, b, r, sides=32: tube(np.array([(x, 0.8, 0) for x in np.linspace(a, b, 24)]), r, sides)
    m["pale"], m["rods"] = line(353, 556, 4.35), line(555, 747, 4.3)
    m["orange"] = []
    for turn in (0, 1, 2):
        a = np.pi / 2 + turn * 2 * np.pi / 3
        b = Block((366, -14, -14), (430, 16, 14), 0.4)
        up, over = (b.y - 0.8) * np.sin(a) + b.z * np.cos(a), -(b.y - 0.8) * np.cos(a) + b.z * np.sin(a)
        shape = up - np.interp(b.x, [368, 372, 381, 390, 400, 428], [4.4, 8, 13.2, 14.4, 13, 4.4])
        m["orange"].append(skin(b, both(np.maximum(shape, 3.8 - up), np.abs(over) - 0.55, 0.3), 3500))
    m["orange"] = glue(*m["orange"])
    b = Block((740, -15, -15), (785, 17, 15), 0.3)
    a, off = np.arctan2(b.y - 0.8, b.z), np.hypot(b.y - 0.8, b.z)
    f = both(off - np.interp(b.x, [742, 747, 760, 770, 772, 781.4], [4.4, 4.6, 3.6, 3.2, 3.4, 0.1]), 741 - b.x, 0.3)
    for turn in range(3):
        c = np.pi / 2 + turn * 2 * np.pi / 3
        up, over = off * np.cos(a - c), off * np.sin(a - c)
        edge = np.interp(b.x, [750.4, 751.6, 772], [3, 12.6, 3.2])
        blade = np.maximum(np.maximum(up - edge, -up), np.abs(over) - 0.42)
        blade = cut(blade, both(up - edge + 3.0, 754.6 - b.x, 0.4))
        f = np.minimum(f, blade)
    m["steel"] = [skin(b, f, 9000), line(346, 354, 4.2)]
    write(f"{out}/revx-metal.glb", {k: glue(*v) if isinstance(v, list) else v for k, v in m.items()})


# the scope that comes with it, on its own so it can come off
def scope(out):
    m, at = {}, 55.0
    spin = lambda spots, n=72: tube(np.array([(x, at, 0) for x, _ in spots]), np.array([r for _, r in spots]), n)
    fill = lambda spots, step=1.0: [(x, float(np.interp(x, [a for a, _ in spots], [r for _, r in spots]))) for x in np.unique(np.concatenate([np.arange(spots[0][0], spots[-1][0], step), [a for a, _ in spots]]))]
    b = Block((214, 32, -23), (320, 78, 23), 0.5)
    off, a = np.hypot(b.y - at, b.z), np.arctan2(b.y - at, b.z)
    f = both(off - np.interp(b.x, [216, 217.4, 240, 240.8, 283, 284, 286.4, 287, 306, 312, 316], [19.4, 20.6, 20.6, 19.6, 19.6, 18.8, 18.8, 19.6, 19.6, 15.4, 14.8]), np.abs(b.x - 268) - 51.6, 0.8)
    f = f + 1.1 * ramp(0.55, 0.85, np.abs((a / (2 * np.pi) * 22) % 1 - 0.5) * 2) * (b.x > 288.6) * (b.x < 305) * (off > 16)
    f = cut(f, np.maximum(off - 17.4, b.x - 221), 0.6)
    m["tube"] = [skin(b, f, 26000), spin(fill([(310, 15), (456, 15)], 4.0))]
    b = Block((452, 34, -21), (478, 76, 21), 0.5)
    off = np.hypot(b.y - at, b.z)
    f = both(off - np.interp(b.x, [454, 455, 471, 471.6, 475], [15.4, 17.6, 17.6, 16.6, 16.4]), np.abs(b.x - 464.6) - 10.4, 0.5)
    m["tube"].append(skin(b, cut(f, np.maximum(off - 14.4, 470 - b.x), 0.6), 9000))
    # the middle, with a dial on top and one on each side
    b = Block((354, 36, -32), (392, 88, 32), 0.5)
    mid, tilt = b.x - 373, b.y - at
    f = both(both(np.abs(mid) - 14.8, np.hypot(tilt, b.z) - 17.6, 3), np.abs(tilt) - 16.4, 2)
    m["tube"].append(skin(b, join(f, both(np.hypot(mid, tilt) - 14.6, np.abs(b.z) - 19.5, 1.0), 2.0), 9000))
    for up in (True, False):
        c, h = (np.hypot(mid, b.z), tilt) if up else (np.hypot(mid, tilt), np.abs(b.z))
        t = np.arctan2(b.z, mid) if up else np.arctan2(tilt, mid)
        k = both(c - np.where(h > 21.4, 13.6, 12.4) + 0.7 * ramp(0.4, 0.8, np.abs((t / (2 * np.pi) * 30) % 1 - 0.5) * 2) * (h > 22), np.maximum(17 - h, h - (30.4 if up else 29.4)), 0.8)
        m.setdefault("knobs", []).append(skin(b, k, 14000))
    # rings, each pinched shut by a nut on the side
    for x0 in (333, 410):
        b = Block((x0 - 12, 22, -24), (x0 + 12, 74, 24), 0.45)
        off = np.hypot(b.y - at, b.z)
        f = both(off - 18, np.abs(b.x - x0) - 8.4, 1)
        f = join(f, both(both(np.abs(b.z) - 21, np.abs(b.y - at) - 5.6, 1), np.abs(b.x - x0) - 8.4, 1), 0.6)
        f = join(f, both(both(np.abs(b.z) - 13, np.maximum(b.y - 44, 26.4 - b.y), 1), np.abs(b.x - x0) - 8.4, 1), 1.0)
        f = join(f, both(np.hypot(b.x - x0, b.y - 32.6) - 6.4, np.abs(b.z) - 18, 0.8), 0.6)
        f = cut(cut(f, off - 14.9, 0.2), np.maximum(np.abs(b.y - at) - 0.5, off * 0 + 16 - np.abs(b.z)), 0.2)
        f = cut(f, np.maximum(np.hypot(b.x - x0, b.y - 32.6) - 3, 16.4 - np.abs(b.z)), 0.3)
        m.setdefault("rings", []).append(skin(b, f, 9000))
    lens = lambda x, r, w: tube(np.array([(x, at, 0), (x + w * 0.6, at, 0), (x + w * 1.0, at, 0)]), np.array([r, r * 0.6, 0.05]), 48)
    m["glass"] = [lens(471.6, 14.3, 1.6), mirror(lens(-219.6, 17.3, 1.2), 0)]
    write(f"{out}/overwatch.glb", {k: glue(*v) if isinstance(v, list) else v for k, v in m.items()})


if __name__ == "__main__":
    revx(sys.argv[1])
    scope(sys.argv[1])
