# a walther pdp full size 4.5, traced off the maker's photos of both sides. x runs from the tip of the tail to the muzzle, y up with zero
# at the middle of the barrel, z toward the right hand side. millimetres. use: python pdp.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe, round_off
from plain import mirror, skin
from solid import Block, bevel, both, curve, cut, ramp, rounded
from staccatop import build, flat, pin
from stock import smooth

line = lambda text, n: curve(dots(text), n, closed=False)

# ---- slide ----
SLIDE = dots("3.4,-14.1 3.6,0 5.2,5.5 7.9,10.7 200.2,10.7 201,9.8 201,-14.1")
# places where its sides are milled lower: the long middle, the nose and the slanted cuts
MIDDLE = np.vstack([dots("61.6,16 60.4,5"), line("61.6,1 63.4,-4 64.6,-6.6 66.6,-7.7", 14), dots("139.5,-7.7"), line("142.4,-7 144,-5 144.4,-2", 10), dots("144.4,16")])
NOSE = np.vstack([dots("188.6,16 187.4,5"), line("188.2,0 190,-4 192.4,-6.8 195.4,-7.8", 16), dots("212,-7.8 212,16")])
CUT = np.vstack([line("20.1,-7.9 24.4,0.4 26.8,5.5 28.2,10.8", 14), dots("34.6,10.8 32.4,6 31.2,3 28.4,-3.4 25.8,-7.9")])


def milled(b):
    d = np.minimum(flat(b, MIDDLE), flat(b, NOSE))
    for x in (0, 10.2, 20.4, 127.9, 138.1, 148.3):
        d = np.minimum(d, flat(b, CUT + [x, 0]))
    return d


# half width of the slide at every spot
def flank(b):
    lip = np.interp(b.x, [8, 19.6, 21], [8.3, 5.2, 5.0])
    slant = 14.2 - 0.5 * np.clip(b.y - lip, 0, None)
    slab = slant + 0.35 * ramp(-12.1, -12.4, b.y)
    return np.minimum(slab, 12.2 - 1.2 * (b.y - 9.6)).astype(np.float32)


def slide(m):
    b = Block((2, -15, -15), (202, 11.6, 15), 0.42)
    az, d = np.abs(b.z), milled(b)
    f = both(flat(b, SLIDE), (az - flank(b)) * 0.85, 0.15)
    f = cut(f, np.maximum(d, 12.2 - az), 0.1)
    # the edges at the back and the front are cut at a slant
    back = b.x - np.interp(b.y, [-14, 0, 5.5, 10.7], [3.4, 3.6, 5.2, 7.9])
    f = both(f, (az - 12.6 - 0.9 * back) * 0.74, 0.08)
    f = both(f, (az - 11.4 - 0.9 * (201 - b.x)) * 0.74, 0.08)
    # the opening on the right and over the top, down to a slanted edge on the left
    span = both(88.0 - b.x, b.x - 118.2, 0.3)
    f = cut(f, both(both(span, -4.0 - b.y, 1.2), -b.z), 0.12)
    f = cut(f, flat(b, dots("84,10.8 88,8.6 96,5 100,3.9 113,3.9 117,5 118.2,6.6 118.2,20 84,20")) + 0 * b.z, 0.1)
    # a scooped relief at its front corner
    f = cut(f, both(np.hypot((b.x - 113.4) / 8.4, (b.y - 5) / 9.0) * 7 - 7, 11.2 + 0.25 * np.abs(b.x - 118) - b.z, 0.3), 0.15)
    # the slot for the claw
    slot = np.where(b.x < 59.2, np.hypot(b.x - 59.2, b.y + 1.5) - 2.6, np.abs(b.y + 1.5) - 2.6)
    f = cut(f, np.maximum(np.maximum(slot, b.x - 89), 9.8 - b.z), 0.08)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 9.2, np.abs(b.x - 113) - 66), np.maximum(b.y - 3.6, -20 - b.y)), 0.2)
    f = cut(f, np.maximum(np.maximum(az - 9.2, np.abs(b.x - 103) - 15), b.y - 9), 0.2)
    f = cut(f, np.maximum(r - 7.7, 170 - b.x), 0.2)
    f = cut(f, both(both(az - 6.6, -30 - b.y), np.maximum(b.y + 9.4, 150 - b.x), 1.5), 0.15)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 9) - 0.9, np.abs(b.y + 13.4) - 2.6), np.abs(b.x - 100) - 94))
    # the bed for the optic, and the slot that holds the front sight
    f = cut(f, both(np.abs(b.x - 47.6) - 25.6, 4.4 - b.y), 0.05)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 191.9) - 3.7, az - 1.7), 9 - b.y), 0.05)
    # the step the rear sight sits on
    f = cut(f, both(b.x - 19.6, 10.15 - b.y), 0.05)
    # a notch on the left over the takedown catch
    f = cut(f, both(both(np.abs(b.x - 106.6) - 4.7, b.y + 12.6), b.z + 10.6), 0.1)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 7.2, np.abs(b.y + 2.6) - 8.6, 1.4)) - 0.16, back - 0.7), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y + 1, b.z) - 1.8, back - 1.0), 0.15)
    m["receiver"].append(skin(b, f, 90000))


# the claw on the right side of the slide
def claw(m):
    b = Block((58, -4.6, 9), (89, 1.8, 14), 0.22)
    # it follows the flat it lies in and slopes in at the end
    top = np.where(b.x < 63.2 - 0.36 * b.y, 14.1, 12.1) - 0.16 * np.clip(b.x - 80.6 - 0.28 * b.y, 0, None)
    d = both(np.hypot(np.maximum(63 - b.x, 0) * 0.55, b.y + 1.5) - 2.4, np.abs(b.y + 1.5) - 2.4)
    f = both(both(d, np.maximum(b.x - 88.1, 60.2 - b.x), 0.1), np.maximum(b.z - top, 9.4 - b.z), 0.12)
    m["hard"].append(skin(b, f, 7000))


def barrel(m):
    b = Block((87.2, -14, -13), (119, 10.6, 13), 0.3)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening
    f = both(np.maximum(np.abs(b.x - 103.1) - 14.9, both(b.y - 9.6, -4.1 - b.y)), np.maximum(az - 11.6, (az * 0.72 + b.y * 0.69) - 12.1), 0.15)
    m["steel"].append(skin(b, both(f, 3.8 - b.y - 99 * (b.z > 0), 0.1), 12000))
    m["steel"].append(lathe([(202.0, 4.5), (203.0, 5.1), (203.2, 5.7), (203.0, 6.6), (202, 7.3), (196, 7.3), (195.4, 6.9), (168, 6.9)]))
    m["bore"].append(lathe([(170, 0), (170, 4.5), (202.0, 4.5)]))
    # the end of the spring rod
    b = Block((193, -22.4, -7), (202.4, -8.6, 7), 0.22)
    r = np.hypot(b.y + 15.4, b.z)
    f = both(r - 5.2, np.maximum(b.x - 201.7, 194 - b.x), 0.4)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 2.6, 200.8 - b.x), 0.2), 6000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((21.6, 3.8, -15), (73.8, 11.4, 15), 0.26)
    az, d = np.abs(b.z), milled(b)
    f = both(both(np.abs(b.x - 47.6) - 25.56, np.maximum(b.y - 10.7, 5.2 - b.y), 0.05), (az - flank(b)) * 0.85, 0.15)
    f = cut(f, np.maximum(d, 12.2 - az), 0.1)
    # its middle reaches into the slide so no light comes through the seam
    f = np.minimum(f, both(np.abs(b.x - 47.6) - 25.5, np.maximum(np.maximum(az - 11.4, b.y - 7), 4.2 - b.y)))
    # two screws near the edges, down in their pockets
    side = az - 9.4
    r = np.hypot(b.x - 51.2, side)
    f = cut(f, np.maximum(r - 3.2, 8.4 - b.y), 0.12)
    m["receiver"].append(skin(b, f, 26000))
    head = both(r - 2.9, np.maximum(b.y - 10.1, 8 - b.y), 0.6)
    head = cut(head, np.maximum(r - 1.3 - 0.2 * np.cos(6 * np.arctan2(side, b.x - 51.2)), 9.0 - b.y), 0.05)
    m["screws"].append(skin(b, head, 5000))


def rear(m):
    b = Block((6.2, 9.4, -12.4), (21.6, 17, 12.4), 0.22)
    az = np.abs(b.z)
    f = both(flat(b, dots("8.6,10.2 8.4,11.4 7.2,11.8 8.1,15.6 8.6,15.9 18.3,16.0 18.8,15.4 20.2,11.2 20.2,10.2")), (az - 11.2 + 0.14 * (b.y - 11)) * 0.95, 0.2)
    # the wings stand up around a sunk middle
    f = cut(f, np.maximum(az - 1.8, 12.9 - b.y), 0.08)
    f = cut(f, both(both(az - 6.6, 14.2 - b.y, 0.4), 10.4 - b.x), 0.1)
    # the screws it's set with, only on the right
    f = cut(f, np.maximum(np.hypot(b.x - 11.1, b.y - 13.4) - 1.5, 10 - b.z), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 15.3, b.y - 12.2) - 1.6, 10 - b.z), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 13.9, b.y - 14.4) - 0.45, 10.4 - az), 0.05)
    # small ones on the left
    f = cut(f, np.maximum(np.minimum(np.hypot(b.x - 10.9, b.y - 13.5), np.hypot(b.x - 15.1, b.y - 12.2)) - 0.7, b.z + 10), 0.05)
    back = b.x - 7.2 - 0.24 * (b.y - 11.8)
    dot = np.hypot(b.y - 13.4, az - 4.9)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.1, back - 0.5), 0.05), 20000))
    m["bead"].append(skin(b, both(dot - 1.05, np.abs(back - 0.35) - 0.3, 0.1), 2400))
    for x, y in ((11.1, 13.4), (15.3, 12.2)):
        r = np.hypot(b.x - x, b.y - y)
        m["screws"].append(skin(b, cut(both(r - 1.4, np.abs(b.z - 9.9) - 0.5, 0.1), np.maximum(r - 0.7, 9.9 - b.z), 0.05), 1500))


def front(m):
    b = Block((187, 8.8, -3), (197, 15.8, 3), 0.16)
    az = np.abs(b.z)
    f = both(flat(b, dots("188.1,10.7 189,15.1 192.4,15.1 193,14.6 195.7,10.7")), az - 2.0, 0.15)
    f = np.minimum(f, both(np.abs(b.x - 191.9) - 3.6, np.maximum(np.maximum(9.1 - b.y, b.y - 11), az - 1.6), 0.05))
    dot, face = np.hypot(b.y - 13.1, b.z), b.x - 188.1 - 0.2 * (b.y - 10.7)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.25, face - 0.5), 0.05), 9000))
    m["bead"].append(skin(b, both(dot - 1.2, np.abs(face - 0.32) - 0.3, 0.1), 1500))


# ---- frame ----
FRAME = np.vstack([dots("4.6,-14.3 3,-16 1.5,-19.5 0.3,-21 0,-23 0.7,-25.3 3,-26.2 8,-26.3"), line("12,-26.6 17,-28.1 21,-31 24,-35.5 25.6,-40 25.6,-44 23,-53 18.5,-61 14,-70 10,-80 7.8,-90 6.4,-100 5.9,-109.6", 60),
                   dots("5.2,-111 4.1,-131.6 59.6,-131.6"), line("57.1,-125 55.5,-120 55,-115 55.5,-110 57.5,-100 60,-90 63,-80 66.4,-71 69.4,-64.4", 40), line("70.2,-62 72,-60.2 75.5,-59.3 83,-59.3 88,-60.2 93,-61.4 98,-62", 24),
                   dots("127.8,-62.3 130.3,-61.6 131.3,-59.6"), line("130.6,-54 129.8,-47 130,-41 131.2,-36.4 133.2,-33 137,-30.9", 24),
                   dots("154.9,-30.8 155,-27.5 159.9,-27.5 159.8,-30.8 165.1,-30.8 165.2,-27.5 170.1,-27.5 170,-30.8 175.3,-30.8 175.4,-27.5 180.3,-27.5 180.2,-30.8 185.5,-30.8 185.6,-27.5 190.5,-27.5 190.4,-30.8 198.6,-30.8 201,-28.6 200.6,-14.3")])
WINDOW = np.vstack([line("80.2,-46 80,-42 80.8,-37.4 83.4,-33.4 87.4,-31", 20), line("119,-30.6 122.6,-31.6 125,-34.4 126.1,-39 126.2,-46 125.6,-53 124.2,-56.4 121,-57.6", 24), line("103,-57.7 95,-57.4 88,-55.4 83.4,-52.6 81,-49.6", 14)])
# the bottom edge of the grip
FOOT = smooth((4, -127.5), (14, -127.3), (40, -126.9), (58, -126.0))
BACK = smooth((-127, 4.3), (-109.6, 5.9), (-100, 6.4), (-90, 7.8), (-80, 10), (-70, 14), (-61, 18.5), (-53, 23), (-44, 25.6), (-36, 24.4))
FACE = smooth((-125.4, 57.2), (-115, 55), (-110, 55.5), (-100, 57.5), (-90, 60), (-80, 63), (-71, 66.4), (-64.4, 69.4), (-55, 74))
# the insert around the back of the grip
STRAP = np.vstack([dots("29,-42.6"), line("30.3,-44.4 29.6,-49 27,-56.6 24.2,-66.4 20.6,-79.6 17.4,-92 15.2,-103.6 14.0,-109", 30), dots("13.8,-113.4 14.2,-115.6 14.2,-124.6 10,-136 -4,-136 -4,-42.6")])
# where the pips are on the sides, and the band of ribs on the front
SKIN = np.vstack([dots("-10,-43 30,-43 42,-43 47,-31 76,-30.7"), line("76,-34 74.2,-38.6 71,-41.8 63.4,-44 60.8,-46.6 60.2,-50", 14), dots("60.4,-59.6 65.6,-62.8 47.4,-115.6 -10,-115.6")])
RIBS = np.vstack([dots("68.2,-63.2 78,-63.2 62,-115 52.8,-115"), line("54.4,-108 59,-91 63.6,-76", 12)])
RAIL = dots("143,-27.5 146.4,-20.2 214,-20.2 214,-40 144.6,-40 144.2,-28")
RAIL_Y, RAIL_Z = [-30.8, -30.2, -27.4, -26.8, -26.2, -23.6, -20.6], [7.4, 7.9, 10.6, 10.6, 10.2, 8.2, 8.2]
SINK = dots("14.4,-16.2 15,-19 33,-24.9 77,-24.9 78.6,-22.4 104,-22.4 104,-16.2")
HOLLOW = rounded(dots("42.8,-43.6 47.4,-30.6 76.6,-30.2 76.4,-34 74.8,-39 79,-46 74,-57.2 61.4,-57.2 59.8,-50 60.4,-46"), 1.0)


# one over the grip, zero at the thin loop around the trigger
def palm_side(b):
    rise = np.clip(flat(b, WINDOW) / np.interp(b.y, [-50, -41], [8.5, 4.5]), 0, 1)
    return (np.sin(rise * np.pi / 2) * ramp(98, 80, b.x)).astype(np.float32)


# half width of the frame
def sides(b):
    grip = np.interp(b.y, [-128, -122, -116, -95, -70, -45, -32], [16.4, 15.0, 14.4, 14.8, 14.6, 13.8, 13.6])
    # three soft swells for the fingers
    grip = grip + 0.45 * np.cos((b.y + 53 + 0.12 * (b.x - 40)) * 2 * np.pi / 24.5) * ramp(-120, -108, b.y) * ramp(-34, -46, b.y)
    hand = palm_side(b)
    upper = 14.8 - 0.9 * ramp(0.4, -0.6, 157 - b.x + 0.7 * (b.y + 17))
    low = ramp(-26.4, -32, b.y)
    return (upper * (1 - low) + low * (grip * hand + 5.4 * (1 - hand))).astype(np.float32)


def shell(b):
    d, side = flat(b, FRAME), np.abs(b.z)
    hand = palm_side(b)
    half = sides(b)
    grip = ramp(-24, -42, b.y) * hand
    into = np.minimum((b.x - BACK(b.y)) * 0.8, FACE(b.y) - b.x) * grip - d * (1 - grip)
    foot = ramp(-108, -120, b.y)
    wall = (side - half + half * (0.05 + (0.46 - 0.16 * foot) * grip) * round_off(into / (1.0 + 10.0 * grip))) * 0.86
    f = both(d, wall, 0.6)
    # the slim front end that a light clamps on
    f = cut(f, both(flat(b, RAIL), (np.interp(b.y, RAIL_Y, RAIL_Z) - side) * 0.75, 0.1), 0.1)
    f = cut(f, flat(b, WINDOW), 1.6)
    return both(f, np.hypot(np.maximum(10 - b.x, 0) * 0.9 * (b.y > -45), b.z) - 14.85 - 9 * (b.y < -45), 1.5)


# six sided field of little points. how high each spot is
def pips(b, tall, across=2.45):
    u, v = b.x, b.y
    rise = across * 0.866 / 2
    best = 0
    for shift in (0, 1):
        cu = (u + shift * across / 2) / across
        cv = (v + shift * rise) / (2 * rise)
        r = np.hypot((cu - np.round(cu)) * across, (cv - np.round(cv)) * 2 * rise)
        best = np.maximum(best, 1 - r / (across * 0.56))
    return tall * np.clip(best * 1.35, 0, 1)


def frame(m):
    b = Block((-1, -128.6, -17.4), (202, -12, 17.4), 0.42)
    f = whole = shell(b)
    side, half = np.abs(b.z), sides(b)
    # long sunk fields: the triangle at the back and a stepped one in front of the catch
    f = cut(f, np.maximum(flat(b, SINK), half - 1.0 - side), 0.1)
    f = cut(f, np.maximum(flat(b, dots("112,-14.8 153.6,-14.8 151.2,-19 145.6,-19 143.8,-21.9 112,-21.9")), half - 0.5 - side), 0.1)
    for x in (156.6, 158.2):
        f = cut(f, np.maximum(np.maximum(np.abs(b.x - x - 0.75 * (b.y + 16.6)) - 0.5, np.abs(b.y + 17) - 2.6), half - 0.6 - side), 0.05)
    # the smooth hollow around the button, shallow
    f = cut(f, np.maximum(flat(b, HOLLOW) + 0.3, 13.2 - side) + 9 * (flat(b, SKIN) < 0), 0.3)
    # the back of the grip makes room for its insert
    strap = flat(b, STRAP)
    f = np.maximum(f, -np.maximum(strap, -whole - 1.6))
    # little points on both sides, standing up out of a thin line around them
    grain = np.maximum(flat(b, SKIN), -strap)
    f = np.where((grain < 0) & (b.y < -30), f - pips(b, 0.6) * ramp(0, -0.5, grain) * (side > 6), f)
    f = cut(f, np.maximum(np.abs(grain) - 0.2, -whole - 0.4), 0.03)
    ribs = flat(b, RIBS)
    f = np.where(ribs < 0, f - 0.75 * np.clip(1.5 * np.abs(((b.y + 0.2 * b.x) / 1.72) % 1 - 0.5) * 2 - 0.3, 0, 1) * ramp(0, -0.4, ribs) * 0.8 + 0.2, f)
    guard = np.maximum(np.maximum(128.4 - b.x, np.abs(b.y + 45) - 10.6), side - 5.2)
    f = np.where(guard < 0, f - 0.45 * np.clip(np.abs(((b.y) / 1.5) % 1 - 0.5) * 3 - 0.4, 0, 1), f)
    # the bed for the ribbed catch in front
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 106.5) - 5.7, half - 1.6 - side), -40 - b.y), 0.1)
    # low blocks that reach up inside the slide at both ends, so no light comes through the seam
    for x, across in ((11, 10.4), (195, 12)):
        f = np.minimum(f, both(np.abs(b.x - x) - 3, np.maximum(side - across, np.maximum(b.y + 13.0, -17 - b.y))))
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 10.2, np.maximum(-17.4 - b.y, np.maximum(14.2 - b.x, b.x - 191.8)), 0.5), 0.2)
    lean = b.x - 32.2 - 0.27 * (b.y + 125)
    wide = 0.5 * np.clip(-123 - b.y, 0, None)
    f = cut(f, np.maximum(both(both(side - 11 - wide, np.abs(lean) - 15.8 - wide, 3), b.y + 46, 0.5), whole + 1.4), 0.4)
    f = cut(f, both(both(side - 4.2, np.abs(b.x - 91.5) - 8.8, 0.3), np.abs(b.y + 26) - 10), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 15.4, b.z) - 5.6, 180 - b.x), 0.1)
    # rings around the pins and the button
    for x, y, r in ((31, -31.4, 2.2), (117.3, -24.6, 1.3)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - r, half - 1.0 - side), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 69.2, b.y + 51.6) - 5.75, 12.0 - side), 0.2)
    # one clean edge along the bottom with a small bevel
    f = bevel(f, FOOT(b.x) - b.y, 0.6)
    m["coated"].append(skin(b, f, 190000))
    for w in (1, -1):
        m["studs"] += [pin((31, -31.4, 13.0), 1.5, 0.3, w), pin((117.3, -24.6, 14.2), 0.9, 0.2, w)]


# the insert that comes off, with the same points and a smooth foot
def backstrap(m):
    b = Block((3.4, -133, -17), (31.4, -42, 17), 0.32)
    side = np.abs(b.z)
    f = bevel(shell(b), FOOT(b.x) - b.y, 0.6)
    foot = both(flat(b, dots("5.1,-112 4.2,-129.8 5.8,-131.8 9.6,-132 12.6,-127.4 14.4,-126.8 14.4,-112")), side - 12.6 + 0.35 * np.clip(9 - b.x, 0, None), 0.8)
    f = np.minimum(f, foot)
    strap = flat(b, STRAP)
    grain = both(strap + 0.6, -110.2 - b.y)
    f = f - pips(b, 0.6) * ramp(0, -0.5, grain)
    g = both(both(f - 0.08, -f - 2.8 - 20 * (b.y < -126.8)), strap + 0.06, 0.2)
    g = cut(g, np.maximum(np.maximum(np.abs(b.y + 110.2) - 0.18, strap), -f - 0.5), 0.03)
    g = cut(g, np.maximum(np.hypot(b.x - 11, b.y + 116.4) - 2.1, 10.6 - side), 0.05)
    m["coated"].append(skin(b, g, 56000))
    r = np.hypot(b.x - 11, b.y + 116.4)
    m["studs"].append(skin(b, cut(both(r - 2.0, side - 12.0, 0.4), np.maximum(r - 1.0, 11.4 - side), 0.1), 4000))


# ---- levers, buttons, trigger ----
HUB = np.vstack([dots("76,-15.2 97.6,-15.2 99.4,-17 99.8,-20.8"), line("99.4,-22.8 97.6,-24.6 95.2,-25.2 92.8,-24.6 91.2,-22.8 90,-22", 10), dots("76,-22")])


def controls(m):
    for w in (1, -1):
        # the long ribbed lever, its arm and the round hub
        b = Block((46.6, -25.6, 11), (101, -13.6, 17.6), 0.22)
        tail = flat(b, dots("49.2,-15 80.4,-15.6 78,-23.2 47.6,-23.6 48.2,-18"))
        ribs = 0.8 * np.clip(np.abs(((b.y + 0.02 * b.x + 0.2) / 1.72) % 1 - 0.5) * 3 - 0.25, 0, 1)
        top = np.maximum(16.6 - ribs, 14.6) - 0.5 * np.clip(b.x - 77.8, 0, None) - 0.35 * np.clip(50.4 - b.x, 0, None)
        f = both(tail, np.maximum(b.z - top, 12 - b.z), 0.15)
        height = np.where(b.x > 90.4, 15.3, 14.6)
        f = np.minimum(f, both(flat(b, HUB), np.maximum(b.z - height, 12 - b.z), 0.25))
        if w > 0:
            r = np.hypot(b.x - 95.1, b.y + 20.8)
            f = cut(f, np.maximum(np.abs(r - 2.2) - 0.25, 14.7 - b.z), 0.05)
        p = skin(b, f, 18000)
        m["hard"].append(p if w > 0 else mirror(p, 2))
        # the takedown catch, steps up its side
        b = Block((99.8, -32, 10), (113.2, -13.8, 16.4), 0.22)
        step = np.interp(b.y, [-31, -26.2, -26, -24.6, -24.4, -22.4, -22.2, -19.2, -19, -15.9, -15.7, -14.6], [13.4, 14.2, 14.9, 14.9, 14.5, 14.5, 15.3, 14.7, 15.4, 14.9, 15.2, 14.4])
        f = both(np.maximum(np.abs(b.x - 106.5) - 5.5, np.abs(b.y + 22.8) - 8.1), np.maximum(b.z - step, 10.6 - b.z), 0.15)
        f = cut(f, np.maximum(np.hypot(b.x - 105, b.y + 17.3) - 0.9, 14.4 - b.z), 0.05)
        p = skin(b, f, 8000)
        m["coated"].append(p if w > 0 else mirror(p, 2))
    # the magazine button: half cut away on the right, rough on the left
    b = Block((62.8, -58, 7), (75.6, -45.2, 16.6), 0.2)
    r = np.hypot(b.x - 69.2, b.y + 51.6)
    u = (b.x - 69.2) * 0.95 - (b.y + 51.6) * 0.3
    f = both(r - 5.4, np.maximum(b.z - 14.8 + 0.2 * np.clip(u + 0.2, 0, None) + 0.7 * (u > 0), 8 - b.z), 0.2)
    f = cut(f, np.maximum(np.maximum(np.abs(u) - 0.45, np.abs(b.y + 51.6) - 3.8), 12.8 - b.z), 0.05)
    m["hard"].append(skin(b, f, 8000))
    f = both(r - 5.4, np.maximum(b.z - 14.6 - np.where(r < 4.7, pips(b, 0.4, 1.3), 0), 8 - b.z), 0.2)
    m["hard"].append(mirror(skin(b, f, 14000), 2))


SHOE = np.vstack([dots("84.4,-30 98.6,-30 97.8,-33.4"), line("98,-37.4 100,-42.4 103,-46.8 106.6,-50.2 107.1,-51.8 106,-53.2 103.4,-53.4", 24), line("102.8,-54.8 100,-54.7 95,-52.5 90,-48.5 87.7,-44 87.3,-40.6", 20), dots("83.6,-39.2 84.4,-37.8 82.3,-36 84,-33")])
SPLIT = line("96.6,-34 96.6,-38 98.2,-43.4 100.6,-48.4 104,-53.6", 24)


def trigger(m):
    b = Block((81.6, -55.8, -5), (108, -29, 5), 0.2)
    az = np.abs(b.z)
    f = both(flat(b, SHOE), az - 3.8, 0.7)
    blade = flat(b, np.vstack([SPLIT, dots("112,-56 112,-30 96.6,-30")]))
    f = cut(f, np.maximum(np.abs(blade) - 0.2, 3.3 - az), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 94, b.y + 36.9) - 1.7, 3.3 - az), 0.05)
    m["trigger"].append(skin(b, f, 20000))
    for w in (1, -1):
        m["studs"].append(pin((94, -36.9, 3.5), 1.2, 0.2, w))


# ---- magazine ----
def magazine(m):
    b = Block((12, -130, -11.4), (68, -50, 11.4), 0.36)
    lean = b.x - 32.2 - 0.27 * (b.y + 125)
    f = both(both(np.abs(lean) - 15.4, np.abs(b.z) - 10.4, 4), np.maximum(b.y + 54 - 0.2 * lean, -129 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    # the floor, wider toward the front
    b = Block((10.6, -134.2, -17.4), (58.8, -125.2, 17.4), 0.24)
    side = np.abs(b.z)
    f = both(flat(b, dots("11.8,-129.6 12.8,-127.6 20,-127.2 40,-127.0 55,-126.3 57.4,-127.0 58,-129.2 55.6,-131.2 48,-132.6 40,-133.2 12.9,-133.2 11.9,-132.6")), side - 15.4 + 0.6 * np.clip(-130.4 - b.y, 0, None), 0.5)
    f = both(f, np.hypot(np.clip(b.x - 42, 0, None), np.clip(side - 3, 0, None)) - 15.6, 0.4)
    m["magazine"].append(skin(b, f, 16000))


FILES = {"body": [slide, claw, barrel, frame, controls, trigger], "mag": [magazine], "backstrap": [backstrap], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("pdp", FILES, sys.argv[1], sys.argv[2:])
