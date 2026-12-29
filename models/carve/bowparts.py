# sights, bars, a rest and quivers for the bows, each drawn where it sits on its bow.
# x runs from the target to the archer, y up and z to the archer's left, in millimetres. use: python bowparts.py folder [names]
import sys

import numpy as np

from gunparts import flat, palm
from plain import glue, skin, tube, write
from sights import Parts, teeth
from solid import Block, Sheet, bevel, both, cut, join, ramp, rod, rounded


# a shape drawn from the side and pushed out to a thickness
def plate(b, s, pts, r, z0, z1, edge=0.5):
    return both(flat(b, s, s.outline(rounded(pts, r))), np.maximum(z0 - b.z, b.z - z1), edge)


# turns a part that was drawn from the archer's side so it faces the right way
def face(p):
    lay = lambda v: np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1)
    return {**p, "pos": lay(p["pos"]), "nor": lay(p["nor"])}


# how far a spot is from a round post, and how far along it. axis picks which way the post runs
def post(b, axis, c, r, lo, hi, edge=0.5):
    x, y, z = b.x - c[0], b.y - c[1], b.z - c[2]
    q, t = {"x": (np.hypot(y, z), b.x), "y": (np.hypot(x, z), b.y), "z": (np.hypot(x, y), b.z)}[axis]
    return bevel(q - r, np.maximum(lo - t, t - hi), edge)


# a round grip with small diamonds pressed in
def knurl(b, axis, c, r, lo, hi, count=30, tall=1.5):
    x, y, z = b.x - c[0], b.y - c[1], b.z - c[2]
    q, a, t = {"x": (np.hypot(y, z), np.arctan2(y, z), b.x), "y": (np.hypot(x, z), np.arctan2(x, z), b.y), "z": (np.hypot(x, y), np.arctan2(x, y), b.z)}[axis]
    f = bevel(q - r, np.maximum(lo - t, t - hi), 0.7)
    u, v = a / (2 * np.pi) * count, t / tall
    dots = np.maximum(ramp(0.32, 0.08, np.abs((u + v) % 1 - 0.5)), ramp(0.32, 0.08, np.abs((u - v) % 1 - 0.5)))
    return f + 0.4 * dots * (q > r - 1.4) * ramp(0.4, 1.2, np.minimum(t - lo, hi - t))


# a hex socket screw standing on a spot, facing along an axis
def cap(axis, c, r, way, tall=2.2):
    lo, hi = [np.array(c, float) + s * (r + 1.2 + tall * (np.arange(3) == "xyz".index(axis))) for s in (-1, 1)]
    b = Block(tuple(lo), tuple(hi), 0.26)
    d = [b.x - c[0], b.y - c[1], b.z - c[2]]
    t = d.pop("xyz".index(axis)) * way
    q = np.hypot(*d)
    six = np.maximum.reduce([np.abs(d[0] * np.cos(k) + d[1] * np.sin(k)) for k in (0, np.pi / 3, 2 * np.pi / 3)])
    return skin(b, cut(both(q - r, np.abs(t) - tall, 0.4), np.maximum(six - r * 0.5, tall - 1.6 - t), 0.1), 1600, 0.3)


# ---- mathews bridge-lock bars: a head with a damper, stacked weights, and a flat bar that slides into the bow ----
# rear is where the bar ends inside the riser, long is the length on the box
def bar(m, rear, y0, long, stack, carbon):
    s0 = 0.121
    front = rear - long
    X, Y = lambda u: front + (u - 28) * s0, lambda v: y0 + (148 - v) * s0
    P = lambda *q: [(X(u), Y(v)) for u, v in q]
    wide = 5.4 if carbon else 4.3
    x1 = X(300 if carbon else 350) + stack * wide
    s = Sheet((front - 3, y0 - 20), (x1 + 34, y0 + 20), 0.1)
    b = Block((front - 2, y0 - 17, -14), (x1 + 30, y0 + 17, 14), 0.32)
    x, y, az = b.x, b.y - y0, np.abs(b.z)
    end = x1 + 4.8
    f = plate(b, s, P((28, 122), (68, 45), (140, 28), (225, 45), (262, 48)) + [(end, Y(48)), (end + 10.4, Y(98)), (end + 10.4, Y(200)), (end, Y(246))] + P((262, 246), (228, 252), (140, 268), (78, 250), (28, 178)), 0.8, -11, 11, 1.4)
    hub = np.hypot(x - X(140), y)
    f = both(f, az - np.interp(x, [X(28), X(110), X(175), X(262), end, end + 10.4], [8.4, 11, 11, 10, 10, 5.6]), 0.8)
    # a hole through it for the damper, and a pressed in spot behind it
    f = cut(f, hub - 10.2, 0.5)
    f = cut(f, np.maximum(both(np.abs(x - X(262)) - 2.8, np.abs(y) - 6.6 + 0.25 * (x - X(262)), 0.8), 8.8 - az), 0.4)
    # the weights are cut out of the head and put back as their own pieces
    first = X(300) if carbon else X(350)
    whole = f
    f = cut(f, np.maximum(first - x, x - x1), 0.05)
    m["hard"].append(skin(b, f, 60000))
    for k in range(stack):
        lo = first + k * (x1 - first) / stack
        hi = lo + (x1 - first) / stack
        g = both(whole + 0.0, np.maximum(lo + 0.25 - x, x - hi + 0.25), 0.7)
        # each one hooks into the next at the bottom
        g = cut(g, np.maximum(np.abs(x - lo - 1.2 - 0.5 * (y + 12)) - 0.35, y + 9.4), 0.1)
        m["brass" if carbon else "knobs"].append(skin(b, g, 9000))
    # the damper: a rubber wheel with curved spokes around a metal cap
    a = np.arctan2(y, x - X(140)) + hub * 0.09
    wheel = both(both(np.minimum(np.maximum(np.abs(hub - 9.4) - 0.9, 0), hub * 0 + 9) + 0, az - 3.4, 0.4), hub - 10.3, 0.1)
    spokes = both(np.maximum(teeth(a, 8.0, 15) - 0.42, np.maximum(hub - 9.6, 5.4 - hub)), az - 2.8, 0.2)
    m["rubber"].append(skin(b, np.minimum(np.where(hub > 8.4, both(np.abs(hub - 9.4) - 0.9, az - 3.4, 0.4), 9), np.minimum(spokes, both(hub - 6.0, az - 3.2, 0.4))), 26000))
    m["polished"].append(skin(b, cut(both(hub - np.interp(az, [0, 6, 13], [5.6, 5.4, 4.2]), az - 12.6, 1.0), np.maximum(np.abs(hub - 3.1) - 0.2, 12.2 - az), 0.1), 9000))
    # the bar, with pairs of rounded triangles cut through. on the carbon one they shrink into dots
    x2 = end + 9
    s = Sheet((x2 - 4, y0 - 10), (rear + 4, y0 + 10), 0.09)
    b = Block((x2, y0 - 8, -5), (rear + 1, y0 + 8, 5), 0.34)
    az = np.abs(b.z)
    f = both(flat(b, s, s.outline(rounded([(x2, Y(98)), (rear, Y(98)), (rear - 1.6, Y(197)), (x2, Y(197))], [0.2, 0.9, 1.2, 0.2]))), az - 3.7, 0.7)
    n = int((rear - (54 if carbon else 5) - x2 - 18) / 15.85)
    for k in range(n):
        u, size = x2 + 18 + k * 15.85, 1.0
        if carbon:
            size = np.interp(k / n, [0, 0.35, 1], [1, 0.94, 0.42])
        mid = u + 7.1
        for pts in (((-7.1, -4.1), (0.6, -4.1), (-5.0, 4.1), (-7.1, 4.1)), ((-0.4, 4.1), (7.1, 4.1), (7.1, -4.1), (5.2, -4.1))):
            q = s.outline(rounded([(mid + p[0] * size, y0 + p[1] * size) for p in pts], 1.1 * size))
            f = cut(f, flat(b, s, q), 0.3)
        # a shallow round notch on top at every half inch or so
        f = cut(f, np.maximum(np.hypot(b.x - mid + 6, b.y - Y(98) - 1.5) - 2.6, -9), 0.2)
    f = cut(f, np.maximum(both(np.abs(b.x - x2 - 8.4) - 7, np.abs(b.y - y0) - 4, 1.4), 3.2 - az), 0.1)
    if carbon:
        # woven cloth under the clear coat
        weave = (np.floor((b.x + b.y) / 2.2) + np.floor((b.x - b.y) / 2.2)) % 2
        f = f + 0.05 * weave
    m["rods" if carbon else "hard"].append(skin(b, f, 90000 if carbon else 60000))


# ---- mathews bridge-lock fixed 5-pin sight ----
def fivepin(m):
    y0, z0 = 97.0, -8.0
    ring = (90.0, 14.0)
    # the bar that slides through the riser, and the block in front of it
    b = Block((-164, 78, -26), (-78, 118, 8), 0.4)
    f = both(both(np.abs(b.y - y0) - 6.6, np.abs(b.z - z0) - 4.4, 0.8), np.maximum(-130 - b.x, b.x + 80), 0.8)
    f = cut(f, np.maximum(both(np.abs(b.x + 100) - 16, np.abs(b.y - y0) - 4.4, 1.6), 4.0 - np.abs(b.z - z0)), 0.1)
    block = bevel(np.maximum(np.abs(b.y - y0) - 13, np.abs(b.z - z0) - 11.5), np.maximum(-160 - b.x, b.x + 124.5), 3.2)
    block = both(block, (np.abs(b.y - y0) + np.abs(b.z - z0) - 18.6) * 0.707, 0.6)
    m["hard"].append(skin(b, np.minimum(f, block), 40000))
    m["knobs"].append(skin(b, cut(post(b, "z", (-140, y0, 0), 5.6, -22.4, -18, 0.6), np.maximum(np.abs(np.hypot(b.x + 140, b.y - y0) - 3.6) - 0.3, b.z + 21.8), 0.1), 5000))
    # the post the sight rides up and down on, with a knurled dial on top
    b = Block((-182, 52, -20), (-156, 152, 4), 0.4)
    f = both(both(np.abs(b.x + 168) - 7.2, np.abs(b.z - z0) - 7.2, 1.8), np.maximum(58 - b.y, b.y - 135), 1.0)
    f = cut(f, both(np.abs(b.y - 126) - 5, 6.0 - np.maximum(np.abs(b.x + 168), np.abs(b.z - z0)), 0.6), 1.5)
    m["hard"].append(skin(b, f, 22000))
    m["knobs"].append(skin(b, knurl(b, "y", (-168, 0, z0), 10.2, 135.6, 149, 38), 34000))
    m["steel"].append(skin(b, post(b, "y", (-168, 0, z0), 8.4, 148.6, 149.6, 0.3), 3000))
    # the lever that locks it
    b = Block((-200, 104, -16), (-176, 134, 12), 0.36)
    f = post(b, "y", (-186, 0, -4), 5, 106, 129, 0.6)
    f = join(f, both(both(np.abs(b.x + 186) - 2.6, np.maximum(-4 - b.z, b.z - 9), 1), np.abs(b.y - 122) - 6.6, 1), 1.6)
    m["knobs"].append(skin(b, cut(f, np.maximum(np.hypot(b.x + 186, b.z + 4) - 2.4, 126 - b.y), 0.2), 12000))
    # the carriage, its dial, and the tube the housing slides on
    b = Block((-216, 68, -34), (-154, 116, 8), 0.42)
    f = bevel(np.maximum(np.abs(b.y - 92) - 12, np.abs(b.z - z0) - 11.4), np.maximum(-196 - b.x, b.x + 156.5), 2.4)
    clamp = both(both(np.hypot(b.x + 200, b.y - 88) - 13, np.abs(b.z + 9) - 8.4, 1.0), -99, 0)
    ear = both(both(np.abs(b.x + 192) - 11, np.abs(b.y - 102) - 5, 1.4), np.abs(b.z + 9) - 8.4, 1)
    f = join(join(f, clamp, 1.4), ear, 0.8)
    f = cut(f, np.maximum(np.abs(b.x + 192) - 0.7, 96 - b.y), 0.2)
    f = cut(f, np.maximum(np.abs(b.x + 180) - 1.6, 98 - b.y), 0.4)
    m["hard"].append(skin(b, f, 36000))
    m["screws"] += [cap("y", (x, 108.4, z), 3.0, 1) for x, z in ((-198, -4), (-186, -4), (-198, -14), (-186, -14))]
    b = Block((-190, 74, -40), (-162, 104, -16), 0.32)
    m["knobs"].append(skin(b, cut(knurl(b, "z", (-176, 88.5, 0), 11.2, -34, -19, 40), np.maximum(np.hypot(b.x + 176, b.y - 88.5) - 9.4, b.z + 33.4), 0.1), 32000))
    d = np.hypot(b.x + 176, b.y - 88.5)
    a = np.arctan2(b.y - 88.5, b.x + 176)
    m["marks"].append(skin(b, both(np.maximum(teeth(a, 8.2, 20) - 0.25, np.abs(d - 8.0) - 1.0), np.abs(b.z + 33.5) - 0.14, 0.05), 6000, 0.2))
    b = Block((-212, 76, -52), (-188, 100, 0), 0.36)
    m["hard"].append(skin(b, cut(post(b, "z", (-200, 88, 0), 7.6, -49, -2, 0.8), np.maximum(np.hypot(b.x + 200, b.y - 88) - 4.6, b.z + 24), 0.4), 14000))
    # the housing for the pins, beside the ring
    b = Block((-256, 54, -44), (-206, 128, -8), 0.42)
    y, z = b.y - ring[0], b.z
    f = both(both(np.abs(b.x + 231) - 19, np.abs(y) - 29, 7), np.maximum(-37 - z, z + 12), 1.4)
    for x in (-246, -238.6):
        f = cut(f, both(both(np.abs(b.x - x) - 1.4, np.abs(y) - 19, 1.3), z + 33.5, 0.2), 0.3)
    m["hard"].append(skin(b, f, 30000))
    m["screws"] += [cap("y", (x, ring[0] + 29.6, -24), 3.2, 1, 1.4) for x in (-224, -238)]
    b = Block((-240, 44, -34), (-222, 64, -14), 0.3)
    m["knobs"].append(skin(b, knurl(b, "y", (-231, 0, -24), 6.6, 50.6, 61.6, 26), 14000))
    # the ring: two flanges with glowing fiber wound between them, a rough edge and a cover on top
    b = Block((-256, ring[0] - 34, ring[1] - 34), (-208, ring[0] + 34, ring[1] + 34), 0.42)
    y, z = b.y - ring[0], b.z - ring[1]
    r, a = np.hypot(y, z), np.arctan2(y, -z)
    x = b.x + 231
    f = both(np.maximum(r - 27.6 + 0.55 * np.cos(a * 14), 22.6 - r), np.abs(x) - 17, 0.8)
    f = cut(f, np.maximum(np.minimum(np.abs(np.abs(x) - 5.4) - 3.6, 9), 25.2 - r), 0.3)
    f = cut(f, np.maximum(np.abs((x / 2.2) % 1 - 0.5) * 2.2 - 0.5, np.maximum(r - 23.2, 10 - np.abs(x))), 0.2)
    top = both(both(np.abs(r - 28.8) - 1.5, np.abs(x) - 18, 0.8), (np.abs(a - 1.9) - 0.72) * 28, 1.0)
    low = both(both(np.abs(r - 28.8) - 1.5, np.abs(x) - 18, 0.8), (np.abs(a + 1.9) - 0.6) * 28, 1.0)
    for g in (top, low):
        g += 0.7 * (np.abs(((a * 28) / 6.4) % 1 - 0.5) < 0.12)
    arm = both(both(np.abs(y) - 16, np.maximum(-28 - z, z + 23.6), 1), np.abs(x) - 15, 1)
    m["hard"].append(skin(b, np.minimum(np.minimum(f, arm), np.minimum(top, low)), 90000))
    wound = lambda x0: np.array([(-231 + x0, ring[0] + 26.2 * np.sin(t), ring[1] - 26.2 * np.cos(t)) for t in np.linspace(0.2, 2 * np.pi - 0.2, 70)])
    m["orange"] += [tube(wound(x0), 0.62, 10) for x0 in (-7.4, -6.0, 4.2, 5.6)]
    m["fiber"] += [tube(wound(x0), 0.62, 10) for x0 in (-4.6, 7.0)]
    m["pale"].append(skin(b, both(np.maximum(r - 24.9, 23.0 - r), np.abs(x - 17.1) - 0.35, 0.1), 9000))
    # five pins, one over the other, each with a glowing dot at the end
    for k, kind in enumerate(("fiber", "orange", "fiber", "orange", "fiber")):
        yk = ring[0] + 9 - k * 4.4
        b = Block((-242, yk - 3, ring[1] - 24), (-220, yk + 3, ring[1] + 2), 0.24)
        t = b.z - ring[1]
        f = both(np.maximum(np.abs(b.y - yk) - np.interp(t, [-23, -12, -4, 0], [1.7, 1.5, 0.75, 0.7]), np.abs(b.x + 232) - np.interp(t, [-23, -12, 0], [2.2, 1.5, 0.8])), np.maximum(-23.4 - t, t - 0.4), 0.2)
        m["hard"].append(skin(b, f, 4000, 0.3))
        m[kind].append(skin(b, post(b, "x", (0, yk, ring[1]), 0.62, -233, -229.2, 0.2), 700, 0.3))
    # a little level at the bottom
    b = Block((-222, ring[0] - 24, ring[1] - 14), (-206, ring[0] - 10, ring[1] + 14), 0.3)
    at = (-215, ring[0] - 18.6, 0)
    m["fiber"].append(skin(b, post(b, "z", at, 2.7, ring[1] - 9, ring[1] + 9, 0.6), 3000))
    q = np.hypot(b.x - at[0], b.y - at[1])
    ends = both(q - 3.3, np.abs(np.abs(b.z - ring[1]) - 9) - 1.6, 0.4)
    foot = both(both(np.abs(b.x - at[0]) - 1.8, np.maximum(b.y - at[1], at[1] - 5.6 - b.y), 0.3), np.abs(b.z - ring[1]) - 3, 0.3)
    lines = both(np.abs(q - 2.75) - 0.12, np.abs(np.abs(b.z - ring[1]) - 2.6) - 0.3, 0.05)
    m["hard"].append(skin(b, np.minimum(np.minimum(ends, cut(foot, q - 2.6, 0.1)), lines), 8000))


# ---- qad ultrarest integrate mx2, behind the riser. drawn from the archer's side, so x here runs to the right ----
def rest(m):
    k = 0.18
    X, Y = lambda u: (u - 205) * k - 19, lambda v: 21 + (288 - v) * k
    P = lambda *q: [(X(u), Y(v)) for u, v in q]
    F = -80.0
    s = Sheet((X(110), Y(480)), (X(520), Y(80)), 0.08)
    out = Parts()
    # the fork the arrow sits in, with ribbed sides
    b = Block((X(118), Y(440), F + 7), (X(292), Y(155), F + 29), 0.3)
    f = plate(b, s, P((150, 163), (163, 165), (170, 215), (178, 262), (192, 292), (217, 292), (232, 262), (241, 215), (246, 165), (258, 163), (272, 178), (278, 210), (274, 330), (282, 372), (282, 418), (268, 432), (146, 432), (132, 420), (132, 372), (138, 330), (132, 210), (138, 178)), 1.2, F + 9, F + 27, 0.8)
    f = both(f, b.z - np.interp(b.y, [Y(330), Y(200)], [F + 27, F + 18]), 0.8)
    groove = np.minimum.reduce([np.abs(b.x - X(u)) for u in (160, 180, 232, 252)])
    f = cut(f, np.maximum(np.maximum(groove - 0.5, b.y - Y(330)), F + 26.2 - b.z), 0.3)
    inner = np.minimum(np.abs(b.x - X(176)), np.abs(b.x - X(237)))
    out["hard"].append(skin(b, f, 40000))
    pads = plate(b, s, P((186, 262), (205, 290), (224, 262), (228, 292), (212, 318), (198, 318), (182, 292)), 0.5, F + 8.6, F + 25, 0.5)
    pads = np.minimum(pads, both(both(np.minimum(np.abs(b.x - X(133)), np.abs(b.x - X(277))) - 0.9, np.abs(((b.y - Y(320)) / 5.2) % 1 - 0.5) * 5.2 - 2.1, 0.4), np.maximum(np.maximum(Y(330) - b.y, b.y - Y(185)), np.abs(b.z - F - 16) - 7), 0.4))
    out["rubber"].append(skin(b, pads, 12000))
    # the hook that keeps the arrow in
    b = Block((X(118), Y(230), F + 9), (X(372), Y(88), F + 22), 0.28)
    f = plate(b, s, P((126, 148), (150, 108), (278, 96), (312, 118), (352, 178), (364, 214), (336, 214), (318, 176), (268, 130), (160, 132), (134, 156)), [0.5, 1, 1.2, 2, 2, 0.6, 0.6, 2, 1.4, 1, 0.5], F + 11, F + 20, 0.7)
    for q in (((163, 126), (170, 113), (186, 111), (190, 124)), ((197, 123), (197, 110), (225, 107), (228, 121)), ((236, 121), (234, 106), (268, 103), (274, 119)), ((328, 172), (338, 170), (350, 192), (340, 194))):
        f = cut(f, flat(b, s, s.outline(rounded(P(*q), 0.4))), 0.3)
    out["hard"].append(skin(b, f, 18000))
    # the body, with the round drum below it and the part that hooks onto the riser
    b = Block((X(312), Y(478), F - 3), (X(515), Y(172), F + 34), 0.38)
    yc, zc = Y(385), F + 17
    r = np.hypot(b.y - yc, b.z - zc)
    f = plate(b, s, P((332, 210), (444, 210), (446, 325), (450, 385), (326, 385), (332, 325)), 0.8, F, F + 27, 1.4)
    drum = both(r - 11.8, np.maximum(X(326) - b.x, b.x - X(450)), 1.0)
    f = join(f, drum, 2.0)
    f = cut(f, plate(b, s, P((432, 245), (446, 245), (446, 300), (432, 300)), 0.8, F + 6, F + 20, 0.3), 0.3)
    f = cut(f, np.maximum(np.abs(b.y - Y(232)) - 0.25, F + 26.4 - b.z), 0.1)
    out["hard"].append(skin(b, f, 34000))
    lid = both(r - np.interp(b.x, [X(450), X(490), X(506)], [12.6, 12.0, 8.6]), np.maximum(X(452) - b.x, b.x - X(506)), 1.4)
    out["poly"].append(skin(b, lid, 12000))
    out["knobs"].append(skin(b, np.minimum(knurl(b, "y", (X(390), 0, F + 14), 5.0, Y(209), Y(178), 22, 9), both(r - 4.6, np.maximum(X(270) - b.x, b.x - X(330)), 0.3)), 12000))
    b = Block((X(108), Y(420), F + 9), (X(136), Y(350), F + 25), 0.26)
    out["knobs"].append(skin(b, knurl(b, "x", (0, yc, zc), 4.6, X(112), X(131), 20, 9), 8000))
    b = Block((X(270), Y(410), F + 10), (X(330), Y(360), F + 24), 0.26)
    out["steel"].append(skin(b, post(b, "x", (0, yc, zc), 2.6, X(276), X(330), 0.2), 3000))
    out["screws"].append(cap("z", (X(232), Y(411), F + 26.6), 2.4, 1, 1.0))
    # the cord that pulls it down, tied off lower on the cable
    ys = np.linspace(0, 1, 30)
    line = np.array([(X(478) - 18 * t * t, Y(372) - 92 * t, F + 26 + 50 * t * t) for t in ys])
    out["cord"].append(tube(line, 1.15, 12))
    for kind, list_ in out.items():
        m[kind] += [face(p) for p in list_]


# ---- mathews lowpro slim detachable quiver, on the right side of the riser ----
def lowpro(m):
    k = 0.69
    X, Y = lambda u: -112 + (404 - u) * k, lambda v: 290 - (v - 22) * k
    A = lambda *q: [(X(270 + u / 4.09), Y(10 + v / 4.09)) for u, v in q]
    s = Sheet((X(425), Y(105)), (X(272), Y(12)), 0.12)
    b = Block((X(418), Y(102), -62), (X(276), Y(14), -18), 0.45)
    whole = s.outline(rounded(A((52, 75), (62, 66), (170, 52), (290, 46), (410, 52), (528, 66), (538, 78), (538, 100), (530, 118), (538, 240), (540, 362), (410, 350), (290, 345), (170, 350), (48, 362), (48, 250), (60, 240), (60, 110), (52, 98)), 1.4))
    d = flat(b, s, whole)
    mid, half = (X(270 + 294 / 4.09)), 41.0
    # the face bulges out a little, and the foam behind it shows through the gaps
    deep = 34 - 5 * ((b.x - mid) / half) ** 2
    z = -20.5 - b.z
    f = both(d, np.maximum(-z, z - deep), 2.4)
    hollow = np.maximum(np.maximum(d + 2.4, np.abs(z - deep / 2) - deep / 2 + 2.4), b.y - Y(10 + 80 / 4.09))
    f = cut(f, hollow, 0.6)
    edge = Y(10 + 252 / 4.09)
    f = f + 0.9 * ramp(edge - 0.2, edge + 0.6, b.y) * (z > 4)
    holes = [((118, 325), (145, 272), (200, 272), (178, 325)), ((228, 315), (250, 272), (335, 272), (352, 315)), ((400, 272), (445, 272), (470, 325), (430, 325))]
    for q in holes:
        f = cut(f, flat(b, s, s.outline(rounded(A(*q), 0.8))), 0.4)
    foam = both(np.maximum(d + 3.0, np.abs(z - deep / 2) - deep / 2 + 3.4), edge + 1 - b.y, 0.6)
    pockets = [((95, 245), (100, 180), (140, 92), (195, 88), (130, 245)), ((238, 110), (252, 80), (330, 80), (348, 110)), ((388, 88), (440, 92), (485, 180), (492, 245), (455, 245)), ((160, 245), (172, 220), (222, 220), (212, 245)), ((264, 245), (276, 220), (308, 220), (318, 245)), ((362, 220), (408, 220), (424, 245), (374, 245))]
    for q in pockets:
        f = cut(f, np.maximum(flat(b, s, s.outline(rounded(A(*q), 1.0))), deep - 3.2 - z), 0.5)
    badge = both(flat(b, s, s.outline(rounded(A((198, 125), (385, 125), (385, 212), (198, 212)), 2.4))), np.abs(z - deep) - 0.9, 0.5)
    m["hard"].append(skin(b, np.minimum(f, badge), 120000))
    m["rubber"].append(skin(b, foam, 24000))
    # the pocket the long rod goes up into
    rx, rz = X(404.5), -27.0
    b = Block((X(415), Y(77), -36), (X(392), Y(36), -17), 0.4)
    m["hard"].append(skin(b, both(both(np.abs(b.x - rx) - 5.4, np.abs(b.z - rz) - 6.4, 2.4), np.maximum(Y(74) - b.y, b.y - Y(39) + 0.35 * np.maximum(rx - b.x, 0)), 1), 9000))
    # two woven carbon rods
    r2 = X(362.4)
    b = Block((rx - 6, Y(670), rz - 5), (rx + 6, Y(70), rz + 5), 0.46)
    q, a = np.hypot(b.x - rx, b.z - rz), np.arctan2(b.x - rx, b.z - rz)
    m["rods"].append(skin(b, both(q - 3.3 + 0.12 * (((np.floor(a / np.pi * 4 + b.y / 5) + np.floor(a / np.pi * 4 - b.y / 5)) % 2) > 0), np.abs(b.y - (Y(668) + Y(72)) / 2) - (Y(72) - Y(668)) / 2, 0.2), 60000))
    b = Block((r2 - 6, Y(188), rz - 5), (r2 + 6, Y(80), rz + 5), 0.4)
    q, a = np.hypot(b.x - r2, b.z - rz), np.arctan2(b.x - r2, b.z - rz)
    m["rods"].append(skin(b, both(q - 3.3 + 0.12 * (((np.floor(a / np.pi * 4 + b.y / 5) + np.floor(a / np.pi * 4 - b.y / 5)) % 2) > 0), np.abs(b.y - (Y(186) + Y(82)) / 2) - (Y(82) - Y(186)) / 2, 0.2), 16000))
    # the arm between them, and the clamp on the riser
    s = Sheet((X(425), Y(225)), (X(350), Y(165)), 0.1)
    b = Block((X(422), Y(222), -34), (X(352), Y(168), -15), 0.36)
    f = plate(b, s, A((350, 662), (372, 660), (520, 700), (530, 800), (450, 755), (350, 735)), 1.2, -31.6, -22.4, 0.8)
    f = cut(f, flat(b, s, s.outline(rounded(A((412, 695), (500, 712), (520, 725), (520, 770), (450, 735), (412, 730)), 1.0))), 0.4)
    f = np.minimum(f, plate(b, s, A((520, 720), (580, 715), (582, 820), (545, 832), (518, 800)), 1.2, -33, -21, 1.0))
    f = np.minimum(f, plate(b, s, A((575, 740), (600, 730), (612, 745), (612, 825), (590, 856), (540, 850), (516, 825), (516, 745)), 1.4, -24, -17.4, 1.0))
    m["hard"].append(skin(b, f, 22000))
    # the foot: a rail with rubber fingers, and its clamp
    G = lambda *q: [(X(270 + (u - 690) / 6.47), Y(620 + v / 6.47)) for u, v in q]
    s = Sheet((X(425), Y(690)), (X(284), Y(630)), 0.1)
    b = Block((X(422), Y(684), -42), (X(287), Y(634), -15), 0.36)
    f = plate(b, s, G((815, 205), (1280, 205), (1300, 180), (1420, 178), (1470, 160), (1530, 160), (1530, 238), (815, 238)), 0.7, -36, -20, 0.8)
    f = np.minimum(f, plate(b, s, G((1525, 125), (1560, 105), (1640, 105), (1666, 125), (1666, 325), (1640, 350), (1525, 350)), 1.6, -25, -17.4, 1.0))
    f = np.minimum(f, plate(b, s, G((1520, 270), (1620, 285), (1626, 385), (1540, 402), (1520, 390)), 1.0, -36, -21, 1.0))
    m["hard"].append(skin(b, f, 26000))
    lobes = [((822, 245), (1020, 245), (1018, 345), (985, 368), (900, 366), (826, 352))] + [((c - 62, 245), (c + 62, 245), (c + 60, 335), (c + 28, 376), (c - 28, 376), (c - 60, 335)) for c in (1095, 1230, 1368)] + [((1446, 245), (1510, 245), (1508, 335), (1472, 366), (1446, 345))]
    f = np.minimum.reduce([plate(b, s, G(*q), 0.9, -40, -24, 1.0) for q in lobes])
    for u in (1027, 1163, 1300, 1440):
        x0 = X(270 + (u - 690) / 6.47)
        f = cut(f, np.maximum(np.hypot(b.x - x0, b.z + 33) - 2.7, -9), 0.3)
    m["rubber"].append(skin(b, f, 24000))


# ---- bear kodiak quick disconnect quiver. zero is the middle of the limb it clips onto, lean is which way the limb slopes ----
def clip(m, lean, tall=30.0):
    c, s = np.cos(lean), np.sin(lean)
    b = Block((-30, -34, -40), (30, 34, 28), 0.42)
    u, v = b.x * c + b.y * s, b.y * c - b.x * s
    f = both(both(np.abs(u) - 13, np.abs(b.z + 4) - 28, 1.6), np.abs(v) - tall / 2, 1.0)
    f = cut(f, both(np.abs(u) - 6.4, np.abs(b.z) - 21.6, 1), 0.4)
    # ledges along it, a long slot in the back, and a square button on the end
    f = cut(f, np.maximum(np.maximum(np.abs(b.z - 3) - 15, np.abs(v) - 3.4), 11.4 - np.abs(u)), 0.4)
    f = np.minimum(f, both(both(np.abs(u) - 14.4, np.abs(b.z + 11) - 13, 0.8), np.abs(v) - tall / 2 + 3, 0.6))
    f = cut(f, np.maximum(np.abs(b.z + 25.4) - 0.3, 12.2 - np.maximum(np.abs(u), np.abs(v) - tall / 2 + 12.6)), 0.1)
    m["poly"].append(skin(b, f, 24000))


def hood(m, lean):
    clip(m, -lean)
    s = Sheet((-75, -55), (75, 55), 0.12)
    whole = s.outline(rounded([(-60, -40), (60, -40), (49, 32), (34, 43), (0, 45), (-34, 43), (-49, 32)], [1.5, 1.5, 22, 20, 60, 20, 22]))
    b = Block((-66, -44, -122), (66, 50, -34), 0.6)
    z = b.z + 78
    half = np.interp(b.y, [-40, 25, 45], [38, 32, 22])
    d = flat(b, s, whole)
    # seen from below it's a long oval
    side = np.maximum(np.abs(b.x) - np.interp(b.y, [-40, 32], [22, 17]), 0)
    f = both(np.maximum(d, (np.hypot(side, np.maximum(np.abs(z), 0.01)) - half) * 0.94), -99, 0)
    f = both(f, np.abs(z) - half, 12)
    hollow = np.maximum(f + 2.6, b.y - 36)
    f = cut(f, hollow, 0.8)
    f = np.minimum(f, both(np.abs(both(np.hypot(side, z) - half, d, 0.5)) - 1.8, np.abs(b.y + 38.6) - 1.4, 0.6))
    m["poly"].append(skin(b, f, 60000))
    m["rubber"].append(skin(b, both(hollow + 0.3, np.maximum(-26 - b.y, -99) + 0.35 * np.sin(b.x * 2.1) * np.sin(b.z * 2.3), 0.4), 20000))
    b = Block((-12, -14, -46), (12, 14, -28), 0.4)
    m["poly"].append(skin(b, both(np.maximum(np.abs(b.x) - 8, np.abs(b.y) - 10), np.maximum(-45 - b.z, b.z + 29), 1.5), 5000))


def gripper(m, lean):
    clip(m, lean)
    # two arms fold out from the clip to the rubber fingers
    b = Block((-16, -58, -74), (16, 14, -28), 0.42)
    arm = lambda p, q, r: rod(b.x, b.y, b.z, p, q, r)
    f = both(arm((0, 0, -30), (0, 0, -46), 7.6), np.abs(b.x) - 7.4, 1)
    f = join(f, both(arm((0, 0, -44), (0, -40, -46), 6.6), np.abs(b.z + 45) - 5, 1), 2)
    f = join(f, both(arm((0, -40, -42), (0, -40, -60), 7.4), -99, 0), 2)
    f = cut(f, np.maximum(np.abs(b.x) - 4, np.maximum(np.abs(b.y + 20) - 12, -48.4 - b.z)), 0.6)
    m["poly"].append(skin(b, f, 14000))
    m["screws"] += [cap("x", (8.4, y, z), 3.4, 1, 1.2) for y, z in ((0, -41), (-40, -46))]
    s = Sheet((-70, -110), (70, -50), 0.1)
    b = Block((-64, -50, -98), (64, -30, -54), 0.4)
    q = b.z + 58
    f = both(both(np.abs(b.x) - 61, np.maximum(-34 - q, q), 2.4), np.abs(b.y + 40) - 5.4, 0.8)
    for x0 in (-48, -24, 0, 24, 48):
        f = cut(f, np.minimum(np.hypot(b.x - x0, q + 21) - 3.9, both(np.abs(b.x - x0) - np.interp(q, [-35, -30, -24], [6.4, 2.3, 2.2]), q + 21, 0)), 0.8)
    m["rubber"].append(skin(b, f, 26000))
    m["poly"].append(skin(b, both(both(np.abs(b.x) - 61.6, np.abs(q - 1.0) - 2.2, 0.6), np.abs(b.y + 40) - 7, 0.6), 7000))


# ---- shibuya ultima rc pro g2 520, screwed to the right side of the riser. read off the photo, nine inches from the mount to the frame ----
def ultima(m):
    k = 0.233
    X, Y = lambda u: -236 - (u - 110) * k, lambda v: 64 + (315 - v) * k
    P = lambda *q: [(X(u), Y(v)) for u, v in q]
    # the mount and its two slots
    s = Sheet((X(190), Y(430)), (X(30), Y(200)), 0.08)
    b = Block((X(186), Y(426), -28), (X(34), Y(202), -13), 0.32)
    f = plate(b, s, P((85, 206), (138, 206), (150, 245), (178, 252), (178, 376), (165, 380), (165, 414), (138, 421), (85, 421), (72, 376), (40, 366), (40, 262), (72, 246)), 0.8, -25.5, -15.2, 1.2)
    for v in (232, 398):
        f = cut(f, np.maximum(np.hypot(b.x - X(110), np.maximum(np.abs(b.y - Y(v)) - 1.6, 0)) - 2.9, -9), 0.3)
    m["hard"].append(skin(b, f, 24000))
    m["steel"] += [cap("z", (X(110), Y(v), -21.5), 4.0, -1, 1.8) for v in (232, 398)]
    b = Block((X(186), Y(392), -44), (X(34), Y(238), -24), 0.32)
    q = np.hypot(b.x - X(110), b.y - Y(315))
    m["steel"].append(skin(b, cut(knurl(b, "z", (X(110), Y(315), 0), 17.0, -39.5, -26, 90, 1.3), np.maximum(q - 14.6, b.z + 38.7), 0.2), 60000))
    m["rods"].append(skin(b, both(q - 14.5, np.abs(b.z + 38.0) - 0.8, 0.2), 4000))
    # the long carbon bar, flat sided with cut edges
    x0, x1 = X(980), X(120)
    b = Block((x0 - 1, Y(380), -31), (x1 + 1, Y(248), -17), 0.4)
    tall = np.interp(b.x, [X(975), X(450), X(180)], [11.8, 13.2, 13.4])
    ay, az = np.abs(b.y - Y(313)), np.abs(b.z + 24)
    f = both(np.maximum(np.maximum(ay - tall, az - 5.4), (ay - tall + 5.4 + (az - 5.4) * 1.5 + 0.6) * 0.6), np.maximum(x0 - b.x, b.x - x1), 0.4)
    weave = (np.floor(b.x / 2.6) + np.floor(b.y / 2.6)) % 2
    f = f + 0.05 * weave * (ay < 7.4)
    for u in (219, 273, 328, 382):
        r = np.hypot(b.x - X(u), b.y - Y(313))
        f = cut(f, np.maximum(np.minimum(np.abs(r - 5.4) - 0.3, r - 3.6), 5.0 - az), 0.15)
    f = cut(f, np.maximum(both(np.abs(b.x - X(671)) - 26, ay - 5.6, 5.4), 5.05 - az), 0.1)
    m["rods"].append(skin(b, f, 90000))
    # the clamp at the far end and the upright frame
    s = Sheet((X(1160), Y(700)), (X(960), Y(80)), 0.1)
    b = Block((X(1140), Y(420), -36), (X(964), Y(200), -14), 0.36)
    f = plate(b, s, P((972, 262), (985, 254), (1010, 254), (1010, 212), (1060, 212), (1128, 254), (1128, 366), (1060, 411), (1010, 411), (1010, 368), (985, 368), (972, 358)), 0.7, -31.5, -16.5, 1.0)
    m["hard"].append(skin(b, f, 20000))
    m["steel"].append(cap("z", (X(1012), Y(311), -31.8), 4.6, -1, 1.2))
    m["steel"] += [cap("x", (X(1000), Y(v), -24), 3.4, 1, 2.4) for v in (229, 393)]
    b = Block((X(1134), Y(690), -36), (X(1050), Y(86), -18), 0.38)
    f = plate(b, s, P((1064, 94), (1126, 94), (1126, 683), (1078, 683), (1057, 615), (1057, 106)), 0.8, -34, -20.5, 1.0)
    f = cut(f, both(both(np.abs(b.z + 27) - 2.4, np.maximum(b.x - X(1118), -99), 0.2), np.abs(b.y - Y(380)) - 60, 0.4), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - X(1082)) - 0.25, -99) + 99 * (b.z > -33.6), 0.1)
    for v in (575, 595, 615):
        f = cut(f, np.maximum(np.hypot(b.x - X(1098), b.y - Y(v)) - 0.9, b.z + 32), 0.1)
    m["hard"].append(skin(b, f, 40000))
    m["screws"] += [cap("z", (X(1098), Y(v), -34.1), 2.1, -1, 0.7) for v in (112, 556)]
    for v0, v1, r in ((90, 46, 9.2), (724, 684, 5.8)):
        b = Block((X(1150), Y(v0) - 1, -40), (X(1050), Y(v1) + 1, -14), 0.3)
        m["steel"].append(skin(b, knurl(b, "y", (X(1103), 0, -27), r, Y(v0), Y(v1), int(r * 5), 1.2), 30000))
    # the block that rides on it, the two side dials, and the pin out over the arrow
    b = Block((X(1300), Y(345), -44), (X(1060), Y(195), -12), 0.36)
    f = both(both(np.abs(b.x - X(1118)) - 13, np.abs(b.y - Y(262)) - 9.6, 1.6), np.abs(b.z + 27) - 10.4, 1.2)
    f = np.minimum(f, both(both(np.abs(b.x - X(1190)) - 16, np.abs(b.y - Y(262)) - 8.4, 2.0), np.abs(b.z + 24) - 7.6, 1.2))
    ribs = np.abs(((b.x) / 2.4) % 1 - 0.5) < 0.2
    f = f + 0.6 * ribs * (np.abs(b.y - Y(262)) < 5) * (b.z < -35)
    m["hard"].append(skin(b, f, 24000))
    q = np.hypot(b.x - X(1226), b.y - Y(260))
    m["steel"].append(skin(b, cut(knurl(b, "z", (X(1226), Y(260), 0), 9.8, -42, -31, 52, 1.2), np.maximum(np.abs(q - 5.8) - 1.2, b.z + 41.2), 0.2), 30000))
    m["steel"].append(skin(b, knurl(b, "x", (0, Y(260), -24), 5.6, X(1296), X(1262), 30, 1.2), 14000))
    m["screws"] += [cap("z", (X(1084), Y(233), -37.4), 2.8, -1, 1.0), cap("z", (X(1226), Y(260), -41.6), 2.6, -1, 0.8)]
    b = Block((X(1262), Y(290), -20), (X(1190), Y(230), 10), 0.26)
    c = (X(1226), Y(260), 0)
    r = np.hypot(b.y - c[1], b.z)
    f = both(np.hypot(b.x - c[0], b.y - c[1]) - 1.5, np.maximum(-19 - b.z, b.z + 5.4), 0.2)
    f = np.minimum(f, both(np.maximum(r - 6.0, 4.9 - r), np.abs(b.x - c[0]) - 3.4, 0.4))
    m["hard"].append(skin(b, f, 9000))
    m["orange"].append(skin(b, both(r - 1.0, np.abs(b.x - c[0]) - 0.9, 0.2), 900, 0.3))
    m["hard"] += [tube(np.array([(c[0], c[1] + 5.2 * np.sin(t) * u, 5.2 * np.cos(t) * u) for u in (0.12, 1)]), 0.3, 8) for t in (0.5, 2.6, 4.7)]


# ---- wiawis acs-lx long rod, 30 inches, screwed into the front of the riser ----
def longrod(m):
    x0, y0, long = -246.5, -108.5, 762.0
    r_ = lambda b: np.hypot(b.y - y0, b.z)
    b = Block((x0 - long + 60, y0 - 10, -10), (x0 - 40, y0 + 10, 10), 0.5)
    t = (x0 - b.x) / long
    f = both(r_(b) - np.interp(t, [0.06, 0.12, 0.9, 0.94], [8.2, 7.8, 6.6, 6.6]), np.abs(t - 0.49) * long - 0.44 * long, 0.2)
    m["rods"].append(skin(b, f, 50000))
    for a, c, prof in ((x0, x0 - 56, [(0, 9.6), (11, 9.6), (11.4, 8.8), (13, 8.8), (13.4, 9.6), (17, 9.4), (32, 8.4), (56, 8.4)]), (x0 - long, x0 - long + 82, [(0, 9.8), (1.6, 11), (20, 11), (30, 10.4), (46, 8.6), (54, 7.4), (82, 7.3)])):
        b = Block((min(a, c) - 1, y0 - 13, -13), (max(a, c) + 1, y0 + 13, 13), 0.34)
        d = np.abs(b.x - a)
        f = both(r_(b) - np.interp(d, *np.array(prof).T), np.abs(b.x - (a + c) / 2) - abs(a - c) / 2, 0.4)
        if a < x0:
            # rings turned into the weights
            for d0 in (8, 16, 24, 31, 38):
                f = cut(f, np.maximum(np.abs(d - d0) - 0.7, 9.2 - r_(b)), 0.3)
        m["knobs"].append(skin(b, f, 24000))


PARTS = {"apex-sight": fivepin, "apex-bar": lambda m: bar(m, -84, -163, 254, 3, False), "apex-rest": rest, "apex-quiver": lowpro,
         "title-bar": lambda m: bar(m, -106, -164, 762, 5, True), "kodiak-hood": lambda m: hood(m, 0.447), "kodiak-grip": lambda m: gripper(m, 0.447),
         # the longbow's limbs stand up straighter
         "kodiak-hood-long": lambda m: hood(m, 0.21), "kodiak-grip-long": lambda m: gripper(m, 0.21), "atfex-sight": ultima, "atfex-rod": longrod}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = Parts()
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
