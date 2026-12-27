# a glock 19 gen6, traced off the maker's own drawing. x runs from the back of the grip to the muzzle, y up with zero at the middle of the barrel, z toward the right hand side. millimetres
import sys

import numpy as np

from bake import bake, save
from plain import glue, skin, tube, write
from solid import Block, Sheet, both, curve, cut, join, ramp, rounded
from stock import slab, smooth, swap
from wood import grain

FLAT = (np.eye(3) * 0.001, np.zeros(3))
s = Sheet((-6, -120), (190, 18), 0.14)
arc = lambda *p, n=40: curve(list(p), n, closed=False)

# the frame from the side, all the way around
FRAME = s.outline(np.vstack([[(182.9, -12.2), (182.4, -18), (181.9, -21), (181, -24), (179.8, -26.2), (178.6, -26.6), (174.3, -26.4), (174.6, -24.4), (169.2, -24.4), (168.7, -26.6), (143, -27)],
                             arc((134, -27.2), (129.6, -28.6), (126.4, -31.8), (124.8, -36), (124.4, -42), (125, -48), (126.4, -54)), [(126.4, -55.3), (124.8, -55.6)],
                             arc((110, -56), (98, -56.4), (91, -56), (85, -53.6), (80, -52.1), (75.6, -52.4), (72.4, -54.4), (70.4, -58), (65.2, -70.4), (60.4, -83), (56.6, -92), (54.4, -97), (53.5, -103)), [(52.7, -105.6), (50.6, -106.3), (9.4, -101.2), (8.2, -99.9), (2.4, -95.6), (1.9, -93.6)],
                             arc((4, -87.6), (5.8, -81), (9.2, -73), (14, -64), (18, -57), (22, -49.6), (24.8, -42.6), (25.9, -36), (24.9, -28.6), (22, -24.4), (17.6, -21.6), (12, -20.1), (5, -19.4)), [(1.4, -18.7), (0.2, -17.2), (1.2, -15.8), (5, -14.6), (10, -13.4), (10.6, -12.2)]]))
WINDOW = s.outline(curve([(120.4, -38), (119.7, -33.6), (117.2, -29.8), (113, -28), (107, -27.9), (95, -29.5), (88, -31), (82, -34), (79.2, -38), (78, -43), (78.4, -46.2), (80.6, -49.6), (85, -52), (91, -52.8), (101, -52.6), (111, -52.2), (115.2, -50.8), (119, -47), (120.4, -43)], 240))
# where the grip is rough, and the patch for a thumb over the trigger guard
ROUGH = s.outline(np.array([(78, -23.6), (34.4, -23.6), (32.6, -27), (34, -34), (32.4, -41), (30.4, -44.2), (20, -40.6), (-6, -86.4), (9.4, -89.4), (9.4, -91.2), (47, -96.2), (62, -98.4), (76, -58), (66.6, -56.6), (68.4, -51.6), (72, -43.6), (73.6, -40), (75.6, -33)]))
THUMB = s.outline(rounded([(143.4, -13.3), (113.4, -13.1), (111.2, -20.8), (125, -20.3), (140, -17.8), (143.2, -16.4)], 0.5))
REST = s.outline(rounded([(115.8, -12.2), (103.6, -12.2), (99.8, -15.6), (97, -24), (98, -26.6), (101.4, -27), (105.4, -24.4), (111, -20.4), (113.2, -13)], [0.3, 1, 3, 2, 1.5, 2, 3, 1, 0.5]))
TILE = s.outline(rounded([(19.2, -77.7), (31.9, -77.7), (31.9, -88.3), (19.2, -88.3)], 2.4))
# the seam of the piece on the back of the grip, and a smooth strip down the front
BACK = smooth((-95, 9.0), (-89.5, 9.4), (-82, 12.7), (-70, 20), (-55, 28.4), (-42, 32.5), (-34, 34), (-27, 32.4), (-23, 30))
STRIP = smooth((-97, 50.2), (-57, 65.6), (-40, 72))
# half width of the grip on the way down, read off the drawing from behind
GRIP = smooth((-112, 16.9), (-104.6, 16.9), (-102, 16.5), (-96, 14.8), (-90, 15.0), (-80, 15.8), (-52, 15.8), (-46, 14.9), (-24, 14.5), (-16, 13.9), (-12, 13.0))


def flat(b, field):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return s.read(field, x, y)[:, :, None]


def frame(b):
    d = flat(b, FRAME)
    # how much of the grip a spot is part of, going from the front end to the hand
    hand = ramp(84, 70, b.x + 0.36 * np.clip(-26 - b.y, 0, None))
    guard = ramp(-26.5, -29.5, b.y) * (1 - hand)
    half = GRIP(b.y) * hand + 12.7 * (1 - hand)
    half = half * (1 - guard) + 5.7 * guard
    # the grip is round front and back, the front end only softens its edges
    deep = 1.6 + 9.4 * hand * ramp(-19, -32, b.y) + 3.2 * (1 - hand) * (1 - guard) * ramp(-17, -24, b.y)
    t = np.clip(-d / deep, 0, 1)
    f = both(d, (np.abs(b.z) - half + (half * 0.42) * (1 - np.sqrt(1 - (1 - t) ** 2))) * 0.8, 1.0)
    f = cut(f, flat(b, WINDOW), 1.4)
    # the tail over the hand rounds off toward its tip
    f = both(f, np.hypot(np.maximum(16 - b.x, 0) * 0.9, b.z) - 14.4, 2)
    # the rail for a light, with one slot across
    rail = np.maximum(141.5 - b.x - 0.5 * np.clip(b.y + 26, 0, 14) * 0.4, b.y + 19.1)
    side = np.abs(b.z) - np.interp(b.y, [-27, -24.6, -24.4, -22.7, -22.5, -21, -20.8, -19.2, -19.0], [8.4, 8.4, 8.6, 10.6, 10.6, 10.6, 8.6, 8.6, 12.6]).astype(np.float32)
    f = cut(f, both(rail, -side, 0.3), 0.4)
    # raised rest for a thumb in front of the trigger, on both sides
    rest = both(flat(b, REST), np.maximum(np.abs(b.z) - 14.3 + 0.10 * np.clip(b.x - 100, 0, None), 10 - np.abs(b.z)), 0.8)
    f = join(f, rest, 0.6)
    f = cut(f, both(both(np.abs(b.x - 104.6 + 0.25 * (b.y + 19.6)) - 1.7, np.abs(b.y + 19.6) - 4.2, 0.6), 12.2 - np.abs(b.z), 0.2), 0.2)
    # the slide runs in a shallow trough, and the magazine goes up the middle
    f = cut(f, both(np.abs(b.z) - 9.8, -14.4 - b.y, 0.5), 0.3)
    well = both(np.abs(b.z) - 11.8, both(np.abs(b.x - 29.5 - 0.36 * (b.y + 104)) - 16, b.y + 90, 0.5), 9)
    f = cut(f, well, 0.8)
    # a little hole through the bottom of the back
    f = cut(f, np.maximum(np.hypot(b.y + 95.8, b.z) - 2.6, b.x - 9), 0.6)
    return f


def glock19(out):
    def look(p, n, side):
        x, y, z = p.T
        count = len(p)
        speck = grain.read(x * 5, y * 5 + z * 5, 0.9)
        paint = {"color": np.full((count, 3), 0.036, np.float32) * (1 + 0.10 * speck)[:, None].astype(np.float32), "metal": np.zeros(count, np.float32), "rough": np.full(count, 0.56, np.float32), "coat": np.zeros(count, np.float32), "height": (0.018 * speck).astype(np.float32)}
        rough = np.minimum(s.read(ROUGH, x, y), s.read(THUMB, x, y))
        catch = np.maximum(np.maximum(x - 71 - 0.28 * (y + 45), 58.6 + 0.2 * (y + 45) - x), np.abs(y + 46.4 - 0.27 * (x - 64)) - 5.2)
        for gap in (s.read(TILE, x, y), np.abs(x - BACK(y)) - 0.5 - 9 * (y > -23), np.where(y < -56, np.abs(x - STRIP(y)) - 1.1, 9), catch):
            rough = np.maximum(rough, -gap)
        # rows of tiny pyramids. they climb toward the front on the sides and run straight across the front and back
        flat_ = np.abs(n[:, 2]) > 0.55
        u = np.where(flat_, x * 0.96 - y * 0.27, z) / 1.62
        v = np.where(flat_, y * 0.96 + x * 0.27, y * 1.06) / 1.62
        row = np.floor(v)
        peak = 1 - np.maximum(np.abs((u + 0.5 * (row % 2)) % 1 - 0.5), np.abs(v % 1 - 0.5)) * 2
        inside = np.clip(-rough / 0.3, 0, 1).astype(np.float32)
        paint["height"] += (0.52 * np.clip(peak * 1.5, 0, 1) - 0.34) * inside
        paint["color"] *= (1 - inside * (0.5 - 0.62 * np.clip(peak * 1.5, 0, 1)))[:, None]
        paint["rough"] += 0.06 * inside
        # the thin lines around the back piece and the plain tile
        for joint in (np.where((y < -23) & (y > -90) & flat_, np.abs(x - BACK(y)), 9), np.where(flat_, np.abs(s.read(TILE, x, y) + 1.1), 9)):
            line = np.clip(1 - joint / 0.28, 0, 1)
            paint["height"] -= 0.12 * line
            paint["color"] *= (1 - 0.35 * line)[:, None]
        # two pins hold it together
        for px, py, r in ((93, -23.1, 1.9), (30, -38, 1.25)):
            far = np.hypot(x - px, y - py)
            swap(paint, np.where(flat_, (r - far) / 0.12, 0), (0.05, 0.05, 0.051), 0.42)
            ring = np.where(flat_, np.clip(1 - np.abs(far - r) / 0.3, 0, 1), 0)
            paint["height"] -= 0.2 * ring
            paint["color"] *= (1 - 0.6 * ring)[:, None]
        return paint
    b = Block((-2, -108, -19), (185, -11, 19), 0.46)
    part = bake(b, frame(b).astype(np.float32), look, 46000, 2048, front=(0.8, 0.9, 1.25))
    part["pictures"]["orm"] = part["pictures"]["orm"][::2, ::2]
    print("frame", save(f"{out}/glock19-frame.glb", {"frame": part}, FLAT) // 1024, "KB")

    m = {}
    # ---- slide ----
    shape = s.outline(np.vstack([[(10.4, -11.9), (10.4, 5.4)], arc((10.7, 7), (11.8, 8.3), (13.6, 8.8), n=10), [(20, 8.9), (113, 9.0), (114, 9.3), (176, 9.4)], arc((178.4, 8.9), (180.6, 7.9), (182, 6.3), (182.9, 3.6), n=14), [(183.1, -11.9)]]))
    b = Block((8, -14, -15), (185, 11, 15), 0.42)
    # flat sides, rounded shoulders, and a nose that narrows
    over = np.clip(b.y - 4.6, 0, 4.5)
    half = 12.75 - 3.1 * (over / 4.4) ** 2.2 - 3.0 * np.clip((b.x - 178) / 5, 0, 1) ** 1.3
    f = both(flat(b, shape), (np.abs(b.z) - half) * 0.85, 0.6)
    # wide straight cuts for grip, seven in front and six behind
    for starts, high in (([137 + 5.62 * i for i in range(7)], 8.4), ([24.2 + 5.03 * i for i in range(6)], 7.0)):
        for a in starts:
            f = cut(f, both(both(np.abs(b.x - a - 1.45) - 1.45, half - 0.75 - np.abs(b.z), 0.15), b.y - high, 0.3), 0.15)
    # the opening on the right side and over the top
    port = both(both(np.abs(b.x - 89.5) - 17.5, -1.4 - b.y, 0.8), np.maximum(-6.6 - b.z, np.where(b.y > 6, -9, 4 - b.z)), 0.6)
    f = cut(f, port, 0.4)
    # the seam of the cover plate where a red dot would go
    plate = both(np.abs(b.x - 42.4) - 19, np.abs(b.z) - 8.6, 1)
    f = cut(f, np.maximum(np.abs(plate) - 0.16, 8.2 - b.y), 0.1)
    # holes in the nose for the barrel and the spring rod
    f = cut(f, np.maximum(np.hypot(b.y, b.z) - 7.3, 150 - b.x), 0.4)
    f = cut(f, np.maximum(np.hypot(b.y + 10.6, b.z) - 3.5, 176 - b.x), 0.3)
    # a line around the plate that closes the back
    back = both(np.abs(b.z) - 8.5, np.maximum(b.y - 3.6, -9.8 - b.y), 5)
    f = cut(f, np.maximum(np.abs(back) - 0.18, b.x - 10.8), 0.1)
    m["receiver"] = [skin(b, f, 60000)]
    # the claw behind the opening
    b = Block((52, 0, 8), (75, 7, 15), 0.25)
    f = both(both(np.abs(b.x - 63) - 9.4, np.abs(b.y - 3) - 1.9, 0.5), np.maximum(b.z - 13.1, 10 - b.z), 0.4)
    m["shroud"] = [skin(b, f, 1800)]
    # the barrel: a block that fills the opening, and a round end
    b = Block((68, -8, -10), (110, 10, 12), 0.35)
    f = both(both(np.abs(b.x - 88.4) - 16.2, np.maximum(b.y - 8.4, -7 - b.y), 0.8), np.abs(b.z) - 9.2 + 1.6 * ramp(5, 9, b.y), 1.0)
    m["steel"] = [skin(b, f, 6000)]
    b = Block((150, -8, -8), (186, 8, 8), 0.3)
    r = np.hypot(b.y, b.z)
    f = cut(both(r - 6.7, np.maximum(b.x - 184.6, 152 - b.x), 0.9), r - np.interp(b.x, [150, 183.4, 184.6], [4.55, 4.55, 5.3]), 0.3)
    m["shroud"].append(skin(b, f, 9000))
    m["bore"] = tube(np.array([(168, 0, 0), (172, 0, 0)]), 4.6, 32)
    b = Block((172, -15, -5), (184, -6, 5), 0.25)
    r = np.hypot(b.y + 10.6, b.z)
    m["shroud"].append(skin(b, cut(both(r - 3.1, np.abs(b.x - 178) - 4.6, 0.4), np.maximum(r - 1.6, 181.6 - b.x), 0.2), 1800))
    # the part of the slide that rides inside the frame
    b = Block((9, -16, -11), (182, -10, 11), 0.5)
    m["shroud"].append(skin(b, both(both(np.abs(b.x - 93.6) - 82, np.abs(b.y + 13) - 1.9, 0.4), np.maximum(np.abs(b.z) - 9.5, np.where(b.x > 150, 3.6 - np.hypot(b.y + 10.6, b.z), -9)), 0.4), 2500))
    # sights: plain black, a white dot in front and a white u behind
    front = s.outline(rounded([(178.2, 8.6), (175, 13.1), (172, 13.1), (171, 8.6)], [0.2, 0.6, 0.4, 0.2]))
    rear = s.outline(rounded([(20.6, 8), (19.8, 12.8), (16.6, 12.8), (15, 8)], [0.2, 0.5, 0.5, 0.2]))
    b = Block((169, 7, -4), (180, 15, 4), 0.22)
    sights = [skin(b, both(flat(b, front), np.abs(b.z) - 2, 0.4), 2500)]
    b = Block((13, 7, -11), (22, 15, 11), 0.25)
    f = both(flat(b, rear), np.abs(b.z) - 9.0 + 0.36 * np.clip(b.y - 8.4, 0, None), 0.5)
    sights.append(skin(b, cut(f, np.maximum(np.abs(b.z) - 1.9, 10.0 - b.y), 0.15), 5000))
    m["sights"] = glue(*sights)
    b = Block((170.4, 9, -2), (172.8, 13, 2), 0.14)
    dot = [skin(b, both(np.hypot(b.y - 11.3, b.z) - 0.95, np.abs(b.x - 171.62 - 0.22 * (b.y - 11.3)) - 0.2, 0.05), 700)]
    b = Block((14.6, 8, -4.4), (17.2, 13.4, 4.4), 0.14)
    face = 15 + (b.y - 8) * 0.333
    u = both(np.maximum(np.maximum(np.abs(b.z) - 3.4, 8.7 - b.y), -np.maximum(np.abs(b.z) - 2.3, 9.7 - b.y)), b.y - 12.3, 0.05)
    dot.append(skin(b, both(u, np.abs(b.x - face) - 0.16, 0.05), 1500))
    m["bead"] = glue(*dot)

    # ---- small parts on the frame ----
    catch = s.outline(rounded([(69.2, -43.4), (60.6, -40.9), (58.9, -48.2), (66.4, -51.2)], 0.8))
    b = Block((57, -53, -18), (71, -39, 18), 0.3)
    along = (b.x - 64) * 0.97 - (b.y + 46) * 0.25
    ribs = 0.4 * (np.abs((along / 1.05) % 1 - 0.5) < 0.24) * (along < 2.4)
    m["magazine"] = [skin(b, both(flat(b, catch), np.abs(b.z) - 17.0 + np.where(b.z > 0, 1.4, 0) + ribs, 0.5), 7000)]
    stop, shelf = s.outline(rounded([(59.6, -13.0), (69.4, -13.0), (69.8, -20), (60, -20)], 1.2)), s.outline(np.vstack([arc((72, -21.6), (68, -22.6), (62, -22.6), (56.4, -20.4), n=20), arc((56.4, -18.8), (61, -20.6), (67, -20.8), (72, -20.4), n=20)]))
    b = Block((54, -24, -18), (74, -11, 18), 0.28)
    lines = np.where(np.abs(b.x - 64.5) < 3.9, 0.5 * (np.abs(((b.y + 16.2) / 1.65) % 1 - 0.5) < 0.24), 0)
    f = both(flat(b, stop), np.maximum(np.abs(b.z) - 15.6 + lines, 12.5 - np.abs(b.z)), 0.4)
    m["shroud"].append(skin(b, f, 5000))
    m["magazine"].append(skin(b, both(flat(b, shelf), np.maximum(np.abs(b.z) - 15.9, 12.5 - np.abs(b.z)), 0.5), 3500))
    # the takedown lever sitting in its slot
    b = Block((101, -25, -15), (109, -14, 15), 0.3)
    mid = b.x - 104.6 + 0.25 * (b.y + 19.6)
    f = both(both(np.abs(mid) - 1.35, np.abs(b.y + 19.6) - 3.8, 0.4), np.abs(np.abs(b.z) - 12.4) - 1.2 + 0.3 * (np.abs((b.y / 1.3) % 1 - 0.5) < 0.22), 0.3)
    m["shroud"].append(skin(b, f, 2500))
    # flat faced trigger with its small blade in the middle
    trig = s.outline(np.vstack([[(94.4, -28.6), (94, -31), (92.8, -37.8)], arc((94, -40.2), (97, -44), (99.8, -47.6), n=12), [(99.6, -48.8), (96.6, -48.9)], arc((93.4, -48.8), (91, -46.4), (88.6, -42), (85.6, -36), (83.6, -32), n=16), [(84, -28.6)]]))
    blade = s.outline(np.vstack([[(94.2, -32), (93.6, -37.8)], arc((95, -40.4), (97.6, -44), (99, -46.6), (97.6, -50.6), n=14), [(96.6, -51)], arc((92.6, -50), (90.4, -47), (88, -42), n=12), [(88, -32)]]))
    b = Block((81, -53, -6), (102, -27, 6), 0.28)
    f = cut(both(flat(b, trig), np.abs(b.z) - 4.6, 1.0), np.maximum(np.abs(b.z) - 1.75, 90 - b.x), 0.2)
    m["magazine"].append(skin(b, np.minimum(f, both(flat(b, blade), np.abs(b.z) - 1.45, 0.5)), 12000))
    bar = s.outline(rounded([(86, -32), (80, -35.6), (80.6, -39.4), (87.6, -40.6), (90, -36)], 0.6))
    m["shroud"].append(skin(b, both(flat(b, bar), np.abs(b.z) - 1.6, 0.3), 1500))
    # the magazine: a neck and the thin wedge under the grip
    base = s.outline(np.vstack([[(52.9, -108.1), (47, -107.9), (14.4, -103.6)], arc((12.4, -105.4), (10.6, -107.4), (10.1, -109), n=8), [(11, -109.7), (47.6, -114), (50, -112.9), (52.2, -110.6)]]))
    neck = s.outline(rounded([(46, -96), (46, -108.4), (14, -104.2), (14, -96)], 0.6))
    b = Block((8, -116, -16), (55, -90, 16), 0.4)
    f = both(flat(b, base), np.abs(b.z) - 14.1, 1.6)
    f = np.minimum(f, both(flat(b, neck), np.abs(b.z) - 11.2, 9))
    m["magazine"].append(skin(b, f, 9000))
    write(f"{out}/glock19-metal.glb", {k: glue(*v) if isinstance(v, list) else v for k, v in m.items()})


if __name__ == "__main__":
    glock19(sys.argv[1])
