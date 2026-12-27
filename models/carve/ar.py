# the outside shapes every ar style rifle shares: upper and lower receiver, grip, stock, rail and the buttons and levers.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import numpy as np

from plain import glue, mirror, skin, tube
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import screw

# the photo leans a hair, this puts what was measured on it level
level = lambda pts: [(x, y + 0.0026 * (850 - x)) for x, y in pts]
up = lambda x, y: y + 0.0026 * (850 - x)

s = Sheet((-6, -160), (486, 40), 0.2)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
draw = lambda pts, r=1.0: s.outline(rounded(level(pts), r))
pair = lambda p: glue(p, mirror(p, 2))

LOWER = draw([(221, 10), (240, 10), (243, -4), (247, -10), (252, -16), (258, -17), (412, -17), (421.4, -17), (422.6, -23), (420, -27.6), (414, -30), (410.8, -35), (410, -44), (410, -62), (412.6, -67), (411, -69.8), (343, -81.8), (336, -82), (336, -56), (298, -56), (298, -82.8), (290, -83), (285, -84), (284, -52), (281, -51), (254, -51), (247, -43), (240, -38.4), (234, -35.8), (227, -36.6), (222, -35), (219, -26), (217.6, -19), (221, -14)],
             [1, 1, 4, 6, 6, 3, 0.5, 1, 4, 4, 5, 8, 6, 4, 2, 1.5, 2, 1, 1, 1, 1, 3, 1, 2, 1, 2, 5, 8, 6, 3, 4, 10, 4, 4])
BOW = draw([(294, -60), (294, -80), (306, -88), (321, -88), (346, -79.6), (346, -60)], [1, 14, 16, 24, 1, 1])
TRIGGER = draw([(303.6, -46), (304, -52), (302.8, -57), (306, -63), (310, -71), (312, -77), (313.2, -77), (311.8, -70), (311.4, -62), (312.4, -55), (314.4, -49), (315, -46)], [1, 3, 2, 8, 8, 0.6, 0.6, 8, 10, 10, 4, 1])
MAGHOLE = draw([(347.6, -20), (406.6, -20), (406.6, -90), (347.6, -90)], 2)
GRIP = s.outline(np.vstack([rounded(level([(245, -42.6), (249, -42.4), (252, -45), (254.6, -49.4), (281, -49.4), (284.4, -53), (284.4, -83), (288.6, -84.6), (286, -86), (281, -88.6), (277, -93), (272, -108), (267, -125), (261.8, -143), (261.2, -149), (264, -154.6), (258, -154.6), (234, -150), (214, -144.6), (210.6, -142), (215, -132), (225, -103), (238, -69), (242, -66.5), (245, -60), (245.8, -52), (244.4, -46)]), [2, 2, 3, 1, 1, 2, 1, 0.6, 3, 5, 8, 20, 20, 10, 5, 1, 1, 4, 3, 2, 8, 20, 4, 5, 8, 8, 3])]))
ROUGH = draw([(239, -70), (245.6, -69.6), (264, -90.4), (260.4, -107), (254.6, -128), (249, -147.4), (232, -144.4), (208, -138), (222, -100)], [1, 2, 4, 6, 10, 2, 2, 1, 1])
BODY = draw([(12, 14.9), (191, 15), (189.6, 0), (181, -14), (173.6, -30), (176, -34), (15, -34), (15, -1), (10.4, 1)], [2, 2, 6, 10, 4, 1, 1, 1, 2])
WEB = draw([(13, -31), (180.6, -31), (169.6, -49.6), (110, -49.6), (84, -60), (24, -105.6), (13, -103)], [1, 1, 1, 2, 4, 2, 1])
LEVER = draw([(83, -61), (84, -55), (88, -51.5), (110, -39.4), (116, -37.6), (148, -37.6), (153.4, -40), (156.4, -46), (156, -52), (153, -53.4), (118, -53.4), (112, -55.6), (94, -69), (91, -70.8), (86, -70.8), (83.2, -69)], [4, 3, 4, 8, 5, 5, 4, 5, 1.5, 1.5, 6, 4, 3, 2, 2, 2])
BUTT = s.outline(rounded(level([(0, 15), (30, 15), (30, -109.4), (0, -109.4)]), [17, 1, 1, 14], 24))
DEFLECTOR = draw([(305.6, -1.4), (309.6, 19.4), (327, 19.4), (331, 10), (330.6, 1), (325, -2)], [3, 2, 4, 4, 2, 2])


# the opening around the trigger, a squarish oval
finger = lambda b: (((np.abs(b.x - 315.9) / 26.2) ** 2.35 + (np.abs(b.y + 65.8) / 17.3) ** 2.35) ** (1 / 2.35) - 1) * 19
# where the rubber pad ends and the hard frame starts
front = lambda y: np.interp(y, [-107, -102, -96, 2, 8, 17], [14.6, 11, 9.8, 9.8, 11.4, 15])


# a toothed rail on top, from one end to the other. solid says where it isn't notched
def rail(b, x0, x1, solid):
    az = np.abs(b.z)
    f = both(both(np.maximum(b.y - 30.7, 14 - b.y), az - np.interp(b.y, [20, 24.4, 25.4, 28.0, 30.7], [10.4, 8.0, 10.6, 10.6, 8.6]), 0.3), np.maximum(x0 - b.x, b.x - x1), 0.4)
    gap = 2.6 - np.abs((b.x - 293.5 + 5.005) % 10.01 - 5.005)
    for a, c in solid:
        gap = np.maximum(gap, np.minimum(b.x - a, c - b.x))
    return cut(f, np.maximum(gap, 27.7 - b.y), 0.25)


# the upper receiver with its door shut, the bump that throws cases clear and the button at the back
def upper(m, color="riser", panels=((350, 14.4), (391.6, 14.2))):
    b = Block((234, -18, -20), (426, 33, 30), 0.5)
    az = np.abs(b.z)
    f = np.hypot(b.y * 0.98, b.z) - 16.8
    neck = both(np.maximum(b.y - 24, 2 - b.y), az - np.interp(b.y, [2, 11, 19, 21], [16.4, 14.6, 10.6, 10.2]), 1)
    foot = both(np.maximum(b.y - 0, -15.2 - b.y), az - 12.4, 0.6)
    f = join(join(f, neck, 3), foot, 5)
    f = both(f, -15.2 - b.y, 0.5)
    # the back rounds off over the lower
    back = 246 - b.x - np.interp(b.y, [-16, -13, -9, -2, 2, 18], [-7, -1, 4, 7, 9.6, 9.6])
    f = both(f, np.maximum(back, b.x - 424), 0.8)
    f = join(f, rail(b, 265, 424, ((260, 286), (409.8, 430))), 0.6)
    # a slot for the charging handle
    f = cut(f, np.maximum(np.maximum(b.x - 266, 19.4 - b.y), -99), 0.4)
    # the door: a curved plate with a raised rim, two shallow panels and a latch
    r = np.hypot(b.y, b.z)
    door = both(np.abs(b.x - 370) - 39.6, np.maximum(b.y - 12.6, -5.8 - b.y), 2.5)
    door = np.maximum(door, -b.z)
    f = cut(f, np.abs(door) - 0.45 + 9 * (r < 16), 0.2)
    for x0, w in panels:
        panel = both(np.abs(b.x - x0) - w, np.abs(b.y - 3.6) - 6.4, 2.0)
        f = cut(f, np.maximum(np.maximum(panel, 15.7 - r), -b.z), 0.5)
    f = join(f, np.maximum(np.maximum(both(np.abs(b.x - 371) - 3, np.abs(b.y - 5) - 5.6, 1.6), r - 18.2), -b.z), 0.5)
    hinge = np.maximum(np.hypot(b.y + 7.4, b.z - 16.4) - 2.0, np.abs(b.x - 372) - 45)
    hinge = cut(hinge, np.minimum(np.abs(b.x - 352) - 0.4, np.abs(b.x - 390) - 0.4), 0.1)
    f = join(f, hinge, 0.6)
    # case deflector
    top = np.interp(b.x, [305, 312, 327, 332], [15, 25.4, 22.4, 17]) - 7.5 * ramp(8, 20, b.y) - 4 * ramp(3, -2, b.y)
    f = join(f, np.maximum(both(flat(b, DEFLECTOR), (b.z - top) * 0.8, 1.6), 8 - b.z), 1.2)
    # the tube the forward assist sits in, slanted in toward the front
    f = join(f, rod(b.x, b.y, b.z, (243, 2.6, 17.4), (292, 2.0, 9.6), 8.6, 8.0, flat=False) + 9 * (b.x < 242.5), 2.0)
    m[color].append(skin(b, f, 90000))
    # its round button
    b = Block((224, -10, 6), (246, 14, 32), 0.4)
    ax = np.array([-49, 0.6, 7.8]) / np.linalg.norm([-49, 0.6, 7.8])
    t = (b.x - 243) * ax[0] + (b.y - 2.6) * ax[1] + (b.z - 17.4) * ax[2]
    q = np.sqrt(np.maximum((b.x - 243) ** 2 + (b.y - 2.6) ** 2 + (b.z - 17.4) ** 2 - t ** 2, 0))
    m["knobs"].append(skin(b, np.minimum(both(q - 5.6, np.abs(t - 5) - 7, 0.4), both(q - 7.8, np.abs(t - 12) - 3.4, 0.8)), 6000))


# the lower receiver, open at the bottom where a magazine would go
def lower(m, color="riser"):
    b = Block((214, -84, -20), (425, 21, 20), 0.5)
    az = np.abs(b.z)
    d = flat(b, LOWER)
    half = 11.4 + 3.4 * ramp(343, 349, b.x) + 1.4 * ramp(-24, -19, b.y) * (b.x < 330)
    # the bottom edge of the magazine well flares out
    lip = b.y - up(b.x, -69.8 - 0.1765 * (411 - b.x))
    half = half + 1.5 * ramp(6.5, 4, lip) * ramp(344, 347, b.x)
    half = half - 2.2 * ramp(-46, -52, b.y) * (b.x < 330)
    f = both(d, az - half, 1.2)
    f = cut(f, finger(b), 0.8)
    # the ring the stock's tube screws into
    ring = both(np.hypot(b.y, b.z) - 17.4, np.maximum(221.4 - b.x, b.x - 234), 0.8)
    f = join(f, ring, 5)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 15.4, 246 - b.x) + 9 * (b.y < -16), 0.3)
    f = cut(f, np.maximum(flat(b, MAGHOLE), az - 11.6), 0.6)
    # a fence around the magazine button, on the right
    fence = both(np.abs(b.x - 338.6) - 9.4, np.abs(b.y - up(338, -37.6)) - 11, 2.5)
    wall = np.maximum(np.maximum(both(fence, b.z - 15.4, 0.6), 6 - b.z), -99)
    f = join(f, wall, 1.0)
    pocket = both(np.abs(b.x - 338.2) - 7.4, np.abs(b.y - up(338, -37.4)) - 8.8, 2.2)
    f = cut(f, np.maximum(pocket, 12.2 - b.z), 0.5)
    # grooves for the magazine catch on the left
    catch = both(np.abs(b.x - 352) - 16, np.abs(b.y - up(352, -36.4)) - 3.4, 2)
    f = cut(f, np.maximum(catch, b.z + 13.4), 0.4)
    m[color].append(skin(b, f, 90000))
    # trigger and the bow under it
    b = Block((294, -90, -7), (347, -40, 7), 0.35)
    m[color].append(skin(b, cut(both(flat(b, BOW), np.maximum(np.abs(b.z) - 5.8, b.y + 75), 0.8), finger(b), 0.8), 9000))
    m["trigger"].append(skin(b, both(flat(b, TRIGGER), np.abs(b.z) - 3.6, 1.0), 6000))
    # pins and their heads. the two big ones have a rough face
    for x0, y0 in ((304, -40.7), (325, -32.6)):
        m["studs"] += [screw((x0, up(x0, y0), w * 11.3), 2.3, w, 0.6, 0.6) for w in (1, -1)]
    for x0, y0 in ((254.2, -23.4), (417, -23)):
        b = Block((x0 - 7, y0 - 6, 8), (x0 + 7, y0 + 9, 16), 0.3)
        q = np.hypot(b.x - x0, b.y - up(x0, y0))
        f = both(q - 4.9, np.abs(b.z - 11) - 2.9 - 0.35 * (np.abs(((b.x + b.y) / 1.5) % 1 - 0.5) < 0.25) - 0.35 * (np.abs(((b.x - b.y) / 1.5) % 1 - 0.5) < 0.25), 0.5)
        m["knobs"].append(pair(skin(b, f, 4000)))
    # safety lever on both sides
    b = Block((256, -45, 9), (286, -24, 19), 0.3)
    y0 = up(274, -35.4)
    f = both(np.hypot(b.x - 274.6, b.y - y0) - 5.6, np.abs(b.z - 13) - 2.6, 0.5)
    f = join(f, both(rod(b.x, b.y, 0 * b.z, (274, y0, 0), (260.6, y0 - 0.4, 0), 3.4, 2.3, flat=False), np.abs(b.z - 14.4) - 1.8, 0.7), 0.8)
    f = join(f, both(rod(b.x, b.y, 0 * b.z, (276, y0, 0), (282, y0 - 1.6, 0), 3.4, 0.9, flat=False), np.abs(b.z - 13) - 1.6, 0.5), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x % 2) - 1) - 0.35, np.maximum(b.x - 269, 15.8 - b.z)), -99), 0.1)
    m["knobs"].append(pair(skin(b, f, 5000)))
    # magazine button
    b = Block((330, -50, 11), (347, -24, 19), 0.3)
    q = np.hypot(b.x - 338.2, np.maximum(np.abs(b.y - up(338, -37.4)) - 2.8, 0)) - 4
    dots = 0.3 * (np.abs(((b.x + b.y) / 1.6) % 1 - 0.5) < 0.25) + 0.3 * (np.abs(((b.x - b.y) / 1.6) % 1 - 0.5) < 0.25)
    m["knobs"].append(skin(b, both(q, b.z - 16.0 - dots, 0.7), 4000))
    # on the left: the catch it works, and the paddle that lets the bolt go
    b = Block((333, -46, -18), (372, -26, -10), 0.3)
    y0 = up(352, -36.4)
    f = join(both(np.hypot(b.x - 362.4, b.y - y0) - 5.4, np.abs(b.z + 13.6) - 2.4, 0.6), both(both(np.abs(b.x - 349) - 12, np.abs(b.y - y0) - 2.3, 1), np.abs(b.z + 12.6) - 2.0, 0.6), 0.6)
    m["knobs"].append(skin(b, f, 4000))
    b = Block((318, -34, -23), (346, -4, -9), 0.35)
    f = both(both(np.abs(b.x - 331.6 + 0.3 * (b.y + 12)) - 9.4, np.abs(b.y + 11.6) - 4, 1.4), np.abs(b.z + 18.6) - 1.6, 0.7)
    f = join(f, both(both(np.abs(b.x - 335) - 7.6, np.abs(b.y + 26.0) - 3, 1.2), np.abs(b.z + 15.6) - 1.5, 0.6), 0.4)
    f = join(f, both(both(np.abs(b.x - 333) - 3, np.abs(b.y + 18.6) - 9, 0.8), np.abs(b.z + 14.6 + 0.16 * (b.y + 26)) - 1.8, 0.6), 1.2)
    f = f + 0.3 * (np.abs(((b.x + b.y) / 1.7) % 1 - 0.5) < 0.25) * (b.z < -17)
    m["knobs"].append(skin(b, f, 6000))


# the handle you pull back, with a latch on each side
def charging(m):
    b = Block((228, 17, 0), (268, 33, 34), 0.35)
    plan = Sheet((226, -4), (270, 36), 0.15)
    o = plan.outline(rounded([(231.4, -3), (231.4, 27), (234, 30.6), (240.6, 30.6), (249.6, 23), (252.6, 12.6), (267, 9.4), (267, -3)], [1, 3, 2, 2, 3, 5, 1, 1]))
    hole = plan.outline(rounded([(238, 14), (238, 25), (244.6, 20.4), (246.4, 14)], 1.6))
    xz = lambda k: plan.read(k, *np.broadcast_arrays(b.x[:, 0, :], b.z[:, 0, :]))[:, None, :]
    d = xz(o)
    tall = 3.2 + 2.6 * ramp(9, 12, b.z) * ramp(253, 249, b.x)
    f = both(d, np.abs(b.y - 25.2) - tall, 0.8)
    f = cut(f, xz(hole), 0.8)
    # ribs where your fingers go
    f = f + 0.5 * (np.abs(((b.z - 0.9 * b.x) / 2.2) % 1 - 0.5) < 0.22) * (d > -1.6) * (b.z > 21)
    half = skin(b, f, 14000)
    m["knobs"].append(pair(half))


# a grip with a rough panel on each side and fine ribs down the front and back
def grip(m):
    b = Block((206, -157, -17), (292, -38, 17), 0.45)
    d = flat(b, GRIP)
    half = np.interp(b.y, [-154, -130, -100, -75, -55, -42], [14.6, 13.8, 13.4, 13.2, 12.6, 11.4])
    t = np.clip(-d / 9.0, 0, 1)
    f = both(d, (np.abs(b.z) - half + half * 0.42 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 1.0)
    p = flat(b, ROUGH)
    noise = np.sin(b.x * 3.1 + 1.7 * np.sin(b.y * 2.3)) * np.sin(b.y * 2.9 + 1.3 * np.sin(b.x * 2.7))
    f = f + (0.45 - 0.5 * np.clip(noise + 0.1, 0, 0.6)) * ramp(0.3, -0.5, p) * (np.abs(b.z) > 6)
    f = f + 0.5 * (np.abs((b.y / 2.05) % 1 - 0.5) < 0.24) * (d > -4) * ramp(-92, -96, b.y) * ramp(-151, -148, b.y) * (p > 0.6)
    # the shallow thumb rest
    f = cut(f, (np.hypot((b.x - 262) / 12.4, (b.y - up(262, -66.6)) / 4.8) - 1) * 4 + 2.2 * np.clip(np.abs(b.z) - 13.6, -9, 9) * -1, 0.8)
    m["grip"].append(skin(b, f, 60000))


# a wide cheek stock with a storage tube on each side, a lever underneath and a rubber pad
def sopmod(m):
    b = Block((8, -37, -25), (194, 19, 25), 0.6)
    az = np.abs(b.z)
    half = np.interp(b.y, [-34, -31, -26, -20, -10, 0, 8, 13, 15.6, 17.4], [16.4, 20, 22, 22, 21, 19, 16.6, 13.4, 10, 5])
    f = both(flat(b, BODY), (az - half) * 0.86, 1.0)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 15.2, 150 - b.x), 0.5)
    # the ends of the storage tubes, and the panel behind them
    tubes = np.hypot(b.y + 20.4, az - 13.2)
    f = cut(f, np.maximum(tubes - 8.4, 172 - b.x), 0.4)
    back = np.hypot(b.x - 16, (b.y + 16) * 0.82) - 14
    f = cut(f, np.maximum(back, 18.6 - az), 0.6)
    m["pad"].append(skin(b, f, 56000))
    b = Block((168, -30, 3), (194, -10, 23), 0.4)
    q = np.hypot(b.y + 20.4, b.z - 13.2)
    cap = both(q - 8.0, np.maximum(169 - b.x, b.x - 189), 1.2)
    cap = cut(cap, np.maximum(np.abs(b.x - 184.6) - 0.6, 7.3 - q), 0.2)
    m["rubber"].append(pair(skin(b, cap, 6000)))
    # the thin web under it, with its slots, the sling socket and stiff edges
    b = Block((10, -108, -11), (184, -26, 11), 0.5)
    az = np.abs(b.z)
    d = flat(b, WEB)
    pill = lambda x0, y0, w, h, r: np.hypot(np.maximum(np.abs(b.x - x0) - w, 0), np.maximum(np.abs(b.y - up(x0, y0)) - h, 0)) - r
    socket = np.hypot(b.x - 48.6, b.y - up(48, -62.4))
    f = both(d, az - 3.6, 0.6)
    f = join(f, both(np.maximum(d, -3.0 - d), az - 8.6, 0.8), 1.4)
    f = join(f, both(np.maximum(np.maximum(d, 155 - b.x), -99), az - 8.6, 0.8), 1.0)
    line = np.abs((b.x - 24) * 0.68 + (b.y - up(30, -36)) * 0.73) - 1.3
    f = join(f, both(np.maximum(np.maximum(line, d + 1), np.maximum(b.x - 61, 22 - b.x)), az - 5.6, 0.5), 0.8)
    f = join(f, both(socket - 9.2, az - 8.4, 1.4), 1.0)
    f = cut(f, socket - 4.9, 0.6)
    f = cut(f, pill(63, -44.4, 21, 0, 2.7), 0.6)
    f = cut(f, pill(31, -68, 0, 15.6, 2.3), 0.6)
    f = cut(f, np.hypot(b.x - 164.6, b.y - up(164, -41.8)) - 2.1, 0.4)
    m["pad"].append(skin(b, f, 50000))
    b = Block((40, -76, -9), (58, -48, 9), 0.35)
    q = np.hypot(b.x - 48.6, b.y - up(48, -62.4))
    m["studs"].append(skin(b, both(both(q - 6.4, 4.7 - q, 0.4), np.abs(b.z) - 8.7, 0.4), 6000))
    # lever
    b = Block((80, -73, -11), (160, -33, 11), 0.5)
    d = flat(b, LEVER)
    f = both(d, np.abs(b.z) - 9.0, 1.6)
    f = f + 0.5 * (np.abs((b.x / 2.6) % 1 - 0.5) < 0.24) * (d > -1.4) * (b.y < -53) * (b.x < 116)
    m["pad"].append(skin(b, f, 16000))
    b = Block((127, -64, -6), (144, -48, 6), 0.35)
    m["knobs"].append(skin(b, both(both(np.abs(b.x - 135.6) - 5, np.abs(b.y + 55.4) - 4, 0.8), np.abs(b.z) - 4.4, 0.8), 3000))
    # the hard frame behind it, and the pad
    b = Block((6, -111, -19), (28, 20, 19), 0.5)
    lim = lambda k: np.interp(b.y, [-108, -98, -70, 0, 10, 17], [11, 15, 17, 17.6, 15, 9]) * k
    m["pad"].append(skin(b, both(both(flat(b, BUTT), np.maximum(front(b.y) - b.x, b.x - np.interp(b.y, [-107, -102, -99], [23.4, 23.4, 15.6])), 0.5), np.abs(b.z) - lim(0.97), 1.2), 14000))
    b = Block((-3, -111, -19), (18, 20, 19), 0.5)
    m["rubber"].append(skin(b, both(both(flat(b, BUTT), b.x - front(b.y) + 0.2, 0.4), np.abs(b.z) - lim(1.0), 2.2), 18000))


# the tube the stock slides on, and the notched nut that locks it
def buffer(m):
    xs = [(140, 14.6), (204, 14.6), (204.4, 13.8), (206.2, 13.8), (206.6, 14.8), (207.8, 14.8), (208.2, 13.8), (210, 13.8), (210.4, 14.8), (216, 14.8)]
    m["action"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 72))
    b = Block((209, -20, -20), (223, 20, 20), 0.42)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 17.0, np.maximum(210.6 - b.x, b.x - 221.6), 0.7)
    f = cut(f, np.maximum(np.maximum(np.abs((a / np.pi * 2 + 0.25) % 1 - 0.5) * 24 - 2.6, b.x - 214.4), 15.2 - r), 0.4)
    f = cut(f, np.maximum(np.abs(b.x - 218.6) - 0.4, 16.4 - r), 0.1)
    m["action"].append(skin(b, f, 10000))
