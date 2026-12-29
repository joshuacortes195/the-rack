# a smith & wesson m&p9 m2.0 metal 4.25, traced off the maker's photos of both sides. x runs from the tip of the tail to the muzzle, y up with zero
# at the middle of the barrel, z toward the right hand side. millimetres. use: python mp9metal.py folder [names]
import sys

import numpy as np
from scipy import ndimage

from caniksfx import dots, lathe, round_off, stipple
from plain import mirror, skin
from solid import Block, bevel, both, curve, cut, join, ramp, rounded
from staccatop import build, flat, pin
from stock import smooth

line = lambda text, n: curve(dots(text), n, closed=False)

# ---- slide ----
SLIDE = dots("1.8,-11.55 3.1,-6 5.4,4 6.9,9.4 7.6,10.4 180.2,10.4 181.2,9.6 181.6,8 181.4,-7 176.6,-10 176.6,-11.55")
SCOOP = np.vstack([line("70,14 66,7.6 61.5,5.2 58.4,1.8 58,-0.6 60,-3.2 64,-4.9 70,-5.8 76,-6", 50), dots("130,-6 150,-5.4 166,-5.2 200,-5.2 200,14")])
NOSE = dots("164.5,-14 169.6,-6 174.6,0 179,9 179.6,14 200,14 200,-14")
BACK_WAVE = smooth((-11.4, 6.8), (-10, 6.9), (-8.5, 7.7), (-6.6, 8.8), (-5, 9.0), (-3.4, 9.2), (-1.5, 10.6), (0, 11.2), (2, 11.1), (4, 12), (5.7, 13.6))
HIGH_WAVE = smooth((-1.6, 146), (-1.2, 144.8), (-0.6, 143.7), (0.5, 142.7), (2, 142.2), (3.5, 142.4), (5, 143.5), (6.5, 144.3), (8.6, 144.5))
LOW_WAVE = smooth((-11.4, 137.4), (-9, 137.8), (-7.5, 138.8), (-6, 140), (-5, 139.9))


# scales like on a fish: each one steps down at a wavy line and climbs back up to the next. gives how deep
def scales(b, wave, pitch, count, deep):
    u = b.x - wave(b.y)
    k = np.clip(np.floor(u / pitch), 0, count - 1)
    return deep * np.where(u < 0, 0, np.clip(1 - (u - k * pitch) / pitch, 0, 1))


# half width of the slide at every spot
def flank(b):
    scoop = ramp(0.6, -3.0, flat(b, SCOOP))
    half = np.minimum(13.0 - 1.3 * scoop, 13.0 - scales(b, LOW_WAVE, 4.52, 6, 0.7) * (b.y < -2.5))
    half = half - 1.5 * ramp(2.2, -2.8, flat(b, NOSE))
    half = half - scales(b, BACK_WAVE, 4.58, 7, 0.75)
    half = half - scales(b, HIGH_WAVE, 4.56, 6, 0.65) * ramp(-1.6, 0.4, b.y)
    slant = 13.0 - 0.42 * (b.y - 4.9)
    return np.minimum(np.minimum(half, slant), 11.7 - 1.7 * (b.y - 8.1)).astype(np.float32)


def slide(m):
    b = Block((1, -23, -14), (182.4, 11.2, 14), 0.42)
    az, half = np.abs(b.z), flank(b)
    f = both(flat(b, SLIDE), (az - half) * 0.85, 0.2)
    # the edges at the back and the nose are cut at a slant
    back = b.x - np.interp(b.y, [-11.4, -6, 4, 9.4], [1.8, 3.1, 5.4, 6.9])
    f = both(f, (az - 10.6 - 0.95 * back) * 0.72, 0.1)
    f = both(f, (az - 9.2 - 0.9 * (181.4 - b.x)) * 0.74, 0.2)
    # the round housing under the barrel
    r = np.hypot(np.minimum(b.y + 14.6, 0), b.z)
    f = np.minimum(f, both(r - 7.5, np.maximum(np.maximum(b.x - 181.2, 166 - b.x), b.y + 6), 0.6))
    # the opening on the right and over the top, down to a low edge on the left
    span = both(79.2 - b.x, b.x - 106.9, 0.2)
    f = cut(f, both(both(span, -4.6 - b.y, 5), -b.z), 0.12)
    f = cut(f, both(span, 9.2 - b.y), 0.12)
    # a scooped relief behind it
    f = cut(f, np.maximum(np.hypot((b.x - 80) / 5.8, (b.y - 8) / 6.4) - 1 + 0.3 * np.clip(11.2 - b.z, 0, None), 4 - b.z) * 3, 0.2)
    # the long slot for the claw
    slot = np.where(b.x < 48.9, np.hypot(b.x - 48.9, b.y + 0.5) - 2.35, np.abs(b.y + 0.5) - 2.35)
    f = cut(f, np.maximum(np.maximum(slot, b.x - 80), 9.6 - b.z), 0.08)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 8.8, np.abs(b.x - 105) - 60), np.maximum(b.y - 6.4, -20 - b.y)), 0.2)
    f = cut(f, np.maximum(r - 7.5, 150 - b.x), 0.2)
    f = cut(f, np.maximum(np.hypot(b.y + 15.2, b.z) - 5.2, 160 - b.x), 0.15)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 8.2) - 0.9, np.abs(b.y + 11.6) - 2.6), np.abs(b.x - 88) - 82))
    # the bed for the optic and the slots that hold the sights
    f = cut(f, both(np.abs(b.x - 45.5) - 25.2, 7.2 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 13.6) - 4.2 + 0.4 * (b.y - 7.4), 7.4 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 175.4) - 3.6 + 0.6 * (b.y - 9.1), 9.1 - b.y), 0.05)
    # a half moon on the left bottom edge
    moon = np.hypot(b.x - 140.2, b.y + 15.8) - 6.8
    f = cut(f, np.maximum(moon, b.z + 11.9), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 91.6, b.y + 11.2) - 2.4, b.z + 10.6), 0.1)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 7, np.abs(b.y + 1.6) - 8.4, 1.6)) - 0.16, back - 0.7), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y + 1, b.z) - 1.7, back - 1.0), 0.15)
    m["receiver"].append(skin(b, f, 84000))


# the claw on the right side of the slide
def claw(m):
    b = Block((47, -3.2, 8), (80.2, 2.2, 13.4), 0.22)
    d = np.where(b.x < 49.6, np.hypot(b.x - 49.6, b.y + 0.5) - 2.12, np.abs(b.y + 0.5) - 2.12)
    top = np.interp(b.x, [56, 62, 76, 76.4, 79], [12.6, 11.6, 11.6, 11.2, 10.8])
    f = both(both(d, b.x - 79.3, 0.1), np.maximum(b.z - top, 9 - b.z), 0.2)
    m["hard"].append(skin(b, f, 7000))


def barrel(m):
    b = Block((78.4, -12, -12), (107.6, 10.4, 12.4), 0.3)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening
    f = both(both(both(np.abs(b.x - 93.1) - 13.6, -4.5 - b.y, 5), b.y - 9.5, 0.4), np.maximum(az - 11.4, (az * 0.75 + b.y * 0.66) - 12.6), 0.3)
    m["steel"].append(skin(b, both(f, 6 - b.y - 99 * (b.z > 0), 0.1), 12000))
    m["steel"].append(lathe([(181.0, 4.5), (182.0, 5.1), (182.5, 5.7), (182.3, 6.5), (181.6, 7.0), (176, 7.0), (175.6, 6.7), (148, 6.7)]))
    m["bore"].append(lathe([(150, 0), (150, 4.5), (181.0, 4.5)]))
    # the end of the spring rod
    b = Block((174, -21.4, -6), (183, -9, 6), 0.22)
    r = np.hypot(b.y + 15.2, b.z)
    f = both(r - 4.6, np.maximum(b.x - 181.9, 175 - b.x), 0.5)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 2.4, 181.2 - b.x), 0.2), 6000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((19.6, 6, -12.6), (71.6, 11.2, 12.6), 0.26)
    az = np.abs(b.z)
    wide = np.minimum(13.0 - 0.42 * (b.y - 4.9), 11.7 - 1.7 * (b.y - 8.1))
    f = both(both(np.abs(b.x - 45.5) - 25.16, np.maximum(b.y - 10.55, 7.0 - b.y), 0.1), (az - wide) * 0.72, 0.2)
    # two screws near the edges, down in their pockets
    side = az - 7.6
    r = np.hypot(b.x - 38.9, side)
    f = cut(f, np.maximum(r - 3.0 - 0.6 * np.clip(b.y - 8.8, 0, None), 8.7 - b.y), 0.12)
    m["hard"].append(skin(b, f, 12000))
    head = both(r - 2.6, np.maximum(b.y - 9.7, 8.5 - b.y), 0.7)
    head = cut(head, np.maximum(r - 1.2 - 0.2 * np.cos(6 * np.arctan2(side, b.x - 38.9)), 8.9 - b.y), 0.05)
    m["screws"].append(skin(b, head, 5000))


def rear(m):
    b = Block((5.4, 6.4, -11.6), (19, 16.4, 11.6), 0.22)
    az = np.abs(b.z)
    f = both(flat(b, dots("6.9,9.4 7.6,15.2 8.2,15.6 15.4,15.0 15.9,14.2 16.7,10.4 16.7,9.4")), (az - 10.2 + 0.18 * (b.y - 9.4)) * 0.95, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 13.6) - 4.17 + 0.4 * (b.y - 7.4), np.maximum(np.maximum(7.4 - b.y, b.y - 9.6), az - 11.0), 0.05))
    f = np.minimum(f, both(flat(b, dots("11.4,9 12.3,11.3 16.0,11.3 16.8,9")), az - 10.8, 0.1))
    # the notch, and fine lines across the back
    f = cut(f, np.maximum(az - 1.75, 12.5 - b.y), 0.08)
    back = b.x - 6.9 - 0.12 * (b.y - 9.4)
    f = cut(f, both(np.abs((b.y / 0.7) % 1 - 0.5) * 0.7 - 0.16, back - 0.22) + 9 * ((b.y < 9.8) | (b.y > 15)), 0.03)
    dot = np.hypot(b.y - 12.9, az - 5.0)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.2, back - 0.5), 0.05), 18000))
    m["bead"].append(skin(b, both(dot - 1.15, np.abs(back - 0.35) - 0.3, 0.1), 2400))


def front(m):
    b = Block((168.6, 8.4, -7.6), (180.2, 15.4, 7.6), 0.18)
    az = np.abs(b.z)
    f = both(flat(b, dots("169.4,10.4 170.3,14.0 170.7,14.4 177.2,14.2 178.3,13.7 179.3,10.4")), az - 2.1 + 0.2 * np.clip(b.y - 12, 0, None), 0.25)
    f = np.minimum(f, both(np.abs(b.x - 175.4) - 3.57 + 0.6 * (b.y - 9.1), np.maximum(np.maximum(9.1 - b.y, b.y - 10.7), az - 6.8), 0.05))
    dot, face = np.hypot(b.y - 12.6, b.z), b.x - 169.4 - 0.25 * (b.y - 10.4)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.25, face - 0.5), 0.05), 9000))
    m["bead"].append(skin(b, both(dot - 1.2, np.abs(face - 0.32) - 0.3, 0.1), 1500))


# ---- frame ----
TAIL = np.vstack([dots("1.7,-11.7 0.3,-16.6 0,-19 0.9,-20.4 2.5,-20.8 5,-20.8"), line("8.5,-21.8 12,-23.6 15,-26.3 17.3,-29.5 18.5,-32.5 19,-35.4", 20)])
HEEL = line("19.0,-36.6 18.9,-41 17.8,-44 15,-50 11,-57.5 6.5,-67 3,-76 0,-85 -2.5,-94 -4.3,-102 -5,-107.8", 60)
FRONT_LINE = line("48.6,-117 48.4,-115 47.4,-110.6 47.8,-103 49.5,-95 52,-86 55,-77 58,-69 61,-62", 50)
FRAME = np.vstack([TAIL, HEEL, dots("-5.1,-118.4 49.3,-121.6"), FRONT_LINE, line("62.5,-59.6 65,-57.4 70,-56.3 75,-56.8 80,-58.2 85,-59.2 90,-59.6", 30),
                   line("106,-59.6 110,-58.2 113.5,-55 115.5,-51 117.5,-45.5 120.7,-35.8 123,-31.7 126,-29.4 129,-28.6 133,-29", 50),
                   dots("142.1,-29 142.3,-26 146.0,-26 145.8,-29 152.2,-29 152.4,-26 155.7,-26 155.5,-29 161.9,-29 162.1,-26 165.4,-26 165.2,-29 171,-29 172.8,-28 173.8,-26 174.5,-21 175.5,-20.6 176.7,-14 176.8,-11.7")])
WINDOW = np.vstack([line("69,-45.6 68.9,-42 70,-38.5 72,-35 75,-32.2 79,-31", 24), line("107,-30.8 111,-32.4 114,-36 115.7,-40 116,-43.4 115,-48 113,-53 110,-56 105.5,-57.1", 40), line("85,-57.1 79,-56 74,-53.5 70.5,-49.5", 16)])
# the black piece under the tail
TANG = np.vstack([line("-2,-15.9 0.5,-16.6 10,-19.4 19,-24.6 25,-28.2 28,-31.7 29.2,-35.4 28.8,-39.9", 40), dots("18.4,-33.7 10,-36 -2,-30")])
# the rubbery insert around the back of the grip, and the one in front
PALM = np.vstack([dots("10,-28.8 18.4,-33.7 28.8,-39.9"), line("33,-43.5 36.5,-48.5 39,-54.5 40.2,-61 40,-67 38.5,-73 35.5,-79 31,-84 26,-87.5 20,-90 14.5,-92.5 10,-96 6.5,-101 4,-109", 70), dots("-10,-107.6 -10,-28.8")])
CHEEK = np.vstack([dots("66,-63.6 61,-62.4"), line("56.4,-61.3 53.2,-62.4 51.6,-65 51.2,-70 49.5,-77 47,-83 43,-88 37.5,-93.5 35,-97 34.2,-101 35.2,-105 38,-108.5 43,-110.5 47.5,-111", 60), dots("60,-111")])
FOOT = smooth((-5, -112.9), (10, -114.5), (30, -116.1), (49, -117.1))
RIM = smooth((-107, -3.4), (-88, 1.0), (-73, 6.0), (-58, 12.8), (-50, 17.0), (-44, 19.8), (-36, 20.8))
BACK = smooth((-107.8, -5), (-102, -4.3), (-94, -2.5), (-85, 0), (-76, 3), (-67, 6.5), (-57.5, 11), (-50, 15), (-44, 17.8), (-36, 19))
FACE = smooth((-117, 48.6), (-110.6, 47.4), (-103, 47.8), (-95, 49.5), (-86, 52), (-77, 55), (-69, 58), (-62, 61), (-55, 65))
RAIL = dots("129,-23 138,-19.7 190,-19.7 190,-34 134.8,-34 134.6,-26")
RAIL_Y, RAIL_Z = [-29, -28.4, -26, -23.5, -23.0, -20.9, -20.3], [7.6, 7.9, 8.1, 10.6, 10.6, 8.2, 8.2]

# thin lines around the smooth panels on its sides
PANELS = [rounded(dots("17.8,-13.6 51.4,-13.6 48.6,-21.8 17,-18.1"), 1.4), rounded(dots("135.8,-13.7 165.2,-13.7 163.6,-19.2 134.6,-19.2"), 1.6)]
RIGHT = [rounded(dots("76.2,-13.6 89,-13.6 86.6,-17.6 87.4,-21.6 74.9,-21.6"), 1.2), np.vstack([rounded(dots("93,-19 91,-13.7 126,-13.7 123.4,-20.8 110.6,-20.8"), 1.2)[4:], line("109.4,-20.2 107,-19.4 104.6,-20.2", 8), dots("103.4,-20.8 94.4,-21 93.2,-20.2")])]
LEFT = [rounded(dots("73.8,-13.6 90,-13.6 90,-21.8 72.6,-21.8"), 1.2), rounded(dots("100,-13.7 126,-13.7 123.4,-21 100,-21"), 1.2)]
# the flat pad on the left that the levers lie on
PAD = rounded(dots("80.6,-10 81.6,-14 80.2,-20.6 82.2,-26.7 107.2,-26.4 107.2,-10"), 0.6)
CATCH = rounded(dots("58.2,-10 57.3,-13 56.0,-19.6 57.8,-21.3 66.6,-21.3 68.6,-20 71.4,-10"), 1.0)


# one over the grip, zero at the thin loop around the trigger
def palm_side(b):
    return ramp(0.5, 8.5, flat(b, WINDOW)) * ramp(96, 86, b.x)


# half width of the frame without the black inserts
def sides(b):
    upper = 14.0 - 1.5 * ramp(-22.2, -26.0, b.y + 0.05 * (np.clip(b.x, 25, 125) - 72))
    dust = ramp(-2.4, 2.4, (b.x - 126.5 - 0.31 * (b.y + 18)))
    upper = upper - 1.7 * dust - 1.4 * ramp(-1.8, 1.8, (b.x - 168.6 - 0.45 * (b.y + 16)))
    grip = np.interp(b.y, [-118, -112, -100, -84, -60, -34], [15.0, 14.3, 13.9, 13.9, 13.6, 12.7])
    hand = palm_side(b)
    low = ramp(-26, -36, b.y)
    half = upper * (1 - low) + low * (grip * hand + 5.6 * (1 - hand))
    # a shallow place for the finger with a crease above and one below
    top, floor = np.interp(b.x, [36, 50, 68, 76], [-27.6, -28.2, -29.8, -30.4]), np.interp(b.x, [38, 50, 62, 70], [-40, -43.2, -47.4, -49])
    dip = np.minimum(ramp(0.4, -1.6, b.y - top), ramp(-0.4, 3.0, b.y - floor)) * ramp(34, 48, b.x) * ramp(63, 48, b.x)
    return (half - 0.8 * dip * hand).astype(np.float32)


def shell(b, swell=0.0):
    d, side = flat(b, FRAME), np.abs(b.z)
    hand = palm_side(b)
    half = sides(b) + swell
    grip = ramp(-24, -40, b.y) * hand
    back, face = b.x - BACK(b.y), FACE(b.y) - b.x
    into = np.minimum(back * 0.8, face) * grip - d * (1 - grip)
    wall = (side - half + half * (0.05 + 0.5 * grip) * round_off(into / (1.0 + 11.0 * grip))) * 0.86
    f = both(d, wall, 0.6)
    # the slim front end that a light clamps on
    slim = np.interp(b.y, RAIL_Y, RAIL_Z)
    f = cut(f, both(flat(b, RAIL), (slim - side) * 0.75, 0.1), 0.4)
    f = cut(f, flat(b, WINDOW), 1.8)
    # the tail narrows toward its tip
    return both(f, np.hypot(np.maximum(9 - b.x, 0) * 0.9 * (b.y > -40), b.z) - 14.05 - 9 * (b.y < -40), 1.5)


# the palm insert is fuller than the metal it sits in
def palm_shape(b):
    full = 1.7 * np.exp(-((b.y + 70) / 22) ** 2 - ((b.x - 20) / 16) ** 2)
    return shell(b, full + 0.25)


# the button that lets the magazine go, a round head with a little tail
DROP = curve(dots("55.6,-49.8 56,-48.8 57.8,-48.9 60,-48.5 62.6,-47.8 66,-48.3 68.5,-51 68.6,-53.4 67,-56 64.5,-56.8 61.5,-55.4 59.2,-52.2 57.8,-51 56,-50.8"), 60)


def frame(m):
    b = Block((-6.4, -119, -16), (177.6, -10, 16), 0.42)
    f = whole = shell(b)
    side = np.abs(b.z)
    tang, palm, cheek = flat(b, TANG), flat(b, PALM), flat(b, CHEEK)
    deep = -f - 1.5
    f = np.maximum(f, -np.maximum(np.minimum(np.minimum(tang, palm), cheek), deep))
    # panel lines, on both sides or just one
    for shapes, w in ((PANELS, 0), (RIGHT, 1), (LEFT, -1)):
        for p in shapes:
            keep = np.maximum(-flat(b, PAD), -9) if w < 0 else -9
            f = cut(f, np.maximum(np.maximum(both(np.abs(flat(b, p)) - 0.26, 10 - (side if w == 0 else b.z * w)), sides(b) - 0.42 - side), keep + 0.4), 0.03)
    # the pad on the left, and the raised lip around the catch on both sides
    f = np.minimum(f, both(np.maximum(flat(b, PAD), b.y + 11.8), np.maximum(b.z + 9, -14.5 - b.z), 0.4))
    catch = flat(b, CATCH)
    f = np.minimum(f, both(np.maximum(catch - 1.3, b.y + 11.8), np.maximum(side - 14.5, 9 - side), 0.7))
    f = cut(f, np.maximum(np.abs(catch) - 0.2, 14.1 - side), 0.05)
    f = cut(f, np.maximum(flat(b, dots("58.3,-9 58,-19.8 67.4,-19.8 71,-9")), 11.4 - side), 0.15)
    # low blocks that reach up inside the slide at both ends, so no light comes through the seam
    for x, wide in ((10, 9.4), (170, 10.4)):
        f = np.minimum(f, both(np.abs(b.x - x) - 3, np.maximum(side - wide, np.maximum(b.y + 10.7, -14 - b.y))))
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 9.3, np.maximum(-15.6 - b.y, np.maximum(13 - b.x, b.x - 166.8)), 0.5), 0.2)
    lean = b.x - 22.8 - 0.29 * (b.y + 113)
    wide = 0.4 * np.clip(-114 - b.y, 0, None)
    f = cut(f, np.maximum(both(both(side - 10.8 - wide, np.abs(lean) - 17.4 - wide, 3), b.y + 42, 0.5), whole + 2.3), 0.4)
    f = cut(f, both(both(side - 4.2, np.abs(b.x - 84) - 9.4, 0.3), np.abs(b.y + 26) - 10), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 14.6, b.z) - 7.9, 160 - b.x), 0.1)
    # rings around the pins, and the pocket for the button
    for x, y, r, w in ((11, -16.4, 1.95, 0), (90, -19.1, 1.85, 1), (107, -22.6, 1.95, 0)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - r, 11 - (b.z * w if w else side)), 0.05)
    drop = flat(b, DROP)
    f = cut(f, np.maximum(drop - 0.35, 11.3 - side), 0.35)
    # one clean edge along the bottom, slightly curved, with a small bevel
    f = bevel(f, (FOOT(b.x) - b.y) * 0.995, 0.6)
    m["receiver"].append(skin(b, f, 88000))
    for w in (1, -1):
        m["studs"] += [pin((11, -16.4, 13.7), 1.65, 0.2, w), pin((107, -22.6, 13.7 if w > 0 else 14.4), 1.65, 0.2, w)]
    m["studs"].append(pin((90, -19.1, 13.9), 1.55, 0.2))


# the smooth black piece under the tail
def tang(m):
    b = Block((-1, -41, -14.4), (30, -14, 14.4), 0.3)
    f = both(shell(b) + 0.05, np.maximum(flat(b, TANG) + 0.05, -shell(b) - 4), 0.3)
    m["poly"].append(skin(b, f, 14000))


# rough skin over a shape, one hand side at a time and each with its own grain
def rough(m, low, high, form, area, plain, count, core=2.6):
    for w in (1, -1):
        lo, hi = (low[0], low[1], 0 if w > 0 else -high[2]), (high[0], high[1], high[2] if w > 0 else 0)
        b = Block(lo, hi, 0.26)
        f = form(b)
        edge = area(b)
        lumps = stipple(b, 0.4, 0.14, 4 + w) * ramp(0, 0.25, -plain(b)) - 0.2
        g = both(both(f - lumps, -f - core), edge, 0.35)
        # drops loose crumbs along the seam
        bits, n = ndimage.label(g < 0)
        g = np.where((bits > 0) & (bits != np.bincount(bits.ravel())[1:].argmax() + 1), 0.3, g)
        m["grip"].append(skin(b, g, count, 0.1))


def cheeks(m):
    rough(m, (33.6, -111.4, 0), (62.4, -60.8, 15.4), shell, lambda b: flat(b, CHEEK) + 0.05, lambda b: flat(b, CHEEK) + 0.5, 32000)


# the insert that comes off, with a smooth rim and a faint ridge toward the back
def backstrap(m):
    def plain(b):
        return np.maximum(np.maximum(flat(b, PALM) + 1.5, 0.45 - np.abs(b.x - RIM(b.y))), -9)
    rough(m, (-6, -109.6, 0), (41, -34.4, 16.8), palm_shape, lambda b: flat(b, PALM) + 0.05, plain, 60000)
    # the foot of the tool that holds it
    b = Block((-5.6, -119.6, -9), (4.6, -110, 9), 0.26)
    f = both(flat(b, dots("-4.6,-112.6 -4.4,-117.4 -3.6,-118 0,-118.7 3.2,-114 3.2,-111 -4,-111")), np.abs(b.z) - 7.4 + 0.5 * np.clip(-1 - b.x, 0, None), 0.6)
    m["poly"].append(skin(b, f, 7000))


# ---- levers, buttons, trigger ----
def controls(m):
    # the ribbed catch on both sides
    b = Block((56.6, -20.6, 9), (71.6, -11, 17), 0.2)
    ribs = 0.3 * np.abs(((b.y + 0.04 * b.x) / 0.75) % 1 - 0.5) * 2
    d = flat(b, dots("60.4,-12.6 58.2,-19.2 58.6,-19.7 66.6,-19.6 67.8,-18.6 69.6,-13.4 69,-12.6"))
    f = both(d, np.maximum(b.z - 15.4 + ribs + 0.9 * ramp(-14.2, -12.6, b.y), 10 - b.z), 0.3)
    top = both(np.abs(b.x - 64.4) - 5.6, np.maximum(np.maximum(b.y + 11.9, -14 - b.y), np.maximum(b.z - 12.6, 10 - b.z)), 0.2)
    p = skin(b, np.minimum(f, top), 11000)
    m["hard"] += [p, mirror(p, 2)]
    # the slide stop and the takedown lever on the left
    b = Block((81, -21.4, -18), (108, -9.6, -12), 0.2)
    out = -b.z
    tab = flat(b, rounded(dots("84.2,-12.4 95.8,-12.4 95.8,-20.6 82.2,-20.4"), [0.8, 0.2, 0.2, 0.8]))
    ribs = 0.35 * np.abs((b.y / 0.85) % 1 - 0.5) * 2
    f = both(tab, np.maximum(out - 16.7 + ribs, 13 - out), 0.25)
    knob = flat(b, rounded(dots("95.4,-12.2 105.8,-12.0 107.0,-15 105.4,-20 95.4,-20.6"), [0.2, 1.5, 3, 3.4, 0.2]))
    f = np.minimum(f, both(knob, np.maximum(out - 17.2 + 0.035 * (b.y + 16.4) ** 2, 13 - out), 0.6))
    f = np.minimum(f, both(np.hypot(b.x - 91.6, b.y + 11.6) - 1.95, np.maximum(out - 13.6, 12.6 - out), 0.2))
    m["hard"].append(skin(b, f, 16000))
    # the magazine button: a screw on the right, a rough oval on the left
    b = Block((54.6, -57.8, 7), (69.6, -46.8, 16), 0.2)
    d = flat(b, DROP)
    base = both(d, np.maximum(b.z - 13.5 - 0.5 * ramp(57, 62, b.x), 8 - b.z), 0.5)
    r = np.hypot(b.x - 62.1, b.y + 51.6)
    f = cut(base, np.maximum(r - 2.05, 13.3 - b.z), 0.15)
    m["hard"].append(skin(b, f, 9000))
    slot = np.abs((b.x - 62.1) * 0.94 + (b.y + 51.6) * 0.34) - 0.35
    m["screws"].append(skin(b, cut(both(r - 1.8, np.maximum(b.z - 13.9, 12 - b.z), 0.3), np.maximum(slot, 13.4 - b.z), 0.05), 4000))
    oval = np.hypot((b.x - 64.2) / 1.15, b.y + 52.3) - 3.5
    f = cut(base, np.maximum(np.abs(oval) - 0.18, 13.3 - b.z), 0.05)
    f = np.maximum(f, np.where(oval < -0.3, b.z - 14.1 + stipple(b, 0.36, 0.17), -9))
    m["hard"].append(mirror(skin(b, f, 11000), 2))


SHOE = np.vstack([dots("76,-29 92.6,-29 92.4,-30.9 90,-33 88.7,-36 88.4,-41"), dots("89,-44.6 90.8,-50.4 92.6,-54.2 92,-54.8 90.4,-54.8 89.4,-54.1"), line("86.4,-50 84,-47 81.2,-45.6", 8), dots("80,-45.5 80.1,-41.8 81,-41.2 80.4,-39.2 78,-38.4 74.4,-37.6 75.3,-36 73.9,-33.2")])
LOOP = np.vstack([dots("88.4,-41 89.6,-40.6 90.4,-41.2 95.4,-49.2 95.4,-50.2 92.4,-53.8 91,-54.4")])
GAPS = [dots("89.6,-42.2 91.5,-45.0 89.9,-45.9"), dots("90.1,-46.9 92.0,-46.0 94.2,-49.7 91.9,-52.6")]


def trigger(m):
    b = Block((73, -55.8, -5), (96.4, -28, 5), 0.2)
    az = np.abs(b.z)
    f = both(flat(b, SHOE), az - 3.7, 0.35)
    # a sunk shape and two pins on its sides
    for d in (flat(b, rounded(dots("81.4,-36.2 86.4,-36.2 86,-38 86.4,-39.6 83,-39.8"), 0.5)), np.hypot(b.x - 85, b.y - -33) - 1.1, np.hypot(b.x - 83, b.y + 40.8) - 1.0):
        f = cut(f, np.maximum(np.abs(d) - 0.28, 3.1 - az), 0.05)
    m["trigger"].append(skin(b, f, 15000))
    # the little frame in front of it
    f = both(flat(b, LOOP), az - 1.5, 0.3)
    for g in GAPS:
        f = cut(f, flat(b, g), 0.2)
    m["trigger"].append(skin(b, f, 6000))
    # the stop at the back of the guard
    b = Block((68.6, -44, -3), (73, -35.4, 3), 0.2)
    m["hard"].append(skin(b, both(flat(b, dots("70.8,-36.1 72.3,-36.3 70.9,-42.6 69.8,-43.3 69.2,-42.8")), np.abs(b.z) - 2.2, 0.3), 3000))


# ---- magazine ----
def magazine(m):
    b = Block((2, -120, -11.4), (58, -46, 11.4), 0.36)
    lean = b.x - 22.8 - 0.29 * (b.y + 113)
    f = both(both(np.abs(lean) - 16.8, np.abs(b.z) - 10.2, 4), np.maximum(b.y + 50 - 0.2 * lean, -119 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    # the thick floor
    b = Block((2.8, -125.6, -16), (52, -113.6, 16), 0.24)
    side = np.abs(b.z)
    out = 13.2 + 1.2 * np.clip((-117 - b.y) / 4, 0, 1)
    f = both(flat(b, dots("5.2,-115.4 4.4,-117.4 3.5,-120.2 4.6,-121.1 49.6,-124.7 51,-124.4 51.1,-123.2 49.6,-118.2 48.6,-116.5 32,-116.1 29,-115.5 25.6,-115.0 22,-115.2")), side - out, 0.5)
    f = both(f, np.hypot(np.clip(b.x - 38, 0, None), np.clip(side - 3.4, 0, None)) - 12.2 - 0.6 * np.clip(-117 - b.y, 0, 5) * 0.4, 0.4)
    f = cut(f, both(np.abs(b.x - 7.2) - 0.18, out - 0.35 - side), 0.05)
    m["magazine"].append(skin(b, f, 18000))


FILES = {"body": [slide, claw, barrel, frame, tang, cheeks, controls, trigger], "mag": [magazine], "backstrap": [backstrap], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("mp9metal", FILES, sys.argv[1], sys.argv[2:])
