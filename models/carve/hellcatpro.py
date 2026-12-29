# a springfield hellcat pro 3.7 osp, traced off the maker's photos of both sides. x runs from the tip of the tail to the muzzle, y up with
# zero at the middle of the barrel, z toward the right hand side. millimetres. use: python hellcatpro.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe, round_off, stipple
from plain import mirror, skin
from solid import Block, both, curve, cut, ramp, rounded
from staccatop import build, flat, pin
from stock import smooth

line = lambda text, n: curve(dots(text), n, closed=False)

# ---- slide ----
SLIDE = dots("6.1,-14.1 4.4,-13.2 5.2,-9 6,-3 7,2.2 7.6,5.4 8.5,7.8 9.6,9.4 10.6,10.35 162.2,10.35 163.6,8.8 164.6,6 165.2,2 165.2,-14.1")
DECK = dots("19,3.4 60.1,3.4 60.1,8.6 60.9,9.4 60.9,20 18.4,20 18.4,9.6 19,8.6")
LEAN = 0.135


# half width of the slide at every spot: flat sides, then two slants up to the top
def flank(b):
    knee = np.interp(b.x, [20, 100], [0.7, 3.8])
    side = np.where((b.y < -5.5) & (b.x > 60), 11.2, 11.05)
    slant = 7.8 + (8.45 - b.y) * 3.1 / (8.45 - knee)
    return np.minimum(np.minimum(side, slant), 7.8 - (b.y - 8.45) * 1.9).astype(np.float32)


# wide slanted channels with a narrow slot in each rib between them. first is where the back edge of the first one crosses y zero
def channels(b, f, half, first, count, top):
    u = b.x - LEAN * b.y - first
    k = np.clip(np.floor((u + 1.4) / 6.95), 0, count - 1)
    u = u - 6.95 * k
    band = np.maximum(np.maximum(-u, u - 4.1), np.maximum(b.y - top, -9.4 - b.y))
    f = cut(f, np.maximum(band, half - 0.8 - np.abs(b.z)), 0.08)
    # the slot gets narrower toward the bottom
    slot = np.maximum(np.abs(u - 5.5) - 0.25 - 0.045 * (b.y + 7.4), np.maximum(b.y - top + 0.7, -7.4 - b.y)) + 9 * (k == count - 1)
    return cut(f, np.maximum(slot, half - 0.6 - np.abs(b.z)), 0.05)


def slide(m):
    b = Block((3.4, -15, -12), (166.4, 11.2, 12), 0.42)
    az, half = np.abs(b.z), flank(b)
    f = both(flat(b, SLIDE), (az - half) * 0.85, 0.25)
    # the back corners are cut off, and the front ones by a longer slant
    back = b.x - np.interp(b.y, [-13.2, -9, -3, 2.2, 5.4, 7.8, 9.4], [4.4, 5.2, 6, 7, 7.6, 8.5, 9.6])
    f = both(f, (az - 10.1 - 0.8 * back) * 0.78, 0.08)
    f = both(f, (az - 9.4 - 0.29 * (165.2 - b.x) - 0.06 * np.clip(b.y + 5, 0, None)) * 0.95, 0.08)
    f = channels(b, f, half, 20.2, 6, 2.9)
    f = channels(b, f, half, 128.6, 4, 5.4)
    f = cut(f, flat(b, DECK), 0.1)
    # the opening on the right and over the top, down to a lower edge on the left
    port = both(both(76.2 - b.x, b.x - 103.9, 0.3), -4.9 - b.y, 2.6)
    f = cut(f, both(port, -b.z), 0.12)
    f = cut(f, both(both(76.2 - b.x, b.x - 103.9, 0.3), 6.2 - b.y, 1.5), 0.12)
    f = cut(f, np.maximum(np.hypot(b.x - 73, b.z) - 2.7, 9.0 - b.y), 0.1)
    # the long slot for the claw
    slot = np.where(b.x < 58.3, np.hypot(b.x - 58.3, b.y + 1.3) - 2.05, np.abs(b.y + 1.3) - 2.05)
    f = cut(f, np.maximum(np.maximum(slot, b.x - 77), 8.2 - b.z), 0.1)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 8.4, np.abs(b.x - 100) - 46), np.maximum(b.y - 6.6, -20 - b.y)), 0.2)
    f = cut(f, np.maximum(r - 7.1, 140 - b.x), 0.2)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 7.6) - 0.8, np.abs(b.y + 13.2) - 2.4), np.abs(b.x - 84) - 75))
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 13.6) - 2.5 + 0.55 * (b.y - 7.2), 7.15 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 158.8) - 2.7 + 0.55 * (b.y - 7.2), 7.15 - b.y), 0.05)
    # notches along the bottom on the left
    f = cut(f, both(both(np.abs(b.x - 85.6) - 5.4, b.y + 12.5, 0.6), b.z + 9), 0.1)
    f = cut(f, both(np.hypot(b.x - 131, b.y + 21) - 8.4, b.z + 9.8), 0.1)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 6.4, np.abs(b.y + 3.2) - 7.4, 1.2)) - 0.16, back - 0.7), 0.05)
    f = cut(f, np.maximum(r - 1.7, back - 1.0), 0.15)
    m["receiver"].append(skin(b, f, 88000))


# the claw on the right side of the slide
def claw(m):
    b = Block((57, -4, 7), (77.5, 1.4, 12), 0.22)
    f = both(both(np.abs(b.x - 67) - 8.2, np.abs(b.y + 1.3) - 1.75, 0.2), np.maximum(b.z - 10.6 - 0.1 * np.clip(b.x - 74, -9, 0), 8 - b.z), 0.25)
    m["hard"].append(skin(b, f, 5000))


def barrel(m):
    b = Block((75.5, -11, -11.6), (105, 11, 11.6), 0.32)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening
    f = both(both(np.abs(b.x - 90.35) - 13.25, both(b.y - 9.4, -4.6 - b.y, 0.2), 1.2), np.maximum(az - 10.55, (az * 0.6 + b.y * 0.8) - 10.65), 0.25)
    f = both(f, 6.4 - b.y - 99 * (b.z > 0), 0.1)
    m["steel"].append(skin(b, f, 11000))
    m["steel"].append(lathe([(165.9, 4.5), (167.1, 5.1), (167.6, 5.7), (167.4, 6.4), (166.7, 6.75), (163, 6.75), (162.6, 6.4), (130, 6.4)], -0.1))
    m["bore"].append(lathe([(135, 0), (135, 4.5), (165.9, 4.5)], -0.1))
    # the end of the spring rod with a rough rim
    b = Block((163, -23, -7), (168, -10, 7), 0.22)
    r = np.hypot(b.y + 16.4, b.z)
    turn = np.arctan2(b.z, b.y + 16.4)
    f = both(r - 5.5 - 0.12 * np.sign(np.sin(48 * turn)), np.maximum(b.x - 166.8, 163.5 - b.x), 0.5)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 3.4, 166.3 - b.x), 0.15), 7000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((17.6, 2.6, -12), (61.6, 11, 12), 0.26)
    az, half = np.abs(b.z), flank(b)
    d = flat(b, dots("19.12,3.5 59.98,3.5 59.98,8.6 60.7,9.4 60.7,10.35 18.6,10.35 18.6,9.6 19.12,8.6"))
    f = both(d, (az - half) * 0.85, 0.2)
    # its middle reaches into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(d - 0.35, np.maximum(az - 8.6, b.y - 8)))
    # shallow slots across the top in pairs
    for x, w in ((21.6, 0.5), (27.6, 1.0), (33.8, 0.5), (43.4, 0.5), (48.6, 1.0), (55.4, 1.0)):
        f = cut(f, both(np.abs(b.x - x) - w, 9.95 - b.y - np.clip(az - 7.2, 0, None) * 0.9 + 9 * (az > 9.5), 0.05), 0.08)
    # two screws near the edges, down in their pockets
    side = az - 6.9
    r = np.hypot(b.x - 38.9, side)
    f = cut(f, np.maximum(r - 3.05, 6.6 - b.y), 0.12)
    m["receiver"].append(skin(b, f, 26000))
    head = both(r - 2.7, np.maximum(b.y - 7.7, 6 - b.y), 0.4)
    head = cut(head, np.maximum(r - 1.2 - 0.2 * np.cos(6 * np.arctan2(side, b.x - 38.9)), 6.9 - b.y), 0.05)
    m["screws"].append(skin(b, head, 5000))


def rear(m):
    b = Block((8.4, 6.4, -10.4), (19.6, 15, 10.4), 0.2)
    az = np.abs(b.z)
    f = both(flat(b, dots("9.9,8.5 9.9,12.6 10.8,13.85 16.4,13.75 17.4,12.9 17.5,10.6 18.6,8.5")), (az - 9.4 + 0.3 * np.clip(b.y - 11.4, 0, None)) * 0.95, 0.2)
    foot = both(np.abs(b.x - 13.6) - 2.4 + 0.55 * (b.y - 7.2), np.maximum(np.maximum(7.2 - b.y, b.y - 9.4), az - 8.9), 0.05)
    f = np.minimum(f, foot)
    # a round bottomed notch
    f = cut(f, np.where(b.y > 11.9, az - 1.75, np.hypot(b.y - 11.9, b.z) - 1.75), 0.08)
    f = cut(f, both(np.abs((b.y / 0.8) % 1 - 0.5) * 0.8 - 0.17, b.x - 10.15) + 9 * ((b.y < 9) | (b.y > 12.6)), 0.03)
    m["sights"].append(skin(b, f, 16000))


def front(m):
    b = Block((150, 6.6, -8), (164.4, 14.6, 8), 0.18)
    az = np.abs(b.z)
    f = both(flat(b, dots("151,9.25 151.2,13.3 151.7,13.7 162.4,12.75 163.1,12 163.3,9.25")), az - 2.2, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 158.8) - 2.6 + 0.55 * (b.y - 7.2), np.maximum(np.maximum(7.2 - b.y, b.y - 10), az - 6.8), 0.05))
    dot = np.hypot(b.y - 11.6, b.z)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.7, b.x - 151.7), 0.05), 9000))
    m["bead"].append(skin(b, both(np.maximum(dot - 1.65, 0.75 - dot), np.abs(b.x - 151.5) - 0.35, 0.1), 2500))
    m["fiber"].append(skin(b, both(dot - 0.72, np.abs(b.x - 151.45) - 0.35, 0.1), 900))


# ---- frame ----
FRAME = np.vstack([dots("6,-14.4 4.4,-12.4 3,-13.2 1.2,-14.9 0.3,-16.6 0.1,-18.4 0.8,-20 2.2,-20.8 5,-21.3 10,-22.1 13.5,-23.4"), line("16.5,-25.4 19,-28.1 20.6,-31 21.4,-34 21.4,-36.4 20.4,-40.6 17.5,-49 14.5,-56.5 11,-65 8.5,-72.5 6.5,-80 5.5,-86 4.9,-93 4.9,-99", 50),
                   dots("5.2,-103 5.9,-106 7.2,-108 8.6,-107.6 10.2,-103.4 42.4,-103.4 43.2,-106 44.2,-107 46.2,-106.9 47.6,-106 48.5,-103"), line("48.7,-100 48.6,-96 49.3,-91.4 51,-87.6 52.8,-84.2 53.6,-80.4 54.2,-76.6 56,-72.2 57.8,-68.6 58.6,-64.4 59.5,-60 61.2,-56.4 63.2,-54 66,-52.2 69,-51.5 72,-52 75,-53.5 79,-55.3 82.6,-56", 80),
                   dots("101.4,-56"), line("104.5,-55.1 107,-53.5 109.5,-51 111.3,-48 112.4,-44.5 114.8,-34.6 115.6,-32.1 117,-30.3 119,-29.2 121,-28.8", 30), dots("145,-28.5 145.2,-27.3 148.6,-27.3 148.9,-28.4 158,-28.4 158.2,-27.2 161.4,-27.2 161.8,-28.4 164.2,-28.4 164.9,-27.8 165,-14.4")])
WINDOW = np.vstack([line("72,-40.4 72.8,-44 75,-47.4 78,-49.4 81.6,-50.2", 16), line("101,-50.2 104.5,-49.2 107.4,-46.8 109,-44 110.2,-38.6 110.6,-34.6 110.3,-32.4 109,-30.9 106.6,-30.1 104,-29.9", 30), line("90,-30.8 84,-31.5 79,-32.8 74.5,-35.4 72.6,-37.6", 14)])
PATCH = rounded(dots("31.6,-24 76.4,-24 75.4,-25.9 69.8,-29.6 66,-34 63.6,-38.3 61,-38.4 54,-37.6 41,-36 29.4,-35.4 30.4,-28.4"), [1.6, 0.8, 1, 4, 4, 1.4, 1.5, 4, 4, 1.8, 6])
INDEX = rounded(dots("106.4,-17.1 119.3,-17.1 118.3,-24.5 105,-24.8"), [2.4, 2.0, 2.2, 2.2])
EDGE = smooth((4, -36.5), (21.5, -38.6), (24, -41), (31, -43.6), (38, -46.5), (44, -50.2), (50, -52.9), (57, -54.4), (64, -54.9))
BACK = smooth((-103, 5.2), (-99, 4.9), (-93, 4.9), (-86, 5.5), (-80, 6.5), (-72.5, 8.5), (-65, 11), (-56.5, 14.5), (-49, 17.5), (-40.6, 20.4))
FRONT = smooth((-100, 48.7), (-91.4, 49.3), (-84.2, 52.8), (-76.6, 54.2), (-68.6, 57.8), (-60, 59.5), (-54, 63.2))
RAIL_Y, RAIL_Z = [-28.4, -27.2, -27.0, -25.2, -24.6, -24.4, -14.4], [8.2, 8.5, 7.8, 9.8, 9.9, 10.5, 10.7]


def shell(b):
    d, side = flat(b, FRAME), np.abs(b.z)
    # the front end is slimmer, with the rail's cuts running out on a slope
    front = np.maximum(np.interp(b.y, RAIL_Y, RAIL_Z).astype(np.float32), np.minimum(12.2 - 0.8 * np.clip(b.x - 119.8 + 0.12 * (b.y + 20), 0, None), 12.2))
    body = np.interp(b.y, [-103, -80, -50, -18.2, -17.0, -14.4], [12.5, 12.6, 12.5, 12.2, 12.5, 12.6]).astype(np.float32)
    hand = ramp(80, 60, b.x + 0.3 * np.clip(-30 - b.y, 0, None))
    half = np.where(b.x > 100, front, body)
    # thin around the trigger
    low = ramp(-27, -33, b.y) * (1 - hand)
    half = half * (1 - low) + 5.9 * low
    grip = ramp(-34, -46, b.y) * hand
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * grip - d * (1 - grip)
    rolled = hand * ramp(-15, -30, b.y)
    wall = (side - half + half * (0.06 + 0.48 * rolled) * round_off(into / (1.2 + 9.4 * rolled))) * 0.86
    f = both(d, wall, 0.7)
    f = cut(f, flat(b, WINDOW), 2.4)
    # the tail narrows toward its tip
    return both(f, np.hypot(np.maximum(9 - b.x, 0) * 0.9, b.z) - 12.2, 1.5)


# where the rough skin sits: around the grip, and the patches on both sides
def wrap(b):
    low = np.where(b.x < 10, -103.2, -100.3)
    return np.maximum(np.maximum(b.y - EDGE(b.x), low - b.y), b.x - 70)


def rough(b):
    side = 6 - np.abs(b.z)
    return np.minimum(wrap(b), np.maximum(np.minimum(flat(b, PATCH), flat(b, INDEX)), side))


def oval(b):
    u, v = (b.x - 58.5) * 0.99 - (b.y + 44.5) * 0.14, (b.x - 58.5) * 0.14 + (b.y + 44.5) * 0.99
    return np.hypot(np.maximum(np.abs(u) - 3.7, 0), v) - 3.2, u


def frame(m):
    b = Block((-0.8, -109, -13.4), (166, -11.6, 13.4), 0.42)
    f = shell(b)
    side = np.abs(b.z)
    # a shallow scoop under the rough patch
    f = cut(f, (np.sqrt(((b.x - 55) / 13) ** 2 + ((b.y + 38.4) / 2.4) ** 2 + ((side - 13) / 1.6) ** 2) - 1) * 1.8, 0.8)
    f = cut(f, both(rough(b) - 0.12, -f - 0.45), 0.05)
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 8.6, np.maximum(-16.4 - b.y, 6 - b.x), 0.5), 0.2)
    lean = b.x - 26.4 - 0.27 * (b.y + 103)
    wide = 0.4 * np.clip(-101 - b.y, 0, None)
    f = cut(f, both(both(side - 8.4 - wide, np.abs(lean) - 15.6 - wide, 3), b.y + 40, 0.5), 0.4)
    f = cut(f, both(both(side - 3.9, np.abs(b.x - 80) - 7.4, 0.3), np.abs(b.y + 26) - 9), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 16.4, b.z) - 5.9, 120 - b.x), 0.2)
    # pins with a ring around them, the big round one, and the seat for the magazine button
    for x, y, r in ((26.3, -28.7, 1.45), (73.3, -19.3, 1.45), (82.7, -23.9, 2.15)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - r, 10.4 - side), 0.05)
    f = cut(f, np.maximum(oval(b)[0] - 0.3, 9.2 - side), 0.15)
    # pockets on the left for the two levers
    f = cut(f, both(both(np.abs(b.x - 45.4) - 7.9, -20.4 - b.y, 2.2), b.z + 10.2), 0.2)
    f = cut(f, both(both(np.abs(b.x - 94.3) - 10.2, -23.4 - b.y, 2.6), b.z + 10.0), 0.2)
    m["coated"].append(skin(b, f, 104000))
    for w in (1, -1):
        m["studs"].append(pin((26.3, -28.7, 11.6), 1.05, 0.3, w))
        m["studs"].append(pin((73.3, -19.3, 11.6), 1.05, 0.3, w))
        m["steel"].append(pin((82.7, -23.9, 11.7), 1.95, 0.3, w))


# the rough skin itself, lumps that stand up out of a shallow bed
def skins(m):
    # half the grip at a time so the grain can be fine
    for low, high, where, count in (((3, -104.6, 0), (66, -36, 13.6), wrap, 78000), ((28, -40, 9), (78, -22.6, 13.4), rough, 22000), ((103.6, -26, 9), (121, -16, 13.4), rough, 8000)):
        b = Block(low, high, 0.3)
        f = shell(b)
        g = both(both(f - stipple(b, 0.36, 0.15) + 0.1, -f - 1.3), where(b), 0.1)
        p = skin(b, np.maximum(g, 0.3 - oval(b)[0]), count, 0.1)
        m["grip"] += [p, mirror(p, 2)]
    # a small flat plate for the print, low on the left
    b = Block((16, -100, -13.6), (35, -95, -9), 0.24)
    f, d = shell(b), both(np.abs(b.x - 25.3) - 8.0, np.abs(b.y + 97.4) - 1.5, 0.6)
    m["coated"].append(skin(b, both(both(f - 0.32, -f - 1.3), d, 0.15), 2500))


# ---- levers, magazine button, trigger ----
def controls(m):
    # the ribbed one at the back
    b = Block((36.6, -20, -14), (54, -13, -8), 0.2)
    s = -b.z
    f = both(both(np.abs(b.x - 45.4) - 6.1, np.abs(b.y + 16.5) - 2.1, 1.0), np.maximum(s - 12.9, 9.4 - s), 0.3)
    ribs = np.abs(((b.y + 16.5) / 1.15 + 0.5) % 1 - 0.5) * 1.15
    f = cut(f, np.maximum(np.maximum(0.33 - ribs, np.maximum(np.abs(b.x - 45.4) - 4.8, np.abs(b.y + 16.5) - 1.55)), 12.4 - s), 0.06)
    m["hard"].append(skin(b, f, 7000))
    # the big one in front with a ramp of steps for the thumb
    b = Block((83, -23, -15), (106, -13, -8), 0.2)
    s = -b.z
    out = np.interp(b.y, [-21.6, -20, -16.4, -14.8], [12.6, 14.0, 12.8, 12.6]) - 0.3 * ramp(98, 86, b.x)
    f = both(both(np.abs(b.x - 94.4) - 9.0, np.maximum(b.y + 14.7, -21.7 - b.y), 1.4), np.maximum(s - out, 9.2 - s), 0.3)
    ribs = np.abs((b.y / 1.05) % 1 - 0.5) * 1.05 - 0.22
    f = cut(f, np.maximum(np.maximum(ribs, out - 0.35 - s), np.maximum(97.2 - b.x + 0.5 * (b.y + 18), np.abs(b.y + 17.9) - 2.9)), 0.06)
    m["hard"].append(skin(b, f, 9000))
    # magazine button: smooth and flush on the right, raised and ribbed on the left
    for w in (1, -1):
        z = sorted((w * 6.4, w * 15))
        b = Block((50, -49.4, z[0]), (67, -39.6, z[1]), 0.2)
        s, (d, u) = b.z * w, oval(b)
        top = 12.15 if w > 0 else 13.2 + 0.55 * ramp(-1, 1.5, u)
        f = both(d + 0.12, np.maximum(s - top, 9.3 - s), 0.4)
        if w < 0:
            f = cut(f, np.maximum(np.maximum(np.abs((u / 1.1) % 1 - 0.5) * 1.1 - 0.25, top - 0.55 - s), np.maximum(-u, u - 5.6)), 0.08)
        m["hard"].append(skin(b, f, 6000))


SHOE = np.vstack([dots("78,-27 85.4,-27 85.4,-31.5"), line("86.6,-36.8 88.9,-42.6 91,-47 91.6,-48.6 91.2,-50 90.2,-50.5 88.4,-49.8 85.8,-47.8 83.6,-45", 24), line("82.4,-42.8 81,-42.7 79.6,-42.4 79,-41.4 79.5,-40.2 79.4,-39", 10), dots("76.4,-38.3 73.6,-38 73.3,-36 75,-33")])
BLADE = np.vstack([dots("84,-28 86.2,-28"), line("87.2,-33 89,-37 91.4,-40.8 93.8,-44 94.7,-46 94.2,-47.2 92.8,-47.3 91,-46", 20), dots("87,-42 84,-36")])


def trigger(m):
    b = Block((72, -52, -5), (96, -26, 5), 0.22)
    az = np.abs(b.z)
    f = cut(both(flat(b, SHOE), az - 3.6, 0.5), np.maximum(az - 1.6, flat(b, BLADE) - 0.3), 0.1)
    for x, y in ((80, -32.9), (83.8, -35.7)):
        f = cut(f, np.maximum(np.hypot(b.x - x, b.y - y) - 1.3, 3.1 - az), 0.05)
    m["trigger"].append(skin(b, f, 15000))
    m["trigger"].append(skin(b, both(flat(b, BLADE), az - 1.4, 0.4), 6000))
    for w in (1, -1):
        for x, y in ((80, -32.9), (83.8, -35.7)):
            m["studs"].append(pin((x, y, 3.3), 1.0, 0.2, w))


# ---- magazine ----
def magazine(m):
    b = Block((7, -106, -9), (60, -44, 9), 0.36)
    lean = b.x - 26.4 - 0.27 * (b.y + 103)
    f = both(both(np.abs(lean) - 15.1, np.abs(b.z) - 7.9, 4), np.maximum(b.y + 48 - 0.2 * lean, -105 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    b = Block((8, -110, -12), (44, -102, 12), 0.22)
    side = np.abs(b.z)
    f = both(flat(b, dots("10.7,-103 9.8,-107.5 10.3,-108.1 38,-108.2 40.8,-107.5 42.2,-105.9 41.9,-103")), side - 10.2 + 0.5 * np.clip(-106.7 - b.y, 0, None), 0.35)
    f = both(f, np.hypot(np.clip(b.x - 36.2, 0, None), np.clip(side - 4.2, 0, None)) - 6.05, 0.2)
    f = cut(f, np.maximum(np.abs(b.y + 103.9) - 0.2, 9.8 - side), 0.05)
    m["magazine"].append(skin(b, f, 14000))


FILES = {"body": [slide, claw, barrel, frame, skins, controls, trigger], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("hellcatpro", FILES, sys.argv[1], sys.argv[2:])
