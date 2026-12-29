# what makes a geissele super duty mod1: its 15 inch rail, its barrel and its muzzle
import numpy as np

import ar
from plain import skin, tube
from solid import Block, both, cut, join, ramp
from stock import screw

SKIRT = ar.draw([(424, 9), (484, 9), (484, -6), (479, -12), (476.4, -22), (472.6, -26.4), (447, -26.8), (442, -29.2), (433, -29.2), (429.6, -26), (429, -19), (424, -16)], [1, 1, 3, 8, 6, 3, 4, 3, 3, 3, 3, 2])


# the handguard: rail on top, then three flat faces on each side with long slots in them. end is where it stops up front
def guard(m, end=806.6, slots=8):
    b = Block((422, -30, -21), (end + 2.4, 33, 21), 0.6)
    az = np.abs(b.z)
    side = az - 19.4
    upper = (az - 19.4) * 0.72 + (b.y - 10.2) * 0.69
    under = (az - 19.4) * 0.80 + (-4.8 - b.y) * 0.60
    f = both(both(side, upper, 0.3), both(under, -19.9 - b.y, 0.4), 0.3)
    f = both(f, b.y - 21, 0.3)
    # the back end is a plain block with skirts that clamp on
    skirt = both(both(ar.flat(b, SKIRT) + 99 * (b.x > 485), side, 0.4), upper, 0.3)
    f = join(f, skirt, 0.5)
    f = both(f, np.maximum(424.4 - b.x, b.x - end + 0.62 * np.maximum(b.y - 10, 0) + 0.42 * np.maximum(-5 - b.y, 0)), 0.5)
    f = join(f, ar.rail(b, 424.4, end - 5.2, ((400, 436.4), (end - 19.6, end + 3.4))), 0.5)
    # hollow inside
    inner = both(np.hypot(b.y - 1, b.z) - 17.0, np.maximum(b.y - 18, -17.0 - b.y), 1)
    f = cut(f, inner, 0.6)
    f = cut(f, np.maximum(np.maximum(az - 13.6, b.y + 6), b.x - 481), 0.6)
    pill = lambda x0, v, w=12.6, r=3.5: np.hypot(np.maximum(np.abs(b.x - x0) - w, 0), v) - r
    for i in range(slots):
        x0 = 501.2 + 40 * i
        f = cut(f, np.maximum(pill(x0, b.y - 2.7), 12 - az), 0.5)
        # measured along each slanted face
        f = cut(f, np.maximum(pill(x0, (b.y + 12.4) * 0.8 + (az - 13.7) * 0.6), np.maximum(-under - 5, 7 - az)) + 99 * (b.y > -4), 0.5)
        if i:
            f = cut(f, np.maximum(pill(x0 - 0.6, (b.y - 15.0) * 0.72 - (az - 14.8) * 0.69), np.maximum(-upper - 5, 7 - az)) + 99 * (b.y < 8), 0.5)
    # sockets for a sling, one on each side near the back
    sock = np.sqrt((b.x - 492.4) ** 2 + ((b.y - 15.4) * 0.72 - (az - 14.4) * 0.69) ** 2)
    f = cut(f, np.maximum(sock - 6.0, 6 - az) + 99 * (b.y < 5), 0.3)
    m["riser"].append(skin(b, f, 190000))
    # a copper colored ring in each socket
    b = Block((484, 4, 5), (501, 26, 24), 0.3)
    e = (b.y - 15.4) * 0.72 - (b.z - 14.4) * 0.69
    n = (b.z - 19.4) * 0.72 + (b.y - 10.2) * 0.69
    q = np.hypot(b.x - 492.4, e)
    a = np.arctan2(e, b.x - 492.4)
    f = both(both(q - 6.6, 4.4 - q, 0.4), np.maximum(n - 0.7, -5 - n), 0.4)
    f = cut(f, np.maximum(np.abs((a / np.pi * 2 + 0.5) % 1 - 0.5) * 8 - 0.8, -0.6 - n), 0.2)
    m["brass"].append(ar.pair(skin(b, f, 7000)))
    b = Block((486, 6, 4), (499, 24, 20), 0.5)
    n = (b.z - 19.4) * 0.72 + (b.y - 10.2) * 0.69
    m["bore"].append(ar.pair(skin(b, np.maximum(np.hypot(b.x - 492.4, (b.y - 15.4) * 0.72 - (b.z - 14.4) * 0.69) - 5, np.abs(n + 4.4) - 1), 800)))
    for x0, y0 in ((437.6, -20.4), (463.4, -18)):
        for w in (1, -1):
            c = Block((x0 - 6, y0 - 5, 17 if w > 0 else -23), (x0 + 6, y0 + 7, 23 if w > 0 else -17), 0.3)
            q, h = np.hypot(c.x - x0, c.y - ar.up(x0, y0)), c.z * w - 19.4
            star = np.arctan2(c.y - ar.up(x0, y0), c.x - x0)
            m["studs"].append(skin(c, cut(both(q - 4.7 + 0.5 * np.maximum(h - 0.4, 0), h - 1.6, 0.6), np.maximum(q - 2.2 - 0.35 * np.cos(6 * star), 0.2 - h), 0.2), 3000))


# the barrel, and the gas block you can just see through the slots
def barrel(m, end=808):
    xs = [(424, 14), (428, 14), (429, 10.4), (470, 10.4), (480, 9.6), (688, 9.4), (689, 9.0), (end, 9.0)]
    m["barrel"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 64))
    b = Block((676, -13, -13), (704, 17, 13), 0.5)
    m["barrel"].append(skin(b, join(both(np.hypot(b.y, b.z) - 11.6, np.abs(b.x - 690) - 12, 0.8), both(np.hypot(b.y - 11.6, b.z) - 4.0, np.abs(b.x - 690) - 12, 0.6), 2), 6000))
    m["barrel"].append(tube(np.array([(424, 11.6, 0), (680, 11.6, 0)]), 2.4, 16))


# the four fluted muzzle
def muzzle(m):
    b = Block((805, -15, -15), (875, 15, 15), 0.34)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.z, b.y)
    edge = np.interp(b.x, [806, 807.4, 812, 813, 817, 826, 831.6, 868, 871, 873], [10.2, 11.4, 11.4, 12.4, 13.3, 13.3, 10.5, 10.5, 9.8, 8.4])
    f = both(r - edge, np.maximum(806.6 - b.x, b.x - 872.8), 0.5)
    # wrench flats, then three thin grooves
    flats = np.max([b.y * np.cos(k) + b.z * np.sin(k) for k in np.arange(6) * np.pi / 3], axis=0) - 11.9
    f = both(f, np.where(np.abs(b.x - 816) < 3.4, flats, -9), 0.3)
    f = cut(f, np.maximum(np.min([np.abs(b.x - x0) - 0.5 for x0 in (820.8, 823.2, 825.6)], axis=0), 12.4 - r), 0.2)
    f = cut(f, np.hypot(np.hypot(b.x - 817, b.y - 8.4), 0) - 1.2 + 9 * (b.z < 0), 0.2)
    # four slots that twist around it
    turn = (a - 0.022 * (b.x - 833) + 0.3) / (np.pi / 2) % 1 - 0.5
    slot = np.maximum(np.abs(turn) * np.pi / 2 * np.maximum(r, 5) - 3.4 * ramp(831, 840, b.x), np.maximum(832 - b.x, b.x - 867))
    f = cut(f, slot, 0.8)
    f = cut(f, np.maximum(r - 6.2, 828 - b.x), 0.6)
    m["barrel"].append(skin(b, f, 50000))
    m["bore"].append(tube(np.array([(826, 0, 0), (829, 0, 0)]), 6.1, 24))


# surefire's four prong hider, on the urgi. the shape is read off the maker's side photo of the whole upper.
# it's carved with the gaps straight up and across, then turned an eighth so the prongs end up there
def prongs(m):
    b = Block((768, -14, -14), (840, 14, 14), 0.3)
    r = np.hypot(b.y, b.z)
    edge = np.interp(b.x, [769.6, 771.4, 774.4, 777, 778, 795, 822, 822.3, 834, 837.4], [10.6, 12.4, 12.4, 11.6, 11.2, 11.2, 10.7, 10.4, 10.1, 8.4])
    f = both(r - edge, np.maximum(769.6 - b.x, b.x - 837.2), 0.4)
    # a flat on each side for the wrench, and three grooves
    f = both(f, np.where(np.abs(b.x - 786) < 3.3, np.abs(b.y + b.z) * 0.70711 - 9.9, -9), 0.2)
    f = cut(f, np.maximum(np.min([np.abs(b.x - x0) - 0.55 for x0 in (790.8, 793.0, 795.2)], axis=0), 10.4 - r), 0.15)
    # the gaps between the prongs, with a round end, and the tips cut at a slant
    slot = np.hypot(np.minimum(b.x - 801.6, 0), np.minimum(np.abs(b.y), np.abs(b.z))) - 3.5
    f = cut(f, np.maximum(slot, 4 - r), 0.4)
    f = cut(f, np.maximum(r - 6.4, 797 - b.x), 0.4)
    f = cut(f, (830 - b.x) * 0.6 + (r - 6.4) * 0.8, 0.3)
    p = skin(b, f, 50000)
    c = np.sqrt(0.5)
    turn = np.array([[1, 0, 0], [0, c, c], [0, -c, c]])
    m["barrel"].append({**p, "pos": p["pos"] @ turn, "nor": p["nor"] @ turn})
    m["bore"].append(tube(np.array([(796, 0, 0), (799, 0, 0)]), 6.2, 24))
    # bright washers behind it
    m["steel"].append(tube(np.array([(768.6, 0, 0), (769.8, 0, 0)]), 9.4, 48))
