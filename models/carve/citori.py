# a browning citori hunter over-under with 28 inch barrels. x runs from the butt to the muzzle, y up, z toward the right hand side
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import checker, loaf, slab, smooth, swap
from wood import grain, walnut

FLAT = (np.eye(3) * 0.001, np.zeros(3))
OVER, UNDER = 1.8, -20.4

top = smooth((-2, -60), (0, -55), (3, -49), (8, -43.5), (15, -40.8), (25, -39.6), (100, -31), (200, -21), (230, -18.3), (240, -18.2), (247, -21), (255, -27), (262, -31), (268, -32), (276, -30.5), (300, -20.5), (330, -8.6), (350, -1.2), (380, 6.4), (402, 10.4), (430, 14))
low = smooth((-2, -136), (6, -146), (9, -152), (14, -159), (22, -164.5), (35, -166), (100, -142), (150, -123.5), (200, -105), (216, -98), (222, -96.6), (230, -98), (240, -103), (255, -109.5), (266, -113), (273, -113.6), (275.4, -112), (278, -104), (284, -91), (292, -79), (300, -69.5), (310, -62), (325, -54.8), (345, -51.4), (370, -50), (425, -49.3))
wide = smooth((-2, 18), (10, 20.6), (60, 20.4), (150, 19), (230, 17.6), (268, 16.4), (300, 16.2), (345, 15.6), (402, 16.4), (425, 16.8))
share, up, down = smooth((0, 0.5), (260, 0.46), (400, 0.5)), smooth((0, 2.2), (240, 2.0), (330, 2.0), (420, 2.4)), smooth((0, 2.6), (220, 2.2), (272, 2.7), (420, 2.7))
rear = smooth((-168, 26), (-160, 13), (-150, 9.4), (-140, 8), (-110, 5.6), (-85, 3), (-60, 0.4), (-50, 1.4), (-44, 6), (-38, 16))
pad = smooth((-166, 34.8), (-120, 30.6), (-85, 27.4), (-60, 25.8), (-38, 25))
f_top = smooth((495, 3.2), (600, 2.2), (700, 0.6), (730, -0.6), (740, -3.4), (750, -10.5), (756, -21), (759, -30))
f_low = smooth((495, -50.4), (560, -50), (700, -46.6), (745, -43.4), (753, -39.6), (759, -31))
f_wide = smooth((495, 19.6), (560, 21), (680, 20.6), (735, 18.8), (750, 15.5), (759, 9))

s = Sheet((220, -120), (775, 25), 0.25)
# where the wood stops against the receiver, and the flat panel beside it
ends = s.outline(rounded([(240, 24), (401, 24), (401, 4), (407, 0.8), (418.4, 0), (418.4, -38), (402, -41.4), (402, -118), (240, -118)], [0.3, 0.3, 3, 5, 7, 7, 1, 0.3, 0.3]))
panel = s.outline(curve([(343, -31), (352, -20), (365, -10.5), (385, -2.6), (402, 1), (430, 1.4), (434, -18), (430, -39), (402, -41), (375, -38), (356, -33.4)], 200))


def flat(b, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return s.read(field, x, y)[:, :, None]


def butt(b):
    f = loaf(b, top, low, wide, share, up, down)
    # the panel stands a little proud of the rounded wood
    d = flat(b, panel)
    f = join(f, both(both(np.abs(b.z) - 17.2, d, 1.6), np.maximum(b.y - top(b.x) + 6, low(b.x) + 4 - b.y), 1.0), 2.2)
    f = both(f, rear(b.y) - b.x, 5.0)
    return both(f, np.where(b.x > 300, flat(b, ends), -50), 0.5)


def fore(b):
    f = loaf(b, f_top, f_low, f_wide, lambda x: 0.3 + 0 * x, lambda x: 3.6 + 0 * x, lambda x: 2.6 + 0 * x)
    f = both(f, np.where(b.y > -25.6, 497.6, 506) - b.x, 0.5)
    # room for both barrels and what's between them
    r = np.hypot(np.maximum(b.y - OVER, 0) + np.minimum(b.y - UNDER, 0), b.z)
    return cut(f, r - np.where(b.y > -9, over(b.x), 10.5) - 0.5, 0.5)


# the top barrel is thicker at the back
over = smooth((430, 14.6), (500, 13.6), (600, 12.0), (750, 11.0), (900, 10.7), (1143, 10.7))


def citori(out):
    grip = s.outline(np.array([(232, -89), (240, -75), (256, -52), (275, -36), (300, -25), (345, -8.8), (298, -38), (313, -39), (299, -47), (322, -49.5), (304, -62), (289, -80), (279, -96), (274, -105.6)]))
    hold = s.outline(np.array([(520, -8), (706, -11), (664, -29.5), (712, -48), (712, -60), (532, -60), (532, -49), (572, -31)]))

    def look(p, n, side):
        x, y, z = p.T
        c, pore = walnut(x, y, z, 0.22)
        c = c * np.array([1.2, 2.3, 3.5])
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.44 + 0.03 * grain.read(x, y + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.02 * pore).astype(np.float32)}
        checker(paint, np.minimum(s.read(grip, x, y), s.read(hold, x, y)), x, y, (np.abs(n[:, 2]) > 0.14) * 1.0, cell=1.4, dark=0.7)
        edge = np.where(x < 60, pad(y) - x, -9)
        swap(paint, edge / 0.15, (0.014, 0.014, 0.0145), 0.6)
        for joint in (np.abs(edge), np.abs(edge - 8.6)):
            groove = np.clip(1 - joint / 0.3, 0, 1)
            paint["height"] -= 0.14 * groove
            paint["color"] *= (1 - 0.6 * groove)[:, None]
        return paint
    parts = {}
    b = Block((-2, -169, -23), (421, 14, 23), 0.7)
    parts["butt"] = bake(b, butt(b).astype(np.float32), look, 32000, 2048, front=(0.8, 0.9, 1.25))
    b = Block((495, -53, -23), (762, 6, 23), 0.62)
    parts["fore"] = bake(b, fore(b).astype(np.float32), look, 18000, 2048, front=(0.8, 0.9, 1.25))
    for p in parts.values():
        p["pictures"]["orm"] = p["pictures"]["orm"][::2, ::2]
    print("stock", save(f"{out}/citori-stock.glb", parts, FLAT) // 1024, "KB")

    line = lambda y, a, z, n=60: np.array([(x, y, 0) for x in np.linspace(a, z, n)])
    m = {}
    # two barrels, open at the front, with a strip down each side that joins them
    xs = np.linspace(500, 1130, 90)
    b = Block((1122, -33, -13), (1145, 15, 13), 0.35)
    a, c = np.hypot(b.y - OVER, b.z), np.hypot(b.y - UNDER, b.z)
    web = both(np.abs(b.z) - 5.2, np.maximum(b.y - OVER, UNDER - b.y), 0.3)
    tip = both(np.minimum(np.minimum(a - 10.7, c - 10.5), web), b.x - 1143, 0.5)
    tip = cut(cut(tip, a - 9.3, 0.3), c - 9.3, 0.3)
    b2 = Block((740, -14, -6), (1126, -5, 6), 0.55)
    m["barrel"] = [tube(np.array([(x, OVER, 0) for x in xs]), over(xs), 64), tube(line(UNDER, 740, 1130), 10.5, 64), skin(b, tip, 9000), skin(b2, both(both(np.abs(b2.z) - 5.2, np.abs(b2.y + 9.4) - 3.6, 0.4), np.abs(b2.x - 933) - 192), 3000)]
    m["bore"] = glue(tube(line(OVER, 1128, 1134, 2), 9.5, 40), tube(line(UNDER, 1128, 1134, 2), 9.5, 40))
    # the back of the barrels, a block with a round top that drops into the receiver
    b = Block((428, -12, -18), (506, 20, 18), 0.5)
    r = np.hypot(b.y - OVER, b.z)
    f = join(r - over(b.x), both(np.abs(b.z) - 15.4, np.maximum(b.y - 1, -9 - b.y), 1.5), 2.0)
    m["barrel"].append(skin(b, both(f, np.maximum(430.4 - b.x, b.x - 504), 0.4), 9000))
    # the raised rib on little posts
    b = Block((428, 6, -7), (1144, 25, 7), 0.6)
    high = np.interp(b.x, [430, 512, 700, 1143], [18.6, 20.8, 20.2, 17.8])
    f = both(np.abs(b.z) - 3.6, np.maximum(b.y - high, OVER - b.y + over(b.x) - 1), 0.4)
    k = (b.x - 550.5) % 36.35
    window = np.maximum(np.maximum(np.abs(k - 13.6) - 13.4, b.y - high + 2.3), np.maximum(550 - b.x, b.x - 1014))
    f = cut(f, window, 0.3)
    # fine lines along the top cut the glare
    f = f + 0.18 * (np.abs((b.z / 1.4) % 1 - 0.5) < 0.22) * (b.y > high - 0.9)
    m["barrel"] = glue(*m["barrel"], skin(b, both(f, np.maximum(430.4 - b.x, b.x - 1142.4), 0.3), 24000))
    m["steel"] = tube(np.array([(1135, y, 0) for y in (17.6, 18.6, 19.2, 19.7, 20)]), np.array([1.5, 1.5, 1.35, 0.9, 0.2]), 20)

    # receiver, with the round shoulders behind the barrels
    shape = s.outline(np.vstack([[(401.4, -48.2), (401.4, -41.6), (412, -39)], curve([(414, -38.4), (418.6, -34), (418.6, -5), (414, -0.2), (407, 0.8), (402, 3.6), (401.4, 8), (404, 12), (412, 15.4)], 40, closed=False), [(430.8, 19.4), (431.6, 11), (435, 4), (440, -2.4), (446, -6), (452, -6.8), (497.4, -6.8), (497.4, -25.2), (505.6, -26.2), (505.6, -48.2)]]))
    b = Block((398, -51, -19), (508, 22, 19), 0.45)
    half = 17.4 - 0.022 * np.clip(b.y - 1, 0, None) ** 2
    f = both(flat(b, shape) - 0.4, np.abs(b.z) - half, 1.4)
    f = both(f, (np.abs(b.z) - 17.4 + 1.1 * np.maximum(-41.5 - b.y, 0)) * 0.75, 1.0)
    line_ = np.maximum(np.maximum(np.abs(b.y + 41.8) - 0.25, 17.0 - np.abs(b.z)), 404 - b.x)
    m["receiver"] = skin(b, cut(f, line_, 0.1), 24000)
    # top lever and the strap it sits on, with the safety behind it
    lever = s.outline(curve([(362.4, 10), (364.4, 14.8), (369.4, 16.6), (374.6, 15.4), (380, 12.6), (388, 13.6), (410, 18), (431, 20.4), (431, 17), (410, 14), (396, 10), (381, 7.6), (372, 5.2), (365, 5.8)], 200))
    b = Block((359, 2, -10), (434, 23, 10), 0.4)
    f = both(flat(b, lever), np.abs(b.z) - np.interp(b.x, [362, 370, 378, 386, 410, 431], [5.4, 7.2, 4.6, 3.4, 4.6, 5.6]), 1.6)
    m["shroud"] = skin(b, f, 7000)
    strap = lambda x: np.interp(x, [328, 350, 380, 404], [-9.2, -1, 6.6, 11])
    b = Block((330, -14, -8), (405, 14, 8), 0.4)
    f = both(both(np.abs(b.y - strap(b.x) + 1.2) - 1.9, np.abs(b.z) - 5.4 * ramp(330, 337, b.x) - 0.5, 0.5), np.maximum(332 - b.x, b.x - 404), 0.4)
    knob = both(np.hypot(np.maximum(np.abs(b.x - 348.6) - 2, 0), b.z) - 3.4, np.abs(b.y - strap(b.x) - 0.6) - 1.4, 0.6)
    m["shroud"] = glue(m["shroud"], skin(b, join(f, knob, 0.3), 7000))

    # trigger guard, and the gold trigger inside it
    t = Sheet((335, -90), (425, -40), 0.12)
    loop = t.outline(curve([(357.4, -52), (355.4, -60), (358.8, -69.4), (368, -76.6), (384, -80.6), (397.6, -80), (406.6, -75), (411, -66), (410.4, -57), (406, -50), (395, -47), (365, -47)], 240))
    b = Block((342, -86, -9), (417, -46, 9), 0.4)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    d = t.read(loop, x, y)[:, :, None]
    f = both(both(d - 2.3, -d, 0.6), np.abs(b.z) - 3.4 - 3.0 * ramp(-58, -74, b.y), 1.0)
    f = both(f, b.y + 49.2, 0.3)
    prong = both(rod(b.x, b.y, b.z * 0, (346.6, -50.4, 0), (354.6, -56.4, 0), 1.3, flat=False), np.abs(b.z) - 3.2, 0.6)
    plate = both(both(np.abs(b.y + 49.6) - 0.9, np.abs(b.z) - 6.5, 0.4), np.abs(b.x - 380) - 32, 0.4)
    m["guard"] = skin(b, join(join(f, prong, 1.0), plate, 0.6), 16000)
    way = curve([(392, -49.6), (384, -51), (375.6, -53.6), (369.4, -57.4), (366, -62.6), (365, -68), (367.4, -73)], 16, closed=False)
    b = Block((360, -77, -5), (395, -47, 5), 0.32)
    f = None
    for i in range(15):
        q = rod(b.x, b.y, b.z * 0, (way[i][0], way[i][1], 0), (way[i + 1][0], way[i + 1][1], 0), 1.35, flat=False)
        f = q if f is None else np.minimum(f, q)
    m["gold"] = skin(b, both(f, np.abs(b.z) - 3.3, 1.0), 5000)
    write(f"{out}/citori-metal.glb", m)


if __name__ == "__main__":
    citori(sys.argv[1])
