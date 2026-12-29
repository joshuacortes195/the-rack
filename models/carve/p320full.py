# a full size sig p320, traced off the store photos of both sides. x runs from the tip of the tail to the muzzle, y up with zero at the
# middle of the barrel, z toward the right hand side. millimetres. use: python p320full.py folder [names]
import sys

import numpy as np

from caniksfx import dots, lathe, round_off
from plain import skin
from solid import Block, both, curve, cut, ramp, rounded
from staccatop import build, flat, grit
from stock import smooth

line = lambda text, n: curve(dots(text), n, closed=False)

# ---- slide ----
BOTTOM = -12.1
SLIDE = np.vstack([dots("15.8,-12.1 17.3,-5 19,3 19.9,8.2 20.9,9.5 22,9.95 199.3,9.95 200.5,8.8 201.2,6 201.2,-10.6 201.2,-20"), line("201.1,-21.4 200.4,-23.6 199.4,-24.9", 6), dots("199.62,-24.9 199.62,-12.1")])
DECK = dots("31.6,5.7 77.6,5.7 77.8,7 78.7,9 79.6,10 80.4,20 33,20 32.4,10 31.7,8")
PORT = rounded(dots("86.6,20 86.6,-2.9 117.3,-2.9 117.3,20"), [0.2, 0.8, 0.8, 0.2])


# half width of the slide at every spot: flat sides, a long slant up to the shoulder, then a small cut to the flat top
def flank(b):
    knee = np.interp(b.x, [19, 30, 75, 118, 152, 194.5, 200], [2.6, 2.2, 0, -2.4, -4.2, -5.7, -1])
    side = 12.6 - 0.16 * np.clip(b.x - 194.5, 0, None)
    slant = 10.9 + (8.3 - b.y) * (side - 10.9) / (8.3 - knee)
    return np.minimum(np.minimum(side, slant), 10.9 - (b.y - 8.3) * 0.7).astype(np.float32)


# slanted channels. first is where the back edge of the first one crosses the bottom of the slide, the front wall is the sharp one
def channels(b, f, half, first, wide, top):
    u = b.x - 0.615 * (b.y - BOTTOM) - first
    u = u - 5.33 * np.clip(np.floor(u / 5.33), 0, 6)
    floor = half - 0.85 + 0.85 * ramp(0.7, -0.1, u)
    return cut(f, np.maximum(np.maximum(-u, u - wide) * 0.85, np.maximum(b.y - top, floor - np.abs(b.z))), 0.05)


def slide(m):
    b = Block((14.6, -26, -13.4), (202.2, 11, 13.4), 0.42)
    az, half = np.abs(b.z), flank(b)
    # the nose carries on down in front of the frame and gets round
    half = np.where(b.y < BOTTOM, np.interp(b.y, [-25, -23.6, -20.5, -12], [5.4, 7.8, 10.2, 11.6]), half)
    f = both(flat(b, SLIDE), (az - half) * 0.9, 0.2)
    # slanted corners at the back
    back = b.x - np.interp(b.y, [-12.1, -5, 3, 8.2, 9.5], [15.8, 17.3, 19, 19.9, 20.9])
    f = both(f, (az - 11.0 - 0.7 * back) * 0.82, 0.08)
    f = channels(b, f, half, 22.2, 4.1, np.interp(b.x, [30, 67], [3.8, 2.6]))
    f = channels(b, f, half, 148.3, 4.0, np.interp(b.x, [155, 189], [-2.2, -3.4]))
    f = cut(f, flat(b, DECK), 0.1)
    # the opening on the right and over the top, down to a higher edge on the left
    d = flat(b, PORT)
    f = cut(f, both(d, -b.z), 0.1)
    f = cut(f, both(d, 6.1 - b.y, 0.3), 0.1)
    # the hollow slope behind it
    scoop = flat(b, dots("86.8,10.6 84.3,9.3 82.2,7.6 81.2,5.2 80,3.6 79.8,1 81.6,-1 84.4,-2.6 86.8,-2.95"))
    f = cut(f, np.maximum(scoop, 12.7 - 0.5 * (b.x - 79.4) - b.z), 0.1)
    # the long slot for the claw, with a dark hole at its back end
    slot = np.hypot(b.x - np.clip(b.x, 70.6, 100), b.y - 1.8) - 2.4
    f = cut(f, np.maximum(np.maximum(slot, b.x - 87), 8.6 - b.z), 0.06)
    # hollow inside for the barrel and its spring
    r = np.hypot(b.y, b.z)
    f = cut(f, np.maximum(np.maximum(az - 9.4, np.abs(b.x - 110) - 74), np.maximum(b.y - 5.6, -24 - b.y)), 0.2)
    f = cut(f, np.maximum(r - 7.5, 170 - b.x), 0.15)
    f = cut(f, np.maximum(np.hypot(b.y + 17.4, b.z) - 5.3, 180 - b.x), 0.15)
    # the rails it runs on, so no light comes through over the frame
    f = np.minimum(f, np.maximum(np.maximum(np.abs(az - 8.4) - 1.0, np.abs(b.y + 12) - 2.2), np.abs(b.x - 108.25) - 91.25))
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 24.2) - 3.2 + 0.4 * (b.y - 8.1), 8.1 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 194.2) - 2.5 + 0.4 * (b.y - 8.6), 8.6 - b.y), 0.05)
    # notches along the bottom: one on the right, two on the left
    f = cut(f, np.maximum(flat(b, dots("94.6,-12.6 96.5,-10.2 107.3,-10.2 109.2,-12.6")), 10.6 - b.z), 0.05)
    for d in (dots("97.6,-13 97.6,-10.2 108,-10.2 110.4,-13"), dots("146.4,-12.6 149.4,-10.3 158,-10.3 161,-12.6")):
        f = cut(f, np.maximum(flat(b, d), b.z + 10.6), 0.05)
    # the plate in the back
    f = cut(f, np.maximum(np.abs(both(az - 6.2, np.abs(b.y + 3) - 8.6, 2)) - 0.16, back - 0.7), 0.05)
    f = cut(f, np.maximum(r - 1.7, back - 1.0), 0.15)
    m["receiver"].append(skin(b, f, 100000))


# the claw on the right side of the slide
def claw(m):
    b = Block((71, -1.4, 7), (87.6, 5, 13), 0.2)
    f = both(both(np.abs(b.x - 79.5) - 7.2, np.abs(b.y - 1.8) - 2.1, 0.2), np.maximum(b.z - 12.0 + 0.5 * np.clip(b.x - 80, 0, None), 8 - b.z), 0.2)
    f = cut(f, np.maximum(np.abs(b.x - 77.3 - 0.22 * (b.y - 1.8)) - 0.3, 11.6 - b.z), 0.1)
    m["hard"].append(skin(b, f, 5000))


def barrel(m):
    b = Block((85.6, -11, -13), (119, 11, 13), 0.32)
    az = np.abs(b.z)
    # a flat sided block with slanted shoulders fills the opening. its top drops a little toward the front
    down = 0.025 * np.clip(b.x - 87, 0, None)
    f = both(both(np.abs(b.x - 101.95) - 15.5, both(b.y - 9.3 + down, -4 - b.y, 0.2), 0.3), np.maximum(az - 11.7, az * 0.72 + (b.y + down) * 0.69 - 13.6), 0.2)
    f = both(f, 5.4 - b.y - 99 * (b.z > 0), 0.1)
    m["hard"].append(skin(b, f, 9000))
    # the bright ring at the muzzle
    m["steel"].append(lathe([(201.3, 4.5), (202.6, 5.0), (203.2, 5.5), (203.15, 6.2), (202.7, 6.65), (198, 6.65), (197.6, 6.3), (150, 6.3)], 0))
    m["bore"].append(lathe([(165, 0), (165, 4.5), (201.3, 4.5)], 0))
    b = Block((196, -24, -7), (203.4, -11, 7), 0.22)
    r = np.hypot(b.y + 17.4, b.z)
    f = both(r - 5.0, np.maximum(b.x - 201.9, 197 - b.x), 0.5)
    m["hard"].append(skin(b, cut(f, np.maximum(r - 2.6, 201.3 - b.x), 0.15), 5000))


# ---- optic plate and sights ----
def plate(m):
    b = Block((30.8, 4.4, -13), (81, 10.8, 13), 0.26)
    az, half = np.abs(b.z), flank(b)
    d = flat(b, dots("31.72,5.8 77.5,5.8 77.7,7.05 78.6,9.05 79.4,9.95 32.5,9.95 31.82,8"))
    f = both(d, (az - half) * 0.9, 0.15)
    # its middle reaches into the slide so no light comes through the seam
    f = np.minimum(f, np.maximum(d - 0.35, np.maximum(az - 9.2, b.y - 9.7)))
    # two bright screws down in round pockets
    r = np.hypot(b.x - 47.6, az - 5.7)
    f = cut(f, np.maximum(r - 3.5, 7.0 - b.y), 0.12)
    f = cut(f, np.maximum(np.hypot(b.x - 47.6, np.where(az > 5.7, 0.55, 1) * (az - 5.7)) - 4.1, 9.0 - b.y), 0.3)
    m["receiver"].append(skin(b, f, 22000))
    head = both(r - 2.9, np.maximum(b.y - 8.7 + 0.08 * r * r, 6.2 - b.y), 0.3)
    head = cut(head, np.maximum(r - 1.3 - 0.22 * np.cos(6 * np.arctan2(az - 5.7, b.x - 47.6)), 7.2 - b.y), 0.05)
    m["screws"].append(skin(b, head, 6000))


def rear(m):
    b = Block((19.6, 7.2, -10.4), (33, 15.2, 10.4), 0.2)
    az = np.abs(b.z)
    # a wide tower with its front half hanging over the plate
    half = 7.6 - 0.4 * np.clip(b.y - 10, 0, None)
    f = both(flat(b, dots("20.9,8.7 22.9,13.3 23.6,14.1 30.9,14.3 31.7,13.6 31.9,11.2 28.8,10.4 28.4,8.7")), (az - half) * 0.93, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 24.2) - 3.23 + 0.4 * (b.y - 8.1), np.maximum(np.maximum(8.05 - b.y, b.y - 9.6), az - 9.4), 0.05))
    f = cut(f, both(az - 1.8, 11.2 - b.y, 0.3), 0.08)
    # a glowing dot on each side of the notch, on the slanted back
    back = b.x - np.interp(b.y, [8.7, 13.3], [20.9, 22.9])
    dot = np.hypot(b.y - 11.8, az - 4.2)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.2, back - 0.5), 0.05), 16000))
    m["bead"].append(skin(b, both(np.maximum(dot - 1.15, 0.6 - dot), np.abs(back - 0.5) - 0.4, 0.05), 3500))
    m["fiber"].append(skin(b, both(dot - 0.56, np.abs(back - 0.5) - 0.4, 0.1), 1400))


def front(m):
    b = Block((187, 8, -8), (200, 15.4, 8), 0.18)
    az = np.abs(b.z)
    f = both(flat(b, dots("188,10.7 188.1,11.5 189.4,14.6 196.6,14.3 198,13.5 199,11.6 199.1,10.9 196.7,10.7")), az - 1.9, 0.2)
    f = np.minimum(f, both(np.abs(b.x - 194.2) - 2.53 + 0.4 * (b.y - 8.6), np.maximum(np.maximum(8.55 - b.y, b.y - 11), az - 1.9 - 6.0 * (b.y < 9.9)), 0.05))
    back = b.x - np.interp(b.y, [11.5, 14.6], [188.1, 189.4])
    dot = np.hypot(b.y - 12.8, b.z)
    m["sights"].append(skin(b, cut(f, np.maximum(dot - 1.2, back - 0.5), 0.05), 9000))
    m["bead"].append(skin(b, both(np.maximum(dot - 1.15, 0.6 - dot), np.abs(back - 0.5) - 0.4, 0.05), 2500))
    m["fiber"].append(skin(b, both(dot - 0.56, np.abs(back - 0.5) - 0.4, 0.1), 900))


# ---- frame ----
FRAME = np.vstack([line("15.5,-12.4 14.6,-13.2 13.5,-16 11.6,-18.9 9,-21.5 6,-23.7 3,-25.1 0.3,-25.9 0.05,-26.6 1.4,-28.5 3.6,-29.6 8,-30.8 12,-32.2 15.5,-34.8 18.2,-38 19.8,-42 20.4,-46 20.4,-50.6", 60),
                   line("20,-52.5 18.5,-57 16.3,-62 14,-67.5 11.4,-74 8.8,-82 6.5,-90 4.8,-98 3.6,-106 2.9,-113 2.85,-118", 40), line("2.9,-121.6 3.7,-123.6 6,-124.5 11.2,-125", 8),
                   dots("12.2,-122.6 14,-117.5 15.2,-116.2 35.6,-116.2 36.9,-117.2 38.4,-120.9 39.8,-121.5"), line("49.5,-120.9 52.5,-119.9 54.3,-118 55,-115.8", 8), line("56.5,-107 59.5,-92 62,-81 63.8,-71.2", 16),
                   line("63.6,-70 65.3,-64.2 68,-61.2 72,-59.9 80,-60.7 88,-61.6 95,-61.5 110,-60.5 119.6,-59.95", 50), line("120.9,-59.4 121.5,-58.3 121.4,-56.5 120.7,-52.5", 8), dots("120.6,-39.6"),
                   line("121.2,-38 123.4,-35.4 126.4,-33.9 130,-33.4", 12), dots("146.7,-33.4 146.7,-31 152.4,-31 152.4,-33.4 156.7,-33.4 156.7,-31 162.5,-31 162.5,-33.4 166.8,-33.4 166.8,-31 172.4,-31 172.4,-33.4 176.7,-33.4 176.7,-31 182.2,-31 182.2,-33.4 186.6,-33.4 186.6,-31 192.3,-31 192.3,-33.5 196.3,-33.7 197,-32.6 198.7,-25.2 199.6,-23 199.6,-12.2 16,-12.2")])
WINDOW = np.vstack([line("108,-32.7 110.6,-32.9 113.6,-34.2 116.5,-36.9 118.2,-40.4 118.6,-44 118.1,-50 117.2,-55 115.9,-57.1 113.4,-57.9", 40), line("100,-58.2 90,-58.6 82,-57.2 76,-53.8 71.8,-49 69.8,-45 69.7,-41.5 70.9,-37.6 73.4,-35 77,-33.7 82,-33.2 90,-32.9", 60)])
PANELS = [rounded(dots("27.4,-54.6 32,-54.6 50.5,-59.2 57.4,-65 56.6,-73 51,-107 48.6,-116.9 42,-116.9 38.7,-112 13,-112 13.4,-108 18,-85 23.6,-66"), [1.6, 2, 4, 4, 3, 3, 2.6, 2.6, 2, 1.4, 1, 3, 3]),
          dots("22.4,-50.8 22.6,-54 22,-57 18.5,-70 14,-85 10.5,-103 8.4,-116 6.6,-118.6 0,-118.6 0,-60 12,-50.4"), dots("64.6,-70.2 60.4,-74.8 57.5,-90 53.7,-108 52.3,-114 52.8,-115.6 62,-116 68,-70.2")]
RELEASE = rounded(dots("59.9,-50.4 63,-50.7 68.3,-56.6 66.6,-59.4 58.2,-60.4 57.7,-57.6"), [1.3, 1.6, 1.6, 1.8, 1.6, 1.4])
BACK = smooth((-122, 2.9), (-113, 2.9), (-106, 3.6), (-98, 4.8), (-90, 6.5), (-82, 8.8), (-74, 11.4), (-67.5, 14), (-62, 16.3), (-57, 18.5), (-51, 20.3))
FRONT = smooth((-119, 54.2), (-107, 56.5), (-92, 59.5), (-81, 62), (-71, 63.8), (-66, 65), (-62, 71), (-57, 95))
# the line where the front of the frame steps in, and where the rail's groove starts
STEP = dots("111.4,-32.6 118,-21.3 210,-21.3 210,-40 111.4,-40")
GROOVE = dots("121.6,-32 128.9,-24.9 210,-24.9 210,-40 121.6,-40")


def shell(b):
    d, side = flat(b, FRAME), np.abs(b.z)
    # a slope runs along under the step, then the undercut for a light
    front_ = 13.2 - 0.5 * np.clip(-flat(b, STEP), 0, 3.6)
    under = np.interp(b.y, [-33.8, -30.7, -30.2, -28.6, -25.8, -24.9], [8.4, 10.4, 10.5, 8.8, 8.8, 9.4])
    front_ = np.where(flat(b, GROOVE) < 0, np.minimum(front_, under), front_)
    front_ = np.minimum(front_, np.interp(b.y, [-33.8, -31.6], [8.4, 14]))
    body = np.interp(b.y, [-125, -100, -62, -40, -22, -13, -12.2], [14.4, 14.6, 14.2, 13.4, 13.3, 13.2, 12.6])
    half = np.where(b.x > 111, front_, body)
    # thin around the trigger
    hand = ramp(88, 73, b.x + 0.3 * np.clip(-40 - b.y, 0, None))
    thin = ramp(-31, -37, b.y) * (1 - hand) * (1 - ramp(122, 128, b.x))
    half = half * (1 - thin) + 6.2 * thin
    rolled = hand * ramp(-20, -46, b.y)
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * rolled - d * (1 - rolled)
    wall = (side - half + half * (0.05 + 0.5 * rolled) * round_off(into / (0.8 + 11 * rolled))) * 0.86
    f = both(d, wall, 0.6)
    # softer edges around the opening at the back, where a finger goes
    hole, back = flat(b, WINDOW), ramp(84, 69, b.x)
    f = cut(f, hole, 1.8) * (1 - back) + cut(f, hole, 6) * back
    # a shallow hollow for the thumb over the grip
    u, v = (b.x - 47) * 0.98 - (b.y + 44.4) * 0.2, (b.x - 47) * 0.2 + (b.y + 44.4) * 0.98
    f = cut(f, (np.sqrt((u / 17) ** 2 + (v / 4.4) ** 2 + ((side - 13.9) / 1.7) ** 2) - 1) * 1.7, 0.7)
    # the tail narrows toward its tip
    return both(f, np.hypot(np.maximum(10 - b.x, 0), b.z) - 12.6, 1.2)


# where the rough skin sits. the front and back pieces wrap all the way around, the others stay on their side
def rough(b):
    return np.min([flat(b, p) for p in PANELS], axis=0)


def frame(m):
    b = Block((-0.8, -126, -15.2), (200.6, -11.4, 15.2), 0.42)
    side = np.abs(b.z)
    f = shell(b)
    f = cut(f, both(rough(b) - 0.1, -f - 0.35), 0.05)
    # little ridges down the front of the trigger guard
    f = np.minimum(f, both(np.maximum(b.x - 121.6 + 1.1 * np.abs(((b.y + 39) / 1.85) % 1 - 0.5) * 2, 119.4 - b.x), np.maximum(side - 5.6, np.abs(b.y + 45.6) - 6.4), 0.1))
    outside = f
    # the trough the slide runs in and the room for the magazine
    f = cut(f, both(side - 9.6, np.maximum(-17 - b.y, 14 - b.x), 0.5), 0.2)
    lean = b.x - 29 - 0.21 * (b.y + 118)
    f = cut(f, both(both(side - 10.4, np.abs(lean) - 17, 3), b.y + 48, 0.5), 0.4)
    f = cut(f, both(both(side - 3.9, np.abs(b.x - 85) - 8, 0.3), np.abs(b.y + 32) - 10), 0.3)
    f = cut(f, np.maximum(np.hypot(b.y + 17.4, b.z) - 5.9, 118 - b.x), 0.2)
    f = cut(f, np.maximum(flat(b, RELEASE), 11.2 - side), 0.12)
    # right side: the window with the bright metal behind it, the bed of the small lever, and the round pin
    right = 99 * (b.z < 0)
    f = cut(f, np.maximum(flat(b, dots("53.7,-17.8 64.3,-17.7 65,-15.7 70.7,-15.7 70.9,-21.9 53,-22")), -outside - 1.6) + right, 0.08)
    f = cut(f, both(flat(b, dots("43,-13 47,-13 47.6,-16.4 50,-18.2 51.6,-18.2 51.6,-21.4 47.6,-21.4 46,-20.4")), -outside - 0.7) + right, 0.15)
    f = cut(f, np.maximum(flat(b, dots("46.6,-11 59.4,-11 59.4,-16.9 48.4,-16.9 46.6,-14")), 10.6 - b.z), 0.1)
    pin = np.hypot(b.x - 105.5, b.y + 21.5)
    f = cut(f, np.maximum(pin - 4.2, 10 - b.z), 0.08)
    # left side: beds for the two levers
    f = cut(f, np.maximum(flat(b, dots("43.4,-11 47.2,-20 49,-21.2 61,-21 65.2,-11")), -outside - 0.8) - right + 99, 0.15)
    f = cut(f, both(np.abs(b.x - 54) - 6.6, np.maximum(b.z + 10.4, -17.9 - b.y), 0.4), 0.1)
    f = cut(f, np.maximum(flat(b, LEVER) - 0.35, b.z + 11.2), 0.1)
    m["coated"].append(skin(b, f, 112000))
    b = Block((51, -24, 7), (73, -13, 13), 0.3)
    m["stainless"].append(skin(b, both(flat(b, dots("53.7,-17.8 64.3,-17.7 65,-15.7 70.7,-15.7 70.9,-21.9 53,-22")) - 0.4, np.maximum(b.z - 12.4, 8 - b.z), 0.1), 1500))
    # the round pin with a flat on top
    b = Block((100, -27, 8), (111, -16, 14), 0.2)
    pin = np.hypot(b.x - 105.5, b.y + 21.5)
    f = both(pin - 4.0, np.maximum(b.z - 12.9, 9 - b.z), 0.2)
    m["coated"].append(skin(b, cut(f, np.maximum(-19 - b.y, 11.6 - b.z), 0.05), 5000))


# the rough skin itself, fine grain carved on each side alone so it doesn't mirror
def skins(m):
    for low, high in ((0, 15.2), (-15.2, 0)):
        b = Block((2, -119.4, low), (65, -50, high), 0.3)
        f = shell(b)
        g = both(both(f + 0.12 + grit(b, 0.17, 0.12), -f - 1.3), rough(b), 0.08)
        m["grip"].append(skin(b, g, 78000, 0.1))


# ---- levers, magazine button, trigger ----
LEVER = rounded(dots("87.3,-15 88.4,-13.7 101,-12.9 113.2,-12.9 115.2,-14 114.4,-16 108.6,-24.8 106,-26.2 103.5,-25.4 101.2,-22 87.6,-21.3"), [0.8, 0.5, 1, 1, 0.9, 2, 2, 2, 2, 1.2, 0.8])


def controls(m):
    # the small one that sticks out near the back, on both sides
    for w, x in ((1, 47.5), (-1, 48.6)):
        z = sorted((w * 8.6, w * 17.2))
        b = Block((x - 1, -18, z[0]), (x + 13, -11, z[1]), 0.2)
        s, u = b.z * w, b.x - x
        d = flat(b, dots("0,-12.3 7.2,-12.3 7.6,-13.6 11.2,-14.6 10.6,-16.5 0.8,-16.4") + [x, 0])
        out = 15.6 - 0.5 * np.abs(b.y + 14.6)
        f = both(d, np.maximum((s - out) * 0.9, 9.4 - s), 0.3)
        f = cut(f, np.maximum(np.abs(b.y + 15.0) - 0.18, out - 0.5 - s), 0.05)
        m["hard"].append(skin(b, f, 6000))
    # the big takedown lever on the left, ribbed at the back
    b = Block((86, -28, -17), (117, -11.6, -9), 0.22)
    s = -b.z
    out = 15.4 - 0.5 * ramp(99, 104, b.x)
    f = both(flat(b, LEVER), np.maximum(s - out, 10 - s), 0.4)
    ribs = np.maximum(np.maximum(np.abs(((b.y + 17.4) / 1.75) % 1 - 0.5) * 1.75 - 0.4, out - 0.55 - s), np.maximum(b.x - 101 - 0.4 * (b.y + 18), np.abs(b.y + 17.4) - 3.4))
    m["hard"].append(skin(b, cut(f, ribs, 0.12), 12000))
    # the magazine button, smooth with a step on the right and ribbed on the left
    for w in (1, -1):
        z = sorted((w * 6.6, w * 15.6))
        b = Block((56.4, -62, z[0]), (70, -49, z[1]), 0.2)
        s, d = b.z * w, flat(b, RELEASE)
        out = 12.9 if w > 0 else 14.0
        f = both(d + 0.28, np.maximum(s - out, 9.4 - s), 0.45)
        if w > 0:
            f = cut(f, both(np.maximum(63.4 + 0.18 * (b.y + 54) - b.x, b.y + 54.2), out - 0.7 * ramp(68, 63.4, b.x) - s, 0.1), 0.05)
        else:
            u = b.x * 0.95 + b.y * 0.1
            f = cut(f, np.maximum(np.maximum(np.abs((u / 1.3) % 1 - 0.5) * 1.3 - 0.28, out - 0.55 - s), d + 1.0), 0.08)
        # a wider foot inside the wall closes the gap around it
        m["hard"].append(skin(b, np.minimum(f, np.maximum(d - 0.5, np.abs(s - 10.9) - 0.6)), 6000))


BLADE = np.vstack([dots("81,-29 81.8,-33.4"), line("83.6,-35.4 84.4,-38 84.4,-43 86,-49 88.5,-53.4 91.5,-55.8 95,-56", 24), line("95.4,-55.5 93.1,-54.8 90.6,-52.3 88.1,-48 87.1,-43 87.3,-38 88.6,-33.4", 24), dots("89,-29")])


def trigger(m):
    b = Block((79, -57, -5), (98, -28, 5), 0.22)
    # rounded across the front
    d = flat(b, BLADE)
    m["trigger"].append(skin(b, both(d, np.abs(b.z) - 3.6 * np.sqrt(np.clip(1 - np.clip(d + 1.4, 0, 1.4) ** 2 / 4, 0, 1)), 0.4), 14000))


# ---- magazine ----
def magazine(m):
    b = Block((8, -122, -12), (72, -54, 12), 0.38)
    lean = b.x - 29 - 0.21 * (b.y + 118)
    f = both(both(np.abs(lean) - 16.4, np.abs(b.z) - 9.9, 4), np.maximum(b.y + 58 - 0.2 * lean, -118 - b.y), 0.4)
    m["steel"].append(skin(b, f, 9000))
    b = Block((10, -129, -15), (55, -115.4, 15), 0.24)
    side = np.abs(b.z)
    pad = np.vstack([dots("12.6,-122.5 11.2,-126.4 12.3,-127.5 40,-127.7"), line("47,-127.3 51,-126.3 53,-124.8 53.6,-122.8 53.4,-121 52.4,-120.2", 14), dots("50,-120.2 46,-121.1 39.6,-121.8 38.1,-121 36.4,-117.3 35.3,-116.5 15.6,-116.5 14.4,-117.5")])
    # the raised part sits a little further in than the floor
    f = both(flat(b, pad), side - np.interp(b.y, [-127.6, -126.6, -122.5, -122.1, -116.4], [13.3, 14.1, 14.1, 13.4, 13.2]), 0.25)
    f = both(f, np.hypot(np.clip(b.x - 43, 0, None), np.clip(side - 4, 0, None)) - 10.6, 0.2)
    # closed inside, so no light comes through the gap under the grip
    f = np.minimum(f, both(flat(b, dots("16,-116.2 48,-116.2 52,-119.4 52,-123 16,-123")), np.hypot(np.clip(b.x - 43, 0, None), np.clip(side - 1.5, 0, None)) - 9, 0.2))
    m["magazine"].append(skin(b, f, 16000))


FILES = {"body": [slide, claw, barrel, frame, skins, controls, trigger], "mag": [magazine], "plate": [plate], "rear": [rear], "front": [front]}

if __name__ == "__main__":
    build("p320full", FILES, sys.argv[1], sys.argv[2:])
