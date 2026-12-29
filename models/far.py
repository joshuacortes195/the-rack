# keeps stippled grips from sparkling when you stand back: every spot also remembers the average of what's around it,
# and the page fades to that once the bumps get smaller than the dots on the screen.
# run it last: python far.py folder name name ...
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg

from shade import File

# parts with a texture carved into them
BUMPY = ("grip", "rubber", "pad", "armor", "poly", "hard", "can")
# how wide the average is, in millimetres
WIDE = 1.6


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
        # the average spreads along the surface like heat does, so the inside of a thin skin never cancels out the outside
        spots, same = np.unique(np.round(v, 3), axis=0, return_inverse=True)
        w = same.reshape(-1)[t]
        w, keep = w[(w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 2] != w[:, 0])], len(spots)
        a, b, d = spots[w[:, 0]], spots[w[:, 1]], spots[w[:, 2]]
        face = np.cross(b - a, d - a) / 2
        size = np.linalg.norm(face, axis=1)
        spread = lambda q: sum(np.bincount(w[:, k], q / 3, keep) for k in range(3))
        # how easily each edge passes heat on. slivers get capped so they can't blow up
        pull = sparse.coo_matrix((keep, keep))
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            p, q = spots[w[:, i]] - spots[w[:, k]], spots[w[:, j]] - spots[w[:, k]]
            cot = np.clip((p * q).sum(axis=1) / np.maximum(2 * size, 1e-9), 0, 20) / 2
            pull = pull + sparse.coo_matrix((cot, (w[:, i], w[:, j])), (keep, keep))
        pull = (pull + pull.T).tocsr()
        area = np.maximum(spread(size), 1e-9)
        heat = sparse.diags(area + WIDE ** 2 / 4 * np.asarray(pull.sum(axis=1)).ravel()) - WIDE ** 2 / 4 * pull
        ease = sparse.diags(1 / heat.diagonal())
        def blur(q):
            for _ in range(2):
                q = cg(heat, area * q, x0=q, rtol=1e-4, maxiter=400, M=ease)[0]
            return q
        shine = np.bincount(same.reshape(-1), light, keep) / np.bincount(same.reshape(-1), minlength=keep)
        soft = np.stack([blur(spread(face[:, k]) / area) for k in range(3)], axis=1)[same.reshape(-1)]
        full = np.linalg.norm(soft, axis=1, keepdims=True)
        soft /= np.maximum(full, 1e-9)
        # right on a sharp rim the average can point backwards, so those keep their own direction
        ok = (reach < 3.2) & (full[:, 0] > 0.2) & ((soft * n).sum(axis=1) > 0.05)
        soft = np.where(ok[:, None], soft, n)
        light = np.where(reach < 3.2, blur(shine)[same.reshape(-1)], light)
        # the first channel stays as it was. the page works out which way z points by itself
        c[:, 1] = np.round(np.clip(light, 0, 1) * top)
        c[:, 2:4] = np.round((soft[:, :2] * 0.5 + 0.5) * top)
    with open(path, "wb") as out:
        out.write(f.raw)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        far(f"{sys.argv[1]}/{name}.glb")
        print(name, "ready for far away")
