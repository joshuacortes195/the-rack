# compound bows. x runs from the front to the string, y up, z out to the side. zero is halfway between the axles
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded

HERE = os.path.dirname(os.path.abspath(__file__))


# a measured side view as a distance field you can read anywhere
class Traced(Sheet):
    def __init__(self, name, low, high, step=0.16):
        super().__init__(low, high, step)
        loops = json.load(open(f"{HERE}/outlines/{name}.json"))["loops"]
        w, h = self.shape
        # loops inside loops are holes, so every loop flips what's under it
        on = np.zeros((h, w), bool)
        for loop in loops:
            p = (np.asarray(loop) - self.low) / step
            im = Image.new("1", (w, h))
            ImageDraw.Draw(im).polygon([tuple(q) for q in p], fill=1)
            on ^= np.asarray(im)
        self.field = self.far(on.T)

    def far(self, on):
        d = np.where(on, -ndimage.distance_transform_edt(on), ndimage.distance_transform_edt(~on)) * self.step
        return ndimage.gaussian_filter(d.astype(np.float32), 0.6 / self.step)


# a flat shape with thickness: flat is its outline, z0 and z1 its two sides, soft the edge
def plate(b, flat, z0, z1, soft):
    return both(flat[:, :, None], np.maximum(z0 - b.z, b.z - z1), soft)


def flat_of(b, sheet, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return sheet.read(field, x, y)


def title36(out):
    AXLE, STRING = 457.2, 59.5
    t = Traced("title36", (-240, -520), (80, 520))
    parts = {}

    # riser: the whole outline between the limb cups, without the rods, the grip, the weight and the damper
    b = Block((-212, -384, -26), (-92, 384, 18), 0.62)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    f = flat_of(b, t, t.field)
    lim = t.outline(np.array([(-203, 296), (-203, 333), (-172, 343), (-165, 374), (-117, 384), (-108, 330), (-108, 60), (-101, 40), (-101, -30), (-106, -36), (-106, -150), (-104, -160), (-104, -180), (-108, -190),
                              (-108, -330), (-117, -384), (-165, -374), (-180, -352), (-187, -330), (-188, -304), (-214, -300), (-214, -262), (-150, -150), (-160, 0)]))
    f = both(f, t.read(lim, x, y), 0.4)
    # the arm that holds the front damper
    f = np.minimum(f, seg(x, y, (-196, -258), (-207, -280)) - 4.5)
    # behind the grip it's just a flat spine
    f = np.where((y < -26) & (y > -142), np.maximum(f, x + 116), f)
    # the window where the arrow sits is moved over to one side
    side = -8.0 * ramp(-18, 14, y) * ramp(330, 290, y)
    half = 10.5 + 2.5 * ramp(150, 330, np.abs(y))
    slab = both(f[:, :, None], np.abs(b.z - side[:, :, None]) - half[:, :, None], 1.7)
    # a round pad for the damper at each end, and the mount for the front one
    for at in ((-150, 349), (-150, -349)):
        slab = join(slab, both(np.hypot(b.x - at[0], b.y - at[1]) - 17, np.abs(b.z) - 12.5, 1.2), 1.0)
        slab = cut(slab, both(np.hypot(b.x - at[0], b.y - at[1]) - 12.6, 9.0 - np.abs(b.z), 0.3), 0.4)
    parts["riser"] = skin(b, slab, 80000, 0.8)

    # rubber dampers sit in those pads, and a bigger one hangs off the front
    def puck(at, r, h):
        b = Block((at[0] - r - 2, at[1] - r - 2, -h - 2), (at[0] + r + 2, at[1] + r + 2, h + 2), 0.4)
        d = np.hypot(b.x - at[0], b.y - at[1])
        f = both(d - r, np.abs(b.z) - h, 1.2)
        f = cut(f, both(np.abs(d - r * 0.66) - r * 0.07, h - 1.2 - np.abs(b.z), 0.2), 0.3)
        return skin(b, cut(f, both(d - r * 0.42, h - 1.6 - np.abs(b.z), 0.2), 0.5), 5000)
    front = puck((-212.5, -290), 15.5, 13)
    parts["rubber"] = glue(puck((-150, 349), 12.2, 12.4), puck((-150, -349), 12.2, 12.4), front)

    # the brass weight with its grooves
    s = Sheet((-224, -360), (-172, -290), 0.15)
    block = s.outline(rounded([(-217, -308), (-193, -299), (-189, -313), (-187, -328), (-179, -345), (-184, -352.5), (-203, -344), (-201, -336)], [2, 1.5, 3, 6, 2, 2, 2, 2]))
    b = Block((-222, -356, -14), (-174, -294, 14), 0.4)
    f = flat_of(b, s, block)
    groove = np.abs(((b.y + 0.36 * b.x) / 4.6) % 1 - 0.5) * 4.6
    w = plate(b, f, -11, 11, 1.2)
    w = cut(w, np.maximum(groove - 0.55, 10.4 - np.abs(b.z)), 0.3)
    parts["brass"] = skin(b, w, 9000)

    # the grip: two rubbery sides over the spine
    b = Block((-150, -150, -19), (-84, -18, 19), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    s = Sheet((-155, -155), (-80, -15), 0.2)
    lim = s.outline(np.array([(-147, -24.5), (-80, -24.5), (-80, -143), (-128, -141), (-124, -130), (-124.5, -118), (-134, -80), (-143, -45)]))
    f = both(flat_of(b, t, t.field), s.read(lim, x, y), 0.8)
    thick = 13.6 + 1.2 * np.cos((y + 90) / 26.0) - 0.0009 * np.clip(x + 112, 0, None) ** 2 * 6
    g = both(f[:, :, None], np.abs(b.z) - thick[:, :, None], 6.0)
    badge = s.outline(rounded([(-119, -88), (-109, -90.5), (-101, -120), (-111, -119)], 1.5))
    g = cut(g, np.maximum(s.read(badge, x, y)[:, :, None], 12.6 - np.abs(b.z)), 0.4)
    parts["grip"] = skin(b, g, 26000)

    # one limb: a thin curved spring from the cup to the axle, forked by a slot at the tip. there are four of them
    line = curve([(-176, 379), (-150, 397), (-124, 413), (-100, 427), (-78, 439), (-52, 449.5), (-26, 456), (0, 458.5), (8, 459)], 140, closed=False)
    b = Block((-182, 370, 7), (14, 472, 31), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    near = np.full(x.shape, 1e9)
    for (ax, ay), (bx, by) in zip(line[:-1], line[1:]):
        dx, dy = bx - ax, by - ay
        u = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        near = np.minimum(near, np.hypot(x - ax - u * dx, y - ay - u * dy))
    f = near - (4.9 - 0.9 * ramp(-110, -40, x)) - 3.0 * ramp(-14, -2, x)
    limb = plate(b, f, 10.5, 28.0, 1.4)
    limb = cut(limb, np.hypot(b.x, b.y - AXLE) - 3.0, 0.3)
    up = skin(b, limb, 16000, 0.8)
    limbs = glue(up, mirror(up, 2))
    parts["limbs"] = glue(limbs, mirror(limbs, 1))

    # the cup that holds the limbs, with three slots along it
    s = Sheet((-200, 330), (-105, 425), 0.2)
    shape = s.outline(rounded([(-188, 352), (-190, 366), (-177, 385), (-146, 413), (-126, 415), (-117.5, 402), (-117.5, 384), (-142, 377), (-160, 372), (-170, 354)], [4, 5, 5, 5, 4, 4, 4, 8, 6, 6]))
    b = Block((-194, 346, -36), (-112, 420, 36), 0.6)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    f = s.read(shape, x, y)
    c = plate(b, f, -32.5, 32.5, 3.0)
    # it narrows toward the riser
    c = both(c, np.abs(b.z) - 32.5 + 10 * ramp(378, 350, b.y), 2.0)
    along, across = (b.x * 0.76 + b.y * 0.65), (-b.x * 0.65 + b.y * 0.76)
    for k in (-1, 0, 1):
        slot = np.maximum(np.maximum(np.abs(across - 389.5 - 6.2 * k) - 0.75, np.abs(along - 146) - 17), 31.6 - np.abs(b.z))
        c = cut(c, slot, 0.3)
    c = cut(c, np.maximum(np.maximum(near_field(b, line) - 5.4, np.abs(np.abs(b.z) - 19.25) - 9.2), -(b.x + 150)), 0.3)
    cup = skin(b, c, 14000)
    # the pivot bolt between the cup and the riser
    parts["cups"] = glue(cup, mirror(cup, 1))

    # cams: the measured outline with its spokes. where a limb hides it, the rim and the hub carry on by themselves
    b = Block((-70, 388, -13), (68, 522, 13), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    s = Sheet((-76, 380), (76, 526), 0.16)
    on = t.read(t.field, s.a, s.b) < 0
    # the outer edge alone: fill everything in, then drop the limbs
    whole = ndimage.binary_fill_holes(on)
    oval = np.asarray(curve([(-63, 462), (-58, 486), (-40, 508), (-16, 517.5), (6, 511), (24, 494), (42, 472), (57, 448), (62.5, 432), (61, 415), (48, 402), (28, 397.5), (4, 397.5), (-20, 405), (-42, 421), (-57, 441)], 300))
    edge = s.outline(oval)
    limb_here = (near_flat(s.a, s.b, line) < 9.5) | (near_flat(s.a, s.b + 13.0, line) < 9.5)
    spokes = on & ~(limb_here & (s.a < 0)) & (edge < 0)
    d = np.where(spokes, -ndimage.distance_transform_edt(spokes), ndimage.distance_transform_edt(~spokes)) * s.step
    d = ndimage.gaussian_filter(d.astype(np.float32), 2.4)
    e, d = s.read(edge, x, y), s.read(d, x, y)
    hub = np.hypot(b.x + 1, b.y - AXLE)
    # two spokes the limb hides in the picture
    arms = np.minimum(seg(x, y, (0, AXLE), (-61, 452)), seg(x, y, (0, AXLE), (-52, 431))) - 2.0
    web = plate(b, np.maximum(np.minimum(d, arms), e + 1), -3.2, 3.2, 0.8)
    rim = both(np.maximum(e, -e - 4.4)[:, :, None], np.abs(b.z) - 4.6, 0.7)
    # the groove the string runs in
    rim = cut(rim, np.hypot(e[:, :, None] * 1.0, b.z) - 2.0, 0.3)
    cam = join(web, rim, 1.2)
    rings = both(hub - 22.5, np.abs(b.z) - 7.0, 0.8)
    rings = cut(rings, np.maximum(np.abs(hub - 18.6) - 0.7, 5.8 - np.abs(b.z)), 0.3)
    rings = cut(rings, np.maximum(hub - 14.5, 5.6 - np.abs(b.z)), 0.5)
    rings = join(rings, both(hub - 6.5, np.abs(b.z) - 10.0, 0.6), 1.0)
    cam = join(cam, rings, 1.0)
    cam_mesh = skin(b, cam, 40000)
    parts["cams"] = glue(cam_mesh, mirror(cam_mesh, 1))
    # brass inserts in the heels
    s2 = Sheet((34, 412), (62, 456), 0.12)
    heel = s2.outline(rounded([(41, 451.5), (51, 451), (57.5, 440), (56, 425), (51, 417.5), (45, 421), (45.5, 434), (38.6, 441)], [2, 3, 5, 3, 2, 2, 4, 3]))
    b = Block((34, 412, -8), (62, 456, 8), 0.35)
    ins = skin(b, plate(b, flat_of(b, s2, heel), -5.4, 5.4, 0.8), 3500)
    parts["brass"] = glue(parts["brass"], ins, mirror(ins, 1))

    # axles, bolts and the roller at the end of the cable guard
    def pin(x0, y0, r, h, step=0.35):
        b = Block((x0 - r - 1, y0 - r - 1, -h - 1), (x0 + r + 1, y0 + r + 1, h + 1), step)
        d = np.hypot(b.x - x0, b.y - y0)
        f = both(d - r, np.abs(b.z) - h, 0.4)
        return skin(b, cut(f, np.maximum(d - r * 0.5, h - 1.5 - np.abs(b.z)), 0.2), 1800)
    parts["steel"] = glue(pin(0, AXLE, 3.2, 30.5), pin(0, -AXLE, 3.2, 30.5), pin(-38, 488, 3.0, 8.5), pin(-38, -488, 3.0, 8.5))
    guard = [(-113, 58.3, -8), (8, 0, -8)]
    stop = [(-108, -165.5, 0), (18, -165.5, 0)]
    parts["rods"] = glue(tube(np.linspace(guard[0], guard[1], 24), 4.4, 20), tube(np.linspace(stop[0], stop[1], 24), 4.6, 20))
    b = Block((-24, -20, -22), (32, 22, 14), 0.45)
    arm = rod(b.x, b.y, b.z, (-20, 13.5, -8), (12, -2, -8), 6.4, 7.6)
    wheel = both(np.hypot(b.x - 12, b.y + 3) - 11.5, np.abs(b.z) - 7.5, 1.0)
    wheel = cut(wheel, np.hypot(np.hypot(b.x - 12, b.y + 3) - 12.4, np.abs(b.z) - 3.6) - 2.6, 0.4)
    roller = skin(b, join(arm, wheel, 2.0), 7000)
    b = Block((10, -184, -13), (66, -147, 13), 0.45)
    fat = np.interp(b.x, [12, 20, 40, 46, 50, 61], [6.0, 7.5, 12.0, 12.0, 10.6, 10.6])
    end = both(np.hypot(b.y + 165.5, b.z) - fat, np.abs(b.x - 37) - 24, 1.4)
    parts["rubber"] = glue(parts["rubber"], roller, skin(b, end, 6000))

    # the string and the two cables
    long = lambda *p, n=30: np.vstack([np.linspace(p[i], p[i + 1], n) for i in range(len(p) - 1)])
    parts["strings"] = glue(
        tube(long((STRING, 432, 0), (STRING, -432, 0), n=60), 1.35),
        tube(long((-38, 487, 6), (12, 0, -4.4), (12, -350, 2), n=40), 1.2),
        tube(long((12, 350, 2), (12, 0, -11.6), (-38, -487, -6), n=40), 1.2),
        *[tube(long((4, sy * 350, 0), (sx, sy * 447, sz), n=8), 1.0) for sy in (1, -1) for sx, sz in ((-14, 11), (20, -11))])
    beads = []
    for sy in (1, -1):
        for at in (383, 351, 321):
            b = Block((STRING - 6, sy * at - 14, -6), (STRING + 6, sy * at + 14, 6), 0.35)
            d = np.hypot(b.x - STRING, b.z)
            beads.append(skin(b, both(d - 1.9 - 1.5 * ramp(8.5, 6.5, np.abs(b.y - sy * at)), np.abs(b.y - sy * at) - 12, 0.5), 1500))
        # the small link where a cable splits in two
        b = Block((-6, sy * 351 - 18, -6), (18, sy * 351 + 18, 6), 0.4)
        q = np.hypot(b.x - 6, np.maximum(np.abs(b.y - sy * 351) - 10, 0))
        beads.append(skin(b, plate(b, (np.abs(q - 3.8) - 1.6)[:, :, 0], -3.4, 3.4, 0.6), 1500))
    parts["servings"] = glue(*beads, tube(long((STRING, 40, 0), (STRING, -60, 0), n=20), 1.75))
    write(f"{out}/title36.glb", parts)


# how far spots are from a line of points, flat on the side view
def near_flat(x, y, line):
    near = np.full(np.broadcast(x, y).shape, 1e9, np.float32)
    for a, c in zip(line[:-1:4], line[4::4]):
        near = np.minimum(near, seg(x, y, a, c))
    return near


def near_field(b, line):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return near_flat(x, y, line)[:, :, None]


def seg(x, y, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    u = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(x - a[0] - u * dx, y - a[1] - u * dy)


BOWS = {"title36": title36}

if __name__ == "__main__":
    # a folder, then the names to carve. all of them without any
    for name in sys.argv[2:] or BOWS:
        BOWS[name](sys.argv[1])
