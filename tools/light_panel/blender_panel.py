#!/usr/bin/env python3
"""The 4 light test panel built in Blender (Cycles) and lit with rig L1, for products rendered in Blender.

usage:  <python with bpy 4.2> tools/light_panel/blender_panel.py [out.png] [--samples N]
        python3 tools/light_panel/compare.py out.png        -> must PASS, as for the height-field reference
        (tools/light_panel/blender_run.sh does both and sets up bpy if needed)

How rig L1 is built in Cycles (rules/RENDERING_GUIDE.md §9):
  camera   orthographic along the panel normal; 1 Blender unit = 1 design unit (1 px at 100 %, 4 units = 1 mm); output 2x
  key      a sun from azimuth 135 deg (upper left), elevation 45 deg, angular diameter 2 x angularRadiusRad,
           strength diffuseGain x pi; seen by diffuse rays only (its highlight comes from the studio environment below)
  fill     the world, as seen by diffuse rays: uniform, strength = fill gain x FILL_SCALE
  studio   the world, as seen by glossy rays: the reference renderer's environment, rebuilt in nodes
           (dim base, ceiling softbox, key disc of gain key.gain, rim card of gain rim.gain, dim red below the horizon)
  colour   linear render (Standard view transform, no look), then the kit's tone curve (linear to 0.82, tanh) and sRGB
All numbers come from tokens/render.tokens.json except FILL_SCALE, the only fitted constant (see below).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TOK = json.load(open(os.path.join(ROOT, "tokens", "render.tokens.json")))
sys.path.insert(0, HERE)
from light_panel import SWATCHES, SW_X0, SW_DX, SW_W, SW_Y0, SW_Y1, W_D, H_D, K, INK  # noqa: E402  (one layout for both pipelines)

FONTS = os.path.join(HERE, "fonts")
PLATE = (58, 56, 54)
# the reference renderer's fill is fill.gain x (0.55 + 0.45 n.up), up tilted 0.3 towards the top: 0.9775 x gain on a flat face
FILL_SCALE = 0.55 + 0.45 * 0.95 / math.hypot(0.3, 0.95)


def lin(c):
    c = np.asarray(c, float) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def tone_to_srgb8(a):
    knee = TOK["colour"]["toneCurve"]["linearUpTo"]
    a = np.where(a > knee, knee + (1 - knee) * np.tanh((a - knee) / (1 - knee)), a)
    a = np.clip(a, 0, 1)
    s = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    return (np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)


def at(x, y):
    """design coordinates (origin top left, y down) -> Blender (origin centre, y up)"""
    return (x - W_D / 2, H_D / 2 - y)


def material(name, srgb, rough, metal=0.0, emit=None, aniso=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(srgb), 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = 1.5                       # F0 0.04, as the reference
    if aniso:
        b.inputs["Anisotropic"].default_value = aniso
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0); b.inputs["Emission Strength"].default_value = 1.0
    return m


def add(o, mat, smooth=False):
    o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(x0, y0, x1, y1, z0, z1, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    cx, cy = at((x0 + x1) / 2, (y0 + y1) / 2)
    o.location = (cx, cy, (z0 + z1) / 2); o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL"); mod.width = bevel; mod.segments = 4; mod.limit_method = "NONE"
    return add(o, mat)


def disc(cx, cy, r, z0, z1, mat, bevel=1.0, verts=128, rot=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0)
    o = bpy.context.active_object
    x, y = at(cx, cy); o.location = (x, y, (z0 + z1) / 2); o.rotation_euler = (0, 0, -math.radians(rot))
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL"); mod.width = bevel; mod.segments = 4; mod.limit_method = "NONE"
    return add(o, mat, smooth=True)


def ring(cx, cy, r0, r1, z0, z1, mat):
    o = disc(cx, cy, r1, z0, z1, mat, bevel=0)
    hole = disc(cx, cy, r0, z0 - 1, z1 + 1, mat, bevel=0)
    mod = o.modifiers.new("hole", "BOOLEAN"); mod.object = hole; mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="hole")
    bpy.data.objects.remove(hole)
    return o


def ticks(cx, cy, R, mat, n=11, sweep=300.0):
    for i in range(n):
        a = math.radians(-sweep / 2 + sweep * i / (n - 1)); long = i in (0, n // 2, n - 1)
        r0, r1 = R + 2.5, R + (8.5 if long else 6.0)
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object
        x, y = at(cx + math.sin(a) * (r0 + r1) / 2, cy - math.cos(a) * (r0 + r1) / 2)
        o.location = (x, y, 3.0 + 0.01); o.scale = (1.8 if long else 1.2, r1 - r0, 0.02); o.rotation_euler = (0, 0, -a)
        add(o, mat)


def text(body, x, y, size, weight, mat, track=0.1, anchor="c", z=3.0):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, f"BarlowSemiCondensed-{weight}.ttf"))
    cu.size = size * 1.4; cu.space_character = 1 + track
    cu.align_x = "LEFT" if anchor == "l" else "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    X, Y = at(x, y); o.location = (X, Y, z + 0.02)
    return add(o, mat)


def smooth(nt, value, lo, hi):
    n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.clamp = True
    n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi
    nt.links.new(value, n.inputs["Value"]); return n.outputs["Result"]


def math_node(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = False
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def world(sc, rig, key_dir):
    """diffuse rays see a uniform fill; glossy rays see the reference renderer's studio environment"""
    k = rig["key"]; w = bpy.data.worlds.new("4 Studio"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    d = tc.outputs["Generated"]                                    # world: the ray direction
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(d, sep.inputs[0])
    dy, dz = sep.outputs["Y"], sep.outputs["Z"]
    dot = lambda v: (lambda n: (setattr(n, "operation", "DOT_PRODUCT"), n.inputs[1].__setattr__("default_value", v),
                                nt.links.new(d, n.inputs[0]), n.outputs["Value"])[-1])(nt.nodes.new("ShaderNodeVectorMath"))
    r = k["angularRadiusRad"]
    base = math_node(nt, "ADD", math_node(nt, "ADD", 0.012, math_node(nt, "MULTIPLY", math_node(nt, "MAXIMUM", dy, 0.0), 0.07)),
                     math_node(nt, "MULTIPLY", math_node(nt, "MAXIMUM", dz, 0.0), 0.008))
    top = math_node(nt, "MULTIPLY", smooth(nt, dy, 0.75, 0.95), 0.22)
    keyl = math_node(nt, "MULTIPLY", smooth(nt, dot(key_dir), math.cos(r * 3.8), math.cos(r * 2.7)), k["gain"])
    warm = math_node(nt, "ADD", math_node(nt, "ADD", base, top), keyl)
    rim_dir = np.array([0.9, -0.05, 0.45]); rim_dir /= np.linalg.norm(rim_dir)     # reference (0.9, 0.05, 0.45), y flipped
    rim = math_node(nt, "MULTIPLY", smooth(nt, dot(tuple(rim_dir)), math.cos(0.30), math.cos(0.18)), rig["rim"]["gain"])
    cw = nt.nodes.new("ShaderNodeCombineXYZ"); cr = nt.nodes.new("ShaderNodeCombineXYZ")
    for i, ch in enumerate("XYZ"):
        nt.links.new(math_node(nt, "MULTIPLY", warm, k["reflectionColour"][i]), cw.inputs[ch])
        nt.links.new(math_node(nt, "MULTIPLY", rim, (0.95, 0.97, 1.0)[i]), cr.inputs[ch])
    above = nt.nodes.new("ShaderNodeVectorMath"); above.operation = "ADD"
    nt.links.new(cw.outputs[0], above.inputs[0]); nt.links.new(cr.outputs[0], above.inputs[1])
    below = math_node(nt, "LESS_THAN", dz, 0.0)                    # looking down at the faceplate: a dim red reflection
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    nt.links.new(below, mixc.inputs["Factor"]); nt.links.new(above.outputs[0], mixc.inputs["A"])
    mixc.inputs["B"].default_value = (0.07, 0.018, 0.016, 1.0)
    studio = nt.nodes.new("ShaderNodeBackground"); nt.links.new(mixc.outputs["Result"], studio.inputs["Color"])
    fill = nt.nodes.new("ShaderNodeBackground")
    fill.inputs["Color"].default_value = (*rig["fill"]["colour"], 1.0)
    fill.inputs["Strength"].default_value = rig["fill"]["gain"] * FILL_SCALE
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Glossy Ray"], mix.inputs[0]); nt.links.new(fill.outputs[0], mix.inputs[1]); nt.links.new(studio.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; rig = TOK["rig"]; k = rig["key"]
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0
    sc.render.resolution_x, sc.render.resolution_y = int(W_D * K), int(H_D * K); sc.render.resolution_percentage = 100
    sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = W_D; cam.clip_end = 5000
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; co.location = (0, 0, 1000)
    az, el = math.radians(k["azimuthDeg"]), math.radians(k["elevationDeg"])
    key_dir = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))   # towards the light; Blender y = up the screen
    sun = bpy.data.lights.new("key", "SUN"); sun.energy = k["diffuseGain"] * math.pi
    sun.angle = 2 * k["angularRadiusRad"]; sun.color = tuple(k["diffuseColour"])
    so = bpy.data.objects.new("key", sun); sc.collection.objects.link(so)
    so.rotation_euler = (0.0, math.acos(key_dir[2]), math.atan2(key_dir[1], key_dir[0]))
    so.visible_glossy = False
    world(sc, rig, key_dir)

    P = 3.0
    box(0, 0, W_D, H_D, 0, P, material("plate", PLATE, 0.62))
    ink = material("ink", INK, 0.42)
    screw = material("screw", (170, 170, 172), 0.4, 0.6)
    for cx, cy in [(16, 16), (W_D - 16, 16), (16, H_D - 16), (W_D - 16, H_D - 16)]:
        disc(cx, cy, 6.5, P, P + 1.4, screw, bevel=0.8)
    knob = material("knob", (40, 40, 44), 0.38, 0.0)
    cap = material("cap", (26, 26, 28), 0.5)
    lamp = material("lamp", (58, 20, 8), 0.12, emit=tuple(np.array(lin((255, 150, 60))) * 1.6))
    ring(120, 150, 59, 65, P, P + 0.15, lamp)
    pointer = material("pointer", (205, 205, 200), 0.55)
    for cx, cy, D, Hk, ang in [(120, 150, 102, 16, 40), (420, 150, 57, 11, 60), (290, 150, 76, 0.26 * 76, -30)]:
        ticks(cx, cy, {102: 70, 57: 28.5, 76: 38}[D], ink)
        if D == 76:
            disc(cx, cy, 38, P, P + Hk, material("facet", tuple(int(c * 0.22) for c in PLATE), 0.35), bevel=2.0, verts=9, rot=ang)
        else:
            disc(cx, cy, D / 2, P, P + Hk, knob, bevel=2.0)
            disc(cx, cy, D / 2 * 0.72, P + Hk, P + Hk + 1.5, cap, bevel=0.6)
        a = math.radians(ang); R = D / 2 * 0.72; L = (0.12 * R, R * 0.95)
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object
        x, y = at(cx + math.sin(a) * sum(L) / 2, cy - math.cos(a) * sum(L) / 2)
        o.location = (x, y, P + Hk + 1.6); o.scale = (0.06 * D, L[1] - L[0], 0.2); o.rotation_euler = (0, 0, -a)
        add(o, pointer)
    key = material("key", PLATE, 0.45)
    box(520, 120, 590, 164, P, P + 4.5, key, bevel=1.5); box(610, 120, 680, 164, P, P + 4.5, key, bevel=1.5)
    box(706, 106, 874, 184, P, P + 1.2, material("bezel", (30, 29, 28), 0.35), bevel=0.8)
    box(710, 110, 870, 180, P + 1.2, P + 1.21, material("glass", (8, 8, 9), 0.06))
    for i, (name, col, rough, metal) in enumerate(SWATCHES):
        x = SW_X0 + i * SW_DX
        box(x, SW_Y0, x + SW_W, SW_Y1, P - 0.1, P + 0.6, material(name, col, rough, metal, aniso=0.6 if metal else 0.0), bevel=0.5)
        text(name, x + SW_W / 2, 372, 10, 600, ink, 0.12)
    text(f"4 LIGHT TEST PANEL  ·  RIG {rig['id']} {rig['name'].upper()}", 40, 40, 13, 700, ink, 0.18, anchor="l")
    for x, t in [(120, "KNURL + LIT RING"), (290, "FACET"), (420, "KNURL SMALL"), (600, "KEYS"), (790, "DISPLAY")]:
        text(t, x, 250, 11, 600, ink, 0.1)
    text("KEY", 555, 142, 11, 600, material("keyprint", (235, 230, 220), 0.42), 0.12, z=P + 4.5)
    text("KEY", 645, 142, 11, 600, material("keylit", (255, 190, 90), 0.42, emit=tuple(np.array(lin((255, 170, 70))) * 1.4)), 0.12, z=P + 4.5)
    text("-12.4 dB", 790, 145, 22, 600, material("seg", (255, 180, 80), 0.06, emit=tuple(np.array(lin((255, 160, 60))) * 1.2)), 0.04, z=P + 1.2)
    return sc


def main():
    args = [a for a in sys.argv[1:]]
    samples = 64
    if "--samples" in args:
        i = args.index("--samples"); samples = int(args[i + 1]); del args[i:i + 2]
    out = args[0] if args else os.path.join(HERE, "out", "light_panel_blender.png")
    sc = build(); sc.cycles.samples = samples; sc.cycles.use_denoising = True
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    exr = os.path.join(HERE, "work", "light_panel_blender.exr")
    sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(exr)
    a = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[::-1, :, :3]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    Image.fromarray(tone_to_srgb8(a)).save(out)
    print("rendered", out, a.shape[1], "x", a.shape[0], "rig", TOK["rig"]["id"], "(Blender", bpy.app.version_string + ", Cycles)")


if __name__ == "__main__":
    main()
