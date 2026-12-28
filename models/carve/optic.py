# scopes and what holds them. x runs from the eye to the target, zero in the middle of the tube right under the dial
import sys

import numpy as np

from paint import Art
from plain import glue, skin, write
from solid import Block, both, cut, join, ramp, rod


# a pattern wrapped round a tube: ink is a drawing with degrees across and x along
def wrapped(b, art, ink, radius, tall, x0, axis="x"):
    if axis == "x":
        r, a, along = np.hypot(b.y, b.z), np.degrees(np.arctan2(b.z, b.y)), b.x - x0
    else:
        r, a, along = np.hypot(b.x, b.z), np.degrees(np.arctan2(b.x, b.z)), b.y - x0
    r, a, along = np.broadcast_arrays(r, a, along)
    on = art.read(ink, a * np.pi / 180 * radius, along)
    return np.maximum((0.5 - on) * 0.6, np.abs(r - radius) - tall)


def ribs(b, count, r, depth, axis="x"):
    a = np.arctan2(b.z, b.y) if axis == "x" else np.arctan2(b.x, b.z)
    return depth * np.clip(np.abs((a / (2 * np.pi) * count) % 1 - 0.5) * 4 - 0.7, 0, 1)


def vx3hd(out):
    # radius along the scope, measured off the side view and set to its 30 mm tube. from the front glass back
    far = 171.0
    prof = [(0, 21.8), (1.2, 23.3), (42, 23.3), (97, 15.0), (251, 15.0), (251.4, 18.2), (265.5, 18.2), (266, 18.4), (270.5, 18.4), (289, 20.6), (309.5, 20.6), (310, 19.7), (318.5, 19.7), (319, 20.0), (329, 20.0), (332, 18.2)]
    b = Block((far - 334, -26, -26), (far + 2, 26, 26), 0.55)
    x = far - b.x
    r = np.hypot(b.y, b.z)
    body = both(r - np.interp(x, *np.array(prof).T), np.abs(x - 166) - 166, 0.5) * 0.98
    # hollow at both ends, where the glass sits
    body = cut(body, np.maximum(r - 20.4, x - 7), 0.4)
    body = cut(body, np.maximum(r - 17.0, 326 - x), 0.4)
    # ribbed zoom ring with its little lever, and a ribbed eyepiece
    zoom = both(r - 19.3 + ribs(b, 74, 19, 0.75), np.abs(x - 258.2) - 6.7, 0.5)
    eye = both(r - 20.4 + ribs(b, 90, 20, 0.5), np.abs(x - 325.0) - 4.6, 0.5)
    # the square-ish block in the middle that carries the dials
    n = 5.0
    sad = ((np.abs(b.y) / 17.3) ** n + (np.abs(b.z) / 17.3) ** n) ** (1 / n)
    saddle = both((sad - 1) * 17, np.abs(b.x) - 15.2, 1.2)
    body = join(join(join(body, zoom, 0.2), eye, 0.2), saddle, 0.8)
    parts = {"tube": skin(b, body, 70000)}

    b = Block((far - 268, 15, -9), (far - 248, 36, 9), 0.35)
    x = far - b.x
    foot = both(np.maximum(np.abs(x - 258.2) - 6.3 + 0.32 * np.clip(b.y - 19, 0, 9), np.abs(b.z) - 6.6 + 0.3 * np.clip(b.y - 19, 0, 9)), b.y - 25.5, 1.0)
    knob = np.hypot(np.hypot(x - 258.2, b.z), np.maximum(np.abs(b.y - 27.4) - 2.4, 0)) - 4.9
    bumps = 0.35 * (np.sin(b.x * 3.6 + b.y * 3.6) * np.sin(b.y * 3.6 - b.x * 3.6 + b.z * 2))
    lever = skin(b, join(foot, knob + bumps * (b.y > 25), 0.6), 9000, 0.3)

    # the dial on top: a skirt with numbers, a ribbed cap and the little release pin
    b = Block((-19, 14, -17), (21, 33, 17), 0.32)
    r = np.hypot(b.x, b.z)
    skirt = both(r - 15.0, np.maximum(b.y - 26, 15 - b.y), 0.4)
    cap = both(r - 15.6 + ribs(b, 60, 15.6, 0.7, "y"), np.abs(b.y - 28.2) - 2.4, 0.5)
    dial = skin(b, join(skirt, cap, 0.1), 16000, 0.3)
    b = Block((13, 25, -2.5), (20, 31, 2.5), 0.25)
    pin = both(np.hypot(b.y - 28.2, b.z) - 1.3, np.abs(b.x - 16.4) - 2.6, 0.3)
    parts["steel"] = skin(b, pin, 900, 0.3)
    # side cap, round with six notches
    b = Block((-17, -17, 14), (17, 17, 24), 0.35)
    r, a = np.hypot(b.x, b.y), np.arctan2(b.y, b.x)
    side = both(r - 14.6, b.z - 21.0, 1.6)
    side = cut(side, np.maximum(np.maximum(10.2 - r, np.abs((a / (2 * np.pi) * 6) % 1 - 0.5) * 2 * np.pi / 6 * r - 1.5), 19.2 - b.z), 0.4)
    side = cut(side, np.maximum(np.abs(r - 8.2) - 0.4, 20.4 - b.z), 0.2)
    parts["knobs"] = glue(lever, dial, skin(b, side, 9000))

    # numbers and marks, a hair above the metal
    b = Block((-16, 18.5, -16), (16, 25.6, 16), 0.2)
    art = Art((-50, 0), (50, 8), 24)
    deg = np.pi / 180 * 15.05
    for k in range(120):
        at = (k - 60) * 3 * deg
        art.line([(at, 0.5), (at, 0.5 + (2.6 if k % 5 == 0 else 1.5))], 0.2)
    for k in range(24):
        if k % 1 == 0:
            art.words(str((k * 1 + 3) % 24 or 24), ((k - 12) * 15 * deg, 4.8), 1.9, "Arial Bold.ttf")
    marks = [skin(b, wrapped(b, art, art.sheet(0.02), 15.05, 0.10, 18.6, "y"), 16000, 0.2)]
    parts["marks"] = glue(*marks)
    # the gold band near the front
    b = Block((far - 22, -24, -24), (far - 15.5, 24, 24), 0.28)
    r = np.hypot(b.y, b.z)
    parts["gold"] = skin(b, both(np.abs(r - 23.0) - 0.42, np.abs(far - b.x - 18.7) - 2.2, 0.2), 7000, 0.3)
    # glass: two shallow domes
    b = Block((far - 9, -21, -21), (far - 1, 21, 21), 0.4)
    r = np.hypot(b.y, b.z)
    front = both(np.sqrt((b.x - (far - 5.5 - 90)) ** 2 + r ** 2) - 92.5, np.maximum(r - 20.3, far - 8 - b.x), 0.2)
    b2 = Block((far - 331, -18, -18), (far - 323, 18, 18), 0.4)
    r2 = np.hypot(b2.y, b2.z)
    rear = both(np.sqrt((b2.x - (far - 328 + 70)) ** 2 + r2 ** 2) - 70, np.maximum(r2 - 16.9, b2.x - (far - 325)), 0.2)
    parts["glass"] = glue(skin(b, front, 5000), skin(b2, rear, 4000))
    write(f"{out}/vx3hd.glb", parts)


# two rings that screw straight onto the action. up is how high the tube sits over the barrel's middle
def rings(out):
    up, parts = 38.0, []
    screws = []
    for x0, top in ((516, 15.4), (400, 11.5)):
        b = Block((x0 - 14, top - 4, -25), (x0 + 14, up + 23, 25), 0.42)
        r = np.hypot(b.y - up, b.z)
        band = both(r - 18.9, np.abs(b.x - x0) - 8.0, 0.8)
        ears = both(np.maximum(np.abs(b.y - up) - 5.0, np.abs(b.z) - 22.6), np.abs(b.x - x0) - 8.0, 1.6)
        leg = both(np.maximum(np.abs(b.z) - np.interp(b.y, [top, top + 6, up - 6], [11.5, 9.5, 14.0]), b.y - up), np.abs(b.x - x0) - np.interp(b.y, [top, top + 4, up], [11.5, 8.5, 8.0]), 1.0)
        f = join(join(band, ears, 1.5), leg, 2.0)
        # it sits on the round, flat topped action
        f = np.maximum(f, top - b.y)
        f = cut(f, r - 15.05, 0.3)
        f = cut(f, np.maximum(np.abs(b.y - up) - 0.35, 15 - r), 0.1)
        for sx in (1, -1):
            for sz in (1, -1):
                hole = np.hypot(b.x - x0 - sx * 4.5, b.z - sz * 20.0)
                f = cut(f, np.maximum(hole - 1.9, up + 3.4 - b.y), 0.2)
        parts.append(skin(b, f, 16000))
        for sx in (1, -1):
            for sz in (1, -1):
                b2 = Block((x0 + sx * 4.5 - 2.4, up + 2, sz * 20 - 2.4), (x0 + sx * 4.5 + 2.4, up + 5.4, sz * 20 + 2.4), 0.2)
                h, a = np.hypot(b2.x - x0 - sx * 4.5, b2.z - sz * 20), np.arctan2(b2.z - sz * 20, b2.x - x0 - sx * 4.5)
                head = both(h - 1.75, np.abs(b2.y - up - 3.4) - 1.1, 0.2)
                screws.append(skin(b2, cut(head, np.maximum(h - 0.85 - 0.14 * np.cos(6 * a), up + 3.6 - b2.y), 0.1), 700, 0.3))
    write(f"{out}/rings-model70.glb", {"rings": glue(*parts), "screws": glue(*screws)})


# arken ep5 5-25x56 gen 2: 396 mm long on a 34 mm tube, with its two rings. sits 31.4 mm over a rail
def ep5(out):
    up = 31.4
    prof = [(-196, 21.6), (-194, 22.6), (-184, 22.6), (-183.6, 21.8), (-124, 21.8), (-120, 21.2), (-119.6, 20.4), (-116, 20.4), (-72, 20.6), (-68, 17.0), (64, 17.0), (72, 17.4), (128, 30.6), (136, 31.6), (199, 31.9), (200, 31.4)]
    b = Block((-198, -34, -34), (202, 34, 34), 0.62)
    r = np.hypot(b.y, b.z)
    f = both(r - np.interp(b.x, *np.array(prof).T), np.abs(b.x - 2) - 198, 0.6) * 0.95
    f = cut(f, np.maximum(r - 29.0, 184 - b.x), 0.4)
    f = cut(f, np.maximum(r - 19.6, b.x + 188), 0.4)
    # shallow rings turned into the front and the back
    for x0, r0 in ((190, 31.9), (182, 31.8), (-128, 21.8), (-133, 21.8)):
        f = cut(f, np.maximum(np.abs(b.x - x0) - 0.7, r0 - 0.8 - r), 0.2)
    # the round block in the middle that the dials grow out of
    n = 3.4
    sad = ((np.abs(b.y) / 21.0) ** n + (np.abs(b.z) / 21.4) ** n) ** (1 / n)
    f = join(f, both((sad - 1) * 20, np.abs(b.x) - 21, 4), 5)
    parts = {"tube": [skin(b, f, 110000)], "knobs": [], "marks": [], "rings": [], "screws": []}
    # zoom ring with blocky grips
    b = Block((-120, -26, -26), (-70, 26, 26), 0.5)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 22.6, np.maximum(-117 - b.x, b.x + 93), 1.0)
    f = cut(f, np.maximum(np.maximum(np.abs((a / (2 * np.pi) * 26) % 1 - 0.5) * 5.4 - 0.9, 21.4 - r), np.abs(b.x + 105) - 9.4), 0.4)
    f = np.minimum(f, both(r - 21.6, np.maximum(-94 - b.x, b.x + 73.4), 0.6))
    f = both(f, 19.6 - r, 0.3)
    parts["knobs"].append(skin(b, f, 34000))

    # one dial: where its middle line runs, how far out it starts and ends, how wide, how many grips
    def dial(axis, way, low, high, wide, split):
        side = wide + 3
        lows, highs = ((-side, low, -side), (side, high + 2, side)) if axis == "y" else ((-side, -side, low if way > 0 else -high - 2), (side, side, high + 2 if way > 0 else -low))
        b = Block(lows, highs, 0.42)
        t, q = (b.y, b.z) if axis == "y" else (b.z * way, b.y)
        r, a = np.hypot(b.x, q), np.arctan2(b.x, q)
        skirt = both(r - wide + 1.0, np.maximum(low - t, t - split), 0.6)
        cap = both(r - wide, np.maximum(split - t, t - high), 1.4)
        teeth = np.maximum(np.maximum(np.abs((a / (2 * np.pi) * 20) % 1 - 0.5) * wide * 0.314 - 1.1, wide - 1.5 - r), np.abs(t - (split + high) / 2) - (high - split) / 2 + 1.6)
        cap = cut(cap, teeth, 0.4)
        cap = cut(cap, np.maximum(np.abs(t - (split + high) / 2) - 0.8, wide - 1.5 - r), 0.3)
        cap = cut(cap, np.maximum(np.abs(r - wide + 4.4) - 0.4, high - 0.6 - t), 0.2)
        parts["knobs"].append(skin(b, np.minimum(skirt, cap), 32000))

    dial("y", 1, 17, 50, 18.6, 34)
    dial("z", 1, 17, 49, 17.6, 34)
    dial("z", -1, 17, 38, 18.2, 27)
    dial("z", -1, 38, 50, 14.6, 41)
    # lines and numbers around the top dial, and the zoom numbers
    b = Block((-19, 20, -19), (19, 34, 19), 0.24)
    art = Art((-58, 0), (58, 13), 18)
    deg = np.pi / 180 * 17.7
    for k in range(100):
        at = (k - 50) * 3.6 * deg
        art.line([(at, 0.6), (at, 0.6 + (3.4 if k % 10 == 0 else 2.6 if k % 5 == 0 else 1.7))], 0.28)
    for k in range(10):
        art.words(str((k + 5) % 10), ((k - 5) * 36 * deg + 0.01, 7.6), 4.0, "Arial Bold.ttf")
    parts["marks"].append(skin(b, wrapped(b, art, art.sheet(0.03), 17.68, 0.10, 20.6, "y"), 16000, 0.2))
    b = Block((-93.6, -24, -24), (-73, 24, 24), 0.28)
    art = Art((-72, 0), (72, 20), 16)
    deg = np.pi / 180 * 21.6
    for word, at in (("5", -62), ("6", -46), ("8", -24), ("10", -4), ("12", 14), ("16", 40), ("20", 62), ("25", 84)):
        art.line([(at * deg, 15.4), (at * deg, 18.6)], 0.4)
        art.words(word, (at * deg, 10.6), 4.2, "Arial Bold.ttf")
    parts["marks"].append(skin(b, wrapped(b, art, art.sheet(0.04), 21.68, 0.10, -93.4), 9000, 0.2))
    # glass at both ends
    b = Block((180, -30, -30), (193, 30, 30), 0.55)
    front = both(np.sqrt((b.x - 40) ** 2 + b.y ** 2 + b.z ** 2) - 149, np.maximum(np.hypot(b.y, b.z) - 29.0, 181.6 - b.x), 0.2)
    c = Block((-191, -20, -20), (-183, 20, 20), 0.45)
    rear = both(np.sqrt((c.x + 90) ** 2 + c.y ** 2 + c.z ** 2) - 99, np.maximum(np.hypot(c.y, c.z) - 19.5, c.x + 184), 0.2)
    parts["glass"] = [skin(b, front, 6000), skin(c, rear, 4000)]

    # two wide rings, split across the middle, with a clamp and a big nut on the left
    for x0 in (44, -47):
        b = Block((x0 - 12, -up - 7, -26), (x0 + 12, 23, 26), 0.5)
        r, az = np.hypot(b.y, b.z), np.abs(b.z)
        f = join(both(r - 20.6, np.abs(b.x - x0) - 10.4, 0.8), both(both(np.abs(b.y) - 6.4, az - 24.6, 1), np.abs(b.x - x0) - 10.4, 0.8), 2)
        foot = both(both(np.maximum(b.y, -up - 4.6 - b.y), az - np.interp(b.y, [-up - 5, -up - 3, -up + 1, -up + 5, -16, 0], [12.4, 14.0, 14.0, 12.6, 14.6, 18]), 0.8), np.abs(b.x - x0) - 10.4, 0.8)
        f = join(f, foot, 3)
        f = cut(f, r - 17.05, 0.2)
        f = cut(f, np.maximum(np.abs(b.y) - 0.35, 17 - r), 0.1)
        # room for the rail
        f = cut(f, np.maximum(b.y + up, az - np.interp(b.y + up, [-6.4, -5.2, -2.6, 0], [8.0, 10.6, 10.6, 8.6])), 0.2)
        for sx in (1, -1):
            for sz in (1, -1):
                f = cut(f, np.maximum(np.hypot(b.x - x0 - sx * 5.6, b.z - sz * 21.0) - 2.2, 4.0 - b.y), 0.2)
                d = Block((x0 + sx * 5.6 - 2.8, 2.6, sz * 21 - 2.8), (x0 + sx * 5.6 + 2.8, 6.4, sz * 21 + 2.8), 0.3)
                h, a = np.hypot(d.x - x0 - sx * 5.6, d.z - sz * 21), np.arctan2(d.z - sz * 21, d.x - x0 - sx * 5.6)
                parts["screws"].append(skin(d, cut(both(h - 2.05, np.abs(d.y - 4.4) - 1.2, 0.2), np.maximum(h - 1.0 - 0.16 * np.cos(6 * a), 4.6 - d.y), 0.1), 700, 0.3))
        parts["rings"].append(skin(b, f, 24000))
        b = Block((x0 - 7, -up - 9, -23), (x0 + 7, -up + 8, -12), 0.4)
        six = np.maximum.reduce([np.abs((b.x - x0) * np.cos(t) + (b.y + up + 1) * np.sin(t)) for t in (0, np.pi / 3, 2 * np.pi / 3)])
        parts["rings"].append(skin(b, both(six - 6, np.abs(b.z + 17) - 3.6, 0.6), 3000))
    write(f"{out}/ep5.glb", {k: glue(*v) for k, v in parts.items()})


OPTICS = {"ep5": ep5, "vx3hd": vx3hd, "rings-model70": rings}

if __name__ == "__main__":
    for name in sys.argv[2:] or OPTICS:
        OPTICS[name](sys.argv[1])
