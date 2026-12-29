# a marlin 1895 sbl lever action. x runs from the butt to the muzzle, y up, z toward the right hand side. the barrel's middle is at y -1
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import checker, loaf, screw, slab, smooth, swap
from wood import grain, laminate

FLAT = (np.eye(3) * 0.001, np.zeros(3))
AXIS, TUBE = -1.0, -21.2

# butt stock
top = smooth((-2, -54), (4, -52.8), (50, -49.3), (100, -43), (150, -38.4), (190, -33.8), (202, -32.5), (210, -33.8), (220, -38.6), (230, -42.8), (240, -44.3), (250, -43.3), (262, -40), (275, -35), (300, -26.3), (312, -21.8), (340, -13))
low = smooth((-2, -178), (15, -172.6), (50, -160), (100, -140), (150, -121), (175, -111.6), (190, -109), (203, -110.5), (215, -115.5), (230, -122.3), (240, -125), (248.6, -125.4), (252, -122), (256, -115), (262, -106), (270, -96), (280, -86), (300, -72), (320, -61.4), (340, -53))
wide = smooth((-2, 20), (10, 20.6), (60, 20), (150, 18), (200, 17), (245, 16.6), (290, 16.2), (340, 14.6))
share, up, down = smooth((0, 0.5), (340, 0.46)), smooth((0, 2.2), (190, 2.0), (340, 2.5)), smooth((0, 2.6), (200, 2.2), (248, 2.8), (340, 2.6))
rear = smooth((-176, 14), (-145, 11), (-115, 7), (-90, 3), (-66, 0.6), (-52, 1))
pad = smooth((-166, 40), (-150, 36.4), (-120, 31), (-90, 27.4), (-50, 24.6))
front = lambda y: 321.5 + np.clip(-20 - y, -10, 40) * 0.385
# fore end
f_top, f_low = smooth((470, -4.6), (730, -4.6)), smooth((474, -35), (477, -38.4), (481, -41), (490, -43), (520, -42.9), (600, -41), (700, -37.6), (716, -36.2), (730, -35.2))
f_wide = smooth((474, 13), (480, 16.4), (492, 19), (560, 20), (660, 19.4), (730, 17.6))


def butt(b):
    f = loaf(b, top, low, wide, share, up, down)
    f = both(f, rear(b.y) - b.x, 2.5)
    return both(f, b.x - front(b.y), 0.5)


def fore(b):
    f = loaf(b, f_top, f_low, f_wide, lambda x: 0.24 + 0 * x, lambda x: 5 + 0 * x, lambda x: 2.7 + 0 * x)
    f = both(both(f, 476.4 - b.x, 2.5), b.x - 723.4, 0.4)
    return cut(f, np.hypot(b.y - AXIS, b.z) - 10.2, 0.5)


def marlin1895(out):
    s = Sheet((200, -130), (700, -5), 0.25)
    grip = s.outline(np.array([(207, -87), (222, -73), (240, -59), (262, -48), (290, -37.4), (315, -30.5), (304, -43), (322, -43), (300, -58.5), (285, -70.5), (272, -84), (260, -98), (246, -116.5), (218, -109.5), (217, -98)]))
    gem = s.outline(np.array([(240, -78), (256, -61.5), (280, -61.5), (264, -78)]))
    fore_grip = s.outline(np.array([(517, -13.5), (682, -13.5), (640, -28), (656, -32.6), (641, -37.5), (644, -60), (552, -60), (540, -36), (556, -28.6)]))

    def look(p, n, side):
        x, y, z = p.T
        c, pore = laminate(x, y, z)
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.32 + 0.03 * grain.read(x, y + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.01 * pore).astype(np.float32)}
        g = s.read(gem, x, y)
        d = np.minimum(np.maximum(s.read(grip, x, y), 3.2 - np.abs(g + 1.6) - 1.6), s.read(fore_grip, x, y))
        # the checkered part is a little browner
        warm = np.clip(-d / 0.25, 0, 1) * (np.abs(n[:, 2]) > 0.2) * (y < -8)
        paint["color"] *= 1 + warm[:, None] * np.array([0.14, 0.03, -0.12])
        checker(paint, d, x, y, (np.abs(n[:, 2]) > 0.2) * 1.0)
        edge = pad(y) - x
        swap(paint, np.where(x < 60, edge / 0.15, 0), (0.016, 0.016, 0.017), 0.78)
        for joint in (np.abs(edge), np.abs(edge - 5)):
            groove = np.clip(1 - joint / 0.3, 0, 1) * (x < 60)
            paint["height"] -= 0.14 * groove
            paint["color"] *= (1 - 0.6 * groove)[:, None]
        # tiny bumps on the rubber
        paint["height"] += np.where((x < 60) & (edge > 5), 0.03 * grain.read(x * 0.7 + z, y + z * 0.5, 0.9), 0).astype(np.float32)
        return paint
    parts = {}
    b = Block((-2, -178, -23), (340, -12, 23), 0.62)
    parts["butt"] = bake(b, butt(b).astype(np.float32), look, 30000, 2048, front=(0.8, 0.9, 1.25))
    b = Block((473, -46, -22), (726, -2, 22), 0.6)
    parts["fore"] = bake(b, fore(b).astype(np.float32), look, 16000, 2048, front=(0.8, 0.9, 1.25))
    for p in parts.values():
        p["pictures"]["orm"] = p["pictures"]["orm"][::2, ::2]
    # one file each, so either can be swapped
    for name, p in parts.items():
        print(name, save(f"{out}/marlin1895-{name}.glb", {name: p}, FLAT) // 1024, "KB")

    bright, shiny, black = [], [], []
    # barrel with a cap on its threads, and the tube under it
    line = lambda y, a, z, n=40: np.array([(x, y, 0) for x in np.linspace(a, z, n)])
    b = Block((926, -12, -11), (948, 10, 11), 0.3)
    r = np.hypot(b.y - AXIS, b.z)
    tip = both(r - 9.6, b.x - 946, 0.9)
    tip = cut(tip, np.maximum(np.abs(b.x - 931.2) - 0.25, 9.0 - r), 0.1)
    tip = both(tip, np.where(b.x > 934.6, np.abs(b.z) - 9.0, -9), 0.2)
    bright += [tube(line(AXIS, 470, 927), 9.6, 64), skin(b, cut(tip, r - 5.8, 0.9), 9000)]
    bore = tube(line(AXIS, 934, 940, 2), 5.9, 32)
    b = Block((904, -32, -10), (924, -9, 10), 0.32)
    r = np.hypot(b.y - TUBE, b.z)
    end = cut(both(r - 8.3, b.x - 921.4, 1.0), np.maximum(np.abs(b.x - 920.2) - 0.2, 7.7 - r), 0.1)
    hang = both(both(np.abs(b.x - 911) - 4.4, np.abs(b.z) - 3.4, 1.0), np.maximum(-14 - b.y, b.y + 9.6), 0.3)
    bright += [tube(line(TUBE, 730, 905), 8.3, 56), skin(b, join(end, hang, 0.6), 5000)]
    # the metal cap on the fore end with its sling loop
    b = Block((720, -48, -21), (743, -1, 21), 0.42)
    f = loaf(b, f_top, f_low, lambda x: f_wide(x) + 0.3, lambda x: 0.24 + 0 * x, lambda x: 5 + 0 * x, lambda x: 2.7 + 0 * x)
    f = both(both(f - 0.3, 723.2 - b.x, 0.4), b.x - 740, 4.0)
    f = cut(f, np.hypot(b.y - AXIS, b.z) - 9.7, 0.4)
    stud = lambda b, x, y: cut(join(both(np.hypot(b.x - x, b.y - y) - 4.4, np.abs(b.z) - 2.6, 1.0), both(np.hypot(b.x - x, b.z) - 3.4, np.abs(b.y - y - 5) - 4, 0.4), 1.0), np.hypot(b.x - x, b.y - y) - 2.1, 0.6)
    cap = skin(b, join(f, stud(b, 730, -40.4), 0.8), 11000)
    b = Block((90, -151, -6), (106, -134, 6), 0.35)
    write(f"{out}/marlin1895-stud.glb", {"stainless": skin(b, stud(b, 98, -143.4), 2500)})
    write(f"{out}/marlin1895-cap.glb", {"stainless": cap, "polished": glue(*[screw((731.5, -17.5, w * 17.9), 2.5, w) for w in (1, -1)])})
    # the tube runs on under the fore end
    bright.append(tube(line(TUBE, 470, 731), 8.3, 56))

    # receiver: flat sides, softened top edges, the slope behind and the lug the lever hangs from
    s = Sheet((300, -70), (485, 15), 0.15)
    shape = s.outline(np.vstack([[(311, -22.4), (320, -18.4), (326, -14.6), (332.4, -9), (337.6, -0.4), (343.5, 6.4), (347, 7.6), (476, 7.6), (476, -38.4), (430, -40.6), (400, -42.6), (370, -46), (350, -49.6), (335.4, -54.4), (331, -46), (326.5, -33), (321.4, -21.6)]]))
    b = Block((309, -66, -16), (479, 10, 16), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    side = s.read(shape, x, y)[:, :, None]
    half = 13.9 - 0.9 * ramp(468.5, 470.5, b.x) - 7.0 * ramp(331, 318, b.x) * (b.y > -30)
    f = both(side, np.abs(b.z) - half, 1.2)
    # a wide bevel along the top and down the back slope
    f = both(f, (np.abs(b.z) + 0.75 * np.maximum(b.y - 2.6, 0) - half) * 0.8, 0.6)
    port = np.minimum(rod(b.x, b.y, b.z * 0, (389.6, -6, 0), (450, -6, 0), 7.9, flat=False), np.maximum(np.abs(b.x - 402) - 11.5, np.abs(b.y + 10) - 4.4))
    f = cut(f, np.maximum(port, 2.2 - b.z), 0.9)
    gate = rod(b.x, b.y, b.z * 0, (416.6, -25, 0), (440, -25, 0), 8.6, flat=False)
    f = cut(f, np.maximum(gate, 9.0 - b.z), 0.8)
    lug = s.outline(rounded([(392, -40), (398.5, -46.6), (402, -53), (404, -59.6), (408, -62.6), (412.6, -60.6), (415, -53), (420, -45.8), (432, -40)], [0.2, 4, 6, 3, 3, 3, 6, 6, 0.2]))
    f = join(f, both(s.read(lug, x, y)[:, :, None], np.abs(b.z) - 7.6, 0.9), 0.8)
    # a slot behind for the hammer
    f = cut(f, np.maximum(np.maximum(np.abs(b.z) - 4.6, b.x - 345), -19 - b.y + 0.4 * (b.x - 312)), 0.4)
    bright.append(skin(b, f, 42000))
    # the bolt has grooves that twist around it
    b = Block((381, -14, 0), (459, 6, 13), 0.35)
    r, a = np.hypot(b.y + 4.4, b.z - 2.6), np.arctan2(b.y + 4.4, b.z - 2.6)
    f = both(r - 9.3, np.abs(b.x - 420) - 37.4, 0.4)
    twist = np.abs(((a / (2 * np.pi) * 6 + b.x / 75) % 1) - 0.5) * 9.7
    f = cut(f, np.maximum(np.maximum(twist - 1.5, 8.2 - r), b.x - 417), 0.6)
    f = cut(f, np.maximum(np.abs(b.x - 419.6) - 0.35, 8.7 - r), 0.1)
    shiny.append(skin(b, f, 9000))
    # loading gate: a plate with a scoop
    b = Block((406, -35, 6), (450, -15, 14), 0.3)
    f = both(rod(b.x, b.y, b.z * 0, (416.6, -25, 0), (440, -25, 0), 7.9, flat=False), np.maximum(b.z - 12.7, 8 - b.z), 0.6)
    f = cut(f, np.hypot(np.maximum(np.abs(b.x - 431) - 14, 0) * 0.55, np.hypot(b.y + 25.4, b.z - 14.6)) - 4.6, 0.5)
    shiny.append(skin(b, f, 5000))
    # screws, and the round safety button
    for w in (1, -1):
        shiny += [screw((344.5, -22, w * 13.5), 2.9, w, 1.2), screw((372, -25.4, w * 13.5), 2.3, w, 0.4), screw((339, -37.6, w * 13.5), 3.7, w, 0.05), screw((407.6, -55.5, w * 7.3), 3.5, w, 1.3)]
        b = Block((329, -30, min(w * 11, w * 17)), (340, -19, max(w * 11, w * 17)), 0.25)
        r, h = np.hypot(b.x - 334.4, b.y + 24.4), b.z * w
        f = both(r - 4.2, h - 14.9, 0.5) + 0.35 * (np.abs((r / 1.4) % 1 - 0.5) < 0.2) * (h > 14.3)
        shiny.append(skin(b, f, 1800))

    # lever: one flat piece with a finger loop and room for the trigger
    s = Sheet((260, -140), (410, -40), 0.15)
    outer = s.outline(np.vstack([curve([(349, -47), (370, -44.6), (388, -44.4), (396, -47.6), (401, -53.6), (404.4, -60.4), (398, -61.2), (390, -62.6), (385, -67), (381, -74), (375, -81), (366, -85.6), (356, -87.6), (350, -91), (345, -99), (337, -110), (326, -120), (312, -128.5), (300, -133.2), (291, -135.2), (281, -133), (272, -126.6), (267, -117.4), (266, -107), (268.5, -98.4), (274, -92), (290, -80), (305, -70.6), (318, -63.8), (326, -60), (331, -56.6), (336, -52)], 500)]))
    small = s.outline(curve([(336.4, -57), (337.6, -65), (342, -73.6), (349, -78.4), (357, -78.7), (367, -75), (374.4, -67.6), (376.6, -60), (373.4, -53.6), (366, -50.2), (352, -49.8), (341, -51.6)], 240))
    loop = s.outline(curve([(269.8, -107), (270, -115.6), (273.6, -123), (281, -129.6), (291, -131.7), (303, -129), (318, -121.4), (332, -110.4), (340, -100), (343.2, -91), (341.4, -81.6), (335.4, -73), (327.4, -68.2), (320, -67.3), (312, -69.5), (295, -80), (276, -94.4)], 300))
    b = Block((263, -138, -9), (407, -42, 9), 0.5)
    half = 5.0 + 2.2 * ramp(338, 300, b.x) * ramp(-72, -90, b.y)
    f = both(slab(b, s, outer, -99, 99, 0.2), np.abs(b.z) - half, 1.5)
    f = cut(cut(f, slab(b, s, small, -99, 99, 0.2), 1.0), slab(b, s, loop, -99, 99, 0.2), 1.5)
    bright.append(skin(b, f, 24000))
    s2 = Sheet((300, -75), (360, 12), 0.12)
    blade = s2.outline(np.vstack([curve([(338, -48), (339.6, -55.4), (343.4, -58.4), (345.6, -64), (350.8, -71.4)], 24, closed=False), curve([(351.6, -69.6), (347, -63), (345.6, -56.4), (347.2, -51), (350, -47)], 24, closed=False)]))
    hammer = s2.outline(rounded([(309.6, -23), (313, -15), (319.4, -8.4), (327, -4.4), (325.6, -1.6), (314.2, 3.2), (315, 6.8), (318.4, 6.2), (328.6, 1.6), (333.4, 0.8), (335.2, -1.8), (335, -6), (332, -20)], [1, 6, 6, 2, 2, 0.6, 1, 1, 3, 2, 1, 3, 1]))
    b = Block((307, -74, -6), (354, 9, 6), 0.35)
    f = np.minimum(slab(b, s2, blade, -3.2, 3.2, 1.0), slab(b, s2, hammer, -4.0, 4.0, 0.7))
    # little grooves where the thumb goes
    f = f + 0.3 * (np.abs((b.x / 1.5) % 1 - 0.5) < 0.2) * (b.y > 1.2) * (b.x < 328)
    bright.append(skin(b, f, 11000))

    # the long rail with its slots, and the peep sight at its back end
    b = Block((353, 1, -12), (645, 18, 12), 0.5)
    top_half = np.interp(b.y, [7, 10.2, 12.6, 13.4, 16.2], [8.4, 8.0, 10.5, 10.5, 8.0])
    f = both(both(np.abs(b.z) - top_half, np.maximum(np.maximum(357 - b.x, b.x - 642), b.y - 16), 0.5), np.where(b.x < 470, 7.3, 4.2) - b.y, 0.3)
    f = cut(f, np.maximum(np.hypot(b.y - AXIS, b.z) - 9.5, 476 - b.x), 0.3)
    teeth = np.maximum(np.maximum(np.abs((b.x - 385.2) % 10.12 - 5.06) - 2.65, 13.0 - b.y), np.maximum(376 - b.x, b.x - 632))
    teeth = np.maximum(teeth, 13.5 - np.abs(b.x - 451))
    f = cut(f, teeth, 0.3)
    f = both(f, (b.x - 642) * 0.7 + np.abs(b.z) * 0.5 - 3.2, 0.4)
    black.append(skin(b, f, 42000))
    b = Block((353, 7, -12), (384, 31, 12), 0.35)
    base = both(both(np.maximum(355.6 - b.x, (b.x - 371) * 0.55 + (b.y - 18) * 0.83), np.maximum(b.y - 18.4, 8 - b.y), 0.6), np.abs(b.z) - 9.6, 0.8)
    ring = both(np.hypot(b.y - 23.2, b.z) - 5.0, np.abs(b.x - 360.8) - 2.0, 0.6)
    ring = join(ring, both(both(np.abs(b.z) - 2.6, np.abs(b.x - 360.8) - 2.0, 0.4), np.abs(b.y - 18) - 2.4), 0.8)
    ring = cut(ring, np.hypot(b.y - 23.2, b.z) - 2.0, 0.5)
    black.append(skin(b, join(base, ring, 0.5), 9000))
    black += [screw((365.4, 13, w * 9.5), 2.8, w, 0.3) for w in (1, -1)]
    # front sight: a ramp, a blade, and a green glowing rod
    s = Sheet((870, 0), (930, 30), 0.12)
    ramp_ = s.outline(rounded([(877.6, 7), (878.4, 9.6), (889.4, 14.7), (919.4, 14.7), (921, 12.8), (921, 7)], [0.3, 0.8, 1, 1.4, 1.4, 0.3]))
    blade = s.outline(rounded([(894.8, 13), (894.8, 23.8), (913.8, 23.6), (914.2, 13)], [0.3, 0.8, 1.2, 0.3]))
    b = Block((875, 6, -7), (923, 26, 7), 0.35)
    f = join(slab(b, s, ramp_, -5.2, 5.2, 0.9), slab(b, s, blade, -2.7, 2.7, 0.5), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 902.2) - 4.4, 21.0 - b.y), -9), 0.3)
    f = cut(f, np.hypot(b.y - AXIS, b.z) - 9.4, 0.2)
    black.append(skin(b, f, 9000))
    fiber = tube(np.array([(x, 22.2, 0) for x in np.linspace(894.4, 907, 8)]), 1.15, 20)
    write(f"{out}/marlin1895-metal.glb", {"stainless": glue(*bright), "polished": glue(*shiny), "rail": glue(*black), "fiber": fiber, "bore": bore})


if __name__ == "__main__":
    marlin1895(sys.argv[1])
