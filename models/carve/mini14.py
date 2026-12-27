# a ruger mini-14 ranch rifle in hardwood. x runs from the butt to the muzzle, y up, z toward the right hand side. the barrel's middle is close to zero
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import loaf, screw, slab, smooth, swap
from wood import birch, grain

FLAT = (np.eye(3) * 0.001, np.zeros(3))
AXIS = -0.7

# the wood: top edge, bottom edge and half width
top = smooth((-2, -44), (5, -41.6), (20, -40.2), (100, -35.8), (200, -30), (236, -27.9), (247, -28), (255, -30), (265, -34.2), (278, -36.8), (290, -35.7), (300, -33), (315, -27), (330, -20.6), (340, -17), (350, -16), (356, -16), (640, -16), (646, -14), (655, -9.2), (662, -8.6), (744, -8.4))
low = smooth((-2, -174), (8, -171), (22, -166), (50, -156), (100, -138.5), (150, -120.3), (200, -102), (210, -99.2), (220, -98.2), (232, -99.4), (250, -105.4), (262, -108.2), (274, -109), (276.4, -107), (281, -98), (290, -86), (300, -77.2), (315, -69.4), (330, -65), (342, -63.2), (360, -62.3), (400, -61.8), (440, -60.4), (480, -59.3), (490, -57.4), (500, -54.6), (515, -51.8), (530, -50), (560, -46.6), (600, -44.7), (640, -44.1), (744, -43))
wide = smooth((-2, 18.6), (14, 20.4), (100, 19.8), (200, 17.8), (240, 16.8), (285, 16.6), (315, 18.4), (345, 21.4), (380, 23), (480, 23.4), (560, 22.8), (650, 21.6), (744, 20.4))
share = smooth((0, 0.5), (258, 0.46), (320, 0.44), (360, 0.3), (744, 0.2))
up = smooth((0, 2.2), (240, 2.1), (320, 2.3), (356, 4.5), (744, 7))
down = smooth((0, 2.5), (220, 2.2), (268, 2.7), (330, 2.5), (380, 3.0), (480, 3.0), (744, 2.5))
rear = smooth((-174, 9.6), (-168, 7.6), (-155, 5.6), (-140, 4.9), (-100, 2.9), (-60, 1.0), (-50, 1.0), (-44, 3.2), (-40, 6))
pad = smooth((-168, 23), (-150, 20.6), (-130, 19), (-100, 17.2), (-70, 16), (-50, 16), (-40, 17.4))
thick = smooth((744, 11), (768, 9.7), (780, 8.8), (795, 7.9), (815, 7.6), (870, 7.7), (944, 8.0), (965, 8.0))


def wood(b):
    f = loaf(b, top, low, wide, share, up, down)
    f = both(f, rear(b.y) - b.x, 3.0)
    f = both(f, b.x - 743.2, 0.5)
    # flat along the top where the metal sits in it, with room for the action
    f = both(f, np.minimum(b.y + np.where(b.x < 642, 19.4, 9.0), b.x - 349.4), 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs(b.z) - 13.6, -33 - b.y), 353 - b.x), 0.6)
    # and for the magazine
    return cut(f, both(np.abs(b.x - 470) - 34, np.abs(b.z) - 12.4, 2), 0.6)


# the top of the cover over the barrel
def cover(b):
    hi = lambda x: 13.5 - 1.0 * ramp(540, 650, x)
    base = loaf(b, hi, lambda x: -60 + 0 * x, lambda x: 20.6 - 0.4 * ramp(650, 742, x), lambda x: (hi(x) + 0.5) / (hi(x) + 60), lambda x: 2.15 + 0 * x, lambda x: 12 + 0 * x)
    # the right side carries a wide, square shouldered box over the rod
    box = loaf(b, hi, lambda x: -60 + 0 * x, lambda x: 25.2 + 0 * x, lambda x: (hi(x) + 3) / (hi(x) + 60), lambda x: 1.5 + 0 * x, lambda x: 14 + 0 * x)
    box = both(both(box, -2 - b.z, 0.5), (b.x - 647 + 0.55 * (b.z - 16) + 0.25 * (b.y + 10)) * 0.85, 1.4)
    return join(base, box, 2.0)


def mini14(out):
    def look(p, n, side):
        x, y, z = p.T
        c, pore = birch(x, y, z, (0.250, 0.100, 0.042))
        # short bright flecks, the way beech shows them on its flat side
        spot = ramp(0.9, 1.7, grain.read(x + 0.02 * (y + 60) ** 2, y, 0.8, 3.4)) * ramp(-0.3, 0.8, grain.read(x, y, 26, 15)) * np.clip(np.abs(n[:, 2]) * 1.4 - 0.4, 0, 1)
        c = c * (1 + 0.6 * spot)[:, None]
        # fine dark streaks along the grain
        c = c * (1 - 0.3 * ramp(0.5, 1.7, grain.read(x, y + 0.6 * z, 6.5, 0.45)))[:, None]
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.44 + 0.03 * grain.read(x, y + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.014 * pore).astype(np.float32)}
        # the rubber pad
        edge = np.where(x < 60, pad(y) - x, -9)
        swap(paint, edge / 0.15, (0.021, 0.022, 0.023), 0.74)
        for joint in (np.abs(edge), np.abs(edge - 4.4)):
            groove = np.clip(1 - joint / 0.28, 0, 1)
            paint["height"] -= 0.13 * groove
            paint["color"] *= (1 - 0.55 * groove)[:, None]
        # two screw holes in the pad
        for at in (-58, -154):
            hole = (x < 12) * np.clip((2.4 - np.hypot(y - at, z)) / 0.3, 0, 1)
            swap(paint, hole, (0.003, 0.003, 0.003), 0.9)
        return paint
    parts = {}
    for name, lo, hi, a, z in (("butt", (-2, -176), (392, -14), -9e9, 372), ("fore", (354, -66), (746, -6), 372, 9e9)):
        b = Block((lo[0], lo[1], -26), (hi[0], hi[1], 26), 0.66)
        part = bake(b, wood(b).astype(np.float32), look, 32000, 2048, front=(0.8, 0.9, 1.25), keep=lambda c, a=a, z=z: (c[:, :, 0].max(axis=1) >= a) & (c[:, :, 0].min(axis=1) <= z))
        part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
        parts[name] = part
    print("stock", save(f"{out}/mini14-stock.glb", parts, FLAT) // 1024, "KB")

    m = {}
    s = Sheet((330, -145), (660, 30), 0.15)
    e = Sheet((736, -56), (972, 30), 0.12)

    # barrel, the sleeve for the front sight and the stepped tip
    xs = np.linspace(640, 948, 90)
    b = Block((938, -12, -12), (968, 11, 12), 0.3)
    r = np.hypot(b.y - AXIS, b.z)
    tip = join(both(r - 9.0, np.abs(b.x - 952.4) - 10, 0.6), both(r - 6.6, b.x - 965.0, 1.4), 0.3)
    m["barrel"] = glue(tube(np.array([(x, AXIS, 0) for x in xs]), thick(xs), 72), skin(b, cut(tip, r - 3.3, 0.9), 10000))
    m["bore"] = tube(np.array([(953, AXIS, 0), (959, AXIS, 0)]), 3.4, 24)

    # front sight: a post between two ears that lean out
    ear = e.outline(rounded([(946, 8), (945, 20.4), (950.4, 25), (954, 26), (958.4, 24.2), (962.4, 22), (962, 8)], [0.3, 2, 3, 2, 3, 2, 0.3]))
    foot = e.outline(rounded([(944.6, 5), (947, 11.8), (961.6, 12.2), (962, 5)], [0.3, 1, 1, 0.3]))
    post = e.outline(rounded([(949.6, 9), (952, 22.6), (957.6, 22.6), (958.4, 9)], [0.3, 0.8, 0.8, 0.3]))
    b = Block((943, 3, -12), (965, 28, 12), 0.3)
    lean = np.abs(np.abs(b.z) - 5.4 - 0.022 * np.maximum(b.y - 12, 0) ** 2) - 0.95
    f = both(slab(b, e, ear, -99, 99, 0.3), np.maximum(lean, 10 - b.y) * 0.9, 0.5)
    f = join(f, slab(b, e, foot, -6.6, 6.6, 0.8), 1.0)
    f = np.minimum(f, slab(b, e, post, -1.0, 1.0, 0.3))
    boss = both(np.maximum(np.abs(b.x - 955) - 3.3, np.abs(b.y - 6) - 3.1), np.abs(b.z) - 9.0, 0.5)
    f = cut(join(f, boss, 0.5), np.maximum(np.hypot(b.x - 955, b.y - 6) - 1.1, 7.6 - np.abs(b.z)), 0.2)
    m["sights"] = [skin(b, f, 13000)]

    # the collar around the barrel, split in two halves with screws, and the arm that hangs from it
    b = Block((741, -47, -23), (772, 14, 23), 0.42)
    face = loaf(b, lambda x: 11.4 + 0 * x, lambda x: -43.4 + 0 * x, lambda x: 20.2 + 0 * x, lambda x: 0.32 + 0 * x, lambda x: 2.1 + 0 * x, lambda x: 2.6 + 0 * x)
    f = both(face, np.maximum(743.6 - b.x, b.x - 750.4 - 1.2 * ramp(-2, 6, b.y)), 0.7)
    r = np.hypot(b.y - AXIS, b.z)
    upper = both(join(r - 10.6, both(np.abs(b.z) - 15.4, np.abs(b.y + 1.2) - 2.9, 0.8), 2.0), np.maximum(748 - b.x, b.x - 768.6), 0.7)
    lower = both(both(np.abs(b.z) - 15.4, np.abs(b.y + 8.4) - 3.4, 1.2), np.maximum(748 - b.x, b.x - 768.6), 0.7)
    shape = e.outline(rounded([(748, -9), (768, -9), (768, -20), (762.4, -25.4), (760, -32), (759.4, -40), (748, -40)], [0.4, 0.4, 1.4, 5, 5, 2, 0.4]))
    arm = slab(b, e, shape, -7.4, 7.4, 1.4)
    f = join(join(f, upper, 0.8), join(lower, arm, 1.6), 0.8)
    f = cut(f, np.maximum(np.abs(b.y + 4.7) - 0.42, 750.6 - b.x), 0.1)
    for at in (755.6, 764):
        f = cut(f, np.maximum(np.hypot(b.x - at, np.abs(b.z) - 12.7) - 1.9, 0.4 - b.y), 0.3)
    m["band"] = skin(b, cut(f, r - 8.4, 0.2), 24000)

    # the cover: slots over the barrel, a clip hole on top and a raised band at its front end
    b = Block((514, -22, -23), (745, 16, 28), 0.6)
    f = cover(b)
    f = both(f, np.maximum(516.4 - b.x + 0.6 * np.maximum(-b.y - 1, 0) ** 0.8, b.x - 742.6), 0.8)
    ring = both(cover(b) - 0.75, np.maximum(732.6 - b.x - 0.1 * b.y, b.x - 741.4), 0.5)
    f = join(f, ring, 0.4)
    # its bottom edge follows the wood
    f = both(f, np.interp(b.x, [640, 655], [-20.4, -8.6]) - b.y, 0.5)
    inside = np.maximum(np.hypot(b.y - AXIS, b.z) - 11.4, 0 * b.x - 1)
    f = cut(f, inside, 0.3)
    f = cut(f, np.maximum(np.abs(b.z) - 11.4, b.y - AXIS), 0.3)
    # hollow under the slots
    f = cut(f, np.maximum(cover(b) + 2.6, np.maximum(659 - b.x, b.x - 729)), 0.4)
    for at in (662.6, 683.4, 704.2, 725):
        slot = both(np.abs(b.x - at - 0.28 * (np.abs(b.z) - 13)) - 4.5, np.abs(np.abs(b.z) - 13) - 7, 3.6)
        f = cut(f, np.maximum(slot, 2.2 - b.y), 0.8)
    hole = np.hypot((b.x - 587) / 1.35, b.z)
    f = join(f, both(np.abs(hole - 5.2) - 0.9, np.abs(b.y - 13.0) - 1.1, 0.5), 0.6)
    f = cut(f, np.maximum(hole - 4.2, 9.5 - b.y), 0.5)
    m["tube"] = skin(b, f, 60000)
    # the rod under the slots
    m["steel"] = [tube(np.array([(x, -4.5, 15.5) for x in np.linspace(522, 742, 8)]), 2.9, 20)]

    # receiver: a boxy tail that slopes up to the sights, with walls that lean in toward the top
    shape = s.outline(rounded([(348.6, -19.6), (353.6, -0.6), (358, 0.6), (383, 3.6), (404, 7.2), (434, 7.6), (497, 7.4), (500, 9), (519, 9), (519, -30), (356, -30), (356, -19.6)], [0.6, 3, 4, 8, 8, 5, 2, 2, 0.4, 0.4, 0.4, 0.4]))
    b = Block((346, -32, -21), (520, 11, 22), 0.48)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    d = s.read(shape, x, y)[:, :, None]
    half = np.interp(b.y, [-19.6, -14, 0, 9], [17.2, 17.0, 14.8, 12.6]) - 7.5 * ramp(362, 347, b.x) * 0.5
    half = np.where(b.y < -19.4, 13.2, half)
    f = both(d, (np.abs(b.z) - half) * 0.95, 2.2)
    # open on top and on the right, round at the back
    way = both(np.maximum(406.6 - b.x, b.x - 498), np.maximum(-5.2 - b.y, -9.6 - b.z), 1.0)
    way = np.maximum(way, np.where(b.x < 434, 4.4 - b.z + 0.0 * b.x, -9))
    way = np.maximum(way, np.where(b.x < 434, np.abs(b.y + 1.0) - 4.9, -9))
    f = cut(f, way, 0.9)
    # the long channel the handle runs in
    lane = both(np.maximum(np.where(b.x < 388, np.hypot((b.x - 388) * 0.75, np.maximum(b.y + 14.6, 0)) - 9.4, b.y + 5.4), -14.8 - b.y), 12.2 - b.z, 0.8)
    f = cut(f, np.maximum(lane, 375 - b.x), 0.6)
    m["receiver"] = [skin(b, f, 40000)]
    # the ledge under that channel, with the small step at its back end
    b = Block((371, -21, 8), (528, -12, 23), 0.4)
    f = both(both(np.maximum(376.6 - b.x, b.x - 525), np.abs(b.y + 17.6) - 2.1, 0.5), np.maximum(b.z - 20.2, 9 - b.z), 0.6)
    f = join(f, both(both(np.abs(b.x - 377.2) - 2.6, np.abs(b.y + 16.6) - 2.6, 0.6), np.maximum(b.z - 20.6, 9 - b.z), 0.6), 0.5)
    m["receiver"].append(skin(b, f, 5000))
    # mounts for scope rings, each with a half moon cut in its side
    for x0, x1, y0, y1, w in ((412.4, 433.4, 5.4, 14.2, 11.6), (498, 514.6, 4.6, 14.8, 11.6)):
        b = Block((x0 - 3, y0 - 1.5, -15), (x1 + 3, y1 + 2, 15), 0.32)
        lift = both(both(np.maximum(x0 - b.x - 0.2 * (y1 - b.y), b.x - x1 + 0.3 * (b.y - y0) - 1.4), np.maximum(y0 - b.y, b.y - y1), 0.6), np.abs(b.z) - w + 0.12 * (b.y - y0), 0.7)
        lift = join(lift, both(both(np.maximum(x0 - 0.8 - b.x, b.x - x1 + 1.2), np.abs(b.y - y1 + 0.7) - 0.8, 0.3), np.abs(b.z) - w, 0.4), 0.2)
        mid = (x0 + x1) / 2 - 1
        lift = cut(lift, np.maximum(np.hypot((b.x - mid) * 0.72, b.y - y1 - 0.5) - 5.4, w - 2.6 - np.abs(b.z)), 0.4)
        lift = cut(lift, both(np.abs(b.x - mid) - 1.9, y1 - 1.8 - b.y, 0.3), 0.3)
        m["receiver"].append(skin(b, lift, 7000))
    m["receiver"] = glue(*m["receiver"])

    # rear sight: a ring to look through, held between two round ears
    ear = s.outline(rounded([(383.8, 3), (384.4, 17), (387.4, 21.6), (390.4, 22.9), (394, 21.6), (398, 17), (404.8, 14.2), (404.8, 4)], [0.3, 4, 3, 3, 4, 5, 1.0, 0.3]))
    b = Block((382, 1, -13), (407, 25, 13), 0.32)
    walls = slab(b, s, ear, -9.6, 9.6, 0.7)
    f = cut(walls, both(np.maximum(5.9 - b.y + 0 * b.x, np.abs(b.z) - 7.2), -9 - b.x, 0.2), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 389.6) - 3.6, np.abs(b.y - 11.7) - 0.9), 8.4 - np.abs(b.z)), 0.2)
    dot = np.hypot(b.x - 389.6, b.y - 8.1)
    f = cut(f, np.maximum(np.abs(dot - 1.5) - 0.3, 9.0 - np.abs(b.z)), 0.1)
    eye = np.hypot(b.y - 16.4, b.z)
    disc = both(np.minimum(eye - 5.0, np.maximum(np.abs(b.z) - 3.2, np.abs(b.y - 9) - 6)), np.abs(b.x - 392) - 1.5, 0.5)
    f = np.minimum(f, cut(disc, eye - 1.7, 0.8))
    m["sights"].append(skin(b, f, 12000))
    m["sights"] = glue(*m["sights"])

    # the round bolt, its lug on the right, and the little lock button on the left wall
    b = Block((404, -12, -11), (499, 8, 15), 0.45)
    r = np.hypot(b.y + 3.2, b.z)
    f = both(r - 9.6, np.maximum(430.6 - b.x, b.x - 497), 0.8)
    lug = both(both(np.maximum(476 - b.x, b.x - 496), np.abs(b.y + 1.2) - 4.6, 1.2), np.maximum(b.z - 13.6, -b.z), 1.0)
    f = join(f, lug, 0.8)
    f = cut(f, both(np.maximum(441 - b.x, b.x - 480), np.maximum(np.abs(b.y - 4.9) - 0.55, 2.6 - b.z), 0.2), 0.2)
    m["steel"].append(skin(b, f, 9000))
    m["steel"].append(tube(np.array([(x, -3.2, 0) for x in (405, 420, 433)]), 6.0, 32))
    m["steel"] = glue(*m["steel"])
    b = Block((455, 3, -14), (464, 13, -7), 0.25)
    m["studs"] = [skin(b, both(np.hypot(b.x - 459, b.z + 11) - 1.7, np.abs(b.y - 7.4) - 3.4, 0.4), 1500)]

    # the block on the end of the rod, with its curved handle
    shape = s.outline(rounded([(480.6, -14.8), (477, -5), (479.6, -3.4), (497, 0.4), (507, 8.2), (521, 8.4), (524.8, 5), (524.8, -14.8)], [0.6, 1.6, 2, 5, 4, 3, 2, 0.6]))
    b = Block((468, -21, 11), (528, 11, 41), 0.42)
    f = slab(b, s, shape, 13.2, 21.8, 1.3)
    bow = np.interp(b.z, [20, 26, 32, 37], [478.6, 476.6, 475.4, 476.6])
    grip = both(np.abs(b.x - bow - 0.5) - np.interp(b.z, [18, 26, 37], [5.6, 3.8, 3.0]), np.abs(b.y + 10.6) - np.interp(b.z, [16, 26, 37], [7.6, 6.8, 5.4]), 2.0)
    grip = both(grip, np.maximum(b.z - 36.6, 13.6 - b.z), 1.8)
    m["handle"] = skin(b, join(f, grip, 2.4), 16000)

    # trigger guard: a bent strap, with the safety sticking through the front of it
    strap = curve([(338.8, -60), (340.6, -70), (342.4, -78), (347, -83.6), (354, -87), (362, -87.7), (372, -87), (378.6, -83.6), (382.8, -77), (385, -69), (390.6, -63), (398, -61.6)], 400, closed=False)
    b = Block((335, -92, -11), (402, -56, 11), 0.42)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    near = np.min([np.hypot(x - q[0], y - q[1]) for q in strap[::2]], axis=0)[:, :, None]
    f = both(near - 1.25, np.abs(b.z) - 6.6 + 1.2 * ramp(-66, -84, b.y), 0.7)
    m["guard"] = [skin(b, f, 14000)]
    b = Block((392, -68, -15), (468, -58, 15), 0.45)
    f = both(both(np.maximum(394 - b.x, b.x - 415), np.abs(b.y + 61.6) - 1.9, 0.6), np.abs(b.z) - 9, 0.8)
    f = np.minimum(f, both(both(np.maximum(420 - b.x, b.x - 462), np.abs(b.y + 60.6) - 1.7, 0.6), np.abs(b.z) - 13.6, 0.8))
    m["guard"].append(skin(b, f, 4000))
    key = s.outline(rounded([(377, -61), (375.4, -72), (380.8, -76.4), (384, -78.2), (387.6, -76.6), (390, -68.6), (395.4, -65.6), (395, -61)], [1, 2, 2, 1.6, 1.6, 4, 1, 1]))
    catch = s.outline(rounded([(427.6, -59), (430.6, -66), (431.2, -73), (433.8, -73), (434.6, -59)], [0.4, 3, 0.8, 0.8, 0.4]))
    b = Block((373, -80, -7), (437, -57, 7), 0.36)
    m["guard"].append(skin(b, np.minimum(slab(b, s, key, -2.6, 2.6, 0.9), slab(b, s, catch, -4.2, 4.2, 0.8)), 7000))
    m["guard"] = glue(*m["guard"])
    blade = s.outline(np.vstack([curve([(367, -60), (359, -63.4), (353.4, -69), (351.2, -76), (352.6, -81.4), (353.8, -83.8)], 30, closed=False), curve([(355, -83), (353.6, -78), (354.6, -72), (359.4, -66.6), (367, -63.6), (374, -60)], 30, closed=False)]))
    b = Block((348, -86, -5), (376, -58, 5), 0.3)
    m["polished"] = skin(b, slab(b, s, blade, -3.1, 3.1, 1.1), 5000)

    # magazine: a curved steel box with ribs pressed into its sides
    shape = s.outline(np.vstack([[(497.5, -40)], curve([(498.6, -54), (501.6, -72), (506.4, -94), (513, -122.4)], 40, closed=False), curve([(454.8, -138.6), (447.2, -112), (442.4, -88), (438.6, -60)], 40, closed=False), [(437.6, -40)]]))
    b = Block((434, -142, -15), (517, -42, 15), 0.45)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    d = s.read(shape, x, y)[:, :, None]
    # how far along the box from its back edge, that's what the ribs follow
    ys = [-138, -127, -100, -80, -60, -40]
    back = lambda *v: np.interp(b.y, ys, v)
    lines = (back(462.6, 459.6, 453.4, 449.8, 447.2, 446), back(480.4, 477.6, 470.8, 466.8, 463.8, 462), back(498.4, 495.2, 487.8, 483.6, 480.6, 479))
    half = 11.4 - 0.9 * ramp(0, 1.4, b.x - lines[2] - 1.6)
    f = both(d, (np.abs(b.z) - half) * 0.95, 1.2)
    for at in lines:
        f = join(f, both(np.hypot(b.x - at, np.abs(b.z) - 11.0) - 1.15, d + 1.5, 0.4), 0.7)
    # the folded floor plate and its slots
    base = -122.6 - 0.283 * (513 - b.x)
    f = cut(f, np.maximum(np.abs(b.y - base - 2.4) - 0.22, 10.7 - np.abs(b.z)), 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 485) - 3.4, b.y - base - 1.0), 6 - np.abs(b.z)), 0.2)
    m["magazine"] = skin(b, f, 26000)

    # the big slotted screw through the wood, and the sling loops
    m["screws"] = glue(*[screw((418.3, -41.6, w * 23.0), 6.3, w, 1.3, 0.9) for w in (1, -1)])
    def loop(x, y, lean, w, h):
        q = curve([(0, 0), (0.7, 0), (0.95, -0.18), (1, -0.5), (0.95, -0.82), (0.7, -1), (0, -1), (-0.7, -1), (-0.95, -0.82), (-1, -0.5), (-0.95, -0.18), (-0.7, 0)], 120)
        q = np.vstack([q, q[:2]])
        return np.column_stack([x + lean * q[:, 1], y + h * q[:, 1], w * q[:, 0]])
    m["studs"].append(tube(loop(80.6, -147.4, 2.4, 15.6, 13.6), 1.7, 14))
    m["studs"].append(tube(loop(755.6, -36.6, -2.4, 15.6, 11.6), 1.7, 14))
    b = Block((74, -152, -6), (88, -138, 6), 0.35)
    m["studs"].append(skin(b, join(both(np.hypot(b.x - 80.8, b.z) - 4.6, np.abs(b.y + 143) - 2.6, 0.6), both(np.hypot(b.x - 80.8, b.y + 147) - 3.2, np.abs(b.z) - 3.6, 0.8), 1.0), 3000))
    m["studs"] = glue(*m["studs"])
    write(f"{out}/mini14-metal.glb", m)


if __name__ == "__main__":
    mini14(sys.argv[1])
