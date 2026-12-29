# a springfield 1911 emissary 4.25, traced off the maker's photos of both sides. x runs from the tip of the beavertail to the muzzle, y up with
# zero at the middle of the barrel, z toward the right hand side. millimetres. use: python emissary.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe
from operator1911 import THIN
from plain import mirror, skin
from solid import Block, bevel, both, curve, cut, join, ramp, rod, rounded
from staccatop import arc, build, flat, pillow, pin

# the outlines were read off a grid that sat 6.4 lower than the barrel
LOW = 6.4
seen = lambda text: dots(text) + [0, LOW]
line = lambda text, n: curve(seen(text), n, closed=False)

# ---- slide ----
SIDE = 11.7
SLIDE = seen("24.4,-21.2 24.5,-16 25.4,-9 27,-3.6 29.4,2.2 54,2.2 54,8.2 194,7.7 195.3,6.4 196.4,-3 196.1,-20.9")
PORT = rounded(seen("93.7,30 93.7,-11.4 123.3,-11.4 123.3,30"), [0.2, 7, 6, 0.2])
RELIEF = seen("87.6,-2.9 90.6,0.2 94.6,0.4 97.6,-0.4 97.6,-11 95,-9.4")
BACK_CUT, TOP_CUT = seen("54.4,-2.1 60,-2.1 53,-21.6 47.4,-21.6"), seen("136.9,8.9 145.5,8.9 140.2,-4 131.8,-4")


# flat sides, a long slant up to a narrow raised strip along the top
def slide(m):
    b = Block((23, -15.6, -12.6), (197.4, 15.2, 12.6), 0.42)
    az = np.abs(b.z)
    # the slant, with wide cuts across it in front that run over the top
    slant = np.maximum(az - SIDE, ((b.y - 3.8) * 1.0 + (az - SIDE) * 1.22) * 0.634)
    top = np.min([flat(b, TOP_CUT + [16.8 * k, 0]) for k in range(3)], axis=0)
    slant = np.where(top < 0, slant + 0.55, slant)
    strip = np.maximum(az - 4.7, b.y - 14.55)
    strip = np.where(top < 0, strip + 0.45, strip)
    # fine lines along the raised strip
    strip = np.maximum(strip, np.where((np.abs((b.z / 0.95) % 1 - 0.5) < 0.17) & (az < 4.2), b.y - 14.3, -9))
    f = both(flat(b, SLIDE), np.minimum(slant, strip), 0.15)
    # four wide slanted cuts at the back, on both sides
    back_cut = np.min([flat(b, BACK_CUT + [8.32 * k, 0]) for k in range(4)], axis=0)
    f = cut(f, np.maximum(back_cut, SIDE - 0.55 - az), 0.05)
    # the opening on the right and over the top
    f = cut(f, both(flat(b, PORT), np.where(b.y > 12.1, -6.5, 0) - b.z, 0.3), 0.15)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 92.2) - 2.2, 11.8 - b.y), -6.5 - b.z), 0.1)
    f = cut(f, both(flat(b, RELIEF), SIDE - 0.42 * (b.x - 87.4 - 0.25 * np.clip(-b.y, 0, None)) - b.z, 0.3), 0.12)
    # holes in the nose and room for the spring
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 9.2, 110 - b.x), 0.15)
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 8.0, 110 - b.x), 0.15)
    # slots that hold the sights
    f = cut(f, flat(b, seen("44.26,2.3 43.05,-1.3 55.98,-1.3 53.66,5.6 54.05,8.4 54.05,20 44.26,20")), 0.04)
    f = cut(f, flat(b, seen("183.2,2.7 192.4,2.7 191,6 191,20 184.7,20 184.7,6")), 0.04)
    # little notches along the bottom on the left
    for d in (flat(b, seen("30.4,-21.6 34.5,-18 37,-18 39.2,-21.6")), np.hypot(b.x - 107.5, b.y + 14.5) - 1.9, flat(b, seen("118,-21.6 118.6,-20 121.6,-20 122.2,-21.6"))):
        f = cut(f, np.maximum(d, b.z + 9.6), 0.1)
    # the plate in the back with the pin in it
    back = b.x - np.interp(b.y, [-14.8, -9.6, -2.6, 2.8, 8.6], [24.4, 24.5, 25.4, 27, 29.4])
    stop = both(az - 4.9, np.abs(b.y + 3.6) - 8.4, 0.4)
    f = cut(f, np.maximum(np.abs(stop) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 1.5, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 76000))


# the black barrel, thick at the nose with no bushing, and the plug below it
def barrel(m):
    b = Block((89.6, -10, -11), (127, 15.2, 11.6), 0.34)
    r = np.hypot(b.y, b.z)
    f = both(both(r - 11.2, b.y - 14.2, 0.3), np.abs(b.x - 108.7) - 15.1, 0.3)
    hood = both(np.abs(b.x - 92.5) - 2.35, both(np.abs(b.y - 12.9) - 1.3, np.abs(b.z) - 5.4, 0.3), 0.3)
    m["steel"].append(skin(b, np.minimum(both(f, 5.6 - b.y - 99 * (b.z > 0), 0.1), hood), 11000))
    m["steel"].append(lathe([(194.8, 4.5), (195.8, 5.0), (196.7, 6.2), (196.8, 8.0), (196.2, 8.9), (170, 8.9), (165, 7.4), (150, 7.4)]))
    m["bore"].append(lathe([(152, 0), (152, 4.5), (194.8, 4.5)]))
    b = Block((186, -23.4, -8.6), (196.6, -6, 8.6), 0.26)
    low = np.hypot(b.y + 14.75, b.z)
    f = both(low - 7.75, np.maximum(b.x - 195.4, 187 - b.x), 0.35)
    f = cut(f, np.maximum(low - 3.2, 193.6 - b.x), 0.2)
    m["steel"].append(skin(b, f, 8000))


# ---- sights ----
SIGHT = seen("30.5,2.18 31.5,7 32.4,11.6 32.8,13.9 33.3,14.3 39.2,14.3 39.7,13.8 40.1,11.4 41.2,9.9 43.4,9.2 53,9.4 54,8.4 53.6,5.6 55.9,-1.25 43.1,-1.25 44.3,2.18")


def rear(m):
    b = Block((29.6, 4.6, -12), (56.8, 21.6, 12), 0.24)
    az = np.abs(b.z)
    # a tower with slanted shoulders at the back, a low nose in front
    tower = np.interp(b.y, [8.7, 11.2, 14.2, 15.3, 20.7], [10.8, 10.5, 9.8, 8.0, 6.6])
    nose = np.interp(b.y, [5, 9.6, 10.6, 15.8], [11.6, 10.2, 9.4, 6.0])
    half = nose + (tower - nose) * ramp(42.2, 38.6, b.x - 0.5 * np.clip(15 - b.y, 0, 5))
    f = both(flat(b, SIGHT), (az - half) * 0.8, 0.15)
    # the notch is open all the way through, wider in front
    f = cut(f, both(az - 1.7 - 1.4 * ramp(33.6, 34.4, b.x), 17.3 - b.y, 0.1), 0.05)
    # the back face lies deeper than its edges and has fine lines
    back = b.x - np.interp(b.y, [8.7, 13.4, 18, 20.3], [30.5, 31.5, 32.4, 32.8])
    f = cut(f, both(back - 0.35, np.abs((b.y / 0.9) % 1 - 0.5) * 0.9 - 0.2, 0.1) + 9 * ((b.y < 10) | (b.y > 19.6)), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 49.8, az * 1.0) - 1.9, 13.2 - b.y), 0.1)
    m["sights"].append(skin(b, f, 22000))


def front(m):
    b = Block((179.4, 8.4, -10.6), (195, 18.4, 10.6), 0.24)
    az = np.abs(b.z)
    f = both(flat(b, rounded(seen("180.4,6.3 181.4,11.2 191.4,10.3 193.6,9.2 193.9,5.7 184,5.7"), [0.2, 0.3, 1.5, 1.2, 0.2, 0.2])), az - 2.5, 0.2)
    slant = SIDE - 0.82 * (b.y - 3.8)
    f = np.minimum(f, both(flat(b, seen("183.3,2.75 192.3,2.75 190.9,6 190.9,8 184.8,8 184.8,6")), np.maximum(az - slant, b.y - 14.2) * 0.8, 0.05))
    # the bright dot faces the back
    face = b.x - 180.4 - 0.204 * (b.y - 12.7)
    dot = np.hypot(b.y - 15.1, b.z)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.75, face - 0.6), 0.05), 9000))
    ring = both(both(dot - 1.72, face - 0.25, 0.1), -0.05 - face)
    m["bead"].append(skin(b, cut(ring, np.maximum(dot - 0.85, face - 0.45), 0.05), 2500))
    m["fiber"].append(skin(b, both(both(dot - 0.82, face - 0.35, 0.1), 0.02 - face), 900))


# ---- frame ----
FRAME = np.vstack([seen("24.4,-21.35 195.95,-21.35 195.1,-31.6 193.6,-34.4 190,-34.4 189.9,-33.1 184.8,-33.1 184.7,-34.4 180,-34.4 179.9,-33.1 174.9,-33.1 174.8,-34.4 170,-34.4 169.9,-33.1 165,-33.1 164.9,-34.4 160.1,-34.4 160,-33.1 155.1,-33.1 155,-34.4 150.2,-34.4 150.1,-33.1 145.1,-33.1 145,-34.4 124.6,-34.5"),
                   line("122.4,-35.6 121.3,-38.4 121.2,-42", 8), line("121,-52 120.2,-55.4 118.2,-57.6 115,-58.4", 12), line("84,-58.9 80.4,-59.4 77.2,-60.6 74.6,-62.4 72.9,-64.4 71.6,-67", 14),
                   seen("57.2,-112 56,-114.4 53.8,-117 52.8,-122 7.5,-121 21.6,-72 23,-69"), line("24.6,-66.6 28.8,-57.6 30.6,-52 30.6,-47.5 28.6,-43.1 25,-39.6 22,-37.9 18.5,-36.6 16,-34.8 14.8,-32.5 15,-30 16.4,-27.6", 40), [(20.4, -20.2), (22.9, -18.2), (24, -16.6)]])
STRAP = [(178, 20), (178, -20), (124, -20), (84, -40), (74.8, -55.9), (72.2, -60), (52, -125.4), (-20, -125), (-10, 20)]
BOW = np.vstack([arc((83.4, -38.6), (84.6, -33.8), (87.4, -30.6), (91, -28.4), (96, -27.2), n=20), rounded(seen("100,-33.2 118.8,-33.2 118.8,-54.5 100,-54.5"), [0.1, 3.2, 4, 0.1]), seen("97,-55.0"), arc((92, -50), (87.4, -47.4), (84.4, -43.4), n=10)])
LOOPED = np.vstack([seen("98.6,-30.7 114,-30.7"), line("116.6,-31.2 119.4,-33.2 121.4,-35.2", 8), dots("150,-28.4 150,-70 82,-70"), THIN[-30:]])
RAIL_Y, RAIL_Z = [-28.1, -26.9, -26.4, -24.5, -23.8, -22.6], [9.2, 10.7, 10.7, 8.8, 8.8, 11.8]


# the magazine catch: a small round end and a bigger one with a waist between
def lobes(b):
    waist = rod(b.x, b.y, 0, (70, -44.7, 0), (76.8, -45.8, 0), 2.0, 2.4)
    return join(join(np.hypot(b.x - 70, b.y + 44.7) - 2.45, np.hypot(b.x - 76.7, b.y + 45.9) - 3.75, 1.5), waist, 1.0)


def frame(m):
    b = Block((3.6, -111.6, -12.6), (197, -14.6, 12.6), 0.42)
    az, d = np.abs(b.z), flat(b, FRAME)
    # wider in front of the step, slimmer toward the tail
    half = 10.2 + 1.5 * ramp(96.2, 98.6, b.x)
    half = np.where(b.x < 30, np.interp(b.x, [14, 22, 30], [8.8, 9.8, 10.2]), half)
    f = pillow(d, b.z, half, 6.0, 0.42 * ramp(-46, -58, b.y), 0.4, flat(b, STRAP))
    f = np.minimum(f, both(az - 9.2, np.maximum(np.abs(b.x - 108) - 80, np.abs(b.y + 14.8) - 0.9)))
    # cuts across the front of the grip and two more down along it
    lean = b.x - 71.4 - 0.327 * (b.y + 60.6)
    row = np.abs(((b.y + 62.1) / 4.04) % 1 - 0.5) * 4.04
    slot = np.where(lean < -4.9, np.hypot(lean + 4.9, row) - 0.85, row - 0.85)
    keep = np.maximum(np.maximum(b.y + 60.4, -108.6 - b.y), -6.4 - lean)
    f = cut(f, np.maximum(slot, np.maximum(keep, -f - 0.75)), 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(az - 2.6) - 0.5, keep), np.maximum(-f - 0.75, -2.5 - lean)), 0.1)
    f = cut(f, flat(b, BOW), 0.8)
    f = cut(f, both(flat(b, LOOPED), 5.4 - az, 3.0), 0.3)
    # the rail: a long groove that starts in a point, slots across below it
    groove = np.maximum(flat(b, seen("119.4,-31 121.6,-29.8 124.6,-29 220,-29 220,-40 124.6,-40 124.6,-33.2 121.6,-32.4")), (np.interp(b.y, RAIL_Y, RAIL_Z) - az) * 0.75)
    f = cut(f, groove, 0.12)
    # hollow for the spring, the hammer and the magazine
    f = cut(f, np.maximum(np.hypot(b.y + 14.75, b.z) - 8.2, 104 - b.x), 0.15)
    f = cut(f, both(np.maximum(az - 4.2, b.x - 44), -23 - b.y, 0.5), 0.3)
    wide = 0.28 * np.clip(-107.4 - 0.1 * (b.x - 20) - b.y, 0, None)
    f = cut(f, both(both(az - 7.0 - wide, np.abs(b.x - 36.4 - 0.31 * (b.y + 112)) - 17.2 + 4.5 * ramp(-64, -54, b.y) - wide, 1.6), b.y + 24, 0.4), 0.3)
    f = cut(f, both(az - 3.95, np.abs(b.x - 88) - 7.4, 0.3) + 99 * (np.abs(b.y + 38) > 10.8), 0.3)
    # seats for the pins and the magazine catch
    f = cut(f, np.maximum(np.hypot(b.x - 105.7, b.y + 20.4) - 2.75, 10.4 - az), 0.1)
    f = cut(f, np.maximum(lobes(b) - 0.1, 8.2 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 75.8, b.y + 46.6) - 3.85, 8.2 + b.z), 0.15)
    for x, y, r in ((29.8, -20.1, 2.2), (39.4, -26.3, 1.7)):
        f = cut(f, np.maximum(np.abs(np.hypot(b.x - x, b.y - y) - r + 0.14) - 0.17, 8.6 - az), 0.05)
    f = cut(f, np.maximum(np.abs(np.hypot(b.x - 39.4, b.y + 26.3) - 0.8) - 0.14, 9.8 - az), 0.05)
    # one clean edge along the bottom with a small bevel
    f = bevel(f, (-107.0 - 0.1166 * (b.x - 13.4) - b.y) * 0.993, 0.5)
    m["receiver"].append(skin(b, f, 84000))
    m["receiver"].append(pin((105.7, -20.4, 11.0), 2.55, 1.1, 1))
    m["receiver"].append(pin((20, -25.6, 9.4), 1.95, 0.9, 1))
    # the catch in its seat with a slotted screw, and its ridged button on the other side
    b = Block((65.6, -51.6, 5), (81.6, -40, 12), 0.22)
    lock = np.hypot(b.x - 77.2, b.y + 46.4)
    f = both(lobes(b) + 0.2, np.maximum(b.z - 10.1, 6 - b.z), 0.2)
    m["receiver"].append(skin(b, cut(f, np.maximum(lock - 2.1, 9.4 - b.z), 0.05), 6000))
    screw = both(lock - 1.95, np.maximum(b.z - 10.0, 8.6 - b.z), 0.2)
    m["screws"].append(skin(b, cut(screw, np.maximum(np.abs((b.x - 77.2) * 0.93 - (b.y + 46.4) * 0.37) - 0.35, 9.2 - b.z), 0.05), 3000))
    b = Block((71, -51.6, -13), (80.6, -41.6, -5), 0.22)
    f = both(np.hypot(b.x - 75.8, b.y + 46.6) - 3.6, np.maximum(-b.z - 11.8, b.z + 6), 0.4)
    f = cut(f, np.maximum(np.abs(((b.x - 75.8 - 0.25 * b.y) / 1.15) % 1 - 0.5) * 1.15 - 0.25, 11.3 + b.z), 0.05)
    m["hard"].append(skin(b, f, 6000))


# the block down the back of the grip with chunky cuts across and along it
HOUSING = seen("19.8,-67.8 4.2,-103.8 4.2,-105.6 5.2,-107.6 8.6,-111.6 12.6,-112.8 25,-72 27,-67.2")


def housing(m):
    b = Block((3, -107.4, -10), (28, -60.2, 10), 0.24)
    f = pillow(flat(b, HOUSING), b.z, 7.8, 5, 0.4, 0.4, flat(b, np.vstack([HOUSING[:5], [(16, -108), (34, -61)]])))
    out = f
    row = np.abs(((b.y + 62.6) / 4.04) % 1 - 0.5) * 4.04
    keep = np.maximum(-100.2 - b.y, b.x - 4.3 - 0.433 * (b.y + 97.4) - 3.6)
    f = cut(f, np.maximum(np.maximum(row - 0.8 - 0.4 * (out + 0.4), keep), -out - 0.95), 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(np.abs(b.z) - 2.6) - 0.5, keep), -out - 0.95), 0.1)
    m["receiver"].append(skin(b, f, 20000))


# ---- hammer, safeties, slide stop ----
HAMMER = np.vstack([seen("30,0.9 27,1.2"), line("24.4,1.6 21.4,2 18.8,1.2 16.6,-0.8 15.4,-3.4 15.6,-5.6 16.8,-7.6 19,-9.4 22.6,-11.2 24.2,-13 24.8,-16", 40), seen("24.4,-20 27,-26 33,-26 34,-14 31,-4")])
LOOP = np.vstack([line("26.6,-2 22,-1.4 19.4,-1.8 17.6,-3.2 17,-5 18,-6.8 20.6,-8.2 25,-10.8", 40), seen("26.6,-7")])


def hammer(m):
    b = Block((14, -20, -5), (35, 9.4, 5), 0.26)
    d = flat(b, HAMMER)
    f = cut(both(d, np.abs(b.z) - 3.8, 0.3), flat(b, LOOP), 0.3)
    # ridges around the thumb end
    turn = np.arctan2(b.y - 2.4, b.x - 22)
    f = cut(f, np.maximum(np.abs((turn / 0.165) % 1 - 0.5) * 1.15 - 0.25, -0.65 - d) + 9 * ((b.x > 25.2) | (b.y < 1.2)), 0.08)
    m["receiver"].append(skin(b, f, 16000))


TAIL = np.vstack([seen("17.4,-23.5 14,-23.7"), line("11,-23.3 8,-22.5 5,-21.2 2.6,-20 1.2,-19.8 0.2,-20.6 0,-22 0.6,-24.8 2.2,-27.4 4.8,-29.8 9,-31.8 14.7,-33.8", 40), arc((14.2, -28), (14.2, -25.6), (15.7, -21.6), n=8)])


def beavertail(m):
    b = Block((-1, -32, -12), (29, -12.6, 12), 0.28)
    half = np.interp(b.x, [0, 4, 10, 16], [5.4, 7.6, 8.6, 9.0])
    f = pillow(flat(b, TAIL), b.z, half, 3.4, 0.4, 0.4)
    # a high rib down the middle, the top falls away on both sides of it and leaves a low lip
    floor = np.interp(b.x, [1.4, 2.6, 5, 8, 11, 15.6], [-14.2, -16.4, -18.8, -20.3, -21, -21.4])
    dish = both(3.0 - np.abs(b.z), floor - b.y, 0.4)
    f = cut(f, both(dish, b.x - 15.8, 0.3), 0.25)
    # carries on inside the frame, up to the hammer
    f = np.minimum(f, both(flat(b, [(13, -25), (15.2, -17.8), (20, -17.2), (24.6, -13.6), (28, -20), (21, -27), (13, -26)]), np.abs(b.z) - 6.4))
    m["receiver"].append(skin(b, f, 14000))
    b = Block((7, -63.5, -10), (39, -22, 10), 0.28)
    f = pillow(flat(b, PALM), b.z, np.interp(b.y, [-62, -50, -34], [7.8, 8.4, 8.8]), 6, 0.5, 0.4)
    m["receiver"].append(skin(b, f, 14000))


PALM = np.vstack([line("9,-31.6 14.6,-33.8 18,-35.6 20.5,-37.7 23,-40.9 24.6,-45 24.9,-49.5 24.1,-53 22.2,-55.8", 30), seen("19,-57.5"), line("18.2,-58.8 17,-61.6 15.4,-65 15.8,-66.6 17,-67.5", 12), seen("24.4,-67.5 33,-57 37,-50 37,-40 26,-36 12,-29.4")])
PADDLE = np.vstack([line("28.7,-28 33,-25.4 38.3,-22.6 40,-22.2 41,-23.2", 16), line("43.4,-23.2 46.6,-22.9 50,-23.6 52.8,-25.2 54.4,-26.6", 14), line("51.6,-26.4 47.6,-25.6 44,-25.7 41,-26.9 38,-28.8 35.6,-30.2", 14), seen("29.4,-31.2")])
WING = np.vstack([seen("22,-25.2 38.6,-22.4 41.8,-24.8 41.6,-28"), line("39.6,-31.4 38.4,-35 37.4,-39.6 36,-41.8 33.2,-42.7 30.4,-41.6 28,-38.8 25.6,-37.2", 20), line("20,-35.3 17,-34.2 15.6,-32.6 15.4,-30.6 16.6,-28.6", 10)])


# the safety, only on the left: a big plate and the thumb shelf that bends up from it
def safety(m):
    b = Block((14.4, -37.4, -14), (43, -15, -8), 0.24)
    m["receiver"].append(skin(b, both(flat(b, WING), np.abs(b.z + 10.4) - 1.0, 0.25), 6000))
    b = Block((27.6, -26, -20), (56, -14.6, -9), 0.2)
    out = -b.z
    shelf = np.interp(b.x, [28, 36, 44, 54], [14.6, 16.4, 17.4, 16.4])
    f = both(flat(b, PADDLE), np.maximum((out - shelf) * 0.9, 10 - out), 0.35)
    # steps under the back half, fine lines along the front half
    slant = (b.x - 29) * 0.86 + (b.y + 24.7) * -0.5
    f = cut(f, np.maximum(np.maximum(np.abs((slant / 1.25) % 1 - 0.5) * 1.25 - 0.3, shelf - 0.45 - out), np.maximum(b.x - 36, b.y + 20.6 - 0.62 * (b.x - 29))), 0.05)
    drop = np.interp(b.x, [40, 43.4, 46.6, 50, 52.8, 54.4], [-16.6, -16.8, -16.5, -17.2, -18.8, -20.2]) - b.y
    f = cut(f, np.maximum(np.maximum(np.abs((drop / 0.66) % 1 - 0.5) * 0.66 - 0.14, shelf - 0.3 - out), 41 - b.x), 0.05)
    m["receiver"].append(skin(b, f, 14000))


STOP = np.vstack([seen("75.4,-21.4 81.4,-21.4 82,-22.9 88,-22.9 104,-22.4"), line("107.4,-22.4 109.6,-23.8 110.6,-26.2 110.3,-28.6 109,-30.2 107,-30.9", 14), seen("88,-29.9 75.4,-29")])


# only on the left: the slide stop with its ridged pad, and the little tube behind it
def leftside(m):
    b = Block((74, -26, -19), (112, -13.6, -9.6), 0.22)
    edge = b.x - 90.6 - 0.55 * (b.y + 17.4)
    out = -b.z - 13.3 - 3.6 * ramp(0.6, -0.6, edge)
    f = both(flat(b, STOP), np.maximum(out, b.z + 10.6), 0.3)
    # each ridge ends a bit sooner than the one above it
    f = cut(f, np.maximum(np.maximum(np.abs(((b.y + 15) / 1.0) % 1 - 0.5) - 0.27, -0.5 - out), np.maximum(-20.4 - b.y, edge + 0.6)), 0.05)
    m["receiver"].append(skin(b, f, 13000))
    b = Block((38, -22.6, -14.4), (76, -14.6, -8), 0.24)
    f = join(rod(b.x, b.y, b.z, (40.4, -18.6, -11.8), (74.8, -18.6, -11.8), 2.0), both(np.abs(b.x - 57.6) - 17, np.maximum(np.abs(b.y + 18.6) - 2.3, np.abs(b.z + 10.4) - 0.9), 0.3), 0.6)
    m["receiver"].append(skin(b, f, 5000))


# ---- trigger ----
BLADE = np.vstack([seen("98,-33.4"), line("97.6,-34.6 96.2,-36.4 95.5,-39 95.4,-43 95.5,-49 96.2,-52 98.4,-55.0", 24), seen("97,-55.9 91,-57.4"), arc((87.2, -48.4), (84.4, -44.6), (83, -40.4), (83.5, -35.8), (85.6, -31.8), (89, -28.6), n=20), seen("92,-33.2")])


def trigger(m):
    b = Block((81.6, -51.6, -5), (100, -25.8, 5), 0.24)
    d = flat(b, BLADE)
    f = both(d, np.abs(b.z) - 3.8, 0.3)
    # fine lines down the front
    f = cut(f, np.maximum(np.abs((b.z / 0.95) % 1 - 0.5) * 0.95 - 0.18, np.where((b.x > 94) & (b.y < -28.4), -0.25 - d, 9)), 0.05)
    m["trigger"].append(skin(b, f, 12000))


# ---- grip panels ----
PANEL = seen("43.4,-29.9 46.4,-27 69,-27 74,-32.4 73.9,-34 70,-45.8 67.2,-48.8 66.3,-52.6 66.9,-56.4 66.2,-60.4 47.6,-117 14.6,-113.4 11.4,-112.6 10.9,-110")
THUMB = rounded(seen("62,-46.4 74,-45.4 74,-58 62,-58.6 58.8,-57.6 60,-50"), 1.6)
TURN = np.radians(16.75)


# round bottomed channels both ways, square pads stay up between them
def channels(b):
    x, y = b.x - 43, b.y - LOW + 72
    u, v = x * np.cos(TURN) - y * np.sin(TURN), x * np.sin(TURN) + y * np.cos(TURN)
    off = lambda t, pad, pitch: pitch / 2 - np.abs(((t - pad) / pitch + 0.5) % 1 - 0.5) * pitch
    near = np.minimum(off(u, 1.39, 4.52), off(v, 0.77, 4.36))
    return 1.25 * np.sqrt(np.clip(1 - (near / 0.96) ** 2, 0, 1))


def panel(w, thumb):
    b = Block((9.6, -112, 9), (75, -19.4, 17), 0.32)
    d = flat(b, PANEL)
    ends = flat(b, [(42, 10), (90, 10), (74, -25.6), (69.8, -40), (66, -53), (45, -120), (4.6, -120), (10.8, -103.6), (43.4, -23.5)])
    top = 14.4 - 3.0 * (1 - np.sqrt(np.clip(1 - np.clip(1 + ends / 9.5, 0, 1) ** 2, 0, 1)))
    # the top edge is a plain slant
    top = np.minimum(top, 11.4 + 1.25 * np.clip(-20.6 - b.y, 0, None))
    deep = channels(b) * (b.y < -23.2)
    if thumb:
        # a smooth spot to reach the button
        spot = ramp(0.2, -0.2, flat(b, THUMB))
        deep = deep * (1 - spot) + spot * (1.0 + 0.12 * np.clip(b.x - 60, 0, None))
    f = both(d, np.maximum((b.z - top + deep) * 0.85, 10.25 - b.z), 0.1)
    for x, y in ((56.2, -32.0), (31.3, -98.6)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - 3.5, 12.2 - b.z), 0.05)
    p = skin(b, f, 52000)
    return p if w > 0 else mirror(p, 2)


# a flat washer around a dark screw with a six pointed star in it
def screw(m, x, y, z):
    b = Block((x - 4.2, y - 4.2, z - 4), (x + 4.2, y + 4.2, z + 1), 0.24)
    d, a = np.hypot(b.x - x, b.y - y), np.arctan2(b.y - y, b.x - x)
    ring = cut(both(d - 3.35, np.maximum(b.z - z, z - 3.4 - b.z), 0.25), d - 2.0, 0.15)
    head = cut(both(d - 1.95, np.maximum(b.z - z + 0.25, z - 3.4 - b.z), 0.3), np.maximum(d - 1.3 - 0.27 * np.cos(6 * a), z - 1.7 - b.z), 0.05)
    for name, f in (("stainless", ring), ("screws", head)):
        p = skin(b, f, 3000)
        m[name] += [p, mirror(p, 2)]


def grips(m):
    m["grip"].append(panel(1, False))
    m["grip"].append(panel(-1, True))
    for x, y in ((56.2, -32.0), (31.3, -98.6)):
        screw(m, x, y, 14.1)


# ---- magazine ----
PAD = np.vstack([seen("20.2,-113.4 18.8,-118.4"), seen("19.4,-119.6 21,-120.2 48,-122.9 55.4,-123"), line("57.4,-121.4 58.8,-118.4 59.8,-115 59.6,-113", 8), seen("57.6,-112.2 55.4,-114 52.6,-116 46,-116.2")])


def magazine(m):
    b = Block((12, -113, -9), (66, -40, 9), 0.36)
    az = np.abs(b.z)
    mid = 36.4 + 0.31 * (b.y + 112)
    tube = both(both(az - 6.8, np.abs(b.x - mid) - 16.4, 2.5), np.maximum(b.y + 44 - 0.25 * (b.x - 56), -112 - b.y), 0.3)
    m["steel"].append(skin(b, tube, 7000))
    b = Block((17.6, -118, -13), (61, -104.6, 13), 0.26)
    f = pillow(flat(b, PAD), b.z, 11.0, 5, 0.35, 0.5, np.maximum(12 - b.x, b.x - 59.8))
    m["magazine"].append(skin(b, f, 14000))


FILES = {"body": [slide, barrel, frame, housing, hammer, beavertail, safety, leftside, trigger], "grips": [grips], "mag": [magazine], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("emissary", FILES, sys.argv[1], sys.argv[2:])
