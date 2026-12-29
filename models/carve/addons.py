# factory add ons: a pistol light, three sights, a front grip, a stock and a drum. x runs to the muzzle, y up and z to the right,
# in millimetres. the light hangs from its own rail, everything else already sits where it belongs on the ar.
# use: python addons.py folder [names]
import sys

import numpy as np

from kit import TOP, Photo, Slab, box, pair, seat, torx
from plain import glue, skin, tube, write
from sights import LOW, Parts, pane, put, teeth
from solid import Block, bevel, both, cut, join, ramp, rod
from stock import smooth


# a plain round pin or button facing sideways, r wide, from z0 to z1
def pin(x, y, r, z0, z1, soft=0.25, count=1200):
    b = Block((x - r - 1, y - r - 1, z0 - 1), (x + r + 1, y + r + 1, z1 + 1), 0.24)
    return skin(b, both(np.hypot(b.x - x, b.y - y) - r, np.maximum(z0 - b.z, b.z - z1), soft), count, 0.3)


# ---- surefire x300u-b, hanging under a pistol rail. x = 0 is its thumb screw, y = 0 the bottom of the rail ----
def x300(m):
    p = Photo(0, 545, 0, 487, 0.0747, 1)
    X, Y = (lambda v: float(p.x(v))), (lambda v: float(p.y(v)))
    s = Slab((-44, -32), (24, 8), 0.1)
    mid, R = Y(682), 13.75
    # two batteries side by side make the body wide and flat, with a square block on top that takes the rail
    b = Block((X(188), Y(858), -19.5), (X(833), Y(403), 19.5), 0.3)
    az, up = np.abs(b.z), b.y - mid
    oval = np.hypot(np.maximum(az - 8.8, 0), up) - 9.27
    body = both(oval, np.maximum(X(190) - b.x, b.x - X(722)), 3.0)
    top = s.draw(p((190, 640), (190, 485), (318, 485), (360, 407), (790, 407), (830, 482), (830, 532), (712, 532), (700, 640)), [0.3, 2, 0.3, 0.3, 0.3, 0.3, 0.3, 1.5, 0.3])
    block = bevel(s.at(b, top), az - 13.0, 0.35)
    # the front corners of the block are cut off at a slant
    block = np.maximum(block, (az - 13.0 + (b.x - X(745)) * 0.3) * 0.95)
    f = join(body, block, 1.6)
    # the round neck the head screws onto, with a ramp under it
    r = np.hypot(up, b.z)
    neck = both(r - np.interp(b.x, [X(560), X(645), X(752), X(830)], [6.0, 9.27, 12.75, 12.85]), np.maximum(X(560) - b.x, b.x - X(830)), 0.4)
    f = join(f, neck, 0.8)
    # the way the rail slides through, open to the front and the back
    f = cut(f, np.maximum(np.maximum(-b.y, b.y - 9), az - np.interp(b.y, [0, 3.2, 5.0, 6.2], [10.8, 10.8, 9.0, 9.0])), 0.15)
    f = cut(f, np.maximum(np.abs(b.x) - 2.4, np.maximum(np.abs(b.y + 0.9) - 1.4, az - 10.4)), 0.15)
    # the far side of the clamp is a piece of its own, shaped like a t. on this side it's one piece
    tee = s.draw(p((318, 485), (627, 485), (627, 519), (653, 519), (653, 552), (433, 552), (433, 519), (457, 519), (457, 485)), 0.15)
    line = np.maximum(np.abs(s.at(b, tee)) - 0.13, b.z + 11.2)
    f = cut(f, np.maximum(line, b.y - Y(487)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - X(541), b.y - Y(519)) - 2.05, b.z + 9.4), 0.15)
    f = cut(f, np.maximum(np.hypot(b.x - X(224), b.y - Y(517)) - 1.2, 12.5 - az), 0.1)
    m["hard"].append(skin(b, f, 36000, 0.3))
    m["screws"].append(pair(pin(X(224), Y(517), 0.85, 11.8, 12.85, 0.15, 500)))
    # the head: a collar with six long flats, a seam, then the smooth bezel with three shallow scoops
    b = Block((X(828), mid - 15, -15), (X(1282), mid + 15, 15), 0.3)
    r, a = np.hypot(b.y - mid, b.z), np.arctan2(b.y - mid, b.z)
    f = both(r - R, np.maximum(X(833) - b.x, b.x - X(1277)), 0.9)
    flats = np.max([b.z * np.cos(t) + (b.y - mid) * np.sin(t) for t in np.arange(6) * np.pi / 3], axis=0)
    f = np.maximum(f, np.where(b.x < X(996), flats - np.interp(b.x, [X(833), X(845), X(996)], [12.2, 12.85, 13.42]), -9))
    f = cut(f, np.maximum(np.abs(b.x - X(997)) - 0.2, 13.0 - r), 0.1)
    lip = ((a + 0.55) / (2 * np.pi) * 3) % 1 - 0.5
    f = cut(f, both(X(1277) - 1.2 * ramp(0.36, 0.1, np.abs(lip)) - b.x, 10 - r, 0.3), 0.3)
    f = cut(f, np.maximum(r - 11.3, X(1160) - b.x), 0.35)
    m["hard"].append(skin(b, f, 24000, 0.3))
    # reflector, its little led and the window over it
    b = Block((X(1150), mid - 12, -12), (X(1270), mid + 12, 12), 0.3)
    r = np.hypot(b.y - mid, b.z)
    cone = X(1165) + 6.2 * np.clip(r / 11.4, 0, 1) ** 1.7
    m["polished"].append(skin(b, both(np.maximum(b.x - cone, cone - 0.9 - b.x), r - 11.4, 0.1), 5000, 0.3))
    m["gold"].append(skin(b, both(r - 1.6, np.abs(b.x - X(1172)) - 0.7, 0.2), 500, 0.3))
    m["lens"].append(skin(b, both(np.abs(b.x - X(1252)) - 0.6, r - 11.4, 0.1), 1500, 0.3))
    # the cap that closes the battery end
    b = Block((X(146), mid - 11, -19), (X(192), mid + 14, 19), 0.3)
    az, up = np.abs(b.z), b.y - mid
    oval = np.hypot(np.maximum(az - 8.8, 0), up)
    f = both(oval - np.interp(b.x, [X(150), X(162), X(172), X(180)], [8.7, 9.2, 9.2, 8.9]), np.maximum(X(149) - b.x, b.x - X(191)), 0.3)
    f = cut(f, np.maximum(np.abs(b.x - X(178)) - 0.2, 8.4 - oval), 0.08)
    f = np.minimum(f, box(b, (X(174), X(192)), (Y(560), Y(504)), (-7, 7), 0.6))
    m["poly"].append(skin(b, f, 7000, 0.3))
    # a hoop around the switch
    hoop = s.draw(p((176, 508), (150, 508), (95, 522), (58, 552), (44, 610), (38, 700), (42, 770), (58, 797), (90, 804), (176, 806)), [0.3, 2, 3, 3, 4, 6, 2, 1.6, 2, 0.3])
    hole = s.draw(p((149, 572), (125, 575), (86, 610), (76, 690), (82, 745), (120, 768), (149, 776)), [0.4, 1.5, 2, 3, 2, 1.5, 0.4])
    b = Block((X(36), Y(809), -12), (X(178), Y(504), 12), 0.3)
    d = s.at(b, hoop)
    f = cut(both(d, np.abs(b.z) - 10.2, 0.6), s.at(b, hole), 0.3)
    f = cut(f, np.maximum(np.maximum(d + 1.1, 9.5 - np.abs(b.z)), b.x - X(148)), 0.3)
    m["poly"].append(skin(b, f, 14000, 0.3))
    m["screws"] += [pair(pin(X(95), Y(v), 0.8, 9.0, 10.3, 0.2, 400)) for v in (575, 785)]
    # the switch: a wide toggle with ribs on both ends, it turns on a round hub
    lever = s.draw(p((135, 604), (92, 604), (72, 618), (40, 623), (22, 640), (2, 682), (13, 736), (40, 748), (68, 750), (96, 762), (135, 762)), [0.4, 1, 1, 1, 1, 1.4, 1, 1, 1, 1, 0.4])
    b = Block((X(0), Y(766), -17.5), (X(150), Y(600), 17.5), 0.3)
    az = np.abs(b.z)
    d = s.at(b, lever)
    f = both(d, az - 16.2, 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs(((b.y - Y(662)) / (12 * 0.0747)) % 1 - 0.5) * 0.9 - 0.2, 15.7 - az), np.maximum(np.maximum(X(34) - b.x, b.x - X(134)), np.abs(b.y - Y(681)) - 1.75)), 0.08)
    # the upper corner is scooped away on both ends
    scoop = s.draw(p((0, 655), (22, 648), (60, 648), (102, 622), (92, 610), (60, 580), (0, 580)), 0.5)
    f = cut(f, np.maximum(s.at(b, scoop), 14.6 - az), 0.3)
    # it's narrow in the middle, so there's room for a finger from either side
    f = cut(f, both(az - 7.5, X(52) - 0.02 * b.z ** 2 - b.x, 1.5) + 99 * (b.x > X(60)), 0.6)
    f = np.minimum(f, both(np.hypot(b.y - Y(683), b.z) - 5.4, np.maximum(X(120) - b.x, b.x - X(150)), 0.2))
    m["poly"].append(skin(b, f, 13000, 0.3))
    # the latch under the back
    latch = s.draw(p((166, 800), (330, 800), (354, 807), (320, 820), (295, 844), (268, 872), (182, 872), (166, 856)), [0.3, 0.3, 0.5, 3, 2, 0.4, 1.3, 1.3])
    nib = s.draw(p((144, 827), (160, 806), (190, 806), (190, 836), (156, 836)), 0.4)
    b = Block((X(142), Y(875), -9), (X(356), Y(797), 9), 0.26)
    az = np.abs(b.z)
    f = np.minimum(both(s.at(b, latch), az - 7.6, 0.4), both(s.at(b, nib), az - 5.6, 0.3))
    f = cut(f, np.hypot(b.x - X(267), b.y - Y(838)) - 0.92, 0.12)
    f = cut(f, np.maximum(np.hypot(b.x - X(208), b.y - Y(829)) - 1.1, 7.2 - az), 0.1)
    m["hard"].append(skin(b, f, 5000, 0.3))
    m["screws"].append(pair(pin(X(208), Y(829), 0.75, 6.6, 7.6, 0.15, 400)))
    # the big thumb screw with its toothed edge, dished middle and coin slot
    b = Block((-7, Y(512) - 7, 12), (7, Y(512) + 7, 19), 0.2)
    q, a = np.hypot(b.x, b.y - Y(512)), np.arctan2(b.y - Y(512), b.x)
    f = bevel(q - 5.8 + 0.42 * (1 - np.clip(teeth(a, 5.8, 36) / 0.5, 0, 1)), np.maximum(13.4 - b.z, b.z - 18.0), 0.35)
    f = np.minimum(f, np.maximum(q - 3.6, np.abs(b.z - 13) - 1.0))
    f = cut(f, np.maximum(q - 2.9, 17.9 - 0.5 * (1 - (q / 2.9) ** 2) - b.z), 0.05)
    f = cut(f, np.maximum(np.abs(b.x * 0.966 - (b.y - Y(512)) * 0.259) - 0.68, 16.5 - b.z), 0.1)
    m["steel"].append(skin(b, f, 9000, 0.25))

# a cap with two toothed rings, standing up from its own bottom at y = 0
def cap(r=9.1, tall=11.4):
    b = Block((-r - 2, -4, -r - 2), (r + 2, tall + 1, r + 2), 0.24)
    q, a = np.hypot(b.x, b.z), np.arctan2(b.x, b.z)
    f = both(q - r - 0.7, np.maximum(-4 - b.y, b.y - 3.4), 0.2)
    ring = lambda y0, y1: bevel(q - r - 1.3 + 0.4 * (1 - np.clip(teeth(a, r + 1.3, 60) / 0.35, 0, 1)), np.maximum(y0 - b.y, b.y - y1), 0.3)
    f = np.minimum(f, both(q - r - 0.4, np.maximum(-b.y, b.y - 6), 0.1))
    f = np.minimum(np.minimum(f, ring(3.2, 5.0)), ring(5.7, 9.2))
    f = np.minimum(f, both(q - r, np.maximum(-b.y, b.y - tall), 1.1))
    return skin(b, f, 7000, 0.25)


# a mesh that points up, laid over so it points to the right
over = lambda p: {**p, "pos": p["pos"][:, [0, 2, 1]] * [1, -1, 1], "nor": p["nor"][:, [0, 2, 1]] * [1, -1, 1]}


# ---- trijicon ta31, 5.93 inches long, read off the maker's side photo, on a flat top mount ----
def acog(m):
    k = 0.1425
    p = Photo(266, 362, TOP + LOW, 458, k, 1)
    X, Y = (lambda v: float(p.x(v))), (lambda v: float(p.y(v)))
    s = Slab((262, TOP - 2), (420, TOP + 76), 0.14)
    eye = TOP + LOW
    # eyepiece: a fat rim, a rubbed in step and the tube
    b = Block((X(360), eye - 17, -17.5), (X(600), eye + 17, 17.5), 0.34)
    r, a = np.hypot(b.y - eye, b.z), np.arctan2(b.y - eye, b.z)
    prof = np.array([(362, 86), (367, 97), (378, 106), (392, 110), (404, 110), (408, 106.4), (452, 105.4), (462, 107), (478, 107), (486, 108.6), (600, 108.6)])
    f = both(r - np.interp(b.x, p.x(prof[:, 0]), prof[:, 1] * k), np.maximum(X(362) - b.x, b.x - X(600)), 0.4)
    # the flat tab on each side that keys the rubber eyecup
    f = join(f, both(both(np.abs(b.x - X(434)) - 41 * k, np.abs(b.y - Y(475)) - 21 * k, 1.2), np.abs(b.z) - 16.3, 0.5), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(447)) - 0.45, np.abs(b.x - X(432)) - 5.6), 14.4 - np.abs(b.z)), 0.15)
    f = cut(f, np.maximum(r - 11.6, b.x - X(420)), 0.5)
    m["hard"].append(skin(b, f, 11000))
    m["lens"].append(put(pane(X(378), 11.9, -1, 0.8), y=eye))
    # the seam where the two halves bolt together, with an ear on every corner
    b = Block((X(568), Y(612), -21), (X(702), Y(312), 21), 0.36)
    az, r = np.abs(b.z), np.hypot(b.y - eye, b.z)
    f = both(r - 116 * k - 0.05 * np.abs(b.x - X(625)), np.maximum(X(574) - b.x, b.x - X(662)), 2.4)
    long = np.maximum(X(584) - b.x, b.x - X(688))
    f = join(f, both(np.hypot(b.y - Y(358), az - 13.6) - 5.5, long, 1.2), 2.2)
    f = join(f, both(np.hypot(b.y - Y(580), az - 13.0) - 4.2, long, 1.2), 2.2)
    f = join(f, both(both(np.abs(b.y - Y(337)) - 2.6, az - 14, 0.5), long, 1.2), 1.6)
    f = cut(f, np.maximum(np.abs(b.x - X(612)) - 0.16, -0.45 - f), 0.1)
    for y, z in ((372, 14.2), (580, 13.2)):
        f = cut(f, np.maximum(np.hypot(b.y - Y(y), az - z) - 1.7, X(676) - b.x), 0.2)
    m["hard"].append(skin(b, f, 15000))
    for y, z in ((376, 14.4), (583, 13.2)):
        b = Block((X(558), Y(y) - 4, z - 4), (X(590), Y(y) + 4, z + 4), 0.22)
        q, a = np.hypot(b.y - Y(y), b.z - z), np.arctan2(b.y - Y(y), b.z - z)
        f = both(q - 2.7 + 0.22 * (teeth(a, 2.7, 22) < 0.2), np.maximum(X(560) - b.x, b.x - X(588)), 0.25)
        f = cut(f, np.maximum(np.max([np.abs((b.y - Y(y)) * np.cos(t) + (b.z - z) * np.sin(t)) for t in np.arange(3) * np.pi / 3], axis=0) - 1.2, b.x - X(572)), 0.05)
        m["screws"].append(pair(skin(b, f, 1500, 0.25)))
    # the housing: tube, prism box and bell, cut off at a slant in front
    b = Block((X(655), Y(640), -23), (X(1420), Y(246), 23), 0.4)
    az, h = np.abs(b.z), b.y - eye
    r = np.hypot(h, b.z)
    f = both(r - np.interp(b.x, p.x([655, 700, 760, 1090, 1137]), np.array([109, 109, 109, 134, 150]) * k), np.maximum(X(655) - b.x, b.x - X(1200)), 0.5)
    # the prism box has flat sides that spread toward the front
    side = s.draw(p((764, 400), (850, 420), (1080, 385), (1137, 350), (1137, 604), (1080, 592), (850, 566), (764, 540)), 1.5)
    f = join(f, both(s.at(b, side), az - np.interp(b.x, p.x([700, 860, 1137]), [13.0, 15.4, 20.6]), 1.6), 1.6)
    hood = s.draw(p((1125, 640), (1125, 250), (1370, 250), (1415, 296), (1400, 335), (1290, 555), (1273, 600), (1266, 640)), [0.4, 0.4, 4, 4, 5, 9, 3, 0.4])
    bell = both(r - 150 * k, s.at(b, hood), 0.9)
    f = join(f, bell, 1.0)
    # the ridge on top that holds the light pipe, its horns reach past the bell
    ridge = s.draw(p((850, 470), (850, 402), (955, 384), (963, 362), (1100, 330), (1290, 276), (1368, 252), (1398, 264), (1415, 296), (1396, 338), (1340, 345), (1100, 420), (900, 440)), [1, 2, 1, 1, 9, 9, 4, 3, 4, 3, 5, 5, 5])
    wide = np.interp(b.y, [Y(420), Y(340), Y(300), Y(250)], [17.0, 15.0, 10.6, 8.2])
    wide = np.minimum(wide, np.interp(b.x, p.x([850, 1137]), [13.2, 18.0]))
    f = join(f, both(s.at(b, ridge), np.abs(b.z - 0.8) - wide, 1.6), 2.2)
    # bosses for the two dials, and the plain round one on the far side
    f = join(f, both(np.hypot(b.x - X(801), b.z) - 69 * k, np.maximum(eye - b.y, b.y - Y(338)), 0.3), 1.6)
    f = join(f, both(np.hypot(b.x - X(786), b.y - Y(493)) - 72 * k, np.maximum(-b.z, b.z - 16.6), 0.4), 1.4)
    f = join(f, both(np.hypot(b.x - X(804), b.y - Y(490)) - 45 * k, np.maximum(b.z, -b.z - 17.6), 0.8), 1.2)
    f = join(f, both(both(np.maximum(X(760) - b.x, b.x - X(850)), np.maximum(Y(616) - b.y, b.y - eye), 3), az - 8.2, 1.5), 1.6)
    # shallow three cornered panels behind the front rim
    panel = s.draw(p((1262, 350), (1360, 341), (1350, 366), (1276, 522), (1262, 535)), [1, 1.6, 1.6, 2, 1])
    f = cut(f, np.maximum(s.at(b, panel), 20.6 - r), 0.4)
    # the light pipe's groove, a bit left of the middle
    drop = np.interp(b.x, p.x([845, 900, 1000, 1100, 1200, 1290, 1345]), p.y([384, 362, 328, 305, 288, 281, 283]))
    f = cut(f, np.maximum(np.maximum(np.abs(b.z + 4.6) - 3.35, drop - b.y), X(850) - b.x), 0.3)
    # the way through, with rings cut inside against glare
    f = cut(f, np.maximum(r - 18.2 + 0.3 * np.cos((b.x - X(1200)) * 2 * np.pi / 1.4), X(1200) - b.x), 0.4)
    m["hard"].append(skin(b, f, 42000))
    m["lens"].append(put(pane(X(1262), 18.5, 1, 1.6), y=eye))
    for v in (802, 786):
        m["hard"].append(put(cap(), x=X(v), y=Y(337)) if v == 802 else put(over(cap()), x=X(v), y=Y(493), z=15.8))
    m["screws"].append(pair(pin(X(1393), Y(302), 0.8, 7.2, 9.0, 0.1, 300)))
    # the clear light pipe with the red core inside
    way = np.array([(845, 384), (900, 362), (1000, 328), (1100, 305), (1200, 288), (1290, 281), (1340, 283)], float)
    x = np.linspace(845, 1340, 70)
    line = np.column_stack([p.x(x), p.y(np.interp(x, way[:, 0], way[:, 1])), np.full(70, -4.6)])
    line[:, 1] = np.convolve(np.pad(line[:, 1], 4, mode="reflect", reflect_type="odd"), np.ones(9) / 9, mode="valid")
    m["window"].append(tube(line, 3.1, 22))
    m["orange"].append(tube(line, 1.35, 14))
    # the foot, with a sight tunnel all the way through that comes out as a trough at the toe
    foot = s.draw(p((793, 560), (793, 693), (1417, 693), (1417, 660), (1400, 644), (1325, 638), (1290, 618), (1262, 570)), [0.3, 0.3, 0.6, 1.4, 1.4, 6, 6, 1])
    b = Block((X(790), Y(696), -10), (X(1420), Y(562), 10), 0.32)
    az = np.abs(b.z)
    f = both(s.at(b, foot), az - np.interp(b.y, p.y([693, 680, 678, 640, 600]), [5.0, 7.2, 7.2, 7.0, 8.0]), 0.4)
    f = cut(f, np.hypot(b.y - Y(648), b.z) - 4.2, 0.3)
    f = cut(f, both(az - 4.2, Y(648) - b.y, 0.1) + 99 * (b.x < X(1290)), 0.3)
    m["hard"].append(skin(b, f, 12000))
    # the mount between the foot and the rail: a channel, a clamp bar on the left and two big thumb nuts
    x0, x1 = X(812), X(1232)
    b = Block((x0 - 1, TOP - 10, -20), (x1 + 1, TOP + 13, 16), 0.32)
    h, ends = b.y - TOP, np.maximum(x0 - b.x, b.x - x1)
    f = bevel(bevel(np.maximum(-12.6 - b.z, b.z - 13.6), h - 10.4, 1.6), np.maximum(ends, -8.8 - h), 0.5)
    f = cut(f, np.maximum(np.abs(b.z) - np.interp(h, [5.6, 7.4], [5.2, 7.4]), 5.6 - h), 0.1)
    f = np.maximum(f, np.where(h > -0.4, -99, -b.z - 7.0))
    bar = bevel(bevel(np.maximum(-16.4 - b.z, b.z + 9.4), np.maximum(h - 3.4, -8.8 - h), 1.4), ends, 0.6)
    f = cut(np.minimum(f, bar), seat(b), 0.12)
    f = cut(f, np.maximum(np.abs(h - 3.5) - 0.14, b.z + 12.0), 0.05)
    m["hard"].append(skin(b, f, 13000))
    for x in (x0 + 13, x1 - 13):
        b = Block((x - 9, TOP - 12, -25), (x + 9, TOP + 6, -15), 0.26)
        q, a = np.hypot(b.x - x, b.y - TOP + 3.2), np.arctan2(b.y - TOP + 3.2, b.x - x)
        f = bevel(q - 7.6 + 0.5 * (1 - np.clip(teeth(a, 7.6, 34) / 0.5, 0, 1)), np.maximum(-23.4 - b.z, b.z + 16.3), 0.6)
        f = cut(f, np.maximum(np.abs((b.x - x) * 0.94 + (b.y - TOP + 3.2) * 0.34) - 0.9, b.z + 21.4), 0.1)
        m["hard"].append(skin(b, f, 3600, 0.25))
        m["screws"].append(torx(x, TOP - 3.2, 13.4, 2.4, 1))


# ---- holosun hs510c on its quick release mount. 3.3 inches long, 1.68 wide, 1.78 tall without the mount ----
# the photos look down on it a bit, so how far a spot sits from the middle moves it up or down in the picture
def spot(px, py, z):
    return 316 + (px - 90) * 0.102, TOP + 50.7 - ((py - 190) * 0.102 - z * 0.24) / 0.97


def hs510c(m):
    s = Slab((310, TOP - 12), (406, TOP + 56), 0.12)
    on = lambda z, *pts: [spot(a, c, z) for a, c in pts]
    X = lambda v: spot(v, 0, 0)[0]
    low, deck = TOP + 5.5, TOP + 21.0
    b = Block((315, low - 1, -22.4), (401, TOP + 52, 22.4), 0.3)
    az, h = np.abs(b.z), b.y - TOP
    front = [spot(843, 190, 0), spot(865, 290, 15), spot(885, 390, 19), spot(905, 490, 20), spot(912, 530, 21), (X(912), TOP + 12), (X(909), low)]
    back = [spot(410, 535, 20), spot(460, 500, 20), spot(500, 470, 19.5), spot(550, 400, 19), spot(575, 340, 18), spot(590, 290, 15), spot(592, 190, 0)]
    # the hood, an arch with straight sides
    hood = s.draw(front + [(X(380), low), (X(380), TOP + 18.2)] + back, [0.5, 14, 14, 9, 1, 1, 0.3, 0.3, 0.5, 0.5, 6, 8, 12, 12, 9, 0.5])
    arch = lambda off: both(az - np.interp(h, [17, 21, 34, 51], [21.2, 20.0, 18.9, 17.0]) + off, h - 50.7 + off + 0.008 * b.z ** 2, 10 - off)
    f = both(s.at(b, hood), arch(0), 0.35)
    # the low body behind it, with a step down each side and big slanted corners at the back
    tail = s.draw([(X(104), low), (X(92), TOP + 16.5), (X(101), TOP + 20.6), (X(108), deck), (X(640), deck), (X(640), low)], [0.4, 1, 1, 1, 0.3, 0.3])
    wide = np.interp(h, [17.2, 18.0, 18.6, 19.4, 19.9, 21.0], [20.6, 18.8, 18.6, 16.6, 16.4, 14.6])
    g = both(s.at(b, tail), az - wide, 0.3)
    g = np.maximum(g, (az - 21.4 + (X(172) - b.x) * 0.95 + (h - 21) * 0.32) * 0.70)
    f = join(f, g, 0.3)
    # the solar cell sits in a pit between the two
    pit = both(both(np.maximum(X(302) - b.x, b.x - X(560)), np.abs(b.z) - 13.4, 1.2), deck - 5.6 - b.y, 0.4)
    f = cut(f, pit, 0.25)
    # the opening you look through, and a wider frame around it in front
    hole = both(arch(3.0), 24.0 - h, 3.5)
    f = cut(f, np.maximum(hole, X(470) - b.x), 0.3)
    ledge = np.maximum(both(arch(1.8), 22.6 - h, 3.5), np.interp(b.y, *np.array(front[:5])[::-1, ::-1].T) - 1.6 - b.x)
    f = cut(f, ledge, 0.2)
    # a shallow panel under the window
    f = cut(f, np.maximum(both(az - 16.6, np.abs(h - 13.4) - 4.6, 0.8), X(912) - 0.6 - b.x), 0.2)
    # the seam where the hood piece is bolted on
    seam = s.draw(on(21, (342, 700), (342, 620), (356, 588), (384, 547)) + [(390, TOP + 18.5), (390, TOP + 2)], [0.3, 2, 3, 0.3, 0.3, 0.3])
    f = cut(f, np.maximum(np.maximum(np.abs(s.at(b, seam)) - 0.16, 19.9 - az), np.maximum(h - 18.4, b.x - X(388))), 0.08)
    # right side: the battery drawer with its two screws and a small notch over it
    pill = lambda r: np.hypot(np.maximum(np.abs(b.x - X(645)) - 14.8, 0), h - 11.0) - r
    f = cut(f, np.maximum(pill(4.4), 19.6 - b.z), 0.2)
    f = np.minimum(f, both(np.maximum(pill(3.7), 18 - b.z), b.z - 21.2 + 0.03 * (h - 11) ** 2, 0.3))
    f = cut(f, np.maximum(both(np.abs(b.x - X(643)) - 6.6, np.abs(h - 15.6) - 1.5, 0.8), 20.2 - b.z), 0.1)
    # left side: a six sided pocket with a raised pad for the two buttons
    six = s.draw(on(21, (802, 620), (750, 562), (522, 562), (460, 625), (468, 655), (810, 655)), 1.0)
    f = cut(f, np.maximum(s.at(b, six), b.z + 19.8), 0.2)
    f = np.minimum(f, both(np.maximum(s.at(b, six) + 0.7, b.z + 18), -b.z - 21.3, 0.35))
    for v in (711, 569):
        f = cut(f, np.maximum(np.hypot(b.x - X(v), h - 10.9) - 4.15, b.z + 20.2), 0.1)
    # holes for the side screws and the two adjusters
    for v, y, r, w in ((418, 10.7, 3.0, 1), (868, 10.2, 3.0, 1), (870, 9.6, 3.0, -1), (412, 9.9, 3.0, -1), (201, 13.2, 4.0, 1), (500, 11.0, 2.9, 1), (790, 11.0, 2.9, 1)):
        f = cut(f, np.maximum(np.hypot(b.x - X(v), h - y) - r, 20.3 - b.z * w), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - X(158), b.z) - 4.2, 20.5 - h), 0.1)
    m["hard"].append(skin(b, f, 56000, 0.3))
    m["screws"] += [torx(X(v), TOP + y, w * 19.9, 2.8, w) for v, y, w in ((418, 10.7, 1), (868, 10.2, 1), (870, 9.6, -1), (412, 9.9, -1), (500, 11.0, 1), (790, 11.0, 1))]

    # an adjuster: a disc with a coin slot and two tiny dimples
    def dial(r):
        b = Block((-r - 1, -2, -r - 1), (r + 1, 1, r + 1), 0.18)
        q = np.hypot(b.x, b.z)
        f = both(q - r, np.abs(b.y + 0.6) - 0.6, 0.15)
        f = cut(f, np.maximum(np.abs(q - r * 0.56) - 0.1, -0.2 - b.y), 0.05)
        f = cut(f, np.maximum(np.hypot(np.maximum(np.abs(b.x * 0.55 - b.z * 0.83) - 1.7, 0), b.x * 0.83 + b.z * 0.55) - 0.5, -0.7 - b.y), 0.05)
        for w in (1, -1):
            f = cut(f, np.maximum(np.hypot(b.x + 1.6 * w, b.z - 2.7 * w) - 0.35, -0.4 - b.y), 0.03)
        return skin(b, f, 3000, 0.2)
    m["screws"].append(put(dial(3.95), x=X(158), y=deck - 0.1))
    m["screws"].append(put(over(dial(3.8)), x=X(201), y=TOP + 13.2, z=20.7))
    # plus and minus
    for v, plus in ((711, True), (569, False)):
        b = Block((X(v) - 5, TOP + 6, -22.4), (X(v) + 5, TOP + 16, -19), 0.2)
        u, w = b.x - X(v), b.y - TOP - 10.9
        bar = np.maximum(np.abs(u) - 2.9, np.abs(w) - 0.6)
        bar = np.minimum(bar, np.maximum(np.abs(w) - 2.9, np.abs(u) - 0.6)) if plus else bar
        f = both(np.hypot(u, w) - 3.85, np.maximum(b.z + 19.6, -21.5 - b.z), 0.4)
        f = np.minimum(f, np.maximum(bar, np.abs(b.z + 21.5) - 0.25))
        m["button"].append(skin(b, f, 2600, 0.25))
    # the solar cell and the amber glass
    b = Block((X(300), deck - 7, -14), (X(562), deck - 3, 14), 0.4)
    m["glass"].append(skin(b, both(both(np.maximum(X(304) - b.x, b.x - X(556)), np.abs(b.z) - 13.2, 1), np.abs(b.y - deck + 5.4) - 0.5, 0.1), 1200, 0.2))
    b = Block((X(780), TOP + 22, -18), (X(900), TOP + 49, 18), 0.34)
    h = b.y - TOP
    lean = np.interp(b.y, *np.array(front[:5])[::-1, ::-1].T) - 3.4 - 0.004 * (b.z ** 2 + (h - 35.8) ** 2)
    inside = both(both(np.abs(b.z) - np.interp(h, [21, 34, 51], [20.0, 18.9, 17.0]) + 2.7, h - 48.0 + 0.008 * b.z ** 2, 7), 23.7 - h, 3.5)
    m["window"].append(skin(b, both(np.abs(b.x - lean) - 0.8, inside, 0.1), 6000, 0.2))
    # the mount: a plate, fixed claws, and a gap on the right for the sliding jaw
    foot = s.draw([(X(108), low + 0.2), (X(108), TOP + 2.8), (X(180), TOP + 1.6), (X(212), TOP + 0.4), (X(268), TOP - 8.7), (X(818), TOP - 8.7), (X(874), TOP - 0.6), (X(897), TOP + 2.2), (X(898), low + 0.2)], [0.3, 0.8, 2, 2, 0.5, 0.5, 2, 1, 0.3])
    b = Block((X(104), TOP - 10, -20.4), (X(902), low + 1, 20.4), 0.3)
    az, h = np.abs(b.z), b.y - TOP
    f = both(s.at(b, foot), az - np.interp(h, [-8.7, -5, 0.5, 2.6, 5.5], [13.2, 16.2, 17.2, 19.4, 19.8]), 0.4)
    f = cut(f, np.maximum(np.maximum(X(430) - b.x, b.x - X(702)), np.maximum(6 - b.z, h - 3.0)), 0.3)
    f = cut(f, np.maximum(np.maximum(b.x - X(431), 9 - b.z), h - 0.6), 0.3)
    f = cut(f, both(np.abs(b.x - X(569)) - 7.8 - 0.5 * h, np.maximum(b.z + 15.2, 1.4 - h), 0.3), 0.2)
    f = cut(f, np.maximum(np.hypot(b.x - X(569), h + 3.9) - 5.2, b.z + 13.6), 0.15)
    f = cut(f, seat(b), 0.12)
    m["hard"].append(skin(b, f, 14000, 0.3))
    b = Block((X(569) - 6, TOP - 10, -18), (X(569) + 6, TOP + 2, -12), 0.2)
    q, a = np.hypot(b.x - X(569), b.y - TOP + 3.9), np.arctan2(b.y - TOP + 3.9, b.x - X(569))
    f = both(q - 4.95, np.maximum(-16.9 + 0.09 * q - b.z, b.z + 13), 0.3)
    m["screws"].append(skin(b, cut(f, np.maximum(q - 1.15 - 0.22 * np.cos(6 * a), b.z + 15), 0.06), 3000, 0.25))
    # the sliding jaw
    b = Block((X(428), TOP - 10, 5), (X(704), TOP + 5, 20), 0.28)
    h = b.y - TOP
    f = both(both(np.abs(b.x - X(567)) - 13.0, np.maximum(-8.3 - h, h - 1.4), 0.8), np.maximum(8 - b.z, b.z - 16.4), 0.5)
    f = cut(f, both(np.abs(b.x - X(662)) - 2.9, np.maximum(np.abs(h + 3.0) - 3.2, 14.6 - b.z), 0.8), 0.3)
    m["hard"].append(skin(b, cut(f, seat(b), 0.12), 6000, 0.3))
    # the lever: ribbed grip at the back, a fork at the front that turns on an upright pin
    arm = s.draw([(X(194), TOP - 5.9), (X(194), TOP - 0.2), (X(206), TOP + 0.5), (X(520), TOP + 0.3), (X(545), TOP + 1.6), (X(592), TOP + 1.6), (X(592), TOP - 7.2), (X(545), TOP - 7.2), (X(520), TOP - 5.9)], [0.6, 0.6, 0.8, 1.5, 0.8, 0.8, 0.8, 0.8, 1.5])
    b = Block((X(190), TOP - 9, 14), (X(598), TOP + 3, 26), 0.26)
    h = b.y - TOP
    bow = np.interp(b.x, [X(194), X(300), X(440), X(545), X(592)], [23.6, 23.2, 22.0, 22.2, 21.4])
    f = both(s.at(b, arm), np.maximum(b.z - bow, bow - 4.6 - b.z), 0.5)
    f = cut(f, np.maximum(np.maximum(np.abs((b.x - X(212)) / 1.62 % 1 - 0.5) * 1.62 - 0.35, bow - 0.45 - b.z), np.maximum(X(206) - b.x, b.x - X(424))), 0.15)
    f = cut(f, np.maximum(both(np.abs(b.x - X(242)) - 3.0, np.abs(h + 2.7) - 1.25, 0.5), bow - 1.6 - b.z), 0.1)
    f = cut(f, np.maximum(np.abs(h + 2.8) - 1.7, np.maximum(X(532) - b.x, bow - 3.4 - b.z)), 0.2)
    m["hard"].append(skin(b, f, 12000, 0.3))
    b = Block((X(194), TOP - 6, 18), (X(270), TOP + 1, 25), 0.24)
    m["steel"].append(skin(b, box(b, (X(218), X(249)), (TOP - 3.6, TOP - 1.8), (20, 23.1), 0.3), 700, 0.25))
    b = Block((X(563) - 4, TOP - 9, 14), (X(563) + 4, TOP + 3, 24), 0.24)
    f = both(np.hypot(b.x - X(563), b.z - 19.0) - 2.9, np.abs(b.y - TOP + 2.8) - 1.6, 0.4)
    f = np.minimum(f, both(np.hypot(b.x - X(563), b.z - 19.0) - 1.5, np.maximum(TOP - 6.8 - b.y, b.y - TOP - 2.0), 0.3))
    m["steel"].append(skin(b, f, 2200, 0.25))


# ---- aimpoint micro t-2 without its flip covers, 68 mm long, on a scalarworks mount that holds the dot 1.93 in over the rail ----
def t2(m):
    p = Photo(360, 500, TOP + 49.0, 370, 0.112)
    X, Y = (lambda v: float(p.x(v))), (lambda v: float(p.y(v)))
    s = Slab((316, TOP - 10), (400, TOP + 74), 0.12)
    eye = TOP + 49.0
    x0, x1 = X(733), X(271)
    b = Block((325, eye - 16, -17), (395, eye + 22.5, 18.5), 0.3)
    u, z, r = b.y - eye, b.z, np.hypot(b.y - eye, b.z)
    ends = np.maximum(x0 - b.x, b.x - x1)
    # round on top, straight sides that come in toward a flat bottom
    left = np.interp(u, [-13.7, -9, -4, 0, 3, 6, 8], [12.0, 13.4, 14.7, 15.1, 14.7, 13.4, 12.2])
    f = join(r - 14.6, both(np.abs(z) - left, np.maximum(u - 8, -13.7 - u), 0.5), 1.5)
    f = both(f, np.maximum(-13.7 - u, u - 14.0), 0.4)
    # the square shoulder on the right that carries the dials
    side = both(np.maximum(z - 15.9, -z), np.maximum(u - 13.8, -13.7 - u), 0.6)
    side = np.maximum(side, (z + (u - 8.0) * 0.8 - 15.9) * 0.78 - 99 * (b.x > 356))
    f = join(f, side, 0.5)
    f = bevel(f, ends, 0.7)
    # the raised bump around the top dial
    top = s.draw(p((285, 300), (290, 243), (430, 230), (480, 224), (512, 206), (542, 183), (703, 183), (716, 208), (731, 260), (731, 300)), [0.5, 1, 20, 6, 6, 1, 1, 6, 3, 0.5])
    neck = np.interp(b.y, p.y([300, 250, 225, 205, 183]), [11.4, 9.6, 7.2, 6.5, 6.4])
    f = join(f, both(s.at(b, top), np.abs(z) - neck, 0.5), 1.6)
    f = cut(f, np.maximum(np.abs(b.x - X(627)) - 47 * 0.112, Y(238) - b.y), 0.2)
    # rims at both ends with grooves for the covers
    f = np.minimum(f, both(r - 13.6, np.maximum(326.4 - b.x, b.x - 340), 0.7))
    f = np.minimum(f, both(r - 14.0, np.maximum(380 - b.x, b.x - 394.4), 0.7))
    for x, q in ((x0 - 1.0, 13.0), (x1 + 1.1, 13.3)):
        f = cut(f, np.maximum(np.abs(b.x - x) - 0.45, q - r), 0.12)
    f = cut(f, r - 10.0, 0.4)
    f = cut(f, np.maximum(r - 12.2, b.x - 328.4), 0.4)
    f = cut(f, np.maximum(r - 12.4, 391.8 - b.x), 0.4)
    # seats for the side dials
    f = cut(f, np.maximum(np.hypot(b.x - X(627), u) - 6.9, 15.1 - z), 0.15)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 360) - 24, np.abs(u + 13.2) - 0.16), 11.0 - np.abs(z)), 0.05)
    m["hard"].append(skin(b, f, 40000, 0.3))
    m["ruby"].append(put(pane(388.6, 10.4, 1, 1.0), y=eye))
    m["lens"].append(put(pane(331.4, 10.4, -1, 0.8), y=eye))

    # a small ribbed cap for windage and elevation
    def nub(r, tall):
        b = Block((-r - 1, -2, -r - 1), (r + 1, tall + 1, r + 1), 0.2)
        q, a = np.hypot(b.x, b.z), np.arctan2(b.x, b.z)
        f = bevel(q - r + 0.45 * (1 - np.clip(teeth(a, r, 40) / 0.4, 0, 1)), np.maximum(0.8 - b.y, b.y - tall), 0.35)
        f = np.minimum(f, np.maximum(q - r + 0.6, np.abs(b.y) - 1.4))
        return skin(b, cut(f, np.maximum(q - r + 1.4, tall - 0.25 - b.y), 0.1), 5000, 0.25)
    m["button"].append(put(nub(4.95, 5.4), x=X(627), y=Y(238)))
    m["button"].append(put(over(nub(6.4, 5.0)), x=X(627), y=eye, z=15.3))
    # the big brightness dial, covered in small points, with the battery lid in the middle
    b = Block((370.4 - 15, eye - 15, 14.5), (370.4 + 15, eye + 15, 26.6), 0.24)
    q, a = np.hypot(b.x - 370.4, b.y - eye), np.arctan2(b.y - eye, b.x - 370.4)
    f = both(q - 12.7, np.maximum(15 - b.z, b.z - 24.6), 0.3)
    n = 58
    wave = np.minimum(teeth(a + (b.z - 21.6) / 13.6, 13.6, n), teeth(a - (b.z - 21.6) / 13.6, 13.6, n))
    f = np.minimum(f, both(q - 13.7 + 0.45 * (1 - np.clip(wave / 0.4, 0, 1)), np.maximum(18.4 - b.z, b.z - 24.8), 0.4))
    f = np.minimum(f, both(q - 11.6, np.maximum(20 - b.z, b.z - 25.6), 0.5))
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 370.4) - 0.8, q - 8), 24.8 - b.z), 0.1)
    m["button"].append(skin(b, f, 18000, 0.25))
    # the mount: two windows through it, one from the side and one along the rail
    shape = s.draw(p((312, 492), (310, 545), (326, 572), (342, 606), (452, 878), (797, 878), (801, 850), (801, 562), (714, 505), (708, 492)), [0.3, 2, 2, 3, 0.4, 0.4, 0.4, 0.6, 0.6, 0.3])
    window = s.draw(p((408, 580), (425, 533), (612, 533), (715, 596), (715, 786), (490, 786)), [3, 3.4, 4, 4, 3, 2.6])
    b = Block((X(804), TOP - 8, -19), (X(302), Y(486), 19), 0.3)
    az, h = np.abs(b.z), b.y - TOP
    wide = np.interp(b.y, p.y([878, 862, 735, 690, 480]), [15.8, 17.3, 17.3, 12.5, 12.4])
    f = both(s.at(b, shape), az - wide, 0.35)
    f = cut(f, s.at(b, window), 0.3)
    tunnel = both(az - 8.2, np.maximum(b.y - Y(533), 3.6 - h), 2.4)
    f = cut(f, tunnel, 0.4)
    # the sight's own foot drops into the top
    f = cut(f, np.maximum(az - 6.6, Y(500) - b.y), 0.1)
    f = cut(f, seat(b), 0.12)
    # the seam of the clamp on the right, and the pocket for the nut on the left
    line = np.maximum(np.abs(b.z - 13.4) - 0.15, np.abs(h + 0.2) - 5.2)
    line = np.minimum(line, np.maximum(np.abs(h - 5.0) - 0.15, 13.3 - b.z))
    f = cut(f, line, 0.05)
    nx, ny = X(601), Y(812)
    f = cut(f, np.maximum(np.abs(b.x - nx) - 7.7, np.maximum(b.z + 12.4, h - 9)), 0.2)
    f = cut(f, np.maximum(np.hypot(b.z + 15.0, h - 0.4) - 1.3, b.x - X(770)), 0.12)
    m["hard"].append(skin(b, f, 26000, 0.3))
    m["screws"].append(pin(nx, ny, 3.0, -13.4, -8, 0.2, 500))
    # the click nut, scalloped like a gear with a dished face
    b = Block((nx - 8, ny - 8, -19.6), (nx + 8, ny + 8, -12), 0.2)
    q, a = np.hypot(b.x - nx, b.y - ny), np.arctan2(b.y - ny, b.x - nx)
    f = bevel(q - 7.1 + 0.7 * np.clip(1 - teeth(a, 7.1, 20) / 0.85, 0, 1) ** 0.7, np.maximum(-18.6 - b.z, b.z + 13.0), 0.4)
    f = cut(f, np.maximum(q - 5.7, b.z + 18.0), 0.15)
    f = cut(f, np.maximum(np.max([np.abs((b.x - nx) * np.cos(t) + (b.y - ny) * np.sin(t)) for t in np.arange(3) * np.pi / 3], axis=0) - 1.3, b.z + 14.5), 0.08)
    m["hard"].append(skin(b, f, 8000, 0.25))


# short slanted dashes scattered over a sheet, no two lined up. x0..x1 and y0..y1 is where they go, gap how far apart
def dashes(sheet, x0, x1, y0, y1, gap=2.1, seed=3):
    r = np.random.default_rng(seed)
    out = np.zeros(sheet.shape, np.float32)
    n = int(1.6 / sheet.step)
    for i, x in enumerate(np.arange(x0, x1, gap)):
        for y in np.arange(y0, y1, gap * 1.12) + (i % 2) * gap * 0.56:
            cx, cy, t = x + r.uniform(-0.4, 0.4), y + r.uniform(-0.4, 0.4), r.uniform(-1.2, 1.2)
            a, c = (int((k - l) / sheet.step) for k, l in zip((cx, cy), sheet.low))
            near = (slice(max(a - n, 0), a + n), slice(max(c - n, 0), c + n))
            u, v = sheet.a[near] - cx, sheet.b[near] - cy
            along, off = u * np.sin(t) + v * np.cos(t), u * np.cos(t) - v * np.sin(t)
            far = np.hypot(np.maximum(np.abs(along) - 0.5, 0), off)
            out[near] = np.maximum(out[near], np.clip((0.42 - far) / 0.2, 0, 1))
    return out


# ---- magpul m-lok mvg, 3.0 inches tall, in the same bottom slot the tiger claw uses ----
def mvg(m):
    k = 0.0992
    p = Photo(640, 600.5, -20.6, 235, k, 1)
    Y = lambda v: float(p.y(v))
    s = Slab((617, -99), (663, -18), 0.12)
    b = Block((618.5, Y(1006), -14), (661.5, Y(230), 14), 0.32)
    u, az = b.x - 640, np.abs(b.z)
    ys = [1003, 992, 950, 585, 560, 540, 510, 470, 430, 400, 350, 320, 290, 262, 250, 235]
    long = smooth(*zip(p.y(ys), np.array([194, 199, 202, 201, 200, 197, 190, 178, 170, 168, 168, 172, 184, 198, 202, 202]) * k))(b.y)
    wide = smooth(*zip(p.y(ys), [12.6, 12.9, 13.0, 13.0, 12.9, 12.7, 12.2, 11.4, 10.8, 10.6, 10.6, 10.9, 11.6, 12.6, 12.9, 12.9]))(b.y)
    # rounded ends with nearly flat sides
    def oval(off):
        a, c = long - off, wide - off
        rho = ((np.abs(u) / a) ** 2.35 + (az / c) ** 2.35) ** (1 / 2.35)
        return (rho - 1) * np.minimum(a, c) * 0.94
    skin_ = oval(0)
    f = both(skin_, np.maximum(b.y - Y(235), Y(1003) - b.y), 0.5)
    # ribs around the front and the back
    row = np.abs((b.y - Y(590)) / (21.4 * k) % 1 - 0.5) * 21.4 * k
    rib = both(both(0.46 - row, np.maximum(b.y - Y(588), Y(932) - b.y), 0.1), 15.4 - np.abs(u), 0.8)
    f = cut(f, np.maximum(rib, -0.6 - skin_), 0.25)
    # dashes pressed into both sides
    patch = s.draw([(640 + (x - 600) * k, Y(y)) for x, y in ((560, 440), (650, 440), (735, 610), (735, 912), (478, 912), (478, 610))], 3)
    d = dashes(s.s, 626, 655, Y(915), Y(438))
    f = f + 0.38 * s.at(b, d) * (s.at(b, patch) < 0) * (az > 6)
    # hollow, open at the bottom
    f = cut(f, np.maximum(oval(2.2), b.y - Y(330)), 0.5)
    # the holes for the two screws, 20 mm apart
    for x in (630, 650):
        f = cut(f, np.hypot(b.x - x, b.z) - 2.7, 0.2)
    m["poly"].append(skin(b, f, 76000, 0.3))
    # the two nuts that grab the slot, and their screws
    for x in (630, 650):
        b = Block((x - 5, -23, -6), (x + 5, -17, 6), 0.25)
        f = np.minimum(box(b, (x - 3.2, x + 3.2), (-19.6, -17.6), (-5, 5), 0.5), np.maximum(np.hypot(b.x - x, b.z) - 3.2, np.abs(b.y + 20.6) - 1.4))
        m["screws"].append(skin(b, f, 1200, 0.25))
        b = Block((x - 5, -34, -5), (x + 5, -22, 5), 0.25)
        q = np.hypot(b.x - x, b.z)
        f = np.minimum(both(q - 4.2, np.abs(b.y + 31.4) - 1.4, 0.3), np.maximum(q - 2.3, np.abs(b.y + 27) - 5))
        m["screws"].append(skin(b, f, 1500, 0.25))


# ---- magpul ctr, 7.0 x 5.2 x 1.7 inches, on the same tube and at the same spot as the moe stock ----
def ctr(m):
    p = Photo(184, 918, 0, 406, 0.2155, 1)
    X, Y = (lambda v: float(p.x(v))), (lambda v: float(p.y(v)))
    s = Slab((3, -118), (188, 22), 0.2)
    d = lambda r, *pts: s.draw(p(*pts), r)
    pill = lambda b, x0, y0, x1, y1, r: rod(b.x, b.y, np.zeros((1, 1, 1)), (X(x0), Y(y0), 0), (X(x1), Y(y1), 0), r * 0.2155, flat=False)
    # the shell around the tube: round on top, fullest low on the sides
    b = Block((X(135), Y(572), -22.4), (X(921), Y(322), 22.4), 0.42)
    az = np.abs(b.z)
    half = smooth((-36, 7.6), (-31, 9.4), (-24, 13.0), (-17, 18.2), (-14, 20.2), (-9, 21.5), (-4, 21.6), (1, 21.0), (5, 19.7), (9, 17.4), (12, 14.6), (14.4, 11.2), (16.2, 7.2), (17.2, 2.0), (19, 1.0))(b.y)
    shell = d([1, 2.2, 0.4, 0.3, 2, 8, 4, 1], (140, 326), (918, 326), (918, 566), (904, 566), (904, 484), (640, 476), (510, 472), (140, 470))
    f = both(s.at(b, shell), (az - half) * 0.88, 0.7)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 15.0, X(205) - b.x), 0.4)
    f = cut(f, np.maximum(np.maximum(az - 6.4, b.y + 6), np.maximum(-31 - b.y, X(660) - b.x)), 0.5)
    # two slots through each side, a small square pocket and a thin raised frame
    f = cut(f, np.maximum(pill(b, 255, 444, 365, 444, 13.5), 12 - az), 0.4)
    f = cut(f, np.maximum(pill(b, 676, 444, 790, 444, 13.5), 12 - az), 0.4)
    f = cut(f, np.maximum(box(b, (X(186), X(203)), (Y(458), Y(429)), (-40, 40), 0.3), 19.6 - az), 0.2)
    f = cut(f, np.maximum(np.abs(pill(b, 406, 448, 636, 448, 7.5)) - 0.22, 20.9 - az), 0.1)
    # the front corners are cut flatter low on the sides
    f = np.maximum(f, (az - 20.4 + (b.x - X(805)) * 0.085 - 0.1 * (b.y - Y(445))) * 0.97 - 99 * (b.y > 8))
    m["poly"].append(skin(b, f, 44000))
    # the open triangle under it: a thin wall with stiff lips around every opening
    frame = d([2, 1, 1, 1, 2, 1, 5, 6, 3, 1, 1], (140, 455), (700, 455), (700, 480), (655, 560), (624, 590), (620, 670), (300, 880), (272, 928), (240, 938), (168, 938), (165, 700))
    hole = d([5, 5, 5, 6, 2, 3, 6, 12, 8, 5, 20], (268, 596), (305, 583), (330, 545), (362, 518), (585, 518), (604, 535), (598, 580), (336, 798), (296, 806), (270, 785), (254, 640))
    b = Block((X(150), Y(941), -14), (X(704), Y(452), 14), 0.42)
    az = np.abs(b.z)
    g = np.maximum(s.at(b, frame), -s.at(b, hole))
    ring = np.hypot(b.x - X(272), b.y - Y(552))
    g = np.minimum(g, ring - 37 * 0.2155)
    cuts = np.minimum.reduce([pill(b, 214, 594, 229, 722, 13.5), pill(b, 368, 794, 470, 715, 11.5), pill(b, 230, 892, 247, 892, 12.5), ring - 22 * 0.2155])
    g = np.maximum(g, -cuts)
    # shallow panels between the lips
    panels = np.minimum.reduce([
        d([1, 1, 1, 1], (500, 690), (606, 590), (606, 628), (512, 706)),
        d([1, 1, 2, 2], (216, 752), (246, 752), (254, 838), (228, 858)),
        d([1, 1, 1], (298, 514), (330, 514), (316, 538)),
        d([1, 1, 1, 1], (192, 516), (238, 516), (228, 568), (196, 568))])
    f = both(g, az - 10.4, 0.6)
    f = cut(f, np.maximum(s.at(b, panels), 6.4 - az), 0.3)
    # the lower edge of the slanted leg is narrower, so there's a step along it
    along = d([1, 1, 2, 6, 6, 2, 1], (704, 420), (150, 420), (206, 600), (222, 842), (300, 868), (614, 640), (704, 575))
    f = np.maximum(f, np.minimum((az - 7.8) * 0.98, s.at(b, along)) - 99 * (b.x < X(296)))
    m["poly"].append(skin(b, f, 23000))
    # the shield over the latch
    guard = d([1, 1.5, 0.5, 0.6, 5, 1.2, 0.8, 0.8, 3], (712, 474), (901, 476), (901, 565), (790, 565), (770, 578), (652, 662), (646, 677), (632, 675), (631, 556))
    b = Block((X(628), Y(680), -17), (X(906), Y(482), 17), 0.38)
    az, g = np.abs(b.z), s.at(b, guard)
    f = both(g, az - 13.2 - 1.2 * ramp(-24, -18, b.y), 0.9)
    f = cut(f, both(az - 6.6, Y(560) - b.y, 0.4), 0.3)
    # grip lines along its slanted lower edge
    slant = (b.x - X(652)) * 0.815 + (b.y - Y(662)) * 0.58
    f = f + 0.35 * (np.abs(slant / 2.4 % 1 - 0.5) < 0.2) * (g > -2.2) * (slant > 1.5) * (slant < 24) * (b.y < Y(575)) * (b.x > X(655))
    f = cut(f, np.maximum(np.hypot(b.x - X(888), b.y - Y(534)) - 1.9, 11.2 - az), 0.15)
    m["poly"].append(skin(b, f, 13000))
    m["screws"].append(pair(pin(X(888), Y(534), 1.7, 10.4, 12.2, 0.2, 500)))
    # the lever inside the triangle, with its two pins
    lever = d([1.4, 1.2, 1.5, 6, 6, 3, 2, 1, 2, 1, 4, 1.4], (364, 562), (374, 553), (505, 496), (548, 482), (622, 477), (648, 487), (657, 516), (612, 520), (600, 530), (580, 543), (540, 542), (374, 590))
    b = Block((X(360), Y(593), -13), (X(661), Y(473), 13), 0.36)
    g = s.at(b, lever)
    f = both(g, np.abs(b.z) - np.interp(b.x, [X(365), X(500), X(560)], [9.6, 11.0, 11.6]), 0.9)
    f = f + 0.35 * (np.abs((b.x - X(375)) / 2.3 % 1 - 0.5) < 0.2) * (g > -1.4) * (b.x < X(520)) * (b.y < Y(545) + (b.x - X(450)) * 0.28)
    m["poly"].append(skin(b, f, 9000))
    m["studs"] += [pair(pin(X(545), Y(513), 2.9, 10.6, 12.0, 0.35, 900)), pair(pin(X(643), Y(518), 2.2, 10.0, 12.6, 0.3, 700))]
    # the plate the pad sits on, and the rubber pad itself
    plate = d([1, 1, 1, 6, 12, 1, 1, 1, 12, 6], (136, 330), (142, 319), (171, 321), (164, 450), (196, 630), (212, 938), (184, 937), (182, 900), (166, 690), (128, 440))
    pad = d([10, 5, 2, 2, 6, 14, 1, 1, 5, 14, 16], (93, 405), (99, 340), (138, 322), (134, 346), (129, 440), (167, 690), (185, 936), (170, 933), (152, 912), (148, 760), (112, 510))
    b = Block((X(90), Y(941), -21.6), (X(216), Y(316), 21.6), 0.45)
    az = np.abs(b.z)
    lim = np.interp(b.y, [-115, -110, -100, -60, -20, 2, 9, 13.6, 16.8, 19], [11, 13.4, 14.8, 16.4, 19.6, 20.4, 18.6, 14.6, 9.0, 4])
    f = both(s.at(b, plate), az - lim, 1.0)
    m["poly"].append(skin(b, f, 10000))
    g = s.at(b, pad)
    f = both(g, az - lim + 0.3, 1.6)
    # two long channels down the back, with a round screw hole at the top, middle and bottom between them
    back = np.interp(b.y, p.y([936, 912, 760, 510, 405, 340]), p.x([170, 152, 148, 112, 93, 99]))
    hub = np.min([np.hypot(b.y - y, b.z) for y in (2, -46, -97)], axis=0)
    cell = np.minimum(both(np.abs(az - 6.2) - 2.2, np.maximum(b.y - 2, -99 - b.y), 1.4), np.abs(b.z) - 1.3 + 99 * ((b.y > 0) | (b.y < -95)))
    cell = np.minimum(np.maximum(cell, 7.4 - hub), hub - 3.4)
    f = cut(f, np.maximum(cell, b.x - back - 1.6), 0.4)
    m["rubber"].append(skin(b, f, 15000))


# ---- magpul pmag d-60, 7.4 inches tall and 4.1 wide, in the same spot as the pmag30 ----
def d60(m):
    # the tower that goes up into the rifle, straight up and down
    mid, top, R = 376.6, -24.0, 52.0
    b = Block((342, -118, -14.5), (412, top + 1, 14.5), 0.42)
    x, az = b.x - mid, np.abs(b.z)
    f = both(both(np.abs(x) - 29.2, az - 11.0, 2.0), np.maximum(b.y - top, -118 - b.y), 0.4)
    # one long shallow panel on each side, the spine down the back and a step near the bottom
    f = cut(f, np.maximum(both(np.abs(x - 3) - 21, np.abs(b.y + 62) - 25, 1.5), 10.55 - az), 0.2)
    f = cut(f, np.maximum(np.maximum(6.2 - az, x + 28.5), b.y + 94), 0.3)
    f = join(f, both(both(np.abs(x) - 30.0, az - 11.7, 2.0), np.abs(b.y + 104) - 11.0, 0.8), 0.3)
    f = np.maximum(f, -both(np.abs(b.y + 97.2) - 0.35, 11.2 - az, 0.1))
    # the notch the catch drops into, on the left
    f = cut(f, both(both(np.abs(x + 13.6) - 5.0, np.abs(b.y + 58) - 2.6, 0.5), b.z + 9.4, 0.2), 0.2)
    # open on top between two lips
    f = cut(f, both(np.maximum(np.abs(x - 1.5) - 25.5, az - np.interp(b.y, [-32, -28, top], [8.6, 8.6, 5.2])), -34 - b.y, 0.4), 0.3)
    f = cut(f, np.maximum(-31.5 - b.y, 14 - x) + 99 * (az > 8.6), 0.3)
    m["poly"].append(skin(b, f, 20000))
    # one round on top
    lathe = np.array([(-23, 0.01), (-22.9, 4.4), (-21.8, 4.75), (-21.7, 4.2), (-20.6, 4.2), (-20, 4.75), (12.6, 4.5), (15.2, 3.25), (20.2, 3.2)])
    ball = np.array([(20.2, 2.85), (24, 2.8), (28, 2.2), (31, 1.2), (32.6, 0.4), (32.7, 0.01)])
    for name, line in (("brass", lathe), ("gold", ball)):
        m[name].append(tube(np.column_stack([mid - 1.6 + line[:, 0] * 0.96, np.full(len(line), -29.2), np.full(len(line), 1.8)]), line[:, 1], 28))

    # the drum is carved lying flat, then tipped up in front the way it hangs
    tip, hub = np.radians(13), np.array([mid, -157.0, 0.0])
    turn = np.array([[np.cos(tip), -np.sin(tip), 0], [np.sin(tip), np.cos(tip), 0], [0, 0, 1]])
    hang = lambda p: {**p, "pos": p["pos"] @ turn.T + hub, "nor": p["nor"] @ turn.T}
    x0, x1 = -42.0, 53.0
    b = Block((x0 - 3, -60, -57), (x1 + 4, 62, 57), 0.5)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - np.interp(b.x, [x0, x0 + 8, 34, 43, x1], [R - 1.6, R - 0.4, R - 0.4, R - 2.4, R - 10.5]), np.maximum(x0 - b.x, b.x - x1), 1.0)
    # the seam of the back cover
    f = cut(f, np.maximum(np.abs(b.x - x0 - 9) - 0.22, R - 1.0 - r), 0.08)
    # four flat topped lugs along the drum that fold over both ends
    out = (np.abs(b.y) + np.abs(b.z)) * 0.70711
    side = (np.abs(b.y) - np.abs(b.z)) * 0.70711
    lug = np.maximum(both(out - 57.6, np.abs(side) - np.interp(out, [38, 48, 57.6], [13.4, 13.0, 8.4]), 0.5), 38.5 - r)
    ends = np.maximum(x0 - 1.8 - b.x, b.x - np.interp(out, [38, 44, 57.6], [x1 + 1.2, x1 - 0.5, x1 - 13]))
    lug = both(lug, ends, 0.7)
    f = join(f, lug, 0.5)
    # the saddle around the foot of the tower, with a step on both sides
    saddle = both(both(np.abs(b.z) - np.interp(b.y, [46, 51, 54.6], [23, 19.5, 17.0]), b.y - 54.4, 0.8), np.maximum(np.maximum(x0 + 0.6 - b.x, b.x - 41 + 0.7 * (b.y - 46)), 30 - b.y), 0.6)
    f = join(f, saddle, 0.6)
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(b.z) - 14.4) - 0.2, 53.2 - b.y), np.abs(b.x + 2) - 34), 0.08)
    # back cover: the round boss in a groove, and the frame of the window
    ring = np.abs(r - 17.6) - 1.0
    f = cut(f, np.maximum(ring, b.x - x0 - 1.0), 0.3)
    f = cut(f, np.maximum(r - 3.6, b.x - x0 - 0.3), 0.1)
    pane_ = lambda w, h, k: both(np.abs(b.z) - w, np.abs(b.y - 33.6) - h, k)
    f = cut(f, np.maximum(np.abs(pane_(7.0, 16.2, 5)) - 0.25, b.x - x0 - 0.5), 0.1)
    f = cut(f, np.maximum(pane_(4.8, 14.4, 1.2), b.x - x0 - 4.0), 0.2)
    # the grid of small squares you can mark with a pen
    dot = np.maximum(np.abs((b.z / 2.2) % 1 - 0.5) * 2.2 - 0.72, np.abs((b.y / 2.4) % 1 - 0.5) * 2.4 - 0.85)
    where = np.maximum(np.abs(b.z) - 16.4, np.abs(b.y + 27.6) - 6.0)
    f = cut(f, np.maximum(np.maximum(dot, where), b.x - x0 - 0.35), 0.05)
    # front face: a round boss, and the curved track the loading lever runs in
    f = cut(f, np.maximum(np.abs(r - 16.6) - 0.5, x1 - 0.8 - b.x), 0.3)
    track = both(both(np.abs(r - 33.0) - 7.0, np.maximum(0.35 - a, a - 1.9), 1.0), x1 - 4.2 - b.x, 0.5)
    f = cut(f, track, 0.4)
    # little latch windows in the two upper lugs
    for w in (1, -1):
        f = cut(f, np.maximum(np.maximum(np.abs(b.x - 38.5) - 4.2, np.abs(b.y - b.z * w) * 0.70711 - 3.0), 54.4 - (b.y + b.z * w) * 0.70711), 0.2)
        f = cut(f, np.maximum(np.maximum(np.abs(b.x - 30) - 0.25, 50 - (b.y + b.z * w) * 0.70711), np.abs(b.y - b.z * w) * 0.70711 - 14), 0.05)
    m["poly"].append(hang(skin(b, f, 66000)))
    # the latches themselves
    for w in (1, -1):
        b = Block((33, 30, min(30 * w, 48 * w)), (44, 48, max(30 * w, 48 * w)), 0.35)
        o, t = (b.y + b.z * w) * 0.70711, (b.y - b.z * w) * 0.70711
        m["poly"].append(hang(skin(b, both(both(np.abs(b.x - 38.8) - 2.8, np.abs(t) - 2.3, 0.4), np.maximum(o - 56.4, 50 - o), 0.5), 1200)))
    # the loading lever: a round hub and a paddle that hooks over the rim on one side
    b = Block((x1 - 6, 10, -32), (x1 + 6, 52, 14), 0.38)
    q = np.hypot(b.y - 28.0, b.z - 5.0)
    bar = rod(np.zeros((1, 1, 1)), b.y, b.z, (0, 30, 2), (0, 37, -22), 6.6, 7.8, flat=False)
    f = join(both(q - 8.6, np.abs(b.x - x1 + 0.6) - 3.2, 0.8), both(bar, np.abs(b.x - x1 - 0.4 - 0.05 * (b.z + 10)) - 2.8, 1.0), 1.2)
    f = cut(f, both(np.abs(b.z + 17) - 3.6, np.maximum(np.abs(b.y - 36.4) - 1.7, x1 + 0.6 - b.x), 0.6), 0.2)
    m["poly"].append(hang(skin(b, f, 9000)))
    # the clear window with the rounds behind it
    b = Block((x0 - 1, 18, -6), (x0 + 5, 50, 6), 0.3)
    m["window"].append(hang(skin(b, both(both(np.abs(b.z) - 4.7, np.abs(b.y - 33.6) - 14.3, 1.1), np.abs(b.x - x0 - 0.6) - 0.4, 0.1), 900, 0.2)))
    f = np.min(np.broadcast_arrays(*[both(np.hypot(b.y - y, b.z - z) - 4.3, np.maximum(x0 + 1.6 - b.x, b.x - x0 - 3.9), 0.4) for y, z in ((21.6, 1.2), (29.6, -1.4), (37.8, 1.2), (45.6, -1.2))]), axis=0)
    m["brass"].append(hang(skin(b, np.maximum(f, np.abs(b.z) - 4.7), 3000, 0.25)))


NAMES = {"x300": x300, "acog": acog, "hs510c": hs510c, "t2": t2, "mvg": mvg, "ctr": ctr, "d60": d60}

if __name__ == "__main__":
    for name in sys.argv[2:] or NAMES:
        m = Parts()
        NAMES[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        spots = np.concatenate([p["pos"] for v in m.values() for p in v])
        print("box", np.round(spots.min(0), 1), np.round(spots.max(0), 1))
