# a glock 17 gen6. the frame is the glock 19 one with a longer grip, the slide is drawn from the maker's own side view and numbers. same directions as the 19. millimetres
import sys

import numpy as np

import glock19 as small
from caniksfx import Shape, lathe, run
from plain import glue, skin
from solid import Block, both, curve, cut, join, ramp, rounded

# the slide is 186 long and starts in the same spot as on the 19
FRONT = 196.4
arc = lambda *p, n=14: curve(list(p), n, closed=False)
SLIDE = Shape(np.vstack([
    [(10.4, -11.9), (10.4, 5.4)], arc((10.7, 7), (11.8, 8.3), (13.6, 8.8)), [(20, 8.9), (126, 9.0), (127, 9.3), (189, 9.4)],
    arc((191.6, 8.9), (193.8, 7.9), (195.3, 6.3), (196.2, 3.6)), [(FRONT, -12)], arc((FRONT, -21), (195.9, -22.6), (194.4, -23.3)), [(189, -23.4), (187, -22.9), (181, -22.9), (181, -11.9)]]))
BASE = Shape(np.vstack([[(48.8, -118.8), (9.8, -118.6)], arc((7.8, -120.4), (6.2, -122.4), (5.8, -124), n=8), [(6.4, -125.1), (43.6, -125.2), (45.6, -124.2), (48.4, -120.6)]]))
TILE = Shape(rounded([(16.9, -85.3), (30.2, -85.3), (30.2, -96.5), (16.9, -96.5)], 2.4))
TRIGGER = Shape(np.vstack([[(94.4, -28.6), (94, -31), (92.8, -37.8)], arc((94, -40.2), (97, -44), (99.8, -47.6)), [(99.6, -48.8), (96.6, -48.9)], arc((93.4, -48.8), (91, -46.4), (88.6, -42), (85.6, -36), (83.6, -32)), [(84, -28.6)]]))
BLADE = Shape(np.vstack([[(94.2, -32), (93.6, -37.8)], arc((95, -40.4), (97.6, -44), (99, -46.6), (97.6, -50.6)), [(96.6, -51)], arc((92.6, -50), (90.4, -47), (88, -42)), [(88, -32)]]))


# the same block seen by the 19: the grip gets 11 longer, 5 more at the heel, and leans 4.6 further back
class Longer:
    def __init__(self, b):
        t = np.clip((-58 - b.y) / 30.7, 0, 1)
        self.x = b.x + 4.6 * t
        self.y = (b.y + t * (11 + 5.2 * np.clip((47 - b.x) / 43, 0, 1.1))).astype(np.float32)
        self.z = b.z


# how far a spot is from the middle of the magazine, going forward
def lean(b):
    return b.x - 24.9 - 0.4 * (b.y + 115)


# ---- the frame ----
def frame(b):
    w = Longer(b)
    # the little hole in the heel sits higher on the 17, so the old one gets skipped
    w.z = np.where((b.x < 8) & (b.y < -101), np.sign(b.z + 1e-6) * np.maximum(np.abs(b.z), 3.7), b.z)
    f = cut(small.frame(w), both(np.hypot(b.y + 107.6, b.z) - 2.4, b.x - 3), 0.3)
    # the magazine well goes on up from the opening at the bottom
    side = np.abs(b.z)
    return cut(f, both(both(side - 11.4, np.abs(lean(b)) - 15.2, 4), np.maximum(b.y + 58, -118 - b.y), 0.5), 0.3)


# where the frame is rough, as a drawing from the side, minus the plain lines and the tile
def rough(b):
    w = Longer(b)
    x, y = w.x[:, :, 0], np.broadcast_to(w.y[:, :, 0], w.x[:, :, 0].shape)
    d = np.minimum(small.s.read(small.ROUGH, x, y), small.s.read(small.THUMB, x, y))
    catch = np.maximum(np.maximum(x - 70 - 0.28 * (y + 45), 60 + 0.2 * (y + 45) - x), np.abs(y + 46.2 - 0.27 * (x - 64)) - 4.7)
    for gap in (TILE(b)[:, :, 0], np.abs(x - small.BACK(y)) - 0.5 - 9 * (y > -23), np.where(y < -56, np.abs(x - small.STRIP(y)) - 1.1, 9), catch):
        d = np.maximum(d, -gap)
    return d[:, :, None].astype(np.float32)


def frame_part():
    b = Block((-6, -119, -18), (185, -11, 18), 0.46)
    f = frame(b)
    f = cut(f, both(rough(b), -f - 0.4), 0.05)
    # thin line around the piece on the back of the grip, and one inside the tile's edge
    w = Longer(b)
    x, y = w.x[:, :, 0], np.broadcast_to(w.y[:, :, 0], w.x[:, :, 0].shape)
    seam = np.where((y < -23) & (y > -90), np.abs(x - small.BACK(y)) - 0.16, 9)
    seam = np.minimum(seam[:, :, None], np.abs(TILE(b) + 1.1) - 0.14)
    f = cut(f, both(both(seam, 9 - np.abs(b.z)), -f - 0.4), 0.05)
    for px, py, r in ((93, -23.1, 1.9), (30, -38, 1.25)):
        f = cut(f, both(np.hypot(b.x - px, b.y - py) - r - 0.25, 11 - np.abs(b.z)), 0.1)
    return {"coated": skin(b, f, 100000)}


# rows of tiny pyramids. they climb toward the front on the sides and run straight across the front and back
def panels():
    out = []
    for low, high, count in (((-6, -112, 0), (80, -21, 18), 88000), ((-6, -112, -18), (80, -21, 0), 88000), ((110, -22.5, 9), (145, -11.5, 15), 12000), ((110, -22.5, -15), (145, -11.5, -9), 12000)):
        b = Block(low, high, 0.3)
        f = frame(b)
        d = rough(b)
        gx, gy, gz = np.gradient(f, b.step)
        flat = np.abs(gz) > 0.55 * np.sqrt(gx ** 2 + gy ** 2 + gz ** 2)
        u = np.where(flat, b.x * 0.96 - b.y * 0.27, b.z) / 1.62
        v = np.where(flat, b.y * 0.96 + b.x * 0.27, b.y * 1.06) / 1.62
        peak = 1 - np.maximum(np.abs((u + 0.5 * (np.floor(v) % 2)) % 1 - 0.5), np.abs(v % 1 - 0.5)) * 2
        # only on the outside, not on the walls of the magazine well
        inside = np.maximum(np.maximum(np.abs(b.z) - 12.0, np.abs(lean(b)) - 15.8), b.y + 57)
        out.append(skin(b, np.maximum(both(both(f + 0.34 - 0.6 * np.clip(peak * 1.35, 0, 1), -f - 1.2), d + 0.05, 0.1), -inside), count, 0.2))
    return {"grip": glue(*out)}


# ---- the slide ----
def flank(b):
    over = np.clip(b.y - 4.6, 0, 4.5)
    half = 12.75 - 3.1 * (over / 4.4) ** 2.2 - 3.0 * np.clip((b.x - 191.2) / 5.2, 0, 1) ** 1.3
    # the round belly around the spring, out past the end of the frame
    belly = 10.4 * np.sqrt(np.clip(1 - np.clip((-14.2 - b.y) / 9.4, 0, 1) ** 2.4, 0, 1)) - 1.2 * np.clip((b.x - 194) / 2.4, 0, 1) ** 1.5
    return np.where(b.y < -12.1, np.minimum(belly, half), half)


def slide_part():
    b = Block((8, -25, -14), (198, 11, 14), 0.42)
    half, side = flank(b), np.abs(b.z)
    f = both(SLIDE(b), (side - half) * 0.85, 0.5)
    # wide straight cuts for grip, seven in front and six behind
    for first, count, pitch, wide, high in ((150.8, 7, 5.15, 2.65, 8.4), (24.2, 6, 5.03, 2.9, 7.0)):
        for i in range(count):
            f = cut(f, both(both(np.abs(b.x - first - pitch * i - wide / 2) - wide / 2, half - 0.75 - side, 0.15), b.y - high, 0.3), 0.12)
    # the opening on the right side and over the top
    port = both(both(np.abs(b.x - 89.5) - 17.5, -1.4 - b.y, 0.8), np.maximum(-6.6 - b.z, np.where(b.y > 6, -9, 4 - b.z)), 0.6)
    f = cut(f, port, 0.3)
    # the flat for a red dot under its cover plate
    f = cut(f, both(both(np.abs(b.x - 42.4) - 19, side - 8.6, 1), 6.5 - b.y), 0.1)
    # slots that hold the sights
    f = cut(f, both(both(np.abs(b.x - 17.8) - 2.9, side - 8.4, 0.3), 8.2 - b.y), 0.05)
    # holes in the nose for the barrel and the spring rod
    f = cut(f, both(np.hypot(b.y, b.z) - 7.2, 160 - b.x), 0.3)
    f = cut(f, both(np.hypot(b.y + 14.2, b.z) - 5.2, 188 - b.x), 0.3)
    # a line around the plate that closes the back
    back = both(side - 8.5, np.maximum(b.y - 3.6, -9.8 - b.y), 5)
    f = cut(f, both(np.abs(back) - 0.18, b.x - 11.1), 0.05)
    out = {"receiver": [skin(b, f, 100000)]}
    # the claw behind the opening
    b = Block((52, 0, 8), (75, 7, 15), 0.25)
    out["action"] = [skin(b, both(both(np.abs(b.x - 63) - 9.4, np.abs(b.y - 3) - 1.9, 0.5), np.maximum(b.z - 13.1, 10 - b.z), 0.3), 2500)]
    # the barrel: a block that fills the opening, and a round end that sticks out a little
    b = Block((68, -8, -10), (110, 10, 12), 0.32)
    f = both(both(np.abs(b.x - 88.4) - 16.2, np.maximum(b.y - 8.4, -7 - b.y), 0.6), np.abs(b.z) - 9.2 + 1.6 * ramp(5, 9, b.y), 0.8)
    out["steel"] = [skin(b, f, 8000), lathe([(196.8, 4.6), (197.6, 5.3), (198.0, 5.7), (198.3, 6.0), (198.1, 6.5), (197.5, 6.75), (160, 6.75)], sides=80)]
    out["bore"] = lathe([(165, 0), (165, 4.6), (196.8, 4.6)])
    # the end of the spring rod
    out["action"].append(lathe([(194.6, 0), (194.6, 1.5), (195.4, 1.9), (195.4, 4.4), (195, 4.85), (187, 4.85)], -14.2))
    # the part of the slide that rides inside the frame
    b = Block((9, -16, -11), (184, -10, 11), 0.5)
    out["action"].append(skin(b, both(both(np.abs(b.x - 96.6) - 85, np.abs(b.y + 13) - 1.9, 0.4), np.abs(b.z) - 9.5, 0.4), 2500))
    return out


# ---- the small parts on the frame ----
def controls():
    out = {"action": [], "studs": [], "trigger": []}
    # magazine catch with fine ribs
    outline = Shape(rounded([(69.2, -43.4), (60.6, -40.9), (58.9, -48.2), (66.4, -51.2)], 0.8))
    b = Block((57, -53, -18), (71, -39, 18), 0.26)
    along = (b.x - 64) * 0.97 - (b.y + 46) * 0.25
    ribs = 0.4 * (np.abs((along / 1.05) % 1 - 0.5) < 0.24) * (along < 2.4)
    out["action"].append(skin(b, both(outline(b), np.abs(b.z) - 17.0 + np.where(b.z > 0, 1.4, 0) + ribs, 0.4), 9000))
    # slide stop, both sides, with the fence under it
    stop = Shape(rounded([(59.6, -13.0), (69.4, -13.0), (69.8, -20), (60, -20)], 1.2))
    shelf = Shape(np.vstack([arc((72, -21.6), (68, -22.6), (62, -22.6), (56.4, -20.4), n=20), arc((56.4, -18.8), (61, -20.6), (67, -20.8), (72, -20.4), n=20)]))
    b = Block((54, -24, -18), (74, -11, 18), 0.25)
    lines = np.where(np.abs(b.x - 64.5) < 3.9, 0.5 * (np.abs(((b.y + 16.2) / 1.65) % 1 - 0.5) < 0.24), 0)
    out["action"].append(skin(b, both(stop(b), np.maximum(np.abs(b.z) - 15.6 + lines, 12.5 - np.abs(b.z)), 0.4), 8000))
    f = both(shelf(b), np.maximum(np.abs(b.z) - 15.9, 12.5 - np.abs(b.z)), 0.5)
    fence = skin(b, f, 4500)
    # the takedown lever sitting in its slot
    b = Block((101, -25, -15), (109, -14, 15), 0.26)
    mid = b.x - 104.6 + 0.25 * (b.y + 19.6)
    f = both(both(np.abs(mid) - 1.35, np.abs(b.y + 19.6) - 3.8, 0.4), np.abs(np.abs(b.z) - 12.4) - 1.2 + 0.3 * (np.abs((b.y / 1.3) % 1 - 0.5) < 0.22), 0.3)
    out["action"].append(skin(b, f, 4000))
    # two pins hold it together
    for x, y, r, wide in ((93, -23.1, 1.9, 12.5), (30, -38, 1.25, 13.3)):
        for z in (-wide, wide):
            b = Block((x - 3, y - 3, min(z, z * 0.8) - 0.5), (x + 3, y + 3, max(z, z * 0.8) + 0.5), 0.16)
            out["studs"].append(skin(b, both(np.hypot(b.x - x, b.y - y) - r, np.maximum(np.abs(b.z) - wide, wide * 0.8 - np.abs(b.z)), 0.3), 2200))
    # flat faced trigger with its small blade in the middle
    b = Block((81, -53, -6), (102, -27, 6), 0.24)
    f = cut(both(TRIGGER(b), np.abs(b.z) - 4.6, 0.8), np.maximum(np.abs(b.z) - 1.75, 90 - b.x), 0.15)
    out["trigger"].append(skin(b, join(f, both(BLADE(b), np.abs(b.z) - 1.45, 0.4)), 14000))
    bar = Shape(rounded([(86, -32), (80, -35.6), (80.6, -39.4), (87.6, -40.6), (90, -36)], 0.6))
    out["action"].append(skin(b, both(bar(b), np.abs(b.z) - 1.6, 0.3), 1800))
    return out, fence


def body():
    out = {}
    small_parts, fence = controls()
    for part in (slide_part(), frame_part(), panels(), small_parts, {"coated": fence}):
        for name, p in part.items():
            out.setdefault(name, []).extend(p if isinstance(p, list) else [p])
    return out


# ---- things that come off ----
def mag():
    # the plastic coated tube, and the thin wedge under the grip
    b = Block((0, -118, -12), (66, -52, 12), 0.34)
    f = both(both(np.abs(lean(b)) - 14.6, np.abs(b.z) - 10.8, 4), np.maximum(-117 - b.y, b.y + 54 - 0.2 * lean(b)), 0.6)
    b2 = Block((3.5, -127, -16), (51, -113, 16), 0.28)
    g = both(BASE(b2), np.abs(b2.z) - 14.1, 1.4)
    neck = Shape(rounded([(44.6, -110), (44.6, -120), (10.6, -120), (10.6, -110)], 0.6))
    g = np.minimum(g, both(neck(b2), np.abs(b2.z) - 11.2, 5))
    return {"magazine": [skin(b, f, 13000), skin(b2, g, 18000)]}


def plate():
    b = Block((22, 5.5, -10), (63, 11, 10), 0.22)
    f = both(both(both(np.abs(b.x - 42.4) - 18.88, np.abs(b.z) - 8.48, 1), 6.52 - b.y, 0.15), both(SLIDE(b), (np.abs(b.z) - flank(b)) * 0.85, 0.5), 0.12)
    # two screws in line down the middle
    r = np.min([np.hypot(b.x - x, b.z) for x in (28.4, 56.4)], axis=0)
    f = cut(f, np.maximum(r - 2.5, 7.4 - b.y), 0.1)
    a = np.minimum(np.where(b.x < 42, np.arctan2(b.z, b.x - 28.4), np.arctan2(b.z, b.x - 56.4)), 9)
    head = cut(both(r - 2.3, np.maximum(b.y - 8.7, 7.0 - b.y), 0.3), np.maximum(r - 1.05 - 0.2 * np.cos(6 * a), 7.8 - b.y), 0.05)
    return {"receiver": [skin(b, f, 14000)], "screws": [skin(b, head, 7000)]}


def front_sight():
    outline = Shape(rounded([(191.2, 9.2), (188, 13.1), (185, 13.1), (184, 9.2)], [0.2, 0.6, 0.4, 0.2]), 0.05, 3)
    b = Block((182, 8, -4), (193, 15, 4), 0.16)
    c = Block((183, 9, -2), (186.4, 13.4, 2), 0.1)
    dot = both(np.hypot(c.y - 11.3, c.z) - 0.95, np.abs(c.x - 184.5 - 0.256 * (c.y - 11.3)) - 0.16, 0.05)
    return {"sights": [skin(b, both(outline(b), np.abs(b.z) - 2, 0.35), 5000)], "bead": [skin(c, dot, 900)]}


def rear_sight():
    outline = Shape(rounded([(20.6, 8.25), (19.8, 12.8), (16.6, 12.8), (15, 8.25)], [0.2, 0.5, 0.5, 0.2]), 0.05, 3)
    b = Block((13, 7, -11), (22, 15, 11), 0.2)
    f = both(outline(b), np.abs(b.z) - 9.0 + 0.36 * np.clip(b.y - 8.4, 0, None), 0.4)
    f = cut(f, both(np.abs(b.z) - 1.9, 10.0 - b.y), 0.1)
    # the white u around the notch
    c = Block((14.4, 8, -4.4), (17.4, 13.4, 4.4), 0.12)
    face = 15 + (c.y - 8.25) * 0.352
    u = both(np.maximum(np.maximum(np.abs(c.z) - 3.4, 8.7 - c.y), -np.maximum(np.abs(c.z) - 2.3, 9.7 - c.y)), c.y - 12.2, 0.05)
    return {"sights": [skin(b, f, 9000)], "bead": [skin(c, both(u, np.abs(c.x - face) - 0.14, 0.05), 2500)]}


PARTS = {"body": body, "mag": mag, "plate": plate, "front": front_sight, "rear": rear_sight}
BITS = {"slide": slide_part, "frame": frame_part, "panels": panels, "controls": lambda: {**controls()[0], "coated": controls()[1]}}

if __name__ == "__main__":
    run("glock17", sys.argv[1], sys.argv[2:], PARTS, BITS)
