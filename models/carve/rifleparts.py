# stocks, scopes and a bipod for the other rifles, each drawn where it sits or around its own middle.
# x runs to the muzzle, y up and z to the right, in millimetres. use: python rifleparts.py folder [names]
import sys

import numpy as np
from scipy import ndimage

import ruger1022
from kit import box, seat
from optic import wrapped
from paint import Art
from plain import glue, skin, tube, write
from gunparts import flat, palm
from sights import Parts, bolt, pane, put, teeth
from solid import Block, Sheet, bevel, both, curve, cut, join, ramp, rod, rounded

CRUMBS = np.random.default_rng(7).normal(size=(64, 64)).astype(np.float32)


# a rough molded panel, pressed into a side
def rough(b, f, p, deep=0.34, cell=1.7):
    crumb = ndimage.map_coordinates(CRUMBS, [np.broadcast_to(b.x / cell % 64, p.shape).ravel(), np.broadcast_to(b.y / cell % 64, p.shape).ravel()], order=1, mode="grid-wrap").reshape(p.shape)
    f = cut(f, np.maximum(np.abs(p) - 0.3, 9 - np.abs(b.z)), 0.15)
    return f - deep * np.clip(crumb, -0.6, 0.9) * ramp(0, -1.4, p) * (np.abs(b.z) > 8)


# a thin line pressed around something on the side
def seam(f, line, az, half, deep=1.2):
    return cut(f, np.maximum(np.abs(line) - 0.4, half - deep - az), 0.08)


# ---- magpul elg stock and hand guard for the marlin 1895 ----
# read off magpul's photo of the whole rifle, set by the screws in the receiver
EX, EY = lambda u: 407.6 - (1344 - u) * 0.337, lambda v: -55.5 + (570 - v) * 0.335
E = lambda *q: [(EX(u), EY(v)) for u, v in q]


def elg(m):
    s = Sheet((-18, -160), (356, -4), 0.2)
    whole = s.outline(rounded(E((1175, 420), (1092, 462), (1030, 483), (940, 520), (860, 546), (820, 550), (790, 545), (765, 520), (735, 495), (700, 488), (300, 520), (165, 528), (117, 534), (106, 548), (112, 600), (130, 760), (140, 850), (149, 866), (200, 866), (335, 855), (360, 825), (386, 790), (412, 778), (560, 755), (730, 727), (780, 735), (866, 770), (880, 745), (930, 670), (1000, 610), (1060, 585), (1125, 562), (1175, 548)),
                              [1, 20, 30, 30, 14, 14, 12, 10, 8, 8, 30, 20, 5, 5, 20, 40, 8, 4, 10, 6, 8, 8, 8, 40, 14, 14, 3, 6, 20, 30, 30, 20, 1]))
    front = lambda y: 321.5 + np.clip(-20 - y, -10, 40) * 0.385
    b = Block((-13, -156, -22), (342, -8, 22), 0.6)
    x, az, d = b.x, np.abs(b.z), flat(b, s, whole)
    hold = ramp(EX(730), EX(850), x)
    half = np.interp(x, [-13, 40, EX(730), EX(850), EX(1000), EX(1110)], [19.0, 18.2, 17.4, 15.4, 14.8, 14.4])
    f = palm(b, d, half, 12 - 2 * hold, 0.45)
    low = np.interp(x, [EX(200), EX(335), EX(386), EX(560), EX(730), EX(800)], [EY(866), EY(855), EY(790), EY(755), EY(727), EY(740)])
    f = both(f, (az - 17.4 + 0.8 * np.maximum(low + 11 - b.y, 0) * ramp(EX(340), EX(400), x) * (1 - hold)) * 0.78, 1.5)
    f = both(f, x - front(b.y), 0.5)
    pad = EX(185) + 0.085 * (EY(530) - b.y)
    for more in (EX(212) - EX(185), EX(244) - EX(185)):
        f = cut(f, np.maximum(np.abs(x - pad - more) - 0.4, np.minimum(half - 1.2 - az, -1.0 - d)), 0.05)
    # the lid over the storage, two long marks and the release with its round button
    lid = np.interp(x, [EX(296), EX(300), EX(350), EX(628), EX(712), EX(738)], [EY(530), EY(566), EY(600), EY(582), EY(520), EY(516)])
    f = seam(f, np.where((x > EX(294)) & (x < EX(740)), (b.y - lid) * 0.8, 9), az, half)
    for u0, u1, v0 in ((394, 494, 628), (518, 618, 616)):
        mark = both(np.abs(x - (EX(u0) + EX(u1)) / 2) - (EX(u1) - EX(u0)) / 2, np.abs(b.y - EY(v0) - 0.12 * (x - (EX(u0) + EX(u1)) / 2)) - 3.9, 1)
        f = seam(f, mark, az, half, 0.9)
    tab = both(np.abs(x - EX(302)) - 10, np.abs(b.y - EY(610)) - 7.4, 3)
    f = seam(f, tab, az, half)
    f = f + 0.5 * (np.abs((b.y / 2.4) % 1 - 0.5) < 0.24) * (tab < -1.4) * (az > 10)
    f = seam(f, np.hypot(x - EX(320), b.y - EY(671)) - 8.2, az, half)
    for u, v in ((363, 736), (677, 684)):
        f = cut(f, np.maximum(np.hypot(x - EX(u), b.y - EY(v)) - 4.6, 14.4 - az), 0.3)
    m["poly"].append(skin(b, np.maximum(f, pad + 0.2 - x), 150000))
    m["screws"] += [bolt(EX(u), EY(v), w * 15.0, 3.3, w) for u, v in ((363, 736), (677, 684)) for w in (1, -1)]
    # the pad, with a row of square holes along each side
    b = Block((-13, -156, -22), (34, -30, 22), 0.4)
    az, d = np.abs(b.z), flat(b, s, whole)
    pad = EX(185) + 0.085 * (EY(530) - b.y)
    f = both(palm(b, d, 19.05 + 0 * b.x, 14, 0.6), b.x - pad + 0.2, 0.4)
    mid = EX(144) + 0.066 * (EY(620) - b.y)
    for v in (606, 644, 682, 720, 757, 793, 830):
        f = cut(f, np.maximum(both(np.abs(b.x - mid) - 3.6, np.abs(b.y - EY(v)) - 4.4, 0.8), 13.2 - az), 0.4)
    f = f + 0.6 * ramp(0.9, 0.3, np.abs((b.y / 4.4) % 1 - 0.5) * 4.4) * ramp(-2.4, -0.8, d) * ramp(16, 14, az) * (b.x < 16)
    m["rubber"].append(skin(b, f, 44000))
    # the cheek rest: a wide cap with slanted ends
    s2 = Sheet((30, -45), (215, -4), 0.12)
    cap = s2.outline(rounded(E((272, 492), (300, 469), (400, 463), (560, 451), (690, 443), (716, 468), (694, 508), (640, 530), (500, 547), (326, 558), (297, 540)), [2, 5, 20, 20, 5, 2, 5, 8, 20, 5, 3]))
    b = Block((38, -46, -24), (202, -8, 24), 0.42)
    az, d = np.abs(b.z), flat(b, s2, cap)
    f = palm(b, d, 21.6 + 0 * b.x, 15, 0.55)
    f = cut(f, both(az - 19.2, b.y - EY(500) + 0.09 * (EX(500) - b.x), 3), 0.5)
    m["poly"].append(skin(b, f, 36000))


def elghand(m):
    X, Y = lambda u: EX(u + 1093), lambda v: EY(v - 1035)
    s = Sheet((468, -60), (800, 2), 0.14)
    whole = s.outline(rounded([(X(u), Y(v)) for u, v in ((458, 1456), (1344, 1458), (1384, 1504), (1390, 1530), (1390, 1597), (1362, 1599), (1350, 1586), (1312, 1580), (530, 1574), (498, 1568), (458, 1562))], [0.4, 10, 4, 5, 2, 2, 4, 5, 20, 5, 0.4]))
    b = Block((474, -58, -26), (794, -2, 26), 0.48)
    az, d = np.abs(b.z), flat(b, s, whole)
    wide = np.interp(b.y, [-54, -45, -36, -28, -14, -5], [11.0, 13.4, 20.0, 21.6, 21.2, 17.0])
    lip = 1.8 * ramp(X(1350), X(1378), b.x)
    f = both(d, (az - wide - lip) * 0.92, 1.4)
    # six slots a side, shallow enough that the tube never shows
    for k in range(6):
        mid = X(604 + 123.4 * k)
        slot = both(np.abs(b.x - mid) - 16.4, np.abs(b.y - Y(1509)) - 3.8, 1.8)
        f = cut(f, np.maximum(slot, 15.6 - az), 0.4)
    # and six along the bottom
    for k in range(6):
        slot = both(np.abs(b.x - X(604 + 123.4 * k)) - 16.4, az - 3.8, 1.8)
        f = cut(f, np.maximum(slot, b.y + 39.4), 0.4)
    f = cut(f, np.minimum(np.hypot(b.y + 1.0, b.z) - 10.4, np.hypot(b.y + 21.2, b.z) - 8.8), 0.4)
    f = cut(f, np.maximum(az - 8.8, np.abs(b.y + 11) - 10), 0.4)
    m["poly"].append(skin(b, f, 90000))


# ---- magpul hunter x-22 for the ruger 10/22 ----
XX, XY = lambda u: 391 - (1665 - u) * 0.27, lambda v: -3 + (340 - v) * 0.267
XP = lambda *q: [(XX(u), XY(v)) for u, v in q]


def x22(m):
    s = Sheet((-20, -164), (790, 14), 0.25)
    whole = s.outline(rounded(XP((1500, 340), (1480, 335), (1452, 311), (1436, 306), (1390, 312), (1340, 330), (1290, 368), (1200, 455), (1130, 520), (1100, 533), (1060, 532), (1030, 520), (1000, 490), (960, 420), (930, 401), (700, 408), (400, 424), (200, 436), (172, 450), (165, 490), (175, 750), (185, 880), (200, 905), (270, 904), (460, 893), (480, 880), (495, 852), (560, 828), (800, 765), (1000, 708), (1060, 707), (1215, 758), (1230, 745), (1225, 705), (1290, 590), (1340, 520), (1380, 492), (1410, 480), (1700, 482), (1985, 490), (2020, 496), (2046, 510), (2070, 512), (2600, 503), (3060, 489), (3078, 470), (3090, 356), (2500, 350)),
                              [4, 4, 6, 4, 8, 16, 20, 30, 14, 10, 10, 10, 14, 14, 8, 60, 60, 20, 5, 10, 60, 20, 5, 10, 10, 5, 8, 20, 60, 30, 14, 3, 3, 8, 30, 14, 8, 8, 60, 20, 6, 6, 8, 60, 20, 5, 2, 60]))
    slant = lambda b, u0: b.x - XX(u0) - (XY(430) - b.y) * 0.075
    parts = []
    for x0, x1, step in ((-16, 232, 0.6), (225, 778, 0.62)):
        b = Block((x0, -158, -26) if x0 < 0 else (x0, -120, -26), (x1, 9, 26), step)
        x, az, d = b.x, np.abs(b.z), flat(b, s, whole)
        back = ramp(XX(1040), XX(960), x)
        hold = ramp(XX(960), XX(1040), x) * ramp(XX(1420), XX(1330), x)
        half = np.interp(x, [-13, 60, XX(960), XX(1040), XX(1250), XX(1400), XX(1500), XX(1900), XX(2060), XX(3090)], [19.0, 18.2, 17.6, 15.6, 15.4, 18.0, 19.8, 21.0, 23.6, 22.4])
        deep = np.interp(x, [0, XX(1000), XX(1200), XX(1420), XX(1500)], [13, 11, 11, 6, 4.5])
        f = palm(b, d, half, deep, np.interp(x, [XX(1400), XX(1500)], [0.5, 0.24]))
        low = np.interp(x, [XX(460), XX(480), XX(495), XX(560), XX(800), XX(1000), XX(1060)], [XY(893), XY(880), XY(852), XY(828), XY(765), XY(708), XY(708)])
        f = both(f, (az - 17.8 + 0.85 * np.maximum(low + 13 - b.y, 0) * ramp(XX(450), XX(510), x) * back) * 0.76, 1.5)
        # the lower edge of the front is cut at a slant
        belly = np.interp(x, [XX(1420), XX(1990), XX(2070), XX(3060)], [XY(482), XY(491), XY(512), XY(490)])
        f = both(f, (az * 0.8 - (b.y - belly) * 0.6 - half * 0.8 + 6.4) - 60 * (x < XX(1410)), 1.0)
        if x0 < 0:
            f = seam(f, np.where((x > XX(374)) & (x < XX(985)), b.y - np.interp(x, [XX(374), XX(920), XX(985)], [XY(530), XY(503), XY(474)]), 9), az, half, 1.5)
            for u0 in (292, 340, 374):
                f = cut(f, np.maximum(np.abs(slant(b, u0)) - 0.4, np.minimum(half - 1.2 - az, -1.0 - d)), 0.05)
            hole = both(np.abs(x - XX(626)) - 27.4, np.abs(b.y - XY(653)) - 18.6 + 0.06 * np.abs(x - XX(626)), 2)
            f = cut(f, np.maximum(hole, 7.5 + 0.10 * np.abs(x - XX(626)) - az), 0.8)
            f = np.minimum(f, both(both(np.abs(x - XX(626)) - 4.2, np.abs(b.y - XY(653)) - 21, 1), np.abs(az - 16.4) - 1.5, 0.6))
            f = seam(f, np.hypot(x - XX(775), b.y - XY(638)) - 6.8, az, half)
            for u, v in ((455, 655), (448, 832)):
                f = cut(f, np.maximum(np.hypot(x - XX(u), b.y - XY(v)) - 4.4, 14.6 - az), 0.3)
            f = np.maximum(f, -slant(b, 245) + 0.2)
        # rough panel and ribs on the grip
        panel = s.outline(rounded(XP((1285, 410), (1322, 440), (1310, 462), (1205, 690), (1172, 703), (1120, 684), (1086, 625), (1090, 598)), 4))
        f = rough(b, f, flat(b, s, panel))
        ribs = np.abs(((b.x * 0.5 - b.y * 0.87) / 3.0) % 1 - 0.5) * 3.0
        f = f + 0.5 * ramp(0.7, 0.2, ribs) * ramp(-3.6, -1.6, d) * ramp(XX(1225), XX(1240), x) * ramp(XX(1370), XX(1350), x) * (b.y < XY(500)) * (az < 11)
        if x0 > 0:
            # room for the action and the barrel, and the dip under the port
            pocket = np.maximum(np.abs(b.z) - ruger1022.tail(x) - 0.35, np.maximum(-14 - b.y, 328.5 - x))
            f = cut(f, np.maximum(pocket, x - 487), 0.5)
            f = cut(f, np.maximum(np.hypot(b.y - ruger1022.AXIS, b.z) - np.maximum(ruger1022.thick(x) + 0.8, 11.6), 470 - x), 0.5)
            f = cut(f, np.maximum(np.interp(x, [XX(1665), XX(1690), XX(1892), XX(1916)], [-2.6, -7.4, -7.4, -2.6]) - b.y, np.maximum(np.abs(x - XX(1790)) - 36, 8 - b.z)), 1.0)
            # room around the trigger and the magazine underneath
            f = cut(f, both(np.maximum(330 - x, x - 482), np.maximum(az - 11.8, b.y + 34), 1.5), 0.5)
            for k in range(3):
                slot = both(np.abs(x - XX(2612 + 154 * k)) - 16.4, np.abs(b.y - XY(406)) - 3.7, 1.8)
                f = cut(f, np.maximum(slot, 16.4 - az), 0.3)
            for k in range(2):
                f = cut(f, np.maximum(both(np.abs(x - XX(2900) + 41 * k) - 16.4, az - 3.8, 1.8), b.y + 38), 0.4)
        parts.append(skin(b, np.maximum(f, (x - 228.4) if x0 < 0 else (228.4 - x)), 130000 if x0 < 0 else 110000))
    m["poly"] += parts
    b = Block((-16, -158, -22), (XX(262) + 6, XY(420), 22), 0.4)
    az, d = np.abs(b.z), flat(b, s, whole)
    f = both(palm(b, d, 19.05 + 0 * b.x, 14, 0.62), slant(b, 245) + 0.2, 0.4)
    f = f + 0.6 * ramp(0.9, 0.3, np.abs((b.y / 4.4) % 1 - 0.5) * 4.4) * ramp(-2.4, -0.8, d) * ramp(16, 14, az) * (b.x < 4)
    m["rubber"].append(skin(b, f, 46000))
    m["screws"] += [bolt(XX(u), XY(v), w * 15.4, 3.3, w) for u, v in ((455, 655), (448, 832)) for w in (1, -1)]


# ---- a rail to screw on top of an action. top is how high it reaches ----
def rail(m, x0, x1, low, top, hug):
    b = Block((x0 - 1, low - 6, -12), (x1 + 1, top + 1, 12), 0.36)
    h, az = b.y - top, np.abs(b.z)
    f = both(both(az - np.interp(h, [-9, -6.3, -5.3, -2.7, 0], [hug, 8.0, 10.6, 10.6, 8.6]), np.maximum(h, low - b.y), 0.3), np.maximum(x0 - b.x, b.x - x1), 0.6)
    f = cut(f, np.maximum(2.6 - 5.005 + np.abs((b.x - x0 - 5) % 10.01 - 5.005) * 0 + np.abs((b.x - x0) % 10.01 - 5.005) - 0.0, -3.0 - h), 0.25)
    for x in np.linspace(x0 + 10, x1 - 10, 4):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.z) - 3.0, -4.6 - h), 0.2)
    m["rail"].append(skin(b, f, 24000))


# two low rings for a 30 mm tube, 29 mm over the rail. zero is the top of the rail, half way between them
def rings(m, up=29.0, wide=41.28):
    for x0 in (wide, -wide):
        b = Block((x0 - 11, -11, -23), (x0 + 11, up + 20, 23), 0.36)
        r, az = np.hypot(b.y - up, b.z), np.abs(b.z)
        ends = np.abs(b.x - x0) - 9.4
        f = join(both(r - 18.6, ends, 0.8), both(bevel(az - 21.8, np.abs(b.y - up) - 6.2, 1.2), ends, 0.8), 1.5)
        leg = both(both(az - np.interp(b.y, [0, 4, up - 14, up], [13.6, 12.0, 12.4, 17.0]), np.maximum(b.y - up, 0.4 - b.y), 0.4), ends, 0.8)
        f = join(f, leg, 2.0)
        clamp = both(bevel(az - 15.6, np.maximum(b.y - 4.5, -9.2 - b.y), 1.4), ends, 0.8)
        f = join(f, clamp, 0.6)
        f = cut(f, np.maximum(b.y, az - np.interp(b.y, [-6.4, -5.2, -2.6, 0], [8.0, 10.6, 10.6, 8.6])), 0.15)
        f = cut(f, r - 15.05, 0.15)
        f = cut(f, np.maximum(np.abs(b.y - up) - 0.28, 15 - r), 0.05)
        for s in (1, -1):
            for sx in (4.6, -4.6):
                f = cut(f, np.maximum(np.hypot(b.x - x0 - sx, b.z - s * 18.8) - 2.3, up + 3.6 - b.y), 0.2)
                c = Block((x0 + sx - 3, up + 2, s * 18.8 - 3), (x0 + sx + 3, up + 7, s * 18.8 + 3), 0.26)
                h, a = np.hypot(c.x - x0 - sx, c.z - s * 18.8), np.arctan2(c.z - s * 18.8, c.x - x0 - sx)
                m["screws"].append(skin(c, cut(both(h - 2.1, np.abs(c.y - up - 4.2) - 1.4, 0.3), np.maximum(h - 1.05 - 0.17 * np.cos(6 * a), up + 4.4 - c.y), 0.1), 800, 0.3))
        m["rings"].append(skin(b, f, 26000))
        m["screws"].append(bolt(x0, -2.6, 15.6, 4.0, 1))


# ---- zero compromise zc527 5-27x56: 387 mm long on a 36 mm tube, with its two rings ----
def zco(m):
    prof = [(-201, 20.6), (-200, 21.9), (-192, 21.9), (-191.6, 21.2), (-163, 21.4), (-162.4, 21.9), (-126, 25.4), (-122, 25.8), (-120.6, 25.6), (-117, 18.4), (-116, 18.0), (60, 18.0), (68, 18.2), (128, 30.4), (140, 32.0), (184, 32.6), (186, 32.0)]
    b = Block((-203, -34, -34), (188, 34, 34), 0.62)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - np.interp(b.x, *np.array(prof).T), np.abs(b.x + 7.5) - 193.5, 0.7) * 0.95
    f = cut(f, np.maximum(r - 28.8, 168 - b.x), 0.4)
    f = cut(f, np.maximum(r - 18.6, b.x + 192), 0.4)
    # the block in the middle swells out smoothly from the tube
    ball = both(np.sqrt((np.maximum(np.abs(b.x) - 8, 0) * 0.8) ** 2 + r ** 2) - 24.6, np.abs(b.x) - 34, 3)
    f = join(f, ball, 14)
    m["tube"].append(skin(b, f, 120000))
    # the zoom ring has wide flat scoops that open toward the front, and the eyepiece a notched edge
    b = Block((-165, -28, -28), (-118, 28, 28), 0.44)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    edge = np.interp(b.x, [-163, -160, -126, -121], [22.2, 23.0, 25.9, 26.2])
    f = both(r - edge, np.maximum(-162.6 - b.x, b.x + 120.4), 0.8)
    scoop = both(teeth(a, 24, 12) - np.interp(b.x, [-160, -128], [2.6, 4.0]), np.maximum(-160 - b.x, b.x + 128), 1.6)
    f = cut(f, np.maximum(scoop, np.interp(b.x, [-160, -128], [21.8, 23.8]) - r), 0.6)
    m["knobs"].append(skin(b, both(f, 20 - r, 0.2), 44000))
    b = Block((-203, -24, -24), (-189, 24, 24), 0.4)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    f = both(r - 22.4, np.abs(b.x + 196) - 4.6, 0.6)
    f = cut(f, np.maximum(teeth(a, 22.4, 16) - 1.5, 21.5 - r), 0.4)
    m["knobs"].append(skin(b, both(f, 19.4 - r, 0.2), 20000))

    # a dial: a skirt with numbers, and a wider knob with slanted cuts around it
    def dial(axis, way, low, split, high, thin, wide):
        side = wide + 3
        lows, highs = ((-side, low, -side), (side, high + 2, side)) if axis == "y" else ((-side, -side, low if way > 0 else -high - 2), (side, side, high + 2 if way > 0 else -low))
        b = Block(lows, highs, 0.4)
        t, q = (b.y, b.z) if axis == "y" else (b.z * way, b.y)
        r, a = np.hypot(b.x, q), np.arctan2(b.x, q)
        f = both(r - thin, np.maximum(low - t, t - split - 1), 0.4)
        knob = bevel(r - wide, np.maximum(split - t, t - high), 1.8)
        cuts = np.maximum(both(teeth(a + (t - split) * 0.045, wide, 14) - 2.1, wide - 1.9 - r, 1.0), split + 1.0 - t)
        knob = cut(knob, cuts, 0.7)
        knob = cut(knob, np.maximum(np.abs(r - wide * 0.55) - 0.35, high - 0.5 - t), 0.1)
        m["knobs"].append(skin(b, np.minimum(f, knob), 34000))
    dial("y", 1, 20, 36, 47, 18.6, 22.4)
    dial("z", 1, 20, 34, 44, 17.6, 21.0)
    dial("z", -1, 20, 32, 42, 18.0, 21.0)
    b = Block((-20, 22, -20), (20, 36, 20), 0.24)
    art = Art((-59, 0), (59, 13), 18)
    deg = np.pi / 180 * 18.6
    for k in range(150):
        at = (k - 75) * 2.4 * deg
        art.line([(at, 0.4), (at, 0.4 + (3.0 if k % 10 == 0 else 2.2 if k % 5 == 0 else 1.4))], 0.24)
    for k in range(15):
        art.words(str((k + 8) % 15), ((k - 7) * 24 * deg - 0.0, 5.6), 2.7, "Arial Bold.ttf")
        art.words(str((k + 8) % 15 + 15), ((k - 7) * 24 * deg, 9.9), 2.4, "Arial Bold.ttf")
    m["marks"].append(skin(b, wrapped(b, art, art.sheet(0.03), 18.6, 0.14, 22.6, "y"), 22000, 0.2))
    # the side dials get one row of numbers, drawn standing up and then laid over to each side
    for way, thin, high, names in ((1, 17.6, 11, [f"{abs(k)}" for k in range(-6, 7)]), (-1, 18.0, 9, "25 30 40 50 70 100 150 200 300 500 800".split())):
        b = Block((-20, 22, -20), (20, 36, 20), 0.26)
        turn, art = 2 * np.pi * thin, Art((-59, 0), (59, 13), 18)
        for k in range(len(names) * 10 if way > 0 else len(names)):
            at = (k / (len(names) * 10 if way > 0 else len(names)) - 0.5) * turn
            art.line([(at, 0.4), (at, 0.4 + (2.6 if way < 0 or k % 10 == 0 else 1.4))], 0.26)
        for k, name in enumerate(names):
            art.words(name, ((k / len(names) - 0.5) * turn, 6.0), 2.8, "Arial Bold.ttf")
        p = skin(b, wrapped(b, art, art.sheet(0.03), thin, 0.14, 22.6, "y"), 12000, 0.2)
        lay = lambda v: np.stack([v[:, 0], -v[:, 2] * way, v[:, 1] * way], 1)
        m["marks"].append({**p, "pos": lay(p["pos"]), "nor": lay(p["nor"])})
    m["glass"] += [pane(174, 28.6, 1, 3.4), pane(-193, 18.4, -1, 2.4)]
    # two wide rings with six screws each, on a rail 33 mm down
    up = 33.0
    for x0 in (52, -62):
        b = Block((x0 - 13, -up - 11, -27), (x0 + 13, 24, 27), 0.46)
        r, az = np.hypot(b.y, b.z), np.abs(b.z)
        ends = np.abs(b.x - x0) - 11.4
        f = join(both(r - 21.8, ends, 0.8), both(bevel(az - 25.6, np.abs(b.y) - 7.0, 1.4), ends, 0.8), 2)
        h = b.y + up
        leg = both(both(az - np.interp(h, [0, 5, 18, up], [14.6, 13.0, 14.6, 20]), np.maximum(b.y, 0.4 - h), 0.4), ends, 0.8)
        f = join(join(f, leg, 3), both(bevel(az - 16.2, np.maximum(h - 4.6, -9.4 - h), 1.6), ends, 0.8), 0.8)
        f = cut(f, np.maximum(h, az - np.interp(h, [-6.4, -5.2, -2.6, 0], [8.0, 10.6, 10.6, 8.6])), 0.2)
        f = cut(f, r - 18.05, 0.2)
        f = cut(f, np.maximum(np.abs(b.y) - 0.3, 18 - r), 0.05)
        for s in (1, -1):
            for sx in (6.8, 0, -6.8):
                f = cut(f, np.maximum(np.hypot(b.x - x0 - sx, b.z - s * 22.2) - 2.3, 4.4 - b.y), 0.2)
                c = Block((x0 + sx - 3, 2.6, s * 22.2 - 3), (x0 + sx + 3, 7.4, s * 22.2 + 3), 0.28)
                q, a = np.hypot(c.x - x0 - sx, c.z - s * 22.2), np.arctan2(c.z - s * 22.2, c.x - x0 - sx)
                m["screws"].append(skin(c, cut(both(q - 2.1, np.abs(c.y - 4.8) - 1.4, 0.3), np.maximum(q - 1.05 - 0.17 * np.cos(6 * a), 5.0 - c.y), 0.1), 700, 0.3))
        m["rings"].append(skin(b, f, 26000))
        m["screws"].append(bolt(x0, -up - 2.4, 16.4, 4.4, 1))


# ---- magpul bipod for m-lok. zero is the bottom of the handguard, legs down ----
def bipod(m):
    b = Block((-29, -16, -10), (29, 3, 10), 0.36)
    f = bevel(np.maximum(np.abs(b.x) - 26 + 0.7 * np.maximum(-b.y - 4, 0), np.abs(b.z) - 6.6), np.maximum(b.y, -8.4 - b.y), 0.8)
    f = join(f, both(rod(b.x, b.y, b.z, (-9, -11, 0), (9, -11, 0), 5.4), -99, 0), 1.0)
    for x in (18, -18):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.z) - 3.4, b.y + 5.4), 0.3)
    m["hard"].append(skin(b, f, 14000))
    # the body turns under it, with an arm to each leg
    b = Block((-19, -42, -42), (19, -9, 42), 0.42)
    f = both(np.hypot(b.x, b.z) - np.interp(b.y, [-40, -34, -18, -11], [10.0, 13.0, 13.4, 10.6]), np.maximum(b.y + 11, -39 - b.y), 1.2)
    for s in (1, -1):
        f = join(f, rod(b.x, b.y, b.z, (0, -33, s * 6), (0, -23.4, s * 34), 8.2), 3.0)
        # a slot where the leg folds
        f = cut(f, both(np.abs(b.z - s * 23.4 + 0.42 * (b.y + 27)) - 4.4, 3.4 - np.abs(b.x) * 0 - 9, 0.3) + 99 * (b.y > -20), 0.6)
        f = np.minimum(f, both(rod(b.x, b.y, b.z, (0, -24, s * 32), (0, -20.4, s * 41), 4.7), -99, 0))
    m["poly"].append(skin(b, f, 40000))
    # the knurled knob
    b = Block((-15, -58, -15), (15, -37, 15), 0.3)
    r, a = np.hypot(b.x, b.z), np.arctan2(b.x, b.z)
    knob = bevel(r - 13.2, np.abs(b.y + 46) - 5.0, 1.0)
    u, v = a / (2 * np.pi) * 44, b.y / 1.88
    knob = knob + 0.55 * np.maximum(ramp(0.32, 0.08, np.abs((u + v) % 1 - 0.5)), ramp(0.32, 0.08, np.abs((u - v) % 1 - 0.5))) * (r > 11.5)
    f = np.minimum(np.minimum(knob, both(r - 7.4, np.abs(b.y + 40) - 3, 0.3)), both(r - 9.2, np.maximum(b.y + 50, -55.4 - b.y), 1.4))
    m["hard"].append(skin(b, f, 40000))
    # legs: a long sleeve with cut corners, a ribbed collar with a latch, and a stepped rubber foot
    a0, a1 = np.array([0, -30.0, 24.5]), np.array([0, -172.0, 87.0])
    d = (a1 - a0) / np.linalg.norm(a1 - a0)
    long = float(np.linalg.norm(a1 - a0))
    b = Block((-13, -182, 14), (13, -20, 104), 0.5)
    t = (b.y - a0[1]) * d[1] + (b.z - a0[2]) * d[2]
    q = (b.z - a0[2]) * -d[1] + (b.y - a0[1]) * d[2]
    ax, aq = np.abs(b.x), np.abs(q)
    shape = lambda w, k: np.maximum(np.maximum(ax - w - 1.4, aq - w), (ax + aq) * 0.7071 - w * 1.13 - k)
    sleeve = both(shape(7.4, 0.6), np.maximum(15 - t, t - long + 4), 0.8)
    sleeve = cut(sleeve, both(ax - 1.4, np.maximum(np.maximum(6.7 - aq, 46 - t), t - long + 22), 0.4), 0.4)
    collar = both(shape(8.6, 0.8), np.maximum(12 - t, t - 34), 1.0)
    collar = collar + 0.5 * (np.abs((t / 2.6) % 1 - 0.5) < 0.24) * (t > 15) * (t < 30) * (q > 5)
    hinge = both(rod(b.x, b.y, b.z, (-7.4, a0[1] + 1, a0[2]), (7.4, a0[1] + 1, a0[2]), 6.2), -99, 0)
    neck = both(np.maximum(ax - 6.4, aq - 4.6), np.maximum(-t, t - 14), 0.6)
    latch = both(np.maximum(ax - 5, np.abs(q + 10) - 2.4), np.abs(t - 40) - 9, 0.8)
    f = np.minimum(np.minimum(np.minimum(sleeve, collar), np.minimum(hinge, neck)), latch)
    leg = skin(b, f, 60000)
    r = np.hypot(b.x, q)
    foot = both(r - np.interp(t, [long - 8, long - 6, long - 0.5, long, long + 2, long + 2.2, long + 4.4, long + 4.6, long + 6.6], [9.0, 11.6, 11.8, 10.4, 10.2, 8.0, 7.8, 5.4, 5.0]), np.maximum(long - 8 - t, t - long - 6.6), 0.4)
    foot = skin(b, foot, 14000)
    for p, kind in ((leg, "poly"), (foot, "rubber")):
        other = {"pos": p["pos"] * [1, 1, -1], "nor": p["nor"] * [1, 1, -1], "tri": np.asarray(p["tri"])[:, ::-1], "ao": p["ao"]}
        m[kind] += [p, other]


PARTS = {"elg1895": elg, "elghand1895": elghand, "x22": x22, "rail1022": lambda m: rail(m, 372, 478, 10.4, 19.5, 8.0), "rail-henry": lambda m: rail(m, 364, 490, 14.4, 23.6, 9.6), "rail-t1x": lambda m: rail(m, 370, 529.4, 10.4, 20.4, 8.6), "rings-low": rings, "zco527": zco, "bipod": bipod}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = Parts()
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
