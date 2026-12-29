# real shading for the finished models: follows rays of light from every corner and counts how many get out,
# with everything that sits together counted as one thing. rewrites the shading inside the files.
# use: python shade.py folder
import json
import struct
import sys

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

# what gets shaded together, and where a part sits when it isn't at zero
SETS = [["ruger1022-metal", "ruger1022-stock", "ruger1022-band"], ["rpr"], ["glock19-metal", "glock19-frame"],
        ["grizzly", "grizzly-riser"], ["revx-metal", "revx-stock"], ["overwatch"], ["montana"], ["atfex"], ["apex32"], ["title36"], ["zco527"], ["bipod"], ["rings-low"], ["eagle-scope"], ["mro-low"], ["rail1022"], ["kodiak-hood"], ["kodiak-grip"], ["kodiak-hood-long"], ["kodiak-grip-long"]]
# what goes on an ar, shaded with the rifle there. the rifle's own file stays as it is, or a part you take off would leave its shadow
KIT = ["exps3", "axon", "ngal", "scout", "tigerclaw", "flow556k", "vickers"]
# sights and magnifiers that go on the same way
SIGHTS = ["eagle", "mro", "g33", "g33-sts", "g45", "g45-sts", "mbus", "mbus-down"]
# the swappable parts of an ar. each one gets shaded with a whole rifle around it, but only its own file changes
AR = {"body": ["ar-body", "ar-body-dd"], "stock": ["stock-sopmod", "stock-dd", "stock-moe"], "grip": ["grip-geissele", "grip-dd", "grip-k2"], "rail": ["rail-mk16", "rail-mfr"], "muzzle": ["muzzle-geissele", "muzzle-dd"], "magazine": ["pmag30"]}
# parts for the other guns, with what's around each one
MORE = {"benellim4-body": ["benellim4-stock", "benellim4-forend", "benellim4-rail"], "benellim4-stock": ["benellim4-body"], "benellim4-forend": ["benellim4-body"], "benellim4-rail": ["benellim4-body"], "benellim4-rear": ["benellim4-body", "benellim4-rail"], "benellim4-front": ["benellim4-body"],
        "mossberg590-body": ["mossberg590-stock", "mossberg590-forend"], "mossberg590-stock": ["mossberg590-body"], "mossberg590-stock-fixed": ["mossberg590-body"], "mossberg590-forend": ["mossberg590-body"], "mossberg590-shield": ["mossberg590-body", "mossberg590-forend"],
        "staccatop-body": ["staccatop-grip", "staccatop-sight"], "staccatop-grip": ["staccatop-body", "staccatop-magwell"], "staccatop-magwell": ["staccatop-grip"], "staccatop-mag": ["staccatop-body", "staccatop-grip", "staccatop-magwell"], "staccatop-plate": ["staccatop-body"], "staccatop-deck": ["staccatop-body"], "staccatop-sight": ["staccatop-body"],
        "staccatocs-body": ["staccatocs-grip", "staccatocs-sight"], "staccatocs-grip": ["staccatocs-body"], "staccatocs-mag": ["staccatocs-body", "staccatocs-grip"], "staccatocs-plate": ["staccatocs-body"], "staccatocs-deck": ["staccatocs-body"], "staccatocs-sight": ["staccatocs-body"],
        "operator1911-body": ["operator1911-grips", "operator1911-sight"], "operator1911-grips": ["operator1911-body"], "operator1911-mag": ["operator1911-body", "operator1911-grips"], "operator1911-plate": ["operator1911-body"], "operator1911-deck": ["operator1911-body"], "operator1911-sight": ["operator1911-body"],
        "sr15-body": ["sr15-guard", "sr15-stock", "sr15-grip"], "sr15-guard": ["sr15-body", "sr15-underrail", "sr15-sling-socket"], "sr15-stock": ["sr15-body"], "sr15-grip": ["sr15-body"], "sr15-muzzle": ["sr15-body", "sr15-guard"], "sr15-sight-rear": ["sr15-body"], "sr15-sight-front": ["sr15-guard"], "sr15-underrail": ["sr15-guard"], "sr15-sling-socket": ["sr15-guard"],
        "spear-body": ["spear-guard", "spear-stock", "spear-grip"], "spear-guard": ["spear-body"], "spear-stock": ["spear-body"], "spear-grip": ["spear-body"], "spear-mag": ["spear-body", "spear-grip"], "spear-muzzle": ["spear-body", "spear-guard"],
        "acog": ["ar-body", "rail-mk16"], "hs510c": ["ar-body", "rail-mk16"], "t2": ["ar-body", "rail-mk16"], "mvg": ["ar-body", "rail-mk16"], "ctr": ["ar-body"], "d60": ["ar-body"], "x300": [],
        "caniksfx-body": ["caniksfx-backstrap", "caniksfx-magwell", "caniksfx-front", "caniksfx-rear"], "caniksfx-backstrap": ["caniksfx-body"], "caniksfx-magwell": ["caniksfx-body"], "caniksfx-front": ["caniksfx-body"], "caniksfx-rear": ["caniksfx-body"], "caniksfx-mag": ["caniksfx-body"], "caniksfx-plate": ["caniksfx-body"],
        "canikmc9-body": ["canikmc9-backstrap", "canikmc9-plate", "canikmc9-front", "canikmc9-rear"], "canikmc9-backstrap": ["canikmc9-body"], "canikmc9-plate": ["canikmc9-body"], "canikmc9-front": ["canikmc9-body"], "canikmc9-rear": ["canikmc9-body"], "canikmc9-mag": ["canikmc9-body"],
        "glock17-body": ["glock17-front", "glock17-rear"], "glock17-front": ["glock17-body"], "glock17-rear": ["glock17-body"], "glock17-mag": ["glock17-body"], "glock17-plate": ["glock17-body"],
        "sic-body": ["sic-stock", "sic-grip"], "sic-stock": ["sic-body"], "sic-grip": ["sic-body"], "sic-mag": ["sic-body"], "sic-protector": ["sic-body"], "sic-suppressor": ["sic-body"],
        "henry-body": ["henry-stock", "henry-forend"], "henry-stock": ["henry-body"], "henry-forend": ["henry-body"], "henry-sights": ["henry-body"], "rail-henry": ["henry-body"],
        "czshadow2-body": ["czshadow2-grips", "czshadow2-front", "czshadow2-rear"], "czshadow2-grips": ["czshadow2-body"], "czshadow2-front": ["czshadow2-body"], "czshadow2-rear": ["czshadow2-body"], "czshadow2-mag": ["czshadow2-body", "czshadow2-grips"],
        "prodigy-body": ["prodigy-grip", "prodigy-front"], "prodigy-grip": ["prodigy-body", "prodigy-magwell"], "prodigy-magwell": ["prodigy-grip"], "prodigy-mag": ["prodigy-body", "prodigy-grip", "prodigy-magwell"], "prodigy-plate": ["prodigy-body"], "prodigy-rear": ["prodigy-body", "prodigy-plate"], "prodigy-deck": ["prodigy-body"], "prodigy-front": ["prodigy-body"],
        "hellcatpro-body": ["hellcatpro-front", "hellcatpro-rear"], "hellcatpro-front": ["hellcatpro-body"], "hellcatpro-rear": ["hellcatpro-body"], "hellcatpro-mag": ["hellcatpro-body"], "hellcatpro-plate": ["hellcatpro-body"],
        "scar16-body": ["scar16-stock", "scar16-grip", "scar16-sight-rear", "scar16-sight-front"], "scar16-stock": ["scar16-body"], "scar16-grip": ["scar16-body"], "scar16-mag": ["scar16-body"], "scar16-muzzle": ["scar16-body"], "scar16-sight-rear": ["scar16-body"], "scar16-sight-front": ["scar16-body"], "scar16-sling-socket": ["scar16-body"],
        "trg22-body": ["trg22-forend", "trg22-stock"], "trg22-forend": ["trg22-body"], "trg22-stock": ["trg22-body"], "trg22-mag": ["trg22-body"], "trg22-protector": ["trg22-body"],
        "echelon-body": ["echelon-front", "echelon-rear"], "echelon-front": ["echelon-body"], "echelon-rear": ["echelon-body"], "echelon-mag": ["echelon-body"], "echelon-plate": ["echelon-body"],
        "ps90-body": ["ps90-stock", "ps90-rail"], "ps90-stock": ["ps90-body"], "ps90-mag": ["ps90-body", "ps90-stock"], "ps90-rail": ["ps90-body"], "ps90-muzzle": ["ps90-body"],
        "ar-body-urgi": ["rail-mk16-13", "stock-sopmod", "grip-geissele"], "rail-mk16-13": ["ar-body-urgi"], "muzzle-sf4p": ["ar-body-urgi", "rail-mk16-13"],
        "taca1-body": ["taca1-forend", "taca1-stock", "taca1-grip"], "taca1-forend": ["taca1-body"], "taca1-stock": ["taca1-body"], "taca1-grip": ["taca1-body"], "taca1-mag": ["taca1-body"], "taca1-protector": ["taca1-body"],
        "sxp-body": ["sxp-stock", "sxp-forend"], "sxp-stock": ["sxp-body"], "sxp-forend": ["sxp-body"],
        "t1x-body": ["t1x-stock"], "t1x-stock": ["t1x-body"], "t1x-mag": ["t1x-body", "t1x-stock"], "t1x-protector": ["t1x-body"], "rail-t1x": ["t1x-body"],
        "mp9metal-body": ["mp9metal-backstrap", "mp9metal-front", "mp9metal-rear"], "mp9metal-backstrap": ["mp9metal-body"], "mp9metal-front": ["mp9metal-body"], "mp9metal-rear": ["mp9metal-body"], "mp9metal-mag": ["mp9metal-body", "mp9metal-backstrap"], "mp9metal-plate": ["mp9metal-body"],
        "pdp-body": ["pdp-backstrap", "pdp-front", "pdp-rear"], "pdp-backstrap": ["pdp-body"], "pdp-front": ["pdp-body"], "pdp-rear": ["pdp-body"], "pdp-mag": ["pdp-body", "pdp-backstrap"], "pdp-plate": ["pdp-body"],
        "mrad-body": ["mrad-stock", "mrad-grip"], "mrad-stock": ["mrad-body"], "mrad-grip": ["mrad-body"], "mrad-mag": ["mrad-body"], "mrad-brake": ["mrad-body"], "mrad-rails": ["mrad-body"],
        "emissary-body": ["emissary-grips", "emissary-front", "emissary-rear"], "emissary-grips": ["emissary-body"], "emissary-front": ["emissary-body"], "emissary-rear": ["emissary-body"], "emissary-mag": ["emissary-body", "emissary-grips"],
        "macro365-body": ["macro365-front", "macro365-rear"], "macro365-front": ["macro365-body"], "macro365-rear": ["macro365-body"], "macro365-mag": ["macro365-body"], "macro365-plate": ["macro365-body"],
        "p320full-body": ["p320full-front", "p320full-rear"], "p320full-front": ["p320full-body"], "p320full-rear": ["p320full-body"], "p320full-mag": ["p320full-body"], "p320full-plate": ["p320full-body"],
        "dd5v4-body": ["dd5v4-forend", "dd5v4-stock", "dd5v4-grip"], "dd5v4-forend": ["dd5v4-body"], "dd5v4-stock": ["dd5v4-body"], "dd5v4-grip": ["dd5v4-body"], "dd5v4-mag": ["dd5v4-body"], "dd5v4-muzzle": ["dd5v4-body"],
        "k2k11-body": ["k2k11-grip", "k2k11-front"], "k2k11-grip": ["k2k11-body", "k2k11-magwell"], "k2k11-magwell": ["k2k11-grip"], "k2k11-mag": ["k2k11-body", "k2k11-grip", "k2k11-magwell"], "k2k11-plate": ["k2k11-body"], "k2k11-rear": ["k2k11-body", "k2k11-plate"], "k2k11-deck": ["k2k11-body"], "k2k11-front": ["k2k11-body"],
        "b1301-body": ["b1301-stock", "b1301-forend", "b1301-rail"], "b1301-stock": ["b1301-body"], "b1301-forend": ["b1301-body"], "b1301-rail": ["b1301-body"], "b1301-rear": ["b1301-body", "b1301-rail"], "b1301-front": ["b1301-body"], "b1301-clamp": ["b1301-body"],
        "dot507k": [], "tlr7x": [], "plate507k": [],
        "dot507": ["glock19-metal", "glock19-frame"],         "x22": ["ruger1022-metal"],
        "apex-sight": ["apex32"], "apex-bar": ["apex32"], "apex-rest": ["apex32"], "apex-quiver": ["apex32"], "title-bar": ["title36"], "atfex-sight": ["atfex"], "atfex-rod": ["atfex"]}
KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}


class File:
    def __init__(self, path):
        self.path, self.raw = path, bytearray(open(path, "rb").read())
        n = struct.unpack("<I", self.raw[12:16])[0]
        self.doc, self.base = json.loads(self.raw[20:20 + n]), 28 + n

    # a list of numbers in the file, as something that can be read and written in place
    def view(self, k):
        a = self.doc["accessors"][k]
        v = self.doc["bufferViews"][a["bufferView"]]
        t, w = np.dtype(KIND[a["componentType"]]), WIDE[a["type"]]
        return np.ndarray((a["count"], w), t, self.raw, self.base + v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride", w * t.itemsize), t.itemsize))

    def parts(self):
        for n in self.doc["nodes"]:
            if "mesh" not in n:
                continue
            m = self.doc["meshes"][n["mesh"]]
            p = m["primitives"][0]
            a = p["attributes"]
            v = self.view(a["POSITION"]).astype(np.float64)
            if self.doc["accessors"][a["POSITION"]].get("normalized"):
                v = v / 32767
            v = v * n.get("scale", [1, 1, 1]) + n.get("translation", [0, 0, 0])
            k = self.view(a["NORMAL"]).astype(np.float64)
            yield m["name"], v * 1000, k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9), self.view(p["indices"]).reshape(-1, 3).astype(np.int64), a.get("COLOR_0")


# directions spread evenly over a half ball, most of them straight out
def fan(count):
    k = np.arange(count) + 0.5
    r, t = np.sqrt(k / count), k * 2.399963
    return np.column_stack([r * np.cos(t), r * np.sin(t), np.sqrt(1 - r * r)])


def around(n, d):
    s = np.where(n[:, 2] >= 0, 1.0, -1.0)
    a = -1 / (s + n[:, 2])
    b = n[:, 0] * n[:, 1] * a
    u = np.column_stack([1 + s * n[:, 0] ** 2 * a, s * b, -s * n[:, 0]])
    w = np.column_stack([b, s + n[:, 1] ** 2 * a, -n[:, 1]])
    return u[:, None] * d[None, :, :1] + w[:, None] * d[None, :, 1:2] + n[:, None] * d[None, :, 2:]


def shade(folder, names, rays=192, chunk=10000, only=None):
    files = [File(f"{folder}/{n}.glb") for n in names]
    parts = [(f, *p) for f in files for p in f.parts()]
    scene = rtcore_scene.EmbreeScene()
    TriangleMesh(scene, np.concatenate([v[t] for _, name, v, _, t, _ in parts if name != "glass"]).astype(np.float32))
    d = fan(rays)
    for f, name, v, n, t, color in parts:
        if color is None or (only and not f.path.endswith(f"/{only}.glb")):
            continue
        out = np.zeros(len(v))
        for i in range(0, len(v), chunk):
            o = np.repeat(v[i:i + chunk] + n[i:i + chunk] * 0.12, rays, axis=0).astype(np.float32)
            hit = scene.run(o, around(n[i:i + chunk], d).reshape(-1, 3).astype(np.float32), query="DISTANCE")
            # close things block the most. bright metal around a spot also bounces some light back
            out[i:i + chunk] = np.where(hit > 1e6, 1, 0.12 + 0.88 * np.clip((hit - 4) / 90, 0, 1)).reshape(-1, rays).mean(axis=1)
        # a dark corner on a long triangle would smear across a flat side, so those corners follow their brightest neighbor
        e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
        e = np.concatenate([e, e[:, ::-1]])
        far = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
        long, best = np.zeros(len(v)), np.zeros(len(v))
        np.maximum.at(long, e[:, 0], far)
        np.maximum.at(best, e[:, 0], out[e[:, 1]])
        k = np.clip((long - 3) / 5, 0, 1) * 0.92
        out = np.maximum(out, out + (best - out) * k)
        c = f.view(color)
        c[:, :3] = np.round(out * (255 if c.dtype == np.uint8 else 65535))[:, None]
    for f in files:
        if not only or f.path.endswith(f"/{only}.glb"):
            open(f.path, "wb").write(f.raw)
    print(only or " ".join(names), "shaded")


# one part of an ar, with the first choice for everything else around it. a magazine can come out, so it leaves no shadow on the rest
def ar(folder, name):
    others = [parts[0] for kind, parts in AR.items() if name not in parts and kind != "magazine"]
    shade(folder, [name, *others], only=name)


if __name__ == "__main__":
    for names in SETS:
        shade(sys.argv[1], names)
    for name in sum(AR.values(), []) + SIGHTS:
        ar(sys.argv[1], name)
    for name, others in MORE.items():
        shade(sys.argv[1], [name, *others], only=name)
