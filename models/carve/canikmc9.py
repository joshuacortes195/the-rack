# a canik mete mc9, traced off the maker's side photos. x runs from the back of the slide to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side. millimetres
import sys

import numpy as np

from caniksfx import Shape, dots, lathe, plus, round_off, run, stipple
from plain import glue, skin
from solid import Block, both, curve, cut, ramp, rod, rounded
from stock import smooth

# ---- outlines, all in the side view ----
FRAME = Shape(np.vstack([
    dots("0.3,-13.9 0.1,-17.3 0.4,-23.1 0.9,-24.1 1.8,-24.9 3.2,-25.4 6.1,-26 8.5,-26.9 10.8,-28.3 12.4,-29.8 14.1,-32 15.5,-35 16,-37.5 16.1,-40.8 15.7,-43.2"),
    curve(dots("15,-46.4 12.4,-52.3 9.4,-58.6 6.3,-65.1 3.7,-71.1 1.9,-76.3 1.2,-79.5 0.7,-84.3 0.5,-92.1"), 40, closed=False),
    dots("0.8,-93.1 1.7,-93.9 6.6,-96 8.6,-96.6 11.5,-96.7 12.2,-93.5 41,-93.6 49.2,-92.9 50.1,-91.6 50.8,-89.4 51.5,-88.1 56.4,-71.7 59.7,-59.9 60.5,-58.5 61.6,-57.3 62.6,-56.5 64.2,-55.7 66.2,-55.2 68.8,-55.3 70.3,-55.7 75.1,-57.7 79.7,-58.7 96.5,-59.1 100,-59.8 101.9,-59.8 103.5,-59.5 105.3,-58.8 106.9,-57.7 108.3,-56.6 109.5,-55.1 110.6,-53 111.1,-51.7 111.4,-50 111.4,-37.3 111.5,-33.7 111.9,-32 112.8,-30.5 114.5,-29.1 116.9,-28.6 121.4,-28.5 122,-28.1 122.3,-26.3 122.8,-25.8 126.2,-25.8 126.5,-26.4 127,-27.7 127.7,-28.4 131.5,-28.5 132,-28.1 132.4,-26.2 132.9,-25.8 136.1,-25.8 136.5,-26.5 136.9,-27.7 137.6,-28.4 141.5,-28.5 142.1,-28.1 142.5,-26.3 143.1,-25.8 146,-25.8 146.4,-26.8 146.8,-27.8 147.8,-28.5 149.1,-28.7 150.8,-28.1 151.5,-27.3 151.8,-26.6 152.2,-23.5 152.2,-13.9")]))
WINDOW = Shape(dots("101.1,-54.9 103.4,-54.1 105.1,-52.9 106.3,-51.2 107,-48.9 107,-34.8 106.7,-33.6 106.1,-32.3 105.3,-31.3 104.3,-30.4 102.5,-29.5 100.9,-29.1 82,-29.1 77,-30 73.5,-31.7 71.4,-33.5 70.3,-35.6 69.9,-37.9 69.8,-45.9 70.2,-47.6 71.2,-49.9 72.4,-51.4 74.1,-52.8 76.4,-54.1 79.1,-54.7"))
SLIDE = Shape(dots("0.2,-13.8 0.2,3.2 1.4,8.3 2,9.7 2.9,10.3 154,10.3 154.7,9.4 154.9,7.7 154.9,-7 154.6,-16.5 154.1,-22.2 153.4,-23.1 152,-23.5 150.8,-23.5 150.8,-13.8"))
PANEL = Shape(rounded(dots("23.9,-50 53,-55.8 49.4,-65 41.4,-89.6 14,-89.7 14.6,-86"), [1.4, 2, 6, 1.4, 1.4, 3]))
SEAM = smooth((-97, 8.0), (-82, 11.9), (-70.7, 15.0), (-60.7, 17.6), (-53.7, 19.4), (-46, 21.5))
STOP = Shape(np.vstack([dots("43.9,-15.2 72,-15.1 80,-15.8"), curve(dots("85.9,-16.4 88.4,-18.2 89.2,-20.9 88.2,-23.7 85.4,-25 83.2,-24.8"), 24, closed=False), dots("77,-23.4 73,-22.4 69.4,-22 43,-22.1 42,-21.2")]))
TRIGGER = Shape(dots("92.4,-28.6 89.9,-33.5 88.9,-36.8 88.2,-41 88.2,-45.1 88.7,-48.6 89.7,-51.8 90.2,-53.5 89.5,-54.3 89,-54.5 87.4,-54.3 85.9,-53.8 84.5,-52.8 83.7,-51.8 82.2,-49.8 80.5,-46.7 79.2,-43 78.5,-39.2 77.4,-38.6 77.1,-37.8 77.2,-36.5 76.3,-36.1 73.3,-34.2 74.6,-32 77,-30 80,-28.6"))
BLADE = Shape(dots("86,-34 88.7,-36.8 89.2,-37.6 89,-41.7 89.3,-45.1 90.1,-48 92,-51.8 92.1,-52.4 91.5,-53.3 90.2,-53.5 87,-52 85,-44"))
BASE = Shape(dots("11.6,-100 12.3,-93.7 41,-93.8 49.1,-93.1 49.1,-93.5 47.8,-97.4 47.1,-98.3 45.2,-99 41.5,-99.6 14.2,-100.1"))
# the back and front edge of the grip, and its half width, on the way down
BACK = smooth((-92, 0.5), (-84.3, 0.7), (-79.5, 1.2), (-76.3, 1.9), (-71.1, 3.7), (-65.1, 6.3), (-58.6, 9.4), (-52.3, 12.4), (-46.4, 15))
FRONT = smooth((-100, 47), (-92, 50), (-88.1, 51.5), (-59.9, 59.7), (-52, 62))
GRIP = smooth((-100, 12.5), (-80, 12.6), (-60, 12.6), (-46, 12.2), (-34, 11.6), (-24, 12.0), (-14, 11.8))
RAIL_Y, RAIL_Z = [-28.6, -25.8, -23.9, -21.0, -20.8, -19.6, -18.5, -14], [7.7, 7.9, 10.4, 10.4, 8.6, 8.9, 11.4, 11.4]
LEAN = 0.302


# how far a spot is from the middle of the magazine, going forward
def lean(b):
    return b.x - 29.9 - LEAN * (b.y + 93)


# ---- the frame ----
def frame(b):
    d = FRAME(b)
    side = np.abs(b.z)
    hand = ramp(78, 58, b.x + 0.3 * np.clip(-30 - b.y, 0, None))
    guard = ramp(-26.5, -30.5, b.y) * (1 - hand) * (b.x < 117)
    front = np.maximum(np.interp(b.y, RAIL_Y, RAIL_Z).astype(np.float32), 11.5 - 0.42 * np.clip(b.x - 112.5, 0, None))
    half = GRIP(b.y) * hand + front * (1 - hand)
    half = half * (1 - guard) + 6.2 * guard
    # round front and back on the grip, only a soft edge everywhere else
    back = ramp(42, 26, b.x + LEAN * (-60 - b.y))
    grip = ramp(-48, -58, b.y) * hand
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * grip - d * (1 - grip)
    hand = hand * ramp(-15, -30, b.y)
    deep = 1.2 + hand * (4 + 5.4 * back * (1 - grip) + 5.6 * grip)
    pull = 0.10 + hand * (0.24 + 0.22 * back + 0.28 * grip * (1 - back))
    wall = (side - half + half * pull * round_off(into / deep)) * 0.86
    f = both(d, wall, 0.7)
    f = cut(f, WINDOW(b), 1.2)
    # the tail over the hand narrows toward its tip
    f = both(f, np.hypot(np.maximum(9 - b.x, 0) * 0.8, b.z) - 12.1, 1.5)
    # hollows for the thumb and the web of the hand
    f = cut(f, (np.sqrt(((b.x - 42) / 24) ** 2 + ((b.y + 37) / 11) ** 2 + ((side - 15.4) / 4.6) ** 2) - 1) * 4.6, 1.6)
    # thin grooves across the front of the guard
    for i in range(5):
        f = cut(f, both(np.hypot(b.x - 111.5, b.y + 37.7 + 3.0 * i) - 0.6, 90 - b.x), 0.1)
    # pockets: slide stop, takedown lever, and the flat for the small print
    f = cut(f, both(STOP(b) - 0.5, 10.6 - side, 0.1), 0.2)
    f = cut(f, both(both(np.abs(b.x - 93.45) - 3.0, np.abs(b.y + 18.8) - 5.6, 0.4), 9.8 - side), 0.2)
    label = both(np.abs(b.x - 29.1 - 0.15 * (b.y + 18.6)) - 10.0, np.abs(b.y + 18.6) - 2.85, 0.9)
    f = cut(f, both(label, -f - 0.32), 0.05)
    f = cut(f, both(np.maximum(np.abs(label + 0.35) - 0.16, label), -f - 0.5), 0.05)
    # round pocket behind the magazine button
    f = cut(f, both(np.hypot(np.maximum(np.abs(b.x - 59.6) - 1.2, 0), b.y + 48.5) - 4.7, 10.6 - side, 0.3), 0.4)
    # pin holes
    for x, y in ((23.6, -30.9), (100.1, -24.3)):
        f = cut(f, both(np.hypot(b.x - x, b.y - y) - 1.75, 9.5 - side), 0.2)
    f = cut(f, np.hypot(b.x - 6.0, b.y + 84.0) - 1.2, 0.25)
    # the slide runs in a shallow trough, and the magazine goes up the middle
    f = cut(f, both(side - 8.4, np.maximum(-15.6 - b.y, 6 - b.x), 0.5), 0.2)
    f = cut(f, both(both(side - 9.8, np.abs(lean(b)) - 16.9, 3), np.maximum(wall + 1.6, b.y + 60), 0.5), 0.4)
    return f


# the rough patches on the front and the back of the grip
def front_patch(b):
    side = np.abs(b.z)
    return both(both(side - 8.8, both(b.y + 65.8 + 0.4 * side, -89.6 - b.y + 0.22 * side, 0.8), 1), FRONT(b.y) - 6 - b.x, 0.5)


def back_patch(b):
    wide = np.interp(b.y, [-86, -78, -73, -68, -66, -47], [4.1, 4.8, 6.6, 9.6, 10.0, 9.7]).astype(np.float32)
    return both(both(np.abs(b.z) - wide, both(b.y + 46.8, -84.5 - b.y, 0.5), 1.4), b.x - BACK(b.y) - 7, 0.4)


def frame_part():
    b = Block((-1, -98, -14.5), (155, -12.5, 14.5), 0.42)
    f = frame(b)
    f = cut(f, both(np.maximum(PANEL(b) - 0.3, 5 - np.abs(b.z)), -f - 0.45), 0.05)
    f = cut(f, both(front_patch(b) - 0.25, -f - 0.45), 0.05)
    strap = both(b.x - SEAM(b.y), b.y + 43.6)
    f = cut(f, both(np.abs(strap + 0.2) - 0.42, -f - 0.45), 0.05)
    f = np.maximum(f, -both(strap + 0.6, -f - 3))
    return {"coated": skin(b, f, 80000)}


# the back of the grip comes off, the maker ships three
def backstrap():
    b = Block((-1, -98, -14), (24, -41.5, 14), 0.3)
    f = both(frame(b), both(b.x - SEAM(b.y) + 0.03, b.y + 43.7, 0.8), 0.3)
    f = cut(f, (np.sqrt(((b.x - 2.5) / 7.4) ** 2 + ((b.y + 82) / 13.5) ** 2 + ((np.abs(b.z) - 13.6) / 5) ** 2) - 1) * 4.5, 0.3)
    f = cut(f, both(back_patch(b) - 0.25, -f - 0.45), 0.05)
    c = Block((-1, -87, -10.5), (23, -45, 10.5), 0.26)
    g = both(both(frame(c) - stipple(c) + 0.16, -frame(c) - 1.3), back_patch(c), 0.3)
    return {"coated": skin(b, f, 24000), "grip": skin(c, g, 26000, 0.2)}


# rough panels, a skin of random lumps over the frame
def panels():
    out = []
    for low, high, way, count in (((12, -91, 7), (55, -48, 14), 1, 52000), ((12, -91, -14), (55, -48, -7), -1, 52000), ((42, -91, -10), (61, -63, 10), 0, 22000)):
        b = Block(low, high, 0.28)
        d = PANEL(b) if way else front_patch(b)
        f = frame(b)
        # only on the outside, not on the walls of the magazine well
        inside = np.maximum(np.abs(b.z) - 10.4, np.abs(lean(b)) - 17.5)
        out.append(skin(b, np.maximum(both(both(f - stipple(b) + 0.16, -f - 1.4), d, 0.3), -inside), count, 0.2))
    return {"grip": glue(*out)}


# ---- the slide ----
# half width of the slide at every spot, before any cuts
def flank(x, y):
    panel = np.interp(y, [-6.3, -5.2, 4.8], [11.2, 10.35, 10.15]).astype(np.float32)
    start = 57.6 + 4.6 * round_off(1 - np.clip(-y, 0, 6.3) / 6.3)
    wide = panel + (11.2 - panel) * round_off((x - start) / 3.4)
    wide = np.minimum(wide, 11.2 - 0.8 * np.clip((x - 146.5) / 6, 0, 1))
    wide = wide - 1.5 * np.clip((x - 152.8) / 2.0, 0, 1)
    # the round belly at the front that reaches down over the spring
    belly = np.clip((-16.4 - y) / 7.1, 0, 1)
    wide = np.where((y < -13.6) & (x > 150), np.minimum(8.6 * (1 - belly ** 2.2) ** (1 / 2.2), wide), wide)
    return np.minimum(wide, 6.3 + (10.3 - y) * 0.7)


def slide():
    b = Block((-1, -24.5, -12.4), (156, 11.5, 12.4), 0.38)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    half = flank(x, y)[:, :, None].astype(np.float32)
    side = np.abs(b.z)
    f = both(SLIDE(b), (side - half) * 0.82, 0.3)
    claw = both(both(np.abs(b.x - 58.6) - 21.0, np.abs(b.y + 2.2) - 2.45, 2.4), 7.5 - b.z)
    # slanted cuts for grip, eight behind and four in front
    for first, count, top in ((6.4, 8, 3.3), (116.6, 4, 4.7)):
        for i in range(count):
            slant = b.x - first - 4.68 * i - 0.25 * (b.y + 13.9)
            groove = both(both(np.abs(slant) - 1.5, half - 0.8 - side), b.y - top, 0.1)
            f = cut(f, np.maximum(groove, -claw), 0.1)
    # the opening on the right and over the top
    front = 106.6 + 2.3 * np.clip((8 - b.y) / 8, 0, 1) * np.clip((b.z - half + 2.4) / 2.4, 0, 1) - 0.3 * np.clip(-2.4 - b.y, 0, None) ** 2
    port = both(both(77.6 - b.x, b.x - front, 0.2), -4.9 - b.y, 0.6)
    f = cut(f, both(port, np.where(b.y > 8.2, -9, -3 - b.z)), 0.15)
    f = cut(f, both(both(np.where(b.z < 0, 77.4 - 1.9 * (b.y - 8.2), 77.6) - b.x, b.x - 106.4 - 0.4 * (b.y - 8.2), 0.2), 8.2 - b.y), 0.15)
    # the slanted faces just behind the opening
    f = cut(f, np.maximum(10.3 - 0.47 * (b.x - 73.6) - b.y, np.maximum(b.x - 79, -b.z)), 0.1)
    f = cut(f, both(half - 0.3 * (b.x - 73.4 - 0.16 * b.y) - b.z, np.maximum(b.x - 79, -4.9 - b.y)), 0.1)
    # hollow inside for the barrel and its spring
    f = cut(f, both(both(np.abs(b.x - 111) - 33.4, side - 7.6, 0.4), np.maximum(b.y - 8.1, -15 - b.y), 0.4), 0.2)
    f = cut(f, both(np.hypot(b.y, b.z) - 7.25, 140 - b.x), 0.25)
    f = cut(f, both(np.hypot(b.y + 15.7, b.z) - 5.65, 151 - b.x), 0.15)
    # the flat for a red dot, and the hole just in front of it
    f = cut(f, both(both(np.abs(b.x - 36.0 + 0.12 * (b.y - 8) * np.sign(b.x - 36) * -1) - 20.0, 5.45 - b.y, 0.3), side - 20), 0.1)
    f = cut(f, both(both(np.abs(b.x - 64.3) - 1.15, 6.6 - b.y, 1.1), 5.6 - side), 0.1)
    f = cut(f, np.hypot(b.x - 64.3, b.y - 7.9) - 0.6, 0.05)
    f = cut(f, both(np.hypot(b.x - 61, b.y - 10.4) - 0.5, 3 - side), 0.05)
    # a notch in the bottom edge over the takedown lever, left side only
    f = cut(f, both(both(np.abs(b.x - 98.7 + 1.2 * (b.y + 13)) - 4.6, b.y + 12.6, 0.2), b.z + 9.9), 0.1)
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 9.2) - 3.3 + 0.42 * (b.y - 8.5), 8.45 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 148.3) - 3.6 + 0.6 * (b.y - 8.1), 8.05 - b.y), 0.05)
    # the claw: a gap all the way around it
    f = cut(f, both(np.abs(claw) - 0.17, b.x - 77.6), 0.05)
    f = cut(f, both(np.maximum(claw - 0.2, 2.35 - np.hypot(np.minimum(b.x - 40.9, 0), b.y + 2.2)), np.maximum(b.x - 40.8, 9.6 - b.z)), 0.05)
    # the back: a ribbed plate with an arched top and a shallow cone in it
    deep = b.x - np.interp(b.y, [3.2, 8.3], [0.2, 1.4]).astype(np.float32)
    arch = np.where(b.y > -2.9, np.hypot(b.y + 2.9, b.z) - 8.0, np.maximum(side - 8.0, -9.6 - b.y))
    f = cut(f, both(np.abs(arch) - 0.18, deep - 0.8), 0.05)
    ribs = np.abs(b.y / 0.95 - np.round(b.y / 0.95)) * 0.95 - 0.2
    f = cut(f, both(both(ribs, arch + 0.4), deep - 0.28), 0.05)
    f = cut(f, both(np.hypot(b.y - 0.2, b.z) - 3.6 + 1.6 * np.clip(deep, 0, 9), deep - 1.6), 0.15)
    f = cut(f, both(both(side - 1.0, np.abs(b.y - 4.4) - 0.9, 0.2), deep - 1.4), 0.1)
    return b, f


def slide_part():
    b, f = slide()
    out = {"receiver": [skin(b, f, 88000)]}
    out["button"] = [lathe([(0.7, 0), (0.7, 0.6), (1.0, 0.9), (4, 0.9)], 0.2, 0, 32)]
    # barrel: the block that fills the opening, the tube, and the crown
    c = Block((76, -8, -10.5), (109, 11, 10.5), 0.3)
    f = both(both(np.abs(c.x - 92.2) - 14.1, np.maximum(c.y - 9.1, -8 - c.y), 0.4), np.maximum(np.abs(c.z) - 9.0, (np.abs(c.z) + c.y - 14.4) * 0.7071), 0.3)
    out["steel"] = [skin(c, f, 9000), lathe([(153.6, 4.6), (154.7, 5.6), (155, 5.9), (155, 6.6), (154.6, 7.05), (106, 7.05)])]
    out["bore"] = lathe([(120, 0), (120, 4.6), (153.6, 4.6)])
    # the round cap on the spring
    out["action"] = [lathe([(154.4, 0), (154.4, 5.1), (154.1, 5.45), (148, 5.45)], -15.7)]
    c = Block((0.5, -17, -9), (151, -12, 9), 0.45)
    out["action"].append(skin(c, both(both(np.abs(c.x - 75.6) - 74.4, np.abs(c.y + 14.3) - 1.2, 0.2), np.abs(c.z) - 8.1, 0.2), 2500))
    return out


# ---- the small parts on the frame ----
def controls():
    out = {"action": [], "studs": [], "trigger": [], "button": []}
    for way in (1, -1):
        s = lambda b: b.z * way
        # slide stop: a flat round end, and a raised shelf with fine steps for the thumb
        z = sorted((way * 9.4, way * 15.6))
        b = Block((40.5, -26.5, z[0]), (91, -13.5, z[1]), 0.24)
        rise = 12.3 + 2.4 * ramp(82, 73, b.x)
        shelf = np.where(b.x < 69.2 - 0.55 * (b.y + 17.6), np.interp(b.y, [-22.1, -19.9, -19.8, -18.7, -18.6, -17.9, -17.8, -17.1, -17.0, -15.1], [12.8, 14.75, 14.75, 14.75, 14.3, 14.3, 13.85, 13.85, 13.4, 13.1]), 14.4)
        f = both(STOP(b), np.maximum(s(b) - np.minimum(rise, shelf), 10 - s(b)), 0.25)
        if way > 0:
            f = cut(f, both(plus(b, 85.3, -21.3, 2.2, 0.85), 11.7 - s(b)), 0.1)
            out["studs"].append(skin(b, both(plus(b, 85.3, -21.3, 1.95, 0.6), np.maximum(s(b) - 12.2, 10.4 - s(b)), 0.2), 1500))
        out["action"].append(skin(b, f, 13000))
        # takedown lever with ribs across
        z = sorted((way * 8.4, way * 14.6))
        b = Block((89, -25.5, z[0]), (98, -13, z[1]), 0.22)
        ribs = 0.55 * np.clip(1.6 * np.abs((b.y / 1.15) % 1 - 0.5) * 2 - 0.4, 0, 1)
        f = both(both(np.abs(b.x - 93.45) - 2.75, np.abs(b.y + 18.0) - 3.7, 0.2), np.maximum(s(b) - 13.7 + ribs, 9 - s(b)), 0.2)
        if way > 0:
            far = np.hypot(b.x - 93.6, b.y + 17.2)
            f = cut(f, np.maximum(far - 1.5, 12.2 - s(b)), 0.1)
            out["studs"].append(skin(b, both(far - 1.3, np.maximum(np.hypot(far, s(b) - 10.9) - 2.5, 9.5 - s(b)), 0.1), 1100))
        out["action"].append(skin(b, f, 5500))
        # magazine button: a smooth oval on the right, ribbed on the left
        z = sorted((way * 7.4, way * 15.4))
        b = Block((54, -54, z[0]), (68, -43, z[1]), 0.2)
        u, v = (b.x - 61.2) * 0.974 - (b.y + 48.7) * 0.225, (b.x - 61.2) * 0.225 + (b.y + 48.7) * 0.974
        ribs = 0.4 * np.clip(2 * np.abs((u / 1.15) % 1 - 0.5) * 2 - 0.7, 0, 1) * (np.abs(u) < 4.0) * (way < 0)
        out["action"].append(skin(b, both(both(np.abs(u) - 4.6, np.abs(v) - 2.9, 1.6), np.maximum(s(b) - 13.9 + ribs, 8 - s(b)), 0.6), 7000))
        # pins, with round ends
        for x, y, top in ((23.6, -30.9, 11.7), (100.1, -24.3, 11.4)):
            z = sorted((way * 7.4, way * 13))
            b = Block((x - 2.4, y - 2.4, z[0]), (x + 2.4, y + 2.4, z[1]), 0.16)
            out["studs"].append(skin(b, both(np.hypot(b.x - x, b.y - y) - 1.45, np.maximum(s(b) - top, 7.8 - s(b)), 0.7), 1300))
    # trigger, with grooves along its front edge and holes for its pins
    b = Block((71, -56, -6), (94, -27, 6), 0.22)
    d = TRIGGER(b)
    f = both(d, np.abs(b.z) - 4.5, 0.6)
    ahead = (b.x > 85.6 + 0.09 * np.abs(b.y + 42)) & (b.y > -50.5) & (b.y < -30)
    for deep in (1.2, 2.2):
        f = cut(f, np.where(ahead, both(np.abs(d + deep) - 0.2, 4.15 - np.abs(b.z)), 9), 0.05)
    f = cut(f, both(np.abs(b.z) - 1.75, BLADE(b) - 0.4), 0.15)
    for x, y in ((85.9, -31.2), (83.4, -35.2)):
        f = cut(f, np.hypot(b.x - x, b.y - y) - 0.75, 0.15)
    out["trigger"].append(skin(b, f, 13000))
    # the red blade in the middle, and its tail behind
    b = Block((70, -55, -3), (94, -31, 3), 0.2)
    f = both(BLADE(b), np.abs(b.z) - 1.45, 0.4)
    f = np.minimum(f, both(rod(b.x, b.y, b.z, (72.7, -34.4, 0), (77.5, -36, 0), 0.75, flat=False), np.abs(b.z) - 1.45, 0.2))
    out["button"].append(skin(b, f, 6000))
    return out


def body():
    out = {}
    for part in (slide_part(), frame_part(), panels(), controls()):
        for name, p in part.items():
            out.setdefault(name, []).extend(p if isinstance(p, list) else [p])
    return out


# ---- things that come off ----
def mag():
    b = Block((9, -96, -11), (62, -40, 11), 0.32)
    f = both(both(np.abs(lean(b)) - 16.1, np.abs(b.z) - 9.2, 5), np.maximum(-95 - b.y, b.y + 42 - 0.2 * lean(b)), 0.6)
    out = {"steel": [skin(b, f, 12000)]}
    # the plastic floor, shaped like the end of the grip, with a thin line around its side panel
    b = Block((9.5, -102, -14), (52, -92, 14), 0.24)
    side = np.abs(b.z)
    pull = np.maximum(0.62 * round_off((FRONT(b.y) - b.x) / 9.6), 0.25 * round_off((b.x - 11.6) / 2))
    f = both(BASE(b), (side - 12.5 + 12.5 * pull) * 0.86, 0.5)
    line = both(both(np.abs(b.x - 24) - 16.4, np.abs(b.y + 93.4) - 2.4, 1.6), 9 - side)
    f = cut(f, both(np.abs(line) - 0.14, -f - 0.3), 0.03)
    out["magazine"] = [skin(b, f, 20000)]
    return out


def plate():
    b = Block((14.5, 4, -12.4), (57.5, 11.5, 12.4), 0.22)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    half = flank(x, y)[:, :, None]
    f = both(both(np.abs(b.x - 36.0 + 0.12 * (b.y - 8) * np.sign(b.x - 36) * -1) - 19.95, np.maximum(b.y - 10.3, 5.47 - b.y), 0.25), (np.abs(b.z) - half) * 0.82, 0.25)
    # two screws near the edges, down in their pockets
    side = np.abs(b.z) - 6.2
    r = np.hypot(b.x - 37.0, side)
    f = cut(f, np.maximum(r - 2.9, 7.0 - b.y), 0.1)
    head = both(r - 2.6 + 0.5 * np.clip(b.y - 8.4, 0, None), np.maximum(b.y - 9.3, 6.7 - b.y), 0.4)
    a = np.arctan2(side, b.x - 37.0)
    head = cut(head, np.maximum(r - 1.1 - 0.2 * np.cos(6 * a), 8.3 - b.y), 0.05)
    return {"receiver": [skin(b, f, 20000)], "screws": [skin(b, head, 8000)]}


def front_sight():
    b = Block((140, 7.5, -9), (155, 15.5, 9), 0.18)
    outline = Shape(dots("141.4,10.4 141.5,13.3 142.2,14.1 150.8,13.8 151.6,13.7 152.7,13 153.1,12.3 153.3,11.5 153.4,10.4"), 0.06, 3)
    f = both(outline(b), np.abs(b.z) - 1.8, 0.25)
    f = np.minimum(f, both(np.abs(b.x - 148.3) - 3.5 + 0.6 * (b.y - 8.1), np.maximum(np.maximum(8.1 - b.y, b.y - 10.6), np.abs(b.z) - np.where(b.y < 10.2, 6.3 + 0.7 * (10.3 - b.y), 1.8)), 0.1))
    f = cut(f, np.maximum(np.hypot(b.y - 12.2, b.z) - 1.25, b.x - 142.1), 0.05)
    c = Block((141.2, 10.6, -1.6), (142.8, 13.8, 1.6), 0.1)
    return {"sights": [skin(b, f, 9000)], "bead": [skin(c, both(np.hypot(c.y - 12.2, c.z) - 1.17, np.abs(c.x - 142.0) - 0.35, 0.1), 900)]}


def rear_sight():
    b = Block((1.5, 7.5, -9.6), (16, 17, 9.6), 0.18)
    outline = Shape(dots("2.7,10.7 3.5,14.1 4,15.3 4.9,15.7 8.5,15.7 12.1,15.6 13.8,15.3 14.3,15 14.6,14.4 14.2,10.7"), 0.06, 3)
    f = both(outline(b), np.abs(b.z) - 6.7, 0.3)
    f = np.minimum(f, both(np.abs(b.x - 9.2) - 3.2 + 0.42 * (b.y - 8.5), np.maximum(np.maximum(8.5 - b.y, b.y - 11.2), np.abs(b.z) - np.where(b.y < 10.2, 6.3 + 0.7 * (10.3 - b.y), 6.7)), 0.1))
    f = cut(f, both(np.abs(b.z) - 1.7, 12.7 - b.y, 0.2), 0.05)
    # fine lines across the back and the front
    lines = np.abs(b.y / 0.72 - np.round(b.y / 0.72)) * 0.72
    f = cut(f, both(lines - 0.17, np.minimum(b.x - 3.0 - 0.24 * (b.y - 10.7), 14.0 + 0.1 * (b.y - 10.7) - b.x)), 0.03)
    return {"sights": [skin(b, f, 16000)]}


PARTS = {"body": body, "backstrap": backstrap, "mag": mag, "plate": plate, "front": front_sight, "rear": rear_sight}
BITS = {"slide": slide_part, "frame": frame_part, "panels": panels, "controls": controls}

if __name__ == "__main__":
    run("canikmc9", sys.argv[1], sys.argv[2:], PARTS, BITS)
