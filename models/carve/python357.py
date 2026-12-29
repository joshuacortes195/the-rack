# a colt python revolver with a 4.25 inch barrel. x runs from the grip to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rod, rounded
from stock import checker, screw
from wood import ROSE, grain, laminate

FLAT = (np.eye(3) * 0.001, np.zeros(3))
DRUM = -11.2

s = Sheet((-6, -128), (252, 28), 0.12)
grip = s.outline(np.vstack([curve([(43, -24), (45.6, -19), (49, -17.2), (54, -17.3), (60, -19), (68, -24), (75, -31), (80, -39), (83.4, -49), (84.9, -60)], 60, closed=False), curve([(84.6, -60.6), (75, -60.8), (68, -63.5), (62, -69), (58.2, -76), (56.6, -84), (56.8, -95), (58, -108), (58.4, -117)], 60, closed=False),
                            curve([(57, -120.4), (0.6, -122)], 4, closed=False), curve([(0.4, -121), (3, -111), (7, -97), (11, -82), (17, -68), (25, -53), (33, -40), (39, -30), (42.6, -24.6)], 60, closed=False)]))


def flat(b, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return s.read(field, x, y)[:, :, None]


def handle(b):
    d = flat(b, grip)
    # full and round in the hand, thin where it lies against the frame
    deep = 2.6 + 9.4 * ramp(-46, -64, b.y)
    t = np.clip(-d / deep, 0, 1)
    w = np.interp(b.y, [-122, -105, -84, -66, -50, -36, -17], [16.4, 15.8, 14.6, 14.8, 13.6, 12.0, 10.6])
    half = 3.5 + (w - 3.5) * np.sqrt(1 - (1 - t) ** 2)
    f = both(d, (np.abs(b.z) - half) * 0.6, 0.6)
    # a flat spot for the medallion
    return cut(f, np.maximum(np.hypot(b.x - 50.5, b.y + 44.5) - 6.9, 11.4 - np.abs(b.z)), 0.3)


def python357(out):
    panel = s.outline(np.vstack([[(33, -45.6)], curve([(35.6, -51), (39, -55.6), (45, -60), (53, -60.8)], 20, closed=False), curve([(52.6, -70), (51, -82), (52, -96), (53, -114.6)], 20, closed=False), [(7, -116.2)], curve([(12, -97), (18, -79), (25, -62)], 20, closed=False)]))

    def look(p, n, side):
        x, y, z = p.T
        # the sheets in this wood run up the handle
        c, pore = laminate(y + 0.3 * x, x, z * 1.5 + 0.07 * x + 0.05 * y, ROSE)
        c = c * 0.62
        count = len(p)
        paint = {"color": c.astype(np.float32), "metal": np.zeros(count, np.float32), "rough": (0.36 + 0.03 * grain.read(y, x + z, 3.0)).astype(np.float32), "coat": np.zeros(count, np.float32), "height": (-0.01 * pore).astype(np.float32)}
        round_ = np.hypot(x - 50.5, y + 44.5) - 6.9
        checker(paint, s.read(panel, x, y), y, x, (np.abs(n[:, 2]) > 0.3) * 1.0, cell=1.5, deep=0.34, dark=0.62)
        ring = np.clip(1 - np.abs(round_) / 0.4, 0, 1)
        paint["color"] *= (1 - 0.7 * ring)[:, None]
        return paint
    b = Block((-2, -124, -18), (87, -15, 18), 0.4)
    part = bake(b, handle(b).astype(np.float32), look, 30000, 2048, front=(0.8, 0.9, 1.25))
    part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
    print("grip", save(f"{out}/python-grip.glb", {"grip": part}, FLAT) // 1024, "KB")

    bright, shiny, black, medal = [], [], [], []
    # barrel: a round tube, a rib with slots on top and a heavy lug underneath, all one piece
    b = Block((160, -20, -10), (249, 19, 10), 0.36)
    r = np.hypot(b.y, b.z)
    lug = np.hypot(np.maximum(np.abs(b.y + 9) - 3.2, 0), b.z) - 6.3
    high = np.interp(b.x, [162, 245], [14.0, 17.4])
    rib = both(np.abs(b.z) - 4.1 + 0.9 * ramp(12, 9, b.y), np.maximum(b.y - high, -b.y), 0.4)
    f = join(join(r - 8.1, lug, 0.5), rib, 0.8)
    f = both(f, np.maximum(161.9 - b.x, b.x - 245.6), 0.6)
    f = join(f, both(r - 7.4, np.maximum(200 - b.x, b.x - 247.6), 1.2), 0.2)
    for x0 in (169.6, 213.6):
        f = cut(f, both(np.abs(b.x - x0 - 11) - 11, np.abs(b.y - 11.3) - 1.35, 0.3), 0.3)
    f = cut(f, r - 4.55, 0.6)
    # the left side of the lug is open so the rod shows
    slot = np.maximum(rod(b.x, b.y, b.z * 0, (150, -11, 0), (203, -11, 0), 3.1, flat=False), b.z + 1.2)
    bright.append(skin(b, cut(f, slot, 0.4), 34000))
    black.append(tube(np.array([(x, -11, -3.2) for x in (162, 180, 180.2, 188, 188.2, 198, 198.6)]), np.array([2.0, 2.0, 2.4, 2.4, 2.1, 2.5, 1.0]), 24))
    bore = tube(np.array([(236, 0, 0), (240, 0, 0)]), 4.6, 32)

    # frame, with the window the cylinder sits in
    shape = s.outline(np.vstack([[(86.6, 11.4), (93.8, 11.6), (93.8, 14.8), (130, 14.5), (161.8, 13.9), (161.8, -17.6), (160.4, -18.6), (158.6, -27), (155.6, -42.6)], curve([(141, -42.5), (136, -43.4), (131.8, -47.6)], 12, closed=False),
                                 curve([(130.4, -47.6), (127.6, -44), (122, -41.3), (117, -40.7), (110, -41.8), (104, -41.7), (98, -41.4), (92, -43.2), (88, -47), (86.4, -50)], 40, closed=False), [(84.2, -50), (84.2, -58), (62, -58), (45, -40), (41, -30.6)],
                                 curve([(40.4, -28), (42, -22), (45, -16.8), (49.4, -14.6), (60, -14.2), (68, -11.6), (75.6, -7), (80, -1.4), (83, 4.4)], 40, closed=False)]))
    b = Block((38, -61, -18), (164, 17, 18), 0.45)
    front_ = np.maximum(np.sqrt(np.clip(9.9 ** 2 - b.y ** 2, 0, None)), np.sqrt(np.clip(8.3 ** 2 - (b.y + 11.6) ** 2, 0, None)))
    front_ = np.maximum(front_, np.where((b.y < -19) | (b.y > 7.2), 8.4 - 2.2 * ramp(7, 15, b.y), 0))
    half = np.where(b.x > 142.6, front_, 8.4 - 1.6 * ramp(9, 15, b.y))
    f = both(flat(b, shape), (np.abs(b.z) - half) * 0.85, 1.0)
    window = both(np.abs(b.x - 121.05) - 21.45, np.abs(b.y + 11.05) - 19.95, 1.5)
    f = cut(f, window, 0.4)
    # round shield behind the cylinder
    ball = (np.sqrt(((b.x - 99.6) / 6.2) ** 2 + ((b.y - DRUM) / 13.4) ** 2 + (b.z / 16.8) ** 2) - 1) * 6.0
    f = join(f, both(ball, b.x - 99.6, 0.5), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs(b.z) - 4.0, np.abs(b.x - 74) - 14), np.maximum(-13 - b.y + 0.45 * (b.x - 60), 0 * b.y - 9)), 0.4)
    bright.append(skin(b, f, 46000))
    # trigger guard
    guard = s.outline(curve([(85.2, -50), (84.9, -58), (86.8, -65.4), (92, -71.2), (99.6, -74.6), (109, -75.6), (119, -73.8), (126.6, -69), (130.6, -61.6), (131.2, -54), (131, -47), (127, -42), (108, -39.6), (92, -41)], 260))
    b = Block((82, -78, -8), (134, -45, 8), 0.36)
    d = flat(b, guard)
    f = both(both(np.abs(d) - 0.95, np.abs(b.z) - 3.6 - 2.2 * ramp(-56, -70, b.y), 0.9), b.y + 46.6, 0.3)
    bright.append(skin(b, f, 12000))

    # cylinder with six scoops and the little notches that lock it
    b = Block((99, -32, -21), (142, 10, 21), 0.42)
    y, z = b.y - DRUM, b.z
    r, a = np.hypot(y, z), np.arctan2(y, z)
    f = both(r - 19.8, np.abs(b.x - 120.6) - 19.9, 0.7)
    turn = lambda off: (a - off + np.pi / 6) % (np.pi / 3) - np.pi / 6
    t = turn(0.07)
    u, v = r * np.sin(t), r * np.cos(t)
    scoop = np.hypot(np.hypot(np.minimum(b.x - 121, 0) * 0.62, u), v - 21.6) - 5.0
    f = cut(f, np.where(b.x > 121, np.hypot(u, v - 21.6) - 5.0, scoop), 0.4)
    t = turn(0.72)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 107) - 2.7, np.abs(r * np.sin(t)) - 1.6), 18.5 - r), 0.3)
    t = turn(0.5)
    f = cut(f, np.maximum(np.hypot(r * np.sin(t), r * np.cos(t) - 12.6) - 4.7, 138 - b.x), 0.3)
    bright.append(skin(b, f, 34000))

    # hammer and trigger
    ham = s.outline(np.vstack([curve([(59.4, 9.4), (61.4, 9.9), (67, 9.6), (72, 7), (76, 4.9), (80, 5.1), (83, 8), (84.6, 9.6)], 40, closed=False), [(87, 9), (86, 0), (80, -10), (60, -15)], curve([(61.4, -12.6), (68, -7.6), (75.4, -5), (76.6, -2), (75, 2), (70, 6), (65, 7.7), (60, 8.5)], 40, closed=False)]))
    b = Block((57, -16, -7), (89, 12, 7), 0.32)
    wide = 3.7 + 1.8 * ramp(70, 62, b.x) * (b.y > 4)
    f = both(flat(b, ham), np.abs(b.z) - wide, 0.7)
    f = f + 0.25 * (np.abs((b.x / 1.3) % 1 - 0.5) < 0.2) * (b.y > 8.6) * (b.x < 68)
    shiny.append(skin(b, f, 7000))
    trig = s.outline(np.vstack([curve([(95.4, -42), (98, -46.6), (101.2, -49.4), (101.9, -56), (104.6, -63), (109, -67.6), (114, -69.8), (118, -70.3)], 50, closed=False), curve([(117.6, -69.6), (113, -67.4), (109, -62.6), (107, -56), (107.6, -49.6), (111.4, -43), (112, -40)], 50, closed=False)]))
    b = Block((94, -72, -6), (120, -39, 6), 0.3)
    shiny.append(skin(b, both(flat(b, trig), np.abs(b.z) - 4.2, 1.8), 7000))
    # screws and pins
    for w in (1, -1):
        shiny.append(screw((134, -36.3, w * 8.4), 3.1, w, 1.9))
        for x, y, q in ((78.2, -27.4, 2.3), (105.4, -35.4, 1.4), (117, -34.3, 1.2)):
            b = Block((x - 4, y - 4, w * 8.4 - 2), (x + 4, y + 4, w * 8.4 + 2), 0.2)
            shiny.append(skin(b, both(np.hypot(b.x - x, b.y - y) - q, np.abs(b.z - w * 8.2) - 1.1, 0.7), 900))
        # medallion in the grip
        b = Block((42, -53, min(w * 9, w * 16)), (59, -36, max(w * 9, w * 16)), 0.25)
        r = np.hypot(b.x - 50.5, b.y + 44.5)
        f = both(r - 6.4, np.abs(b.z * w - 11.4) - 1.7, 0.4)
        f = cut(f, np.maximum(r - 5.6, 12.8 - b.z * w), 0.2)
        medal.append(skin(b, f, 2500))
    ring = []
    for w in (1, -1):
        b = Block((31, -77, min(w * 11, w * 17)), (41, -68, max(w * 11, w * 17)), 0.22)
        r = np.hypot(b.x - 35.7, b.y + 72.7)
        ring.append(skin(b, cut(both(r - 3.1, np.abs(b.z * w - 13.4) - 1.7, 0.4), r - 1.5, 0.3), 1800))
    # the latch on the left that lets the cylinder swing out
    b = Block((83, -17, -16), (99, -3, -7), 0.32)
    f = both(rod(b.x, b.y, b.z * 0, (88, -11, 0), (94, -9, 0), 3.0, 4.4, flat=False), np.abs(b.z + 10.4) - 2.6, 1.0)
    shiny.append(skin(b, f, 2500))

    # sights
    rear = s.outline(rounded([(86.8, 11.6), (86.8, 18.6), (88.4, 19.3), (88.8, 21.8), (89.6, 21.8), (91.2, 19.1), (95, 19), (96.4, 16.7), (103, 16.4), (119, 14.7), (119, 13.6), (93.4, 13.6), (93.2, 11.6)], [0.3, 0.8, 0.3, 0.3, 0.3, 1, 0.8, 1, 2, 0.2, 0.2, 0.2, 0.2]))
    b = Block((85, 10, -9), (121, 23, 9), 0.3)
    f = both(flat(b, rear), np.abs(b.z) - np.interp(b.x, [96, 97.4, 104, 119], [7.2, 4.4, 3.6, 3.2]), 0.4)
    f = cut(f, np.maximum(np.abs(b.z) - 1.5, 18.6 - b.y), 0.2)
    black += [skin(b, f, 8000), screw((89.8, 16.3, 7.2), 2.0, 1, 1.5, 0.7)]
    ramp_ = s.outline(rounded([(226.4, 16.4), (226.6, 17.6), (230, 18.7), (239.4, 21.7), (242.6, 21.6), (244.4, 18), (244.4, 16.4)], [0.2, 0.4, 1, 1.4, 1.2, 0.8, 0.2]))
    b = Block((224, 15, -4), (246, 23, 4), 0.22)
    f = both(flat(b, ramp_), np.abs(b.z) - 1.75, 0.3)
    strip = np.maximum(np.abs(b.y - 18.55 - 0.325 * (b.x - 230.4)) - 0.75, np.abs(b.x - 235.4) - 4.0)
    black.append(skin(b, cut(f, strip, 0.05), 5000))
    orange = skin(b, both(both(f + 0.08, strip - 0.05, 0.05), np.abs(b.z) - 1.7), 1500)
    # the medallions and rings belong to these grips, so they come off with them
    write(f"{out}/python-medals.glb", {"steel": glue(*medal), "brass": glue(*ring)})
    write(f"{out}/python-metal.glb", {"stainless": glue(*bright), "polished": glue(*shiny), "rail": glue(*black), "orange": orange, "bore": bore})


if __name__ == "__main__":
    python357(sys.argv[1])
