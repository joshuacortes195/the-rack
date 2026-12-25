# shapes that every gun with a wooden stock shares
import numpy as np
from scipy.interpolate import PchipInterpolator

from solid import both, rod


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
