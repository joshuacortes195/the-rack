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


OPTICS = {"vx3hd": vx3hd, "rings-model70": rings}

if __name__ == "__main__":
    for name in sys.argv[2:] or OPTICS:
        OPTICS[name](sys.argv[1])
