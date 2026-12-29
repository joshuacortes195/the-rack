# keeps stippled grips from sparkling when you stand back: every spot also remembers the average of what's around it,
# and the page fades to that once the bumps get smaller than the dots on the screen.
# run it last: python far.py folder name name ...
import sys

import numpy as np
from scipy import ndimage

from shade import File

# parts with a texture carved into them
BUMPY = ("grip", "rubber", "pad", "armor", "poly", "hard", "can")
# how wide the average is, and how fine the grid it's worked out on, in millimetres
WIDE, STEP = 1.6, 0.8


def far(path):
    f = File(path)
    for name, v, n, t, color in f.parts():
        if color is None or name not in BUMPY:
            continue
        c = f.view(color)
        top = 255 if c.dtype == np.uint8 else 65535
        light = c[:, 0] / top
        # only where the triangles are tiny. a big flat side has no bumps, and its corners sit on edges that lean
        a, b, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        long = np.max([np.linalg.norm(a - b, axis=1), np.linalg.norm(b - d, axis=1), np.linalg.norm(d - a, axis=1)], axis=0)
        reach = np.zeros(len(v))
        for k in range(3):
            np.maximum.at(reach, t[:, k], long)
        # every triangle counts by its size. drops each one into its cube, blurs the cubes, and reads them back
        face = np.cross(b - a, d - a) / 2
        size = np.linalg.norm(face, axis=1)
        mid = (a + b + d) / 3
        low = v.min(axis=0) - 4 * WIDE
        at = ((v - low) / STEP).T
        shape = tuple(int(k) + 1 for k in np.ceil(at.max(axis=1) + 4 * WIDE / STEP))
        spot = np.ravel_multi_index(np.round((mid - low) / STEP).astype(int).T, shape)
        read = lambda q: ndimage.map_coordinates(ndimage.gaussian_filter(np.bincount(spot, q, np.prod(shape)).reshape(shape).astype(np.float32), WIDE / STEP), at, order=1)
        many = np.maximum(read(size), 1e-9)
        soft = np.stack([read(face[:, k]) for k in range(3)], axis=1) / many[:, None]
        full = np.linalg.norm(soft, axis=1, keepdims=True)
        soft /= np.maximum(full, 1e-9)
        # on a thin wall both sides cancel out, so those keep their own direction
        ok = (reach < 3.2) & (full[:, 0] > 0.4) & ((soft * n).sum(axis=1) > 0.05)
        soft = np.where(ok[:, None], soft, n)
        light = np.where(ok, read(size * light[t].mean(axis=1)) / many, light)
        # the first channel stays as it was. the page works out which way z points by itself
        c[:, 1] = np.round(np.clip(light, 0, 1) * top)
        c[:, 2:4] = np.round((soft[:, :2] * 0.5 + 0.5) * top)
    with open(path, "wb") as out:
        out.write(f.raw)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        far(f"{sys.argv[1]}/{name}.glb")
        print(name, "ready for far away")
