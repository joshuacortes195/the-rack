# rifles. x runs from the butt to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

from bake import bake, save
from paint import Art, Grain
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded

grain = Grain(4)
FLAT = (np.eye(3) * 0.001, np.zeros(3))


# soft noise in a few sizes at once
def cloud(a, b, size, size_b, layers=3):
    out, k = 0, 1.0
    for i in range(layers):
        out = out + k * grain.read(np.asarray(a) + 31.7 * i, np.asarray(b) + 17.3 * i, size / 2 ** i, size_b / 2 ** i)
        k *= 0.55
    return out / 1.35


# oiled walnut: dark lines along the grain, stripes of flame across it, and tiny open pores
def walnut(x, y, z):
    wave = 7 * cloud(x, z * 0.6 + y * 0.3, 90, 50, 2)
    ring = y + 0.55 * np.abs(z) + wave
    vein = cloud(x, ring, 160, 7.0, 3)
    flame = cloud(x + 0.35 * y + 0.3 * wave, y + z * 0.4, 5.5, 34, 2) * (0.55 + 0.45 * np.clip(cloud(x, y, 60, 40, 2) + 0.6, 0, 1.6))
    fine = cloud(x + 0.5 * y + 0.4 * wave, y + z * 0.4, 1.7, 16, 2)
    t = np.clip(0.46 + 0.19 * flame + 0.13 * vein + 0.09 * fine, 0, 1)[:, None]
    dark, mid, light = np.array([0.026, 0.0055, 0.0032]), np.array([0.120, 0.0235, 0.0088]), np.array([0.31, 0.078, 0.024])
    c = np.where(t < 0.5, dark + (mid - dark) * t * 2, mid + (light - mid) * (t * 2 - 1))
    line = ramp(0.75, 1.7, cloud(x, ring, 210, 3.4, 2))[:, None]
    c = c * (1 - 0.62 * line)
    pore = ramp(1.3, 2.3, grain.read(x, ring * 1.0 + z * 0.8, 3.6, 0.24))
    return c * (1 - 0.45 * pore)[:, None], pore


def model70(out):
    # the wood from the side, top and bottom edge, then half its width at each spot along the way
    top = [(-2, -30), (3, -22), (9, -17.4), (24, -16.6), (120, -15.3), (226, -14.2), (238, -15.6), (248, -19.4), (257, -25.6), (264, -29.4), (272, -30.6), (282, -28.2), (300, -21.6), (322, -15.4), (345, -9.4), (356, -7.4), (430, -7.2), (490, -7.0), (500, -3.0), (764, -2.6), (776, -3.4)]
    low = [(-2, -146), (3, -147), (24, -142), (100, -121), (218, -91), (226, -90.2), (231, -93.5), (235, -101), (240, -106), (268, -114), (272, -113), (275, -104), (279, -92.5), (286, -80.5), (296, -70), (307, -63.2), (322, -59.3), (338, -58), (400, -57), (490, -49.6), (560, -44.7), (640, -39.3), (700, -35.2), (750, -31.8), (768, -30.2), (774, -27), (777, -20)]
    wide = [(-2, 18.5), (6, 20), (24, 20.5), (120, 19.5), (200, 19), (235, 19.5), (262, 19.5), (285, 20), (320, 22), (360, 24.5), (430, 25.5), (500, 25.5), (560, 24.3), (640, 22.6), (733, 20.4), (768, 19.0), (776, 15.5)]
    # smooth through the measured spots, without overshooting between them
    lines = {id(t): PchipInterpolator(*np.array(t, float).T, extrapolate=False) for t in (top, low, wide)}
    at = lambda table, x: np.interp(x, *np.array(table).T) if id(table) not in lines else lines[id(table)](np.clip(x, table[0][0], table[-1][0]))
    cheek_sheet = Sheet((40, -110), (250, -5), 0.4)
    cheek = cheek_sheet.outline(curve([(226, -40), (190, -20), (130, -14), (84, -26), (66, -50), (80, -72), (120, -80), (170, -72), (212, -58)], 200))
    barrel = [(530, 13.9), (546, 13.7), (560, 13.4), (584, 12.4), (604, 11.4), (624, 10.6), (644, 9.9), (664, 9.4), (704, 9.15), (784, 8.85), (904, 8.55), (1004, 8.1), (1120, 7.75)]

    def wood(b):
        x = b.x
        hi, lo, w = at(top, x), at(low, x), at(wide, x)
        # the comb sits on a round top, the fore end has straight sides up to the barrel
        front = ramp(300, 350, x)
        mid = hi - (hi - lo) * (0.40 * (1 - front) + 0.42 * front)
        above = b.y > mid
        tall = np.where(above, hi - mid, mid - lo)
        q = np.abs(b.y - mid) / tall
        n = np.where(above, 2.3 + 9 * front, 2.5 + 0.5 * front)
        # the cheekpiece, a raised pad on the left with a crisp edge
        d = cheek_sheet.read(cheek, np.broadcast_to(b.x, b.shape[:2] + (1,))[:, :, 0], np.broadcast_to(b.y, b.shape[:2] + (1,))[:, :, 0])[:, :, None]
        side = w + np.where(b.z < 0, 4.8 * ramp(0.8, -2.2, d) * ramp(-8, -30, d * 0 + b.y), 0)
        rho = (q ** n + (np.abs(b.z) / side) ** n) ** (1 / n)
        f = (rho - 1) * np.minimum(side, tall) * 0.94
        f = np.maximum(f, -(b.x + 0.0) + 0.0035 * np.clip(b.y + 85, -70, 70) ** 2 * 0.25)
        # room for the barrel and the action, and the low spot under the bolt
        r = np.hypot(b.y, b.z)
        f = cut(f, np.maximum(r - at(barrel, x) - 0.8, 536 - x), 0.4)
        f = cut(f, np.maximum(r - 17.2, np.abs(x - 443) - 95), 0.4)
        port = np.maximum(np.maximum(np.abs(x - 459.5) - 36, -20.5 - b.y), 22.6 - b.z)
        f = cut(f, port, 1.2)
        # the slot the bolt handle drops into, and a rounded nose
        slot = np.minimum(rod(b.x, b.y, b.z, (383, 6, 14), (381.5, -13, 20), 7.4, 6.8, flat=False), rod(b.x, b.y, b.z, (381.5, -13, 18), (375.5, -27, 30), 6.4, 6.0, flat=False))
        f = cut(f, slot, 0.8)
        return both(f, b.x - 774, 7.0)

    # where the checkering goes, drawn from the side
    s = Sheet((190, -120), (730, 0), 0.25)
    grip = s.outline(np.array([(208, -70.5), (232, -64), (258, -52), (283, -33), (318, -21), (356, -17.5), (329, -36.5), (349, -52), (322, -52.5), (300, -58), (284, -70), (273, -84), (265, -97.5), (238, -88.5), (232, -78)]))
    fore = s.outline(np.array([(513, -7.8), (686, -7.8), (659, -20.8), (685, -29.5), (652, -60), (560, -60), (532, -31), (552, -20.8)]))

    def look(p, n, side):
        x, y, z = p.T
        c, pore = walnut(x, y, z)
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": np.full(count, 0.34, np.float32), "coat": np.zeros(count, np.float32), "height": (-0.02 * pore).astype(np.float32)}
        paint["rough"] += 0.02 * grain.read(x, y + z, 3.0)
        d = np.minimum(s.read(grip, x, y), s.read(fore, x, y))
        # twenty lines an inch, two ways, so they cross into little diamonds
        cell = 1.27
        u, v = (x * 0.5 + y * 0.866) / cell % 1, (x * 0.5 - y * 0.866) / cell % 1
        cut_in = np.minimum(np.abs(u - 0.5), np.abs(v - 0.5)) * 2
        inside = np.clip(-d / 0.25, 0, 1) * (np.abs(n[:, 2]) > 0.22)
        paint["height"] += 0.36 * np.clip(cut_in * 1.6, 0, 1) * inside - 0.36 * inside
        paint["color"] *= (1 - inside * (0.80 - 0.85 * np.clip(cut_in * 1.7, 0, 1)))[:, None]
        paint["rough"] += 0.2 * inside
        edge = np.clip(1 - np.abs(d) / 0.3, 0, 1) * (np.abs(n[:, 2]) > 0.22)
        paint["color"] *= (1 - 0.5 * edge)[:, None]
        paint["height"] -= 0.12 * edge

        def swap(ink, color, rough):
            ink = np.clip(ink, 0, 1).astype(np.float32)
            paint["color"] += (np.array(color, np.float32) - paint["color"]) * ink[:, None]
            paint["rough"] += (rough - paint["rough"]) * ink
            paint["height"] += (0 - paint["height"]) * ink
        # rubber pad, black fore end tip and black grip cap, each with a fine joint
        swap((24.6 - x) / 0.15, (0.018, 0.018, 0.019), 0.82)
        swap((x - 733) / 0.15, (0.007, 0.007, 0.0075), 0.24)
        cap = -100.8 - 0.29 * (x - 240)
        swap((cap - y) / 0.15 * ((x > 228) & (x < 280)), (0.010, 0.010, 0.0105), 0.35)
        for joint in (np.abs(x - 24.6), np.abs(x - 733), np.where((x > 228) & (x < 280), np.abs(y - cap), 9)):
            groove = np.clip(1 - joint / 0.28, 0, 1)
            paint["height"] -= 0.12 * groove
            paint["color"] *= (1 - 0.6 * groove)[:, None]
        # nothing shows under the metal, so it stays dark
        hidden = (np.hypot(y, z) < 17.6) & (x > 330) & (y > -17.6) & (n[:, 1] > -0.2) & (np.abs(z) < 17.4)
        paint["color"] *= np.where(hidden, 0.25, 1)[:, None]
        return paint
    parts = {}
    for name, lo, hi, a, z in (("butt", (-3, -150), (412, -4), -9e9, 395), ("fore", (378, -66), (780, 0), 395, 9e9)):
        b = Block((lo[0], lo[1], -28), (hi[0], hi[1], 28), 0.62)
        part = bake(b, wood(b).astype(np.float32), look, 36000, 2048, front=(0.8, 0.9, 1.25), keep=lambda c, a=a, z=z: (c[:, :, 0].max(axis=1) >= a) & (c[:, :, 0].min(axis=1) <= z))
        part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
        parts[name] = part
    print("stock", save(f"{out}/model70-stock.glb", parts, FLAT) // 1024, "KB")

    metal = {}
    # the barrel is turned, so it's a tube with the measured widths, and a rounded muzzle with a dark hole
    line = np.array(barrel)
    xs = np.concatenate([np.linspace(531, 700, 60), np.linspace(706, 1120, 40)])
    prof = [(x, np.interp(x, *line.T)) for x in xs] + [(1122.5, 7.6), (1124.2, 7.0), (1125, 6.0), (1125, 4.6), (1124, 3.9)]
    pts = np.array([(x, 0, 0) for x, _ in prof], float) + np.outer(np.arange(len(prof)) * 1e-6, [1, 0, 0])
    b = Block((1112, -10, -10), (1126.5, 10, 10), 0.3)
    r = np.hypot(b.y, b.z)
    tip = both(r - 7.78, b.x - 1125, 2.2)
    tip = cut(tip, r - 3.9, 0.5)
    metal["barrel"] = glue(tube(np.array([(x, 0, 0) for x in xs]), np.interp(xs, *line.T), 64), skin(b, tip, 5000))
    metal["bore"] = tube(np.array([(1113, 0, 0), (1119, 0, 0)]), 3.95, 32)

    # the action: a round ring up front, the bridge behind, flat tops with screw holes, open on the right between them
    b = Block((316, -19, -19), (540, 18, 19), 0.5)
    r = np.hypot(b.y, b.z)
    ring = both(both(r - 16.6, b.y - 15.4, 0.5), np.abs(b.x - 516.5) - 20.4, 0.5)
    bridge = both(both(r - 15.6, b.y - 11.5, 0.5), np.abs(b.x - 400) - 24, 0.5)
    tray = both(np.maximum(r - 16.4, b.y + 6.8), np.abs(b.x - 440) - 92, 0.5)
    wall = both(np.maximum(r - 16.4, np.maximum(b.z + 9.5, b.y - 5.5)), np.abs(b.x - 460) - 40, 0.5)
    act = join(join(join(ring, bridge, 0.6), tray, 0.6), wall, 0.6)
    act = cut(act, np.maximum(r - 9.3, b.x - 495), 0.3)
    # the tang runs down the back of the wrist
    act = join(act, both(np.abs(b.y + 9.2 - 0.27 * (b.x - 346)) - 2.0, np.maximum(np.abs(b.z) - 6 * ramp(316, 330, b.x) - 0.5, np.maximum(b.x - 352, 318 - b.x)), 0.8), 1.0)
    for x in (505, 527, 383, 415):
        act = cut(act, np.maximum(np.hypot(b.x - x, b.z) - 1.9, 9.0 - b.y), 0.3)
    metal["action"] = skin(b, act, 26000)
    # bolt: a bright round body
    xs = np.linspace(388, 497, 30)
    metal["bolt"] = tube(np.array([(x, 0, 0) for x in xs]), 7.9, 48)
    b = Block((340, -14, -13), (392, 13, 13), 0.4)
    r = np.hypot(b.y, b.z)
    shroud = both(r - np.interp(b.x, [343, 350, 372, 378], [8.6, 9.8, 10.4, 10.0]), np.abs(b.x - 360) - 17, 1.0)
    shroud = cut(shroud, np.maximum(np.abs(b.y - 4.4) - 0.8, np.maximum(10 - b.x + 345, 7.5 - np.abs(b.z))), 0.3)
    shroud = cut(shroud, r - 0 + np.where(b.x < 345.5, -3.6, 99), 0.3)
    root = both(r - 9.7, np.abs(b.x - 381.5) - 5.3, 0.5)
    lever = both(rod(b.x, b.y, b.z, (368, 5.5, 9), (354, 6.4, 11.4), 2.1, 1.7, flat=False), np.abs(b.z - 10) - 2.6, 0.4)
    metal["shroud"] = skin(b, join(join(shroud, root, 0.3), lever, 0.6), 11000)
    # the handle sweeps down and back to a round knob
    b = Block((350, -60, 4), (392, 4, 50), 0.42)
    way = curve([(383, -3, 9), (383, -9, 14), (380, -19, 21), (374, -30, 28), (369, -38, 33)], 16, closed=False)
    f = None
    for i in range(15):
        seg = rod(b.x, b.y, b.z, way[i], way[i + 1], 4.6 - 0.05 * i, 4.55 - 0.05 * i, flat=False)
        f = seg if f is None else join(f, seg, 0.8)
    d = np.array([-0.32, -0.80, 0.50])
    m = np.array([365.8, -45.8, 37.4])
    px, py, pz = b.x - m[0], b.y - m[1], b.z - m[2]
    al = px * d[0] + py * d[1] + pz * d[2]
    knob = np.sqrt(np.maximum(px ** 2 + py ** 2 + pz ** 2 - al ** 2, 0) + (al * 0.92) ** 2) - 10.2
    metal["handle"] = skin(b, join(f, knob, 3.0), 9000)

    # the bottom metal: guard, trigger and the hinged floorplate
    b = Block((318, -92, -15), (498, -46, 15), 0.45)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    s2 = Sheet((310, -96), (502, -40), 0.15)
    loop = s2.outline(curve([(339.6, -54), (339, -64), (341.5, -75), (348.5, -83.5), (361, -87), (374, -86), (383.5, -80.5), (388.6, -71), (389.5, -62), (388.5, -54)], 200))
    d = s2.read(loop, x, y)
    guard = both(np.maximum(np.abs(d + 1.3) - 1.35, y + 57.0)[:, :, None], np.abs(b.z) - 5.8 - 0.8 * ramp(-70, -58, b.y), 0.9)
    base = lambda x: np.interp(x, [318, 338, 400, 490, 498], [-59.6, -58.6, -58.2, -50.6, -49.4])
    strap = both(np.maximum(np.abs(b.y - base(b.x) - 0.6) - 1.5, np.abs(b.x - 407) - 87), np.abs(b.z) - np.interp(b.x, [320, 340, 388, 396, 480, 494], [4, 6.5, 8, 13, 12.5, 9]), 0.9)
    strap = cut(strap, np.maximum(np.maximum(np.abs(b.x - 364) - 22, np.abs(b.z) - 4.6), -90 - b.y), 0.4)
    latch = both(np.hypot(b.x - 394.5, b.y + 60.4) - 2.6, np.abs(b.z) - 4, 0.6)
    metal["guard"] = skin(b, join(join(guard, strap, 1.5), latch, 0.8), 20000)
    way = curve([(361, -54), (356.5, -61), (352.6, -68), (351.8, -74.5), (353.6, -80), (356.2, -82.4)], 14, closed=False)
    b = Block((346, -86, -6), (366, -52, 6), 0.3)
    f = None
    for i in range(13):
        a, c = way[i], way[i + 1]
        seg = rod(b.x, b.y, b.z * 0.0, (a[0], a[1], 0), (c[0], c[1], 0), 1.75, flat=False)
        f = seg if f is None else np.minimum(f, seg)
    metal["trigger"] = skin(b, both(f, np.abs(b.z) - 3.9, 1.2), 4000)

    # crossbolt caps on both sides, and the two sling studs
    small = []
    for sz in (1, -1):
        b = Block((387, -49, min(sz * 21, sz * 29)), (407, -29, max(sz * 21, sz * 29)), 0.35)
        r = np.hypot(b.x - 397, b.y + 39)
        f = both(r - 7.0, np.abs(b.z - sz * 24.2) - 2.3, 0.5)
        small.append(skin(b, cut(cut(f, np.maximum(r - 2.0, 25.6 - sz * b.z), 0.3), np.maximum(np.abs(r - 5.4) - 0.25, 26.1 - sz * b.z), 0.2), 2500))
    for x0, y0 in ((82, -127.2), (705, -37.6)):
        b = Block((x0 - 8, y0 - 6, -5), (x0 + 8, y0 + 7, 5), 0.3)
        eye = both(np.hypot(b.x - x0, b.y - y0) - 3.7, np.abs(b.z) - 2.0, 0.6)
        eye = cut(eye, np.hypot(b.x - x0, b.y - y0) - 1.7, 0.4)
        small.append(skin(b, join(eye, both(np.hypot(b.x - x0, b.z) - 3.2, np.abs(b.y - y0 - 4) - 2, 0.4), 0.8), 1800))
    metal["studs"] = glue(*small)
    write(f"{out}/model70-metal.glb", metal)


GUNS = {"model70": model70}

if __name__ == "__main__":
    # a folder, then the names to carve. all of them without any
    for name in sys.argv[2:] or GUNS:
        GUNS[name](sys.argv[1])
