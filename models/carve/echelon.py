# a springfield echelon 4.0f, traced off the maker's photo of the right side. x runs from the tip of the tail to the muzzle, y up with zero
# at the middle of the barrel, z toward the right hand side. millimetres. use: python echelon.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe, round_off, stipple
from plain import mirror, skin
from solid import Block, both, curve, cut, ramp, rounded
from staccatop import build, flat, pin
from stock import smooth

line = lambda text, n: curve(dots(text), n, closed=False)

# ---- slide ----
SLIDE = dots("4.1,-12.7 3.9,-5 3.4,1.5 3.5,4.6 4.3,6.8 5.8,8.6 8,10.7 169.6,10.7 171.8,9.9 173.7,8.1 174.6,6 174.6,-12.7")
DECK = dots("24.5,3.6 71.3,3.6 71.3,8.2 72.2,9.6 72.2,20 25.7,20 25.7,9.6 24.5,8.2")


# half width of the slide at every spot: flat sides, then two slants up to the top
def flank(b):
    knee = np.interp(b.x, [4, 24, 173], [2.4, 3.7, 3.8])
    slant = 7.9 + (8.4 - b.y) * 3.4 / (8.4 - knee)
    return np.minimum(np.minimum(11.3, slant), 7.9 - (b.y - 8.4) * 1.6).astype(np.float32)


# slanted cuts with a flat floor. first is where the back edge of the first one crosses y zero, low is where they stop
def cuts(b, f, half, first, pitch, count, wide, lean, low, top, deep, soft):
    u = b.x - lean * b.y - first
    u = u - pitch * np.clip(np.floor((u + 1.4) / pitch), 0, count - 1)
    band = both(np.maximum(-u, u - wide) * 0.92, low - b.y, soft)
    return cut(f, np.maximum(np.maximum(band, b.y - top), half - deep - np.abs(b.z)), 0.08)


def slide(m):
    b = Block((2.6, -13.6, -12), (175.6, 11.4, 12), 0.42)
    az, half = np.abs(b.z), flank(b)
    f = both(flat(b, SLIDE), (az - half) * 0.85, 0.25)
    back = b.x - np.interp(b.y, [-12.7, -5, 1.5, 4.6, 6.8, 8.6], [4.1, 3.9, 3.4, 3.5, 4.3, 5.8])
    f = both(f, (az - 9.8 - 0.75 * back) * 0.8, 0.08)
    f = both(f, (az - 9.2 - 0.9 * (174.6 - b.x)) * 0.75, 0.08)
    # a sunk panel at the back and a longer one in front, both run out to nothing toward the muzzle
    near = both(9.2 - b.x + 0.05 * b.y, -10.9 - b.y, 1.4)
    f = cut(f, np.maximum(near, 11.3 - 0.9 * ramp(25, 12, b.x) - az), 0.2)
    far = both(110 - b.x, -7.6 - b.y + 0.045 * (b.x - 113), 3)
    sunk = 11.3 - 1.0 * ramp(162, 126, b.x)
    f = cut(f, np.maximum(far, sunk - az), 0.2)
    f = cuts(b, f, half, 29.2, 9.4, 3, 6.5, 0.405, -20, 20, 0.75, 0)
    f = cuts(b, f, sunk, 122.0, 9.4, 4, 5.7, 0.44, -4.7, 8.4, 0.75, 1.4)
    f = cut(f, flat(b, DECK), 0.1)
    # shallow steps across the top
    f = cut(f, both(np.maximum(np.abs(((b.x - 127) / 9.4) % 1 - 0.5) * 9.4 - 3.1, np.abs(b.x - 141.1) - 18.8), 10.35 - b.y, 0.05), 0.1)
    # the opening on the right and over the top, down to a lower edge on the left
    span = both(77.8 - b.x, b.x - 105.6, 0.3)
    f = cut(f, both(both(span, -4.6 - b.y, 2.6), -b.z), 0.12)
    f = cut(f, both(both(span, 6.0 - b.y, 1.5), 9.2 - b.y - 99 * (b.z > -9)), 0.12)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 77) - 1.6, 9.9 - b.y), az - 3), 0.1)
    # the long slot for the claw, with a slant into the opening
    slot = np.where(b.x < 60.2, np.hypot(b.x - 60.2, b.y + 1.7) - 1.95, np.abs(b.y + 1.7) - 1.95)
    f = cut(f, np.maximum(np.maximum(slot, b.x - 79), 8.2 - b.z), 0.1)
    f = cut(f, np.maximum(np.maximum(half - 0.9 * (b.x - 75.2 - 0.3 * np.clip(b.y - 3, 0, None)) - b.z, b.x - 79), np.abs(b.y - 1.6) - 6), 0.1)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 8.4, np.abs(b.x - 105) - 52), np.maximum(b.y - 6.6, -20 - b.y)), 0.2)
    f = cut(f, np.maximum(r - 7.1, 140 - b.x), 0.2)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 7.6) - 0.8, np.abs(b.y + 12.0) - 2.4), np.abs(b.x - 88) - 80))
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 14.8) - 3.7 + 0.6 * (b.y - 6), 5.95 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 167.2) - 2.9 + 0.5 * (b.y - 7.3), 7.25 - b.y), 0.05)
    # a notch along the bottom for the slide lever
    f = cut(f, both(both(np.abs(b.x - 92.9) - 7.0, b.y + 10.7, 0.3), 9.6 - az), 0.1)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 6.2, np.abs(b.y + 2.8) - 7.2, 1.2)) - 0.16, back - 0.7), 0.05)
    f = cut(f, np.maximum(r - 1.7, back - 1.0), 0.15)
    m["receiver"].append(skin(b, f, 92000))


# the claw on the right side of the slide
def claw(m):
    b = Block((60, -4.4, 7), (76.4, 1, 12), 0.22)
    top = 10.9 - 0.35 * ramp(71.8, 72.1, b.x)
    f = both(both(np.abs(b.x - 68.2) - 7.2, np.abs(b.y + 1.7) - 1.72, 0.2), np.maximum(b.z - top, 8 - b.z), 0.2)
    m["hard"].append(skin(b, f, 5000))


def barrel(m):
    b = Block((77.6, -11, -11.8), (107, 11, 11.8), 0.32)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening
    f = both(both(np.abs(b.x - 92.2) - 13.2, both(b.y - 9.7, -4.4 - b.y, 0.2), 1.2), np.maximum(az - 10.7, (az * 0.6 + b.y * 0.8) - 10.6), 0.25)
    m["steel"].append(skin(b, both(f, 6.2 - b.y - 99 * (b.z > 0), 0.1), 11000))
    m["steel"].append(lathe([(174.4, 4.5), (175.6, 5.1), (176.2, 5.7), (176.0, 6.3), (175.3, 6.65), (171, 6.65), (170.6, 6.4), (138, 6.4)]))
    m["bore"].append(lathe([(142, 0), (142, 4.5), (174.4, 4.5)]))
    # the end of the spring rod with a rough rim
    b = Block((172, -23, -6), (176, -10, 6), 0.22)
    r = np.hypot(b.y + 16.6, b.z)
    f = both(r - 4.4 - 0.12 * np.sign(np.sin(40 * np.arctan2(b.z, b.y + 16.6))), np.maximum(b.x - 175.0, 172.5 - b.x), 0.4)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 2.7, 174.5 - b.x), 0.15), 6000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((23.6, 2.8, -12), (73.2, 11.4, 12), 0.26)
    az, half = np.abs(b.z), flank(b)
    f = both(flat(b, dots("24.62,3.7 71.18,3.7 71.18,8.2 72.05,9.6 72.05,10.7 25.85,10.7 25.85,9.6 24.62,8.2")), (az - half) * 0.85, 0.2)
    # its middle reaches into the slide so no light comes through the seam
    f = np.minimum(f, both(np.abs(b.x - 47.9) - 23.6, np.maximum(np.maximum(az - 8.6, b.y - 8), 3.3 - b.y)))
    # the slanted cuts of the slide run up into its edge
    f = cut(f, np.maximum(np.maximum(np.min([np.abs(b.x - x) for x in (33.8, 43.2, 52.6)], axis=0) - 3.1, b.y - 4.7), half - 0.75 - az), 0.08)
    for x in (34.4, 44.6):
        f = cut(f, both(np.abs(b.x - x) - 3.2, 10.3 - b.y - 0.9 * np.clip(az - 5, 0, None), 0.05), 0.1)
    # two screws near the edges, down in their pockets
    side = az - 7.0
    r = np.hypot(b.x - 52.6, side)
    f = cut(f, np.maximum(r - 2.95, 6.2 - b.y), 0.12)
    m["receiver"].append(skin(b, f, 26000))
    head = both(r - 2.6, np.maximum(b.y - 7.3, 5.8 - b.y), 0.4)
    head = cut(head, np.maximum(r - 1.2 - 0.2 * np.cos(6 * np.arctan2(side, b.x - 52.6)), 6.5 - b.y), 0.05)
    m["screws"].append(skin(b, head, 5000))


def rear(m):
    b = Block((4.6, 5, -10.4), (24.4, 17, 10.4), 0.22)
    az = np.abs(b.z)
    shape = np.vstack([dots("5.9,8.6 7.7,15.4 8.3,15.95 14.4,15.4"), line("14.9,14.6 15.7,13.6 17.2,13", 6), dots("20,12.6 22.4,12 23,11.2 23,10.4 21.9,8.6")])
    # its shoulders lean in above a line that drops in front
    edge = np.interp(b.x, [6, 14.4, 16.4, 23], [12.4, 12.2, 10.6, 9.8])
    f = both(flat(b, shape), (az - 9.2 + 0.6 * np.clip(b.y - edge, 0, None)) * 0.86, 0.15)
    f = np.minimum(f, both(np.abs(b.x - 14.8) - 3.6 + 0.6 * (b.y - 6), np.maximum(np.maximum(6 - b.y, b.y - 9), az - 9), 0.05))
    # a round bottomed notch
    f = cut(f, np.where(b.y > 13.6, az - 1.75, np.hypot(b.y - 13.6, b.z) - 1.75) + 9 * (b.x > 17), 0.08)
    f = cut(f, both(np.abs((b.y / 0.8) % 1 - 0.5) * 0.8 - 0.17, b.x - 6.15 - 0.265 * (b.y - 8.6)) + 9 * ((b.y < 9.4) | (b.y > 14.8)), 0.03)
    m["sights"].append(skin(b, f, 18000))


def front(m):
    b = Block((158.6, 6.6, -8), (172.4, 17, 8), 0.18)
    az = np.abs(b.z)
    f = both(flat(b, dots("159.6,9.5 160.1,15.1 160.5,15.8 169.9,14.7 170.6,13.9 171.3,9.5")), az - 2.2 + 0.25 * np.clip(b.y - 14, 0, None), 0.2)
    f = np.minimum(f, both(np.abs(b.x - 167.2) - 2.8 + 0.5 * (b.y - 7.3), np.maximum(np.maximum(7.3 - b.y, b.y - 10), az - 7.2), 0.05))
    dot, face = np.hypot(b.y - 12.9, b.z), b.x - 159.6 - 0.09 * (b.y - 9.5)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.7, face - 0.7), 0.05), 9000))
    m["bead"].append(skin(b, both(np.maximum(dot - 1.65, 0.75 - dot), np.abs(face - 0.5) - 0.35, 0.1), 2500))
    m["fiber"].append(skin(b, both(dot - 0.72, np.abs(face - 0.45) - 0.35, 0.1), 900))


# ---- frame ----
FRAME = np.vstack([dots("5.6,-13 4,-11 2.5,-12 0.6,-14 -0.3,-16 -0.2,-18 1,-19.7 3,-20.5 6,-21.1"), line("10,-22.5 13.5,-24.8 16.3,-28 17.8,-31.5 17.8,-34 17.2,-37 15,-45.5 12.8,-51 10.5,-55 6.5,-60.5 4,-64.5 1,-70.5 -1.5,-77.5 -3.8,-84.5 -5.3,-91.5 -6.7,-99 -7.1,-102.4", 80),
                   dots("-7.8,-104 -7.6,-107 -6.3,-110 -4.5,-112.2 0,-114.3 15,-114.7 38.4,-113.9 41.6,-111.8 43.4,-108.5 43.4,-104.5"), line("45,-97.5 47.5,-89 50,-80.5 52.8,-71.5 55.6,-62.5 57.2,-57.8 59,-55 61.5,-53.7 65,-52.9 68.6,-53.1 73,-54 77,-55.4 82.4,-56.8 88,-57.4", 80),
                   dots("109.5,-56.8 112.3,-57.5 116.4,-57.7 117.6,-56.2"), line("117.4,-53.2 116.5,-50 116.2,-46.4 116.6,-42.4 117.4,-38.4 118.4,-35.2 120.2,-32.6 123.2,-31.1 127.4,-30.4", 30),
                   dots("141,-30.2 141.1,-28.2 145.8,-28.2 145.9,-30.2 150.7,-30.2 150.8,-28.2 155.6,-28.2 155.7,-30.2 160.5,-30.2 160.6,-28.2 165.4,-28.2 165.7,-30 167.4,-30.2 169.8,-29.3 171.5,-27.4 172.3,-24.2 173.2,-21.2 174.3,-19.2 174.4,-13")])
WINDOW = np.vstack([line("71,-42 71.9,-45 74.2,-48.2 78,-50.7 82,-51.9", 16), line("104.4,-52.1 107.6,-51.6 110.4,-50 112.2,-47.4 113.4,-43.4 114.4,-38.8 114.4,-35.6 112.6,-32.8 109.4,-30.7 105.4,-29.9", 36), line("82,-30.1 78,-31.1 75,-33.2 73,-36 71.4,-39.4", 14)])
PATCH = rounded(dots("28.8,-22.6 72.6,-22.6 73.4,-24.8 70,-32.8 66,-34.6 53.3,-37.9 49.6,-36.9 37,-36.1 27.2,-31.9 26.2,-30.2"), [2, 1.2, 1, 2, 3, 2, 4, 3, 1, 1])
INDEX = rounded(dots("108.4,-15.6 127.7,-15.6 124.8,-23.5 105,-23.5"), [0.8, 0.8, 2, 0.8])
# the step in front of the trigger where the slim front end starts
STEP = dots("131.4,-10 131.2,-13.6 124.2,-23.6 124.2,-40 190,-40 190,-10")
EDGE = smooth((0, -34), (17.2, -37), (20, -39.8), (26, -43.1), (32, -46.3), (38, -49.8), (44, -53.1), (50, -55), (60, -55.6))
BACK = smooth((-112, -7.6), (-102.4, -7.1), (-99, -6.7), (-91.5, -5.3), (-84.5, -3.8), (-77.5, -1.5), (-70.5, 1), (-64.5, 4), (-60.5, 6.5), (-55, 10.5), (-51, 12.8), (-45.5, 15), (-37, 17.2))
FRONT = smooth((-108, 43.4), (-104.5, 43.4), (-97.5, 45), (-89, 47.5), (-80.5, 50), (-71.5, 52.8), (-62.5, 55.6), (-55, 59))
SEAM = smooth((-114, 0.6), (-107, 2), (-95, 4.6), (-82, 8), (-67, 12.8), (-56, 16.5), (-50, 18.2))
RAIL_Y, RAIL_Z = [-30.2, -28.4, -28.2, -24.9, -24.6, -22, -20.2, -13], [8.6, 9.0, 8.2, 10.3, 10.4, 10.4, 11.5, 11.7]


def shell(b):
    d, side = flat(b, FRAME), np.abs(b.z)
    front = np.interp(b.y, RAIL_Y, RAIL_Z).astype(np.float32)
    front = np.maximum(front, 12.6 + 0.8 * flat(b, STEP))
    body = np.interp(b.y, [-113, -100, -80, -50, -16.6, -15.4, -13], [14.6, 14.2, 14.0, 13.6, 13.0, 13.3, 13.4]).astype(np.float32)
    hand = ramp(80, 60, b.x + 0.3 * np.clip(-30 - b.y, 0, None))
    half = np.where(b.x > 100, np.minimum(front, 13.0), body)
    # a flat hollow for the finger above the trigger
    half = half - 1.1 * ramp(0.4, -0.8, flat(b, dots("106,-14.6 130,-14.6 125.6,-24.4 101,-29.6")))
    low = ramp(-27, -34, b.y) * (1 - hand)
    half = half * (1 - low) + 6.2 * low
    grip = ramp(-34, -46, b.y) * hand
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * grip - d * (1 - grip)
    rolled = hand * ramp(-15, -30, b.y)
    wall = (side - half + half * (0.06 + 0.48 * rolled) * round_off(into / (1.2 + 9.8 * rolled))) * 0.86
    f = both(d, wall, 0.7)
    f = cut(f, flat(b, WINDOW), 2.2)
    # the tail narrows toward its tip
    return both(f, np.hypot(np.maximum(9 - b.x, 0) * 0.9 * (b.y > -40), b.z) - 13.4 - 9 * (b.y < -40), 1.5)


# where the rough skin sits: around the grip, and the patches on both sides
def wrap(b):
    return np.maximum(np.maximum(b.y - EDGE(b.x), -108.6 - b.y), b.x - 66)


def rough(b):
    return np.minimum(wrap(b), np.maximum(np.minimum(flat(b, PATCH), flat(b, INDEX)), 6 - np.abs(b.z)))


# the magazine button is a leaning rounded square. grow makes it bigger
def square(b, grow=0.0):
    u, v = (b.x - 59.5) * 0.966 - (b.y + 47.3) * 0.259, (b.x - 59.5) * 0.259 + (b.y + 47.3) * 0.966
    return both(np.abs(u) - 5.3 - grow, np.abs(v) - 3.3 - grow, 5.0)


def frame(m):
    b = Block((-8.8, -115.6, -15.2), (175.4, -10.2, 15.2), 0.42)
    f = shell(b)
    side = np.abs(b.z)
    # two long creases over the magazine button
    for x, y, tall in ((47, -39.6, 1.7), (44, -45.8, 1.0)):
        u, v = (b.x - x) * 0.98 - (b.y - y) * (0.17 if tall > 1.5 else 0.36), (b.x - x) * (0.17 if tall > 1.5 else 0.36) + (b.y - y)
        f = cut(f, (np.sqrt((u / 15) ** 2 + (v / tall) ** 2 + ((side - 14) / 1.7) ** 2) - 1) * 1.4, 0.8)
    f = cut(f, both(rough(b) - 0.12, -f - 0.45), 0.05)
    # the thin line where the back of the grip comes off
    strap = np.maximum(b.x - SEAM(b.y), b.y + 47.2 + 0.7 * (b.x - 15))
    f = cut(f, both(np.abs(strap) - 0.16, -f - 1.0), 0.05)
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 8.8, np.maximum(-15.6 - b.y, 6 - b.x), 0.5), 0.2)
    lean = b.x - 18.4 - 0.29 * (b.y + 113)
    wide = 0.4 * np.clip(-111.5 - b.y, 0, None)
    f = cut(f, both(both(side - 10.6 - wide, np.abs(lean) - 17.6 - wide, 3), b.y + 42, 0.5), 0.4)
    f = cut(f, both(both(side - 3.9, np.abs(b.x - 80) - 7, 0.3), np.abs(b.y + 26) - 9), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 16.6, b.z) - 4.9, 130 - b.x), 0.2)
    # rings around the pins, the big round button, the levers and the small print plate
    f = cut(f, np.maximum(np.hypot(b.x - 62.7, b.y + 38.8) - 1.45, 10.4 - side), 0.05)
    f = cut(f, np.maximum(np.hypot(b.x - 97.1, b.y + 20) - 4.5, 11.4 - side), 0.08)
    f = cut(f, both(square(b, 0.45), 11.3 - side, 0.1), 0.2)
    f = cut(f, both(both(np.abs(b.x - 44.2) - 6.6, -17.4 - b.y, 1.0), 11.2 - side), 0.3)
    print_ = both(np.abs(b.x - 60.2 - 0.35 * (b.y + 18)) - 6.6, np.abs(b.y + 17.9) - 1.5, 0.4)
    f = cut(f, both(np.maximum(print_ - 0.55, -print_), 12.3 - side), 0.05)
    m["coated"].append(skin(b, f, 110000))
    for w in (1, -1):
        m["studs"].append(pin((62.7, -38.8, 13.0), 1.1, 0.3, w))


# the rough skin itself, lumps that stand up out of a shallow bed
def skins(m):
    # half the grip at a time so the grain can be fine
    for low, high, where, count in (((-9, -110, 0), (62, -35, 15.2), wrap, 84000), ((25, -39, 10), (75, -21.4, 14.4), rough, 24000), ((103.6, -25, 9), (129, -14.4, 14.4), rough, 9000)):
        b = Block(low, high, 0.3)
        f = shell(b)
        g = both(both(f - stipple(b, 0.36, 0.15) + 0.1, -f - 1.3), where(b), 0.1)
        if where is wrap:
            strap = np.maximum(b.x - SEAM(b.y), b.y + 47.2 + 0.7 * (b.x - 15))
            g = cut(g, np.abs(strap) - 0.2)
        p = skin(b, g, count, 0.1)
        m["grip"] += [p, mirror(p, 2)]


# ---- levers, buttons, trigger ----
def controls(m):
    # the small lever at the back, a flat bar with a ledge
    b = Block((36, -18.2, 9), (53, -11.6, 15), 0.2)
    f = both(both(np.abs(b.x - 44.2) - 5.0, np.maximum(b.y + 12.9, -16.2 - b.y), 0.7), np.maximum(b.z - np.where(b.y > -14.2, 13.0, 13.9), 9.6 - b.z), 0.25)
    lever = skin(b, f, 5000)
    # the edge of the slide lever that shows in front of it
    b = Block((85, -14.6, 9), (101, -10, 13), 0.2)
    f = both(both(np.abs(b.x - 93.9) - 5.8, np.abs(b.y + 12.4) - 1.5, 0.3), np.maximum(b.z - 11.5, 9.4 - b.z), 0.2)
    edge = skin(b, f, 3000)
    # the big round one, with a flat sunk into its top
    b = Block((91.6, -25.4, 10.4), (102.6, -14.6, 14), 0.2)
    r = np.hypot(b.x - 97.1, b.y + 20)
    f = both(r - 4.15, np.maximum(b.z - 13.1 + 1.3 * ramp(-17.75, -17.55, b.y), 11 - b.z), 0.15)
    disc = skin(b, f, 6000)
    # magazine button with a rough middle
    b = Block((52, -53, 6), (67, -41.6, 15.6), 0.2)
    d = square(b)
    f = both(d, np.maximum(b.z - 14.1, 11.4 - b.z), 0.4)
    f = np.maximum(f, np.where(d < -0.75, b.z - 14.2 + stipple(b, 0.36, 0.17), -9))
    button = skin(b, f, 14000)
    for p in (lever, edge, disc, button):
        m["hard"] += [p, mirror(p, 2)]


SHOE = np.vstack([dots("77,-27.4 84.6,-27.4 84.5,-34 85.4,-40.2"), line("86.6,-46.2 87.8,-50.2 87.6,-51.4 85.6,-51.6 84.4,-50.4", 14), dots("81,-45.4 77.8,-40.2 77.6,-37.4 77,-36.8 73.6,-36.1 75,-33")])
BLADE = np.vstack([dots("83.6,-29 84.8,-33.4 88,-40.4"), line("91.6,-47.1 91.8,-48.2 90.8,-48.9 88.2,-48.6", 12), dots("86,-44 83.6,-36")])


def trigger(m):
    b = Block((72.4, -53, -5), (93, -26.4, 5), 0.22)
    az = np.abs(b.z)
    f = cut(both(flat(b, SHOE), az - 3.6, 0.35), np.maximum(az - 1.6, flat(b, BLADE) - 0.3), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 80.4, b.y + 34.6) - 1.25, 3.1 - az), 0.05)
    m["trigger"].append(skin(b, f, 14000))
    m["trigger"].append(skin(b, both(flat(b, BLADE), az - 1.4, 0.3), 6000))
    for w in (1, -1):
        m["studs"].append(pin((80.4, -34.6, 3.3), 1.0, 0.2, w))


# ---- magazine ----
def magazine(m):
    b = Block((-2, -117, -11), (52, -46, 11), 0.36)
    lean = b.x - 18.4 - 0.29 * (b.y + 113)
    f = both(both(np.abs(lean) - 17.0, np.abs(b.z) - 10.0, 4), np.maximum(b.y + 50 - 0.2 * lean, -116 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    # the floor, a flared foot with a rough patch on each side
    b = Block((1.6, -122.4, -15.4), (46, -111.4, 15.4), 0.24)
    side = np.abs(b.z)
    out = 11.6 + 2.6 * np.clip((-114.4 - b.y) / 3.4, 0, 1) - 0.5 * np.clip(-120 - b.y, 0, None)
    f = both(flat(b, dots("4.6,-114.9 3.2,-120.4 3.9,-121.4 38.6,-121.2 42,-120.2 44.3,-117.6 44.6,-113.6 40,-114.6")), side - out, 0.4)
    f = both(f, np.hypot(np.clip(b.x - 34.4, 0, None), np.clip(side - 4.4, 0, None)) - 10.0, 0.3)
    rough_ = flat(b, dots("9.4,-116.8 30.6,-116.8 27,-120 12.4,-120"))
    f = np.maximum(f, np.where(rough_ < 0, side - out + stipple(b, 0.36, 0.17), -9))
    m["magazine"].append(skin(b, f, 24000))


FILES = {"body": [slide, claw, barrel, frame, skins, controls, trigger], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("echelon", FILES, sys.argv[1], sys.argv[2:])
