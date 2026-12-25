# wooden bows made from one piece. x runs from the front to the string, y up, z out to the side.
# x is zero at the string, y is zero at the shelf the arrow rests on
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, both, curve, cut, ramp
from wood import grain, shedua

FLAT = (np.eye(3) * 0.001, np.zeros(3))


# a smooth line through a few measured spots
def smooth(*spots):
    p = np.array(spots, float)
    line = PchipInterpolator(p[:, 0], p[:, 1])
    return lambda y: line(np.clip(y, p[0, 0], p[-1, 0]))


# soft noise over a whole block
bumps = lambda a, b, size: grain.read(*np.broadcast_arrays(a, b), size)


# one long layer of a limb. it follows the front of the bow, from depth a to depth b under it
def layer(ys, front, half, a, b, soft=0.35):
    d = np.gradient(front(ys), ys)
    n = np.stack([1 / np.hypot(1, d), -d / np.hypot(1, d)], 1)
    at = np.stack([front(ys), ys], 1)
    a, b, w = a(ys), b(ys), half(ys)
    e = np.minimum(soft, (b - a) * 0.45)
    # eight corners around, two for each soft edge
    ring = [(a + e, -w), (a, -w + e), (a, w - e), (a + e, w), (b - e, w), (b, w - e), (b, -w + e), (b - e, -w)]
    flat = [(0, -1), (-1, 0), (0, 1), (1, 0)]
    pos, nor, tri, base = [], [], [], 0
    m = len(ys)
    for k in range(8):
        (da, za), (db, zb) = ring[k], ring[(k + 1) % 8]
        # flat faces keep their own direction, the soft edges blend between the two next to them
        if k % 2:
            na = nb = flat[((k + 1) // 2) % 4]
        else:
            na, nb = flat[k // 2], flat[(k // 2 + 1) % 4]
        for dep, z, q in ((da, za, na), (db, zb, nb)):
            pos.append(np.column_stack([at + n * dep[:, None], np.broadcast_to(z, m)]))
            nor.append(np.column_stack([n * q[0], np.full(m, float(q[1]))]))
        i = np.arange(m - 1)
        p, r = base + i, base + m + i
        tri.append(np.concatenate([np.stack([p, r, p + 1], 1), np.stack([r, r + 1, p + 1], 1)]))
        base += 2 * m
    # caps at both ends
    for s, way in ((0, -1), (m - 1, 1)):
        pos.append(np.array([np.append(at[s] + n[s] * r[0][s], np.broadcast_to(r[1], m)[s]) for r in ring]))
        t = np.array([-n[s][1], n[s][0], 0]) * way
        nor.append(np.tile(t, (8, 1)))
        fan = np.array([(base, base + j, base + j + 1) for j in range(1, 7)])
        tri.append(fan)
        base += 8
    pos, nor, tri = np.concatenate(pos), np.concatenate(nor), np.concatenate(tri)
    # every triangle faces the way its corners say
    c = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    turn = (c * nor[tri].sum(axis=1)).sum(axis=1) < 0
    tri[turn] = tri[turn][:, ::-1]
    return {"pos": pos, "nor": nor, "tri": tri, "ao": np.ones(len(pos))}


# a string made of strands twisted together
def twisted(points, r, turn=9.0):
    p = np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    want = np.linspace(0, s[-1], int(s[-1] / 1.5))
    p = np.stack([np.interp(want, s, p[:, k]) for k in range(3)], 1)
    a = want / turn * 2 * np.pi
    return [tube(p + np.stack([np.cos(a + k), np.zeros(len(a)), np.sin(a + k)], 1) * r * 0.5, r * 0.56, 6) for k in (0, np.pi)]


# loops and string. nock is where the loops sit, touch where the string meets the limb, over how tall the tips are
def strung(front, deep, half, nock, touch, over, r=1.5):
    belly = lambda y: front(y) + deep(y)
    # up the middle of the limb once it touches, then around the nock
    up = [(belly(y) + r * 0.7, y, 0) for y in np.linspace(touch[1], nock[1] - 26, 12)] if touch[1] < nock[1] - 20 else []
    down = [(belly(y) + r * 0.7, y, 0) for y in np.linspace(nock[0] + 26, touch[0], 12)] if touch[0] > nock[0] + 20 else []
    # a spot on the limb: how far through it, sideways, and lifted off the surface
    def spot(y, through, z, lift):
        d = (float(front(y + 0.5)) - float(front(y - 0.5)))
        n = np.array([1, -d]) / np.hypot(1, d)
        q = np.array([float(front(y)), y]) + n * (float(deep(y)) * through + lift)
        return q[0], q[1], z
    ends = []
    for y, way in ((nock[0], 1), (nock[1], -1)):
        w = lambda u: float(half(y + way * u)) + r * 0.5
        # spreads out to both edges, over the sides, and meets again across the front
        go = [spot(y + way * u, 1, k * w(u), r * 0.8) for u, k in ((26, 0.04), (20, 0.25), (14, 0.55), (9, 0.85))] + [spot(y + way * 5, 0.9, w(5), r * 0.4), spot(y + way * 2, 0.45, w(2), 0), spot(y, 0, w(0), -over * 0.6), spot(y - way, 0, w(0) * 0.7, -over - r * 0.6), spot(y - way, 0, w(0) * 0.3, -over - r * 0.7)]
        ends.append(curve(np.array(go + [(p[0], p[1], -p[2]) for p in go[::-1]]), 60, closed=False))
    line = down + up
    first, last = ends[0][0], ends[1][0]
    middle = [(first[0], first[1], 0)] + line + [(last[0], last[1], 0)]
    middle.sort(key=lambda p: p[1])
    return middle, ends


def montana(out):
    # the front of the bow, how thick and how wide it is, each at a few heights. measured off a photo taken from an angle
    front = smooth((-768, -4), (-720, -23), (-680, -45), (-600, -91), (-520, -135), (-440, -170), (-360, -199), (-280, -219), (-200, -234), (-100, -246), (0, -249), (100, -246), (200, -234), (280, -219), (360, -199), (440, -170), (520, -135), (600, -91), (680, -45), (720, -23), (768, -4))
    thick = smooth((-768, 7), (-600, 8.4), (-440, 9.8), (-280, 12), (-180, 13.4), (180, 13.4), (280, 12), (440, 9.8), (600, 8.4), (768, 7))
    half = smooth((-768, 5.2), (-740, 6.6), (-600, 9.2), (-440, 11.4), (-280, 13.0), (-150, 13.6), (-90, 13), (0, 12.6), (140, 13.6), (280, 13.0), (440, 11.4), (600, 9.2), (740, 6.6), (768, 5.2))
    ys = np.linspace(-768, 768, 420)
    zero, g = (lambda y: np.zeros(len(y))), 1.4
    parts = {
        "face": glue(layer(ys, front, half, zero, lambda y: zero(y) + g), layer(ys, front, half, lambda y: thick(y) - g, thick)),
        "core": layer(ys, front, lambda y: half(y) - 0.05, lambda y: zero(y) + g, lambda y: thick(y) - g, 0.1),
    }
    # the riser is glued on behind the limb. it fades out both ways and has a window for the arrow
    back = smooth((-262, -207), (-230, -211), (-180, -210), (-130, -203), (-95, -200), (-70, -200.5), (-40, -203), (-15, -202), (0, -197), (12, -199), (60, -202), (110, -204), (160, -209), (205, -218))
    b = Block((-242, -262, -16), (-190, 206, 16), 0.6)
    y = b.y.ravel()
    lo, hi, w = (front(y) + thick(y) - 1.0), back(y), half(y)
    near = lambda v: v[None, :, None].astype(np.float32)
    f = both(np.maximum(near(lo) - b.x, b.x - near(hi)), np.abs(b.z) - near(w), 3.2)
    window = np.maximum(near(2.5 + 11.5 * ramp(96, 132, y)) - b.z, near(-(y - 1.0)))
    riser = cut(f, window, 1.2)
    parts["riserwood"] = skin(b, riser, 26000)
    # the leather grip wraps around everything, with a stitched seam down the front
    b = Block((-256, -104, -20), (-192, 2, 20), 0.5)
    y = b.y.ravel()
    lo, hi, w = front(y) - 1.6, back(y) + 1.6, half(y) + 1.6
    f = both(np.maximum(near(lo) - b.x, b.x - near(hi)), np.abs(b.z) - near(w), 10.5)
    f = both(f, np.abs(b.y + 49) - 48.5, 0.8)
    # the wrap has a soft pebbled look
    f = f + 0.16 * bumps(b.y + b.x * 0.7, b.z + b.x * 0.7, 3.0)
    stitch = np.maximum(np.abs(b.z) - 0.5, b.x + 235)
    f = cut(f, np.maximum(stitch, -f - 0.9), 0.4)
    parts["leather"] = skin(b, f, 24000)
    # rug on the shelf
    b = Block((-240, -1, 0), (-194, 5, 16), 0.4)
    parts["fur"] = skin(b, both(both(np.abs(b.x + 217.5) - 18.5, np.abs(b.z - 8) - 5.6, 3), np.abs(b.y - 1.8) - 1.6, 0.8), 2500)
    # pale tip overlays with a black end
    tips, ends = [], []
    for s in (1, -1):
        up = lambda a, z: layer(np.linspace(*sorted((s * a, s * z)), 30), lambda y: front(y) - 2.6 * ramp(706, 736, np.abs(y)), half, zero, lambda y: zero(y) + 2.9 * ramp(706, 736, np.abs(y)) + 0.1, 0.5)
        tips.append(up(708, 742))
        ends.append(up(742, 769))
    parts["pale"], parts["tips"] = glue(*tips), glue(*ends)
    middle, loops = strung(front, thick, half, (-752, 752), (-730, 730), 2.6)
    dark, light = twisted(middle, 1.5)
    parts["cord"], parts["flax"] = glue(dark, *[tube(np.array(e), 1.25, 8) for e in loops]), light
    middle = np.array(middle)
    parts["servings"] = tube(np.array([(np.interp(y, middle[:, 1], middle[:, 0]), y, 0) for y in np.linspace(-105, 100, 20)]), 1.9, 12)
    write(f"{out}/montana.glb", parts)


def grizzly(out):
    # recurved: the limbs bend back toward the front at the tips, so the string lies along them
    front = smooth((-692, -53), (-680, -42), (-660, -25.5), (-640, -14), (-600, -4.5), (-560, -8), (-520, -24), (-480, -48), (-440, -73), (-400, -101), (-360, -128), (-320, -152), (-280, -173), (-240, -192), (-200, -208), (-160, -222), (-120, -237), (-80, -250), (-40, -260), (0, -264),
                   (40, -260), (80, -250), (120, -237), (160, -222), (200, -208), (240, -192), (280, -173), (320, -152), (360, -128), (400, -101), (440, -73), (480, -48), (520, -24), (560, -8), (600, -4.5), (640, -14), (660, -25.5), (680, -42), (692, -53))
    thick = smooth((-692, 7), (-600, 6.8), (-440, 7.8), (-280, 9.6), (-200, 11), (200, 11), (280, 9.6), (440, 7.8), (600, 6.8), (692, 7))
    half = smooth((-692, 3.2), (-684, 6.4), (-660, 11), (-620, 15.4), (-560, 17), (-200, 17.4), (-130, 16.6), (-80, 14.5), (-40, 12), (-14, 15), (0, 19), (60, 19), (120, 18), (200, 17.4), (560, 17), (620, 15.4), (660, 11), (684, 6.4), (692, 3.2))
    ys = np.linspace(-692, 692, 460)
    zero, g = (lambda y: np.zeros(len(y))), 1.3
    # the front layer is cut away with the window
    parts = {}
    side = lambda y: 2.5 + 16.5 * ramp(100, 124, y)
    # below the shelf the front is whittled down to a ridge so fingers fit around it
    ridge = lambda y: 3.5 + 14.5 * ramp(-20, -135, y)

    def clip(p):
        # pushes the edge of a layer in to where the window is
        q = p["pos"]
        q[:, 2] = np.minimum(q[:, 2], np.where(q[:, 1] > 0.5, side(q[:, 1]), ridge(q[:, 1])))
        return p
    ys = np.sort(np.concatenate([ys, [0.4, 0.6, 101, 104, 107, 110, 113, 116, 119, 122]]))
    parts["face"] = glue(clip(layer(ys, front, half, zero, lambda y: zero(y) + g)), clip(layer(ys, front, half, lambda y: thick(y) - g, thick)))
    parts["core"] = clip(layer(ys, front, lambda y: half(y) - 0.05, lambda y: zero(y) + g, lambda y: thick(y) - g, 0.1))
    # the riser: a pistol grip under a wide shelf, fading into both limbs
    back = smooth((-282, -161), (-255, -171), (-200, -185), (-160, -188), (-115, -187.5), (-85, -189), (-62, -198), (-42, -207), (-24, -205), (-10, -197), (0, -191), (10, -192), (60, -195), (102, -196), (116, -190), (160, -191), (200, -190), (235, -181), (262, -170))
    deep = lambda y: front(y) + thick(y)

    def wood(b):
        y = b.y.ravel()
        near = lambda v: v[None, :, None].astype(np.float32)
        lo, hi, w = deep(y) - 1.0, back(y), half(y)
        # the back edge is rounder where the hand goes
        r = near(4 + 6.5 * ramp(-125, -70, y) * ramp(4, -16, y))
        q = np.maximum(near(lo) - b.x, b.x - near(hi))
        e = np.abs(b.z) - near(w)
        u, v = np.maximum(b.x - near(hi) + r, 0), np.maximum(e + r, 0)
        f = np.maximum(np.maximum(np.hypot(u, v) - r, near(lo) - b.x), np.minimum(np.maximum(q, e), 0) - 0.01)
        # the wood rounds down to the ridge
        k = near(14 * ramp(-135, -45, y) * (y < 1))
        f = both(f, (near(ridge(y)) * -1 + b.z - 1.5 * (b.x - near(lo) - 1.5)) * 0.55 - np.where(k > 0, 0, 99), 4.0)
        window = np.maximum(near(side(y)) - b.z, near(-(y - 0.5)))
        return cut(f, window, 1.6)

    def look(p, n, side_):
        x, y, z = p.T
        c, pore = shedua(y, z, x + 240)
        count = len(p)
        rough = 0.24 + 0.03 * grain.read(y, x + z, 3.0)
        return {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": rough.astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.012 * pore).astype(np.float32)}
    b = Block((-262, -284, -21), (-156, 264, 21), 0.62)
    part = bake(b, wood(b).astype(np.float32), look, 34000, 2048, front=(0.8, 0.9, 1.25))
    part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
    print("riser", save(f"{out}/grizzly-riser.glb", {"riser": part}, FLAT) // 1024, "KB")
    # a black pad on the window and a tan rug on the shelf
    b = Block((-250, 0, 0), (-198, 40, 6), 0.35)
    pad = both(both(np.abs(b.x + 224) - 17, np.abs(b.y - 18.5) - 15, 4), np.abs(b.z - 3.0) - 1.3, 0.5)
    parts["pad"] = skin(b, pad, 2500)
    b = Block((-256, -2, 1), (-190, 6, 22), 0.4)
    rug = both(both(np.abs(b.x + 223) - 27, np.abs(b.z - 11.6) - 7.2, 3), np.abs(b.y - 2.0) - 1.7, 0.8)
    parts["fur"] = skin(b, rug + 0.25 * bumps(b.x, b.z, 1.6), 5000)
    # black tips with a thin pale line under them
    ends, pale = [], []
    for s in (1, -1):
        span = lambda a, z: np.linspace(*sorted((s * a, s * z)), 24)
        rise = lambda y: ramp(664, 676, np.abs(y))
        pale.append(layer(span(664, 693), lambda y: front(y) - 1.0 * rise(y), half, zero, lambda y: zero(y) + 1.0 * rise(y) + 0.1, 0.3))
        ends.append(layer(span(666, 694), lambda y: front(y) - 3.6 * rise(y), half, zero, lambda y: zero(y) + 2.6 * rise(y) + 0.1, 0.5))
    parts["pale"], parts["tips"] = glue(*pale), glue(*ends)
    middle, loops = strung(front, thick, half, (-678, 678), (-552, 552), 3.6)
    dark, light = twisted(middle, 1.5)
    parts["cord"], parts["flax"] = glue(dark, *[tube(np.array(e), 1.25, 8) for e in loops]), light
    middle = np.array(middle)
    parts["servings"] = tube(np.array([(np.interp(y, middle[:, 1], middle[:, 0]), y, 0) for y in np.linspace(-105, 95, 20)]), 1.9, 12)
    write(f"{out}/grizzly.glb", parts)


BOWS = {"montana": montana, "grizzly": grizzly}

if __name__ == "__main__":
    # a folder, then the names to carve. all of them without any
    for name in sys.argv[2:] or BOWS:
        BOWS[name](sys.argv[1])
