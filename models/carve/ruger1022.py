# a ruger 10/22 carbine. x runs from the butt to the muzzle, y up, z toward the right hand side. the barrel's middle is at y -1.5
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import loaf, slab, smooth, swap
from wood import birch, grain

FLAT = (np.eye(3) * 0.001, np.zeros(3))
AXIS = -1.5

top = smooth((-2, -45), (3, -44), (8, -43), (14, -42.4), (20, -40.6), (50, -37), (100, -31), (150, -25.6), (200, -20.7), (222, -18.6), (232, -19), (245, -21.5), (258, -23.2), (270, -21), (287, -14), (300, -7.6), (315, 0), (328, 5.6), (340, 5), (352, 0), (372, -2.6), (392, -3), (470, -3), (749, -2.8))
low = smooth((-2, -157), (14.5, -152), (50, -141), (100, -124), (150, -107), (200, -90.5), (212, -86.8), (222, -85.4), (235, -87), (250, -91), (262, -93.6), (266.4, -94), (268.6, -88), (272, -81), (278, -72), (287, -61), (300, -50.5), (312, -45.4), (325, -42.8), (340, -42), (480, -42.6), (560, -41), (700, -36), (738, -32.4), (749, -31.6))
wide = smooth((-2, 18.5), (14, 19.4), (100, 19), (200, 17), (240, 15.8), (262, 16), (300, 17.6), (340, 19.4), (400, 20.8), (480, 20.4), (600, 19.4), (749, 18.2))
share = smooth((0, 0.5), (200, 0.48), (258, 0.44), (330, 0.42), (400, 0.3), (749, 0.24))
up = smooth((0, 2.3), (220, 2.1), (330, 2.2), (380, 5), (749, 6))
down = smooth((0, 2.6), (220, 2.2), (268, 2.8), (330, 2.5), (749, 2.5))
# the curved end of the butt
rear = smooth((-160, 15.5), (-152, 14), (-145, 11.4), (-135, 11.8), (-122, 14.8), (-107, 16.2), (-90, 14.4), (-75, 10), (-63, 5), (-55, 1.4), (-50, 1), (-46, 4), (-42, 10))
thick = smooth((480, 11.8), (520, 11.4), (560, 10.4), (620, 9.2), (700, 8.2), (750, 7.75), (918, 6.6), (945, 6.6))


# half the width of the action, it narrows toward the back
tail = lambda x: 13.4 - 6.5 * ramp(352, 326, x)


def wood(b):
    f = loaf(b, top, low, wide, share, up, down)
    f = both(f, rear(b.y) - b.x, 1.6)
    # rounded nose
    f = both(f, b.x - 749, 8.0)
    # room for the action and the barrel
    pocket = np.maximum(np.abs(b.z) - tail(b.x) - 0.35, np.maximum(-14 - b.y, 328.5 - b.x))
    f = cut(f, np.maximum(pocket, b.x - 487), 0.5)
    r = np.hypot(b.y - AXIS, b.z)
    f = cut(f, np.maximum(r - thick(b.x) - 0.5, 470 - b.x), 0.5)
    # the wood dips under the port
    dip = np.maximum(np.interp(b.x, [391, 400, 463, 470], [-2, -7.2, -7.2, -2]) - b.y, np.maximum(np.abs(b.x - 431) - 41, 8 - b.z))
    return cut(f, dip, 1.6)


def ruger1022(out):
    def look(p, n, side):
        x, y, z = p.T
        c, pore = birch(x, y, z)
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.36 + 0.03 * grain.read(x, y + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.012 * pore).astype(np.float32)}
        # the black plate on the butt, with its little lip on top
        plate = np.maximum(rear(y) + 2.4 - x, np.minimum(13.8 - x, y + 48))
        swap(paint, plate / 0.15, (0.013, 0.013, 0.014), 0.5)
        joint = np.clip(1 - np.abs(plate) / 0.25, 0, 1)
        paint["height"] -= 0.12 * joint
        paint["color"] *= (1 - 0.6 * joint)[:, None]
        return paint
    parts = {}
    for name, lo, hi, a, z in (("butt", (-2, -156), (392, 9), -9e9, 375), ("fore", (358, -48), (753, 6), 375, 9e9)):
        b = Block((lo[0], lo[1], -24), (hi[0], hi[1], 24), 0.62)
        part = bake(b, wood(b).astype(np.float32), look, 30000, 2048, front=(0.8, 0.9, 1.25), keep=lambda c, a=a, z=z: (c[:, :, 0].max(axis=1) >= a) & (c[:, :, 0].min(axis=1) <= z))
        part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
        parts[name] = part
    print("stock", save(f"{out}/ruger1022-stock.glb", parts, FLAT) // 1024, "KB")

    m = {}
    # barrel, and the sleeve that holds the front sight
    xs = np.linspace(480, 918, 90)
    b = Block((914, -12, -12), (943, 9, 12), 0.3)
    r = np.hypot(b.y - AXIS, b.z)
    tip = join(both(r - 7.45, np.abs(b.x - 927.3) - 10, 0.5), both(r - 6.5, b.x - 939.8, 1.6), 0.3)
    m["barrel"] = glue(tube(np.array([(x, AXIS, 0) for x in xs]), thick(xs), 64), skin(b, cut(tip, r - 2.9, 0.8), 9000))
    m["bore"] = tube(np.array([(930, AXIS, 0), (935, AXIS, 0)]), 3.0, 24)
    # front sight: a ribbed ramp with a gold bead
    s = Sheet((910, 0), (945, 20), 0.1)
    blade = s.outline(rounded([(918, 3), (918, 15.4), (933.5, 15.6), (936, 12), (936.8, 3)], [0.3, 0.6, 3, 3, 0.3]))
    b = Block((915, 2, -6), (940, 17, 6), 0.25)
    f = slab(b, s, blade, -99, 99, 0.3)
    f = both(f, np.abs(b.z) - 1.6 - 2.2 * ramp(9, 6, b.y), 0.5)
    f = f + 0.35 * (np.abs((b.y / 1.5) % 1 - 0.5) < 0.22) * (b.x < 921) * (b.y < 13.5)
    m["sights"] = skin(b, f, 5000)
    b = Block((915.5, 12.5, -2.5), (919.5, 17, 2.5), 0.15)
    m["gold"] = skin(b, both(np.hypot(b.y - 14.6, b.z) - 1.0, np.abs(b.x - 918) - 0.5, 0.2), 700)
    # rear sight: a small folding leaf with a notch
    b = Block((519, 7, -10), (553, 21, 10), 0.3)
    base = both(both(np.abs(b.x - 536) - 13, np.abs(b.z) - 4.6, 0.8), np.maximum(b.y - 11.2, 8 - b.y), 0.5)
    leaf = both(both(np.abs(b.x - 536.5 - 0.12 * (b.y - 12)) - 1.1, np.abs(b.z) - np.interp(b.y, [11, 13.5, 14.2, 19], [3.6, 3.8, 7.4, 7.0]), 0.5), np.maximum(b.y - 19, 10 - b.y), 0.6)
    leaf = cut(leaf, np.maximum(np.abs(b.z) - 1.1, 15.8 - b.y), 0.3)
    m["sights"] = glue(m["sights"], skin(b, join(base, leaf, 0.8), 5000))

    # the action: flat sides, a soft round top that slopes down to the tail
    s = Sheet((320, -20), (495, 20), 0.15)
    side = s.outline(np.vstack([curve([(329.5, 2.5), (330.5, 6), (340, 9.2), (354, 11.6), (372, 12.5)], 40, closed=False), [(486, 12.5), (486, -13), (346, -13), (338, 1)]]))
    b = Block((326, -15, -16), (489, 15, 16), 0.45)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    d = s.read(side, x, y)[:, :, None]
    half = tail(b.x)
    f = both(d, np.abs(b.z) - half, 5.5)
    f = both(f, np.maximum(np.abs(b.z) - half, d), 0.2)
    # the port on the right, square behind and round in front, open deep enough to see the bolt
    port = both(both(np.maximum(404.8 - b.x, b.x - 466), np.abs(b.y + 0.3) - 6.9, 0.8), np.where(b.x > 459, np.hypot(b.x - 459, b.y + 0.3) - 6.9, -9), 0.2)
    f = cut(f, np.maximum(port, 3.0 - b.z), 0.5)
    # screws on top for a scope base
    for at in (375.5, 397, 463, 475.5):
        f = cut(f, both(np.hypot(b.x - at, b.z) - 1.9, 10.6 - b.y, 0.2), 0.3)
    m["receiver"] = skin(b, f, 26000)
    m["screws"] = glue(*[skin(q, both(both(np.hypot(q.x - at, q.z) - 1.75, np.abs(q.y - 11.9) - 1.0, 0.3), 0.35 - np.abs(q.z), 0.1), 900) for at in (375.5, 397, 463, 475.5) for q in [Block((at - 2.5, 10, -2.5), (at + 2.5, 14, 2.5), 0.2)]])
    # the bright bolt inside, and the ring of bare metal where the barrel goes in
    b = Block((403, -10, 1), (468, 4, 13), 0.35)
    f = both(both(np.maximum(405 - b.x, b.x - 464), np.maximum(b.y - 1.6, -6.3 - b.y), 0.4), np.maximum(b.z - 10.8, 2 - b.z), 0.6)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y + 4.1) - 0.6, 448 - b.x), 9.6 - b.z), 0.2)
    m["bolt"] = glue(skin(b, f, 3500), tube(np.array([(484.2, AXIS, 0), (486.6, AXIS, 0)]), 12.1, 48))
    b = Block((446, -4, 6), (463, 10, 27), 0.3)
    f = both(slab(b, s, s.outline(rounded([(451, -2.2), (450.6, 6.6), (454, 7.2), (458.6, 5.2), (458.8, -0.6)], 1.2)), 8, 24, 0.8), np.where(b.z > 15, np.abs(b.y - 2.4) - 4.6, -9), 1.2)
    f = cut(f, np.hypot(b.x - 460.4, b.z - 20) - 4.4, 0.6)
    m["handle"] = skin(b, f, 4000)

    # the band around the barrel and the fore end
    b = Block((699, -47, -24), (719, 14, 24), 0.42)
    r = np.hypot(b.y - AXIS, b.z)
    inside = join(loaf(b, top, low, wide, share, up, down), r - 8.4, 14.0)
    f = both(both(inside - 1.9, -inside - 0.4, 0.3), np.abs(b.x - 708.8) - 6.4, 0.9)
    lug = both(np.hypot(b.x - 708.6, b.y + 39) - 6.1, np.abs(b.z) - 4.4, 0.8)
    f = join(f, lug, 2.0)
    f = cut(f, both(np.hypot(b.x - 708.6, b.y + 39) - 3.6, 3.0 - np.abs(b.z), 0.2), 0.3)
    band = skin(b, f, 14000)
    b = Block((704, -44, -6), (713, -34, 6), 0.3)
    a = np.hypot(b.x - 708.6, b.y + 39)
    # the band only goes with the carbine stock
    write(f"{out}/ruger1022-band.glb", {"band": band, "screws": skin(b, cut(both(a - 3.3, np.abs(b.z) - 4.2, 0.5), np.maximum(a - 1.5, 3.2 - np.abs(b.z)), 0.2), 1800)})

    # trigger guard, one piece with the housing
    s = Sheet((325, -76), (482, -36), 0.12)
    outer = s.outline(rounded([(331, -40), (331, -42.6), (340.4, -46.4), (341.4, -58), (346.5, -68.4), (353, -70.8), (371, -70.8), (379.5, -67.4), (384, -59.4), (391, -56), (398.6, -56), (401, -48), (401, -40)], [0.2, 2, 6, 6, 5, 6, 8, 6, 6, 5, 0.6, 1, 0.2]))
    hole = s.outline(curve([(345.4, -47.6), (343.8, -54), (344.4, -61), (348.5, -66.6), (355, -68.4), (370, -68.4), (377.5, -65), (382, -58.4), (383.2, -52.4), (381, -46.8), (374.5, -44), (362, -43.3), (351, -43.6)], 160))
    b = Block((329, -73, -13), (403, -38, 13), 0.42)
    f = both(slab(b, s, outer, -99, 99, 0.3), np.abs(b.z) - np.interp(b.y, [-70, -60, -46, -42], [6.2, 6.4, 9.5, 11]) - 2.0 * ramp(384, 392, b.x) * (b.y > -58), 1.4)
    f = cut(f, slab(b, s, hole, -99, 99, 0.3), 0.8)
    safe = np.hypot(b.x - 390.4, b.y + 49)
    f = cut(f, np.maximum(safe - 4.3, 7.6 - np.abs(b.z)), 0.3)
    m["guard"] = skin(b, f, 18000)
    b = Block((385, -55, -13), (396, -43, 13), 0.35)
    safe = np.hypot(b.x - 390.4, b.y + 49)
    m["studs"] = skin(b, cut(both(safe - 3.9, np.abs(b.z) - 10.4, 0.7), np.maximum(safe - 2.0, 9.4 - np.abs(b.z)), 0.4), 2500)
    # trigger, the magazine lever and the bolt lock
    blade = s.outline(np.vstack([curve([(349.4, -42), (351.4, -46.5), (350, -52), (350.4, -58), (352.6, -63.6), (355, -66.6)], 30, closed=False), curve([(356, -65.4), (353.8, -60), (353.2, -54), (354.8, -48.6), (359, -45), (366, -42)], 30, closed=False)]))
    lever = s.outline(rounded([(399, -41), (413, -41), (412.4, -44), (408.4, -48.6), (405.4, -53.6), (403.2, -53.6), (400.4, -49.4)], [0.3, 0.3, 1, 2, 1, 1, 1]))
    hook = s.outline(rounded([(414, -41), (426, -41), (425, -45), (422.6, -50), (420.2, -57.2), (417.4, -57.2), (417.8, -53), (419.8, -48.6), (418.2, -44.6)], [0.2, 0.2, 2, 3, 1.3, 1.3, 2, 3, 3]))
    b = Block((346, -70, -9), (429, -39, 9), 0.36)
    f = np.minimum(np.minimum(slab(b, s, blade, -3.3, 3.3, 1.3), slab(b, s, lever, -6.4, 6.4, 0.9)), slab(b, s, hook, -4.0, 4.0, 1.0))
    m["trigger"] = skin(b, f, 9000)
    # the bottom of the magazine sits flush with the wood
    b = Block((425, -46, -14), (480, -38, 14), 0.4)
    f = both(both(np.abs(b.x - 452) - 23.6, np.abs(b.z) - 11, 2.5), np.abs(b.y + 41.4) - 2.2, 0.8)
    m["magazine"] = skin(b, f, 2500)
    write(f"{out}/ruger1022-metal.glb", m)


if __name__ == "__main__":
    ruger1022(sys.argv[1])
