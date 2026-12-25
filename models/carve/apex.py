# a mathews arc apex 32 hunting bow. x runs from the front to the string, y up, z out to the side. zero is halfway between the axles
import sys

import numpy as np
from scipy import ndimage

from bow import Traced, flat_of, near_flat, plate, seg
from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded

AXLE, STRING = 406.4, 71.0


def apex32(out):
    parts = {}
    t = Traced("apex32", (-245, -372), (-54, 372))
    # riser, in two halves so it can be carved fine
    halves = []
    for y0, y1 in ((-368, 2), (-2, 368)):
        b = Block((-240, y0, -21), (-56, y1, 16), 0.55)
        x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
        f = flat_of(b, t, t.field)
        # the back rail runs behind the cable arm
        f = np.minimum(f, seg(x, y, (-81.6, 62), (-81.6, -20)) - 3.4)
        # under the grip it's a slim spine that follows the front edge
        spine = np.interp(y, [-128, -112, -70, -35], [-84, -88, -98, -108])
        f = np.where((y < -36) & (y > -130), np.maximum(f, x - spine), f)
        f = np.where((y <= -20) & (y > -40), np.maximum(f, x + 84), f)
        f = np.where((y <= -128) & (y > -141.5), np.maximum(f, x + 76), f)
        # the window where the arrow sits is moved over to one side
        side = -8.0 * ramp(-24, 6, y) * ramp(262, 222, y)
        half = 10.0 + 2.2 * ramp(150, 330, np.abs(y))
        slab = both(f[:, :, None], np.abs(b.z - side[:, :, None]) - half[:, :, None], 1.6)
        halves.append(skin(b, np.maximum(slab, np.abs(b.y - (y0 + y1) / 2) - (y1 - y0) / 2 + 1), 42000, 0.7))
    parts["riser"] = glue(*halves)

    # black pill above the shelf
    s = Sheet((-120, 8), (-76, 30), 0.12)
    pill = s.outline(rounded([(-114, 14), (-114, 22.8), (-82, 22.8), (-82, 14)], 2.2))
    b = Block((-118, 10, -20), (-78, 27, 5), 0.3)
    parts["rubber"] = [skin(b, plate(b, flat_of(b, s, pill), -16.6, 3.6, 0.6), 4000)]
    # damper low on the front, with rings in it
    b = Block((-236, -337, -15), (-205, -307, 15), 0.36)
    d = np.hypot(b.x + 220.4, b.y + 322)
    f = both(d - 12.4, np.abs(b.z) - 14, 1.0)
    f = cut(f, np.maximum(np.abs(d - 8.4) - 0.8, 12.6 - np.abs(b.z)), 0.3)
    f = cut(f, np.maximum(d - 5.2, 12.8 - np.abs(b.z)), 0.4)
    parts["rubber"].append(skin(b, f, 6000))

    # grip: smooth black sides with a beak at the top
    s = Sheet((-130, -146), (-56, -16), 0.15)
    shape = s.outline(np.vstack([[(-119.6, -24.4), (-100, -22.8)], curve([(-84, -23.4), (-74, -26), (-67.4, -30), (-67, -33.6), (-74, -39), (-81, -45), (-84.6, -53), (-84, -61), (-79.6, -74), (-72, -100), (-66, -124), (-64.4, -136), (-65.4, -139.6), (-71, -136.6), (-86, -131), (-92, -125)], 90, closed=False), [(-94, -112), (-103, -78), (-113, -44)]]))
    notch = s.outline(curve([(-98.4, -42.6), (-96, -41), (-84, -45), (-84, -56), (-90, -60), (-95, -52)], 60))
    b = Block((-123, -143, -18), (-61, -19, 18), 0.45)
    f = flat_of(b, s, shape)
    thick = 13.4 + 1.0 * np.cos((b.y[:, :, 0] + 90) / 26.0)
    g = both(f[:, :, None], np.abs(b.z) - thick[:, :, None], 6.0)
    g = cut(g, np.maximum(flat_of(b, s, notch)[:, :, None], 10.6 - np.abs(b.z)), 0.8)
    badge = s.outline(rounded([(-101.6, -82), (-92.6, -82.6), (-81.4, -119), (-92.6, -119)], 1.6))
    g = cut(g, np.maximum(flat_of(b, s, badge)[:, :, None], 12.4 - np.abs(b.z)), 0.4)
    parts["grip"] = skin(b, g, 14000)

    # limbs: four thin curved springs, two on each end
    line = curve([(-192, 354), (-175, 370), (-160, 381.6), (-140, 392.6), (-120, 400.6), (-100, 406.2), (-80, 410), (-60, 412), (-40, 412), (-20, 410.2), (0, 406.4), (9, 403.6)], 160, closed=False)
    b = Block((-198, 344, 8), (17, 424, 30), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    f = near_flat(x, y, line) - (4.7 - 1.0 * ramp(-90, -20, x)) - 1.6 * ramp(-12, 0, x)
    limb = cut(plate(b, f, 10.5, 27.5, 1.4), np.hypot(b.x, b.y - AXLE) - 3.0, 0.3)
    up = skin(b, limb, 13000, 1.0)
    limbs = glue(up, mirror(up, 2))
    parts["limbs"] = glue(limbs, mirror(limbs, 1))

    # two black clamps hold each pair of limbs
    s = Sheet((-215, 340), (-122, 404), 0.15)
    front = s.outline(rounded([(-163, 382), (-160, 391), (-151, 395.4), (-137, 396.6), (-131, 390.4), (-130, 366), (-134, 360.6), (-152, 360.6), (-158.4, 368)], [2, 3, 3, 3, 2, 3, 2, 2, 2]))
    hole = s.outline(rounded([(-159.6, 381.6), (-156, 389), (-149, 391), (-137, 392), (-135.6, 388), (-152, 377.4), (-157.6, 377.4)], [1.5, 2, 2, 1.5, 1.5, 2, 1.5]))
    back = s.outline(rounded([(-206, 365), (-201, 377.6), (-183, 386), (-176, 374), (-181, 367), (-196, 351.4), (-202.6, 356)], [3, 3, 2, 2, 2, 2, 2]))
    b = Block((-210, 347, -36), (-126, 400, 36), 0.6)
    f = plate(b, flat_of(b, s, front), -32, 32, 1.6)
    f = cut(f, np.maximum(flat_of(b, s, hole)[:, :, None], 29.2 - np.abs(b.z)), 0.5)
    q = plate(b, flat_of(b, s, back), -30.5, 30.5, 1.8)
    across = -b.x * 0.42 + b.y * 0.91
    q = cut(q, np.maximum(np.maximum(np.abs((across - 1.6) % 5.0 - 2.5) - 0.6, 29.7 - np.abs(b.z)), -(b.x + 198)), 0.3)
    cup = skin(b, np.minimum(f, q), 18000)
    parts["cups"] = glue(cup, mirror(cup, 1))

    # cams: the measured spokes, with the rim and the middle drawn over where a limb is in the way
    c = Traced("apex32-cam", (-86, 326), (86, 492))
    on = c.field < 0
    s = Sheet((-86, 326), (86, 492), 0.16)
    oval = np.asarray(curve([(-79.4, 420), (-76, 444), (-68, 459.6), (-55, 472), (-38, 479.8), (-21, 481.4), (-6, 478.4), (10, 468.6), (25, 453.4), (40, 434), (55, 408.6), (67, 387), (75.6, 372), (77.8, 364.6), (75.4, 357.6), (70, 355.4), (60, 354.8), (50, 352), (38, 345.6), (24, 339.8), (8, 337.8), (-8, 339), (-25, 345.6), (-45, 357.6), (-60, 373.4), (-70, 389.6), (-77, 405)], 400))
    edge = s.outline(oval)
    band = (near_flat(s.a, s.b, line) < 14.5) & (s.a < 22)
    # the strings that cross in front don't belong to the cam
    ropes = np.minimum.reduce([seg(s.a, s.b, (-34.6, 396), (-29, 346)), seg(s.a, s.b, (-18, 385), (1, 342)), seg(s.a, s.b, (19, 385), (2, 342)), seg(s.a, s.b, (-14, 385), (2, 342)), seg(s.a, s.b, (16, 376), (3, 342))]) < 1.9
    keep = on & ~band & ~ropes & (edge < 0)
    keep = ndimage.binary_opening(keep, iterations=4)
    d = np.where(keep, -ndimage.distance_transform_edt(keep), ndimage.distance_transform_edt(~keep)) * s.step
    d = ndimage.gaussian_filter(d.astype(np.float32), 2.6)
    b = Block((-84, 332, -12), (82, 486, 12), 0.5)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    e, d = s.read(edge, x, y), s.read(d, x, y)
    # spokes hidden by the limb and the strings
    arms = np.minimum.reduce([seg(x, y, p, q) for p, q in (((0, 405), (-37, 398)), ((-37, 398), (-46, 391)), ((-46, 391), (-74, 392)), ((-16, 386), (-17, 366)), ((-17, 366), (-28, 350)), ((-36, 422), (-34, 398)))]) - 2.2
    web = plate(b, np.maximum(np.minimum(d, arms), e + 1), -3.0, 3.0, 0.8)
    # the heel by the string is wider than the rest of the rim
    wide = 4.2 + 3.4 * ramp(30, 60, x) * ramp(440, 400, y)
    rim = both(np.maximum(e, -e - wide)[:, :, None], np.abs(b.z) - 4.8, 0.7)
    rim = cut(rim, np.hypot(e[:, :, None], b.z) - 2.1, 0.3)
    hub = np.hypot(b.x - 1.4, b.y - 405.6)
    rings = both(hub - 24, np.abs(b.z) - 7.4, 0.8)
    rings = cut(rings, np.maximum(np.abs(hub - 20.4) - 0.8, 6.2 - np.abs(b.z)), 0.3)
    rings = cut(rings, np.maximum(hub - 16.5, 5.4 - np.abs(b.z)), 0.6)
    rings = join(rings, both(hub - 6.4, np.abs(b.z) - 9.8, 0.6), 0.8)
    # the curved stop, and the small round module by the heel
    a = np.arctan2(b.y - 405.6, b.x - 1.4)
    stop = both(both(np.abs(hub - 38.4) - 3.8, np.abs(a - 1.95) - 0.76, 0.8), np.abs(b.z - 4.6) - 1.8, 0.4)
    knob = np.hypot(b.x - 24.6, b.y - 377.6)
    knob = cut(both(knob - 9.4, np.abs(b.z) - 5.4, 0.7), knob - 2.9, 0.4)
    cam = skin(b, join(join(join(web, rim, 1.2), rings, 1.0), np.minimum(stop, knob), 0.5), 36000)
    parts["cams"] = glue(cam, mirror(cam, 1))
    # a pale insert in the heel
    heel = s.outline(rounded([(53, 366), (56, 370.4), (64.4, 370.6), (67.8, 366.6), (67, 360), (57.4, 358.8)], 1.6))
    b = Block((50, 356, -7), (70, 373, 7), 0.3)
    ins = skin(b, plate(b, flat_of(b, s, heel) - 0.5, -4.2, 4.2, 0.6), 2500)
    parts["pale"] = glue(ins, mirror(ins, 1))

    # axles and small bolts
    def pin(x0, y0, r, h):
        b = Block((x0 - r - 1, y0 - r - 1, -h - 1), (x0 + r + 1, y0 + r + 1, h + 1), 0.35)
        d = np.hypot(b.x - x0, b.y - y0)
        return skin(b, cut(both(d - r, np.abs(b.z) - h, 0.4), np.maximum(d - r * 0.5, h - 1.5 - np.abs(b.z)), 0.2), 1500)
    parts["steel"] = glue(*[pin(x0, w * y0, r, h) for w in (1, -1) for x0, y0, r, h in ((0, AXLE, 3.2, 30), (-60.6, 434, 2.4, 5), (-42, 430, 2.4, 5), (13, 444, 1.8, 7.4))])

    # the arm that holds the cables off to the side, with its roller
    s = Sheet((-122, -16), (10, 60), 0.15)
    arm = s.outline(np.vstack([curve([(-112, 53), (-96, 51), (-84, 50.6), (-74, 53.6), (-62, 49), (-48, 43.4), (-35.6, 36.4), (-24, 23.4), (-12, 11)], 50, closed=False), curve([(-19, 5), (-28, 10), (-40, 21), (-54, 30.6), (-70, 37), (-88, 37.4), (-100, 34), (-108, 30)], 50, closed=False)]))
    holes = np.minimum.reduce([s.outline(rounded(p, 2)) for p in ([(-97, 47.6), (-78, 48), (-79, 40.6), (-96, 40)], [(-71, 49), (-57, 43.4), (-60, 37.6), (-72, 41)], [(-52.6, 41.4), (-38, 33), (-41, 27), (-54.6, 35)], [(-34.6, 29.6), (-22, 15.6), (-26, 12.6), (-37.6, 24)])])
    b = Block((-116, -14, -21), (10, 57, 3), 0.42)
    f = plate(b, np.maximum(flat_of(b, s, arm), -flat_of(b, s, holes)), -13.5, -6.5, 1.0)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    f = join(f, plate(b, seg(x, y, (-19, 11.5), (-11, 4)) - 4.6, -13.5, -6.5, 1.0), 0.8)
    r = np.hypot(b.x + 6.4, b.y)
    wheel = both(r - 11.4, np.abs(b.z + 9) - 6.8, 0.9)
    wheel = cut(wheel, np.hypot(r - 12.2, np.abs(b.z + 9) - 3.2) - 2.2, 0.4)
    wheel = cut(wheel, np.maximum(np.abs(r - 6.6) - 0.6, 6.0 - np.abs(b.z + 9)), 0.3)
    nub = both(both(np.abs(b.x - 3) - 4.6, np.abs(b.y) - 3.2, 1.0), np.abs(b.z + 9) - 3.4, 0.6)
    parts["rubber"].append(skin(b, join(join(f, wheel, 1.0), nub, 0.6), 14000))
    # string stop: a carbon rod with a rubber end
    parts["rods"] = tube(np.linspace((-84, -163.4, 0), (30, -162, 0), 20), 4.5, 24)
    b = Block((23, -178, -14), (73, -147, 14), 0.42)
    fat = np.interp(b.x, [25, 29, 46, 56, 58, 71], [5.6, 7.0, 11.2, 11.2, 10.2, 10.6])
    parts["rubber"].append(skin(b, both(np.hypot(b.y + 162.4, b.z) - fat, np.abs(b.x - 48) - 23, 1.2), 7000))
    parts["rubber"] = glue(*parts["rubber"])

    # strings
    long = lambda *p, n=30: np.vstack([np.linspace(p[i], p[i + 1], n) for i in range(len(p) - 1)])
    parts["cord"] = glue(
        tube(long((STRING, 357, 0), (STRING, -357, 0), n=60), 1.35),
        tube(long((-34, 396, 6), (-6.4, 0, -11), (1, -300, 0), n=40), 1.2),
        tube(long((1, 300, 0), (-1, 0, -6), (-34, -396, -6), n=40), 1.2),
        *[tube(long((1, w * 300, 0), (q, w * 388, z), n=8), 1.0) for w in (1, -1) for q, z in ((-17, 10.5), (19, -10.5))])
    beads = []
    for w in (1, -1):
        for at, h in ((333, 12), (281, 6.4), (239, 4.4)):
            at *= w
            b = Block((STRING - 6, at - h - 8, -6), (STRING + 6, at + h + 8, 6), 0.35)
            d, u = np.hypot(b.x - STRING, b.z), np.abs(b.y - at)
            beads.append(skin(b, both(d - 1.8 - 1.4 * ramp(h + 0.6, h - 0.6, u), u - h - 6, 0.5), 1500))
        # the yoke where a cable splits in two
        b = Block((-7, w * 296 - 17, -8), (9, w * 296 + 17, 8), 0.4)
        beads.append(skin(b, both(np.hypot(b.x - 1, b.z) - 3.6 - 1.6 * np.clip(1 - ((b.y - w * 296) / 15) ** 2, 0, 1), np.abs(b.y - w * 296) - 14.6, 1.6), 1800))
    parts["servings"] = glue(*beads, tube(long((STRING, 42, 0), (STRING, -58, 0), n=20), 1.75))
    write(f"{out}/apex32.glb", parts)


if __name__ == "__main__":
    apex32(sys.argv[1])
