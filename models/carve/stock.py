# shapes that every gun with a wooden stock shares
import numpy as np
from scipy.interpolate import PchipInterpolator

from plain import skin
from solid import Block, both, cut, rod


# a smooth line through measured spots that never overshoots between them
def smooth(*spots):
    p = np.array(spots, float)
    line = PchipInterpolator(p[:, 0], p[:, 1])
    return lambda x: line(np.clip(x, p[0, 0], p[-1, 0])).astype(np.float32)


# a long body from its top edge, bottom edge and half width along the way.
# share says how far down the widest spot sits, up and down how square it gets above and below that
def loaf(b, top, low, wide, share, up, down):
    hi, lo, w = top(b.x), low(b.x), wide(b.x)
    mid = hi - (hi - lo) * share(b.x)
    above = b.y > mid
    tall = np.where(above, hi - mid, mid - lo)
    n = np.where(above, up(b.x), down(b.x))
    rho = ((np.abs(b.y - mid) / tall) ** n + (np.abs(b.z) / w) ** n) ** (1 / n)
    return (rho - 1) * np.minimum(w, tall) * 0.94


# a bent rod through a few spots
def bent(b, way, r, k=0.0):
    f = None
    for a, c in zip(way[:-1], way[1:]):
        s = rod(b.x, b.y, b.z, a, c, r, flat=False)
        f = s if f is None else np.minimum(f, s)
    return f


# a part cut from flat stock: its outline from the side, and its two sides
def slab(b, sheet, outline, z0, z1, soft):
    x, y = np.broadcast_arrays(b.x[:, :, 0], b.y[:, :, 0])
    return both(sheet.read(outline, x, y)[:, :, None], np.maximum(z0 - b.z, b.z - z1), soft)


# paints over what's there where ink is one
def swap(paint, ink, color, rough):
    ink = np.clip(ink, 0, 1).astype(np.float32)
    paint["color"] += (np.array(color, np.float32) - paint["color"]) * ink[:, None]
    paint["rough"] += (rough - paint["rough"]) * ink
    paint["height"] -= paint["height"] * ink


# diamond checkering inside an outline. d is the distance to its edge, cell how far apart the lines are
def checker(paint, d, x, y, side, cell=1.27, deep=0.36, dark=0.8):
    u, v = (x * 0.5 + y * 0.866) / cell % 1, (x * 0.5 - y * 0.866) / cell % 1
    line = np.minimum(np.abs(u - 0.5), np.abs(v - 0.5)) * 2
    inside = np.clip(-d / 0.25, 0, 1) * side
    paint["height"] += deep * (np.clip(line * 1.6, 0, 1) - 1) * inside
    paint["color"] *= (1 - inside * (dark - (dark + 0.05) * np.clip(line * 1.7, 0, 1)))[:, None]
    paint["rough"] += 0.2 * inside
    edge = np.clip(1 - np.abs(d) / 0.3, 0, 1) * side
    paint["color"] *= (1 - 0.5 * edge)[:, None]
    paint["height"] -= 0.12 * edge


# a slotted screw head lying flat on a side. where is its middle, way which side it faces
def screw(at, r, way, turn=0.6, tall=1.2):
    x0, y0, z0 = at
    b = Block((x0 - r - 1, y0 - r - 1, z0 - 2.4), (x0 + r + 1, y0 + r + 1, z0 + 2.4), 0.25)
    d, h = np.hypot(b.x - x0, b.y - y0), (b.z - z0) * way
    f = both(d - r, np.abs(h) - tall, 0.5)
    slot = np.abs((b.x - x0) * np.sin(turn) - (b.y - y0) * np.cos(turn)) - 0.5
    return skin(b, cut(f, np.maximum(slot, tall - 0.9 - h), 0.15), 1300)
