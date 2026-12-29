# a canik mete sfx, traced off the maker's side photos. x runs from the back of the grip to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side. millimetres
import os
import sys

import numpy as np
from scipy import ndimage

from plain import glue, skin, write
from solid import Block, Sheet, both, curve, cut, ramp, rod, rounded
from stock import smooth


# an outline on its own little sheet. call it with a block to get how far every spot is from it
class Shape:
    def __init__(self, points, step=0.1, room=7):
        p = np.asarray(points, float)
        self.sheet = Sheet(p.min(axis=0) - room, p.max(axis=0) + room, step)
        self.field = self.sheet.outline(p)

    def __call__(self, b, turn=None):
        x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
        return self.sheet.read(self.field, x, y)[:, :, None]


# a flat list of numbers as points
def dots(text):
    return np.array([[float(n) for n in p.split(",")] for p in text.split()])


# how much a round edge pulls in, one at the rim and zero once it's flat
def round_off(t):
    return 1 - np.sqrt(1 - (1 - np.clip(t, 0, 1)) ** 2)


# the rough plastic on a grip: little random lumps
def stipple(b, high=0.5, grain=0.3, seed=4):
    n = ndimage.gaussian_filter(np.random.default_rng(seed).random(b.shape, np.float32), grain / b.step)
    return high * np.clip(0.55 + (n - n.mean()) / n.std() * 0.5, 0, 1)


# something turned on a lathe around a line along x: spots along the way with their radius, every corner sharp
def lathe(profile, y=0.0, z=0.0, sides=72):
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = np.stack([np.zeros(sides), np.cos(a), np.sin(a)], 1)
    i = np.arange(sides)
    j = (i + 1) % sides
    rows = []
    for (x0, r0), (x1, r1) in zip(profile[:-1], profile[1:]):
        n = np.array([r0 - r1, x1 - x0, 0.0])
        n /= np.linalg.norm(n)
        pos = np.concatenate([ring * r + [x, y, z] for x, r in ((x0, r0), (x1, r1))])
        nor = np.tile(ring * n[1] + [n[0], 0, 0], (2, 1))
        tri = np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)])
        rows.append({"pos": pos, "nor": nor, "tri": tri, "ao": np.ones(2 * sides)})
    return glue(*rows)


# a rounded plus sign, for the head of the slide stop pin
def plus(b, x, y, r, w):
    return np.minimum(both(np.abs(b.x - x) - r, np.abs(b.y - y) - w), both(np.abs(b.y - y) - r, np.abs(b.x - x) - w))


# ---- outlines, all in the side view ----
# the frame without its magwell and without the bumps on the back
FRAME = Shape(np.vstack([
    dots("0.9,-13.9 0.8,-19.2 1.2,-21.9 1.8,-23.2 2.7,-24.3 4.2,-25.3 5.7,-25.7 8.5,-25.8 11.3,-26.4 14.2,-27.6 16.7,-29.3 18.5,-31.1 20.3,-34 21.2,-36.5 21.7,-39.4 21.6,-43.6"),
    curve(dots("21,-45 18,-51.6 14.2,-59 10.4,-67 7.2,-75.4 4.8,-83 3,-91 1.7,-100 1.3,-107.8 1.3,-119.6"), 60, closed=False),
    dots("7,-122.6 48.6,-119 51.4,-114.6 51.3,-111.8 51.5,-109 52.2,-105.6 64.3,-63.2 65,-61.3 65.7,-59.9 66.9,-58.7 68.3,-57.7 71,-56.6 73.8,-56.4 75.4,-56.7 81.2,-58.8 83.4,-59.4 85.6,-59.2 89.3,-58.4 91,-58.2 112.7,-58.3 118.8,-59.9 119.6,-59.9 121,-59.7 122.7,-58.9 124.4,-57.7 125.6,-56.2 126.1,-55.1 126.4,-54 126.4,-36.5 126.8,-34 128,-31.5 129.7,-29.6 131.9,-28.3 133.8,-27.7 135.6,-27.7 139.8,-28.4 151,-28.4 151.7,-27.9 152,-26.3 152.4,-25.7 156.5,-25.7 156.8,-27.6 157.2,-28.2 158,-28.5 160.9,-28.5 161.6,-28.2 161.9,-27.7 162.1,-25.8 166.3,-25.8 166.7,-27.6 167.2,-28.3 168.6,-28.6 170.8,-28.6 171.6,-28.2 171.9,-27.5 172.1,-25.8 176.2,-25.8 176.5,-27.8 177,-28.4 177.7,-28.6 179.9,-28.2 181,-27.5 181.5,-26.2 181.5,-13.9")]))
WINDOW = Shape(dots("120.2,-54.9 121.5,-54 122.1,-52.7 121.8,-36.8 121,-34.3 120,-32.7 118.3,-30.9 117.1,-30.1 115.2,-29.4 112.6,-29 105,-28.8 88,-28.9 83,-30.2 79,-32.6 76.7,-35.8 75.7,-38.6 75.4,-41.4 75.6,-46.7 76.2,-48.9 77,-50.3 78.7,-52.3 80.7,-53.7 82.2,-54.3 84.4,-54.8"))
SLIDE = Shape(dots("0.7,-13.8 0.6,-2.6 1.6,1.7 4.1,9.1 5.0,10.25 209,10.25 209.9,9.7 210.3,7.4 210.7,0.1 210.3,-5.4 210.2,-11.4 209.8,-15.4 209.4,-16.9 208.2,-19.1 206,-22.5 205.4,-22.8 203.8,-22.8 201.3,-22.1 199,-22 195.1,-22.8 193.4,-22.8 190.4,-22.1 188.3,-21.9 184.1,-22.8 181.6,-22.8 181.6,-13.8"))
PANEL = Shape(rounded(dots("27.5,-49.6 58.8,-55.2 54.6,-66 41.4,-113.6 40.8,-115 13,-115 13.4,-112"), [1.6, 2, 6, 2, 1.4, 1.4, 3]))
SEAM = smooth((-122, 8.0), (-108, 10.6), (-90, 14.6), (-70, 19.0), (-55, 22.4), (-44, 24.9))
MAGWELL = Shape(dots("0,-123.9 1.3,-119.2 4,-120.8 7.4,-122.1 9.8,-122.1 15.3,-116.6 41,-116.1 51.2,-114.6 52.6,-114.6 53.5,-116.7 54.5,-117.8 57.6,-119.3 58.8,-120.5 59.3,-121.6 59.5,-122.7 59.5,-124.6 59.2,-125.7 58.2,-126.4 55.9,-127 49.2,-127.6 11.4,-128.1 9.6,-128 2.4,-125.5 0.7,-124.6"))
STOP = Shape(np.vstack([dots("53.6,-14.7 78.6,-14.8 85.6,-15.9"), curve(dots("90,-16.7 92.9,-18 94,-20.8 92.8,-23.6 90,-24.8 87.4,-24.5"), 24, closed=False), dots("81.6,-22.9 77,-21.7 72,-21.3 52.4,-21.2 51.9,-20.4")]))
TRIGGER = Shape(dots("97.6,-28.4 95.8,-32.4 94.4,-35.2 93.5,-39 93.2,-43 93.5,-47 94.2,-50.5 95.1,-53.2 94.4,-54.3 93,-54.2 91.5,-53.6 90.2,-52.7 89.2,-51.8 87.5,-49.5 85.9,-46.5 84.6,-42.4 84,-39 82.8,-38.2 82.8,-36.3 82,-35.9 78.9,-34 80,-32.2 82,-30.4 85,-28.6"))
BLADE = Shape(dots("91,-34 94.2,-36.3 94.6,-37.4 94.5,-42.7 94.9,-45.5 95.7,-48.3 97.5,-52.3 96.9,-53 95.3,-53.2 92,-52 90,-44"))
# half width of the grip on the way down
GRIP = smooth((-123, 15.3), (-100, 15.3), (-72, 15.1), (-50, 14.7), (-36, 14.0), (-24, 14.3), (-14, 14.0))
# the back and front edge of the grip on the way down, and the same for the magwell
BACK = smooth((-122, 1.3), (-107.8, 1.3), (-100, 1.7), (-91, 3), (-83, 4.8), (-75.4, 7.2), (-67, 10.4), (-59, 14.2), (-51.6, 18), (-45, 21))
FRONT = smooth((-121, 50.8), (-112, 51.3), (-105.6, 52.2), (-63.2, 64.3), (-55, 66.6))
BELL = smooth((-127.6, 56.5), (-126.4, 58.2), (-125.7, 59.2), (-124.6, 59.5), (-122.7, 59.5), (-121.6, 59.3), (-120.5, 58.8), (-119.3, 57.6), (-117.8, 54.5), (-116.7, 53.5), (-114.6, 52.6))
HEEL = smooth((-128, 0), (-123.9, 0), (-119.2, 1.3), (-114, 2))
# half width of the front end on the way down, with the rail for a light
RAIL_Y, RAIL_Z = [-28.6, -25.6, -23.9, -21.0, -20.8, -19.3, -19.0, -16.3, -14], [7.9, 8.1, 10.6, 10.6, 8.3, 8.3, 9.8, 12.9, 12.9]


# ---- the frame ----
def frame(b):
    d = FRAME(b)
    hand = ramp(84, 64, b.x + 0.3 * np.clip(-30 - b.y, 0, None))
    guard = ramp(-26.5, -30.5, b.y) * (1 - hand)
    # the front end, where the rail's cuts run out on a slope
    front = np.maximum(np.interp(b.y, RAIL_Y, RAIL_Z).astype(np.float32), 13.0 - 0.56 * np.clip(b.x - 128, 0, None))
    half = GRIP(b.y) * hand + front * (1 - hand)
    half = half * (1 - guard * (b.x < 134)) + 7.1 * guard * (b.x < 134)
    # the skirt the magwell slides over
    half = half - 1.7 * (MAGWELL(b) < 0.05)
    # round front and back on the grip, only a soft edge everywhere else
    back = ramp(48, 30, b.x + 0.29 * (-60 - b.y))
    grip = ramp(-52, -62, b.y) * hand
    into = np.minimum(b.x - BACK(b.y), FRONT(b.y) - b.x) * grip - d * (1 - grip)
    hand = hand * ramp(-15, -30, b.y)
    deep = 1.2 + hand * (4.4 + 6.4 * back * (1 - grip) + 6.6 * grip)
    pull = 0.10 + hand * (0.24 + 0.22 * back + 0.30 * grip * (1 - back))
    wall = (np.abs(b.z) - half + half * pull * round_off(into / deep)) * 0.86
    f = both(d, wall, 0.8)
    f = cut(f, WINDOW(b), 1.3)
    # the tail over the hand narrows toward its tip
    f = both(f, np.hypot(np.maximum(10 - b.x, 0) * 0.8, b.z) - 14.6, 1.5)
    # hollows for the thumb and the web of the hand
    f = cut(f, (np.sqrt(((b.x - 46) / 25) ** 2 + ((b.y + 36.5) / 10.5) ** 2 + ((np.abs(b.z) - 18.2) / 5.2) ** 2) - 1) * 5, 1.6)
    # grooves across the front of the guard
    for i in range(6):
        f = cut(f, both(np.hypot(b.x - 126.9, b.y + 38.2 + 2.95 * i) - 0.85, 60 - b.x), 0.15)
    side = np.abs(b.z)
    # pockets: slide stop, takedown lever, serial plate, and the notch in front of the plate
    f = cut(f, both(STOP(b) - 0.55, 12.2 - side, 0.1), 0.2)
    f = cut(f, both(both(np.abs(b.x - 99.6) - 4.0, np.abs(b.y + 18.4) - 5.7, 0.5), 11.4 - side), 0.2)
    plate = both(both(np.abs(b.x - 115.6 + 0.12 * (b.y + 19) * (b.x < 112)) - 8.7, np.abs(b.y + 19.3) - 2.9, 0.8), 12.4 - side)
    f = cut(f, plate, 0.15)
    f = cut(f, both(both(np.abs(b.x - 121.9) - 2.3, np.abs(b.y + 19.3) - 2.8, 0.7), 10.6 - side), 0.15)
    # round pocket behind the magazine button
    f = cut(f, both(np.hypot(b.x - 63.8, b.y + 49.0) - 5.7, 12.7 - side, 0.3), 0.4)
    # pin holes
    f = cut(f, both(np.hypot(b.x - 27.8, b.y + 30.9) - 1.75, 11.5 - side), 0.25)
    f = cut(f, both(np.hypot(b.x - 111.3, b.y + 24.3) - 1.2, 11.5 - b.z), 0.15)
    f = cut(f, both(np.hypot(np.maximum(np.abs(b.x - 111.3) - 0.7, 0), b.y + 24.3) - 1.65, 12.3 + b.z), 0.15)
    f = cut(f, np.hypot(b.x - 6.8, b.y + 104.8) - 1.35, 0.25)
    # the piece the back plate sits on, with a window for a number
    f = cut(f, both(both(np.abs(b.z) - 7.6, np.abs(b.y + 18.6) - 1.7, 0.5), b.x - 2.0), 0.2)
    # the slide runs in a shallow trough, and the magazine goes up the middle
    f = cut(f, both(side - 9.6, np.maximum(-15.6 - b.y, 6 - b.x), 0.5), 0.2)
    lean = b.x - 28.6 - 0.285 * (b.y + 118)
    well = both(both(side - 11.5, np.abs(lean) - 17.4, 3), np.maximum(wall + 1.8, b.y + 66), 0.5)
    f = cut(f, well, 0.4)
    return f


def frame_part():
    b = Block((-2, -124, -17), (184, -12.5, 17), 0.46)
    f = frame(b)
    # sunk a hair where the rough panels sit, and split from the back strap
    f = cut(f, both(np.maximum(PANEL(b) - 0.3, 5 - np.abs(b.z)), -f - 0.45), 0.05)
    f = cut(f, both(front_patch(b) - 0.25, -f - 0.45), 0.05)
    strap = both(b.x - SEAM(b.y), b.y + 44.0)
    f = cut(f, both(np.abs(strap + 0.2) - 0.45, -f - 0.45), 0.05)
    f = np.maximum(f, -both(strap + 0.6, -f - 3))
    return {"coated": skin(b, f, 85000)}


# the back of the grip comes off for a bigger one
def backstrap():
    b = Block((-1.5, -123, -16.5), (27, -42, 16.5), 0.36)
    f = both(frame(b), both(b.x - SEAM(b.y) + 0.03, b.y + 44.1, 0.2), 0.35)
    # a hollow on each side at the bottom around the pin
    f = cut(f, (np.sqrt(((b.x - 2.5) / 7.6) ** 2 + ((b.y + 105) / 14.5) ** 2 + ((np.abs(b.z) - 16.4) / 5) ** 2) - 1) * 4.5, 0.3)
    # rows of little pyramids, four up the middle and more on the sides
    row = np.abs((b.y + 47.6) / 2.85 - np.round((b.y + 47.6) / 2.85)) * 2.85
    rows = (b.y < -46.3) & (b.y > -89.6)
    bump = 0
    for z in (1.6, 4.8):
        bump = np.maximum(bump, 1 - np.maximum(np.abs(np.abs(b.z) - z), row) / 0.85)
    line = 22.6 + (b.y + 48.5) * 0.365 - 0.5 * np.sin((b.y + 48) / 40 * np.pi)
    bump = np.maximum(bump, (1 - np.maximum(np.abs(b.x - line), row) / 0.9) * (np.abs(b.z) > 9.4))
    f = f - 0.62 * np.clip(bump, 0, 1) * rows
    return {"coated": skin(b, f, 38000)}


# the rough patch down the front of the grip, pointed at the top
def front_patch(b):
    edge = 65.4 + 0.285 * (b.y + 60)
    across = both(np.abs(b.z) - 10.6, both(b.y + 66.5 + 0.55 * np.abs(b.z), -112.2 - b.y + 0.25 * np.abs(b.z), 0.8), 1)
    return both(across, edge - 6.2 - b.x + 0.25 * np.clip(b.y + 74, 0, None), 0.6)


# rough panels, a skin of random lumps over the frame
def panels():
    out = []
    for low, high, way, count in (((10, -117, 9), (61, -47, 17), 1, 64000), ((10, -117, -17), (61, -47, -9), -1, 64000), ((44, -115, -12), (67, -64, 12), 0, 28000)):
        b = Block(low, high, 0.3)
        d = PANEL(b) if way else front_patch(b)
        f = frame(b)
        # only on the outside, not on the walls of the magazine well
        inside = np.maximum(np.abs(b.z) - 12.1, np.abs(b.x - 28.6 - 0.285 * (b.y + 118)) - 18)
        out.append(skin(b, np.maximum(both(both(f - stipple(b) + 0.16, -f - 1.4), d, 0.3), -inside), count, 0.2))
    return {"grip": glue(*out)}


# ---- the slide ----
# half width of the slide at every spot, before any cuts
def flank(x, y):
    # flat sides at the back, a long scooped panel, then a narrow nose
    panel = np.interp(y, [-6.7, -5.4, 6.5], [12.8, 11.1, 9.6]).astype(np.float32)
    start = 60 + 6 * round_off(1 - np.clip(-y, 0, 6.7) / 6.7)
    wide = panel + (12.8 - panel) * round_off((x - start) / 5.5)
    wide = wide - 1.3 * np.clip((x - 175) / 5.5, 0, 1) * np.clip((-5.4 - y) / 1.3, 0, 1)
    nose = np.interp(y, [-14, -6, -2, 3, 6.5], [180.2, 180.9, 181.7, 183, 185]).astype(np.float32)
    low = np.interp(y, [-12.9, -12.3], [8.5, 9.6]).astype(np.float32)
    wide = low + np.maximum(wide - low, 0) * round_off((x - nose) / 4.6)
    # the belly under the nose is round
    belly = np.clip((-15.2 - y) / 7.65, 0, 1)
    wide = np.where((y < -15.2) & (x > 180), np.minimum(wide, 8.5 * (1 - belly ** 2.3) ** (1 / 2.3)), wide)
    # big flat bevels along the top
    return np.minimum(wide, 6.7 + (10.25 - y) * 0.772)


def slide():
    b = Block((-1, -24, -14), (212, 11.5, 14), 0.42)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    half = flank(x, y)[:, :, None].astype(np.float32) - 0.8 * np.clip((b.x - 209.2) / 1.2, 0, 1)
    side = np.abs(b.z)
    f = both(SLIDE(b), (side - half) * 0.82, 0.3)
    claw = both(both(np.abs(b.x - 64) - 22.3, np.abs(b.y + 1.65) - 2.45, 2.4), 9 - b.z)
    # wide slanted cuts for grip at the back
    for i in range(9):
        lean = b.x - 15.4 - 4.63 * i - 0.215 * (b.y + 13.8)
        groove = both(both(np.abs(lean) - 1.6, half - 0.9 - side), b.y - 2.3, 0.1)
        f = cut(f, np.maximum(groove, -claw), 0.1)
    # and the front ones, that fade out as they climb
    for i in range(5):
        lean = b.x - 151.4 - 4.55 * i - 0.2 * (b.y + 13.8) - 0.004 * (b.y + 13.8) ** 2
        floor = np.interp(b.y, [-14, -6.6, 2.6], [11.6, 10.9, 10.15]).astype(np.float32)
        f = cut(f, both(np.abs(lean) - 1.35, floor - side + 0.25 * lean, 0.1), 0.1)
    # the opening on the right and over the top
    front = 111.0 + 2.2 * np.clip((9 - b.y) / 9, 0, 1) * np.clip((b.z - half + 2.2) / 2.2, 0, 1) - 0.25 * np.clip(-1.6 - b.y, 0, None) ** 2
    port = both(both(82.6 - b.x, b.x - front, 0.2), -4.1 - b.y, 0.6)
    port = both(port, np.where(b.y > 7.2, -9, -3 - b.z))
    f = cut(f, port, 0.15)
    f = cut(f, both(both(np.where(b.z < 0, 82.8 - 1.1 * (b.y - 7.2), 82.6) - b.x, b.x - 109.6 - 0.9 * (b.y - 7.2), 0.2), 7.2 - b.y), 0.15)
    f = cut(f, np.maximum(10.25 - 0.4 * (b.x - 78.2) - b.y, np.maximum(b.x - 84, -b.z)), 0.1)
    # the slanted face just behind the opening
    f = cut(f, both(half - 0.36 * (b.x - 77.2 - 0.23 * b.y) - b.z, np.maximum(b.x - 84, -4.1 - b.y)), 0.1)
    # hollow inside for the barrel and its spring
    f = cut(f, both(both(np.abs(b.x - 129.6) - 47.4, side - 8.0, 0.4), np.maximum(b.y - 8.05, -15 - b.y), 0.4), 0.2)
    f = cut(f, both(np.hypot(b.y, b.z) - 7.25, 185 - b.x), 0.25)
    f = cut(f, both(np.hypot(b.y + 15.0, b.z) - 4.7, 176 - b.x), 0.35)
    # four vents along each top bevel
    for i in range(4):
        vent = both(both(np.abs(b.x - 140.45 - 14.95 * i) - 5.2, np.abs(b.y - 8.25) - 1.7, 1.6), 5.4 - side)
        f = cut(f, vent, 0.12)
    # the flat for a red dot, and the hole just in front of it
    f = cut(f, both(both(np.abs(b.x - 39.6) - 22.6, 5.45 - b.y, 0.3), side - 20), 0.1)
    f = cut(f, both(both(np.abs(b.x - 69.0) - 1.15, np.abs(b.y - 8.4) - 1.6, 1.1), 6.2 - side), 0.1)
    f = cut(f, np.hypot(b.x - 69.0, b.y - 8.1) - 0.6, 0.05)
    f = cut(f, both(np.hypot(b.x - 65.6, b.y - 10.4) - 0.55, 3 - side), 0.05)
    # a notch in the bottom edge over the takedown lever, left side only
    f = cut(f, both(both(np.abs(b.x - 102.7) - 7.3, b.y + 12.7, 0.2), b.z + 11.3), 0.1)
    # slots across the top that hold the sights
    f = cut(f, both(np.abs(b.x - 11.3) - 3.35 + 0.42 * (b.y - 8.2), 8.15 - b.y), 0.05)
    f = cut(f, both(np.abs(b.x - 202.8) - 3.3 + 0.55 * (b.y - 9.1), 9.05 - b.y), 0.05)
    # the claw: a gap all the way around it
    f = cut(f, both(np.abs(claw) - 0.17, b.x - 82.6), 0.05)
    f = cut(f, both(np.maximum(claw - 0.2, -np.hypot(np.minimum(b.x - 44.7, 0), b.y + 1.65) + 2.3), np.maximum(b.x - 44.6, 11.0 - b.z)), 0.05)
    # the back: a ribbed plate with an arched top and a cone in it
    deep = b.x - np.interp(b.y, [-13.8, -2.6, 1.7, 9.1], [0.7, 0.6, 1.6, 4.1]).astype(np.float32)
    arch = np.where(b.y > -3.4, np.hypot(b.y + 3.4, b.z) - 8.5, np.maximum(side - 8.5, -12.6 - b.y))
    f = cut(f, both(np.abs(arch) - 0.2, deep - 0.9), 0.05)
    ribs = np.abs(b.y / 0.95 - np.round(b.y / 0.95)) * 0.95 - 0.2
    f = cut(f, both(both(ribs, arch + 0.4), deep - 0.28), 0.05)
    f = cut(f, both(np.hypot(b.y - 0.3, b.z) - 3.7 + 0.5 * np.clip(deep, 0, 9), deep - 4.6), 0.15)
    f = cut(f, both(both(side - 1.8, np.abs(b.y - 6.2) - 1.1, 0.2), deep - 1.6), 0.1)
    return b, f


def slide_part():
    b, f = slide()
    out = {"receiver": [skin(b, f, 95000)]}
    # the red tip in the cone at the back
    out["button"] = [lathe([(3.4, 0), (3.4, 0.6), (3.7, 0.85), (7, 0.85)], 0.3, 0, 32)]
    # barrel: the block that fills the opening, the tube seen through the vents, and the crown
    c = Block((80, -8, -11), (114, 11, 11), 0.32)
    f = both(both(np.abs(c.x - 97.4) - 14.6, np.maximum(c.y - 9.45, -8 - c.y), 0.4), np.maximum(np.abs(c.z) - 8.9, (np.abs(c.z) + c.y - 16.3) * 0.7071), 0.3)

    out["steel"] = [skin(c, f, 9000)]
    out["steel"].append(lathe([(209.2, 4.6), (210.3, 5.7), (210.5, 5.9), (210.5, 6.6), (210.1, 7.05), (111, 7.05)]))
    out["bore"] = lathe([(150, 0), (150, 4.6), (209.2, 4.6)])
    # the end of the spring rod, down in its hole
    out["action"] = [lathe([(200, 0), (200, 2.2), (203, 2.3), (203, 4.2), (202.7, 4.5), (190, 4.5)], -15)]
    # rails of the slide that sit down in the frame
    c = Block((2, -17, -11), (181, -12, 11), 0.5)
    out["action"].append(skin(c, both(both(np.abs(c.x - 91.4) - 90, np.abs(c.y + 14.3) - 1.2, 0.2), np.abs(c.z) - 9.3, 0.2), 2500))
    return out


# ---- the small parts on the frame ----
def controls():
    out = {"action": [], "hard": [], "studs": [], "trigger": [], "button": []}
    for way in (1, -1):
        s = lambda b: b.z * way
        # slide stop: a flat round end, and a raised shelf with fine steps for the thumb
        z = sorted((way * 11, way * 18.4))
        b = Block((50, -26, z[0]), (96, -13, z[1]), 0.27)
        rise = 14.1 + 2.7 * ramp(86, 78, b.x)
        shelf = np.where(b.x < 76.5 + 0.9 * np.abs(b.y + 18.2), np.interp(b.y, [-21.2, -19.3, -19.2, -18.0, -17.9, -17.0, -16.9, -16.0, -15.9, -14.7], [15.0, 17.5, 17.5, 17.5, 17.1, 17.1, 16.6, 16.6, 16.1, 15.7]), 16.8)
        f = both(STOP(b), np.maximum(s(b) - np.minimum(rise, shelf), 11.6 - s(b)), 0.25)
        if way > 0:
            f = cut(f, both(plus(b, 90, -20.8, 2.15, 0.95), 13.5 - s(b)), 0.1)
        out["action"].append(skin(b, f, 13000))
        if way > 0:
            out["studs"].append(skin(b, both(plus(b, 90, -20.8, 1.9, 0.7), np.maximum(s(b) - 14.0, 12 - s(b)), 0.2), 1500))
        # takedown lever with ribs across
        z = sorted((way * 10, way * 16.6))
        b = Block((94.8, -25, z[0]), (104.4, -12.5, z[1]), 0.24)
        ribs = 0.55 * np.clip(1.6 * np.abs((b.y / 1.42) % 1 - 0.5) * 2 - 0.4, 0, 1)
        f = both(both(np.abs(b.x - 99.6) - 3.75, np.abs(b.y + 17.4) - 3.9, 0.2), np.maximum(s(b) - 15.6 + ribs, 10.5 - s(b)), 0.2)
        if way > 0:
            f = cut(f, np.maximum(np.hypot(b.x - 99.5, b.y + 16.7) - 1.45, 13.9 - s(b)), 0.1)
            out["studs"].append(skin(b, both(np.hypot(b.x - 99.5, b.y + 16.7) - 1.25, np.maximum(np.hypot(np.hypot(b.x - 99.5, b.y + 16.7), s(b) - 12.6) - 2.6, 11 - s(b)), 0.1), 1100))
        out["action"].append(skin(b, f, 5500))
        # magazine button, a turned square with tiny pyramids
        z = sorted((way * 9, way * 17.6))
        b = Block((58, -56, z[0]), (73, -42, z[1]), 0.22)
        u, v = (b.x - 65.4) * 0.966 - (b.y + 48.8) * 0.259, (b.x - 65.4) * 0.259 + (b.y + 48.8) * 0.966
        tips = 0.38 * np.clip(2.2 * np.maximum(np.abs((u / 1.05) % 1 - 0.5), np.abs((v / 1.05) % 1 - 0.5)) * 2 - 1.2, 0, 1) * (np.maximum(np.abs(u), np.abs(v)) < 3.2)
        f = both(both(np.abs(u) - 4.1, np.abs(v) - 4.1, 1.2), np.maximum(s(b) - 15.7 + tips, 9.5 - s(b)), 0.5)
        out["action"].append(skin(b, f, 6500))
        # pins, with round ends
        for x, y, r, top, long in ((27.8, -30.9, 1.45, 13.6, 0), (111.3, -24.3, *((1.0, 12.9, 0) if way > 0 else (1.45, 12.5, 0.7)))):
            z = sorted((way * 9, way * 15))
            b = Block((x - 3, y - 2.4, z[0]), (x + 3, y + 2.4, z[1]), 0.16)
            out["studs"].append(skin(b, both(np.hypot(np.maximum(np.abs(b.x - x) - long, 0), b.y - y) - r, np.maximum(s(b) - top, 9.5 - s(b)), 0.7), 1300))
        # rough plate where the serial number goes
        z = sorted((way * 11, way * 13.4))
        b = Block((105, -23.5, z[0]), (121, -15, z[1]), 0.22)
        f = both(both(np.abs(b.x - 113.1 + 0.12 * (b.y + 19) * (b.x < 112)) - 6.0, np.abs(b.y + 19.3) - 2.75, 0.6), np.maximum(s(b) - 12.55 - stipple(b, 0.25, 0.3), 11.5 - s(b)), 0.1)
        out["hard"].append(skin(b, f, 6000))
    # trigger, with two grooves along its front edge and holes for its pins
    b = Block((77, -56, -6), (99.5, -27, 6), 0.24)
    d = TRIGGER(b)
    f = both(d, np.abs(b.z) - 4.7, 0.6)
    ahead = (b.x > 90.4 + 0.09 * np.abs(b.y + 44)) & (b.y > -50.5) & (b.y < -30)
    for deep in (1.25, 2.3):
        f = cut(f, np.where(ahead, both(np.abs(d + deep) - 0.2, 4.35 - np.abs(b.z)), 9), 0.05)
    f = cut(f, both(np.abs(b.z) - 1.75, BLADE(b) - 0.4), 0.15)
    for x, y in ((91.2, -31.3), (88.6, -35.3)):
        f = cut(f, np.hypot(b.x - x, b.y - y) - 0.75, 0.15)
    out["trigger"].append(skin(b, f, 13000))
    # the red blade in the middle, and its tail behind
    b = Block((76, -55, -3), (99.5, -31, 3), 0.2)
    f = both(BLADE(b), np.abs(b.z) - 1.45, 0.4)
    f = np.minimum(f, both(rod(b.x, b.y, b.z, (78.4, -34.2, 0), (83, -35.4, 0), 0.75, flat=False), np.abs(b.z) - 1.45, 0.2))
    out["button"].append(skin(b, f, 6000))
    return out


def body():
    out = {}
    for part in (slide_part(), frame_part(), panels(), controls()):
        for name, p in part.items():
            out.setdefault(name, []).extend(p if isinstance(p, list) else [p])
    return out


# ---- things that come off ----
def magwell():
    b = Block((-2, -130, -19.5), (61, -113, 19.5), 0.32)
    d = MAGWELL(b)
    side = np.abs(b.z)
    # flares out like a bell, then a straight lip
    half = np.interp(b.y, [-128.2, -127.2, -123.4, -122.6, -117, -114.6], [17.2, 17.9, 17.9, 17.3, 15.8, 15.4]).astype(np.float32)
    # the band around the back sits in a little
    half = half - 1.0 * (b.x < 10.0 + 0.6 * np.clip(-122 - b.y, 0, 1))
    pull = np.maximum(0.72 * round_off((BELL(b.y) - b.x) / 15), 0.4 * round_off((b.x - HEEL(b.y)) / 7))
    f = both(d, (side - half + half * pull) * 0.86, 0.3)
    # a thumb scoop on each side to pull a stuck magazine
    f = cut(f, rod(b.x, b.y, side, (39.5, -127.6, 21.2), (55, -119.6, 16.8), 3.9), 0.2)

    # the hole up the middle, wide at the bottom so a magazine finds it
    lean = b.x - 28.6 - 0.285 * (b.y + 118)
    flare = np.clip(-119.5 - b.y, 0, None) * 0.42
    f = cut(f, both(np.abs(lean) - 17.5 - flare, side - 11.6 - flare, 4), 0.3)
    # room for the bottom of the grip
    f = cut(f, frame(b) - 0.05, 0.05)
    return {"hard": [skin(b, f, 30000)]}


def mag():
    out = {}
    # a steel tube with a rounded front, and the flat pad
    b = Block((4, -122, -12), (72, -44, 12), 0.36)
    lean = b.x - 28.6 - 0.285 * (b.y + 118)
    f = both(both(np.abs(lean) - 16.7, np.abs(b.z) - 10.9, 5), np.maximum(-121 - b.y, b.y + 47 - 0.2 * lean), 0.6)
    f = cut(f, both(np.abs(np.abs(b.z) - 11.3) - 0.8, np.abs(lean + 3) - 6, 0.3), 0.4)
    out["steel"] = [skin(b, f, 14000)]
    b = Block((5, -130.5, -14.5), (54, -118, 14.5), 0.3)
    lean = b.x - 28.6 - 0.285 * (b.y + 118)
    floor = -129.0 + 0.026 * (b.x - 10)
    f = both(both(np.abs(b.x - 29.8) - 19.8, np.abs(b.z) - 13.2, 5), np.maximum(floor - b.y, b.y + 125.2), 0.7)
    f = np.minimum(f, both(both(np.abs(lean) - 17.0, np.abs(b.z) - 11.2, 5), np.maximum(-127 - b.y, b.y + 120), 0.3))
    # a round button in the floor
    f = cut(f, np.maximum(np.abs(np.hypot(b.x - 29, b.z) - 3) - 0.25, b.y - floor - 0.5), 0.1)
    out["magazine"] = [skin(b, f, 18000)]
    return out


def plate():
    b = Block((16, 4, -14), (63.5, 11.5, 14), 0.24)
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    half = flank(x, y)[:, :, None]
    f = both(both(np.abs(b.x - 39.6) - 22.56, np.maximum(b.y - 10.25, 5.47 - b.y), 0.25), (np.abs(b.z) - half) * 0.82, 0.25)
    # two screws near the edges, down in their pockets
    side = np.abs(b.z) - 6.7
    r = np.hypot(b.x - 39.6, side)
    f = cut(f, np.maximum(r - 3.0, 6.3 - b.y), 0.1)
    head = both(r - 2.7 + 0.5 * np.clip(b.y - 8, 0, None), np.maximum(b.y - 8.6, 6.0 - b.y), 0.4)
    a = np.arctan2(side, b.x - 39.6)
    head = cut(head, np.maximum(r - 1.15 - 0.2 * np.cos(6 * a), 7.9 - b.y), 0.05)
    return {"receiver": [skin(b, f, 20000)], "screws": [skin(b, head, 8000)]}


def front_sight():
    b = Block((194.5, 8.5, -7), (209, 16.5, 7), 0.18)
    side = Shape(dots("195.8,10.8 195.9,14.2 196.3,15 198.1,15.3 205.3,15.2 206.6,14.9 207.3,14.4 207.8,12.6 207.7,10.8"), 0.06, 3)
    f = both(side(b), np.abs(b.z) - 1.9, 0.25)
    f = np.minimum(f, both(np.abs(b.x - 202.8) - 3.2 + 0.55 * (b.y - 9.1), np.maximum(np.maximum(9.1 - b.y, b.y - 11), np.abs(b.z) - np.where(b.y < 10.3, 6.4, 1.9)), 0.1))
    dot = np.hypot(b.y - 13.4, b.z)
    f = cut(f, np.maximum(dot - 1.2, b.x - 196.5), 0.05)
    c = Block((195.6, 11.8, -1.6), (197.2, 15, 1.6), 0.1)
    return {"sights": [skin(b, f, 9000)], "bead": [skin(c, both(np.hypot(c.y - 13.4, c.z) - 1.12, np.abs(c.x - 196.4) - 0.35, 0.1), 900)]}


def rear_sight():
    b = Block((3.5, 7.5, -9), (18.5, 17.5, 9), 0.18)
    side = Shape(dots("4.8,10.3 4.8,15.6 5.2,16.2 5.8,16.4 11.7,16.2 15.3,15.9 16.6,15.7 16.9,15.3 16.4,10.3"), 0.06, 3)
    f = both(side(b), np.abs(b.z) - 6.6, 0.25)
    f = np.minimum(f, both(np.abs(b.x - 11.3) - 3.25 + 0.42 * (b.y - 8.2), np.maximum(np.maximum(8.2 - b.y, b.y - 11), np.abs(b.z) - np.where(b.y < 10.2, 8.2 - 0.77 * (b.y - 8.3), 6.6)), 0.1))
    f = cut(f, both(np.abs(b.z) - 1.6, 13.1 - b.y), 0.05)
    # fine lines across the front face
    lines = np.abs(b.y / 0.7 - np.round(b.y / 0.7)) * 0.7
    f = cut(f, np.maximum(lines - 0.17, 16.55 + 0.1 * (b.y - 15) - b.x), 0.03)
    dot = np.hypot(b.y - 13.6, np.abs(b.z) - 3.7)
    f = cut(f, np.maximum(dot - 1.0, b.x - 5.3), 0.05)
    beads = []
    for z in (-3.7, 3.7):
        c = Block((4.6, 12.2, z - 1.4), (6, 15, z + 1.4), 0.1)
        beads.append(skin(c, both(np.hypot(c.y - 13.6, c.z - z) - 0.93, np.abs(c.x - 5.2) - 0.3, 0.1), 800))
    return {"sights": [skin(b, f, 14000)], "bead": beads}


PARTS = {"body": body, "backstrap": lambda: {k: [v] for k, v in backstrap().items()}, "magwell": magwell, "mag": mag, "plate": plate, "front": front_sight, "rear": rear_sight}
# quick looks at one piece of the body
BITS = {"slide": slide_part, "frame": frame_part, "panels": panels, "controls": controls}


# carves the named files, or the whole gun
def run(gun, out, names, parts, bits):
    for name in names or parts:
        made = (parts.get(name) or bits[name])()
        write(os.path.join(out, f"{gun}-{name}.glb"), {k: glue(*v) if isinstance(v, list) else v for k, v in made.items()})


if __name__ == "__main__":
    run("caniksfx", sys.argv[1], sys.argv[2:], PARTS, BITS)
