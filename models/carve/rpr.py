# a ruger precision rifle in smoked bronze. x runs from the butt to the muzzle, y up, z toward the right hand side. the barrel's middle is close to zero
import sys

import numpy as np

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import screw, smooth

AXIS = 0.8
s = Sheet((-6, -176), (545, 34), 0.2)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]

LOWER = s.outline(rounded([(330, -16.6), (535, -16.6), (535, -41.4), (521, -47.4), (505, -53), (501.4, -58), (508.6, -70), (506.4, -75), (500, -75), (483, -66.6), (412, -82.6), (408, -79), (402, -75.4), (397, -75), (393, -79), (387.6, -90), (384, -91.6), (332, -91.6), (332, -66), (328, -61.4), (300, -61.4), (294, -52), (286, -46), (272.4, -44), (272.4, -31), (330, -31)],
                                 [0.4, 0.4, 3, 4, 4, 3, 2, 1.5, 1, 6, 1.5, 3, 3, 3, 4, 3, 1.5, 0.4, 4, 3, 3, 6, 6, 1, 0.6, 0.4]))
GUARD = s.outline(rounded([(340, -61.8), (340, -87.4), (384, -87.4), (388.6, -82), (392.8, -73.6), (390, -69), (376.4, -61.8)], [3, 6, 4, 4, 3, 5, 4]))
GRIP = s.outline(np.vstack([curve([(272.2, -45), (283, -46.4), (291, -50.6), (296, -56.4), (299.6, -61.6)], 24, closed=False), [(327, -61.6), (331.4, -65), (332, -70), (332, -92.4)], curve([(327, -94.6), (323.4, -99), (320.6, -110), (317, -132), (314.6, -150), (315.8, -156), (318.6, -162), (317.6, -167.6), (313, -170.4)], 50, closed=False), [(268, -162.6)], curve([(262.6, -159.6), (264.4, -149), (269, -128), (274, -106), (278.4, -90), (283.4, -76), (283.8, -68), (279, -61), (273.4, -55), (271.6, -50)], 60, closed=False)]))
MAG = s.outline(rounded([(420, -70), (420, -109.6), (419.2, -112), (419.6, -118.6), (424, -121.2), (429, -121), (501, -111.4), (504.6, -107), (504.6, -103), (500.4, -73), (498, -64), (440, -64)], [1, 1, 1, 2, 2, 1, 2, 2, 2, 1, 1, 1]))
SPINE = s.outline(rounded([(78.6, -9.4), (205, -9.8), (211, -4.6), (222.4, 6.6), (239.6, 6.6), (241, 4), (241, -37.6), (226, -38), (219, -46), (211.6, -54.2), (78.6, -54.2)], [1, 3, 4, 3, 1, 1, 0.6, 3, 4, 1, 1]))
WINDOWS = [s.outline(rounded(p, 2.6)) for p in ([(141, -43.8), (148, -27.8), (177.4, -26.6), (172.4, -40.8)], [(181.6, -44), (188.6, -27.4), (219, -26), (213.6, -39.6)])]
HOOK = s.outline(rounded([(33.6, -53.6), (160.4, -53.6), (156, -61), (122.6, -61), (112.6, -82.6), (130.6, -88), (134.2, -95), (131.6, -101.4), (124.4, -117.4), (117, -123.2), (35, -123.2), (33.6, -116)], [1, 1, 1, 4, 3, 4, 3, 6, 5, 4, 2, 2]))
GAPS = [s.outline(rounded(p, r)) for p, r in (([(40, -80), (44, -75), (66, -67.8), (70.4, -71), (77, -83.8), (121, -95.6), (124.4, -99.4), (118.4, -113.8), (51, -113.8), (41.4, -108.6)], [2, 4, 4, 4, 4, 3, 3, 3, 4, 4]), ([(70.6, -63), (73.6, -61.2), (108, -61.2), (110.8, -65), (106.4, -81.2), (84, -75.6), (79.6, -73)], [1.5, 1.5, 3, 3, 3, 3, 3]))]
CHEEK = s.outline(rounded([(65.4, 7), (68.4, 9.6), (217, 8.8), (219.4, 8), (212, -1), (204.4, -10.4), (78, -9.4), (70.4, -2.4)], [2, 2, 1, 0.6, 4, 2, 2, 5]))
TAIL = s.outline(rounded([(211.6, -54.4), (219, -54.4), (228.6, -46.4), (236, -44.6), (257, -44), (257, -37.4), (226, -38)], [0.6, 3, 6, 4, 0.4, 0.4, 3]))


# the eight sided tube around the barrel: flat on the sides, slanted above and below
def handguard(b):
    az = np.abs(b.z)
    top, side, low = b.y - 20.6, az - 22.0, -28.0 - b.y
    upper = (az - 22.0) * 0.848 + (b.y - 3.4) * 0.53
    under = (az - 22.0) * 0.80 + (-15.4 - b.y) * 0.60
    f = both(both(both(top, side, 0.6), low, 0.6), both(upper, under, 0.3), 0.6)
    f = both(f, np.maximum(535.8 - b.x, b.x - 934.6 + 4.6 * ramp(5, -2, b.y) * ramp(-16, -9, b.y)), 0.5)
    # hollow all the way through, open in a groove under the barrel
    f = cut(f, np.minimum(np.hypot(b.y - AXIS, b.z) - 18.4, both(az - 10.5, np.abs(b.y + 12) - 12.0, 3)), 0.6)
    for i in range(8):
        # a slanted window in the upper face
        lean = b.x - (604 + 42.4 * i) - 0.62 * (b.y - 10.6)
        f = cut(f, both(np.maximum(np.abs(lean) - 14.2, np.abs(b.y - 11.2) - 6.0), 4 - az, 2.4), 0.5)
        # and a long slot in the side and the bottom
        pill = lambda v: np.hypot(np.maximum(np.abs(b.x - 615.4 - 42 * i) - 13.4, 0), v) - 3.5
        f = cut(f, np.maximum(pill(b.y + 6.2), 14 - az), 0.4)
        f = cut(f, np.maximum(pill(b.z), b.y + 20), 0.4)
    return f


def rpr(out):
    m = {k: [] for k in ("coated", "receiver", "riser", "barrel", "rubber", "pad", "grip", "magazine", "steel", "knobs", "studs")}
    # ---- barrel and brake ----
    xs = np.linspace(538, 1142, 80)
    m["barrel"].append(tube(np.array([(x, AXIS, 0) for x in xs]), np.interp(xs, [538, 935, 1142], [12.6, 12.2, 10.8]), 72))
    b = Block((1139, -14, -15), (1202, 16, 15), 0.34)
    y, off = b.y - AXIS, np.hypot(b.y - AXIS, b.z)
    collar = both(both(off - 12.7, np.maximum(1141.4 - b.x, b.x - 1157), 0.6), np.where(np.abs(b.x - 1149) < 5.6, np.abs(y) * 0.5 + np.abs(b.z) * 0.866 - 11.7, -9), 0.3)
    eight = np.maximum(np.maximum(np.abs(y), np.abs(b.z)), (np.abs(y) + np.abs(b.z)) * 0.7071) - 12.3
    brake = both(eight, np.maximum(1158.2 - b.x, b.x - 1200.0), 0.8)
    for x0 in (1168.6, 1180.6, 1192.0):
        brake = cut(brake, both(np.hypot(b.x - x0, np.maximum(np.abs(y) - 5.0, 0)) - 4.1, 4.2 - np.abs(b.z), 0.2), 0.5)
    f = np.minimum(collar, both(np.minimum(brake, both(off - 10.6, np.abs(b.x - 1158) - 6)), -99 + 0 * b.x))
    m["barrel"].append(skin(b, cut(f, off - 4.6, 0.5), 26000))
    m["bore"] = tube(np.array([(1150, AXIS, 0), (1156, AXIS, 0)]), 4.7, 24)

    # ---- handguard ----
    b = Block((533, -31, -25), (938, 23, 25), 0.62)
    f = handguard(b)
    m["coated"].append(skin(b, f, 90000))
    m["studs"] += [screw((547.6, -6.6, w * 22.0), 3.6, w, 0.8, 0.8) for w in (1, -1)]

    # ---- the action: a black tube with flat faces, a rail on top and an opening on the right ----
    b = Block((252, -46, -20), (538, 30, 20), 0.52)
    az = np.abs(b.z)
    body = both(both(np.maximum(b.y - 9.6, -17.4 - b.y), az - 17.0, 0.6), (az - 17.0) * 0.8 + (b.y - 1.8) * 0.6, 0.6)
    body = both(body, np.maximum(329.4 - b.x, b.x - 535.4), 0.4)
    back = both(both(np.maximum(b.y - np.interp(b.x, [306, 307.6], [12.0, 14.4]), -31.6 - b.y), az - 15.6, 0.8), (az - 15.6) * 0.75 + (b.y - 4.0) * 0.66, 0.6)
    back = both(back, np.maximum(270 - b.x, b.x - 331), 0.4)
    hinge = both(both(np.maximum(b.y - 10.8, -44.2 - b.y), az - 16.6, 1.2), np.maximum(254.4 - b.x, b.x - np.where(b.y < -22, 285, 272.6)), 0.6)
    f = np.minimum(np.minimum(body, back), hinge)
    rail = both(both(np.maximum(b.y - 26.8, 6 - b.y), az - np.interp(b.y, [9, 20.6, 21.6, 24.2, 26.8], [13.4, 11.6, 10.6, 10.6, 9.0]), 0.4), np.maximum(330.6 - b.x, b.x - 535.6), 0.4)
    k = (b.x - 331.6) % 10.36
    rail = cut(rail, np.maximum(np.abs(k - 8.2) - 2.6, 23.0 - b.y), 0.2)
    f = join(f, rail, 0.4)
    # the opening, the track for the bolt handle and the space the bolt slides in
    hole = np.hypot(np.maximum(np.abs(b.x - 451.6) - 28.8, 0), b.y - 0.8) - 7.8
    f = cut(f, np.maximum(hole, 2 - b.z), 0.5)
    track = both(np.maximum(268 - b.x, b.x - 388), np.maximum(b.y - 8.4, -5.0 - b.y), 1.6)
    f = cut(f, np.maximum(track, 3 - b.z), 0.4)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 380.6) - 7.6, np.abs(b.y + 11) - 9), 3 - b.z), 0.8)
    f = cut(f, np.maximum(np.hypot(b.y - AXIS, b.z) - 10.2, 262 - b.x), 0.3)
    # the button for the folding hinge, and a groove around it
    stop = np.hypot(np.maximum(np.abs(b.x - 392) - 12, 0), b.y + 1.6) - 3.6
    f = cut(f, np.maximum(np.abs(stop) - 0.5, b.z + 16), 0.2)
    latch = s.outline(rounded([(259.4, -31.6), (264.6, -25), (283, -25), (283, -37.8), (264.6, -37.8)], 2))
    f = cut(f, np.maximum(np.abs(flat(b, latch)) - 0.5, 15.4 - b.z), 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - 510.4, b.y + 5.6) - 1.4, 15 - az), 0.2)
    m["receiver"].append(skin(b, f, 90000))
    # the bright bolt inside
    xs = [(268, 7.8), (276, 9.4), (306, 9.4), (307, 8.7), (309, 8.7), (310, 9.6), (533, 9.6)]
    m["steel"].append(tube(np.array([(x, AXIS, 0) for x, _ in xs]), np.array([r for _, r in xs]), 56))
    # its handle: a round neck that leans out and down into a tall teardrop knob
    b = Block((342, -76, 6), (392, 8, 66), 0.5)
    neck = [(381.6, -2, 12), (382, -8, 19), (381, -18, 26), (376.6, -30, 32), (373, -39, 36)]
    f = None
    for i, (p, q) in enumerate(zip(neck[:-1], neck[1:])):
        one = rod(b.x, b.y, b.z, p, q, 5.6 - 0.5 * i, 5.1 - 0.5 * i, flat=False)
        f = one if f is None else join(f, one, 1.5)
    f = join(f, both(np.hypot(b.x - 380.6, b.z - 14) - 8.4, np.abs(b.y + 3) - 6.4, 1.4), 2.0)
    m["knobs"].append(skin(b, f, 9000))
    a, c = np.array([373.4, -38.0, 35.4]), np.array([361.0, -67.0, 49.0])
    d = (c - a) / np.linalg.norm(c - a)
    t = (b.x - a[0]) * d[0] + (b.y - a[1]) * d[1] + (b.z - a[2]) * d[2]
    r = np.sqrt(np.maximum((b.x - a[0]) ** 2 + (b.y - a[1]) ** 2 + (b.z - a[2]) ** 2 - t ** 2, 0))
    size = smooth((-2, 4.6), (0, 5.4), (8, 8.8), (17, 12.4), (25, 13.8), (31, 12.8), (35, 10.6))
    f = both(r - size(t), np.maximum(-1 - t, t - 34.6), 1.6)
    m["knobs"].append(skin(b, cut(f, np.maximum(r - 4.6, 31 - t), 0.6), 12000))

    # ---- the lower half: narrow around the trigger, wide around the magazine ----
    b = Block((270, -94, -20), (537, -14, 20), 0.52)
    d = flat(b, LOWER)
    # a slanted brace marks where it gets wide
    brace = b.x - 392 + 0.292 * (b.y + 17)
    half = 10.6 + 6.4 * ramp(-1.4, 1.4, brace) - 2.4 * ramp(-60, -66, b.y) * ramp(2, -6, brace)
    half = half + 1.8 * ramp(3.4, 1.6, np.abs(brace - 1.6)) * (b.y < -22)
    # its edges are broken by wide chamfers
    f = both(d, (np.abs(b.z) - half) * 0.92, 0.5)
    f = both(f, (np.abs(b.z) - half) * 0.7071 + (d + 2.6) * 0.7071, 0.4)
    upper = both(both(np.maximum(b.y + 16.6, -31 - b.y), np.abs(b.z) - 16.8, 0.6), np.maximum(330.2 - b.x, b.x - 372), 0.5)
    f = join(f, upper, 0.6)
    f = cut(f, flat(b, GUARD), 1.0)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 380.6) - 7.6, -23.4 - b.y), 3 - b.z), 0.8)
    # an angled rib runs from behind the safety to the brace
    rib = b.y + 34 + 0.62 * (b.x - 332)
    f = join(f, both(both(np.abs(rib) - 3.0, np.maximum(332 - b.x, brace), 0.6), np.abs(b.z) - 12.2, 0.6), 0.8)
    m["coated"].append(skin(b, f, 50000))
    # safety, trigger and the lever for the magazine
    for w in (1, -1):
        c = Block((297, -53, 9), (331, -35, 17), 0.35)
        lever = join(both(np.hypot(c.x - 321.4, c.y + 44.4) - 6.2, c.z - 14.6, 0.8), both(rod(c.x, c.y, c.z * 0, (321, -44.6, 0), (302, -45.6, 0), 3.6, 2.4, flat=False), c.z - 14.0, 0.8), 1.0)
        piece = skin(c, both(lever, 9.6 - c.z, 0.1), 3000)
        m["knobs"].append(piece if w > 0 else mirror(piece, 2))
    m["studs"].append(screw((512, -36.0, -17.0), 4.0, -1, 0.8, 0.8))
    m["studs"] += [screw((317.4, -56.6, w * 10.5), 1.8, w, 0.6, 0.5) for w in (1, -1)]
    blade = s.outline(np.vstack([curve([(368, -60), (361, -64), (357.6, -70), (357.4, -76), (359.6, -82.4)], 20, closed=False), curve([(361.4, -82), (360.2, -76), (361.4, -70), (366, -66), (374, -60)], 20, closed=False)]))
    b = Block((354, -85, -5), (376, -58, 5), 0.3)
    m["polished"] = [skin(b, both(flat(b, blade), np.abs(b.z) - 3.2, 1.0), 4000)]
    b = Block((406, -101, -6), (416, -78, 6), 0.3)
    m["receiver"].append(skin(b, both(both(np.abs(b.x - 410.4 - 0.14 * (b.y + 82)) - 0.9, np.abs(b.y + 90) - 9.4, 0.4), np.abs(b.z) - 4.4, 0.4), 1500))

    # ---- magazine: ribbed panels pressed into the sides ----
    b = Block((416, -124, -15), (508, -62, 15), 0.45)
    d = flat(b, MAG)
    floor = b.y + 110.6 - 0.131 * (b.x - 420)
    f = both(d, (np.abs(b.z) - 11.6 - 1.1 * ramp(0.6, -0.4, floor)) * 0.95, 1.2)
    f = cut(f, np.maximum(np.abs(floor) - 0.5, 11.2 - np.abs(b.z)), 0.2)
    level = b.y + 98.6 - 0.16 * (b.x - 462)
    for x0, w, h in ((430, 11, 5.4), (466, 17, 6.4), (497, 7, 8)):
        panel = both(np.abs(b.x - x0 - 0.12 * level) - w, np.abs(level) - h, 2)
        f = f + 0.55 * ramp(0.4, -0.4, panel) * (np.abs(b.z) > 9)
    m["magazine"].append(skin(b, f, 16000))

    # ---- grip: ribs on the front and back, rough on the sides ----
    b = Block((260, -173, -19), (335, -43, 19), 0.42)
    d = flat(b, GRIP)
    deep = 9.0
    t = np.clip(-d / deep, 0, 1)
    half = np.interp(b.y, [-170, -140, -100, -70, -46], [16.6, 15.6, 15.6, 14.4, 12.6])
    f = both(d, (np.abs(b.z) - half + half * 0.40 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 1.0)
    low_ = ramp(-93, -97, b.y) * ramp(-158, -154, b.y)
    f = f + 0.55 * low_ * (np.abs((b.y / 2.7) % 1 - 0.5) < 0.24) * (d > -5.5)
    dots = np.maximum(np.abs(((b.x + 0.22 * b.y) / 2.1) % 1 - 0.5), np.abs(((b.y - 0.22 * b.x) / 2.1) % 1 - 0.5))
    f = f - 0.42 * low_ * np.clip((0.36 - dots) / 0.12, 0, 1) * ramp(-7, -8, d) * (np.abs(b.z) > 8)
    f = cut(f, both(np.abs(b.x - 288) - 9, np.abs(b.y + 166 + 0.17 * (b.x - 288)) - 0.5, 0.2) + np.where(np.abs(b.z) > 12, 0, 9), 0.2)
    m["grip"].append(skin(b, f, 46000))

    # ---- the folding stock ----
    b = Block((76, -57, -17), (244, 9, 17), 0.5)
    az = np.abs(b.z)
    half = 13.6 - 4.6 * ramp(-13, 7, b.y) - 1.2 * ramp(-48.0, -49.4, b.y)
    f = both(flat(b, SPINE), (az - half) * 0.9, 0.9)
    for w in WINDOWS:
        f = cut(f, flat(b, w), 1.2)
    # a slanted step where the side gets thinner, and the pocket for the two little wheels
    step = b.x - 130 - 0.42 * (b.y + 45)
    f = cut(f, np.maximum(np.maximum(np.abs(step - 3) - 3.4, 11.8 + 0.4 * np.abs(step - 3) - az), np.abs(b.y + 31) - 15.6), 0.4)
    f = cut(f, both(np.maximum(77 - b.x, b.x - 128.6), np.maximum(-24.8 - b.y, 6 - az), 0.5), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - 126, b.y + 40) - 1.4, 11 - az), 0.2)
    m["coated"].append(skin(b, f, 36000))
    b = Block((78, -28, -14), (131, -7, 14), 0.42)
    az = np.abs(b.z)
    f = both(both(np.abs(b.x - 103.6) - 24.4, np.abs(b.y + 17) - 8.0, 0.5), az - 9.8, 0.5)
    for x0, y0, r in ((102.6, -21.4, 5.6), (113, -21.4, 4.2), (118.6, -12.4, 5.2)):
        a = np.arctan2(b.z, b.x - x0)
        wheel = both(np.hypot(b.x - x0, az - 7.4) - r + 0.4 * (np.abs((a / np.pi * 9) % 1 - 0.5) < 0.25), np.abs(b.y - y0) - 3.2, 0.5)
        f = np.minimum(f, wheel)
    m["receiver"].append(skin(b, f, 9000))
    # cheek rest with a row of marks along its lower edge
    b = Block((63, -12, -22), (222, 12, 22), 0.5)
    az = np.abs(b.z)
    f = both(flat(b, CHEEK), (az - 19.4 + 5.6 * ramp(-3, 9.6, b.y)) * 0.9, 2.6)
    f = cut(f, both(az - 15.4, b.y - 4.6, 1.5), 0.4)
    f = cut(f, np.maximum(np.abs(b.y + 3.6) - 0.5, 18.4 - az), 0.2)
    marks = np.maximum(np.abs((b.x - 118) % 6.7 - 3.35) - 0.45, np.maximum(np.abs(b.y + 7.0) - np.where(np.abs((b.x - 118) // 6.7 % 4) < 1, 1.9, 1.2), np.maximum(116 - b.x, b.x - 196)))
    f = cut(f, np.maximum(marks, 18.6 - az), 0.1)
    m["pad"].append(skin(b, f, 24000))
    # the black slide that sets the length, with the hooked frame under it
    b = Block((30, -126, -13), (164, -24, 13), 0.5)
    az = np.abs(b.z)
    bar = both(both(np.maximum(32 - b.x, b.x - 150), np.abs(b.y + 40) - 13.2, 0.6), az - 8.6 + 1.4 * (np.abs(b.y + 43.6) < 6.4), 0.7)
    bar = cut(bar, np.hypot(np.maximum(np.abs(b.x - 92) - 30, 0), b.y + 44.6) - 2.9, 0.5)
    hook = both(flat(b, HOOK), az - np.interp(b.y, [-61, -56], [7.4, 9.4]), 1.2)
    for g in GAPS:
        hook = cut(hook, flat(b, g), 1.2)
    hook = cut(hook, np.hypot(b.x - 51.4, b.y + 64) - 4.7, 0.6)
    m["riser"].append(skin(b, join(bar, hook, 0.6), 30000))
    # the knob that locks it, with a wing on each side
    b = Block((79, -57, 11), (130, -37, 24), 0.4)
    a = np.arctan2(b.y + 46.8, b.x - 104.4)
    f = both(np.hypot(b.x - 104.4, b.y + 46.8) - 8.2 + 0.5 * (np.abs((a / np.pi * 10) % 1 - 0.5) < 0.22), np.abs(b.z - 17.6) - 4.4, 0.8)
    f = join(f, both(both(np.abs(b.x - 104) - 23, np.abs(b.y + 47.2) - 1.7, 0.6), np.abs(b.z - 15.6) - 2.6, 0.6), 0.8)
    m["knobs"].append(skin(b, f, 7000))
    # tail of the spine, and the round joint it folds on
    b = Block((208, -57, -13), (260, -35, 13), 0.5)
    m["riser"].append(skin(b, both(flat(b, TAIL), np.abs(b.z) - 9.6, 1.0), 4000))
    m["coated"].append(tube(np.array([(x, -9.2, 0) for x in (238, 240.6, 241, 246.6)]), np.array([15.0, 15.0, 13.8, 13.8]), 56))
    b = Block((243, -46, -19), (258, 11, 19), 0.45)
    f = both(both(np.hypot(b.y + 8.6, b.z) - 17.0, np.abs(b.x - 250.6) - 4.6, 0.8), np.hypot(b.y + 8.6, b.z) - 17.0, 0)
    f = np.minimum(f, both(both(np.abs(b.y + 32) - 11, np.abs(b.z) - 11, 1), np.abs(b.x - 248.6) - 8.0, 0.6))
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 250) - 3, np.abs(b.y + 36) - 0.8), 9 - np.abs(b.z)), 0.2)
    m["riser"].append(skin(b, f, 7000))
    # the hinge itself is on the left: a block with four fingers and a pin through them
    b = Block((240, -36, -31), (290, 12, -12), 0.45)
    f = both(both(np.maximum(b.x - 283, 246 - b.x), np.maximum(b.y - 8.4, -31 - b.y), 1.5), np.maximum(-26 - b.z, b.z + 14), 2.5)
    f = cut(f, both(np.abs((b.y + 27.4) % 10.2 - 5.1) - 2.4, np.maximum(b.x - 270, b.z + 18.6), 0.5) + 99 * (np.abs(b.y + 11.5) > 16.5), 0.4)
    f = np.minimum(f, np.maximum(np.hypot(b.x - 252, b.z + 21) - 3.2, np.abs(b.y + 11.4) - 19))
    m["riser"].append(skin(b, f, 9000))

    # ---- butt pad: hollow curve at the back with ribs across it ----
    b = Block((-3, -138, -22), (42, 3, 22), 0.5)
    back = np.interp(b.y, [-134, -126, -100, -70, -40, -14, -6, 0], [6, 2.6, 2.4, 3.4, 1.6, -0.2, 0.6, 5])
    front = np.interp(b.y, [-134, -118, -116, -60, -28, -10, 0], [28.6, 30, 35, 34, 33.4, 37, 32.6])
    f = both(both(np.maximum(back - b.x, b.x - front), np.maximum(b.y + 0.8, -134 - b.y), 5), np.abs(b.z) - 18.4, 4.5)
    f = f + 0.9 * (np.abs((b.y / 4.6) % 1 - 0.5) < 0.22) * (b.x < back + 3) * (b.y < -30) * (b.y > -124) * (np.abs(b.z) < 15)
    # the harder shell starts behind the soft part
    seam = b.x - 8.4
    f = cut(f, np.maximum(np.abs(seam) - 0.5, 17.4 - np.abs(b.z)), 0.2)
    m["rubber"].append(skin(b, f, 20000))
    write(f"{out}/rpr.glb", {k: glue(*v) if isinstance(v, list) else v for k, v in m.items()})


if __name__ == "__main__":
    rpr(sys.argv[1])
