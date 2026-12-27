# a daniel defense ddm4 v7, 16 inch, with the slim 15 inch rail
import sys

import numpy as np

import ar
from plain import glue, skin, tube, write
from solid import Block, both, cut, join, ramp, rounded
from stock import screw

# the stock was measured in pixels off a close up, this turns that into millimetres
close = lambda pts: [(12 + (x - 62) / 7.53, (358 - y) / 7.53) for x, y in pts]
trace = lambda pts, r=1.0: ar.s.outline(rounded(pts, r))
off = lambda x, y: close([(x, y)])[0]

PANEL = trace(close([(215, 330), (235, 285), (290, 268), (1150, 261), (1180, 285), (1168, 335), (1040, 432), (920, 502), (845, 522), (835, 575), (582, 575), (562, 526), (480, 495), (350, 474), (270, 464), (236, 420)]), [6, 5, 6, 3, 4, 5, 8, 8, 1, 1, 1, 1, 8, 10, 6, 5])
FRAME = trace(close([(140, 480), (165, 700), (180, 960), (128, 966), (130, 1010), (150, 1060), (215, 1140), (290, 1185), (640, 1250), (656, 1235), (662, 1160), (700, 1070), (760, 970), (830, 870), (900, 790), (960, 700), (960, 480)]), [1, 20, 0.5, 0.5, 4, 8, 14, 10, 2, 2, 10, 20, 20, 20, 8, 3, 1])
HOLE = trace(close([(320, 750), (400, 744), (450, 710), (545, 562), (858, 562), (862, 690), (760, 830), (660, 960), (600, 1070), (552, 1142), (375, 1100), (328, 1040)]), [4, 5, 5, 2, 1, 2, 20, 30, 30, 1, 7, 7])
SIDESLOT = trace(close([(240, 700), (262, 700), (280, 930), (252, 925)]), 1.3)
LEVER = trace(close([(842, 745), (860, 695), (915, 660), (965, 598), (1090, 530), (1130, 519), (1262, 517), (1284, 545), (1235, 632), (1180, 640), (1100, 668), (1070, 700), (965, 792), (920, 806), (868, 795)]), [4, 3, 4, 4, 4, 3, 2, 2, 2, 3, 3, 3, 3, 4, 4])
PAD = trace(close([(60, 330), (68, 262), (155, 252), (131, 330), (146, 500), (166, 700), (182, 962), (128, 966), (116, 800), (96, 650), (74, 480)]), [10, 4, 0.5, 10, 20, 20, 0.5, 0.5, 20, 20, 20])

low = lambda pts: [(x, y + 1.8) for x, y in pts]
GRIP = trace(low([(249.6, -46), (256, -48), (281, -48), (286.6, -53), (286.6, -84), (290, -86), (282, -88), (277, -92.6), (275.6, -99), (276.4, -105), (278.4, -108.6), (274, -112), (272.6, -117), (268, -130), (265, -144), (266, -154), (262, -157.6), (236, -152.8), (216, -148), (215, -145), (221, -127), (229, -104), (241, -79), (249, -64), (250.4, -54)]), [1, 1, 1, 3, 1, 1, 8, 6, 6, 3, 1, 2, 6, 30, 20, 2, 2, 20, 2, 2, 30, 30, 20, 10, 8])
RUBBER = trace(low([(236, -76.6), (249, -79), (257, -84), (259.4, -92), (256.8, -101), (258, -111), (263.6, -117.4), (290, -115), (290, -170), (200, -170), (200, -90)]), [1, 6, 6, 6, 10, 5, 5, 1, 1, 1, 1])


# the tire tread they mold into the rubber: rows of slanted bricks, every other row leans the other way
def tread(u, v, tall=5.2):
    k = np.floor(v / tall)
    t = v / tall - k - 0.5
    lean = np.where(k % 2 > 0, 1, -1)
    w = u + lean * t * 4.2 + np.floor(k / 2) * 5.3
    cell = np.mod(w, 27.0)
    line = np.min([np.abs(cell - e) for e in (0, 8.4, 13.6, 27.0)], axis=0)
    # one brick in each row is three thin arrows
    line = np.minimum(line, np.abs(np.mod(cell - 13.6, 2.6) - 0) + 9 * ((cell < 15.4) | (cell > 20.6)))
    line = np.minimum(line, np.abs(cell - 21.4))
    seam = (0.5 - np.abs(t)) * tall + 9 * (np.mod(w + 3 * k, 13.5) < 3.4)
    return np.minimum(line, seam)


# splits a part along a drawn line, so the rubber and the hard plastic can be two colors
def split(p, line):
    k = ar.s.read(line, p["pos"][:, 0], p["pos"][:, 1])[p["tri"]].mean(axis=1) < 0
    half = []
    for tri in (p["tri"][k], p["tri"][~k]):
        used, at = np.unique(tri, return_inverse=True)
        half.append({**{n: p[n][used] for n in ("pos", "nor", "ao")}, "tri": at.reshape(-1, 3)})
    return half


# the slim handguard: narrow neck under the rail, slanted faces and three rows of slots
def guard(m):
    b = Block((422, -23, -21), (815, 33, 21), 0.6)
    az = np.abs(b.z)
    side = az - 18.6
    upper = (az - 18.6) * 0.80 + (b.y - 8.4) * 0.60
    under = (az - 18.6) * 0.80 + (-9.2 - b.y) * 0.60
    f = both(both(side, upper, 0.3), both(under, -20.2 - b.y, 0.4), 0.3)
    f = both(f, b.y - 21, 0.3)
    f = join(f, both(az - 8.4, np.maximum(b.y - 25.4, 12 - b.y), 0.4), 0.8)
    # the back is squarer where it clamps on, and tapers down into the slim part
    back = both(both(az - 18.9, upper - 4.2, 0.4), both(under - 4.2, np.maximum(-20.4 - b.y, b.y - 20.4), 0.4), 0.4)
    back = both(back, (b.x - 456) * 0.62 - 0.5 * (np.abs(b.y - 0.4) - 9), 0.6)
    f = join(f, back, 1.2)
    f = cut(f, np.maximum(np.min([np.abs(b.x - x0) - 0.35 for x0 in (432.6, 443)], axis=0), 18.0 - np.maximum(az, np.maximum(upper + 13.6, under + 13.6))), 0.1)
    # the nose slants back from bottom to top
    nose = np.interp(b.y, [-20.4, -12.4, -9, 8, 20, 25.4, 31], [808.6, 812.4, 810, 805.4, 799.6, 799.6, 799.6])
    f = both(f, np.maximum(424.4 - b.x, (b.x - nose) * 0.9), 1.0)
    f = join(f, both(ar.rail(b, 424.4, 800.2, ((400, 436.4), (789.6, 815))), 22 - b.y), 0.4)
    # hollow inside
    inner = both(np.hypot(b.y + 0.4, b.z) - 16.4, np.maximum(b.y - 17.4, -17.6 - b.y), 1)
    f = cut(f, inner, 0.6)
    pill = lambda x0, v, w=12.7, r=3.5: np.hypot(np.maximum(np.abs(b.x - x0) - w, 0), v) - r
    high = np.maximum(-upper - 5, 6 - az) + 99 * (b.y < 6)
    deep = np.maximum(-under - 5, 6 - az) + 99 * (b.y > -7)
    for i in range(8):
        f = cut(f, np.maximum(pill(483.2 + 40 * i, b.y + 0.8), 11 - az), 0.5)
        # these two rows are measured along the slanted faces
        f = cut(f, np.maximum(pill(503.2 + 40 * i, (b.y - 13.6) * 0.80 - (az - 14.7) * 0.60), high), 0.5)
        f = cut(f, np.maximum(pill(503.2 + 40 * i, (b.y + 14.6) * 0.80 + (az - 14.5) * 0.60), deep), 0.5)
    f = cut(f, np.maximum(np.hypot(b.x - 478, (b.y - 13.0) * 0.80 - (az - 15.1) * 0.60) - 4.7, high), 0.4)
    # round sockets for a sling, front and back
    for x0, r in ((457.6, 4.9), (788, 4.7)):
        f = cut(f, np.maximum(np.hypot(b.x - x0, b.y + 0.6) - r, 9 - az), 0.6)
    m["riser"].append(skin(b, f, 200000))
    for x0 in (429.6, 437.8):
        m["studs"] += [screw((x0, -16.2, w * 16.4), 2.2, w, 0.8, 0.8) for w in (1, -1)]


# the barrel, the gas block behind the slots, and the slotted muzzle
def barrel(m):
    xs = [(424, 14), (428, 14), (429, 10.4), (470, 10.4), (480, 9.4), (688, 9.2), (689, 9.0), (807, 8.8)]
    m["barrel"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 64))
    b = Block((676, -13, -13), (704, 16, 13), 0.5)
    m["barrel"].append(skin(b, join(both(np.hypot(b.y, b.z) - 11.4, np.abs(b.x - 690) - 12, 0.8), both(np.hypot(b.y - 11, b.z) - 3.6, np.abs(b.x - 690) - 12, 0.6), 2), 6000))
    m["barrel"].append(tube(np.array([(424, 11.0, 0), (680, 11.0, 0)]), 2.4, 16))
    b = Block((805, -12, -12), (860, 12, 12), 0.3)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    edge = np.interp(b.x, [806, 807.6, 809.4, 809.8, 810.6, 811, 813, 814, 822.6, 824, 826, 827.6, 856.4, 857.2, 857.6], [8.8, 9.8, 9.8, 9.2, 9.2, 10, 10, 10.6, 10.6, 8.6, 8.6, 10, 10, 9.7, 9.2])
    f = both(r - edge, np.maximum(806.6 - b.x, b.x - 857.6), 0.4)
    # flats for a wrench
    flats = np.max([b.y * np.cos(k) + b.z * np.sin(k) for k in (0, np.pi / 2, np.pi, -np.pi / 2)], axis=0) - 9.3
    f = both(f, np.where(np.abs(b.x - 818.4) < 4.2, flats, -9), 0.3)
    # six long slots around it, the bottom one runs out the front
    turn = (a / (np.pi / 3) + 0.5) % 1 - 0.5
    ends = np.maximum(831.4 - b.x, b.x - np.where((np.abs(a) > 2.8), 870, 851.6))
    wide = np.abs(turn) * np.pi / 3 * np.maximum(r, 4)
    slot = np.hypot(np.maximum(ends + 1.7, 0), wide) - 1.8
    f = cut(f, np.maximum(slot, 4 - r), 0.6)
    f = cut(f, np.maximum(r - 6.0, 829 - b.x), 0.6)
    m["barrel"].append(skin(b, f, 50000))
    m["bore"].append(tube(np.array([(827, 0, 0), (830, 0, 0)]), 5.9, 24))


# their grip: bare plastic up top with a thumb rest, molded rubber below, one bump under the first finger
def grip(m):
    b = Block((212, -158, -17), (292, -42, 17), 0.38)
    d = ar.flat(b, GRIP)
    half = np.interp(b.y, [-156, -130, -105, -85, -65, -48], [15.6, 15.0, 14.4, 13.8, 12.6, 11.6])
    t = np.clip(-d / 10.0, 0, 1)
    f = both(d, (np.abs(b.z) - half + half * 0.46 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 1.2)
    p = ar.flat(b, RUBBER)
    f = f + 0.5 * ramp(-0.2, 0.3, p) + 0.5 * (np.abs(p) < 0.4)
    # the tread runs along the slant of the grip
    along = (b.x - 240) * 0.36 + (b.y + 110) * 0.93
    over = (b.x - 240) * 0.93 - (b.y + 110) * 0.36
    f = f + 0.6 * ramp(0.62, 0.25, tread(along, over)) * ramp(-1.6, -2.2, p) * ramp(-2.2, -2.8, d) * (np.abs(b.z) > 5)
    # thumb rest
    rest = np.sqrt(((b.x - 266) / 13.0) ** 2 + ((b.y + 68) / 11.0) ** 2) - 1
    f = cut(f, both(rest * 8, 11.6 + 2.2 * np.clip(rest + 1, 0, 1) - np.abs(b.z), 0.5), 1.2)
    soft, hard = split(skin(b, f, 90000), RUBBER)
    m["grip"].append(soft)
    m["coated"].append(hard)


# their stock: a cheek piece with rubber tread, an open triangle frame, a lever at the front and a toothed pad
def stock(m):
    b = Block((14, -30, -25), (186, 19, 25), 0.45)
    az = np.abs(b.z)
    half = np.interp(b.y, [-27, -24, -18, -8, 0, 8, 13, 15.4, 16.6], [13, 16.4, 20.4, 22, 21.4, 18.6, 14.6, 10.6, 6])
    # it slims down to a round collar toward the front
    slim = np.interp(b.y, [-20, -14, -8, 0, 8, 14, 16.6], [9, 11.6, 16.4, 18.4, 16.6, 10.4, 6])
    half = half + (slim - half) * ramp(140, 166, b.x - 0.9 * (b.y + 6))
    # the front face leans back below the tube
    face = np.maximum(b.x - 182, (b.x - 182) * 0.83 - (b.y + 14.4) * 0.56 * 1.0)
    face = np.where(b.y > -14.4, b.x - 182, face)
    behind = np.interp(b.y, [-19, 0, 4, 14], [23.4, 21.2, 21.2, 24.4])
    f = both(both(az - half, np.maximum(b.y - 15.8, -26 - b.y), 1.2) * 0.9, np.maximum(behind - b.x, face), 0.8)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 15.0, 150 - b.x), 0.5)
    p = ar.flat(b, PANEL)
    f = f + 0.55 * (np.abs(p) < 0.45) * (az > 6)
    f = f + 0.6 * ramp(0.62, 0.25, tread(b.x, b.y + 1.2 * (b.y < -12))) * ramp(-1.2, -1.8, p) * (az > 6)
    soft, hard = split(skin(b, f, 110000), PANEL)
    m["grip"].append(soft)
    m["coated"].append(hard)
    # the open frame, stiff lips around a thin wall
    b = Block((18, -121, -12), (134, -14, 12), 0.45)
    az = np.abs(b.z)
    d = np.maximum(ar.flat(b, FRAME), -ar.flat(b, HOLE))
    f = both(d, az - 4.4 - 4.8 * ramp(-3.0, -2.2, d), 0.7)
    sx, sy = off(360, 655)
    q = np.hypot(b.x - sx, b.y - sy)
    f = join(f, both(q - 6.6, az - 9.2, 0.6), 0.8)
    f = cut(f, q - 4.7, 0.5)
    # the top corner is boxed in around the sling hole
    f = join(f, both(np.maximum(d, np.maximum(np.maximum(b.x - 60, 41 - b.x), np.abs(b.y + 32.0) - 1.4)), az - 8.6, 0.5), 0.6)
    f = join(f, both(np.maximum(d, np.maximum(np.abs(b.x - 41.4) - 1.4, np.abs(b.y + 41) - 10)), az - 8.6, 0.5), 0.6)
    f = cut(f, q - 4.7, 0.5)
    x0, y0 = off(355, 577)
    f = cut(f, np.hypot(np.maximum(np.abs(b.x - x0) - 15, 0), b.y - y0) - 2.1, 0.5)
    f = cut(f, ar.flat(b, SIDESLOT), 0.5)
    m["coated"].append(skin(b, f, 70000))
    b = Block((sx - 9, sy - 9, -11), (sx + 9, sy + 9, 11), 0.35)
    q = np.hypot(b.x - sx, b.y - sy)
    m["studs"].append(skin(b, both(both(q - 6.2, 4.4 - q, 0.4), np.abs(b.z) - 9.6, 0.4), 6000))
    # the lever under the front
    b = Block((112, -62, -13), (178, -18, 13), 0.4)
    d = ar.flat(b, LEVER)
    az = np.abs(b.z)
    x1, y1 = off(1033, 628)
    f = both(d, az - 9.6 - 1.6 * ramp(128, 142, b.x), 1.2)
    long = np.abs((b.x - x1) * 0.72 + (b.y - y1) * 0.69)
    f = cut(f, np.maximum(np.hypot(np.maximum(long - 2, 0), (b.x - x1) * 0.69 - (b.y - y1) * 0.72) - 3.2, 7 - az), 0.4)
    x2, y2 = off(893, 730)
    f = cut(f, np.maximum(np.hypot(np.maximum(np.abs(b.x - x2) - 1.6, 0), b.y - y2) - 2.1, 7 - az), 0.4)
    f = f + 0.6 * (np.abs((b.x / 2.4) % 1 - 0.5) < 0.24) * (d > -1.6) * (b.x > 148) * (b.y < -34)
    m["pad"].append(skin(b, f, 26000))
    m["studs"] += [screw((x1 - 0.6, y1 - 0.6, w * 8.4), 2.4, w, 0.8, 0.8) for w in (1, -1)]
    m["studs"] += [screw((x2 + 1.2, y2, w * 8.6), 1.3, w, 0.8, 0.8) for w in (1, -1)]
    # the rubber pad, with a tooth every 4.7
    b = Block((7, -84, -21), (30, 18, 21), 0.42)
    lim = np.interp(b.y, [-82, -70, -30, 0, 9, 15], [10.6, 12.6, 17.6, 19.6, 17.4, 10])
    teeth = 1.3 * ramp(0.62, 0.34, np.abs(((b.y + 72.2) / 4.68) % 1 - 0.5) * 2) * (b.y < 5) * (b.y > -76)
    f = both(ar.flat(b, PAD) - teeth * (b.x < 21 - 0.03 * b.y), np.abs(b.z) - lim, 1.6)
    m["rubber"].append(skin(b, f, 40000))


def ddm4(out):
    m = {k: [] for k in ("riser", "barrel", "action", "knobs", "studs", "trigger", "grip", "coated", "pad", "rubber", "bore")}
    ar.upper(m, panels=((369.6, 36.4),))
    ar.lower(m)
    ar.charging(m)
    ar.buffer(m)
    grip(m)
    stock(m)
    guard(m)
    barrel(m)
    write(f"{out}/ddm4.glb", {k: glue(*v) for k, v in m.items()})


if __name__ == "__main__":
    ddm4(sys.argv[1])
