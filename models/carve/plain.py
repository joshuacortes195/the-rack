# parts that get their color on the page: the mesh, how it's lit from around, and nothing baked
import json
import struct

import numpy as np
from scipy import ndimage

from bake import Slopes, shade, surface
from sharp import split


# the skin of a carved block. every corner keeps which way it faces and how much light reaches it
def skin(block, field, count, blur=0.45):
    field = ndimage.gaussian_filter(field.astype(np.float32), min(blur, 0.3))
    v, f = surface(block, field, count, crisp=True)
    n, l = Slopes(block, field)(v)
    v, n, f = split(v, f, n / np.maximum(l, 1e-6))
    return {"pos": v, "nor": n, "tri": f, "ao": shade(block, field, v, n)}


# a round tube along a line of points, for strings and cables
def tube(points, r, sides=10):
    p = np.asarray(points, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.cross(d, [0.0, 0.0, 1.0])
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    up = np.cross(side, d)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    n = (side[:, None] * np.cos(a)[None, :, None] + up[:, None] * np.sin(a)[None, :, None])
    r = np.broadcast_to(np.asarray(r, float), len(p))
    v = p[:, None] + n * r[:, None, None]
    i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
    q = lambda a, b: a * sides + b % sides
    tri = np.concatenate([np.stack([q(i, j), q(i, j + 1), q(i + 1, j)], -1).reshape(-1, 3), np.stack([q(i + 1, j), q(i, j + 1), q(i + 1, j + 1)], -1).reshape(-1, 3)])
    # the triangles should face out
    t = v.reshape(-1, 3)[tri[0]]
    if np.cross(t[1] - t[0], t[2] - t[0]) @ n.reshape(-1, 3)[tri[0, 0]] < 0:
        tri = tri[:, ::-1]
    return {"pos": v.reshape(-1, 3), "nor": n.reshape(-1, 3), "tri": tri, "ao": np.ones(len(p) * sides)}


# several meshes as one
def glue(*parts):
    out, base = {k: [] for k in ("pos", "nor", "tri", "ao")}, 0
    for p in parts:
        for k in ("pos", "nor", "ao"):
            out[k].append(p[k])
        out["tri"].append(np.asarray(p["tri"]) + base)
        base += len(p["pos"])
    return {k: np.concatenate(v) for k, v in out.items()}


# a mirrored copy, like the other limb. flip says which direction turns over
def mirror(p, axis):
    s = np.ones(3)
    s[axis] = -1
    return {"pos": p["pos"] * s, "nor": p["nor"] * s, "tri": np.asarray(p["tri"])[:, ::-1], "ao": p["ao"]}


# writes a .glb with one node per part, named so the page can paint each one. millimetres in, metres out
def write(path, parts):
    blob, views, accessors, meshes, nodes, mats = bytearray(), [], [], [], [], []

    def put(data, kind, comp, count, norm=False, stride=None, target=34962, **more):
        blob.extend(b"\0" * (-len(blob) % 4))
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target, **({"byteStride": stride} if stride else {})})
        blob.extend(data)
        accessors.append({"bufferView": len(views) - 1, "componentType": comp, "count": count, "type": kind, **({"normalized": True} if norm else {}), **more})
        return len(accessors) - 1
    pad = lambda a: np.column_stack([a, np.zeros(len(a), a.dtype)])
    for name, p in parts.items():
        v = p["pos"] * 0.001
        mid = (v.max(axis=0) + v.min(axis=0)) / 2
        half = np.abs(v - mid).max()
        q = np.round((v - mid) / half * 32767).astype(np.int16)
        n = p["nor"] / np.maximum(np.linalg.norm(p["nor"], axis=1, keepdims=True), 1e-9)
        ao = np.round(np.clip(p["ao"], 0, 1) * 255).astype(np.uint8)
        idx = np.asarray(p["tri"]).astype(np.uint16 if len(q) < 65536 else np.uint32)
        at = {"POSITION": put(pad(q).tobytes(), "VEC3", 5122, len(q), True, 8, min=q.min(axis=0).tolist(), max=q.max(axis=0).tolist()),
              "NORMAL": put(pad(np.round(n * 32767).astype(np.int16)).tobytes(), "VEC3", 5122, len(q), True, 8),
              "COLOR_0": put(np.column_stack([ao, ao, ao, np.full(len(ao), 255, np.uint8)]).tobytes(), "VEC4", 5121, len(q), True, 4)}
        tri = put(idx.tobytes(), "SCALAR", 5123 if idx.dtype == np.uint16 else 5125, idx.size, target=34963)
        mats.append({"name": name, "pbrMetallicRoughness": {}})
        meshes.append({"name": name, "primitives": [{"attributes": at, "indices": tri, "material": len(mats) - 1}]})
        nodes.append({"name": name, "mesh": len(meshes) - 1, "translation": mid.tolist(), "scale": [float(half)] * 3})
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": mats, "accessors": accessors, "bufferViews": views,
           "buffers": [{"byteLength": len(blob) + (-len(blob) % 4)}], "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"]}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob.extend(b"\0" * (-len(blob) % 4))
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print(path.split("/")[-1], sum(len(p["tri"]) for p in parts.values()), "triangles", (28 + len(text) + len(blob)) // 1024, "KB")
