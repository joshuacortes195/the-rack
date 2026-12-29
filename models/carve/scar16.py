# the fn scar 16s in black: a tall flat sided receiver with one long rail, the slotted handguard under it, a folding stock with a
# cheek piece, its own grip, a curved steel 30 round magazine, a two port brake and flip up sights. use: python scar16.py folder [names]
import sys
from collections import defaultdict

import numpy as np

import ar
import plain
from plain import glue, tube, write
from solid import Block, both, cut, join, ramp, rod
from sr15 import disc, photo

# the right side photo is 1.86 pixels a millimetre, going by the notches on the rail and the slots on the handguard
X, Y, mm, draw, room, box, pill, dot = photo(2, 166.5, 1.86)
# the left side photo, turned around so the muzzle points the same way
LX, LY, _, ldraw, lroom, lbox, lpill, ldot = photo(3, 169, 1.88)

# half width of the receiver from top to bottom: flat, then it swells out over the barrel, then flat again
SIDE = lambda y: np.interp(y, [Y(p) for p in (194, 151, 146, 140, 134, 128, 122, 97)], [21.2, 21.2, 20.9, 20.0, 18.7, 17.2, 16.0, 16.0])
# and of the handguard, which slants in at the bottom
TUBE = lambda y: np.interp(y, [Y(p) for p in (214, 191, 153)], [10.6, 22.4, 22.4])
PITCH = 10.0


# the mesh of a part, with the whole gun kept under 900 thousand triangles
def skin(b, f, count):
    return plain.skin(b, f, int(count * 0.64))


# ---- small things ----
# a countersunk screw with a six point star in it
def star(x, y, z, way, r=4.6):
    b = Block((x - r - 1, y - r - 1, z - 2.2), (x + r + 1, y + r + 1, z + 1.6), 0.22)
    if way < 0:
        b = Block((x - r - 1, y - r - 1, z - 1.6), (x + r + 1, y + r + 1, z + 2.2), 0.22)
    q, a, h = np.hypot(b.x - x, b.y - y), np.arctan2(b.y - y, b.x - x), (b.z - z) * way
    f = both(q - r, np.abs(h + 0.5) - 1.1, 0.3)
    f = cut(f, np.maximum(np.abs(q - r * 0.68) - 0.22, 0.25 - h), 0.1)
    f = cut(f, np.maximum(q - 1.75 - 0.42 * np.cos(6 * a), -0.7 - h), 0.1)
    return skin(b, f, 2600)


# a plain round pin, a bit proud of the side
def stud(x, y, z, way, r, dish=0.0):
    b = Block((x - r - 0.8, y - r - 0.8, z - 2.5), (x + r + 0.8, y + r + 0.8, z + 2.5), 0.25)
    q = np.hypot(b.x - x, b.y - y)
    f = both(q - r, np.abs(b.z - z + way) - 1.4, 0.35)
    if dish:
        f = cut(f, np.maximum(q - dish, 0.4 - (b.z - z + way) * way), 0.2)
    return skin(b, f, 1800)


# the toothed rail on top
def rail(b, x0, x1):
    az, top = np.abs(b.z), Y(77)
    f = both(both(np.maximum(b.y - top, Y(100) - b.y), az - np.interp(b.y - top, [-10.4, -6.3, -5.3, -2.7, 0], [10.4, 8.0, 10.6, 10.6, 8.6]), 0.3), np.maximum(X(x0) - b.x, b.x - X(x1)), 0.3)
    gap = 2.6 - np.abs((b.x - X(579.4) + PITCH / 2) % PITCH - PITCH / 2)
    gap = np.maximum(gap, X(499) - b.x)
    return cut(f, np.maximum(gap, top - 3.1 - b.y), 0.2)


# the long pods screwed to the side: a flat face with round ends that runs out into a nose
def pod(b, d, z, flat, x0, x1):
    fall = np.interp(b.x, [x0, x0 + (x1 - x0) * 0.6, x1], [0, 0.3 * flat, flat - 0.5])
    return both(d, np.maximum(np.abs(b.z) - z - flat + fall, z - 4 - np.abs(b.z)), 1.0)


# ---- the receiver ----
def upper(m):
    b = room(438, 1460, 74, 196, -26.4, 26.4, 0.6)
    az = np.abs(b.z)
    d = draw(b, [(468, 97), (1439, 97), (1453, 131), (1455, 152), (1455, 172), (960, 172), (944, 186), (896, 187), (896, 191), (468, 191)], [1, 0.4, 3, 1, 0.5, 5, 5, 1, 0.3, 0.4])
    f = both(d, (az - SIDE(b.y)) * 0.86, 0.35)
    # the shelf the rail stands on, stepped in from the sides
    f = join(f, both(draw(b, [(468, 86), (1434.6, 86), (1441, 102), (468, 102)], 0.3), az - 11.6, 0.3), 0.3)
    f = join(f, rail(b, 441, 1432.6), 0.3)
    # the cap at the back slopes down behind the rail
    f = join(f, both(draw(b, [(441, 83), (448, 77.6), (473.6, 77.6), (473.6, 90), (441, 90)], [0.5, 0.5, 0.3, 0.3, 0.3]), az - 13.4, 0.4), 0.2)
    # hollow at the front so the barrel shows
    f = cut(f, np.maximum(np.maximum(az - SIDE(b.y) + 2.4, X(1180) - b.x), np.maximum(b.y - Y(102), Y(200) - b.y)), 0.3)
    # long slots the handle slides in
    slot = np.minimum(pill(b, 709, 979, 108, 120), box(b, 709, 972, 108, 120, 0.4))
    f = cut(f, np.maximum(np.minimum(slot, dot(b, 716.6, 114.8) - 4.7), 11.6 - az), 0.2)
    # the door opening on the right and the windows near the front
    f = cut(f, np.maximum(draw(b, [(683, 151), (846, 151), (849, 154), (849, 172), (844, 178), (683, 178)], [1, 1, 1, 2, 1, 1]), 17 - b.z), 0.25)
    f = cut(f, np.maximum(box(b, 1277.6, 1325, 100, 140, 2.0), -b.z), 0.3)
    f = cut(f, np.maximum(np.minimum(lbox(b, 1289, 1332, 102, 142, 1.4), lbox(b, 1325, 1370, 114, 141, 1.4)), b.z), 0.3)
    # a thin line along the bottom edge
    f = cut(f, np.maximum(np.abs(b.y - Y(189)) - 0.35, 20.6 - az), 0.1)
    # the pods, three screws at the back and two at the front
    def nose(x0, x1, x2, y0, y1):
        mid, r, a = (y0 + y1) / 2, (y1 - y0) / 2, np.linspace(-np.pi / 2, np.pi / 2, 24)
        return draw(b, [(x0 + r - r * np.cos(t), mid - r * np.sin(t)) for t in a] + [(x1 + (x2 - x1) * np.cos(t), mid + 2 * np.cos(t) + r * np.sin(t)) for t in a], 0.05)
    f = join(f, pod(b, nose(851, 926, 953, 151, 180), 21.2, 3.4, X(922), X(953)), 0.3)
    f = join(f, pod(b, nose(1363, 1410, 1438, 96.6, 122), 16.0, 6.0, X(1408), X(1438)), 0.3)
    m["riser"].append(skin(b, f, 150000))
    # flat plates on the pods, held by the screws
    for x0, x1, y0, y1, z in ((855, 922, 154, 177, 24.6), (1366.6, 1412, 99.6, 119.4, 22.0)):
        c = room(x0 - 3, x1 + 3, y0 - 3, y1 + 3, z - 2, z + 1.4, 0.3)
        m["riser"].append(ar.pair(skin(c, both(pill(c, x0, x1, y0, y1), np.abs(c.z - z + 0.6) - 1.0, 0.3), 5000)))
    for w in (1, -1):
        for x in (866.6, 890, 913.4):
            m["screws"].append(star(X(x), Y(166), w * 24.9, w, 3.8))
        for x in (1376, 1403.4):
            m["screws"].append(star(X(x), Y(109.6), w * 22.3, w, 3.8))
        for x in (1193.4, 1214.4):
            m["screws"].append(star(X(x), Y(108.4), w * 16.1, w, 4.0))
        for x in (482.6, 503):
            m["screws"].append(star(X(x), Y(165), w * 21.3, w, 4.1))
    for x in (635.4, 657):
        m["screws"].append(star(X(x), Y(165), 21.3, 1, 4.1))
    for x in (530, 655, 773):
        m["screws"].append(star(LX(x), LY(161.6), -21.3, -1, 4.1))


# what shows through the openings: the slide, the door, the block at the front and the handles
def moving(m):
    b = room(702, 990, 104, 126, 9, 15.6, 0.4)
    f = both(np.minimum(box(b, 709.6, 872.6, 108.6, 119.6, 0.3), dot(b, 716.6, 114.8) - 4.4), np.abs(b.z - 12.8) - 1.9, 0.25)
    f = join(f, both(box(b, 893, 980, 108.6, 119.6, 0.3), np.abs(b.z - 12.2) - 1.9, 0.25), 0)
    f = cut(f, np.maximum(dot(b, 825.4, 113.4) - 1.0, 13.8 - b.z), 0.2)
    m["bolt"].append(ar.pair(skin(b, f, 12000)))
    b = room(866, 900, 104, 126, 9, 13, 0.4)
    m["action"].append(ar.pair(skin(b, both(box(b, 868, 897, 107, 121, 0.3), np.abs(b.z - 10.8) - 1, 0.2), 900)))
    # the slide behind the door opening, with a long framed panel
    b = room(680, 852, 148, 182, 13, 22, 0.35)
    f = both(box(b, 684, 838, 152, 177.4, 0.3), np.abs(b.z - 17.4) - 2.4, 0.3)
    f = join(f, both(box(b, 731, 837, 152.6, 176.6, 0.6), np.abs(b.z - 17.8) - 2.8, 0.3), 0.2)
    f = cut(f, np.maximum(box(b, 736.6, 833, 157, 173, 0.8), 19.9 - b.z), 0.2)
    f = cut(f, np.maximum(np.abs(dot(b, 720.6, 160.6) - 2.7) - 0.3, 19.2 - b.z), 0.1)
    m["bolt"].append(skin(b, f, 16000))
    b = room(834, 852, 148, 182, 14, 19, 0.35)
    m["action"].append(skin(b, both(box(b, 836, 850, 151, 178, 0.3), np.abs(b.z - 16.4) - 1.2, 0.2), 900))
    # the bright block that kicks the cases away
    b = room(658, 696, 146, 186, 15, 29, 0.35)
    d = draw(b, [(663, 157), (668, 151), (676, 150), (690, 151.6), (692, 160), (690, 176), (684, 180), (668, 181), (667, 174), (663, 170)], [2, 3, 3, 1, 3, 2, 1, 1, 1, 1])
    f = both(d, np.maximum(b.z - np.interp(b.x, [X(664), X(670), X(692)], [24.8, 26.4, 21.8]), 18 - b.z), 0.6)
    m["steel"].append(skin(b, f, 9000))
    # the block behind the front windows: a bright plate with a dark drum and a hole right through
    b = room(1274, 1376, 98, 144, -14.6, 14.6, 0.5)
    az = np.abs(b.z)
    f = both(box(b, 1290, 1330, 104, 139, 0.6), az - 9, 0.4)
    f = join(f, both(np.hypot(b.y - Y(119), b.z) - 8.6, np.maximum(X(1330) - b.x, b.x - X(1372)), 0.4), 0.2)
    f = cut(f, dot(b, 1303, 117) - 2.7, 0.2)
    m["action"].append(skin(b, f, 14000))
    b = room(1274, 1296, 98, 144, -14.6, 14.6, 0.4)
    r = np.hypot(b.y - Y(119), b.z)
    f = both(both(box(b, 1279, 1286, 101, 139, 0.5), np.abs(b.z) - 13.2, 0.5), 3 - r, 0.3)
    m["steel"].append(skin(b, f, 6000))
    b = room(1284, 1300, 98, 144, -14, 14, 0.4)
    r, a = np.hypot(b.y - Y(121), b.z), np.arctan2(b.y - Y(121), b.z)
    f = both(r - 9.6 + 0.6 * (np.cos(a * 14) > 0.4), np.maximum(X(1286) - b.x, b.x - X(1296)), 0.4)
    m["knobs"].append(skin(b, f, 7000))
    # the handle on the right points straight out, the one on the left turns down
    out = lambda b, a, c: np.minimum(join(rod(b.x, b.y, b.z, a, c, 4.1), rod(b.x, b.y, b.z, tuple(np.array(a) + (np.array(c) - a) * 0.45), c, 3.9, 6.6), 0.8), rod(b.x, b.y, b.z, a, tuple(np.array(a) + (np.array(c) - a) * 0.12), 5.2))
    for a, c in (((X(972.4), Y(114), 13), (X(972.4), Y(116.4), 40)), ((LX(983), LY(112), -13), (LX(985), LY(139), -36))):
        lo, hi = np.minimum(a, c) - 8, np.maximum(a, c) + 8
        b = Block(lo, hi, 0.4)
        f = out(b, a, c)
        u = (np.array(c) - a) / np.linalg.norm(np.array(c) - a)
        f = cut(f, rod(b.x, b.y, b.z, tuple(np.array(c) - 9 * u), tuple(np.array(c) + 3 * u), 3.9), 0.4)
        m["knobs"].append(skin(b, f, 12000))
        e = np.array(c) - 8.7 * u
        m["bore"].append(tube(np.array([e, e + 0.2 * u]), np.array([3.9, 0.01]), 24))
    # the round loops at the back for a sling
    b = room(464, 504, 92, 128, 10, 27, 0.35)
    q = dot(b, 483.6, 110.6)
    f = both(np.minimum(q - 7.0, both(q - 9, np.maximum(b.y - Y(110), -1e3), 1) + 9), np.maximum(b.z - 24.6, 12 - b.z), 0.8)
    f = cut(f, np.maximum(q - 5.1, 13 - b.z), 0.4)
    m["knobs"].append(ar.pair(skin(b, f, 9000)))
    m["bore"] += [disc(X(483.6), Y(110.6), w * 16.4, 5.2) for w in (1, -1)]


# the handguard, its slots are 40 millimetres apart
def guard(m):
    b = room(892, 1459, 150, 216, -24, 24, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(896, 186), (926, 184.6), (943, 179), (953, 170), (967, 154), (1455, 154), (1455.6, 192), (1444, 213.4), (952, 213.4), (950, 215), (896, 215)], [0.3, 8, 10, 10, 5, 0.3, 2, 0.4, 0.3, 0.3, 0.4])
    f = both(d, (az - TUBE(b.y)) * 0.86, 0.3)
    f = cut(f, np.maximum(np.maximum((az - TUBE(b.y) + 2.6) * 0.86, Y(209) - b.y), X(900) - b.x), 0.4)
    holes = []
    for i in range(6):
        x0, x1 = 1006.4 + 74.4 * i, 1065.6 + 74.4 * i
        holes += [np.maximum(box(b, x0, x1, 167, 179.6, 2.0), 16 - az), np.maximum(box(b, x0 - 0.6, x1 - 0.6, 198.4, 206.8, 1.6), 8 - az)]
        # and the ones along the bottom
        holes.append(np.maximum(both(np.abs(b.x - (X(x0) + X(x1)) / 2) - 16, az - 3.5, 2.0), b.y - Y(206)))
    f = cut(f, np.min(holes, axis=0), 0.3)
    m["riser"].append(skin(b, f, 120000))


# the lower: magazine well, trigger guard and the edge the grip sits against
def lower(m):
    b = room(466, 886, 188, 333, -20, 20, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(480, 191), (880.6, 191), (880.6, 216), (873, 222), (858, 224), (843, 238), (842, 286), (847, 290), (846, 298), (840, 301), (716, 322), (709, 328.6), (598, 328.6), (598, 271), (537, 271), (533, 259), (515, 243), (500, 237.6), (484, 246), (471, 246), (471, 224), (480, 218)],
             [0.4, 1, 3, 3, 7, 7, 1, 1, 1, 1, 2, 3, 0.4, 0.4, 0.4, 3, 8, 5, 3, 1, 1, 1])
    half = 14.6 - 7.4 * ramp(Y(269), Y(274), b.y) * ramp(X(716), X(711), b.x)
    f = both(d, az - half, 0.45)
    # the lip around the magazine
    line = b.y - (Y(309.6) + (b.x - X(716)) * (19.6 / 130))
    f = join(f, both(np.maximum(d, line), az - 16.0, 0.7) + 9 * (b.x < X(713)), 1.2)
    f = cut(f, draw(b, [(607, 270), (712.4, 270), (712.4, 322.6), (607, 322.6)], [5.5, 5, 6, 8]), 0.5)
    # open underneath for the magazine
    f = cut(f, np.maximum(np.maximum(X(718) - b.x, b.x - X(836)), np.maximum(az - 12.0, b.y - Y(272))), 0.4)
    # a strip along the seam
    f = join(f, both(box(b, 482, 702, 191, 196, 0.3), az - 15.3, 0.3), 0.1)
    # right side: the fence around the magazine button and the pocket behind it
    pocket = draw(b, [(678, 217), (700, 215), (734, 217), (736, 240), (732, 260), (712, 264), (684, 262), (673, 244), (674, 228)], [5, 6, 6, 8, 6, 5, 7, 8, 5])
    f = cut(f, np.maximum(pocket, 13.4 - b.z), 0.3)
    q = draw(b, [(680, 213), (724, 213), (738.6, 224), (738.6, 253), (724, 265), (680, 265)], [0.5, 7, 7, 7, 7, 0.5])
    fence = np.maximum(np.maximum(q, -3.4 - q), X(710.6) - b.x)
    f = join(f, both(fence, np.maximum(b.z - 18.6, 10 - b.z), 0.6), 0.3)
    f = join(f, both(box(b, 688, 711, 216.6, 221.4, 0.6), np.maximum(b.z - 16.6, 10 - b.z), 0.4), 0.3)
    # left side: two ledges around the catch and the slot next to it
    for y0, y1 in ((217.6, 227.6), (257, 267)):
        f = join(f, both(lbox(b, 690, 737, y0, y1, 1.4), np.maximum(-b.z - 18.4, b.z + 10), 0.6), 0.5)
    f = cut(f, np.maximum(lbox(b, 704, 720, 193, 226, 1.0), b.z + 12.8), 0.2)
    f = cut(f, np.maximum(lpill(b, 700, 776, 235.4, 248.6), b.z + 13.0), 0.2)
    m["riser"].append(skin(b, f, 110000))
    # trigger
    b = room(624, 664, 262, 326, -7, 7, 0.35)
    d = draw(b, [(628, 262), (628.6, 284), (630, 300), (637, 315), (642.6, 322), (644, 321), (639, 306), (638.6, 294), (643, 283), (652, 273), (664, 268), (664, 262)], [1, 8, 10, 8, 0.5, 0.5, 8, 8, 8, 6, 1, 1])
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 3.8, 0.9), 8000))


def controls(m):
    # the safety, both sides: a drum with a slot, a pointed front and a slim tail
    b = room(556, 618, 208, 246, 12, 21, 0.3)
    q = dot(b, 594.6, 227.6)
    d = np.minimum(q - 7.0, draw(b, [(590, 216), (604, 217), (613.6, 226.6), (604, 238), (590, 238)], [1, 2, 0.4, 2, 1]))
    f = both(d, np.abs(b.z - 15.6) - 1.8, 0.4)
    f = join(f, both(draw(b, [(562, 217.4), (583, 215), (585, 220), (585, 232), (580, 226), (575, 223.6), (563, 224.4)], [1, 2, 1, 1, 3, 3, 1]), np.abs(b.z - 16.4) - 1.9, 0.5), 0.3)
    f = cut(f, np.maximum(np.abs(q - 4.7) - 0.3, 17.0 - b.z), 0.15)
    f = cut(f, np.maximum(box(b, 589, 600, 224.4, 230.6, 0.3), 16.2 - b.z), 0.2)
    m["knobs"].append(ar.pair(skin(b, f, 9000)))
    # the thin lever above the button, right side
    b = room(630, 720, 194, 222, 12, 22, 0.3)
    d = draw(b, [(635, 210), (655, 210), (670, 206), (688, 201), (712, 201), (713, 208.6), (690, 208.6), (672, 213), (660, 216.6), (635, 216)], [1.4, 6, 10, 10, 0.6, 0.6, 10, 10, 4, 1.4])
    f = both(d, np.abs(b.z - 17.4) - np.interp(b.x, [X(655), X(664)], [2.8, 1.8]), 0.5)
    f = join(f, both(box(b, 702, 712, 200, 216, 0.6), np.maximum(b.z - 17, 12 - b.z), 0.4), 0.3)
    m["knobs"].append(skin(b, f, 9000))
    # the slanted button with small squares cut in it
    b = room(676, 726, 224, 264, 12, 20, 0.25)
    f = both(rodlike(b, (708.4, 238), (693, 251.6), 5.7), np.maximum(b.z - 17.4, 12 - b.z), 0.6)
    u, v = (b.x + b.y) * 0.70711 / 1.35, (b.x - b.y) * 0.70711 / 1.35
    f = f + 0.4 * (np.maximum(np.abs(u % 1 - 0.5), np.abs(v % 1 - 0.5)) > 0.33) * (b.z > 16.6) * (rodlike(b, (708.4, 238), (693, 251.6), 5.1) < 0)
    m["knobs"].append(skin(b, f, 14000))
    # pins
    for x, y, r in ((681.6, 231, 3.5), (570, 204.6, 2.6), (631.4, 254, 1.9), (864.6, 208, 4.4)):
        m["studs"].append(stud(X(x), Y(y), 15.0, 1, r, 0 if r > 3 else r * 0.45))
    for x, y, r in ((575, 207, 4.6), (600, 203.6, 3.2), (637.6, 257, 3.9), (687.6, 233, 4.2), (872.6, 210.4, 3.1)):
        m["studs"].append(stud(LX(x), LY(y), -15.0, -1, r, 0 if x < 860 else 1.7))
    # the catch on the left: a ribbed oval on a stem
    b = lroom(696, 726, 158, 230, -27, -12, 0.3)
    paddle = lpill(b, 701.4, 720.6, 162.6, 185)
    f = both(paddle, np.abs(b.z + 24.0) - 1.5, 0.5)
    f = f + 0.45 * (np.abs((b.y / 1.75) % 1 - 0.5) < 0.22) * (b.z < -24.6)
    f = join(f, both(lbox(b, 706.6, 715.4, 178, 210, 0.6), np.abs(b.z + 22.8) - 1.5, 0.4), 0.5)
    f = join(f, both(lbox(b, 706.6, 715.4, 200, 222, 0.6), np.maximum(-b.z - 21.4, b.z + 12.6), 0.4), 0.3)
    f = f + 0.4 * (np.abs((b.y / 1.75) % 1 - 0.5) < 0.22) * (b.y < LY(204)) * (b.z < -20.6)
    m["knobs"].append(skin(b, f, 14000))
    # the second magazine button, an oval with squares, and the bar it rides on
    b = lroom(688, 736, 228, 262, -21, -12, 0.25)
    d = ldraw(b, [(692, 246), (696, 238), (714, 232.6), (728, 233), (732, 240), (731, 250), (722, 256), (706, 258), (694, 254)], [4, 5, 6, 4, 3, 4, 5, 5, 4])
    f = both(d, np.maximum(-b.z - 18.6, b.z + 12), 0.8)
    f = f + 0.4 * (np.maximum(np.abs((b.x / 1.5) % 1 - 0.5), np.abs((b.y / 1.5) % 1 - 0.5)) > 0.33) * (b.z < -17.6) * (d < -0.9) * (b.x < LX(717))
    m["knobs"].append(skin(b, f, 13000))
    b = lroom(724, 780, 232, 252, -16, -11, 0.3)
    m["bolt"].append(skin(b, both(lpill(b, 712, 774.6, 236.8, 247.4), np.abs(b.z + 13) - 1.3, 0.3), 3000))
    # the end plate between the receiver and the hinge
    b = room(460, 484, 88, 250, -21, 21, 0.45)
    az = np.abs(b.z)
    f = both(box(b, 462.6, 469.8, 91, 247, 0.4), az - np.interp(b.y, [Y(247), Y(190), Y(151), Y(122)], [14, 19.6, 20.4, 15.4]), 0.4)
    m["hard"].append(skin(b, f, 9000))
    b = room(464, 484, 186, 250, -15, 15, 0.35)
    f = both(draw(b, [(469, 191), (480.6, 191), (480.6, 216), (476, 222), (472, 222), (469, 214)], [0.3, 0.3, 1, 2, 2, 1]), np.abs(b.z) - 13.6, 0.4)
    m["steel"].append(skin(b, f, 4000))


# a stadium between two spots on the photo
def rodlike(b, p, q, r):
    ax, ay, bx, by = X(p[0]), Y(p[1]), X(q[0]), Y(q[1])
    s = np.clip(((b.x - ax) * (bx - ax) + (b.y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    return np.hypot(b.x - ax - s * (bx - ax), b.y - ay - s * (by - ay)) - r


# the barrel, the wider collar near its end and a short bare tip for the muzzle device
def barrel(m):
    xs = [(1000, 8.6), (1246, 8.6), (1246.4, 9.6), (1254, 9.6), (1254.4, 8.4), (1295, 8.4), (1295.4, 7.0), (1579, 6.9), (1583, 8.2), (1601, 8.3), (1601.4, 6.4), (1628, 6.3)]
    m["barrel"].append(tube(np.array([(X(x), 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 72))
    m["barrel"].append(tube(np.array([(X(1628), 0, 0), (X(1628.4), 0, 0)]), np.array([6.3, 3.0]), 72))
    m["bore"].append(tube(np.array([(X(1628), 0, 0), (X(1628.2), 0, 0)]), np.array([3.2, 0.01]), 24))


def body(m):
    upper(m)
    moving(m)
    guard(m)
    lower(m)
    controls(m)
    barrel(m)


# ---- the brake: two big windows through it, small holes up top and three rings around the back ----
def brake(m):
    b = Block((X(1598), -12, -12), (X(1730), 12, 12), 0.32)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    edge = np.interp(b.x, [X(p) for p in (1601, 1603, 1605, 1606, 1607, 1613, 1727, 1728)], [8.6, 9.2, 9.2, 8.8, 9.4, 10.5, 10.5, 10.1])
    f = both(r - edge, np.maximum(X(1601.6) - b.x, b.x - X(1728)), 0.3)
    # flats down the front half, top, bottom and both sides
    flat = np.maximum(np.max([b.y * np.cos(k) + b.z * np.sin(k) for k in np.arange(8) * np.pi / 4], axis=0) - 10.0, X(1647) - b.x)
    f = both(f, np.where(b.x > X(1646), flat, -9), 0.2)
    for x in (1633.6, 1638.4, 1643.2):
        f = cut(f, np.maximum(np.abs(b.x - X(x)) - 0.7, 9.6 - r), 0.2)
    for x0, x1 in ((1663.6, 1690), (1698, 1717.6)):
        f = cut(f, box(b, x0, x1, 154, 180.6, 3.0), 0.5)
    for x, k in ((1651, 0.95), (1653.4, -0.04)):
        for w in (1, -1):
            f = cut(f, np.maximum(np.hypot(b.x - X(x), b.y * np.cos(k) - b.z * w * np.sin(k)) - 1.4, 5 - (b.z * w * np.cos(k) + b.y * np.sin(k))), 0.15)
    f = cut(f, np.maximum(r - 4.2, X(1658) - b.x), 0.3)
    m["barrel"].append(skin(b, f, 50000))
    m["bore"].append(tube(np.array([(X(1658.4), 0, 0), (X(1658.6), 0, 0)]), np.array([4.1, 0.01]), 24))


# ---- the folding stock ----
TOP = lambda x: Y(np.interp(x, [X(p) for p in (180, 188, 232, 250, 300, 400, 414, 424, 436)], [127, 124, 112.4, 109.4, 104.6, 95.6, 91.6, 89, 88.4]))


# round over the top, w half wide and turning over the first h millimetres
def crown(b, top, w, h, n=2.5):
    up = np.clip((b.y - top + h) / h, 0, 3)
    return ((up ** n + (np.abs(b.z) / w) ** n) ** (1 / n) - 1) * min(w, h) * 0.9


def stock(m):
    # the cheek piece
    b = room(176, 442, 84, 188, -23, 21, 0.5)
    d = draw(b, [(181, 128), (186, 124.4), (232, 112.4), (252, 109), (400, 95.6), (414, 91.8), (424, 88.6), (436, 88.4), (437, 108), (424, 114), (419, 140), (415, 178), (410, 183), (196, 183), (191, 178), (184, 154)], [2, 3, 12, 14, 12, 6, 4, 1, 1, 3, 3, 3, 3, 1.6, 2, 8])
    f = both(d, crown(b, TOP(b.x), 18.6, 17), 0.7)
    # the pocket at the back with a raised rim and a wedge left inside
    hole = draw(b, [(188.6, 128), (200, 124), (222, 118.6), (222.6, 138), (214, 150), (203, 156), (195, 153), (189, 140)], [2, 4, 1.4, 5, 7, 6, 4, 6])
    rim = np.maximum(np.maximum(hole - 1.8, -hole), b.z - crownwide(b, 18.9, 17))
    f = join(f, np.maximum(rim, 12 - b.z), 0.4)
    f = cut(f, np.maximum(hole, 5 - b.z), 0.4)
    f = join(f, both(draw(b, [(192, 131), (218, 129.6), (208, 150), (200, 150)], [1, 1, 2, 2]), np.maximum(b.z - 11, 4 - b.z), 0.5), 0.3)
    # a ring around the pin, both sides
    f = cut(f, np.maximum(np.abs(dot(b, 214.6, 169.6) - 4.2) - 0.3, 17.6 - np.abs(b.z)), 0.1)
    # left side: a raised corner with the folding button in it
    lump = lbox(b, 364, 430, 112, 166, 8.0)
    f = join(f, both(lump + 4, np.maximum(-b.z - 21.4, b.z + 10), 3.0), 5.0)
    f = cut(f, np.maximum(lbox(b, 387, 420, 124, 159, 3.4), b.z + 18.0), 0.4)
    m["poly"].append(skin(b, f, 90000))
    b = lroom(384, 424, 120, 163, -22, -15, 0.35)
    m["poly"].append(skin(b, both(lbox(b, 389, 418, 126, 157, 3.0), np.maximum(-b.z - 21.0, b.z + 16), 0.8), 6000))
    m["studs"].append(stud(X(409.6), Y(135), 18.6, 1, 2.9, 1.2))
    # the long part under it
    b = room(204, 430, 176, 251, -19, 19, 0.5)
    az = np.abs(b.z)
    d = draw(b, [(206, 178), (424, 178), (424, 247.6), (226.6, 247.6), (219, 224)], [0.4, 0.4, 0.5, 0.5, 12])
    keel = both(az - 16.8, Y(247.6) - b.y, 5.0)
    f = both(d, keel, 0.4)
    # a patch of small squares where you push it, left side
    patch = np.maximum(ldot(b, 426, 195) - 11.6, b.x - LX(425))
    f = cut(f, np.maximum(np.abs(patch) - 0.4, b.z + 16.4), 0.1)
    f = f + 0.4 * (np.maximum(np.abs((b.x / 1.5) % 1 - 0.5), np.abs((b.y / 1.5) % 1 - 0.5)) > 0.34) * (patch < -0.6) * (b.z < -15)
    m["poly"].append(skin(b, f, 42000))
    slider(m)
    pad(m)
    hinge(m)


# how far out the cheek piece is at each height
def crownwide(b, w, h, n=2.5):
    up = np.clip((b.y - TOP(b.x) + h) / h, 0, 1)
    return w * np.maximum(1 - up ** n, 0.0) ** (1 / n)


# the part that slides out, with the slotted corner and the notched front edge
def slider(m):
    b = room(33, 240, 129, 399, -20, 16, 0.55)
    az = np.abs(b.z)
    bar = both(both(box(b, 100, 236, 138.6, 240.4, 0.5), az - 12.6, 3.0), b.y - Y(138.6), 0.5)
    d = draw(b, [(36, 133), (113, 133), (122, 139), (130, 166), (139, 210), (142, 226), (152, 240), (158, 240.4), (149, 246), (142, 259), (85, 368), (76, 383), (62, 391.6), (42, 394.6), (36, 392)], [0.5, 4, 5, 20, 20, 8, 3, 1, 6, 8, 20, 9, 9, 3, 0.5])
    # the front edge rolls over, that's where the fingers go
    front = np.clip(1 + d / 8.0, 0, 1) * ramp(Y(236), Y(262), b.y) * ramp(X(44), X(70), b.x)
    f = join(both(d, (az - 14.4 + 6.5 * (1 - np.sqrt(1 - front ** 2))) * 0.85, 1.0), bar, 0.3)
    f = cut(f, np.maximum(box(b, 184, 226, 110, 160, 0.4), 4 - b.z), 0.2)
    f = cut(f, pill(b, 45.6, 110, 140, 149.6), 0.6)
    q = dot(b, 75.6, 167)
    f = cut(f, np.minimum(q - 3.9, np.maximum(q - 5.6, 10.6 - az)), 0.4)
    # notches for the fingers, each a slanted scoop with a lip
    for i in range(8):
        x, y = 140.6 - 8.15 * i, 260 + 14.95 * i
        u, v = (b.x - X(x)) * 0.985 - (b.y - Y(y)) * 0.17, (b.y - Y(y)) * 0.985 + (b.x - X(x)) * 0.17
        f = join(f, np.sqrt((np.maximum(np.abs(u) - 4.0, 0)) ** 2 + (v + 1.1) ** 2 + (np.maximum(az - 11.6 + 0.62 * np.maximum(u, 0), 0)) ** 2) - 1.6 + 9 * (d > 1.6), 0.6)
        f = cut(f, np.sqrt((np.maximum(np.abs(u) - 4.6, 0)) ** 2 + (v - 0.8) ** 2 + (np.maximum(7 - az, 0)) ** 2) - 1.4, 0.4)
    # left side: a boxy housing with a wide button in it
    house = ldraw(b, [(43, 195), (105, 195), (112, 206), (120, 236), (117, 248), (103, 250), (99, 240), (54, 240), (52, 248), (43, 248)], [1, 3, 5, 6, 4, 2, 1, 1, 1, 1])
    f = join(f, both(house, np.maximum(-b.z - 19.0, b.z + 10), 0.8), 0.6)
    f = cut(f, np.maximum(lbox(b, 52, 99, 197.6, 246, 0.8), b.z + 13), 0.4)
    m["poly"].append(skin(b, f, 105000))
    b = lroom(50, 102, 194, 244, -21, -11, 0.4)
    out = np.interp(b.y, [LY(240), LY(219), LY(217), LY(199)], [13.6, 18.0, 18.4, 18.4])
    m["poly"].append(skin(b, both(lbox(b, 53, 98, 199, 239, 0.8), np.maximum(-b.z - out, b.z + 12), 0.6), 7000))
    for w in (1, -1):
        m["studs"].append(stud(X(46.4), Y(260), w * 14.6, w, 3.0))
        m["bore"].append(disc(X(39), Y(150), w * 13.0, 0.4, 8))


# the rubber pad with its row of teeth
def pad(m):
    b = room(-2, 46, 118, 412, -19, 19, 0.5)
    d = draw(b, [(3, 126), (6, 121.6), (30, 125.6), (39, 130), (41.6, 137), (37.4, 145), (37.6, 300), (38, 390), (42.6, 400), (36, 405.6), (8, 409), (4, 407), (4, 396), (9, 370), (12.4, 330), (13, 280), (10, 220), (5, 160)], [2, 3, 5, 4, 2, 6, 30, 6, 2, 3, 2, 1.6, 8, 20, 20, 20, 20, 20])
    back = b.x - X(np.interp(b.y, [Y(p) for p in (409, 370, 330, 280, 220, 160, 122)], [4, 9, 12.4, 13, 10, 5, 3]))
    tooth = 1.5 * np.clip(1 - 2.2 * np.abs(((b.y - Y(160)) / 4.35) % 1 - 0.5), 0, 1) * (b.y < Y(159)) * (b.y > Y(371))
    f = both(d - tooth * ramp(3, 1, back) + 0.0, crownpad(b), 1.4)
    m["rubber"].append(skin(b, f, 60000))


# the pad is a tall oval from behind
def crownpad(b):
    top, low = Y(121.6), Y(409)
    mid, tall = (top + low) / 2, (top - low) / 2
    return ((np.abs((b.y - mid) / tall) ** 7 + (np.abs(b.z) / 16.4) ** 7) ** (1 / 7) - 1) * 15


# the hinge: a tall pin on the right between stacked knuckles, and the block it folds on
def hinge(m):
    b = room(412, 468, 84, 254, -21, 27, 0.42)
    az = np.abs(b.z)
    wide = np.interp(b.y, [Y(247), Y(190), Y(151), Y(118), Y(90)], [14.6, 18.4, 19.0, 15.4, 13.6])
    f = both(draw(b, [(447, 90.6), (463, 90.6), (463, 247), (440, 247), (440, 112), (447, 110)], [1.4, 0.4, 0.5, 1, 1, 1]), az - wide, 0.5)
    # it fills in behind the pin, up to the stock
    f = join(f, both(box(b, 413, 456, 113, 247, 0.6), np.maximum(b.z - 13.0, -b.z - 13.0), 0.6), 0.3)
    # and up top, so no light comes through beside the cheek piece
    f = join(f, both(box(b, 424, 450, 92, 120, 0.6), az - 11.0, 0.6), 0.3)
    pin = np.hypot(b.x - X(434), b.z - 16.4)
    part = lambda r, y0, y1: both(pin - r, np.maximum(b.y - Y(y0), Y(y1) - b.y), 0.5)
    f = join(f, both(box(b, 432, 456, 112, 250, 1.4), np.maximum(b.z - 19.6, 6 - b.z), 0.6), 0.4)
    for r, y0, y1 in ((7.0, 112, 144), (8.8, 145.4, 178.6), (8.0, 180, 197), (8.8, 198.4, 232), (6.8, 233.4, 250.6)):
        f = join(f, part(r, y0, y1), 0.3)
    # the dark windows beside the pin
    for y0, y1 in ((146, 178), (199, 232)):
        f = cut(f, np.maximum(box(b, 445, 455, y0, y1, 0.6), 12 - b.z), 0.3)
    f = cut(f, np.maximum(np.abs(dot(b, 433, 214.6) - 2.1) - 0.25, 22 - b.z), 0.1)
    # hooks on the left that catch the button
    for y0, y1 in ((176, 191), (201, 217)):
        f = cut(f, np.maximum(lbox(b, 441, 451, y0, y1, 0.6), b.z + 12), 0.3)
    f = cut(f, np.maximum(np.abs(b.y - LY(222)) - 0.35, b.z + 15), 0.1)
    # little hooks on top
    f = join(f, both(np.hypot(b.x - X(444), b.y - Y(94)) - 3.0, az - 9, 0.5), 0.4)
    f = cut(f, np.maximum(np.hypot(b.x - X(444), b.y - Y(94)) - 1.4, 6 - az), 0.2)
    m["hard"].append(skin(b, f, 60000))


# ---- the grip ----
def grip(m):
    b = room(454, 602, 232, 456, -18, 18, 0.42)
    d = draw(b, [(494, 240), (505, 236.6), (518, 243), (533, 258), (538, 271.4), (598, 271.4), (598, 329), (588, 331), (578, 340), (573, 353), (556, 440), (557, 447), (552, 452.6), (520, 449), (482, 443), (459, 436.6), (460.6, 427), (468, 400), (482, 362), (499, 330), (512, 306), (515, 288), (513, 266), (505, 250)],
             [1.4, 4, 8, 6, 0.8, 0.6, 1, 5, 6, 10, 2, 1.6, 2, 20, 20, 1.6, 2, 30, 30, 20, 8, 10, 12, 6])
    half = np.interp(b.y, [Y(450), Y(400), Y(340), Y(300), Y(275), Y(240)], [15.4, 14.6, 13.8, 13.4, 14.0, 13.0])
    # the edges round off, but not up where it meets the receiver
    k = np.clip(np.maximum(b.x - X(588), (b.y - Y(300)) * 0.4 + (b.x - X(520)) * 0.5) / 8, 0, 1) * ramp(Y(338), Y(322), b.y)
    t = np.clip(-d / 9.0, 0, 1)
    half = half - half * 0.46 * (1 - np.sqrt(1 - (1 - t) ** 2)) * (1 - k)
    f = both(d, (np.abs(b.z) - half) * 0.84, 0.5)
    f = join(f, both(np.maximum(d, b.y - (Y(440) - (b.x - X(480)) * 0.13)), np.abs(b.z) - half - 0.5, 0.5), 0.4)
    # sunk panels with a sandy skin on the sides, the front and the back
    side = draw(b, [(523, 323), (544, 335), (549, 350), (549, 372), (541, 438.6), (482, 430.6), (478, 422), (490, 382), (508, 334)], [6, 6, 4, 20, 3, 3, 3, 30, 8])
    strip = np.maximum(draw(b, [(561, 354), (580, 348), (565, 440), (553, 440)], [2, 1, 1, 3]), -99)
    hind = np.maximum(draw(b, [(440, 430), (452, 385), (470, 340), (497, 312), (505, 322), (490, 346), (476, 390), (466, 430)], [1, 1, 1, 2, 3, 10, 10, 2]), -99)
    p = np.minimum(side + 99 * (np.abs(b.z) < 6), np.minimum(strip, hind))
    noise = np.sin(b.x * 2.5 + 1.2 * np.sin(b.y * 1.3)) * np.sin(b.y * 2.4 + 1.2 * np.sin(b.x * 1.1)) + 0.5 * np.sin(b.z * 2.5) * (np.abs(b.z) < 11)
    f = f + ramp(0.3, -0.3, p) * (0.65 - 0.4 * np.clip(noise + 0.15, 0, 0.8))
    m["grip"].append(skin(b, f, 110000))


# ---- the curved magazine ----
HIND = lambda y: X(np.interp(y, [Y(p) for p in (515, 490, 470, 440, 410, 385, 360, 340, 320, 300, 270)], [754, 749.6, 745.4, 738.2, 731.4, 726.2, 722, 719.6, 717.6, 716.6, 716]))


def magazine(m):
    b = room(708, 874, 270, 520, -14, 14, 0.45)
    az = np.abs(b.z)
    u = (b.x - HIND(b.y)) * 0.975
    wide = np.interp(b.y, [Y(490), Y(300)], [118.6 * mm, 115.6 * mm])
    floor = np.interp(b.x, [X(p) for p in (752, 760, 790, 792, 853, 868)], [Y(p) for p in (513.6, 513, 503, 505, 489.6, 484.4)])
    f = both(both(u - wide, -u, 1.0), np.maximum(b.y - Y(274), floor - b.y), 0.4)
    # slimmer along the spine and the front
    half = 11.4 - 1.2 * ramp(4.6, 4.0, u) - 0.9 * ramp(wide - 3.4, wide - 2.8, u)
    f = both(f, az - half, 0.7)
    # two tall ribs and a wide round groove, all bending with it
    end = lambda y: Y(y) - b.y
    for u0, y1, r in ((8.7, 503, 1.9), (25.2, 476, 2.3)):
        f = join(f, np.sqrt((u - u0) ** 2 + (az - 11.2) ** 2 + np.maximum(end(y1), 0) ** 2) - r, 0.4)
    f = cut(f, np.sqrt((u - 45.4) ** 2 + (np.maximum(11.4 - az, 0) * 1.5) ** 2 + np.maximum(end(457), 0) ** 2) - 3.8, 0.4)
    f = join(f, np.sqrt((u - 45.4 + 4.4) ** 2 + (az - 11.1) ** 2 + np.maximum(end(456), 0) ** 2) - 0.9, 0.4)
    # the bottom plate and its small dent
    f = cut(f, np.maximum(np.abs(b.y - floor - 2.2) - 0.25, 10.6 - az), 0.1)
    f = join(f, np.sqrt((b.x - X(833)) ** 2 + (b.y - Y(484)) ** 2 + (az - 11.0) ** 2) - 1.2, 0.3)
    f = np.maximum(f, b.y - Y(274))
    m["magazine"].append(skin(b, f, 60000))


# ---- the flip up sights, both standing ----
def foot(b, x0, x1, y0, cap):
    az, top = np.abs(b.z), Y(77)
    f = both(np.maximum(b.y - Y(y0), Y(86.6) - b.y), az - np.interp(b.y - top, [-6, -2.8, 0, 3, 9], [9.4, 13.0, 13.0, 10.4, 7.6]), 0.3)
    f = both(f, np.maximum(np.maximum(X(x0) - b.x, b.x - X(x1)), cap), 0.3)
    # it hugs the rail
    return cut(f, np.maximum(az - np.interp(b.y - top, [-6.4, -5.3, -2.7, 0.1], [8.2, 10.8, 10.8, 8.8]), b.y - top - 0.1), 0)


# a clamp screw with a six sided hole in its head
def clamp(m, x, y, z):
    for w in (1, -1):
        c = Block((X(x) - 5, Y(y) - 5, min(w * z, w * (z + 4))), (X(x) + 5, Y(y) + 5, max(w * z, w * (z + 4))), 0.25)
        q, a, h = dot(c, x, y), np.arctan2(c.y - Y(y), c.x - X(x)), c.z * w - z
        f = both(q - 3.5, np.maximum(h - 3.2, 0.3 - h), 0.4)
        f = cut(f, np.maximum(q * np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 1.5, 1.2 - h), 0.15)
        m["studs"].append(skin(c, f, 3000))


def rear(m):
    b = room(506, 558, 56, 90, -15, 15, 0.3)
    cap = (b.x - X(543)) * 0.62 + (b.y - Y(61)) * 0.78
    f = foot(b, 513, 553.4, 60.6, cap)
    f = cut(f, np.maximum(box(b, 500, 530, 50, 77, 0.5), 7.6 - np.abs(b.z)), 0.3)
    m["sights"].append(skin(b, f, 16000))
    clamp(m, 539.4, 79.4, 11.6)
    # the drum it turns on
    b = room(506, 534, 54, 86, -14, 14, 0.28)
    q, a, az = dot(b, 519.8, 70), np.arctan2(b.y - Y(70), b.x - X(519.8)), np.abs(b.z)
    f = both(q - 5.6 + 0.2 * (np.cos(a * 16) > 0.5), az - 12.4, 0.5)
    f = cut(f, np.maximum(np.abs(q - 2.6) - 0.3, 11.8 - az), 0.15)
    f = join(f, both(draw(b, [(509.4, 71), (514, 64), (514, 78)], [0.4, 1, 1]), np.abs(az - 9) - 2, 0.4), 0.3)
    m["knobs"].append(skin(b, f, 14000))
    # the standing leaf: a tall frame with the small ring in it
    b = room(510, 533, 0, 66, -13, 13, 0.28)
    az = np.abs(b.z)
    d = draw(b, [(513.6, 4), (518, 1.6), (525.6, 3), (529.6, 18), (530, 60), (514, 62)], [1, 1.4, 2, 6, 0.5, 0.5])
    f = both(d, az - np.interp(b.y, [Y(60), Y(30), Y(6), Y(1.6)], [8.6, 10.4, 9.4, 6.6]), 0.6)
    eye = np.hypot(b.y - Y(24), b.z)
    f = cut(f, np.maximum(eye - 6.4, b.x - X(524)), 0.4)
    f = cut(f, eye - 1.4 - 0.55 * np.maximum(np.abs(b.x - X(525)) - 0.8, 0), 0.2)
    f = cut(f, np.maximum(box(b, 512, 524, 40, 58, 0.6), az - 5.4), 0.4)
    # long lines down the edges, the pin and the notch above it
    f = cut(f, np.maximum(np.abs(b.x - X(523.4)) - 0.3, np.maximum(8.0 - az, Y(56) - b.y)), 0.1)
    for x in (516.8, 520.2):
        f = cut(f, np.maximum(np.abs(b.x - X(x)) - 0.28, np.maximum(8.0 - az, Y(22) - b.y)), 0.1)
    f = cut(f, np.maximum(dot(b, 523.4, 24.6) - 1.0, 7 - az), 0.1)
    m["sights"].append(skin(b, f, 26000))


def front(m):
    b = room(1376, 1436, 56, 90, -15, 15, 0.3)
    cap = np.where(b.x > X(1415), (b.x - X(1424)) * 0.75 + (b.y - Y(66)) * 0.66, -9)
    f = foot(b, 1381, 1431.6, 68.4, cap)
    f = join(f, both(draw(b, [(1405, 70), (1410, 59), (1421, 59), (1430, 70)], [1, 1, 1.4, 1]), np.abs(b.z) - 6.8, 0.4), 0.3)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(73.4)) - 0.25, 9 - np.abs(b.z)), X(1404) - b.x), 0.1)
    m["sights"].append(skin(b, f, 18000))
    clamp(m, 1398, 78, 11.6)
    for w in (1, -1):
        m["studs"].append(stud(X(1417), Y(65.4), w * 7.2, w, 1.9))
    # two tall ears around the post
    b = room(1400, 1428, 3, 66, -13, 13, 0.28)
    az = np.abs(b.z)
    d = draw(b, [(1404.6, 7), (1408, 5.4), (1419, 7), (1421.6, 11), (1421.6, 59), (1412, 59), (1409.6, 44), (1408.6, 31), (1404.6, 28)], [1, 1, 2, 2, 0.6, 2, 6, 2, 1.4])
    f = both(d, np.maximum(az - np.interp(b.y, [Y(59), Y(30), Y(5)], [7.0, 9.6, 8.6]), np.where(b.y > Y(42), np.interp(b.y, [Y(40), Y(20), Y(5)], [4.6, 6.8, 6.0]) - az, -9)), 0.5)
    for x in (1412.6, 1417):
        f = cut(f, np.maximum(np.abs(b.x - X(x)) - 0.35, np.interp(b.y, [Y(59), Y(30), Y(5)], [6.4, 9.0, 8.0]) - az), 0.1)
    for y in (27, 42):
        f = join(f, both(np.hypot(b.x - X(1421.6), b.y - Y(y)) - 1.0, np.abs(az - 7.6) - 1, 0.3), 0.2)
    m["sights"].append(skin(b, f, 24000))
    y = np.array([Y(46), Y(38), Y(37.8), Y(20), Y(19.8)])
    m["steel"].append(tube(np.array([(X(1415) + 0.001 * i, v, 0) for i, v in enumerate(y)]), np.array([2.4, 2.4, 1.0, 1.0, 0.01]), 20))


# ---- the round sling socket bolted into the first slot on the left ----
def socket(m):
    b = lroom(1005, 1084, 158, 194, -30, -19, 0.35)
    eye = ldot(b, 1043.4, 176.4)
    d = join(lpill(b, 1008, 1081, 165, 187.6), eye - 7.4, 3.0)
    f = both(d, np.maximum(-b.z - np.interp(eye, [6, 12], [28.0, 26.4]), b.z + 22.0), 0.7)
    f = cut(f, np.maximum(eye - 4.8, b.z + 23.4), 0.3)
    m["hard"].append(skin(b, f, 16000))
    m["bore"].append(disc(LX(1043.4), LY(176.4), -23.7, 4.9))
    for x in (1024, 1063):
        m["screws"].append(star(LX(x), LY(176.4), -26.8, -1, 3.8))


PARTS = {"scar16-body": body, "scar16-stock": stock, "scar16-muzzle": brake, "scar16-mag": magazine, "scar16-grip": grip,
         "scar16-sight-rear": rear, "scar16-sight-front": front, "scar16-sling-socket": socket}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
