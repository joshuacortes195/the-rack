# a mossberg 590a1 with a 20 inch barrel, traced off two photos of the left side. x runs from the butt to the muzzle, y up from
# the middle of the barrel, z toward the right hand side. millimetres.
# use: python mossberg590.py folder [names]
import sys
from collections import defaultdict

import numpy as np

from benellim4 import Shape, arc, muzzle, pin, span, turned
from plain import glue, skin, tube, write
from solid import Block, both, curve, cut, join, ramp, rod, rounded
from stock import smooth

# middle of the tube under the barrel, and half the width of the receiver
TUBE = -28.0
WIDE = 17.5

# ---- receiver and trigger, off the photo ----
_roof = [(310.2, -2.2), (320, 1), (330, 4.6), (340, 7.4), (350, 9.6), (360, 11.4), (370, 12.6), (390, 13.8), (430, 14.4), (470, 14.7), (509, 14.8)]
ROOF = smooth(*_roof)
SHELL = Shape(rounded(np.vstack([arc(*_roof, n=60), [(509, -43.6), (489, -43.6), (485, -35.4), (417, -35.4), (412, -33.5), (316.3, -33.5)]]), [0.01] * 60 + [1, 1.5, 3, 1, 2, 0.2]))
HOUSE = Shape(rounded([(316.2, -33), (317.7, -40.4), (319, -46.5), (341, -46.7), (420, -46.4), (418.4, -40), (412, -33)], [0.2, 0.6, 2, 0.5, 0.6, 2, 0.4]))
BOW = Shape(np.vstack([[(341, -44)], arc((341, -48), (341.8, -56), (344, -62.4), (347.6, -67.4), (352, -70.4), (360, -71.8), (372, -71), (382, -69), (388, -65.6), (392.6, -60), (397, -53), (402, -48.8), (409, -46.6), n=50), [(409, -44)]]))
FINGER = Shape(np.vstack([arc((349.6, -44), (346, -51), (345.4, -58), (348, -64.4), (354, -67.4), (370, -66.8), (380, -64.6), (386, -60.4), (389.6, -54.6), (390.6, -50), n=50), rounded([(390.4, -49), (388.6, -46.5), (358, -46.5)], [0.1, 2, 1]), [(357, -44)]]))
TRIGGER = Shape(np.vstack([arc((364, -40), (358, -45.6), (354.4, -51), (353.6, -57), (355, -62), (358.4, -66.4), n=30), [(357, -67)], arc((353, -63.6), (350, -58), (349, -52.6), (350, -47), (352, -40), n=30)]))

# ---- the six position stock. it hangs on a tube that slopes down toward the butt ----
SLOPE = np.arctan(0.2075)
GRIP = Shape(np.vstack([[(299.6, -53), (318, -48.6), (331, -50), (336.4, -74)], arc((334.6, -79), (332.6, -86), (332.6, -91), (335, -95), (338, -99.4), n=16), arc((337, -101.6), (331, -104.4), (328, -109), (324, -123), (320.4, -138.6), (322.6, -142.6), (323.7, -146.4), (320.6, -150), n=40), [(270, -154), (268.2, -152.4)], arc((270, -146), (283, -112), (293, -87), (297.6, -75), (298.8, -67), (298, -58), n=40)]))
BLOCK = Shape(rounded([(270.6, -12.8), (310.2, -2.2), (316.2, -33.4), (317.7, -40.6), (319, -46), (341, -46), (343.6, -58), (350.4, -69.6), (343, -75), (336, -76.6), (328, -76), (327, -60), (299, -60), (296.6, -54), (290, -50.4), (279, -49), (270.6, -48)], [1.5, 0.3, 0.3, 0.3, 0.5, 0.5, 6, 1.5, 3, 2, 0.5, 1, 2, 4, 4, 4, 2]))
ROUGH = Shape(rounded([(300, -77.6), (312, -77.6), (320, -83), (319, -91), (305.4, -139.6), (296, -142), (279.6, -142), (278.4, -136)], [3, 3, 5, 6, 5, 4, 3, 4]))
WEB = Shape(np.vstack([[(108, -50), (258, -30), (272, -55), (272, -59), (262, -59)], arc((262, -59), (252, -61.6), (246, -66), (242.4, -74), (241.4, -82), (241, -88.6), n=24), [(215, -92.4), (201, -94)], [(181.6, -120), (172.6, -120), (170.4, -108), (161, -113), (152, -128), (143, -146), (138, -147), (134, -160), (118, -160)]]))
CORE = Shape([(112, -56), (258, -30), (272, -55), (262, -55), (249, -59), (239, -72), (237, -84), (199, -89), (172, -102), (123, -128)])
LATCH = Shape(np.vstack([arc((196, -81.4), (201, -79.2), (222, -74.8), (229, -76), (234, -80.6), (235.2, -85.4), n=30), [(203, -91.4), (197, -94.6), (180.4, -118.6), (174, -118.6), (172.6, -104)]]))
HEEL = Shape(np.vstack([arc((109, -166), (90, -96), (81.8, -59), (84, -49.4), (90, -45), n=40), arc((101, -41), (110, -38.4), (115, -40.6), (119, -46), n=14), [(110.4, -51), (109.4, -60), (132, -150), (141, -160)], arc((141, -165), (138, -169), (126, -173), (117, -174), (111.6, -171), n=16)]))
PADLINE = lambda y: np.interp(y, [-175, -162, -70, -57, -48, -38], [131, 127.6, 104, 101.4, 102.6, 110])

# ---- the fixed stock ----
_comb = [(33, -38.6), (100, -33), (150, -29.8), (200, -26.5), (230, -24.4)]
_nose = [(233, -24.4), (237, -25.4), (243, -28), (250, -29.2), (258, -27.4), (270, -20.4), (285, -12.8), (300, -5.8), (310.2, -2.2)]
_throat = [(316.6, -46.6), (311, -47.6), (300, -51.6), (290, -57), (280, -66), (272, -75), (267, -84), (264, -92), (261.6, -98.4), (259, -101.8)]
_palm = [(259, -101.8), (250, -101.6), (240, -99.4), (228, -95), (220, -90), (216, -87.4), (212, -86.6), (205, -88.6)]
_toe = [(150, -109.6), (100, -129.2), (50, -150)]
FIXED = Shape(np.vstack([arc((4, -80), (8, -45.6), (10, -42), (14, -40.8), n=30), _comb, arc(*_nose, n=50), [(317.7, -40.6)], arc(*_throat, n=50), arc(*_palm, n=40), _toe, arc((35, -155.6), (10, -163.4), (4, -161.4), (0.6, -156), (0, -145), (1, -120), n=40)]), 0.25)
LOFT = Shape(np.vstack([[(-40, -45)], _comb, arc(*_nose, n=50), [(345, 9), (345, -46.6)], arc(*_throat[:8], n=40), [(258, -130), (222, -122)], arc(*_palm[4:], n=20), _toe, [(-40, -187)]]), 0.25)
RUBBER = lambda y: np.interp(y, [-158, -140, -115, -90, -60, -45, -38], [26, 23, 22, 23, 27, 30, 33])
CREASE = arc((304.6, -8), (305.6, -25), (303, -32), (290, -38.4), (277, -48.4), (265, -62), (256, -74), (249, -90), n=60)
_across = smooth((-40, 16), (4, 18.4), (35, 20), (120, 19.6), (200, 17.6), (250, 16.4), (290, 16.6), (317, WIDE))


# half the width of the receiver at each height: flat sides that roll over the top and slant in at the bottom
def girth(b, top):
    a = np.clip(b.y - top + 10.5, 0, 10.5)
    return WIDE - 10.5 + np.sqrt(np.maximum(10.5 ** 2 - a ** 2, 0.3)) - 0.5 * np.maximum(0, -30.4 - b.y)


def receiver(m):
    b = Block((308, -46, -20), (511, 17, 20), 0.62)
    az = np.abs(b.z)
    f = both(SHELL(b), (az - girth(b, ROOF(b.x))) * 0.85, 0.5)
    # the opening on the right, and the one underneath
    f = cut(f, np.maximum(both(span(b.x, 424, 498), span(b.y, -9, 10.4), 4), 3 - b.z), 0.5)
    f = cut(f, np.maximum(both(span(b.x, 419, 487), az - 12.4, 3), b.y + 26), 0.5)
    m["receiver"].append(skin(b, f, 90000))
    # the bolt behind the opening
    b = Block((420, -15, 0), (502, 14, 17), 0.65)
    f = both(both(np.hypot(b.y, b.z) - 13.9, span(b.x, 421, 500.6), 0.5), 1 - b.z, 0.2)
    f = cut(f, np.maximum(np.maximum(np.abs(b.y - 0.6) - 2.6, 478 - b.x), 12.6 - np.hypot(b.y, b.z)), 0.3)
    m["bolt"].append(skin(b, f, 26000))
    # pins and screws on both sides
    for w in (1, -1):
        m["studs"] += [pin(354, -3.7, 3.0, w * (WIDE - 0.2), w, dimple=-1), pin(340.6, -20, 2.4, w * WIDE, w, dimple=0.42)]
    m["studs"].append(pin(456.4, 2, 1.7, -WIDE, -1, dimple=-1))
    # four plugs along the top where a rail would screw on
    for x in (416, 430, 478, 492):
        b = Block((x - 3.4, 12.4, -3.4), (x + 3.4, 16, 3.4), 0.2)
        f = both(np.hypot(b.x - x, b.z) - 2.5, span(b.y, 13, ROOF(x) + 0.25), 0.2)
        m["screws"].append(skin(b, cut(f, np.maximum(np.abs(b.x - x) - 0.4, 14.2 - b.y), 0.1), 1600))
    # the safety on top at the back: a button with ridges that slides in a track
    b = Block((322, -2, -8), (349, 11, 8), 0.24)
    top = np.interp(b.x, [324, 329, 336, 344, 346], [3.4, 6.6, 8.2, 8.9, 8.4])
    f = both(both(b.y - top, np.abs(b.z) - 5.2, 1), span(b.x, 325, 345.6), 1)
    ridge = np.maximum(np.abs((b.x - 330) % 2.6 - 1.3) - 0.6, span(b.x, 330, 343))
    m["shroud"].append(skin(b, cut(f, np.maximum(ridge, top - 0.7 - b.y), 0.15), 9000))
    # a dark block fills the opening underneath, with a plate below it
    b = Block((416, -43, -13), (489, -29, 13), 0.6)
    m["action"].append(skin(b, both(both(span(b.x, 418, 487.4), span(b.y, -41.6, -30), 0.4), np.abs(b.z) - 11.4, 0.4), 1500))
    b = Block((416, -47, -13), (489, -38, 13), 0.35)
    f = both(both(np.abs(b.y + 42.6 + 0.02 * (b.x - 450)) - 1.1, np.abs(b.z) - 11, 0.6), span(b.x, 417.4, 487), 2)
    m["steel"].append(skin(b, cut(f, both(np.abs(b.z) - 4.4, 470 - b.x, 2), 0.4), 8000))


def trigger(m):
    b = Block((314, -74, -16), (422, -31, 16), 0.42)
    az = np.abs(b.z)
    f = both(HOUSE(b), az - np.interp(b.y, [-46.5, -33.5, -31], [12.2, 14.6, 14.6]), 0.8)
    bow = cut(both(BOW(b), az - 5.4 - 1.6 * ramp(-66, -71, b.y) - 4 * ramp(-54, -46, b.y), 1.0), FINGER(b), 0.8)
    # a slot in the housing the trigger comes out of
    f = cut(f, np.maximum(both(span(b.x, 349, 366), az - 3.6, 1), b.y + 41), 0.3)
    f = join(f, cut(bow, FINGER(b), 0.4), 1.2)
    m["guard"].append(skin(b, f, 44000))
    b = Block((347, -69, -5), (367, -38, 5), 0.24)
    m["trigger"].append(skin(b, both(TRIGGER(b), np.abs(b.z) - 3.1, 1.1), 12000))
    # the bright little lever behind the guard, on the left
    b = Block((329, -44, -20), (342, -34, -9), 0.24)
    low = np.interp(b.x, [331, 334, 337.6, 340], [-40.6, -41, -42.4, -41.4])
    f = both(both(span(b.x, 331.6, 339.6), np.maximum(b.y + 36.8, low - b.y), 0.5), span(b.z, -16.4, -11), 0.6)
    m["steel"].append(skin(b, f, 4000))


def barrel(m):
    xs = np.array([508, 520.8, 521.2, 600, 700, 800, 900, 1004], float)
    m["barrel"].append(tube(np.array([(x, 0, 0) for x in xs]), np.array([13, 13, 12.1, 12, 12, 12, 12, 12]), 96))
    muzzle(m, 1004, 1032.4, 12, 9.3)
    # the tube underneath
    m["barrel"].append(tube(np.array([(506, TUBE, 0), (1000, TUBE, 0)]), 13.5, 96))
    # the two bars that slide with the fore end
    b = Block((503, -21, -18), (616, -7, 18), 0.4)
    low = np.interp(b.x, [505, 572, 573, 601, 605, 616], [-16.2, -16.2, -17.4, -17.4, -19, -19])
    f = both(both(np.abs(np.abs(b.z) - 14.4) - 1.2, np.maximum(b.y + 9.2, low - b.y), 0.3), span(b.x, 504, 615), 0.3)
    m["steel"].append(skin(b, f, 9000))

    # two rings that tie the barrel to the tube, tall flat sides up past the middle of the barrel
    for x0, x1, top, r1 in ((880.2, 903.8, -4.4, 14.6), (982.2, 1002.6, -2.4, 16.2)):
        b = Block((x0 - 5, -58 if x0 < 900 else -46, -18), (x1 + 4, 0, 18), 0.5)
        az = np.abs(b.z)
        f = turned(b, [(x0, r1), (x1, r1)], TUBE)
        f = join(f, both(both(span(b.y, TUBE, top), az - 13.6, 0.5), span(b.x, x0, x1), 0.5), 2)
        # hollow between the two sides so the barrel shows
        f = cut(f, np.hypot(b.y, b.z) - 11.9, 0.2)
        if x0 < 900:
            f = join(f, both(LUG(b), az - np.interp(b.y, [-50, -48], [4.4, 6]), 0.5), 1.0)
            f = cut(f, np.maximum(both(span(b.x, 892, 905), span(b.y, -49.6, -45.6), 0.5), 4 - az), 0.2)
        m["barrel"].append(skin(b, f, 26000))

    # cap: teeth, a fine grip all around, a cone down to a stem and a stud for a sling
    b = Block((1000, -46, -18), (1043, -10, 18), 0.28)
    r, a = np.hypot(b.y - TUBE, b.z), np.arctan2(b.z, b.y - TUBE)
    size = np.interp(b.x, [1002, 1004, 1016.4, 1018, 1022.6, 1028, 1031.4], [16.2, 16.2, 16.2, 15.6, 11.8, 10.9, 7.4])
    f = both((r - size) * 0.8, span(b.x, 1002.8, 1031.4), 0.5)
    wave = lambda n: np.abs((a / (2 * np.pi) * n) % 1 - 0.5) * r * 2 * np.pi / n
    f = cut(f, np.maximum(np.maximum(wave(48) - 0.5, 15.2 - r), b.x - 1003.8), 0.1)
    f = cut(f, np.maximum(np.maximum(wave(72) - 0.34, 15.7 - r), span(b.x, 1005, 1014.4)), 0.1)
    m["shroud"].append(skin(b, f, 44000))
    b = Block((1029, -34, -6), (1042, -22, 6), 0.45)
    f = both(np.hypot(b.y - TUBE, b.z) - 4.2, b.x - 1040.8, 2.4)
    f = cut(f, both(np.abs(b.z) - 9, np.hypot(b.x - 1036.6, b.y - TUBE) - 1.7), 0.3)
    m["shroud"].append(skin(b, f, 12000))
    # small bead near the muzzle
    b = Block((1016, 10, -3), (1022, 16, 3), 0.16)
    f = join(np.sqrt((b.x - 1019) ** 2 + (b.y - 13.6) ** 2 + b.z ** 2) - 1.5, both(np.hypot(b.x - 1019, b.z) - 1, span(b.y, 11, 13.4)), 0.3)
    m["brass"].append(skin(b, f, 1600))


LUG = Shape(rounded([(880.4, -39), (885, -49.4), (888, -55.6), (891.6, -55.6), (891.8, -51.8), (902, -52.4), (903.6, -49), (903.6, -39)], [0.3, 1, 0.8, 0.5, 0.4, 1, 0.6, 0.3]), 0.1)


def body(m):
    receiver(m)
    trigger(m)
    barrel(m)


# the heat shield: a half pipe over the barrel with two rows of holes, and the bracket that holds it
def shield(m):
    b = Block((510, -1, -16), (868, 16, 16), 0.55)
    r, a = np.hypot(b.y, b.z), np.arctan2(b.y, np.abs(b.z))
    low = 2.9 + 2.4 * np.maximum(0, 1 - np.minimum(b.x - 511.6, 866 - b.x) / 3) ** 2
    f = both(np.abs(r - 13.75) - 0.75, np.maximum(low - b.y, span(b.x, 511.6, 866)), 0.3)
    k = np.clip(np.round((b.x - 540) / 16.65), 0, 17) * 16.65 + 540
    f = cut(f, np.hypot(b.x - k, (a - 0.81) * 13.8) - 3.1, 0.2)
    # shallow dents where it's riveted
    for x in (518, 846, 859):
        f = cut(f, np.maximum(np.hypot(b.x - x, (a - 0.9) * 13.8) - 1.8, 14.2 - r), 0.2)
    m["shroud"].append(skin(b, f, 80000))
    b = Block((830, -16, -17), (882, 5, 17), 0.36)
    az = np.abs(b.z)
    side = both(both(np.abs(az - 13.2) - 0.8, span(b.y, -13.3, 3.4), 0.3), span(b.x, 839, 865.6), 0.4)
    side = cut(side, np.maximum(np.abs(b.y + 3) - 0.25, 13.7 - az), 0.1)
    bar = both(np.maximum(span(b.y, -14.4, -8), b.y - np.interp(b.x, [832, 839, 866, 872], [-10.6, -8, -8, -10])), np.maximum(az - 6, span(b.x, 832, 880.4)), 0.4)
    f = np.minimum(side, bar)
    f = np.minimum(f, both(both(span(b.y, -12.9, -11.9), az - 13, 0.2), span(b.x, 840, 865), 0.3))
    m["shroud"].append(skin(b, cut(f, np.hypot(b.y, b.z) - 12.1, 0.1), 26000))
    # hex socket screws
    for x in (844, 859):
        for w in (1, -1):
            c = Block((x - 4, -12.6, min(w * 12.6, w * 18)), (x + 4, -4.6, max(w * 12.6, w * 18)), 0.4)
            q, t, h = np.hypot(c.x - x, c.y + 8.6), np.arctan2(c.y + 8.6, c.x - x), c.z * w
            f = both(q - 2.9, span(h, 13.2, 16.4), 0.5)
            f = cut(f, np.maximum(q * np.cos((t + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 1.3, 15 - h), 0.1)
            m["screws"].append(skin(c, f, 5000))


# fore end: smooth ends and seventeen round ribs in the middle
def forend(m):
    b = Block((606, -54, -25), (826, -3, 25), 0.9)
    x = b.x
    rib = np.abs((x - 661.5) % 6.5 - 3.25) / 3.25
    n = (x - 661.5) / 6.5
    drop = 1.45 * (1 + np.cos(np.pi * rib)) * (n > -0.95) * (n < 16.95)
    size = np.interp(x, [610, 611, 617, 619, 652, 657, 768, 775, 800, 812, 818, 819.6], [15.5, 17.5, 23.6, 24, 24, 23.6, 23.6, 24, 23.2, 22.2, 20, 18.6])
    rho = (np.abs(b.y + 28.8) ** 3.1 + np.abs(b.z / 0.95) ** 3.1) ** (1 / 3.1)
    f = both((rho - size + drop) * 0.75, span(x, 610, 819.6), 0.8)
    # a lower shelf at the back on top
    f = both(f, b.y + 7.6 + 1.0 * ramp(642, 636, x) - 9 * (x > 645), 0.4)
    # the ring at its front
    f = np.minimum(f, both(np.hypot(b.y - TUBE, b.z) - np.interp(x, [819, 822, 824.4], [17.4, 17, 15.4]), span(x, 817, 824.4), 0.4))
    # room for the barrel with its shield, and the tube
    f = cut(f, np.hypot(np.minimum(b.y, 0), b.z) - 14.9, 0.4)
    f = cut(f, np.hypot(b.y - TUBE, b.z) - 13.7, 0.2)
    m["poly"].append(skin(b, f, 116000))


# along and across the sloping tube of the six position stock, from where the lock ring sits
def tilted(b):
    x, y = b.x - 258, b.y + 17
    return x * np.cos(SLOPE) + y * np.sin(SLOPE), y * np.cos(SLOPE) - x * np.sin(SLOPE)


def stock(m):
    # the block that bolts to the receiver
    b = Block((268, -79, -20), (353, 0, 20), 0.5)
    az = np.abs(b.z)
    top = -12.8 + (b.x - 270.6) * 0.2677
    fold = np.interp(b.x, [270, 283, 295, 318], [-28, -35, -39, -31.6])
    a = np.clip(b.y - top + 10.5, 0, 10.5)
    half = np.interp(b.x, [271, 300, 317], [15.8, 17.2, WIDE]) - 10.5 + np.sqrt(np.maximum(10.5 ** 2 - a ** 2, 0.3)) - 0.6 * np.clip(fold - b.y, 0, 13)
    half = np.where(b.x > 318.5, np.minimum(half, 8.6), half)
    f = both(BLOCK(b), (az - half) * 0.8, 0.6)
    f = cut(f, GRIP(b) - 0.1, 0.1)
    m["hard"].append(skin(b, f, 34000))
    # the grip: checkered sides, a nub for the fingers and a flat bottom
    b = Block((266, -156, -17), (340, -47, 17), 0.42)
    d = GRIP(b)
    half = np.interp(b.y, [-154, -140, -80, -56, -48], [14.6, 13.6, 12.6, 11.6, 11]) * np.sqrt(np.clip(1 - (1 - np.clip((0.6 - d) / 9, 0, 1)) ** 2.6, 0.02, 1))
    f = both(d, (np.abs(b.z) - half) * 0.85, 0.6)
    # little pyramids inside a sunken panel
    u, v = (b.x + 0.36 * b.y) / 2.2, (b.y - 0.1 * b.x) / 2.2
    peak = np.maximum(np.abs((u + 0.5 * (np.floor(v) % 2)) % 1 - 0.5), np.abs(v % 1 - 0.5)) * 2
    panel = ROUGH(b)
    f = f + np.where(panel < 0, 0.25 + 0.55 * np.clip(peak * 1.3 - 0.2, 0, 1), 0) * (np.abs(b.z) > 8)
    m["grip"].append(skin(b, f, 76000))
    # the tube with its lock ring
    b = Block((250, -54, -20), (276, -8, 20), 0.35)
    u, v = tilted(b)
    f = both(np.hypot(v + 16.6, b.z) - 15, span(u, -8, 16), 0.3)
    m["barrel"].append(skin(b, f, 9000))
    ring = both(np.hypot(v + 17.6, b.z) - 17.8, span(u, 0.4, 3.2), 0.4)
    notch = np.abs((np.arctan2(b.z, v + 17.6) / (2 * np.pi) * 8) % 1 - 0.5) * 14 - 1.8
    m["shroud"].append(skin(b, cut(ring, np.maximum(notch, 16.4 - np.hypot(v + 17.6, b.z)), 0.2), 12000))

    # the sliding part: a round body with three rows of windows, and a web underneath with a flange around its edge
    b = Block((98, -164, -20), (275, -14, 20), 0.6)
    az = np.abs(b.z)
    u, v = tilted(b)
    tube_ = both(np.hypot(v + 18.4, b.z) - 18.4, span(u, -156, -0.4), 0.6)
    keel = both(both(span(v, -43, -18), az - 11.6, 1.2), span(u, -150, 6), 0.8)
    f = join(tube_, keel, 1.5)
    col = np.maximum(np.abs((u + 31.5 + 13.6) % 27.2 - 13.6) - 12, span(u, -153, -19))
    for v0, v1, deep in ((-20.4, -14.2, 15.8), (-28.6, -22.4, 15.2), (-37, -32, 10.4)):
        f = cut(f, np.maximum(both(col, span(v, v0, v1), 1), deep - az), 0.3)
    f = join(f, both(WEB(b), az - np.where(CORE(b) < 0, 6, 10.4), 0.5), 0.6)
    # a slot for a sling right through the web
    s = np.clip((b.x - 138) * 0.98 + (b.y + 90.6) * 0.2, 0, 17)
    f = cut(f, np.hypot(b.x - 138 - 0.98 * s, b.y + 90.6 - 0.2 * s) - 2.4, 0.3)
    m["poly"].append(skin(b, f, 90000))
    # the lever you squeeze to slide it, and its pin
    b = Block((170, -122, -14), (238, -72, 14), 0.4)
    d = LATCH(b)
    f = both(d, np.abs(b.z) - 12.6, 1.2)
    m["poly"].append(skin(b, f, 22000))
    b = Block((208, -104, -8), (228, -84, 8), 0.3)
    f = both(rod(b.x, b.y, b.z, (216, -86, 0), (218.6, -100.6, 0), 5.2), -101 - b.y, 0.4)
    m["steel"].append(skin(b, f, 5000))

    # butt plate and the rubber pad on the back of it
    b = Block((79, -177, -21), (144, -36, 21), 0.55)
    d = HEEL(b)
    half = 18.6 * np.sqrt(np.clip(1 - (1 - np.clip((0.4 - span(b.y, -172.6, -41)) / 16, 0, 1)) ** 2.4, 0.01, 1))
    f = both(d, (np.abs(b.z) - half) * 0.8, 1.8)
    seam = b.x - PADLINE(b.y)
    m["poly"].append(skin(b, np.minimum(both(f, 0.15 - seam, 0.2), np.maximum(f + 0.9, np.abs(seam) - 2)), 22000))
    m["pad"].append(skin(b, both(f, seam + 0.15, 0.2), 28000))
    # sling loop at the toe
    way = curve([(131, -132, 0), (130.6, -148, 0), (138, -158, 0), (150, -159, 0), (157.4, -154.6, 0), (150, -149, 0), (138, -147, 0), (134, -140, 0)], 60, closed=False)
    m["steel"].append(tube(way, 2.0, 16))


# the fixed stock the 590a1 also comes with: one hollow plastic shape and a rubber pad
def fixed(m):
    b = Block((-2, -167, -22), (320, 0, 22), 0.6)
    az, x, y = np.abs(b.z), b.x, b.y
    side, loft = FIXED(b), LOFT(b)
    palm = ramp(200, 236, x) * ramp(300, 268, x) * ramp(-50, -80, y)
    wide = _across(x) + 1.0 * palm
    half = wide * np.sqrt(np.clip(1 - (1 - np.clip(-loft / 15, 0, 1)) ** 2.3, 0.0004, 1))
    # the front takes the shape of the receiver
    blend = ramp(286, 314, x)
    half = half * (1 - blend) + np.minimum(half + 3, girth(b, -2.2 + (x - 310.2) * 0.42)) * blend
    # a dip on each side behind the comb for the thumb
    dip = np.hypot((x - 226) * 0.82 + (y + 40) * 0.57, ((y + 40) * 0.82 - (x - 226) * 0.57) * 0.45)
    half = half - 2.6 * np.clip(1 - dip / 12, 0, 1) ** 2 * (3 - 2 * np.clip(1 - dip / 12, 0, 1))
    f = both(side, (az - half) * 0.8, 1.0)
    # the fine line that wraps the grip
    line = np.full(np.broadcast(x[:, :, 0], y[:, :, 0]).shape, 99.0)
    for (x0, y0), (x1, y1) in zip(CREASE[:-1], CREASE[1:]):
        dx, dy = x1 - x0, y1 - y0
        s = np.clip(((x[:, :, 0] - x0) * dx + (y[:, :, 0] - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        line = np.minimum(line, np.hypot(x[:, :, 0] - x0 - s * dx, y[:, :, 0] - y0 - s * dy))
    f = cut(f, np.maximum(line[:, :, None] - 0.6, -f - 0.6), 0.5)
    seam = RUBBER(y) + 0.2 - x
    m["poly"].append(skin(b, np.minimum(both(f, seam, 0.25), np.maximum(f + 0.9, np.abs(seam) - 2)), 110000))
    b = Block((-2, -167, -22), (36, -36, 22), 0.42)
    half = _across(b.x) * np.sqrt(np.clip(1 - (1 - np.clip(-LOFT(b) / 15, 0, 1)) ** 2.3, 0.0004, 1))
    f = both(FIXED(b), (np.abs(b.z) - half) * 0.8, 2)
    m["pad"].append(skin(b, both(f, b.x - RUBBER(b.y) + 0.2, 0.25), 30000))
    # stud for a sling
    b = Block((71, -146, -6), (87, -130, 6), 0.25)
    ball = both(np.hypot(b.x - 79, b.y + 139) - 4.6, np.abs(b.z) - 2.6, 0.8)
    f = join(ball, both(np.hypot(b.x - 78.6, b.z) - 4.2, np.abs(b.y + 134.6) - 1.6, 0.4), 0.8)
    m["studs"].append(skin(b, cut(f, np.hypot(b.x - 79, b.y + 139.4) - 1.7, 0.4), 6000))


PARTS = {"body": body, "stock": stock, "stock-fixed": fixed, "forend": forend, "shield": shield}

if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = defaultdict(list)
        PARTS[name](m)
        write(f"{sys.argv[1]}/mossberg590-{name}.glb", {k: glue(*v) for k, v in m.items()})
