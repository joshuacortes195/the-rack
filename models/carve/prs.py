# a prs build in 6.5 creedmoor: bergara premier no. 7 barreled action, mdt acc premier gen2 chassis, apa fat bastard brake, 20 moa rail.
# x runs from the butt to the muzzle, y up from the middle of the barrel, z toward the right hand side
import sys

import numpy as np

from plain import glue, mirror, skin, tube, write
from solid import Block, Sheet, both, cut, join, ramp, rod, rounded

# millimetres per dot in the photo everything was measured on. the m-lok slots are 40 mm apart
K = 0.6826
at = lambda x, y: ((x - 35) * K, (263 - y) * K)
s = Sheet((-6, -172), (890, 24), 0.25)
flat = lambda b, field: s.read(field, *np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0]))[:, :, None]
draw = lambda pts, r=2.0, n=10: s.outline(rounded([at(*p) for p in pts], r, n))
pair = lambda p: glue(p, mirror(p, 2))
# where the action ends and the barrel starts
FRONT = 535.0

FRAME = draw([(110, 283), (432, 284), (432, 330), (338, 330), (331, 333), (316, 347), (305, 349.5), (252, 349), (244, 352), (224, 401), (231, 410), (232, 418), (213, 458), (206, 462), (110, 462)], [1, 1, 1, 4, 6, 6, 6, 8, 6, 5, 5, 5, 5, 4, 1])
HOLES = [
    draw([(145, 291), (197, 291), (197, 330), (145, 330)], [6, 6, 6, 6]),
    draw([(146, 336), (186, 336), (224, 347), (233, 357), (232, 365), (213, 402), (207, 406), (146, 398)], [6, 14, 8, 6, 6, 5, 5, 6]),
    draw([(146, 406), (213, 413), (220, 421), (220, 427), (206, 455), (201, 457), (146, 457)], [6, 7, 5, 5, 5, 4, 6]),
    draw([(201, 318), (318, 318), (322, 330), (312, 343), (212, 343), (201, 332)], [6, 6, 8, 8, 8, 8]),
    draw([(340, 293), (403, 293), (403, 322), (352, 322), (340, 308)], [6, 4, 4, 5, 6]),
]
BODY = draw([(428, 284), (505, 284), (538, 273), (757, 273), (775, 263), (1330, 263), (1330, 306), (1318, 317), (760, 317), (752, 324), (752, 380), (718, 380), (700, 374), (686, 364), (676, 357), (623, 357), (615, 363), (606, 363), (590, 394), (540, 396), (522, 389), (488, 388), (488, 346), (448, 342), (440, 330), (428, 330)],
            [1, 10, 10, 6, 6, 2, 5, 4, 4, 3, 2, 10, 14, 14, 8, 5, 5, 3, 5, 6, 6, 1, 1, 4, 6, 1])
GUARD = draw([(523, 354), (538, 342), (574, 342), (588, 350), (592, 361), (580, 389), (540, 389), (523, 380)], [6, 8, 10, 8, 8, 5, 6, 6])
# the wide part around the magazine, with its curved top edge
WELL = draw([(560, 330), (586, 312), (612, 299), (640, 297), (704, 297), (722, 304), (738, 311), (766, 312), (766, 400), (600, 400), (600, 366), (594, 344)], [10, 20, 20, 10, 14, 10, 10, 2, 2, 2, 4, 12])
CHEEK = draw([(130, 288), (139, 265), (145, 263), (183, 263), (186, 265), (221, 265), (225, 263), (264, 263), (268, 265), (311, 266), (315, 284), (316, 292), (131, 292)], [2, 5, 3, 2, 1, 1, 2, 2, 1, 4, 6, 1, 2])
GRIP = draw([(441, 343), (515, 346), (516, 388), (494, 390), (488, 398), (489, 500), (484, 505), (428, 502), (424, 497), (426, 400), (427, 378), (437, 358)], [2, 2, 2, 4, 4, 3, 3, 3, 3, 20, 8, 8])
ROUGH = draw([(453, 402), (483, 402), (483, 486), (442, 480), (441, 446)], [3, 3, 3, 6, 10])
TRIGGER = [(362, -53), (363.6, -60), (362.4, -67), (362.6, -74), (366.4, -81)]


# the skeleton at the back, thicker along its edges and at the pad
def stock(m):
    b = Block((44, -138, -18), (278, -8, 18), 0.6)
    az, d = np.abs(b.z), flat(b, FRAME)
    for h in HOLES:
        d = np.maximum(d, -flat(b, h))
    half = np.interp(b.x, [52, 74, 78, 200, 214, 280], [13.4, 13.4, 8.4, 8.4, 13.6, 13.6])
    f = both(both(d, (az - half) * 0.95, 1.6), 51 - b.x, 0.5)
    # a long flat hollow down the upright, and the hole for a sling cup
    x, y = at(129, 0)[0], at(0, 445)[1]
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - x) - 6.4, np.maximum(b.y - at(0, 293)[1], at(0, 430)[1] - b.y)), half - 1.3 - az), 0.8)
    f = cut(f, np.hypot(b.x - x, b.y - y) - 4.6, 0.7)
    # where the hinge starts
    f = cut(f, np.maximum(np.abs(b.x - at(404, 0)[0]) - 0.5, half - 0.9 - az), 0.2)
    m["coated"].append(skin(b, f, 90000))
    # the slide under the cheek rest: a plate with two screws, and two round posts
    b = Block((112, -62, -13), (196, -22, 13), 0.42)
    (x0, y0), (x1, y1) = at(205, 299), at(312, 314)
    f = both(both(np.abs(b.x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(b.y - (y0 + y1) / 2) - (y0 - y1) / 2, 4), np.abs(b.z) - 11.4, 0.8)
    for px in (217, 299):
        f = cut(f, np.maximum(np.hypot(b.x - at(px, 0)[0], b.y - at(0, 306)[1]) - 2.8, 9.4 - np.abs(b.z)), 0.3)
    m["knobs"].append(skin(b, f, 12000))
    for px in (217, 299):
        m["studs"].append(tube(np.array([(at(px, 0)[0], y, 0) for y in (-59.4, -59.2, -36)]), np.array([3.6, 4.1, 4.1]), 28))
        m["studs"].append(pair(tube(np.array([(at(px, 0)[0], at(0, 306)[1], z) for z in (9.0, 9.8, 10.0)]), np.array([2.5, 2.5, 2.1]), 20)))


def butt(m):
    # soft pad with ribs, a slide plate in front of it
    b = Block((-3, -140, -25), (56, -6, 25), 0.6)
    y, az = b.y, np.abs(b.z)
    back = np.interp(y, [at(0, v)[1] for v in (463, 450, 420, 380, 320, 290, 277)], [2.6, 0, 1.6, 3.6, 2.4, 2.6, 6])
    f = both(both(np.maximum(back - b.x, b.x - 46.5), np.maximum(y - at(0, 277)[1], at(0, 462)[1] - y), 4), az - 21 + 3.0 * ramp(20, 0, b.x), 5)
    ribs = np.minimum(np.abs((b.x - 20) / 6.0 % 1 - 0.5) * 6.0, 9)
    f = cut(f, np.maximum(np.maximum(1.2 - ribs, np.abs(b.x - 33) - 13.4), 18.8 - az), 0.7)
    m["rubber"].append(skin(b, f, 60000))
    b = Block((42, -140, -20), (57, -6, 20), 0.55)
    f = both(both(np.abs(b.x - 49.6) - 4.4, np.maximum(b.y - at(0, 279)[1], at(0, 463)[1] - b.y), 1.4), np.abs(b.z) - 17.6, 2)
    m["knobs"].append(skin(b, f, 9000))
    # a black strap through the pad's own slot
    b = Block((18, -106, -23), (48, -94, 23), 0.5)
    m["pad"].append(skin(b, both(both(np.abs(b.x - 32.6) - 12.4, np.abs(b.y - at(0, 412)[1]) - 3.6, 0.6), np.abs(b.z) - 20.6, 1), 4000))
    # cheek rest, rounded over the top
    b = Block((62, -22, -22), (195, 2, 22), 0.5)
    d, az = flat(b, CHEEK), np.abs(b.z)
    half = np.interp(b.y, [-20, -12, -6, -2.4, 0], [18.6, 18.0, 15.4, 11.4, 6.0])
    m["pad"].append(skin(b, both(d, (az - half) * 0.8, 2.2), 34000))


def chassis(m):
    # ---- around the action, down to the trigger guard and the magazine ----
    b = Block((262, -94, -28), (522, 4, 28), 0.62)
    az, y, d = np.abs(b.z), b.y, np.maximum(flat(b, BODY), -flat(b, GUARD))
    well = flat(b, WELL)
    # thin at the guard, wide at the top where the action lies
    half = 8.6 + 11.4 * ramp(at(0, 346)[1], at(0, 318)[1], y)
    half = np.where(b.x < 300, np.minimum(half, 13.6 + 6.4 * ramp(284, 300, b.x + 0.35 * (y + 14))), half)
    half = np.maximum(half, 8.6 + 14.6 * ramp(1.2, -1.6, well))
    f = both(d, (az - half) * 0.86, 1.4)
    # a bed for the action, and a way through for the magazine
    f = cut(f, np.maximum(np.hypot(np.minimum(y, 0), b.z) - 17.7, 300 - b.x), 0.6)
    f = cut(f, np.maximum(both(np.abs(b.x - 438) - 39.6, az - 12.4, 1), y + 14), 0.6)
    # the slot the bolt handle drops into
    (x0, _), (x1, _) = at(555, 0), at(585, 0)
    f = cut(f, np.maximum(both(np.abs(b.x - (x0 + x1) / 2) - (x1 - x0) / 2, at(0, 301)[1] - y, 5), 6 - b.z), 1.0)
    # ribs to push against on the front of the well
    for i in range(6):
        x, yy = at(752, 326 + 9.2 * i)
        f = cut(f, np.maximum(rod(b.x, y, 0 * b.z, (x - 14, yy, 0), (x + 6, yy, 0), 1.5, flat=False), 17 - az) + 9 * (b.x < x - 17), 0.6)
        f = cut(f, np.hypot(b.x - x - 1.4, y - yy) - 2.6, 0.5)
    # a shallow line along the guard, and the pin the latch turns on
    f = cut(f, np.maximum(np.hypot(b.x - at(607, 0)[0], y - at(0, 351)[1]) - 2.3, 13 - az), 0.3)
    f = both(f, np.maximum(268.6 - b.x, b.x - 516), 0.3)
    m["coated"].append(skin(b, f, 130000))
    # ---- the long front: an open channel, seven more slots and a rail along the bottom ----
    b = Block((508, -40, -24), (888, 3, 24), 0.7)
    az, y = np.abs(b.z), b.y
    half = np.interp(y, [-37, -35.4, -32, -30.8, -24.4, 4], [17.6, 18.9, 15.2, 15.2, 20.6, 20.6])
    f = both(both(flat(b, BODY), (az - half) * 0.86, 0.7), 515.4 - b.x, 0.2)
    f = cut(f, both(az - 16.4, -26 - y, 6), 0.8)
    # eight long slots each side, the same shape every m-lok part fits
    for i in range(8):
        x = at(857.6, 0)[0] + 40.0 * i
        f = cut(f, np.maximum(both(np.abs(b.x - x) - 16.2, np.abs(y - at(0, 286)[1]) - 3.5, 1.2), 12 - az), 0.5)
    for i in range(7):
        f = cut(f, np.maximum(both(np.abs(b.x - at(857.6, 0)[0] - 40.0 * i) - 16.2, np.abs(b.z) - 3.5, 1.2), y + 24), 0.5)
    for px in (727, 786, 1310):
        f = cut(f, np.maximum(both(np.abs(b.x - at(px, 0)[0]) - 5.4, np.abs(y - at(0, 286)[1]) - 3.6, 3), 18.4 - az), 0.4)
    m["coated"].append(skin(b, f, 130000))
    for px in (786, 1310):
        x, yy = at(px, 286)
        m["studs"].append(pair(tube(np.array([(x, yy, z) for z in (17, 18.9, 19.3)]), np.array([3.0, 3.0, 2.4]), 24)))
    # the latch in front of the trigger guard
    b = Block((378, -92, -8), (396, -62, 8), 0.4)
    a, c = at(600, 366), at(591, 388)
    m["knobs"].append(skin(b, both(rod(b.x, b.y, 0 * b.z, (*a, 0), (*c, 0), 3.0, 2.6, flat=False), np.abs(b.z) - 6.4, 1), 4000))
    # magazine: ribbed steel box with a thicker foot
    b = Block((396, -142, -14), (482, -54, 14), 0.5)
    y, az = b.y, np.abs(b.z)
    f = both(both(np.abs(b.x - 438) - 38.4, np.maximum(y + 56, -133 - 0.04 * (438 - b.x) * -1 - y), 1.2), az - 11.4, 1.6)
    for x in (418, 456):
        f = cut(f, np.maximum(np.maximum(np.abs(b.x - x) - 1.5, y + 76), 10.6 - az), 0.6)
    foot = both(both(np.abs(b.x - 438) - 41, np.abs(y + 135 - 0.04 * (b.x - 438)) - 2.6, 1), az - 13, 1.2)
    m["magazine"].append(skin(b, np.minimum(f, foot), 24000))


def grip(m):
    b = Block((262, -168, -19), (331, -52, 19), 0.5)
    d, az, y = flat(b, GRIP), np.abs(b.z), b.y
    t = np.clip(-d / 11.0, 0, 1)
    half = np.interp(y, [-166, -150, -110, -84, -60], [15.6, 15.0, 14.2, 13.6, 11.6])
    f = both(d, (az - half + half * 0.40 * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.82, 1.2)
    # rough panel with two slanted lines across it
    p = flat(b, ROUGH)
    grain = np.sin(b.x * 3.0 + 1.7 * np.sin(y * 2.2)) * np.sin(y * 2.8 + 1.3 * np.sin(b.x * 2.6))
    f = f + (0.8 - 0.5 * np.clip(grain + 0.1, 0, 0.6)) * ramp(0.4, -0.4, p) * (az > 5)
    for x in (292, 306):
        f = cut(f, np.maximum(np.abs(b.x - x - 0.24 * (y + 120)) - 0.7, np.maximum(half * 0.55 - az, p)), 0.4)
    # two slots with the bolts that let it slide
    for px, py in ((468, 374), (466, 472)):
        x, yy = at(px, py)
        f = cut(f, np.maximum(both(np.abs(b.x - x) - 8.6, np.abs(y - yy) - 4.6, 4.4), 7 - az), 0.6)
        m["studs"].append(pair(tube(np.array([(x - 3, yy, z) for z in (5, 9.4, 9.8)]), np.array([3.6, 3.6, 3.0]), 24)))
    m["grip"].append(skin(b, f, 60000))


def action(m):
    # round receiver, open on the right, with a solid lug under its front
    b = Block((FRONT - 200, -24, -22), (FRONT + 9, 20, 22), 0.5)
    r, az, y = np.hypot(b.y, b.z), np.abs(b.z), b.y
    end = FRONT - 150
    f = both(r - 17.3, np.maximum(end - b.x, b.x - FRONT), 0.6)
    # the tang runs back from its bottom half
    tang = both(both(r - 17.0, y + 7.5 + 0.10 * (end - b.x), 0.8), np.maximum(FRONT - 196 - b.x + 0.012 * az ** 2, b.x - end - 6), 1.5)
    f = np.minimum(f, tang)
    port = both(np.abs(b.x - FRONT + 78) - 37, np.maximum(-7.4 - y, y - 13.4), 4)
    f = cut(f, np.maximum(port, 2 - b.z), 0.6)
    f = cut(f, np.maximum(r - 9.4, b.x - FRONT + 20), 0.4)
    # the back of the bridge is cut away for the handle
    f = cut(f, np.maximum(both(b.x - end - 12, np.maximum(-15 - y, y - 5), 3), 3 - b.z), 0.5)
    lug = both(both(np.abs(b.x - FRONT - 3.2) - 3.1, np.maximum(-23 - y, r - 23), 0.5), np.where(y < -8, az - 12, r - 17.0), 0.6)
    m["stainless"].append(skin(b, np.minimum(f, lug), 90000))
    # bolt with spiral grooves
    b = Block((FRONT - 168, -11, -11), (FRONT - 18, 11, 11), 0.42)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 8.9, np.abs(b.x - FRONT + 92) - 73, 0.5)
    turn = (a + (b.x - FRONT) * 0.050) / (2 * np.pi / 6)
    f = cut(f, np.maximum(np.maximum(np.abs(turn % 1 - 0.5) * 9.3 - 1.7, 7.4 - r), np.abs(b.x - FRONT + 82) - 48), 0.4)
    m["steel"].append(skin(b, f, 40000))
    # its back end: a black slanted cap
    b = Block((FRONT - 192, -14, -12), (FRONT - 148, 13, 12), 0.42)
    r = np.hypot(b.y + 0.5, b.z)
    f = both(both(r - np.interp(b.x, [FRONT - 190, FRONT - 172, FRONT - 158], [6.4, 9.6, 11.0]), np.maximum(FRONT - 188 - b.x + 0.30 * b.y, b.x - FRONT + 154), 1.2), np.abs(b.z) - 9.6, 1)
    f = cut(f, np.maximum(np.abs(b.x - FRONT + 160) - 0.5, 9.4 - r), 0.2)
    m["shroud"].append(skin(b, f, 12000))
    # handle: a neck that leans back and down, and a turned knob with a ring of knurling
    root, bend, tip = (FRONT - 156, 0, 8), (FRONT - 159, -10, 27), (FRONT - 166, -25, 48)
    b = Block((FRONT - 180, -36, 4), (FRONT - 146, 9, 56), 0.5)
    f = join(rod(b.x, b.y, b.z, root, bend, 6.2, 5.0, flat=False), rod(b.x, b.y, b.z, bend, tip, 5.0, 4.4, flat=False), 3)
    m["stainless"].append(skin(b, f, 9000))
    way = np.array(tip, float) - bend
    way /= np.linalg.norm(way)
    spots = [(-2, 4.4), (2, 5.4), (6, 8.0), (10, 10.2), (15, 11.2), (22, 11.2), (22.2, 11.7), (30, 11.7), (30.2, 11.1), (32.4, 10.2), (33.8, 8.4), (34.6, 5.6), (34.9, 2.6), (35, 0.3)]
    m["stainless"].append(tube(np.array([tip + way * u for u, _ in spots]), np.array([r for _, r in spots]), 48))
    # a safety lever beside the cap
    b = Block((FRONT - 178, -8, 9), (FRONT - 156, 14, 17), 0.4)
    f = both(rod(b.x, b.y, 0 * b.z, (FRONT - 162, -3, 0), (FRONT - 172, 8.6, 0), 3.0, 3.8, flat=False), np.abs(b.z - 12.6) - 1.7, 0.6)
    m["knobs"].append(skin(b, f, 4000))
    # trigger
    b = Block((355, -86, -5), (372, -48, 5), 0.32)
    f = None
    for p, q in zip(TRIGGER[:-1], TRIGGER[1:]):
        one = rod(b.x, b.y, 0 * b.z, (*p, 0), (*q, 0), 2.1, 1.9, flat=False)
        f = one if f is None else join(f, one, 1.4)
    m["trigger"].append(skin(b, both(f, np.abs(b.z) - 3.2, 1.2), 6000))


# twenty minutes of angle: the rail is a hair taller at the back
def rail(m):
    b = Block((FRONT - 152, 8, -12), (FRONT + 2, 31, 12), 0.45)
    az, top = np.abs(b.z), 26.6 + 0.0058 * (FRONT - b.x)
    f = both(both(np.maximum(b.y - top, 13 - b.y), az - np.interp(b.y - top, [-14, -6.4, -5.2, -2.6, 0], [9.6, 7.8, 10.6, 10.6, 8.6]), 0.4), np.abs(b.x - FRONT + 75) - 73, 0.6)
    f = cut(f, np.hypot(b.y, b.z) - 17.35, 0.2)
    gap = 2.65 - np.abs((b.x - FRONT + 5.005) % 10.01 - 5.005)
    f = cut(f, np.maximum(gap, top - 2.9 - b.y), 0.3)
    # open over the port
    f = cut(f, np.maximum(both(np.abs(b.x - FRONT + 78) - 33, b.y - 20.4, 3), 3.5 - b.z), 0.6)
    for x in (12, 28, 124, 140):
        f = cut(f, np.maximum(np.hypot(b.x - FRONT + x, b.z) - 2.9, top - 5.4 - b.y), 0.3)
    m["rail"].append(skin(b, f, 60000))
    for x in (12, 28, 124, 140):
        m["screws"].append(tube(np.array([(FRONT - x, y, 0) for y in (19, 22.6, 22.8)]), np.array([2.6, 2.6, 2.2]), 24))


# a heavy no. 7 barrel, 26 inches, 30.5 mm at the action and 23.3 at the end
def barrel(m):
    a, z = FRONT + 6.4, FRONT + 6.4 + 660.4 - 15.9
    xs = [(a, 14.8), (a + 0.5, 15.25), (a + 62, 15.25), (a + 160, 14.5), (a + 400, 12.9), (z - 0.8, 11.65), (z, 11.2), (z + 0.01, 7.8), (z + 6, 7.8)]
    m["stainless"].append(tube(np.array([(x, 0, 0) for x, _ in xs]), np.array([r for _, r in xs]), 96))
    # the brake: a nut that sets its timing, then five slanted ports each side and small holes on top
    b = Block((z - 1, -17, -17), (z + 92, 17, 17), 0.42)
    x, r, ang = b.x - z, np.hypot(b.y, b.z), np.arctan2(b.y, b.z)
    f = both(r - 13.97, np.maximum(14.2 - x, x - 88.9), 1.0)
    six = r * np.cos((ang + np.pi / 6) % (np.pi / 3) - np.pi / 6)
    f = np.minimum(f, both(both(six - 13.6, r - 15.1, 0.6), np.maximum(-x, x - 13.2), 0.8))
    f = np.minimum(f, both(r - 12.6, np.maximum(10 - x, x - 16), 0.2))
    for c in (21, 34, 47.4, 61, 74):
        # each port leans back and opens up toward the outside
        u = x - c + 0.42 * (np.abs(b.z) - 9) - 0.25 * b.y
        f = cut(f, np.maximum(both(np.abs(u) - 3.7, np.abs(b.y + 0.5) - 6.6 - 0.12 * np.abs(b.z), 2.6), 4.6 - np.abs(b.z)), 0.7)
        for t in (0.42, -0.42):
            f = cut(f, np.maximum(np.hypot(x - c - 6, r * np.sin(ang - np.pi / 2 - t)) - 1.25, 4 - b.y), 0.3)
    f = cut(f, r - 3.9, 0.5)
    f = cut(f, r - 3.9 - 2.4 * ramp(85.6, 89.2, x), 0.3)
    m["guard"].append(skin(b, f, 90000))
    m["bore"].append(tube(np.array([(z + 20, 0, 0), (z + 21, 0, 0)]), 4.4, 24))


def prs(out):
    m = {k: [] for k in ("coated", "stainless", "steel", "shroud", "guard", "rail", "screws", "knobs", "studs", "trigger", "grip", "pad", "rubber", "magazine", "bore")}
    for part in (stock, butt, chassis, grip, action, rail, barrel):
        part(m)
    write(f"{out}/prs.glb", {k: glue(*v) for k, v in m.items()})


if __name__ == "__main__":
    prs(sys.argv[1])
