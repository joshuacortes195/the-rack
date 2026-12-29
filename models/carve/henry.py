# a henry big boy with the brass receiver and side gate, .30-30, 20 inch eight sided barrel, walnut.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from bake import bake, save
from plain import glue, mirror, skin, tube, write
from sic import Shape
from solid import Block, both, cut, join, ramp, rod, rounded
from stock import loaf, screw, smooth
from wood import cloud, grain

WALL = (np.eye(3) * 0.001, np.zeros(3))
# the photo leans a hair, this levels what was measured on it
true = lambda x, y: y - 2.85 + 0.0028 * x
level = lambda *spots: smooth(*[(x, true(x, y)) for x, y in spots])


# an outline where big corners flow into each other as one curve and small ones stay corners with their own radius
def draw(pts, r=1.0):
    p = [(np.array([x, true(x, y)]), k) for (x, y), k in zip(pts, [r] * len(pts) if np.isscalar(r) else r)]
    for i in range(4):
        out = []
        for j, (b, k) in enumerate(p):
            a, d = p[j - 1][0], p[(j + 1) % len(p)][0]
            out += [(b, k)] if k < 4 else [(b + (a - b) / 4, k), (b + (d - b) / 4, k)]
        p = out
    return Shape(rounded([b for b, _ in p], [k if k < 4 else 0.01 for _, k in p], 5))


flat = lambda b, shape: shape.sheet.read(shape.field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
pair = lambda p: glue(p, mirror(p, 2))
TUBE = true(850, -19.4)

# ---- butt stock ----
top = level((-2, -51), (0, -49.6), (3, -46.8), (9, -44), (16, -42.8), (50, -40.5), (100, -36.6), (150, -32.6), (178, -30.6), (190, -30.4), (197, -32.4), (205, -36.8), (213, -40.4), (222, -41.6), (235, -40.8), (250, -36.4), (300, -20.9), (326, -13), (345, -7))
low = level((-2, -167), (16, -161.4), (50, -150), (100, -134), (150, -117.8), (200, -100.8), (248, -83.6), (254, -80), (300, -64.6), (337, -51.6), (345, -48.8))
wide = smooth((-2, 19.6), (20, 20.4), (80, 20), (150, 18.4), (200, 16.4), (240, 15.2), (300, 14.6), (345, 14.2))
share, up, down = smooth((0, 0.5), (345, 0.48)), smooth((0, 2.5), (180, 2.2), (225, 2.1), (300, 2.4), (345, 2.7)), smooth((0, 2.5), (200, 2.2), (345, 2.6))
back = smooth(*[(true(x, y), x) for x, y in ((18.4, -166), (15.4, -160), (13.9, -153), (14.4, -144), (16, -130), (16.6, -118), (15.9, -106), (13.9, -94), (10.4, -81), (5.4, -67), (1.4, -57.6), (0, -52), (0.6, -49), (2.4, -46))])
front = lambda y: 326.2 - 0.348 * (y + 17.4)
TANG = draw([(299.4, -10), (299.4, -22.6), (303, -22.0), (324.6, -15.2), (327.6, -15.4), (352, -15.4), (352, -10)], [0.4, 0.6, 1.5, 0.6, 0.3, 0.3, 0.3])

# ---- fore end, in two pieces with the band between them ----
f_top = lambda x: np.where(x < 684, true(600, 0.2), true(700, -3.2)) + 0 * x
f_low = level((497, -36.6), (530, -37.4), (580, -38.6), (620, -38.4), (655, -37.2), (677, -36.2), (688, -33.4), (716, -33))
f_wide = smooth((497, 15.2), (503, 16.4), (530, 17.6), (590, 18.4), (640, 17.8), (677, 16.4), (688, 14.6), (716, 14.4))

# ---- receiver ----
FRAME = draw([(326, -15.4), (321, -12.6), (333, -9.2), (341, -3.4), (348.4, 5), (353, 13), (357.4, 16.6), (362, 16.6), (480, 16.4), (482, 14.8), (493.5, 14.7), (493.5, -0.2), (497.4, -0.2), (497.4, -36.6), (452, -36.2), (440, -38), (432.4, -42.6), (427.4, -48.6), (424.8, -54), (418.8, -57.2), (413.6, -54), (410, -47.6),
              (404, -41.2), (397, -38.2), (388, -37.5), (378, -38.8), (360, -43.8), (337, -51.4), (333, -34)],
             [0.3, 1, 14, 14, 10, 6, 3.9, 1, 1, 0.6, 0.6, 0.3, 0.2, 0.4, 8, 10, 10, 10, 6, 6, 6, 12, 12, 10, 14, 16, 16, 0.6, 1])
PANEL = draw([(334.4, -17.4), (340.6, -12), (347.4, -4.6), (353.4, 4.6), (358.6, 9.8), (364, 11), (372, 11), (478, 11), (481.4, 6.8), (487.6, 5.6), (487.6, -32.4), (392, -32.4), (380, -34.2), (362, -39.8), (342.6, -45.8)],
             [2, 14, 14, 10, 5, 8, 8, 0.8, 4, 0.8, 2.4, 14, 16, 16, 1])
TONGUE = draw([(329.6, -30.4), (333, -30.4), (335.6, -36.4), (341.4, -45.4), (342, -46.6), (337, -48.4)], [0.4, 2, 10, 2, 0.4, 1])
PORT = Shape(rounded([(x, true(x, y)) for x, y in ((394.4, 8.8), (446, 8.8), (471.6, 6.2), (471.6, -4.4), (440, -7.0), (394.4, -7.0))], [7.4, 20, 5, 5, 20, 7.4]))
GATE = Shape(rounded([(x, true(x, y)) for x, y in ((418, -8.6), (459, -8.6), (459, -26.2), (418, -26.2))], 8.6))
GAP = draw([(324, -16.8), (334.4, -17.6), (342.4, -45.6), (337, -48), (328, -30)], 0.6)
LINE = draw([(300, -100), (337, -49.6), (360, -42.2), (378, -36.8), (392, -34.4), (520, -34.4), (520, -100)], [1, 1, 16, 16, 14, 1, 1])

# ---- lever, trigger and hammer ----
LEVER = draw([(361.6, -43.2), (378, -38.8), (390, -37.8), (398, -38.6), (405.4, -42.8), (411, -49), (415.4, -56.4), (408, -57.8), (402.4, -61.4), (398, -68), (392.6, -75.4), (384.6, -80.8), (372, -83.5), (360, -83.2), (351, -82.2), (346, -83.8), (341.4, -88.2), (294, -104.8), (284.6, -106.6), (276, -102), (271.2, -95),
              (270.9, -87.6), (274, -81), (281, -75.6), (329.6, -59), (333, -55.4), (340, -52.4), (341.4, -57), (344.4, -66), (349.6, -73.4), (357, -76.8), (370, -77.5), (384, -76), (392, -71), (396.6, -62), (396.6, -54), (393, -47.4), (387, -43.4), (379.6, -42.4), (362, -44.9)],
             [0.3, 8, 10, 10, 12, 14, 0.6, 5, 12, 12, 14, 14, 20, 20, 5, 5, 4, 5, 12, 12, 12, 12, 12, 8, 2, 4, 0.4, 4, 16, 14, 10, 30, 16, 14, 12, 12, 10, 8, 10, 0.4])
LOOP = draw([(282.4, -78.8), (322, -63.9), (331.4, -62), (339, -66), (343.6, -74), (343.2, -81), (337.4, -86.8), (293.6, -101.9), (285.6, -103), (278.6, -98.8), (274.4, -92.2), (274.3, -86), (277.6, -81.2)], [6, 14, 12, 10, 12, 7, 6, 8, 9, 10, 9, 8, 8])
TRIGGER = draw([(342, -48), (343, -51.2), (348.6, -52), (353, -54.2), (355.4, -60.4), (360, -66.6), (365.4, -70.2), (367.2, -67.6), (362.2, -62), (358.6, -55), (357.8, -49), (359.4, -42), (350, -42)], [0.4, 1, 6, 1, 14, 14, 0.8, 0.8, 14, 12, 10, 0.4, 0.4])
HAMMER = draw([(320, -14), (323.4, -7.8), (330, -2), (339, 2.4), (339.6, 8.4), (329.6, 14.8), (332, 17.2), (336.6, 15.2), (342.6, 11.4), (347.4, 10.8), (349.2, 8.6), (348.4, 3.6), (345, -2), (338, -14)], [0.4, 14, 14, 2, 2, 0.6, 1, 8, 6, 1.6, 2, 8, 8, 0.4])

# ---- sights ----
STEPS = draw([(522, 11), (522, 13.6), (524.4, 15), (530, 14.8), (533, 15.8), (534.6, 15.6), (536.8, 17.2), (538.4, 16.8), (540.6, 18.4), (542.2, 18.2), (544.2, 19.6), (546.4, 19), (547.6, 16.4), (547.6, 11)], [0.2, 1, 1, 1, 0.6, 0.6, 0.6, 0.6, 0.6, 0.6, 0.8, 0.8, 1, 0.2])
LEAF = draw([(510.4, 11.4), (510.4, 12.6), (546, 13.2), (552, 15.2), (575, 15.2), (592, 14.5), (606.8, 13.6), (605.6, 12.4), (600, 11.4)], [0.2, 0.3, 2, 8, 20, 20, 0.3, 0.3, 0.2])


# plain dark walnut: long soft streaks down the stock, a few darker lines, and short open pores
def look(p, n, side):
    x, y, z = p.T
    # the grain follows the slope of the wrist
    rise = np.where(x < 400, y - 0.17 * x, y)
    wave = 5 * cloud(x, rise * 0.6 + z * 0.3, 130, 60, 2)
    ring = rise + 0.5 * np.abs(z) + wave
    streak, thread = cloud(x, ring, 170, 6.5, 3), cloud(x, ring + 0.3 * z, 70, 1.3, 2)
    t = np.clip(0.46 + 0.13 * streak + 0.13 * thread + 0.10 * cloud(x, rise, 80, 45, 2) + 0.025 * cloud(x + 0.4 * y, y + z * 0.4, 5, 30, 2), 0, 1)[:, None]
    dark, mid, light = np.array([0.024, 0.0080, 0.0048]), np.array([0.094, 0.0290, 0.0135]), np.array([0.190, 0.066, 0.028])
    c = np.where(t < 0.5, dark + (mid - dark) * t * 2, mid + (light - mid) * (t * 2 - 1))
    c = c * (1 - 0.5 * ramp(0.9, 1.9, cloud(x, ring, 230, 3.2, 2)))[:, None]
    pore = ramp(0.6, 1.8, grain.read(x, ring + 0.8 * z, 5.0, 0.36)).astype(np.float32)
    zero = np.zeros(len(p), np.float32)
    return {"color": (c * (1 - 0.5 * pore)[:, None]).astype(np.float32), "metal": zero, "rough": (0.34 + 0.03 * grain.read(x, y + z, 3.0) + 0.10 * pore).astype(np.float32), "coat": zero.copy(), "height": -0.02 * pore}


def whole(b):
    return loaf(b, top, low, wide, share, up, down)


# room for the strips of metal that run back along the wrist
def strips(b, more):
    over = np.maximum(np.maximum(np.abs(b.z) - 7.2, 236.4 - b.x), top(b.x) - 5 - b.y)
    under = np.maximum(np.maximum(np.abs(b.z) - 6.6, 313 - b.x), b.y - low(b.x) - 1.6)
    return np.minimum(np.minimum(over, under), flat(b, TANG)) - more


def stock(out):
    b = Block((-2, -168, -21.5), (339, -14, 21.5), 0.62)
    f = both(whole(b), back(b.y) + 2.0 - b.x, 0.2)
    # the plate wraps over the heel
    f = cut(f, np.maximum(b.x - 10.2, top(b.x) - 3.4 - b.y), 0.2)
    f = both(f, b.x - front(b.y), 0.5)
    f = cut(f, strips(b, 0.1), 0.2)
    wood = bake(b, f.astype(np.float32), look, 34000, 2048, front=(0.8, 0.9, 1.25))
    wood["pictures"]["orm"] = wood["pictures"]["orm"][::2, ::2]
    # polished butt plate, two screws, and the sling loop
    b = Block((-2, -168, -21.5), (52, -36, 21.5), 0.42)
    f = whole(b) - 0.15
    plate = both(f, np.maximum(back(b.y) - b.x, np.minimum(b.x - back(b.y) - 1.9, np.maximum(b.x - 10, top(b.x) - 3.2 - b.y))), 0.5)
    c = Block((66, -160, -6), (84, -140, 6), 0.3)
    y0 = true(74, -152.6)
    loop = cut(join(both(np.hypot(c.x - 74, c.y - y0) - 4.4, np.abs(c.z) - 2.2, 0.8), both(np.hypot(c.x - 72.6, c.z) - 3.4, np.abs(c.y - y0 - 6.6) - 4.6, 0.3), 1.0), np.hypot(c.x - 74, c.y - y0) - 2.2, 0.5)
    parts = {"butt": wood, "brass": skin(b, plate, 30000), "studs": skin(c, loop, 4000)}
    print("stock", save(f"{out}/henry-stock.glb", parts, WALL) // 1024, "KB")


def forend(out):
    # coarser cubes than the rest: the shape is plain, and finer ones leave slivers in the channels that eat up the triangles
    b = Block((496, -42, -20), (717, 2, 20), 1.43)
    f = loaf(b, f_top, f_low, f_wide, lambda x: 0.36 + 0 * x, lambda x: 5 + 0 * x, lambda x: 3.0 + 0 * x)
    f = both(both(f, 497.6 - b.x, 0.4), b.x - 714.4, 2.2)
    f = cut(f, both(676.4 - b.x, b.x - 689.6), 0.4)
    f = cut(f, eight(b.y, b.z) - 10.7, 0.4)
    f = cut(f, np.hypot(b.y - TUBE, b.z) - 8.5, 0.4)
    # the web between the two channels would be paper thin, so it's open
    f = cut(f, both(np.abs(b.z) - 7.0, np.abs(b.y + 11) - 5, 0.2), 0.3)
    wood = bake(b, f.astype(np.float32), look, 26000, 2048, front=(0.8, 0.9, 1.25))
    wood["pictures"]["orm"] = wood["pictures"]["orm"][::2, ::2]
    print("fore end", save(f"{out}/henry-forend.glb", {"fore": wood}, WALL) // 1024, "KB")


# how far out something is from the middle of an eight sided bar
def eight(y, z):
    y, z = np.abs(y), np.abs(z)
    return np.maximum(np.maximum(y, z), (y + z) * 0.70711)


def receiver(m):
    b = Block((318, -61, -16), (500, 16, 16), 0.5)
    az, d, panel = np.abs(b.z), flat(b, FRAME), flat(b, PANEL)
    y = b.y + 2.85 - 0.0028 * b.x
    # thinner frame all around, slanted in along the top, with a raised flat panel on each side
    half = 12.7 - np.clip((d + 5.6) * 0.75, 0, 4) * ramp(-14, -8, y) * (b.x < 482)
    half = np.where((b.x > 481.6) & (y > 2), 11.6 - np.clip((y - 10) * 0.7, 0, 9), half)
    f = both(d, (az - half) * 0.85, 0.6)
    f = cut(f, np.maximum(flat(b, GAP), 8.4 - az), 0.3)
    f = join(f, both(panel, az - 14.6, 1.1), 0.25)
    # brass lip the fore end butts against, and the small wedge by the stock
    f = np.minimum(f, both(both(np.maximum(492.8 - b.x, b.x - 497.4), np.maximum(y + 0.4, -36.5 - y), 0.4), az - 14.8, 0.5))
    f = np.minimum(f, both(flat(b, TONGUE), az - 13.9, 0.6))
    f = cut(f, np.maximum(np.maximum(488 - b.x, b.x - 492.8), np.maximum(np.maximum(-32.4 - y, y - 4.6), 8.2 - az)), 0.3)
    # seam between the frame and the plate the lever hangs from
    f = cut(f, np.maximum(np.maximum(np.abs(flat(b, LINE)) - 0.22, 11.9 - az), -b.x + 344), 0.1)
    f = cut(f, np.maximum(flat(b, PORT), -b.z), 0.5)
    f = cut(f, np.maximum(flat(b, GATE), 9 - b.z), 0.5)
    f = cut(f, both(np.hypot(b.y, b.z) - 10.6, np.maximum(388 - b.x, b.x - 480), 0.5), 0.2)
    # slots for the hammer and the trigger
    f = cut(f, np.maximum(np.maximum(az - 4.6, b.x - 352), -12 - y), 0.4)
    f = cut(f, np.maximum(np.maximum(az - 3.4, np.abs(b.x - 366) - 27), y + 40), 0.3)
    m["brass"].append(skin(b, f, 130000))
    # strips along the wrist, over and under
    b = Block((234, -64, -15), (346, -6, 15), 0.45)
    f = both(whole(b) - 0.2, strips(b, 0), 0.3)
    f = cut(f, flat(b, FRAME) + 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs(b.z) - 4.6, 322 - b.x), top(b.x) - 9 - b.y) + 99 * (b.y < -30), 0.3)
    m["brass"].append(skin(b, f, 30000))
    # dark bolt behind the opening, slimmer up front
    b = Block((389, -11, -11), (480, 11, 11), 0.42)
    r = np.hypot(b.y, b.z)
    f = both(r - np.where(b.x > 432, line(b.x, 432, 470, 10.2, 8.4), 10.2), np.abs(b.x - 434) - 44, 0.4)
    f = both(f, np.where(b.x > 440, b.z - 8.0, -9), 0.4)
    f = cut(f, np.maximum(np.abs(b.x - 432) - 0.35, 9.4 - r), 0.1)
    m["bolt"].append(skin(b, f, 20000))
    # loading gate with its scoop
    b = Block((416, -31, 7), (461, -6, 15.5), 0.3)
    y = b.y - true(438, -17.4)
    f = both(flat(b, GATE) + 0.35, np.maximum(b.z - 13.4, 8 - b.z), 0.5)
    scoop = np.hypot(y, b.z - 15.8) - line(b.x, 425, 458, 2.2, 8.0)
    f = cut(f, np.maximum(scoop, 9 - b.z), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 455.4, y) - 2.6, 8.6 - b.z), 0.3)
    m["knobs"].append(skin(b, f, 12000))
    # screws: slotted on the right, plain ends on the left, two pairs on top
    for x0, y0, r, way in ((357.4, -14.8, 2.9, 1), (381.5, -15, 2.4, 1), (349, -31, 3.6, 1), (418.8, -50.6, 3.4, 0)):
        m["screws"].append(screw((x0, true(x0, y0), 14.0 if way else 12.0), r, 1, 1.5, 1.0))
    for x0, y0, r, z in ((377, 1.4, 1.9, 14.0), (357.4, -14.8, 1.9, 14.0), (349, -31, 1.9, 14.0), (437, -26.4, 4.0, 14.0), (418.8, -50.6, 2.2, 12.0)):
        m["screws"].append(screw((x0, true(x0, y0), -z), r, -1, 0.8, 1.0))
    lay = lambda p, h: {**p, "pos": p["pos"][:, [0, 2, 1]] + [0, h, 0], "nor": p["nor"][:, [0, 2, 1]], "tri": np.asarray(p["tri"])[:, ::-1]}
    for x0 in (377, 390, 462, 476):
        m["screws"].append(lay(screw((x0, 0, 0), 2.2, 1, 0.3, 0.9), true(x0, 15.6)))


# straight line between two spots, flat past them
def line(x, a, c, p, q):
    return p + (q - p) * np.clip((x - a) / (c - a), 0, 1)


def action(m):
    b = Block((268, -110, -7), (418, -38, 7), 0.45)
    d = both(flat(b, LEVER), -flat(b, LOOP), 0.6)
    # softly rounded edges, thinner around the hand loop
    f = both(d, np.abs(b.z) - line(b.x, 335, 380, 4.6, 5.6), 1.7)
    m["handle"].append(skin(b, f, 46000))
    b = Block((341, -74, -4), (369, -44, 4), 0.3)
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 2.9, 1.1), 9000))
    b = Block((319, -18, -6.5), (351, 18, 6.5), 0.28)
    spur = ramp(343, 334, b.x) * ramp(5, 10, b.y)
    f = both(flat(b, HAMMER), np.abs(b.z) - 3.9 - 1.5 * spur, 0.7)
    # grooves for the thumb
    along = (b.x - 330) * 0.84 - (b.y - 14) * 0.54
    f = cut(f, np.maximum(np.abs((along / 1.7) % 1 - 0.5) * 1.7 - 0.35, np.maximum(-f - 0.4, b.x - 345)) + 9 * (b.y < 8.4), 0.1)
    m["steel"].append(skin(b, f, 16000))


def barrel(m):
    b = Block((483, -11.5, -11.5), (992, 11.5, 11.5), 0.5)
    f = both(eight(b.y, b.z) - 10.5, np.maximum(484 - b.x, b.x - 990.6), 0.35)
    r = np.hypot(b.y, b.z)
    f = both(f, (b.x - 990.6) * 0.8 + (r - 9.6) * 0.6, 0.5)
    f = cut(f, np.maximum(r - 3.95 - np.clip(b.x - 989.2, 0, 2) * 0.8, 974 - b.x), 0.3)
    m["barrel"].append(skin(b, f, 90000))
    m["bore"].append(tube(np.array([(976, 0, 0), (977, 0, 0)]), 4.1, 24))
    # tube under it: slimmer behind, with the sleeve, collar and knurled knob at the end
    xs = np.array([489, 600, 760, 896, 898.4, 930, 948.6])
    m["barrel"].append(tube(np.column_stack([xs, 0 * xs + TUBE, 0 * xs]), np.array([8.0, 8.0, 8.0, 8.0, 8.5, 8.5, 8.5]), 128))
    b = Block((944, TUBE - 12, -11), (982, -7, 11), 0.3)
    q, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.z, b.y - TUBE)
    f = both(q - 9.7, np.maximum(947 - b.x, b.x - 963.4), 0.8)
    f = join(f, both(both(np.abs(b.x - 956) - 7.4, np.abs(b.z) - 4.4, 0.6), np.maximum(b.y + 9.6, TUBE + 6 - b.y), 0.2), 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 953.6) - 1.4, np.abs(b.y + 11.6) - 1.4), 3.9 - np.abs(b.z)), 0.2)
    m["barrel"].append(skin(b, f, 20000))
    m["brass"].append(tube(np.array([(962, TUBE, 0), (965.6, TUBE, 0)]), 7.6, 48))
    f = both(q - 8.5, np.maximum(965 - b.x, b.x - 979.8), 1.2)
    u, v = a * 8.5 / 1.335, b.x / 1.335
    f = f + 0.38 * np.clip(1 - 4 * np.minimum(np.abs((u + v) % 1 - 0.5), np.abs((u - v) % 1 - 0.5)), 0, 1) * ramp(0, 0.5, 5.6 - np.abs(b.x - 972.6))
    m["knobs"].append(skin(b, f, 36000))
    # brass band around the barrel and the wood, pinched in at the waist
    b = Block((674, -40, -20), (692, 15, 20), 0.35)
    low_ = both(np.maximum(b.y + 3.6, true(683, -36.2) - b.y), np.abs(b.z) - 16.9, 5.0)
    f = join(both(eight(b.y, b.z) - 12.5, -9 - b.y, 0.4), low_, 3.0)
    crown = 0.45 * ((b.x - 683) / 7) ** 2
    f = both(f + crown, np.abs(b.x - 683) - 7.1, 0.7)
    f = cut(f, eight(b.y, b.z) - 10.6, 0.1)
    f = cut(f, np.hypot(b.y - TUBE, b.z) - 8.5, 0.1)
    f = cut(f, both(np.abs(b.z) - 7.0, np.abs(b.y + 11) - 5, 0.2), 0.1)
    m["brass"].append(skin(b, f, 30000))
    for w in (1, -1):
        m["screws"].append(screw((683.4, true(683, -11.6), 16.0 * w), 3.5, w, 0.4, 1.4))


def sights(m):
    # long spring leaf in its dovetail, with a stepped slide that lifts it
    b = Block((508, 8, -8), (609, 21, 8), 0.34)
    f = both(flat(b, LEAF), np.abs(b.z) - line(b.x, 530, 590, 4.2, 5.6), 0.4)
    f = np.minimum(f, both(np.hypot(b.x - 594.6, b.y - true(594, 13.4)) - 5.4, np.maximum(b.y - true(594, 13.8), np.abs(b.z) - 9.0 + 0.6 * np.abs(b.y - 10.6)), 0.3))
    f = np.minimum(f, both(np.sqrt((b.x - 513.4) ** 2 + (b.y - true(513, 12.6)) ** 2 + b.z ** 2) - 2.2, 10.4 - b.y))
    m["sights"].append(skin(b, f, 22000))
    b = Block((520, 9, -5), (549, 20, 5), 0.28)
    m["sights"].append(skin(b, both(flat(b, STEPS), np.abs(b.z) - 2.6, 0.3), 12000))
    # blade with curled ears and a notch, white diamond under the notch
    ears = Shape(rounded([(-4.6, 11), (-5, 15), (-7.6, 18), (-7.9, 23), (-6.6, 26.2), (-4, 26.6), (-3.2, 24.8), (-1.7, 22.6), (-0.8, 20.4), (0.8, 20.4), (1.7, 22.6), (3.2, 24.8), (4, 26.6), (6.6, 26.2), (7.9, 23), (7.6, 18), (5, 15), (4.6, 11)],
                         [0.3, 2, 3, 4, 2, 0.8, 2, 3, 0.8, 0.8, 3, 2, 0.8, 2, 4, 3, 2, 0.3]), 0.1, 6)
    b = Block((522, 10, -9), (531, 28, 9), 0.25)
    z, y = np.broadcast_arrays(b.z[0], b.y[0])
    f = both(ears.sheet.read(ears.field, z, y)[None], np.abs(b.x - 526.6 + 0.07 * (b.y - 14)) - 1.5, 0.35)
    m["sights"].append(skin(b, f, 14000))
    b = Block((523, 15, -2.4), (527, 21, 2.4), 0.14)
    m["bead"].append(skin(b, both((np.abs(b.y - 17.8) + np.abs(b.z)) * 0.7071 - 1.25, np.abs(b.x - 524.95 + 0.07 * (b.y - 14)) - 0.25, 0.05), 900))
    # front blade on a round dovetail foot, brass bead facing back
    b = Block((956, 6, -8), (976, 22, 8), 0.28)
    y = b.y - true(966, 0)
    f = both(both(np.maximum(958.2 - b.x, b.x - 973.8), np.maximum(y - 21, 10 - y), 0.8), np.abs(b.z) - 1.5 - 0.9 * ramp(16.4, 18.4, y), 0.5)
    foot = both(both(np.hypot((b.x - 966.6) * 0.86, y - 13.6) - 5.2, np.maximum(y - 12.6, -b.y + 8.6), 0.3), np.abs(b.z) - 7.4 + 0.5 * np.abs(b.x - 966.6), 0.5)
    f = join(f, foot, 1.0)
    f = cut(f, np.maximum(np.abs((b.x / 1.5) % 1 - 0.5) * 1.5 - 0.25, 20.5 - y), 0.05)
    m["sights"].append(skin(b, f, 18000))
    b = Block((956, 16, -2), (960, 22, 2), 0.14)
    m["gold"].append(skin(b, both(np.hypot(b.y - true(958, 20.1), b.z) - 1.15, np.abs(b.x - 958) - 1.0, 0.4), 1200))


def body(out, want=(receiver, action, barrel)):
    m = {k: [] for k in ("brass", "bolt", "barrel", "handle", "steel", "trigger", "knobs", "screws", "bore")}
    for part in want:
        part(m)
    write(f"{out}/henry-body.glb", {k: glue(*v) for k, v in m.items() if v})


def irons(out):
    m = {"sights": [], "bead": [], "gold": []}
    sights(m)
    write(f"{out}/henry-sights.glb", {k: glue(*v) for k, v in m.items()})


# henry.py folder [stock forend body irons]
if __name__ == "__main__":
    for make in (stock, forend, body, irons):
        if len(sys.argv) < 3 or make.__name__ in sys.argv[2:]:
            make(sys.argv[1])
