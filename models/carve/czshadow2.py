# a cz shadow 2, traced off the maker's photos of both sides. x runs from the tip of the beavertail to the muzzle, y up with zero at the
# middle of the barrel, z toward the right hand side. millimetres. use: python czshadow2.py folder [names]
import sys

import numpy as np

from plain import mirror, skin
from solid import Block, both, cut, join, ramp, rounded
from staccatop import Parts, arc, build, flat, pillow, pin, plug



# it was traced from a line a little under the bore. this is how far under
BORE = 1.3

# ---- slide ----
# half width of the slide on the way up: it flares at the bottom and slants in over the flat
FLANK = [-3, -0.4, 8.0, 11.3, 11.95], [12.2, 11.3, 11.3, 7.9, 5.4]
SLIDE = [(24, -3), (25, -0.4), (29.6, 9.4), (30.2, 9.9), (53, 9.9), (53, 11.95), (213.7, 11.95), (213.7, -3)]
PORT = [(93.1, -0.4), (93.1, 6.9), (94.6, 8.9), (97.8, 10.5), (99.5, 14), (124, 14), (123.3, 9.5), (123.2, 7.7), (119.4, 3.2), (116.0, 1.1), (112.5, 0.0), (108.6, -0.4)]
DISH = [(95.7, -0.4), (95.7, 19.9), (124.0, 19.9), (124.5, 9.7), (123.7, 7.7), (119.8, 3.2), (116.3, 1.0), (112.9, -0.2), (108.6, -0.5)]
SCOOP = np.vstack([arc((72.9, 3.3), (74.2, 5.7), (75.9, 8.0), (78.1, 9.1), (81.1, 9.4), n=20), [(92.2, 9.4), (94.0, 7.0), (96.8, 7.0), (96.8, 3.3)]])
POCKET = [(67.0, -0.6), (68.3, 3.0), (96.8, 3.0), (96.8, -0.6)]


# slanted cuts for grip, deep along the back edge and running out toward the front
def teeth(b, f, first, pitch, count, lean, wide, deep, top, foot):
    u = b.x - lean * b.y - first
    k = np.clip(np.floor((u + 0.4) / pitch), 0, count - 1)
    u = u - k * pitch
    # how far the cut goes in at this spot
    into = np.minimum(deep * (1 - u / wide), foot(b.y, u))
    half = np.interp(b.y, *FLANK).astype(np.float32)
    return cut(f, np.maximum(np.maximum(-u, u - wide) * 0.9, np.maximum(b.y - top, half - into - np.abs(b.z))), 0.08)


def slide(m):
    b = Block((23, -25, -13), (215, 13, 13), 0.42)
    az, r = np.abs(b.z), np.hypot(b.y - BORE, b.z)
    half = np.interp(b.y, *FLANK).astype(np.float32)
    f = both(flat(b, SLIDE), (az - half) * 0.85, 0.25)
    # the nose is cut back all around
    f = both(f, (az - 9.1 - 0.58 * (213.7 - b.x)) * 0.86, 0.1)
    f = both(f, (r - 10.9 - 1.1 * (213.7 - b.x)) * 0.67, 0.1)
    # the lug under the barrel, and the rails hidden inside the frame
    low = np.where(b.y > -16, az - 8, np.hypot(b.y + 16, b.z) - 8)
    lug = both(both(low, np.abs(b.x - 200) - 13.7, 0.2), (low + 1.7 - 1.1 * (213.7 - b.x)) * 0.67, 0.1)
    lug = cut(lug, np.maximum(np.abs(b.y + 6.6) - 1.3, 6.2 - az), 0.1)
    f = np.minimum(f, np.maximum(lug, b.y))
    f = np.minimum(f, np.maximum(np.maximum(az - 9.6, np.abs(b.y + 4) - 3), np.abs(b.x - 118) - 91))
    f = teeth(b, f, 34.9, 4.45, 8, 0.52, 3.1, 1.4, 8.9, lambda y, u: 0.42 * (y - 0.9 + 0.35 * u))
    f = teeth(b, f, 157.8, 4.97, 8, 0.43, 3.5, 1.4, 8.9, lambda y, u: 9)
    # the opening on the right, a hollow for the barrel under it, and the dish around it
    f = cut(f, both(flat(b, DISH), (11.4 - 0.55 * np.clip(b.x - 118, 0, None) - b.z) * 0.8), 0.1)
    f = cut(f, both(flat(b, PORT), -3.2 - b.z, 0.5), 0.2)
    f = cut(f, np.maximum(r - 10.3, np.abs(b.x - 109.5) - 13.8), 0.1)
    # behind it a scooped face over the claw
    fall = 9.9 + 1.4 * ramp(77.5, 73, b.x)
    f = cut(f, both(flat(b, SCOOP), fall - b.z, 0.1), 0.15)
    f = cut(f, both(flat(b, POCKET), 8.6 - b.z, 0.1), 0.1)
    f = cut(f, np.maximum(np.maximum(np.abs(b.x - 82) - 0.7, 10.6 - b.y), -b.z - 1), 0.05)
    # holes in the nose, with a ring around the big one
    f = cut(f, np.maximum(r - 8.3, 150 - b.x), 0.15)
    f = cut(f, np.maximum(np.abs(r - 9.7) - 0.35, 213.1 - b.x), 0.1)
    f = cut(f, np.maximum(np.hypot(b.y + 15.6, b.z) - 3.6, 205 - b.x), 0.15)
    # a dished spot on both sides for the screw that holds the front sight
    f = cut(f, np.sqrt(((b.x - 208.4) / 3.4) ** 2 + ((b.y - 10.3) / 1.9) ** 2 + ((az - 10.4) / 2.6) ** 2) * 2 - 2, 0.05)
    # slots that hold the sights
    f = cut(f, np.maximum(np.abs(b.x - 207.5) - 7.2, np.maximum(10.9 - b.y, az - 2.3)), 0.05)
    # fine lines along the top
    f = cut(f, np.maximum(np.maximum(np.abs((b.z / 1.1) % 1 - 0.5) * 1.1 - 0.2, 11.6 - b.y), np.maximum(az - 4.6, 60 - b.x)), 0.03)
    # the plate in the back
    back = b.x - np.interp(b.y, [-3, -0.4, 9.4], [24, 25, 29.6])
    f = cut(f, np.maximum(np.abs(both(az - 4.8, np.abs(b.y - 2) - 7.4, 0.4)) - 0.16, back - 0.6), 0.05)
    f = cut(f, np.maximum(r - 1.6, back - 1.2), 0.15)
    m["receiver"].append(skin(b, f, 92000))
    for w in (1, -1):
        m["screws"].append(socket((208.4, 10.2, 9.0), 1.45, w))


# a small round screw with a hex hole
def socket(at, r, w=1, count=1800):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 * w - 2.6), (x0 + r + 1, y0 + r + 1, z0 * w + 1.6), 0.24)
    u, v, h = b.x - x0, b.y - y0, b.z * w - z0
    hexa = np.max([np.abs(u * np.cos(a) + v * np.sin(a)) for a in np.radians([0, 60, 120])], axis=0) - r * 0.5
    return skin(b, cut(both(np.hypot(u, v) - r, np.maximum(h, -2 - h), 0.25), np.maximum(hexa, -1.1 - h), 0.05), count)


# the claw on the right side of the slide
def claw(m):
    b = Block((66, -2, 7), (97, 4, 13), 0.24)
    shape = [(69.2, -0.3), (69.2, 2.7), (73.2, 2.7), (92.9, 2.7), (92.9, 1.8), (90.3, -0.3)]
    face = np.interp(b.x, [70, 73.2, 75.4], [10.3, 10.6, 11.35]) - 0.5 * np.clip(0.6 - b.y, 0, None) - 0.5 * np.clip(b.y - 2, 0, None)
    f = both(flat(b, shape), np.maximum(b.z - face, 8 - b.z), 0.2)
    m["hard"].append(skin(b, f, 7000))
    m["hard"].append(pin((73.2, -0.6, 10.4), 1.0, 0.4))


def barrel(m):
    # the block that fills the opening
    b = Block((94, -11, -11), (126, 12, 12), 0.34)
    r = np.hypot(b.y - BORE, b.z)
    shape = rounded([(95.2, -9), (123.4, -9), (123.4, 10), (95.2, 10)], [0.3, 0.3, 3, 4])
    round_ = np.hypot(np.clip(np.abs(b.z) - 4.4, 0, None), np.clip(b.y - 4.6, 0, None)) - 5.5
    f = both(both(flat(b, shape), np.abs(b.z) - 9.9, 0.4), np.where(b.y > 4.6, round_, np.abs(b.z) - 9.9), 0.3)
    m["barrel"].append(skin(b, f, 12000))
    # the tube, with a rounded bead at the muzzle
    b = Block((190, -8, -9), (219, 11, 9), 0.3)
    r = np.hypot(b.y - BORE, b.z)
    bead = both(r - 7.45, np.abs(b.x - 214.6) - 2.4, 1.0)
    f = join(both(r - 7.0, np.maximum(b.x - 216, 191 - b.x), 0.2), bead, 0.5)
    m["barrel"].append(skin(b, cut(f, r - np.interp(b.x, [214.6, 217], [4.9, 5.7]), 0.5), 16000))
    m["bore"].append(plug((192, 212.6), BORE, 5.0))
    # the end of the spring rod
    b = Block((202, -20, -5), (216, -11, 5), 0.24)
    r = np.hypot(b.y + 15.6, b.z)
    m["steel"].append(skin(b, both(r - 2.75, np.maximum(b.x - 213.9, 203 - b.x), 0.5), 2500))


# ---- sights ----
def front(m):
    shape = [(198.7, 12.6), (198.1, 13), (198.1, 17.4), (198.5, 17.7), (200.4, 17.7), (201.5, 16.9), (208.9, 16.7), (210.5, 17.4), (212.1, 17.4), (213.8, 11.0), (200.5, 11.0), (201.1, 12.6)]
    b = Block((197, 9.5, -4), (216, 19, 4), 0.2)
    az = np.abs(b.z)
    f = both(flat(b, shape), az - np.where(b.y < 12.6, 2.2, 1.65), 0.15)
    f = cut(f, np.maximum(np.abs((b.y / 0.66) % 1 - 0.5) * 0.66 - 0.16, b.x - 198.35) + 9 * (b.y < 12.9), 0.04)
    rod_ = np.hypot(b.y - 16.35, b.z) - 0.78
    m["sights"].append(skin(b, cut(f, rod_, 0.05), 11000))
    m["orange"].append(skin(b, both(rod_ + 0.04, np.abs(b.x - 205.8) - 6.9, 0.1), 2500))


# the rear sight: a base that slopes up, and a blade behind it that moves on a pin
BASE = [(33.5, 10.3), (33.6, 13.9), (35.1, 16.9), (36.5, 18.2), (49.0, 15.1), (50.1, 14.1), (51.9, 8.6), (42.9, 8.6), (42.1, 10.3)]
BLADE_R = [(28.7, 10.3), (28.3, 15.9), (30.2, 19.1), (33.1, 19.0), (36.1, 18.0), (33.3, 15.7), (32.9, 10.3)]


def rear(m):
    b = Block((26, 7, -11), (56, 21, 11), 0.26)
    az = np.abs(b.z)
    side = az - 8.0 + 0.5 * np.clip(b.y - 15.6, 0, None)
    base = both(flat(b, BASE), side, 0.25)
    # a channel down the middle of the top with the height screw in it
    lid = 18.3 - 0.235 * (b.x - 38)
    base = cut(base, np.maximum(np.maximum(np.abs(b.x - 43) - 4.2, az - 3.6), lid - 2.2 - b.y), 0.2)
    base = cut(base, np.maximum(np.hypot(b.x - 50.2, az - 4.2) - 1.1, lid - 1.5 - b.y), 0.1)
    base = cut(base, np.maximum(np.abs(np.hypot(b.x - 41.7, b.y - 12.2) - 1.95) - 0.14, 8.1 - az), 0.05)
    head = np.hypot(b.x - 43, b.z)
    base = np.minimum(base, cut(both(head - 2.5, np.maximum(b.y - lid + 0.6, 12 - b.y), 0.3), np.maximum(np.abs(b.z) - 0.4, lid - 1.5 - b.y), 0.1))
    blade = both(flat(b, BLADE_R), side, 0.25)
    blade = cut(blade, both(az - 1.5, 15.9 - b.y, 0.1), 0.05)
    blade = cut(blade, np.maximum(np.abs((b.y / 0.66) % 1 - 0.5) * 0.66 - 0.16, b.x - np.interp(b.y, [10.7, 16, 19.3], [28.8, 28.4, 30.2]) - 0.17) + 9 * ((b.y > 15.4) | (b.y < 11)), 0.04)
    # a neck that carries the blade, hidden inside
    neck = np.maximum(np.maximum(np.abs(b.x - 36) - 3, az - 6), np.abs(b.y - 13) - 1.8)
    m["sights"].append(skin(b, np.minimum(np.minimum(base, blade), neck), 32000))


# ---- frame ----
FRAME = np.vstack([[(23.7, -3.4), (23.3, -8)], arc((22.6, -10.6), (22.3, -13), (21.2, -15.8), (19, -17.8), (16, -19.2), (13.2, -19.8), (11.2, -19.0), (7.5, -18.3), (5.5, -18.2), (4.0, -19.1), (3.9, -20.4), (5.2, -21.5), (8.3, -22.7), (12.6, -24.1), (16.7, -24.7), (20.1, -24.9), n=60),
                   arc((22.1, -25.7), (24.6, -27.2), (27.4, -29.8), (29.2, -33.2), (29.9, -36.8), (29.8, -41.2), (28.5, -45.5), (25.9, -50.0), n=30), [(20.6, -55.6), (17.3, -59.8), (15.8, -62.5), (14.4, -66.0), (12.6, -72.4), (10.0, -82.4), (7.6, -90.8), (6.0, -96.7), (4.6, -102.2), (5.2, -106.2), (5.3, -109.6), (5.9, -111.9), (7.1, -113.5)],
                   [(12, -115.2), (43, -117.0), (50.6, -116.6), (54.2, -114.6), (54, -112)], arc((53, -109), (52.8, -106.8), (53.1, -105.2), (54.0, -104.4), n=10), [(55.3, -103.6), (66.8, -62), (66.8, -60.4)],
                   arc((67.1, -58), (68.8, -55.8), (71, -54.6), (75, -54.2), (79, -54.9), (84, -57), (89, -59.4), (95, -61), (104, -61.7), (113, -62), (118.6, -61.6), (123.2, -59.9), (126, -57), n=50),
                   [(127, -55.6), (126.8, -39.6)], arc((126.9, -37), (127.9, -33.4), (129.2, -30.3), (132, -28.3), (135.6, -27.2), (140, -27.1), n=16), [(143.6, -27.3), (146.8, -28.6), (208.6, -28.6), (211.9, -27.4), (212.2, -26), (212.2, -3.4)]])
WINDOW = np.vstack([arc((78.8, -44), (79.2, -48), (81.3, -52.5), (84.6, -56), (88.6, -58.2), (93, -59.2), n=24), [(116, -59.6)], arc((119.6, -59.2), (122.7, -57.3), (124, -54), n=8), [(124.3, -42)], arc((123.7, -38), (121.9, -34.3), (118.8, -30.9), (115.4, -28.2), (112, -27), (108.4, -27.1), (105, -28.4), n=24), [(98, -29.4), (90.4, -30.2)], arc((86.6, -32.4), (82.8, -35.6), (80, -39.6), n=10)])
# the lower front half is hollowed out, down to a thin guard
ZONE = np.vstack([arc((62.9, -53.8), (67.6, -47.9), (69.1, -41.0), (71.8, -33.1), (76.3, -25.7), (81.6, -20.8), (87.5, -18.2), (93.4, -17.1), (100.3, -16.7), (111.1, -17.2), (121.9, -17.6), (128.8, -18.0), (133.7, -19.2), (137.6, -20.8), (140.6, -22.3), (142.9, -24.6), (145.5, -26.7), n=70), [(150, -75), (70, -75)]])
# and the back is scooped away for the web of the hand
WEB = np.vstack([arc((21.6, -9.6), (24.1, -10.1), (27.0, -11.1), (30.5, -13.1), (33.4, -16.2), (35.4, -19.4), (36.7, -23.3), (37.7, -27.7), (38.4, -32.6), (38.7, -39.0), n=50), [(-20, -40), (-20, -8)]])
PANEL = np.vstack([[(39.5, -32.1), (40.1, -30.0), (52.8, -25.5), (66.8, -25.5), (67.9, -26.8), (67.0, -31.1), (48.8, -88.0), (44.8, -102.7), (43.5, -109.6), (43.3, -116.0)], [(11.6, -116.6), (7.4, -112.2)], arc((8.6, -106.5), (8.9, -101.6), (10.3, -95.7), (12.8, -86.8), (15.0, -78.9), (17.3, -73.4), (19.6, -66.0), (21.7, -61.1), (24.5, -55.8), (29.9, -47.8), (32.9, -42.3), (34.5, -37.4), (35.0, -32.9), n=40)])
# front and back edge of the grip, for the rough strips
FRONT = [-101.6, -62], [55.8, 66.8]
BACK = [-103.5, -91.5, -83, -73, -66.5, -63, -60], [4.6, 7.7, 10.1, 12.7, 14.4, 15.8, 17.5]
AXIS = np.array([0.268, 0.963])


# half width of the frame everywhere, seen from the side
def thick(b):
    x, y = np.broadcast_arrays(b.x, b.y)
    step = ramp(35, 38, x) * ramp(84, 80, x) * (1 + 0.6 * (y > -21.2))
    half = np.where(y > -20.6, 12.6, 12.6 - 0.7 * step).astype(np.float32)
    # the rail cuts under the front end
    lip = np.interp(y, [-28.6, -27.8, -26.4, -26.2, -24.5, -22.5, -20.5], [6.4, 8.6, 8.9, 8.7, 10.3, 10.3, 12.6]).astype(np.float32)
    lip = np.where((x > 208.6) & (y < -23), np.minimum(lip + 0.6 * (x - 208.6), np.interp(y, [-28.6, -27.4, -23], [7, 9.6, 10.6])), lip)
    half = np.where((x > 139.5) & (y < -20.5), 12.6 - (12.6 - lip) * ramp(139.5, 147, x), half).astype(np.float32)
    into = np.clip(-flat(b, ZONE) / 13.5, 0, 1) * ramp(66, 80, x + 0.28 * (y + 50))
    half = half - 7.9 * (1 - (1 - into) ** 1.3)
    into = np.clip(-flat(b, WEB) / 14, 0, 1) * ramp(-46, -34, y)
    half = half - 5.4 * (1 - (1 - into) ** 1.3)
    # thinner toward the tail
    return np.where(x < 27, np.minimum(half, np.interp(x, [0, 6, 14, 21, 27], [5.4, 7, 8.6, 11.2, 12.6])), half).astype(np.float32)


def shell(b):
    d = flat(b, FRAME)
    az, half = np.abs(b.z), thick(b)
    # round at the back and front of the grip, crisp up top and along the rail
    hand = ramp(-18, -34, b.y) * ramp(84, 70, b.x + 0.28 * (b.y + 50))
    deep = 1.0 + 8.5 * hand
    t = np.clip(1 + np.minimum(d, 0) / deep, 0, 1)
    f = both(d, (az - half * (1 - (0.07 + (0.42 + 0.33 * ramp(38, 48, b.x - 0.28 * (b.y + 80))) * hand) * (1 - np.sqrt(np.maximum(1 - t * t, 0))))) * 0.86, 0.6)
    # the front corners are rounded, seen from above
    near = np.hypot(np.clip(b.x - 206.4, 0, None) * 0.55, np.clip(az - 9.4, 0, None))
    return both(f, np.where((b.x > 206.4) & (az > 9.4), near - 3.2, -9), 0.1)


def frame(m):
    b = Block((-1, -119, -13.6), (214, -2.6, 13.6), 0.42)
    az = np.abs(b.z)
    f = shell(b)
    f = cut(f, flat(b, WINDOW), 0.9)
    # a flat bed for each grip panel
    f = cut(f, np.maximum(flat(b, PANEL) - 0.12, 8.2 - az), 0.1)
    # a hollow over the trigger
    f = cut(f, np.sqrt(((b.x - 111) / 9.5) ** 2 + ((b.y + 28.5) / 4.8) ** 2 + ((az - 9) / 4) ** 2) * 4 - 4, 1.6)
    # a bowl in the top of the tail
    f = cut(f, np.sqrt(((b.x - 11) / 9) ** 2 + (b.z / 5.6) ** 2 + ((b.y + 17.2) / 4.4) ** 2) * 4 - 4, 0.8)
    # the trough the slide runs in, open at the front, and a slot for the hammer
    f = cut(f, np.maximum(az - 10.0, -7.4 - b.y), 0.1)
    low = np.where(b.y > -16, az - 8.3, np.hypot(b.y + 16, b.z) - 8.3)
    f = cut(f, np.maximum(low, 130 - b.x), 0.3)
    f = cut(f, both(np.maximum(az - 4.6, b.x - 48), -17.6 - b.y, 0.6), 0.3)
    # up the middle goes the magazine, wider at the mouth
    mid = 30.6 + 0.278 * (b.y + 116)
    wide = 0.45 * np.clip(-112.6 - b.y, 0, None)
    f = cut(f, both(both(az - 7.4 - wide, np.abs(b.x - mid + 1.2) - 16 - wide, 4), b.y + 32, 0.4), 0.4)
    f = cut(f, both(az - 3.7, np.abs(b.x - 97) - 7, 0.3) + 99 * (np.abs(b.y + 26) > 9), 0.3)
    # grooves across the front of the guard
    ribs = np.abs(((b.y + 39.8) / 1.27) % 1 - 0.5) * 1.27 - 0.36
    f = cut(f, np.maximum(np.maximum(ribs, 126.4 - b.x), np.abs(b.y + 47.4) - 7.6), 0.15)
    # the slot across the rail
    f = cut(f, np.maximum(np.abs(b.x - 173.6 - 0.12 * (b.y + 27)) - 2.9, b.y + 25.8), 0.1)
    # dished spot around the slide stop pin, and the holes
    dish = np.sqrt(((b.x - 93.6) / 7.6) ** 2 + ((b.y + 10.8) / 3.9) ** 2 + ((b.z - 12.9) / 2.2) ** 2)
    f = cut(f, dish * 2.2 - 2.2, 0.15)
    f = cut(f, np.maximum(np.hypot(b.x - 93.9, b.y + 10.8) - 2.75, 8 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 81.6, b.y + 9.8) - 0.95, 9.5 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 108.8, b.y + 10.3) - 1.75, 9.5 - b.z), 0.15)
    # an arched pocket with the trigger pin in it
    arch = np.where(b.y > -20.3, np.hypot(b.x - 96.4, b.y + 20.3) - 2.2, np.maximum(np.abs(b.x - 96.4) - 2.2 - 0.12 * np.clip(-20.3 - b.y, 0, None), -23 - b.y))
    f = cut(f, np.maximum(arch, 8.4 - az), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 30.3, b.y + 18.9) - 2.1, 8 - az), 0.15)
    # seat for the magazine catch
    f = cut(f, np.maximum(keyhole(b), 5 - b.z), 0.1)
    f = cut(f, np.maximum(np.hypot(b.x - 72.2, b.y + 47.4) - 4.3, 5 + b.z), 0.15)
    # beds for the rough strips
    f = cut(f, np.maximum(strip(b), -shell(b) - 0.95), 0.05)
    f = cut(f, np.maximum(spine(b), -shell(b) - 0.95), 0.05)
    m["receiver"].append(skin(b, f, 110000))
    for w in (1, -1):
        m["steel"].append(pin((30.3, -18.9, 8.8), 1.8, 0.4, w))
        m["steel"].append(ring((96.8, -20.6, 9.6), 1.5, w))
    m["steel"].append(pin((108.8, -10.3, 11.7), 1.25, 0.3))


# a pin with a hole down its middle
def ring(at, r, w):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 * w - 2.6), (x0 + r + 1, y0 + r + 1, z0 * w + 2), 0.2)
    d, h = np.hypot(b.x - x0, b.y - y0), b.z * w - z0
    return skin(b, cut(both(d - r, np.maximum(h - 0.5, -2 - h), 0.3), np.maximum(d - 0.7, -0.6 - h), 0.1), 1800)


# where the rough strips sit: down the front of the grip and down the back
def strip(b):
    edge = np.interp(b.y, *FRONT)
    end = b.y + 0.05 * (b.x - 60)
    return np.maximum(np.maximum(end + 60.9, -103.4 - end), edge - 7.3 - b.x)


def spine(b):
    edge = np.interp(b.y, *BACK)
    return np.maximum(np.maximum(b.y + 60.2, -102.4 - b.y), np.maximum(b.x - edge - 5, np.abs(b.z) - 7.4))


# sharp little pyramids in rows, wrapped around a round edge. mid is where the turn is centered
def spikes(b, mid, r, pitch, way):
    row = np.abs(((b.y * AXIS[1] + b.x * AXIS[0]) / pitch) % 1 - 0.5) * 2
    turn_ = np.arctan2(b.z, (b.x - mid) * way) * r
    col = np.abs((turn_ / pitch) % 1 - 0.5) * 2
    return 0.8 * np.maximum(row, col)


def straps(m):
    b = Block((38, -103, -13), (67, -60, 13), 0.24)
    f = shell(b)
    g = both(f - 0.12 + spikes(b, np.interp(b.y, *FRONT) - 11, 11, 1.5, 1), np.maximum(strip(b) + 0.05, -1.7 - f))
    g = cut(g, np.maximum(flat(b, PANEL) - 0.12, 8.2 - np.abs(b.z)))
    m["receiver"].append(skin(b, g, 62000))
    b = Block((1, -104, -9), (22, -59, 9), 0.24)
    f = shell(b)
    g = both(f - 0.12 + spikes(b, np.interp(b.y, *BACK) + 9, 9, 1.5, -1), np.maximum(spine(b) + 0.05, -1.7 - f))
    m["receiver"].append(skin(b, g, 30000))


# ---- hammer, safeties, slide stop, magazine catch ----
HAMMER = [(19.7, 8.3), (20.2, 9.9), (21.0, 10.4), (23.8, 10.2), (25.8, 9.3), (31, 6), (31, -6), (36, -12), (34, -16), (28, -15), (25.6, -8), (21.4, 1.7), (19.6, 5.8)]


def hammer(m):
    b = Block((17, -17, -5), (38, 12, 5), 0.28)
    d = flat(b, HAMMER)
    f = both(d, np.abs(b.z) - 3.9, 0.4)
    f = cut(f, np.maximum(np.hypot((b.x - 23.4) * 1.25, b.y - 6.2) - 1.9, 0), 0.4)
    # steps across the top for the thumb
    f = cut(f, np.maximum(np.abs((b.x / 1.15) % 1 - 0.5) * 1.15 - 0.27, 10.0 - b.y), 0.1)
    m["hard"].append(skin(b, f, 11000))


SAFE = np.vstack([arc((43.1, -18.6), (41.1, -16.9), (40.0, -14.3), (39.5, -12.0), (40.0, -9.4), (41.3, -7.3), (43.3, -6.1), n=20), [(53.3, -6.2), (61.3, -9.7), (62.9, -11.2), (62.7, -13.3), (61.9, -16.7), (60.0, -18.6)]])


def safety(m):
    for w in (1, -1):
        b = Block((37, -20, 11 if w > 0 else -18.5), (64, -4, 18.5 if w > 0 else -11), 0.22)
        s = b.z * w
        # a flat paddle with a ledge across the middle that rises toward the front
        band = np.abs(b.y + 12.1) - 2.55
        ledge = b.x + 0.35 * (b.y + 12) > 48.8
        face = np.where(band < 0, np.where(ledge, 15.5, 13.9), 15.0) - 1.3 * np.clip(b.x - 59.4, 0, None)
        f = both(flat(b, SAFE), np.maximum((s - face) * 0.85, 12 - s), 0.25)
        lines = np.abs(((b.y + 13.7) / 0.62) % 1 - 0.5) * 0.62 - 0.15
        f = cut(f, np.maximum(np.maximum(lines, face - 0.35 - s), np.maximum(np.abs(b.x - 55.3) - 4.9, np.abs(b.y + 12.3) - 1.7)), 0.04)
        m["hard"].append(skin(b, f, 9000))
        m["button"].append(pin((60.2, -7.1, 12.5), 1.55, 0.25, w))
    m["steel"].append(pin((44.1, -11.1, 13.9), 1.75, 0.8))


STOP = np.vstack([[(65.4, -16.4)], arc((64.4, -15.6), (64.3, -14.4), (64.8, -12.4), n=6), [(66.2, -7.2)], arc((66.8, -6.2), (67.8, -5.8), n=4), [(84.4, -6.1), (85.4, -7.6), (96.6, -7.8)], arc((97.9, -8.6), (97.8, -10), (96.4, -14.6), (95.4, -16.4), (93.6, -17), n=12)])


def leftside(m):
    b = Block((62, -19, -18.5), (100, -4, -11), 0.24)
    s = -b.z
    lean = b.x + 0.3 * (b.y + 12)
    # the pad at the back stands out in three steps
    face = np.where(b.y > -8.7, 14.0, 14.5)
    pad = np.where(b.y > -12.0, np.where(lean < 78.4, 16.6, 14.5), np.where(b.y > -14.8, np.where(lean < 75.2, 15.9, 14.5), np.where(lean < 73, 15.2, 14.5)))
    f = both(flat(b, STOP), np.maximum(s - np.where(b.y > -8.7, face, pad), 12 - s), 0.25)
    m["hard"].append(skin(b, f, 11000))
    # the end of its pin on the other side, with a flat on top
    b = Block((90, -15, 6), (98, -7, 15), 0.22)
    r = np.hypot(b.x - 93.9, b.y + 10.8)
    f = both(r - 2.45, np.maximum(b.z - 13.6, 7 - b.z), 0.3)
    f = cut(f, np.maximum(-9.3 - b.y, 12.2 - b.z), 0.1)
    f = cut(f, np.maximum(r - 0.6, 12.8 - b.z), 0.1)
    m["steel"].append(skin(b, f, 3500))


# the catch: a big round end and a small one, joined
def keyhole(b):
    big = np.hypot((b.x - 71.4) * 0.95, b.y + 48) - 3.95
    small = np.hypot(b.x - 64.6, b.y + 46.2) - 2.65
    neck = np.maximum(np.abs(b.y + 46.7 + 0.2 * (b.x - 67)) - 2.2, np.abs(b.x - 67.6) - 3)
    return join(np.minimum(big, small), neck, 1.0)


CATCH = rounded([(60.4, -50.4), (62.4, -42.6), (67.4, -42.0), (72.6, -44.6), (74.4, -48.4), (72.8, -53.0), (70.2, -53.2)], [1.6, 2.6, 4, 4, 4, 2, 2])


def catch(m):
    b = Block((61, -53, 4), (78, -41, 13), 0.24)
    f = both(keyhole(b) + 0.22, np.maximum(shell(b) + 0.15, 5 - b.z), 0.3)
    m["hard"].append(skin(b, f, 6000))
    # on the left a rough thumb pad on a round post
    b = Block((58, -55, -19), (78, -40, -4), 0.2)
    s = -b.z
    f = both(flat(b, CATCH), np.maximum(s - 16.6, 14.4 - s), 0.4)
    u, v = b.x * 0.963 - b.y * 0.268, b.x * 0.268 + b.y * 0.963
    screw = np.hypot(b.x - 70.2, b.y + 48.2)
    for t in (u, v):
        f = cut(f, np.maximum(np.maximum(np.abs((t / 1.12) % 1 - 0.5) * 1.12 - 0.26, 16.25 - s), 2.9 - screw), 0.05)
    f = join(f, both(np.hypot(b.x - 72.2, b.y + 47.4) - 4.0, np.maximum(s - 15, 5 - s), 0.3), 0.3)
    f = cut(f, np.maximum(screw - 2.6, 15.6 - s), 0.1)
    m["hard"].append(skin(b, f, 16000))
    m["screws"].append(star((70.2, -48.2, 16.4), 2.45, 1.05, -1))


# a flat screw head with a six pointed star in it
def star(at, r, sock, w, count=4500):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 * w - 3), (x0 + r + 1, y0 + r + 1, z0 * w + 3), 0.22)
    u, v, h = b.x - x0, b.y - y0, b.z * w - z0
    d = np.hypot(u, v)
    f = both(d - r, np.maximum(h, -2.4 - h), 0.35)
    return skin(b, cut(f, np.maximum(d - sock - 0.2 * sock * np.cos(6 * np.arctan2(v, u)), -1.5 - h), 0.1), count)


# ---- trigger ----
BLADE = np.vstack([arc((101.5, -28), (101.3, -31.5), (100.7, -35), (100.5, -38.5), (100.9, -42.5), (102.4, -46.5), (105.4, -50), (109.0, -52.1), (111.2, -52.6), n=40), [(111.5, -53.1), (110.2, -53.5)],
                   arc((107.4, -53.2), (103.5, -51.2), (100.4, -47.6), (98.6, -43), (98.1, -38.5), (98.0, -36), n=24), [(97.0, -33.8), (93.0, -29.8), (92.1, -26), (101.5, -26)]])


def trigger(m):
    b = Block((90, -55, -5), (113, -25, 5), 0.24)
    d = flat(b, BLADE)
    wide = np.where((b.x < 97.2) & (b.y > -36), 1.9, 3.3)
    f = both(d, (np.abs(b.z) - wide) * 0.9, 0.5)
    f = cut(f, np.hypot(b.y + 34.4, b.z) - 0.75 + 9 * (d < -1.6), 0.1)
    m["polished"].append(skin(b, f, 15000))


# ---- grip panels ----
# how far a spot is behind the straight front edge, and how far up along it
def along(b):
    x, y = b.x - 67.4, b.y + 31.2
    return -(x * 0.950 - y * 0.311), x * 0.311 + y * 0.950


def panel(w):
    b = Block((3, -118, 7.6), (69, -25, 16), 0.24)
    d = flat(b, PANEL)
    # only the back edge rolls over
    ends = flat(b, np.vstack([[(39, 20), (200, 20), (200, -160), (4, -160)], PANEL[-41:]]))
    f = both(pillow(d, b.z, 13.8, 10.5, 0.36, 0.35, ends), 8.3 - b.z, 0.1)
    # two sets of lines that spread apart toward the front leave sharp diamonds
    u, s = along(b)
    t = np.clip(31 - u, 0, None)
    bend = 0.06 * t + 0.0118 * t * t
    lines = np.minimum(np.abs(((s + bend) / 1.78) % 1 - 0.5), np.abs(((s - bend) / 1.78) % 1 - 0.5))
    near = np.minimum(-d, -ends - 5.6)
    rough = ramp(0.7, 1.0, near)
    f = f + rough * np.clip(0.75 - 1.7 * lines, 0, 0.75)
    # three long grooves follow the back edge
    for k in (1.3, 2.9, 4.5):
        f = cut(f, np.maximum(np.abs(-ends - k) - 0.45, -f - 0.8) + 9 * (d > -0.3), 0.1)
    hole = np.hypot(b.x - 26.9, b.y + 70.9)
    f = cut(f, np.maximum(hole - 3.7, 10.6 - b.z), 0.15)
    p = skin(b, f, 62000)
    return p if w > 0 else mirror(p, 2)


def grips(m):
    m["grip"].append(panel(1))
    m["grip"].append(panel(-1))
    for w in (1, -1):
        m["screws"].append(star((26.9, -70.9, 12.4), 3.2, 1.6, w, 5000))


# ---- magazine ----
PAD = [(15.4, -115.4), (14.4, -118.4), (13.9, -120.6), (12.7, -125.6), (12.3, -128.6), (12.5, -131), (13.7, -133), (15.6, -133.6), (43, -135.6), (48.4, -135), (51.4, -133), (52.6, -130), (52.9, -115.2), (49.8, -116.3), (42, -117), (30, -116.3)]


def magazine(m):
    b = Block((8, -120, -9), (64, -34, 9), 0.4)
    az = np.abs(b.z)
    mid = 30.6 + 0.278 * (b.y + 116)
    tube = both(both(az - 7.0, np.abs(b.x - mid + 1.2) - 15.6, 4), np.maximum(b.y + 38 - 0.2 * (b.x - 52), -118.6 - b.y), 0.4)
    m["steel"].append(skin(b, tube, 9000))
    b = Block((8, -137, -14.5), (54, -114, 14.5), 0.26)
    az = np.abs(b.z)
    f = both(flat(b, PAD), az - 13, 0.8)
    # round corners seen from below
    for x, way, r in ((52.9, 1, 8), (12.3, -1, 3.5)):
        u = np.clip((b.x - x) * way + r, 0, None)
        v = np.clip(az - 13 + r, 0, None)
        f = both(f, np.where((u > 0) & (v > 0), np.hypot(u, v) - r, -9), 0.1)
    # a long scoop on each side that ends in a point, and ribs around the front
    mid = b.y + 126.2 + 0.045 * (b.x - 12)
    tall = np.maximum(5.6 * np.sqrt(np.clip(1 - np.clip((b.x - 40) / 7, 0, 1) ** 2, 0, 1)), 0.05)
    f = np.maximum(f, (az - 13 + 1.6 * np.clip(1 - (mid / tall) ** 2, 0, 1)) * 0.8)
    turn_ = np.where(b.x < 45, b.x - 45, np.arctan2(b.x - 45, np.maximum(az - 5, 1e-3)) * 8)
    turn_ = np.where((az < 5) & (b.x > 45), 12.6 + 5 - az, turn_)
    ribs = np.abs((turn_ / 1.45) % 1 - 0.5) * 1.45 - 0.24
    f = cut(f, np.maximum(np.maximum(ribs, -f - 0.5), np.maximum(6.4 - turn_, -132.6 - b.y)), 0.1)
    m["magazine"].append(skin(b, f, 24000))


FILES = {"body": [slide, claw, barrel, frame, straps, hammer, safety, leftside, catch, trigger], "grips": [grips], "mag": [magazine], "front": [front], "rear": [rear]}

# drops a piece down so the bore ends up at zero
def drop(piece):
    def lower(m):
        got = Parts()
        piece(got)
        for k, ps in got.items():
            for p in ps:
                m[k].append({**p, "pos": p["pos"] - [0, BORE, 0]})
    lower.__name__ = piece.__name__
    return lower


if __name__ == "__main__":
    build("czshadow2", {k: [drop(p) for p in v] for k, v in FILES.items()}, sys.argv[1], sys.argv[2:])
