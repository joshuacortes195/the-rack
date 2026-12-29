# scopes and what holds them. x runs from the eye to the target, zero in the middle of the tube right under the dial
import sys

import numpy as np

from paint import Art
from plain import glue, skin, write
from solid import Block, both, cut, join


# a pattern wrapped round a tube: ink is a drawing with degrees across and x along
def wrapped(b, art, ink, radius, tall, x0, axis="x"):
    if axis == "x":
        r, a, along = np.hypot(b.y, b.z), np.degrees(np.arctan2(b.z, b.y)), b.x - x0
    else:
        r, a, along = np.hypot(b.x, b.z), np.degrees(np.arctan2(b.x, b.z)), b.y - x0
    r, a, along = np.broadcast_arrays(r, a, along)
    on = art.read(ink, a * np.pi / 180 * radius, along)
    return np.maximum((0.5 - on) * 0.6, np.abs(r - radius) - tall)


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
    parts["marks"].append(skin(b, wrapped(b, art, art.sheet(0.03), 17.68, 0.16, 20.6, "y"), 16000, 0.2))
    b = Block((-93.6, -24, -24), (-73, 24, 24), 0.28)
    art = Art((-72, 0), (72, 20), 16)
    deg = np.pi / 180 * 21.6
    for word, at in (("5", -62), ("6", -46), ("8", -24), ("10", -4), ("12", 14), ("16", 40), ("20", 62), ("25", 83)):
        art.line([(at * deg, 15.4), (at * deg, 18.6)], 0.4)
        art.words(word, (at * deg, 10.6), 4.2, "Arial Bold.ttf")
    parts["marks"].append(skin(b, wrapped(b, art, art.sheet(0.04), 21.8, 0.28, -93.4), 9000, 0.2))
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


OPTICS = {"ep5": ep5}

if __name__ == "__main__":
    for name in sys.argv[2:] or OPTICS:
        OPTICS[name](sys.argv[1])
