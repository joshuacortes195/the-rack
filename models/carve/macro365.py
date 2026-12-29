# a sig p365 x-macro, traced off the store photos of both sides. x runs from the tip of the tail to the muzzle, y up with zero at the middle
# of the barrel, z toward the right hand side. millimetres. use: python macro365.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe, round_off
from plain import skin
from solid import Block, both, curve, cut, join, ramp, rounded
from staccatop import build, flat, grit, pin
from stock import smooth


# the photo leans a hair, this sets what was read off it level
def level(text):
    p = dots(text)
    return np.column_stack([p[:, 0], p[:, 1] - 0.0053 * p[:, 0]])


line = lambda text, n: curve(level(text), n, closed=False)

# ---- slide ----
BOTTOM = -11.95
SLIDE = dots("9.2,-11.95 9.5,-9.6 11,-5.1 13.2,5.9 13.9,8.2 15,9.35 27,9.4 28,9.75 66.8,9.75 69,9.95 77,9.95 78.5,9.4 104.8,9.4 105.2,9.75 141,9.75 141.4,9.35 167,9.35 167.4,8.9 167.4,-20.6 166.6,-21.6 165.72,-21.6 165.72,-11.95")
DECK = dots("27.6,5.9 66.9,5.7 67.2,7.4 67.9,8.7 69,9.8 70,20 27.6,20")
PORT = np.vstack([dots("77.8,20 77.8,-3.6"), line("77.8,-3.5 78.6,-4.6 80,-5.1", 8), line("99.6,-5.1 101.6,-4.4 103.2,-2.6 104.4,0.4 104.9,3", 14), dots("105,7.6 105.7,20")])


# half width of the slide at every spot: flat sides, a long slant up to the shoulder, then a small cut to the flat top
def flank(b):
    knee = np.interp(b.x, [20, 45, 75, 105, 142, 151, 166], [4.8, 3.2, 2.0, 1.1, -0.45, -0.6, 3.4])
    side = 11.2 - 0.035 * np.clip(b.x - 151, 0, None) - 0.05 * np.clip(24 - b.x, 0, None)
    slant = 9.3 + (8.0 - b.y) * (side - 9.3) / (8.0 - knee)
    return np.minimum(np.minimum(side, slant), 9.3 - (b.y - 8.0) * 0.8).astype(np.float32)


# slanted channels with a sharp back wall. first is where the back edge of the first one crosses the bottom of the slide
def channels(b, f, half, first, pitch, count, wide, top):
    u = b.x - 0.236 * (b.y + 11.95) - first
    u = u - pitch * np.clip(np.floor(u / pitch), 0, count - 1)
    floor = half - 0.85 + 0.85 * ramp(wide - 0.7, wide + 0.15, u)
    return cut(f, np.maximum(np.maximum(-u, u - wide), np.maximum(b.y - top, floor - np.abs(b.z))), 0.05)


def slide(m):
    b = Block((8, -22.6, -12), (168.4, 11, 12), 0.42)
    az, half = np.abs(b.z), flank(b)
    # the nose carries on down in front of the frame and gets round
    half = np.where(b.y < BOTTOM, np.interp(b.y, [-21.6, -20.4, -18, -12], [6.2, 8.2, 9.9, 10.7]), half)
    f = both(flat(b, SLIDE), (az - half) * 0.9, 0.2)
    # slanted corners at the back
    back = b.x - np.interp(b.y, [-12, -9.6, -5.1, 5.9, 8.2, 9.35], [9.2, 9.5, 11, 13.2, 13.9, 15])
    f = both(f, (az - 9.2 - 0.62 * back) * 0.85, 0.08)
    f = channels(b, f, half, 16.5, 4.25, 6, 3.4, 5.2)
    f = channels(b, f, half, 115.1, 4.28, 6, 3.4, 1.55)
    f = cut(f, flat(b, DECK), 0.1)
    # the opening on the right and over the top, down to a higher edge on the left
    d = flat(b, PORT)
    f = cut(f, both(d, -b.z), 0.12)
    f = cut(f, both(d, 7.6 - b.y, 0.3), 0.12)
    # the hollow slope behind it
    scoop = flat(b, dots("77.9,-3.6 75,-3.5 73.2,-1.4 72,1.2 72.1,4.4 73.2,7 74.6,8.4 77.9,9.2"))
    f = cut(f, np.maximum(scoop, 11.4 - 0.52 * (b.x - 71.6) - b.z), 0.1)
    # the long slot for the claw
    slot = np.hypot(b.x - np.clip(b.x, 49.4, 90), b.y + 1.95) - 2.15
    f = cut(f, np.maximum(np.maximum(slot, b.x - 78), 8.2 - b.z), 0.06)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 8.4, np.abs(b.x - 92) - 58), np.maximum(b.y - 6.0, -20 - b.y)), 0.2)
    # the big round room in the nose with two slots cut across the top, each with a hole down into it
    f = cut(f, np.maximum(r - 6.3, 148 - b.x), 0.2)
    for x in (156.45, 162.75):
        u = b.x - x
        f = cut(f, np.where(b.y > 8.55, np.abs(u), np.hypot(u, b.y - 8.55)) - 2.3, 0.1)
        f = cut(f, np.maximum(both(np.abs(u) - 1.7, az - 5.2, 1.4), 2 - b.y), 0.1)
    f = cut(f, np.maximum(np.hypot(b.y + 15.6, b.z) - 4.6, 160 - b.x), 0.1)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 7.6) - 0.8, np.abs(b.y + 11.6) - 2.0), np.abs(b.x - 88.3) - 77.3))
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 18.8) - 3.1 + 0.4 * (b.y - 7.6), 7.6 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 148.2) - 2.65 + 0.4 * (b.y - 8.1), 8.1 - b.y), 0.05)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 6.0, np.abs(b.y + 3.6) - 8.6, 3)) - 0.16, back - 0.7), 0.05)
    m["receiver"].append(skin(b, f, 90000))


# the claw on the right side of the slide, and the dark block at the very back
def claw(m):
    b = Block((47, -5, 7), (78.6, 1, 12), 0.22)
    f = both(np.hypot(b.x - np.clip(b.x, 50.6, 90), b.y + 1.95) - 1.95, np.maximum(np.maximum(b.x - 77.7, b.z - 11.0 + 0.4 * np.clip(b.x - 73.4, 0, None)), 8 - b.z), 0.2)
    m["hard"].append(skin(b, f, 5000))
    b = Block((6, -14, -9), (14, -6, 9), 0.26)
    f = both(flat(b, dots("7.6,-13.4 8.7,-8.2 9.4,-7.8 13,-7.8 13,-13.4")), np.abs(b.z) - np.interp(b.y, [-13, -11, -10.6, -7.8], [8, 8, 6.4, 6.4]), 0.3)
    m["hard"].append(skin(b, f, 4000))


def barrel(m):
    b = Block((76.5, -11, -11.6), (107, 11, 11.6), 0.32)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening
    f = both(both(np.abs(b.x - 91.45) - 13.9, both(b.y - 9.05, -5.6 - b.y, 0.2), 0.4), np.maximum(az - 10.4, (az * 0.75 + b.y * 0.66) - 11.45), 0.2)
    f = both(f, 6.0 - b.y - 99 * (b.z > 0), 0.1)
    m["hard"].append(skin(b, f, 9000))
    # the muzzle sits back inside the nose
    m["steel"].append(lathe([(152, 4.5), (153.2, 5.0), (153.2, 5.9), (152.8, 6.2), (110, 6.2)], 0))
    m["bore"].append(lathe([(130, 0), (130, 4.5), (152, 4.5)], 0))
    b = Block((162, -21, -6), (168.4, -10, 6), 0.2)
    r = np.hypot(b.y + 15.6, b.z)
    m["hard"].append(skin(b, both(r - 4.35, np.maximum(b.x - 167.2, 163 - b.x), 0.35), 4000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((26.8, 4.6, -12), (70, 10.6, 12), 0.26)
    az, half = np.abs(b.z), flank(b)
    d = flat(b, dots("27.72,6 66.8,5.8 67.08,7.4 67.78,8.75 68.8,9.75 27.72,9.75"))
    f = both(d, (az - half) * 0.9, 0.15)
    # its middle reaches into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(d - 0.35, np.maximum(az - 8.2, b.y - 9.5)))
    # a shallow sunk panel in the middle
    f = cut(f, np.maximum(both(np.abs(b.x - 55) - 11, az - 6.6, 0.8), 9.6 - b.y), 0.06)
    # two screws in pockets that run out through the sides
    side = az - 7.0
    r = np.hypot(b.x - 38.3, side)
    pocket = np.where(side > 0, np.abs(b.x - 38.3), r) - 3.3
    f = cut(f, np.maximum(pocket, 7.6 - b.y), 0.12)
    m["receiver"].append(skin(b, f, 22000))
    head = both(r - 2.7, np.maximum(b.y - 8.9 + 0.09 * r * r, 6.6 - b.y), 0.3)
    head = cut(head, np.maximum(r - 1.2 - 0.2 * np.cos(6 * np.arctan2(side, b.x - 38.3)), 7.4 - b.y), 0.05)
    m["screws"].append(skin(b, head, 6000))


def rear(m):
    b = Block((14.6, 6.8, -9.4), (28.4, 14.6, 9.4), 0.2)
    az = np.abs(b.z)
    f = both(flat(b, dots("16.8,8.6 16.7,13 17.1,13.6 24.8,13.55 26.2,12.9 27.1,11.8 27.2,9.9 24,9.8 22,9.6 22,8.6")), (az - 8.1 + 0.55 * np.clip(b.y - 12.0, 0, None) ** 1.4) * 0.95, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 18.8) - 3.13 + 0.4 * (b.y - 7.6), np.maximum(np.maximum(7.55 - b.y, b.y - 9.4), az - 8.7), 0.05))
    # a square notch, wider and deeper toward the front
    f = cut(f, both(az - 2.0 - 0.08 * (b.x - 17), 10.75 - 0.1 * (b.x - 17) - b.y, 0.15), 0.08)
    f = cut(f, both(np.abs((b.y / 0.62) % 1 - 0.5) * 0.62 - 0.13, b.x - 17.0) + 9 * ((b.y < 9.2) | (b.y > 13.2)), 0.03)
    dot = np.hypot(b.y - 11.7, az - 4.2)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.7, b.x - 17.25), 0.05), 16000))
    m["steel"].append(skin(b, both(np.maximum(dot - 1.65, 0.7 - dot), np.abs(b.x - 17.4) - 0.35 - 0.35 * np.clip(dot - 0.7, 0, 1), 0.05), 5000))
    m["bead"].append(skin(b, both(dot - 0.66, np.abs(b.x - 17.4) - 0.35, 0.1), 1400))


def front(m):
    b = Block((140.6, 7.6, -7), (154, 14.6, 7), 0.18)
    az = np.abs(b.z)
    f = both(flat(b, dots("141.4,9.95 141.6,13.6 149.8,13.1 151.2,12.5 152,11.5 152.4,9.75 149.6,9.7 149.6,9.0 146.4,9.0 146.4,9.9")), az - 1.9, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 148.2) - 2.68 + 0.4 * (b.y - 8.1), np.maximum(np.maximum(8.05 - b.y, b.y - 9.3), az - 6.4), 0.05))
    # the bright square around the front dot
    face = np.maximum(np.abs(b.y - 11.8), az) - 1.35
    dot = np.hypot(b.y - 11.8, b.z)
    m["sights"].append(skin(b, cut(f, np.maximum(face, b.x - 142.0), 0.05), 9000))
    m["fiber"].append(skin(b, both(np.maximum(face + 0.04, 0.65 - dot), np.abs(b.x - 141.75) - 0.3, 0.05), 2500))
    m["bead"].append(skin(b, both(dot - 0.6, np.abs(b.x - 141.7) - 0.3, 0.1), 900))


# ---- frame ----
FRAME = np.vstack([line("9.4,-12.6 7,-13.5 3,-14.6 1,-15.4 0.05,-16.7 0.3,-18.1 1.6,-19.3 4,-19.9 9,-20.7 13,-22 17,-24.4 20,-27.8 21.8,-31.6 22.5,-35.9", 50),
                   line("22.3,-36.4 21.5,-41 19.5,-47.5 17,-55 14.2,-62.5 11.5,-70 9.4,-78 7.8,-86 6.7,-93 6.2,-101", 50), line("5.8,-102.2 5.7,-106.8 6.3,-108.5 8,-109.3 11,-109.6", 12), level("44,-109.2"), line("50,-108.9 52.4,-107.4 53.7,-105.4", 8), level("52.9,-104.8"),
                   line("53.7,-100 55.5,-90 57.9,-78 60,-70.2", 16), line("60.9,-69 61.3,-63 62.4,-56 64,-52.2 66.4,-49.9 69,-49.2 74,-49.8 80,-51.2 86,-51.7 92,-51.4 100,-50.4 106,-49.8 110,-49.2 112.8,-47.4 114.4,-45 115.2,-42 116.6,-37 118.2,-32 120,-29.2 122.6,-27.3 126,-26.3", 110),
                   level("135.7,-26.1 135.7,-23 141.2,-23 141.2,-26.1 145.8,-26.1 145.8,-23 151.2,-23 151.2,-26.1 155.8,-26.1 155.8,-23 161,-23 161,-26.1 163.8,-26.1 165.7,-24.4"), dots("165.7,-12.05 9.4,-12.05")])
WINDOW = np.vstack([line("109.8,-25.2 113,-26.4 115,-28.6 115.8,-31.4 115.1,-35 113.7,-40 112.2,-43.8 110.4,-46.2 107.6,-47.2", 40), line("104.5,-47.1 95,-48.4 86,-49.4 80,-48.9 75,-47.1 71.8,-44.6 69.8,-41 68.9,-37 69.5,-32 71.4,-28 73.6,-25.9 76.4,-25.1", 60)])
# the rough skin: one big panel on each side, a slim one behind it, then the front and the back
PANELS = [rounded(level("29.4,-36.6 33,-37 40,-39.6 48,-43.2 55.2,-46.8 55.7,-49 54,-53 52.6,-58.5 52.5,-63 53.3,-66.6 52.4,-70 45.9,-98 45.2,-105.3 13.8,-103.4 14.6,-98 19.4,-78 23.6,-60 27.6,-45"), 0.4),
          level("26.9,-36.4 28.7,-36.5 26.9,-45 22.9,-60 18.7,-78 13.9,-98 12.9,-103.3 10.9,-102.7 11.4,-92 13.4,-82 16.5,-71 20.7,-58 24.6,-46"),
          level("53.4,-70.3 66,-69.6 60,-105.9 46,-105.4 46.7,-98"), level("26.2,-36.3 14,-35.7 0,-101.5 10.2,-102.2 10.7,-92 12.7,-82 15.8,-71 20,-58 23.9,-46")]
POCKET = rounded(level("42,-23.9 70,-23.9 76,-24.8 80,-26.4 80,-38 60,-37.6 57.3,-43.7 37.6,-36.6 38.4,-30.8 39.6,-26.6"), [3.4, 4, 4, 0.5, 0.5, 3, 0.5, 0.6, 3, 2.5])
RELEASE = rounded(level("60.9,-38.6 63.6,-39.4 68.4,-44.6 66.6,-48 58.8,-49.2 58.2,-45.4"), [1.6, 1.4, 1.6, 1.6, 1.4, 1.4])
BACK = smooth((-102, 6.2), (-93.5, 6.7), (-86, 7.8), (-78.1, 9.4), (-70, 11.5), (-62.6, 14.2), (-55, 17), (-47.6, 19.5), (-41, 21.5), (-36, 22.4))
FRONT = smooth((-105, 52.8), (-100.3, 53.7), (-90.3, 55.5), (-78.3, 57.9), (-70, 60.3), (-63, 61.3), (-57, 62.5), (-53, 68), (-48, 90))


def shell(b):
    d, side = flat(b, FRAME), np.abs(b.z)
    # slanted cuts for the rail at the front, under a straight ledge
    low = np.interp(b.y, [-26.8, -24.8, -23.6, -21.8, -19.9, -17.2], [8.4, 10.3, 10.5, 8.5, 8.5, 11.0])
    front_ = np.where(b.y > -17.2, 11.2 - 0.03 * np.clip(b.x - 151, 0, None), low)
    # it starts on a slope
    start = np.clip(b.x - 117.4 + 0.26 * (-17 - b.y), 0, None)
    front_ = np.maximum(front_, 11.4 - 1.1 * start)
    body = np.interp(b.y, [-110, -104, -103.4, -80, -52, -30, -20, -12.9, -12], [13.2, 13.4, 12.8, 13.0, 12.4, 11.9, 11.7, 11.7, 11.1])
    half = np.where(b.x > 112, front_, body)
    # thin around the trigger
    hand = ramp(86, 72, b.x + 0.3 * np.clip(-30 - b.y, 0, None))
    thin = ramp(-23.6, -29, b.y) * (1 - hand) * (1 - ramp(120, 126, b.x))
    half = half * (1 - thin) + 5.4 * thin
    rolled = hand * ramp(-15, -36, b.y)
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * rolled - d * (1 - rolled)
    wall = (side - half + half * (0.05 + 0.5 * rolled) * round_off(into / (0.8 + 9.6 * rolled))) * 0.86
    f = both(d, wall, 0.5)
    # softer edges around the opening at the back, where a finger goes
    hole, back = flat(b, WINDOW), ramp(82, 68, b.x)
    f = cut(f, hole, 1.8) * (1 - back) + cut(f, hole, 6) * back
    # the tail narrows toward its tip
    return both(f, np.hypot(np.maximum(8 - b.x, 0) * 0.9, b.z) - 11.4, 1.2)


# where the rough skin sits. the front and back pieces wrap all the way around, the others stay on their side
def rough(b):
    return np.min([flat(b, p) for p in PANELS], axis=0)


def frame(m):
    b = Block((-0.8, -110.8, -14), (166.6, -11.2, 14), 0.42)
    side = np.abs(b.z)
    f = shell(b)
    # the scooped area behind the trigger, deepest along its top and back
    scoop = flat(b, POCKET)
    f = cut(f, both(scoop, -f - 1.1 * ramp(-46, -26, b.y) - 0.35, 0.8), 0.25)
    # the raised collar around the magazine button
    collar = both(np.maximum(flat(b, RELEASE) - 1.3, b.y + 41.5 - 0.6 * np.abs(b.x - 61)), np.maximum(side - 12.0, 8 - side), 0.6)
    f = join(f, collar, 1.0)
    f = cut(f, both(rough(b) - 0.1, -f - 0.35), 0.05)
    outside = f
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 8.6, np.maximum(-15.8 - b.y, 6 - b.x), 0.5), 0.2)
    lean = b.x - 30.5 - 0.235 * (b.y + 109)
    wide = 0.4 * np.clip(-107 - b.y, 0, None)
    f = cut(f, both(both(side - 8.9 - wide, np.abs(lean) - 15.5 - wide, 3), b.y + 40, 0.5), 0.4)
    f = cut(f, both(both(side - 3.9, np.abs(b.x - 82.5) - 8, 0.3), np.abs(b.y + 24) - 9), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 15.6, b.z) - 5.2, 118 - b.x), 0.2)
    # pins with a ring around them, one at the back and one low on the grip
    for x, y, r in ((12, -15.95, 1.6), (12.4, -92.35, 1.35)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - r, -outside - 1.4), 0.05)
    # the seam where the back of the grip comes off
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 11.2 - 0.23 * (b.y + 109.6)) - 0.13, b.y + 103.6), -outside - 0.4), 0.03)
    f = cut(f, np.maximum(flat(b, RELEASE), 9.8 - side), 0.12)
    # the window on the right with the metal behind it
    f = cut(f, np.maximum(flat(b, level("54.6,-11 69.9,-11 69,-16.3 53.6,-16.3")), 8 - b.z), 0.08)
    # on the left: a shallow step around the levers, and their pockets
    f = cut(f, both(flat(b, dots("71.3,-24 74.2,-11 98,-11 96,-24")), -outside - 0.45 + 99 * (b.z > 0), 0.2), 0.08)
    f = cut(f, both(flat(b, dots("59.2,-16.9 61,-11 95.4,-11 93,-19.5 73.4,-19.6 73.1,-16.9")), b.z + 9.6, 0.2), 0.1)
    m["coated"].append(skin(b, f, 100000))
    for w in (1, -1):
        m["studs"].append(pin((12, -15.95, 10.4), 1.15, 0.3, w))
        m["studs"].append(pin((12.4, -92.35, 9.4), 1.0, 0.3, w))
    b = Block((52, -18, 6), (72, -10, 12), 0.3)
    m["steel"].append(skin(b, both(np.maximum(np.abs(b.x - 61.8) - 8.6, np.abs(b.y + 13.9) - 3.1), np.maximum(b.z - 10.7, 7 - b.z), 0.1), 1500))


# the rough skin itself, fine grain carved on each side alone so it doesn't mirror
def skins(m):
    for low, high in ((0, 13.8), (-13.8, 0)):
        b = Block((5, -106.8, low), (64, -35.6, high), 0.3)
        f = shell(b)
        g = both(both(f + 0.12 + grit(b, 0.16, 0.12), -f - 1.3), rough(b), 0.08)
        g = np.maximum(g, 1.45 - np.hypot(b.x - 12.4, b.y + 92.35))
        m["grip"].append(skin(b, g, 74000, 0.1))


# ---- levers, magazine button, trigger ----
def controls(m):
    # the little frame shaped one on the left
    b = Block((58, -18, -14), (97, -10.6, -8), 0.2)
    s = -b.z
    a = flat(b, rounded(dots("59.6,-16.3 61.6,-12.4 72.9,-12.4 72.6,-14.6 71.4,-16.4"), 0.4))
    f = both(a, np.maximum(s - 12.7 - 0.6 * np.maximum(a, -0.8), 9 - s), 0.1)
    f = cut(f, np.maximum(a + 1.15, 12.6 - s - 0.4 * (b.y + 15.6)), 0.05)
    m["hard"].append(skin(b, f, 5000))
    # the long one with slanted faces
    b = Block((72, -20.4, -15), (97, -11, -8), 0.2)
    s = -b.z
    a = flat(b, rounded(dots("74,-14.6 76.6,-12.5 94.2,-12.4 94.5,-14 92.6,-18.6 91.4,-19.3 74.2,-19.2"), 0.5))
    out = np.minimum(13.9 - 0.5 * np.abs(b.y + 14.9 + 0.12 * (b.x - 84)), 12.6 + 0.16 * (b.x - 74))
    f = both(a, np.maximum((s - out) * 0.9, 9 - s), 0.1)
    m["hard"].append(skin(b, f, 7000))
    # the magazine button, smooth on the right and ribbed on the left
    for w in (1, -1):
        z = sorted((w * 6.6, w * 14.4))
        b = Block((56.6, -51, z[0]), (70, -37, z[1]), 0.2)
        s, d = b.z * w, flat(b, RELEASE)
        f = both(d + 0.28, np.maximum(s - 12.3, 9 - s), 0.45)
        if w < 0:
            u = b.x * 0.9 - b.y * 0.42
            f = cut(f, np.maximum(np.maximum(np.abs((u / 1.25) % 1 - 0.5) * 1.25 - 0.28, 11.75 - s), d + 0.9), 0.08)
        # a wider foot inside the wall closes the gap around it
        m["hard"].append(skin(b, np.minimum(f, np.maximum(d - 0.5, np.abs(s - 9.5) - 0.6)), 6000))


BLADE = np.vstack([level("80,-22 82,-25 83,-27.6 92.5,-43.5"), line("93.4,-44.6 95.4,-45.2 97.2,-44.9 97.4,-44.1 96.2,-43.2 95,-41.8", 16), line("90.4,-30 89.8,-28 89.8,-26.2 90.3,-24.6", 8), level("90.6,-22")])


def trigger(m):
    b = Block((78, -47, -5), (99, -21, 5), 0.22)
    # flat front face with its edges cut off
    d = flat(b, BLADE)
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 3.7 + 0.5 * np.clip(d + 1.0, 0, 1), 0.2), 14000))


# ---- magazine ----
def magazine(m):
    b = Block((10, -112, -10), (68, -46, 10), 0.36)
    lean = b.x - 30.5 - 0.235 * (b.y + 109)
    f = both(both(np.abs(lean) - 14.9, np.abs(b.z) - 8.4, 4), np.maximum(b.y + 50 - 0.2 * lean, -111 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    b = Block((9.8, -119.6, -13), (53, -108, 13), 0.24)
    side = np.abs(b.z)
    pad = np.vstack([level("13.7,-108.9 13.2,-110.2 10.9,-114.9 10.8,-116.8 11.4,-118.4"), line("40,-118.1 47.6,-117 50.8,-115.2 51.8,-112 50.2,-108.4", 16)])
    # slanted sides on top, straight below a line
    f = both(flat(b, pad), side - np.interp(b.y, [-118.6, -117.6, -115.2, -114.9, -109], [11.2, 11.9, 12.0, 11.7, 10.4]), 0.25)
    f = both(f, np.hypot(np.clip(b.x - 42.5, 0, None), np.clip(side - 3, 0, None)) - 9.4, 0.2)
    m["magazine"].append(skin(b, f, 14000))


FILES = {"body": [slide, claw, barrel, frame, skins, controls, trigger], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("macro365", FILES, sys.argv[1], sys.argv[2:])
