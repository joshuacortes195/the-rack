# keeps machined edges crisp. a carved block only knows its shape on a grid, so every edge comes out chewed and soft.
# this finds the flat and round faces again, pulls the edges between them straight, and lets each side of an edge face its own way
import numpy as np
from scipy import sparse


def facing(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    l = np.linalg.norm(n, axis=1)
    return n / np.maximum(l, 1e-12)[:, None], l / 2


# which triangles share an edge, as pairs
def beside(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1).astype(np.int64)
    key, who = e[:, 0] * (f.max() + 1) + e[:, 1], np.tile(np.arange(len(f)), 3)
    o = np.argsort(key, kind="stable")
    same = np.flatnonzero(key[o][1:] == key[o][:-1])
    a, b = who[o][same], who[o][same + 1]
    return np.concatenate([a, b]), np.concatenate([b, a])


# straightens a fresh mesh. step is how big the cubes were, reach how far a corner may move, in cubes
def straighten(v, f, step, rounds=14, reach=0.75, close=0.36):
    v = v.astype(np.float64)
    a, b = beside(f)
    n, area = facing(v, f)
    first = n.copy()
    for _ in range(rounds):
        # neighbors that face about the same way pull a triangle along, ones around a corner don't
        w = area[b] * np.exp(-((n[a] - n[b]) ** 2).sum(axis=1) / (2 * close ** 2))
        s = n * area[:, None] + np.stack([np.bincount(a, w * n[b, k], len(f)) for k in range(3)], axis=1)
        n = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12)
    # never let one turn all the way around
    n = np.where((n * first).sum(axis=1, keepdims=True) > 0.2, n, first)
    start, who, corner = v.copy(), np.repeat(np.arange(len(f)), 3), f.ravel()
    many = np.maximum(np.bincount(corner, minlength=len(v)), 1)[:, None]
    for _ in range(12):
        # each corner slides until it lies on all the faces around it
        mid = v[f].mean(axis=1)
        off = ((mid[who] - v[corner]) * n[who]).sum(axis=1)[:, None] * n[who]
        v = v + np.stack([np.bincount(corner, off[:, k], len(v)) for k in range(3)], axis=1) / many
        d = v - start
        l = np.linalg.norm(d, axis=1, keepdims=True)
        v = start + d * np.minimum(1, reach * step / np.maximum(l, 1e-12))
    return v.astype(np.float32)


# splits corners along every real edge. smooth_ is which way each spot faces when nothing sharp is near it
def split(v, f, smooth_, angle=32):
    n, area = facing(v, f)
    corner, who = f.ravel(), np.repeat(np.arange(len(f)), 3)
    spots = sparse.csr_matrix((np.ones(len(corner)), (np.arange(len(corner)), corner)), shape=(len(corner), len(v)))
    # how far the triangles around a spot lean away from its own direction
    lean = (n[who] * smooth_[corner]).sum(axis=1)
    worst = np.ones(len(v))
    big = area[who] > 1e-5
    np.minimum.at(worst, corner[big], lean[big])
    edge = worst < np.cos(np.radians(angle * 0.62))
    mine = np.flatnonzero(edge[corner])
    out = smooth_[corner].copy()
    if len(mine):
        # every corner on an edge takes the average of the triangles on its own side
        near = (spots[mine] @ spots[mine].T).tocoo()
        i, j = mine[near.row], mine[near.col]
        ok = (n[who[i]] * n[who[j]]).sum(axis=1) > np.cos(np.radians(angle))
        i, j = i[ok], j[ok]
        s = np.stack([np.bincount(i, area[who[j]] * n[who[j], k], len(corner)) for k in range(3)], axis=1)
        l = np.linalg.norm(s, axis=1, keepdims=True)
        out[mine] = np.where(l[mine] > 1e-9, s[mine] / np.maximum(l[mine], 1e-12), n[who[mine]])
    # corners that ended up the same become one again
    key = np.column_stack([corner, np.round(out * 60).astype(np.int64)])
    _, keep, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return v[corner[keep]], out[keep], back.reshape(-1, 3)
