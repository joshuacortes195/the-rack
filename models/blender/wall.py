# the gun wall behind everything on the site: walnut boards, steel posts, a lit ledge over every gun, and a free spot in the middle.
# use: blender -b -P wall.py -- folder-with-models out.png [share of full size] [samples]
import math
import os
import random
import re
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER, OUT, *more = sys.argv[sys.argv.index("--") + 1:]
SHARE, SAMPLES = float(more[0]) if more else 1, int(more[1]) if len(more) > 1 else 96
# the part of the wall in the picture, in metres. the page uses the same numbers
WIDE, TALL, MIDDLE, AWAY = 7.2, 3.0, 1.5, 4.6
BAY = 1.4
light = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# colors come from the site's own list
text = open(os.path.join(HERE, "../../web/src/catalog.ts")).read()
read = lambda bit: {n: (c, float(r), float(m)) for n, c, r, m in re.findall(r"(\w+): \['(#[0-9a-f]{6})', ([\d.]+), ([\d.]+)", bit)}
PAINT = read(text[text.index("export const PAINT"):text.index("export const OWN")])


# the first finish a gun comes in
def finish(gun):
    at = text.index("paint: ", text.index(f"id: '{gun}', side:"))
    return read(text[at:text.index("\n", at)])


TAN, GREY = {"coated": ("#8d7760", 0.5, 0.1), "riser": ("#8d7760", 0.5, 0.4)}, {"coated": ("#8b8c90", 0.5, 0.1)}
BLACK = {"coated": ("#4c4d50", 0.62, 0.03), "grip": ("#434447", 0.78, 0)}


def stuff(name, color, rough, metal):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in (("Base Color", light(color)), ("Roughness", rough), ("Metallic", metal)):
        b.inputs[k].default_value = v
    return m


# walnut with grain that runs along each board, and no two boards alike
def walnut():
    m = stuff("walnut", "#5a3d28", 0.5, 0)
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    where, place, own, off, grain, tint, bump = (t.nodes.new("ShaderNode" + n) for n in ("TexCoord", "Mapping", "ObjectInfo", "VectorMath", "TexNoise", "ValToRGB", "Bump"))
    place.inputs["Scale"].default_value = (1.4, 1, 26)
    off.operation = "MULTIPLY_ADD"
    off.inputs[1].default_value = (37, 11, 53)
    grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value, grain.inputs["Distortion"].default_value = 2.2, 9, 0.7
    for spot, color in ((0.25, "#33241a"), (0.5, "#5e4632"), (0.78, "#8a6e54")):
        e = tint.color_ramp.elements.new(spot)
        e.color = light(color)
    tint.color_ramp.elements.remove(tint.color_ramp.elements[0])
    tint.color_ramp.elements.remove(tint.color_ramp.elements[-1])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.002
    link = lambda a, z: t.links.new(a, z)
    link(where.outputs["Object"], place.inputs["Vector"])
    link(own.outputs["Random"], off.inputs[0])
    link(place.outputs[0], off.inputs[2])
    link(off.outputs[0], grain.inputs["Vector"])
    link(grain.outputs[0], tint.inputs[0])
    link(tint.outputs[0], b.inputs["Base Color"])
    link(grain.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], b.inputs["Normal"])
    return m


WOOD, STEEL, DARK = walnut(), stuff("steel", "#26272a", 0.42, 0.8), stuff("dark", "#101113", 0.7, 0)


def box(x0, x1, y0, y1, z0, z1, mat, soft=0.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    if soft:
        o.modifiers.new("edge", "BEVEL").width = soft
    o.data.materials.append(mat)
    return o


def lamp(x, y, z, wide, deep, power, color, tip=0):
    d = bpy.data.lights.new("lamp", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", wide, deep, power, color
    o = bpy.data.objects.new("lamp", d)
    o.location, o.rotation_euler = (x, y, z), (tip, 0, 0)
    scene.collection.objects.link(o)


# the boards, the counter below and the floor
for i in range(24):
    z = 0.52 + i * 0.118
    cutat = random.uniform(-2.5, 2.5)
    for a, b in ((-4.4, cutat), (cutat, 4.4)):
        box(a + 0.001, b - 0.001, 0, 0.02, z + 0.002, z + 0.116, WOOD, 0.0015)
box(-4.4, 4.4, 0.02, 0.05, 0, 3.4, DARK, 0)
box(-4.4, 4.4, -0.34, 0, 0.44, 0.50, WOOD, 0.004)
for i in range(-6, 7):
    box(i * BAY / 2 + 0.006, (i + 1) * BAY / 2 - 0.006, -0.32, 0, 0.05, 0.43, STEEL)
box(-4.4, 4.4, -5, 0, -0.02, 0, DARK, 0)

WARM = (1, 0.80, 0.60)
hung = {}
lean = 0.22


# a gun on two padded hooks. x and z say where its middle goes
def hang(name, x, z, colors=None, up=False):
    if name not in hung:
        before = set(bpy.data.objects)
        for f in name.split("+"):
            bpy.ops.import_scene.gltf(filepath=os.path.join(FOLDER, f + ".glb"))
        hung[name] = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
        for o in hung[name]:
            o.hide_render = True
            # they're small in the picture, so a fifth of the triangles is plenty and it all fits in memory
            if len(o.data.polygons) > 20000:
                bpy.context.view_layer.objects.active = o
                m = o.modifiers.new("fewer", "DECIMATE")
                m.ratio = lean
                bpy.ops.object.modifier_apply(modifier=m.name)
    ours = hung[name]
    pts = [o.matrix_world @ o.data.vertices[i].co for o in ours for i in range(0, len(o.data.vertices), 40)]
    lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
    dx, dy, dz = x - (lo[0] + hi[0]) / 2, -0.05 - hi[1], z - (lo[2] + hi[2]) / 2
    for o in ours:
        c = o.copy()
        c.hide_render = False
        c.location = (o.location[0] + dx, o.location[1] + dy, o.location[2] + dz)
        scene.collection.objects.link(c)
        part = (o.data.materials[0].name if o.data.materials else o.name).split(".")[0]
        # wooden parts bring their own picture
        if o.data.materials and any(n.type == "TEX_IMAGE" for n in o.data.materials[0].node_tree.nodes):
            continue
        p = {**PAINT, **(colors or {})}.get(part, ("#4a4b4e", 0.5, 0.5))
        key = f"{part}{p}"
        mat = bpy.data.materials.get(key) or stuff(key, *p)
        for s in c.material_slots:
            s.link = "OBJECT"
            s.material = mat
    if up:
        box(x - 0.05, x + 0.05, -0.07, 0, z + 0.1, z + 0.112, STEEL)
        return
    # pistols sit on one peg, long guns on two
    for k in (-0.24, 0.24) if hi[0] - lo[0] > 0.4 else ():
        box(x + k - 0.006, x + k + 0.006, -0.09, 0, z - 0.03, z - 0.018, STEEL)


# a steel ledge with a strip of light under its lip
def ledge(x, z, wide, power):
    box(x - wide / 2, x + wide / 2, -0.12, 0, z, z + 0.012, STEEL)
    box(x - wide / 2, x + wide / 2, -0.126, -0.118, z - 0.016, z + 0.014, STEEL)
    lamp(x, -0.105, z - 0.002, wide - 0.04, 0.012, power, WARM, math.radians(-14))


for i in range(-3, 4):
    box((i - 0.5) * BAY - 0.022, (i - 0.5) * BAY + 0.022, -0.05, 0, 0.5, 3.3, STEEL)
# what hangs where: the middle bay keeps its spot free for whatever you're building
def gun(name, *parts):
    return "+".join(f"{name}-{p}" for p in parts)


SHORT = {
    -1: [("k2k11", gun("k2k11", "body", "grip", "magwell", "mag", "plate", "rear", "front")), ("mp9-metal", gun("mp9metal", "body", "backstrap", "mag", "plate", "rear", "front")),
         ("pdp", gun("pdp", "body", "backstrap", "mag", "plate", "rear", "front")), ("echelon", gun("echelon", "body", "mag", "plate", "rear", "front"))],
    1: [("p320", gun("p320full", "body", "mag", "plate", "rear", "front")), ("emissary", gun("emissary", "body", "grips", "mag", "rear", "front")),
        ("p365-macro", gun("macro365", "body", "mag", "plate", "rear", "front")), ("glock-17", gun("glock17", "body", "mag", "plate", "rear", "front"))],
}
rows = {
    0: [(2.22, "superduty", None), (0.86, gun("mrad", "body", "stock", "grip", "mag", "brake", "rails"), finish("mrad"))],
    -1: [(2.26, gun("sic", "body", "stock", "grip", "mag", "protector"), finish("sic")), (1.88, gun("scar16", "body", "stock", "grip", "mag", "muzzle", "sight-front", "sight-rear"), finish("scar-16s")),
         (1.5, gun("henry", "body", "stock", "forend", "sights"), finish("big-boy")), (1.12, "prs", GREY)],
    1: [(2.26, gun("taca1", "body", "forend", "stock", "grip", "mag", "protector"), finish("t3x-tact")), (1.88, gun("spear", "body", "stock", "grip", "guard", "mag", "muzzle"), finish("spear")),
        (1.5, gun("b1301", "body", "stock", "forend", "rail", "rear", "front", "clamp"), finish("b1301")), (1.12, gun("dd5v4", "body", "stock", "forend", "grip", "mag", "muzzle"), BLACK)],
}
for bay, guns in rows.items():
    for z, name, colors in guns:
        ledge(bay * BAY, z + 0.15, BAY - 0.05, 15)
        hang(name, bay * BAY, z, colors)
# a row of pistols along the bottom of each side
for bay, guns in SHORT.items():
    ledge(bay * BAY, 0.89, BAY - 0.05, 6)
    for i, (name, parts) in enumerate(guns):
        hang(parts, bay * BAY + (i - 1.5) * 0.31, 0.72, finish(name) or BLACK)
# the free spot has a wider, brighter light
ledge(0, 1.86, BAY - 0.05, 42)
for side in (-1, 1):
    ledge(side * 2 * BAY, 2.32, BAY - 0.05, 30)
    hang("apex32", side * 2 * BAY - 0.3, 1.66, None, True)
    hang("title36", side * 2 * BAY + 0.32, 1.62, None, True)

# a little light from the room, so the shadows aren't black
lamp(0, -3.2, 3.3, 5, 1.2, 150, (0.90, 0.95, 1), math.radians(35))
scene.world = bpy.data.worlds.new("room")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.013, 0.016, 1)

cam = bpy.data.cameras.new("eye")
eye = bpy.data.objects.new("eye", cam)
scene.collection.objects.link(eye)
scene.camera = eye
eye.location, eye.rotation_euler = (0, -AWAY, MIDDLE), (math.pi / 2, 0, 0)
cam.sensor_width, cam.lens = 36, 36 * AWAY / WIDE
r = scene.render
r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "CYCLES", 3600, 1500, round(100 * SHARE)
scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = SAMPLES, True, 5
scene.cycles.use_adaptive_sampling = True
r.threads_mode, r.threads = "FIXED", 4
scene.view_settings.view_transform, scene.view_settings.exposure = "AgX", 0.0
r.filepath, r.image_settings.file_format = OUT, "PNG"
bpy.ops.render.render(write_still=True)
