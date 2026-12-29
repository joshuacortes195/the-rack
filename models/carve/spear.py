# the sig sauer mcx-spear with its 16 inch barrel: tall receivers, a long handguard full of slanted cuts, a folding stock,
# its own grip, a straight 20 round magazine and a three prong muzzle. use: python spear.py folder [names]
import sys
from collections import defaultdict
from types import SimpleNamespace

import numpy as np

import ar
from plain import glue, skin, tube, write
from solid import Block, both, cut, join, ramp, rod
from sr15 import disc, photo
from stock import screw

# the right side photo is 1.94 pixels a millimetre, going by the notches on the rail and the length of the slots
X, Y, mm, draw, room, box, pill, dot = photo(108, 426, 1.94)
# the left side photo, turned around so the muzzle points the same way. it's stretched taller than it should be
LX, LY, _, ldraw, lroom, lbox, lpill, ldot = photo(456, 572.5, 1.385, tall=1.663)

# half widths of the receivers from top to bottom, and of the handguard
SIDE = lambda y: np.interp(y, [Y(p) for p in (474, 462, 436, 393, 387, 357, 351, 340)], [15.6, 16.8, 19.2, 19.2, 14.8, 14.8, 11.2, 10.6])
TUBE = lambda y: np.interp(y, [Y(p) for p in (468, 445, 378, 373, 352, 340)], [8.6, 20.4, 20.4, 19.2, 11.6, 10.6])
DEEP = lambda y: np.interp(y, [Y(p) for p in (486, 474, 448, 378, 373, 352)], [10, 15.4, 20.4, 20.4, 19.2, 11.6])
SEAM = [(554, 392), (561, 418), (574, 441), (590, 455), (606, 461)]


# the toothed rail, lifted up to where this gun has it
def rail(b, x0, x1, solid):
    move = 293.5 - X(607)
    up = SimpleNamespace(x=b.x + move, y=b.y - (Y(331) - 30.7), z=b.z)
    return ar.rail(up, X(x0) + move, X(x1) + move, [(X(p) + move, X(q) + move) for p, q in solid])


# a slanted slot, from its bottom left corner. wide and lean are in photo pixels
lean = lambda b, x, y0, y1, wide, over, r=1.0: draw(b, [(x, y1), (x + over, y0), (x + over + wide, y0), (x + wide, y1)], r)


# ---- the receivers ----
def upper(m):
    b = room(550, 1273, 328, 464, -23, 23, 0.55)
    az = np.abs(b.z)
    half = SIDE(b.y)
    d = draw(b, [(553, 362), (600, 355), (600, 338), (1273, 338), (1273, 352), (1255, 373.4), (1004, 373.4), (1004, 424), (993, 426), (993, 461.4), (606, 460.4)] + SEAM[3::-1], [1, 1, 0.5, 0.5, 0.5, 1, 0.5, 1, 1, 1, 3, 6, 8, 8, 3])
    # past the front it slims down to a roof the handguard slides under
    roof = ramp(X(1003), X(1005), b.x)
    f = both(d, (az - (half * (1 - roof) + (TUBE(b.y) - 0.3) * roof)) * 0.86, 0.3)
    # the slab along the top of each side, its ends cut on a slant
    slab = draw(b, [(607, 386), (612, 378), (633, 357.6), (999, 357.6), (999, 362), (972, 388), (607, 388)], [2, 3, 1, 1, 1, 1, 1])
    f = join(f, both(slab, np.maximum(az - 16.6, 8 - az), 0.3), 0.2)
    # it steps in and turns round where the barrel goes in
    nose = np.maximum(X(962) - b.x, b.y - Y(389))
    f = cut(f, np.maximum(nose, 17.6 - np.hypot(b.y * 0.8, b.z)) + 9 * (roof > 0), 0.5)
    f = join(f, both(box(b, 958, 993, 425, 440, 0.8), az - 18.6, 0.6), 0.4)
    f = join(f, rail(b, 560, 1271, ((540, 600), (1262, 1290))), 0.3)
    # room for the charging handle under the back of the rail
    f = cut(f, np.maximum(b.x - X(600), np.maximum(Y(362) - b.y, b.y - Y(340.6))), 0.3)
    # hollow under the roof, with a row of short slots
    f = cut(f, np.maximum(np.maximum(X(1005) - b.x, b.y - Y(350)), az - TUBE(b.y) + 3.0), 0.3)
    for i in range(6):
        f = cut(f, np.maximum(lean(b, 1057 + 33.6 * i, 353, 366, 23, 3, 2.4), 6 - az), 0.3)
    # the plate under the door with a round cornered tab on it, right side only
    f = cut(f, np.maximum(box(b, 780, 992, 441, 462, 0.4), np.maximum(17.2 - b.z, -b.z)), 0.3)
    f = join(f, both(draw(b, [(854, 459), (854, 452), (859, 446), (876, 446), (881, 452), (881, 459)], [1, 2, 3, 3, 2, 1]), np.maximum(b.z - 18.8, 8 - b.z), 0.4), 0.2)
    # the frame around the case deflector
    f = join(f, both(draw(b, [(743, 381), (773, 381), (784, 390), (784, 414), (782, 429), (743, 429)], [2, 3, 3, 1, 1, 1]), np.maximum(b.z - 20.8, 8 - b.z), 0.5), 0.5)
    # the opening the door closes
    f = cut(f, np.maximum(box(b, 781.6, 957, 392.6, 441.4, 2.0), 18.0 - b.z), 0.2)
    # a raised foot over the seam
    f = join(f, both(draw(b, [(716, 461), (729, 448), (764, 448), (774, 456), (774, 461)], [0.5, 1, 1, 1, 0.5]), np.maximum(b.z - 19.6, 8 - b.z), 0.4), 0.2)
    left(b, f, m)


# what only the left side has: a long channel with a second handle in it and a slot with a dust cover
def left(b, f, m):
    channel = np.maximum(lbox(b, 798, 1092, 552, 575, 0.8), b.z + 17.6)
    f = cut(f, channel, 0.3)
    f = join(f, both(lpill(b, 954, 1064, 525, 550), np.maximum(-b.z - 20.6, 10 + b.z), 0.4) + 9 * (b.z > 0), 0.4)
    f = cut(f, np.maximum(lpill(b, 959, 1060, 529.6, 546), b.z + 19.2), 0.2)
    m["riser"].append(skin(b, f, 105000))
    # the dark cover with a screw at each end
    c = lroom(956, 1063, 527, 549, -21, -17, 0.35)
    g = both(lpill(c, 960, 1059, 530.4, 545.2), np.maximum(-c.z - 20.2, c.z + 18), 0.3)
    g = join(g, both(lbox(c, 975, 1044, 534.4, 541, 0.5), np.maximum(-c.z - 20.8, c.z + 18), 0.3), 0.2)
    m["action"].append(skin(c, g, 9000))
    for p in (967, 1052):
        m["studs"].append(screw((LX(p), LY(538), -20.4), 2.6, -1, 0.8, 0.7))
    # the bar inside the channel and the folding handle on the end of it
    c = lroom(960, 1092, 534, 580, -34, -15, 0.45)
    g = both(lpill(c, 962, 1050, 556.4, 567.6), np.abs(c.z + 18) - 1.6, 0.4)
    g = join(g, both(lbox(c, 1036, 1080, 553, 574, 0.8), np.maximum(-c.z - 24.4, c.z + 16.4), 0.5), 0.3)
    g = join(g, both(ldraw(c, [(1066, 556), (1067, 543), (1071, 538.6), (1081, 538.6), (1086, 545), (1086, 556)], [1, 3, 2, 2, 3, 1]), np.abs(c.z + 22) - 2.6, 0.5), 0.6)
    g = cut(g, np.maximum(lbox(c, 1078, 1086, 556.6, 569, 0.8), c.z + 20.4), 0.3)
    g = cut(g, np.maximum(ldot(c, 1072, 561) - 2.0, c.z + 23.2), 0.2)
    m["knobs"].append(skin(c, g, 16000))


# the dark door and the deflector pad on the right
def door(m):
    b = room(780, 960, 390, 444, 16, 21, 0.3)
    f = both(box(b, 783, 955.6, 394, 429, 3.0), np.abs(b.z - 18) - 1.0, 0.3)
    for x0, x1 in ((787, 853), (884, 952)):
        p = both(np.abs(b.x - (X(x0) + X(x1)) / 2) - (x1 - x0) * mm / 2, np.maximum(b.y - Y(397.6), Y(431) - b.y), 3.0)
        f = join(f, np.maximum(np.maximum(np.abs(p) - 0.55, Y(428) - b.y), np.abs(b.z - 18.6) - 1.0), 0.3)
    f = join(f, both(box(b, 857.6, 880, 397, 419, 0.6), np.abs(b.z - 19) - 1.3, 0.4), 0.2)
    f = join(f, both(np.hypot(b.y - Y(435), b.z - 18.0) - 2.3, np.abs(b.x - X(869.4)) - 44.6, 0.3), 0.3)
    f = cut(f, np.maximum(np.min([np.abs(b.x - X(p)) for p in (850, 887)], axis=0) - 0.3, Y(430) - b.y), 0.1)
    m["action"].append(skin(b, f, 26000))
    b = room(744, 786, 380, 420, 14, 26, 0.35)
    d = draw(b, [(749, 385), (762, 385), (784, 396), (784, 416), (762, 411), (749, 415)], [1, 2, 1, 1, 2, 1])
    m["poly"].append(skin(b, both(d, b.z - np.interp(b.x, [X(749), X(756), X(784)], [22.4, 24.6, 21.8]), 0.6), 8000))


# the handle you pull back, sticking out on both sides
def charging(m):
    b = room(530, 603, 337, 366, -31, 31, 0.4)
    az = np.abs(b.z)
    f = both(box(b, 556, 600, 341, 360, 0.8), az - 11, 0.5)
    f = join(f, both(draw(b, [(552, 340), (566, 340), (570, 346), (600, 349), (600, 362.6), (552, 362.6)], [2, 2, 2, 1, 0.5, 0.5]), az - 17.4, 0.6), 0.4)
    m["riser"].append(skin(b, f, 14000))
    b = room(530, 562, 338, 362, -31, 31, 0.35)
    az = np.abs(b.z)
    f = both(box(b, 533.6, 557, 344, 358.6, 0.6), az - 27, 1.0)
    f = f + 0.5 * (np.abs((b.z / 2.4) % 1 - 0.5) < 0.22) * (b.x < X(536)) * (az > 10)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(351)) - 1.6, X(538) - b.x), 14 - az), 0.3)
    m["knobs"].append(skin(b, f, 14000))


HOLE = [(712, 526.6), (784, 526.6), (796, 537), (797, 560), (791, 576), (762, 581.6), (744, 585), (727, 581), (707, 575), (701, 560), (701, 538)], [6, 6, 6, 8, 5, 10, 10, 10, 6, 8, 5]


def lower(m):
    b = room(486, 1000, 360, 594, -23, 23, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(497, 367), (512, 364.4), (533, 361.6), (551.6, 361.6)] + SEAM + [(715, 460.6), (776, 460.6), (962, 460.6), (984, 465), (992, 474), (986, 482), (969, 486), (962, 496), (962, 543), (966.4, 551), (964.6, 556), (798, 583), (745, 592), (686.6, 586.6), (686.6, 526.6), (631.6, 525.4), (624, 505), (610, 489), (596, 484), (577, 485), (573, 494.4), (548, 494.4), (530, 487), (506, 460.6), (497, 455), (488, 446), (489, 437), (497, 432)],
             [1, 3, 4, 1, 3, 8, 8, 6, 3, 1, 1, 1, 4, 3, 3, 4, 3, 1, 2, 1, 1, 4, 0.5, 1, 1, 8, 6, 3, 2, 2, 8, 8, 3, 2, 2, 2, 1])
    # wide at the magazine, slim around the trigger. everything above the step line stays as wide as the upper
    half = 13.0 + 3.6 * ramp(X(770), X(772), b.x)
    half = half - 5.4 * ramp(Y(526), Y(531), b.y) * ramp(X(797), X(793), b.x) * ramp(X(699), X(705), b.x)
    f = both(d, az - half, 0.4)
    step = draw(b, [(480, 355), (552, 355), (560, 418), (574, 440), (600, 458), (776, 458), (776, 473), (722, 473), (718, 472), (622, 471), (592, 470), (565, 455), (542, 441), (505, 439.6), (480, 439.6)], [1, 1, 8, 8, 8, 1, 1, 1, 1, 12, 14, 14, 12, 3, 1])
    slim = SIDE(b.y) + (15.0 - SIDE(b.y)) * ramp(X(520), X(496), b.x)
    f = join(f, both(both(d, step, 0.3), (az - slim) * 0.9, 0.4), 0.5)
    # the foot that wraps up over the step
    f = join(f, both(box(b, 716, 774, 460.6, 472.6, 0.6), np.maximum(b.z - 19.6, 8 - b.z), 0.4), 0.2)
    f = cut(f, draw(b, *HOLE), 0.5)
    # the open triangle at the back
    f = cut(f, draw(b, [(511, 374), (533, 367), (546, 367), (551, 373), (551, 387.4), (512, 387.4), (505, 381)], [3, 3, 3, 3, 2, 4, 4]), 0.5)
    # a round socket for a sling, on a raised pad
    f = join(f, both(draw(b, [(531, 440), (552, 443), (566, 457), (566, 474), (556, 488), (540, 484), (531, 474)], [1, 5, 4, 4, 5, 4, 2]), az - 15.2, 0.6), 0.6)
    f = cut(f, np.maximum(dot(b, 545.6, 466) - 7.0, 6 - az), 0.2)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - X(885)) - 38.6, b.y - Y(500)), az - 11.8), 0.5)
    # the flat panel on the magazine well, sunk in behind a stepped edge, and the lip under it
    panel = draw(b, [(820, 473), (893, 473), (901, 481), (957.6, 481), (957.6, 541), (806, 566), (806, 548), (820, 532)], [2, 3, 3, 1, 1, 1, 3, 4])
    f = cut(f, np.maximum(panel, 15.8 - b.z), 0.3)
    f = cut(f, np.maximum(np.abs(b.y - Y(530)) - 0.25, np.maximum(np.abs(b.x - X(892)) - 32, 15.4 - b.z)), 0.1)
    f = join(f, both(np.maximum(d, b.y - Y(566) - (b.x - X(806)) * 0.163), az - 17.6, 1.4) + 9 * (b.x < X(799)), 1.0)
    # the fence around the magazine button, on the right
    fence = draw(b, [(771, 484), (801, 484), (807, 490), (807, 516), (797, 529), (771, 525)], [1, 3, 3, 4, 2, 1])
    f = cut(f, np.maximum(fence, 15.2 - b.z), 0.3)
    f = cut(f, np.maximum(draw(b, [(783, 494), (801, 491), (805, 498), (805, 519), (798, 529), (783, 526)], [2, 2, 2, 2, 2, 2]), 12.4 - b.z), 0.2)
    # two small holes and one on the magazine well
    for x, y, r in ((725, 507, 1.9), (766, 491.6, 1.9), (919, 475, 0.9)):
        f = cut(f, np.maximum(dot(b, x, y) - r, 11.8 + 4 * (x > 800) - az), 0.2)
    # raised rings around the two big pins
    for x, y, r in ((628, 471, 7.0), (973, 473, 6.4)):
        f = join(f, both(dot(b, x, y) - r, az - 17.4, 0.5), 0.4)
        f = cut(f, np.maximum(dot(b, x, y) - r + 1.5, 14.6 - az), 0.2)
    m["riser"].append(skin(b, f, 100000))
    # trigger
    b = room(720, 750, 514, 576, -7, 7, 0.35)
    d = draw(b, [(734, 514), (733, 526), (727, 540), (726, 552), (729, 562), (734, 571), (737, 568.6), (732.6, 556), (732.4, 542), (738, 531), (745, 526), (745, 514)], [1, 5, 8, 8, 10, 0.6, 0.6, 10, 8, 5, 1, 1])
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 3.6, 0.9), 7000))


# the dark levers, buttons, pins and sockets
def controls(m):
    for x, y, r in ((628, 471, 5.2), (973, 473, 4.7)):
        b = Block((X(x) - 7, Y(y) - 7, 11), (X(x) + 7, Y(y) + 7, 21), 0.3)
        q = dot(b, x, y)
        m["knobs"].append(ar.pair(skin(b, both(q - r, b.z - 19.0 + 0.05 * q ** 2, 0.4), 3500)))
    # the steel ring in the sling socket and the dark behind it
    b = room(530, 562, 450, 482, 9, 18, 0.3)
    q = dot(b, 545.6, 466)
    m["steel"].append(ar.pair(skin(b, both(both(q - 7.4, 4.9 - q, 0.3), np.maximum(b.z - 16.4, 10 - b.z), 0.6), 7000)))
    m["bore"] += [disc(X(545.6), Y(466), w * 10.4, 5.0) for w in (1, -1)]
    # safety lever on both sides
    b = room(634, 688, 480, 512, 10, 21, 0.3)
    f = both(dot(b, 667, 496) - 6.0, np.abs(b.z - 14) - 2.4, 0.5)
    f = join(f, both(draw(b, [(638, 497), (641, 490), (650, 489), (658, 486), (672, 484), (683, 493), (681, 500), (670, 508), (660, 506), (650, 502), (641, 502)], [2, 2, 3, 6, 4, 2, 2, 3, 5, 5, 2]), np.abs(b.z - 16.4) - 1.9, 0.8), 0.4)
    m["knobs"].append(ar.pair(skin(b, f, 7000)))
    # the tall magazine button on the right
    b = room(780, 808, 488, 532, 10, 20, 0.3)
    f = both(draw(b, [(785, 495.6), (800, 493), (803, 499), (803, 518), (797, 526.6), (785, 524)], [2, 2, 2, 2, 2, 2]), b.z - 16.6 + 0.006 * (b.y - Y(510)) ** 2, 0.7)
    m["knobs"].append(skin(b, f, 5000))
    # a thin curved lever on the right that lets the bolt go
    b = room(742, 782, 462, 484, 10, 23, 0.3)
    f = both(draw(b, [(746, 473), (757, 472), (766, 466), (778, 464), (779, 470), (770, 473), (759, 480), (746, 480)], [1.5, 4, 4, 1, 1, 4, 4, 1.5]), np.abs(b.z - 17.6) - 3.6, 0.6)
    m["knobs"].append(skin(b, f, 5000))
    # the long bolt paddle on the left
    b = lroom(932, 978, 574, 630, -25, -12, 0.35)
    f = both(lpill(b, 937, 956, 578, 602), np.abs(b.z + 21.4) - 1.8, 0.7)
    f = f + 0.35 * (np.abs((b.y / 2.0) % 1 - 0.5) < 0.24) * (b.z < -22.4)
    f = join(f, both(lbox(b, 941, 952, 590, 618, 0.8), np.abs(b.z + 19.2) - 1.7, 0.5), 0.6)
    f = join(f, both(lbox(b, 944, 973, 612, 625, 0.8), np.maximum(-b.z - 20.0, b.z + 13), 0.5), 0.4)
    m["knobs"].append(skin(b, f, 9000))
    # the second magazine button and the catch it works
    b = lroom(930, 996, 626, 660, -23, -11, 0.35)
    f = both(ldraw(b, [(934, 633), (955, 631), (962, 637), (962, 650), (945, 656), (934, 653)], [2, 2, 2, 3, 3, 2]), np.abs(b.z + 18) - 3.0, 0.7)
    f = join(f, both(lbox(b, 955, 991, 631, 641, 0.8), np.abs(b.z + 17.4) - 1.6, 0.5), 0.5)
    m["knobs"].append(skin(b, f, 8000))
    # the big cross screw that holds the handguard
    for w in (1, -1):
        m["studs"].append(screw((X(1010), Y(380), w * 20.6), 4.0, w, 0.7, 1.3))


# the barrel, the rod above it and the block near the front that joins them
def barrel(m):
    xs = [(X(985), 14), (X(1040), 14), (X(1042), 11), (X(1300), 10.4), (X(1420), 9.6), (X(1734), 9.3)]
    m["barrel"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 64))
    y0 = Y(374)
    xs = [(1003, 7), (1100, 7), (1101, 5.0), (1341, 5.0), (1342, 5.8), (1366, 5.8), (1367, 4.6), (1369, 4.6), (1370, 5.8), (1396, 5.8), (1397, 4.6), (1470, 4.6), (1471, 7.2), (1600, 7.2), (1601, 5.6), (1634, 5.6), (1634.4, 0.01)]
    m["barrel"].append(tube(np.array([(X(x), y0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 40))
    b = room(1500, 1616, 362, 450, -14, 14, 0.5)
    f = both(np.minimum(np.hypot(b.y, b.z) - 12.6, both(np.abs(b.z) - 8.0, np.maximum(b.y - y0, -b.y), 0.6)), np.abs(b.x - X(1558)) - 26, 0.6)
    f = join(f, both(np.hypot(b.y - y0, b.z) - 8.6, np.abs(b.x - X(1558)) - 26, 0.5), 1)
    m["barrel"].append(skin(b, f, 14000))
    # the knob you turn on the front of it, with deep notches
    b = room(1626, 1656, 352, 396, -13, 13, 0.3)
    r, a = np.hypot(b.y - y0, b.z), np.arctan2(b.y - y0, b.z)
    f = both(r - 9.2, np.maximum(X(1630) - b.x, b.x - X(1652)), 0.6)
    f = cut(f, np.maximum(np.maximum(np.abs((a / np.pi * 2 + 0.5) % 1 - 0.5) * r * np.pi / 2 - 2.4, 5.0 - r), X(1643) - b.x), 0.4)
    f = cut(f, np.hypot(b.x - X(1640), b.y - y0) - 2.9, 0.3)
    m["knobs"].append(skin(b, f, 12000))
    # a round spot at the end so it isn't open without a muzzle on it
    m["bore"].append(tube(np.array([(X(1733), 0, 0), (X(1734.6), 0, 0), (X(1734.8), 0, 0)]), np.array([5.0, 5.0, 0.01]), 24))
    m["barrel"].append(tube(np.array([(X(1733.8), 0, 0), (X(1734), 0, 0)]), np.array([9.3, 5.0]), 64))


def body(m):
    upper(m)
    door(m)
    charging(m)
    lower(m)
    controls(m)
    barrel(m)


# ---- the handguard ----
def guard(m):
    b = room(1000, 1658, 328, 488, -22, 22, 0.55)
    az = np.abs(b.z)
    d = draw(b, [(1004, 374.4), (1256, 374.4), (1272, 353), (1272, 336), (1628, 336), (1630, 352), (1634, 395), (1655, 411), (1652, 446), (1646, 468), (1122, 468), (1108, 472), (1086, 486), (1010, 486), (1004, 480), (1004, 452), (1011, 442), (1010, 434), (1004, 428)],
             [1, 1, 0.5, 0.5, 0.5, 1, 1, 2, 2, 1, 5, 5, 2, 2, 2, 2, 2, 2, 2])
    # the back end hangs lower than the rest
    k = ramp(X(1124), X(1104), b.x - 0.5 * (b.y - Y(460)))
    half = TUBE(b.y) * (1 - k) + DEEP(b.y) * k
    f = both(d, (az - half) * 0.8, 0.25)
    f = join(f, rail(b, 1271, 1628, ((1255, 1278), (1618, 1640))), 0.3)
    # hollow inside
    inner = np.maximum((az - half + 2.9) * 0.8, np.maximum(b.y - Y(349), Y(464.6) - (Y(464.6) - Y(482)) * k - b.y))
    f = cut(f, inner, 0.4)
    holes = []
    # top row: slanted cuts near the front, with two small ones over a window in between
    holes += [draw(b, [(1257, 375), (1271, 357), (1297, 357), (1301, 362), (1295, 372), (1290, 375)], [1, 2, 2, 2, 2, 1]), lean(b, 1306, 352, 380, 24, 16)]
    holes += [lean(b, 1347 + 33.4 * i, 353, 363, 22, 5, 1.6) for i in range(2)] + [lean(b, 1339, 368, 380.6, 54, 5, 1.6)]
    holes += [lean(b, 1406 + 33.9 * i, 353, 380, 24, 17) for i in range(6)]
    # second row: big slanted ones, then straight slots
    holes += [lean(b, 1026 + 34 * i, 381, 412, 20.4, 15.4) for i in range(8)]
    holes += [box(b, 1308 + 79.4 * i, 1371 + 79.4 * i, 390.6, 403.6, 1.6) for i in range(4)]
    # third row: straight slots the whole way
    holes += [box(b, 1033 + 79 * i, 1096 + 79 * i, 420.4, 434, 2.4) for i in range(8)]
    # bottom row: long slanted ones at the back, then ones that lean the other way, then slots
    holes += [lean(b, 1015 + 27.4 * i, 443, 476, 15, 18, 1.6) for i in range(3)]
    holes += [lean(b, 1140 + 34 * i, 445.6, 463, 19, -12) for i in range(5)]
    holes += [box(b, 1308 + 78.4 * i, 1371 + 78.4 * i, 450.6, 457.8, 1.2) for i in range(4)] + [box(b, 1617, 1628, 451, 457, 1.2), draw(b, [(1634, 459), (1637, 450), (1645, 450), (1643, 459)], 1)]
    f = cut(f, np.maximum(np.min(holes, axis=0), 7 - az), 0.35)
    # slots along the flat bottom
    for i in range(6):
        x0 = 1150 + 79 * i
        f = cut(f, np.maximum(np.hypot(np.maximum(np.abs(b.x - X(x0 + 31)) - 12.8, 0), np.maximum(az - 0.9, 0)) - 2.6, b.y - Y(455)), 0.3)
    m["riser"].append(skin(b, f, 175000))


# ---- the muzzle: a nut, two collars and three prongs that spread open ----
def muzzle(m):
    b = Block((X(1729), -14, -14), (X(1842), 14, 14), 0.3)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    edge = np.interp(b.x, [X(p) for p in (1730, 1731, 1735, 1736, 1744, 1745, 1746, 1752, 1753, 1756, 1757, 1784, 1787, 1802, 1830, 1839)],
                    [9.6, 10.8, 10.8, 9.8, 9.8, 12.4, 12.9, 12.9, 11.4, 11.4, 11.8, 11.8, 11.2, 9.4, 9.2, 8.6])
    f = both(r - edge, np.maximum(X(1730.4) - b.x, b.x - X(1839)), 0.4)
    # flats for a wrench on the nut, and thin lines around the body
    flats = np.max([b.y * np.cos(k) + b.z * np.sin(k) for k in np.arange(6) * np.pi / 3 + 0.3], axis=0) - 11.7
    f = both(f, np.where(np.abs(b.x - X(1748.6)) < 2.0, flats, -9), 0.3)
    f = cut(f, np.maximum(np.min([np.abs(b.x - X(p)) for p in (1764, 1779)], axis=0) - 0.3, 11.4 - r), 0.1)
    # three open slots that get wider toward the front
    for k in (0.48, np.pi - 0.48, -np.pi / 2):
        u, n = -np.sin(k) * b.z + np.cos(k) * b.y, np.cos(k) * b.z + np.sin(k) * b.y
        wide = 2.3 + 0.075 * np.maximum(b.x - X(1802), 0)
        f = cut(f, np.maximum(np.hypot(np.maximum(X(1799) + 2.3 - b.x, 0), u) - wide, -n), 0.3)
    f = cut(f, np.maximum(r - 5.4, X(1790) - b.x), 0.4)
    m["barrel"].append(skin(b, f, 42000))
    m["bore"].append(tube(np.array([(X(1791), 0, 0), (X(1791) + 0.2, 0, 0)]), np.array([5.5, 0.01]), 24))


# ---- the folding stock ----
WIDE = lambda y: np.interp(y, [Y(p) for p in (570, 510, 450, 400, 385, 372, 365, 360, 357)], [11, 14, 17.6, 19.4, 18.4, 14.6, 10.6, 5.4, 2])


def stock(m):
    # the hinge it folds on: a dark steel block with a long pin standing on the left side
    b = room(442, 500, 360, 468, -25, 18, 0.4)
    d = draw(b, [(452, 372), (460, 376), (477, 374), (486, 367.4), (496.4, 367.4), (496.4, 431), (488, 436), (493, 458), (464, 458), (460, 442), (455, 435), (452, 420)], [2, 2, 2, 2, 1, 2, 2, 1, 1, 2, 2, 2])
    f = both(d, np.maximum(b.z - 15.4, -b.z - 15.4), 0.6)
    f = cut(f, np.maximum(box(b, 452, 464, 376, 420, 0.4), 13.6 - np.abs(b.z)), 0.3)
    f = join(f, both(dot(b, 473, 397) - 4.6, np.maximum(b.z - 16.2, 8 - b.z), 0.4), 0.2)
    f = cut(f, np.maximum(dot(b, 473, 397) - 2.4, 14.6 - b.z), 0.2)
    f = cut(f, np.maximum(pill(b, 466, 482, 375.6, 381), 14.6 - b.z), 0.2)
    f = cut(f, np.maximum(box(b, 477, 482, 417, 430, 0.5), 14.2 - b.z), 0.2)
    f = join(f, both(box(b, 470, 481, 444, 455, 0.5), np.maximum(b.z - 16.4, 8 - b.z), 0.3), 0.2)
    f = cut(f, np.maximum(np.abs(b.y - Y(441)) - 0.4, 14.6 - np.abs(b.z)), 0.1)
    pin = np.hypot(b.x - LX(709), b.z + 16.4)
    tall = np.interp(b.y, [LY(602), LY(586), LY(585), LY(546), LY(545), LY(534), LY(533), LY(521)], [6.0, 6.0, 5.2, 5.2, 6.6, 6.6, 5.6, 5.6])
    f = join(f, both(pin - tall, np.maximum(b.y - LY(521), LY(602) - b.y), 0.5), 0.5)
    m["hard"].append(skin(b, f, 28000))
    # the short tube between the hinge and the stock, with a window sunk in each side and a keel under it
    b = room(386, 454, 363, 444, -17, 17, 0.4)
    az = np.abs(b.z)
    boxy = both(np.hypot(b.y - Y(393.6), b.z) - 15.0, np.abs(b.y - Y(393.6)) - 14.2, 0.6)
    f = both(boxy, np.maximum(X(388) - b.x, b.x - X(452.6)), 0.5)
    f = cut(f, np.maximum(draw(b, [(423, 386), (428, 379), (440, 379), (444, 386), (444, 405), (439, 412), (429, 409), (423, 402)], [2, 2, 2, 2, 2, 2, 3, 2]), 11 - az), 0.3)
    f = join(f, both(draw(b, [(388, 416), (419, 416), (417, 423), (405, 440), (388, 440)], [1, 1, 1, 1, 1]), az - 6, 0.5), 0.4)
    m["coated"].append(skin(b, f, 20000))
    # the part around the tube: round on top, flat sides that turn in along a sharp crease
    b = room(126, 397, 357, 432, -22, 22, 0.45)
    az = np.abs(b.z)
    crease = Y(np.interp(b.x, [X(345), X(391)], [412, 400]))
    d = draw(b, [(128, 360.4), (386, 361), (392, 364), (394, 370), (394, 432), (128, 432)], [1, 1, 2, 2, 1, 1])
    f = both(both(d, (az - WIDE(b.y) - 0.5 * np.minimum(b.y - crease, 0)) * 0.9, 0.5), Y(428) - b.y, 0.5)
    m["coated"].append(skin(b, f, 50000))
    # the panel under it with a stiff lip along its edge
    b = room(126, 408, 416, 573, -18, 18, 0.45)
    az = np.abs(b.z)
    d = draw(b, [(134, 420), (394, 420), (394, 441), (402, 441), (384, 475), (374, 480.6), (222, 502), (212, 508), (181, 562), (173, 569.4), (152, 569.4)], [1, 1, 1, 1, 5, 5, 10, 6, 4, 3, 1])
    f = both(d, az - 6.6, 0.4)
    f = join(f, both(np.maximum(np.maximum(d, -3.6 - d), b.y - Y(438)), az - 9.6, 0.5), 0.3)
    f = join(f, both(np.maximum(box(b, 320, 349, 428, 484, 0.5), d), az - 9.6, 0.6), 0.5)
    f = cut(f, np.maximum(pill(b, 326, 336.6, 436, 464), 7.4 - az), 0.4)
    f = join(f, both(dot(b, 331, 481) - 3.6, az - 10.4, 0.5), 0.5)
    f = cut(f, dot(b, 331, 481) - 1.4, 0.2)
    f = join(f, both(np.maximum(box(b, 146, 392, 437, 441.4, 0.4), d), az - 9.6, 0.5), 0.4)
    slot = draw(b, [(161, 459), (172.6, 459), (177.6, 523.6), (165, 523.6)], 1.8)
    f = cut(f, slot, 0.5)
    m["coated"].append(skin(b, f, 48000))
    # the tall frame the pad sits on
    b = room(120, 172, 356, 573, -21, 21, 0.45)
    d = draw(b, [(130, 358.6), (140, 359.6), (139, 420), (147, 520), (163, 569.4), (152, 569.4), (135, 520), (127, 420), (126.6, 372)], [0.5, 1, 20, 20, 1, 0.5, 20, 20, 10])
    m["coated"].append(skin(b, both(d, (np.abs(b.z) - WIDE(b.y) + 0.4) * 0.95, 0.6), 16000))
    # the long lever, a squared head with a ribbed tail
    b = room(194, 342, 420, 474, -20, 20, 0.4)
    d = draw(b, [(300, 425), (327, 425), (333, 434), (336, 446), (312, 451), (308, 460), (302, 468), (292, 468), (250, 463), (205, 469.4), (199, 461), (242, 456), (291, 434), (300, 432)], [1, 2, 3, 1.5, 2, 3, 2, 4, 6, 1, 1, 2, 2, 1])
    az = np.abs(b.z)
    f = both(d, az - np.interp(b.x, [X(248), X(252), X(298), X(302)], [10.6, 12.6, 12.6, 17.4]), 0.8)
    f = f + 0.4 * (np.abs((b.x / 2.3) % 1 - 0.5) < 0.24) * (d > -1.0) * (b.x < X(246)) * (b.y > Y(462))
    m["coated"].append(skin(b, f, 14000))
    # the rubber pad with a tooth every few millimetres
    b = room(104, 162, 355, 574, -21, 21, 0.42)
    d = draw(b, [(112, 374), (118, 362), (131, 358.6), (127, 372), (127.4, 420), (135.4, 520), (152.4, 569.8), (160, 570), (142, 569), (125, 541), (117, 480), (110, 410)], [5, 4, 0.5, 10, 20, 20, 0.5, 0.5, 4, 8, 20, 20])
    tooth = 1.1 * ramp(0.34, 0.1, np.abs(((b.y - Y(372)) / 5.3) % 1 - 0.5)) * (b.y < Y(376)) * (b.y > Y(540))
    along = b.x - X(np.interp(b.y, [Y(541), Y(480), Y(410)], [131, 123, 116]))
    m["rubber"].append(skin(b, both(d + tooth * (along < 0), np.abs(b.z) - WIDE(b.y), 1.0), 28000))


# ---- the grip: smooth up top, sandy sides and ribs down the front and back ----
def grip(m):
    b = room(544, 691, 480, 726, -18, 18, 0.4)
    d = draw(b, [(576, 484.2), (597, 483.6), (611, 488.4), (624.6, 505), (632, 525), (687, 526.2), (687, 586), (675, 587), (664, 600), (656, 640), (645, 699), (651.4, 711), (643, 722), (631, 720), (560, 700), (549, 692), (550, 683), (554, 682), (560, 645), (576, 595), (600, 558), (604, 545), (600, 526), (590, 513), (577, 504)],
             [2, 3, 6, 8, 3, 0.8, 1, 5, 8, 30, 3, 2, 2, 3, 10, 2, 1, 1, 20, 30, 10, 8, 10, 8, 3])
    half = np.interp(b.y, [Y(715), Y(690), Y(640), Y(585), Y(550), Y(520), Y(486)], [15.6, 15.0, 14.4, 13.8, 12.8, 12.6, 12.4])
    # the edges round off, but not where it sits against the receiver
    k = ramp(Y(590), Y(550), b.y)
    back = X(np.interp(b.y, [Y(590), Y(558), Y(545), Y(526), Y(504)], [578, 600, 604, 600, 577])) - b.x
    e = d * (1 - k) + np.maximum(back, -30) * k
    t = np.clip(-e / 10.0, 0, 1)
    f = both(d, (np.abs(b.z) - half + half * 0.46 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 0.5)
    # the lower part steps in under the smooth top
    p = draw(b, [(598, 575), (615, 580), (650, 588), (668, 586), (690, 600), (690, 640), (660, 698), (634, 704), (556, 684), (540, 680), (560, 600)], [6, 10, 10, 4, 1, 1, 4, 3, 3, 1, 10])
    f = f + 0.5 * ramp(0.3, -0.3, p)
    noise = np.sin(b.x * 3.3 + 1.7 * np.sin(b.y * 2.5)) * np.sin(b.y * 3.1 + 1.3 * np.sin(b.x * 2.9))
    front = np.interp(b.y, [Y(700), Y(640), Y(600)], [X(645), X(656), X(664)]) - b.x
    f = f - 0.32 * np.clip(noise + 0.1, 0, 0.7) * ramp(-0.8, -1.4, p) * ramp(6.2, 6.8, front) * (np.abs(b.z) > 5)
    f = f + 0.55 * (np.abs(((b.y - 0.2 * b.x) / 2.2) % 1 - 0.5) < 0.24) * ramp(5.6, 5.2, front) * ramp(-0.8, -1.4, p)
    m["grip"].append(skin(b, f, 68000))


# ---- the straight sided magazine ----
def magazine(m):
    b = room(804, 966, 500, 733, -14, 14, 0.45)
    az = np.abs(b.z)
    d = draw(b, [(809, 502), (956.6, 502), (957.4, 600), (960.6, 709.4), (926, 714), (925, 716), (893, 719), (892, 721.4), (860, 726), (828, 728.8), (813.6, 728.4)], [1, 1, 20, 1, 0.6, 0.6, 0.6, 0.6, 1, 1, 1.5])
    f = both(d, az - 11.0, 1.4)
    # a pressed in panel, a tall rib behind it and a groove with a ridge in front of it
    f = f + 0.8 * ramp(0.3, -0.5, draw(b, [(833, 490), (883, 490), (885.6, 704), (880, 709), (840, 711.6), (836, 707)], [1, 1, 3, 3, 3, 3])) * (az > 7)
    lean_x = b.x - 0.017 * (Y(590) - b.y)
    f = join(f, both(both(np.abs(lean_x - X(825)) - 1.9, np.maximum(Y(724) - b.y, b.y - Y(503)), 0.6), az - 11.5, 0.5), 0.8)
    f = f + 0.9 * ramp(1.9, 0.9, np.abs(lean_x - X(892.6))) * (az > 7)
    f = join(f, both(both(np.abs(lean_x - X(899.6)) - 1.5, np.maximum(Y(716) - b.y, b.y - Y(503)), 0.6), az - 11.6, 0.5), 0.8)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - Y(717) - 0.13 * (b.x - X(840))) - 0.3, 10.7 - az), b.x - X(884)), 0.1)
    for y in (600, 654):
        f = cut(f, np.maximum(dot(b, 863.6, y) - 1.7, 6 - az), 0.2)
    m["magazine"].append(skin(b, f, 46000))
    m["bore"] += [disc(X(863.6), Y(y), w * 8.6, 1.9) for y in (600, 654) for w in (1, -1)]


PARTS = {"spear-body": body, "spear-guard": guard, "spear-muzzle": muzzle, "spear-stock": stock, "spear-grip": grip, "spear-mag": magazine}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
