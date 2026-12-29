# a remington 870 fieldmaster pump shotgun with a 28 inch barrel. x runs from the butt to the muzzle, y up, z toward the right hand side. the barrel's middle is at zero
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import checker, loaf, screw, slab, smooth, swap
from wood import grain, walnut

FLAT = (np.eye(3) * 0.001, np.zeros(3))
TUBE = -32.6

# butt stock: top edge, bottom edge and half width
top = smooth((-2, -56), (0, -50), (4, -46.8), (20, -44.6), (100, -36), (200, -26.5), (235, -23.2), (245, -23), (255, -25.4), (268, -27.6), (280, -25.8), (300, -18), (320, -7), (334, -0.2), (350, 6))
low = smooth((-2, -176), (12, -175), (30, -167), (60, -156), (100, -141), (150, -121), (200, -100.5), (220, -93.5), (230, -92), (240, -93), (256, -97), (268, -101.4), (273.6, -102.4), (276, -100), (280, -90), (290, -74), (300, -62), (310, -55), (325, -50.4), (340, -48.4), (350, -47.4))
wide = smooth((-2, 19), (10, 20.6), (60, 20.6), (150, 19), (225, 17.6), (265, 16.6), (300, 16), (334, 16.4), (350, 16.4))
share, up, down = smooth((0, 0.5), (260, 0.46), (350, 0.48)), smooth((0, 2.2), (240, 2.0), (350, 2.5)), smooth((0, 2.6), (220, 2.2), (272, 2.7), (350, 2.8))
rear = smooth((-176, 11), (-140, 7), (-100, 3), (-60, 0.1), (-50, 1), (-44, 5))
pad = smooth((-164, 38.6), (-150, 34), (-130, 29), (-100, 24.6), (-70, 22), (-45, 23.6))
front = lambda y: 334 + np.clip(-y, -6, 60) * 0.262
# fore end
f_top = smooth((583, -17.6), (590, -16.6), (612, -15.2), (626, -12), (638, -7), (648, -5.4), (806, -4.8), (812, -5.6), (816, -8))
f_low = smooth((583, -53.6), (588, -54.4), (700, -54.2), (806, -53.2), (812, -52), (816, -48))
f_wide = smooth((583, 19.4), (600, 20.6), (640, 22.4), (790, 22.2), (808, 21), (816, 17.6))


def butt(b):
    f = loaf(b, top, low, wide, share, up, down)
    f = both(f, rear(b.y) - b.x, 3.5)
    return both(f, b.x - front(b.y) + 0.4, 0.4)


def fore(b):
    f = loaf(b, f_top, f_low, f_wide, lambda x: 0.46 + 0 * x, lambda x: 3.6 + 0 * x, lambda x: 2.7 + 0 * x)
    f = both(both(f, 584 - b.x, 1.5), b.x - 815.4, 2.5)
    # a long groove for the fingers along both sides
    groove = np.hypot(np.maximum(np.abs(b.x - 722) - 74, 0) * 0.7, np.hypot((b.y + 15.5) * 0.8, np.abs(b.z) - 27.5)) - 8.6
    f = cut(f, groove, 5)
    # room for the barrel
    return cut(f, np.hypot(np.minimum(b.y, 0), b.z) - 12.4, 0.8)


thick = smooth((530, 12.6), (560, 11.5), (650, 10.8), (900, 10.5), (1231, 10.4))
rib = smooth((536, 12.6), (552, 16.8), (850, 15.9), (1220, 14.4), (1228, 14.4))


def remington870(out):
    s = Sheet((205, -120), (830, 25), 0.25)
    grip = s.outline(np.array([(212, -79), (232, -69.6), (262, -54.6), (300, -31.6), (330, -13.6), (325, -21), (313, -27), (320, -31.6), (333.6, -35.6), (311, -40.6), (291, -56.6), (278, -72), (267, -88), (263.6, -93), (252, -89.4), (255, -82), (246, -86.6), (228, -83.2)]))
    hold = s.outline(np.array([(622, -27.4), (783, -26.8), (761, -38), (776, -43.4), (783, -51.8), (783, -62), (630, -62), (630, -52.6), (645.6, -41.4)]))

    def look(p, n, side):
        x, y, z = p.T
        c, pore = walnut(x, y, z, 0.08)
        c = c * np.array([1.3, 1.75, 2.1])
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.38 + 0.03 * grain.read(x, y + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.02 * pore).astype(np.float32)}
        checker(paint, np.minimum(s.read(grip, x, y), s.read(hold, x, y)), x, y, (np.abs(n[:, 2]) > 0.14) * 1.0, cell=1.35, dark=0.72)
        # the rubber pad, and the thin black plate behind it
        edge = np.where(x < 60, pad(y) - x, -9)
        swap(paint, edge / 0.15, (0.017, 0.017, 0.018), 0.72)
        for joint in (np.abs(edge), np.abs(edge - 5.6)):
            groove = np.clip(1 - joint / 0.3, 0, 1)
            paint["height"] -= 0.14 * groove
            paint["color"] *= (1 - 0.6 * groove)[:, None]
        return paint
    parts = {}
    b = Block((-2, -178, -23), (350, 8, 23), 0.66)
    parts["butt"] = bake(b, butt(b).astype(np.float32), look, 32000, 2048, front=(0.8, 0.9, 1.25))
    b = Block((582, -57, -25), (818, -2, 25), 0.6)
    parts["fore"] = bake(b, fore(b).astype(np.float32), look, 20000, 2048, front=(0.8, 0.9, 1.25))
    for p in parts.values():
        p["pictures"]["orm"] = p["pictures"]["orm"][::2, ::2]
    # one file each, so either can be swapped
    for name, p in parts.items():
        print(name, save(f"{out}/remington870-{name}.glb", {name: p}, FLAT) // 1024, "KB")

    line = lambda y, a, z, n=60: np.array([(x, y, 0) for x in np.linspace(a, z, n)])
    m = {}
    # barrel, with a rounded open end
    xs = np.linspace(520, 1212, 90)
    b = Block((1206, -12, -12), (1233, 12, 12), 0.35)
    r = np.hypot(b.y, b.z)
    tip = cut(both(r - 10.4, b.x - 1231, 2.2), r - 9.2, 0.6)
    barrel = [tube(np.array([(x, 0, 0) for x in xs]), thick(xs), 72), skin(b, tip, 9000)]
    m["bore"] = tube(line(0, 1216, 1222, 2), 9.4, 40)
    # the raised rib stands on twelve little posts
    b = Block((534, 6, -6), (1230, 19, 6), 0.55)
    high = rib(b.x)
    f = both(both(np.abs(b.z) - 3.9, np.maximum(b.y - high, thick(b.x) - 1.2 - b.y), 0.4), np.maximum(536.4 - b.x, b.x - 1227), 0.4)
    k = (b.x - 599.4) % 56.9
    window = np.maximum(np.maximum(np.abs(k - 23.4) - 23.2, b.y - high + 2.5), np.maximum(556 - b.x, b.x - 1214))
    f = cut(f, window, 0.6)
    f = f + 0.18 * (np.abs((b.z / 1.3) % 1 - 0.5) < 0.22) * (b.y > high - 0.8)
    barrel.append(skin(b, f, 26000))
    # the lug that holds the barrel to the tube
    b = Block((814, -50, -18), (824, 0, 18), 0.4)
    f = np.minimum(np.hypot(b.y - TUBE, b.z) - 14.6, both(np.abs(b.z) - 6.5, np.maximum(b.y + 6, TUBE - b.y), 1.0))
    barrel.append(skin(b, both(f, np.abs(b.x - 819) - 3.2, 0.6), 4000))
    # the tube under the barrel, the two bars that slide with the fore end, and the cap
    barrel.append(tube(line(TUBE, 530, 818), 11.4, 64))
    b = Block((530, -24, -17), (592, -12, 17), 0.4)
    bars = both(both(np.abs(np.abs(b.z) - 13.6) - 1.2, np.abs(b.y + 18) - 3.6, 0.5), np.abs(b.x - 561) - 30)
    m["steel"] = [skin(b, bars, 3000)]
    m["barrel"] = glue(*barrel)
    b = Block((821, -50, -17), (850, -15, 17), 0.35)
    r, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.y - TUBE, b.z)
    size = np.interp(b.x, [822, 826, 826.5, 835, 838.6, 840], [14.6, 14.6, 13.8, 13.6, 10.5, 5])
    f = both((r - size) * 0.86, np.maximum(822 - b.x, b.x - 840), 0.8)
    f = f + 0.35 * (np.abs((a / (2 * np.pi) * 60) % 1 - 0.5) < 0.25) * (b.x > 827) * (b.x < 834.6) * (r > 12.6)
    pin = both(r - np.interp(b.x, [839, 842, 844, 847.4], [2.2, 2.2, 3.2, 3.0]), b.x - 847.6, 0.7)
    m["shroud"] = [skin(b, join(f, np.maximum(pin, 838 - b.x), 0.6), 9000)]

    # receiver: flat sides, a round top and a long slope down to the stock
    shape = s.outline(np.vstack([[(334, -0.2)], curve([(345, 5), (357, 9.4), (370, 12.7), (384, 14.4), (400, 15)], 30, closed=False), [(535.6, 16), (535.6, -46.4), (521, -46.4), (514, -44.2), (500, -43.4), (400, -44), (346, -46)]]))
    hi = smooth((334, 0), (345, 5), (357, 9.4), (370, 12.7), (384, 14.4), (400, 15), (536, 16))
    b = Block((332, -48, -18), (538, 18, 18), 0.5)
    a, c = np.clip(b.y - hi(b.x) + 11.5, 0, 11.5), np.clip(-39.5 - b.y, 0, 5)
    half = 16.4 - (11.5 - np.sqrt(np.maximum(11.5 ** 2 - a ** 2, 0.5))) - (5 - np.sqrt(np.maximum(25.5 - c ** 2, 0.5)))
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    side = s.read(shape, x, y)[:, :, None]
    f = both(side, (np.abs(b.z) - half) * 0.8, 0.9)
    # the opening on the right, and the one underneath
    port = both(both(np.abs(b.x - 478) - 35, np.abs(b.y - 1) - 9.6, 4), 5 - b.z, 0.5)
    under = both(both(np.abs(b.x - 472) - 44, np.abs(b.z) - 11, 4), b.y + 36, 0.5)
    f = cut(cut(f, port, 0.7), under, 0.7)
    m["receiver"] = skin(b, f, 34000)
    # the bolt you see through the opening, with the claw at its front
    b = Block((436, -11, -12), (516, 12, 16), 0.45)
    r = np.hypot(b.y, b.z)
    f = both(r - 13.2, np.abs(b.x - 476) - 37, 0.5)
    f = cut(f, both(np.abs(b.y - 1) - 3.2, np.maximum(12.0 - b.z, 476 - b.x), 0.4), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - 470) - 0.4, 12.6 - r), 0.1)
    m["polished"] = skin(b, f, 9000)
    b = Block((426, -43, -12), (518, -35, 12), 0.45)
    f = both(both(np.abs(b.y + 40.2 - 0.012 * (b.x - 472)) - 1.0, np.abs(b.z) - 10.2, 0.5), np.abs(b.x - 472) - 42, 1.5)
    f = cut(f, both(np.abs(b.z) - 4.2, 500 - b.x, 2), 0.5)
    m["steel"].append(skin(b, f, 4000))
    m["steel"] = glue(*m["steel"])
    m["shroud"] += [screw((x0, -31.5, w * 16.3), r0, w, 0.5, 0.7) for x0, r0 in ((355.5, 3.1), (407, 2.5)) for w in (1, -1)]

    # trigger guard with the plate it hangs from
    t = Sheet((330, -82), (450, -36), 0.12)
    outer = t.outline(curve([(337.6, -47.6), (341.6, -55), (345.6, -63.6), (353, -70.8), (365, -74.4), (382, -74.6), (396, -70.2), (408, -62.6), (417, -57), (425, -52), (428, -47), (400, -44), (360, -44)], 260))
    window = t.outline(curve([(355, -52.6), (353.6, -59), (356.4, -66), (363, -70), (374, -71), (385, -70.2), (393.6, -65.4), (397.2, -57.6), (394.6, -50.4), (384, -48.6), (364, -48.8)], 260))
    tab = t.outline(rounded([(418, -42), (424.6, -51), (421, -57), (429.6, -51.4), (430.6, -48.6), (443, -47.8), (444.4, -43.6), (443, -42)], [0.4, 1, 1, 1, 1.5, 1, 0.6, 0.4]))
    b = Block((335, -77, -10), (447, -40, 10), 0.42)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    d = t.read(outer, x, y)[:, :, None]
    half = 8.4 - 3.4 * ramp(-49, -56, b.y) + 1.6 * ramp(-66, -74, b.y)
    f = cut(both(d, np.abs(b.z) - half, 1.3), t.read(window, x, y)[:, :, None], 1.2)
    f = join(f, slab(b, t, tab, -2.6, 2.6, 0.6), 0.5)
    m["guard"] = skin(b, f, 24000)
    way = curve([(367, -46), (362.4, -50.6), (359.6, -56), (359.2, -62), (361.4, -67), (364.4, -70)], 14, closed=False)
    b = Block((354, -74, -5), (372, -44, 5), 0.3)
    f = None
    for i in range(13):
        q = rod(b.x, b.y, b.z * 0, (way[i][0], way[i][1], 0), (way[i + 1][0], way[i + 1][1], 0), 1.6, flat=False)
        f = q if f is None else np.minimum(f, q)
    m["trigger"] = skin(b, both(f, np.abs(b.z) - 3.4, 1.1), 5000)
    # the safety button goes through the guard
    b = Block((345, -57, -9), (355, -47, 9), 0.25)
    m["shroud"].append(skin(b, both(np.hypot(b.x - 349.8, b.y + 52) - 3.4, np.abs(b.z) - 7.4, 0.6), 2500))
    # a stud for a sling under the stock
    b = Block((84, -158, -5), (98, -142, 5), 0.3)
    ring = both(np.hypot(b.x - 91, b.y + 149.6) - 4.6, np.abs(b.z) - 2.5, 1.0)
    stud = cut(join(ring, both(np.hypot(b.x - 91, b.z) - 3.2, np.abs(b.y + 146) - 3.6, 0.4), 1.0), np.hypot(b.x - 91, b.y + 150.4) - 2, 0.6)
    write(f"{out}/remington870-stud.glb", {"shroud": skin(b, stud, 2500)})
    m["shroud"] = glue(*m["shroud"])
    # a white bead at the end of the rib
    b = Block((1216, 13, -3), (1224, 21, 3), 0.18)
    ball = np.sqrt((b.x - 1220) ** 2 + (b.y - 17.6) ** 2 + b.z ** 2) - 1.75
    m["bead"] = skin(b, join(ball, both(np.hypot(b.x - 1220, b.z) - 1.2, np.abs(b.y - 15.6) - 1.6), 0.4), 1500)
    write(f"{out}/remington870-metal.glb", m)


if __name__ == "__main__":
    remington870(sys.argv[1])
