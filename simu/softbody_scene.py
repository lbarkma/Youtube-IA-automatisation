"""Scène 3D « 0 vs 100 Soft » : un objet mou tombe à travers un parcours d'obstacles (Blender / bpy).

Un épisode = un parcours tiré au hasard (graine), rejoué à plusieurs niveaux de mollesse. Ce module
construit la scène, simule le tissu sous pression (soft body) et rend les images d'UN niveau ;
simu/softbody.py assemble les niveaux, le texte, le son, et publie.

Usage (dans un Python qui a le module bpy) :
  python -m simu.softbody_scene --seed 12 --soft 50 --frames 180 --out out/s50 --res 720
Écrit out/s50/0001.png… et out/s50/track.json (position de l'objet + chocs, pour le son).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
from pathlib import Path

import bpy
import mathutils

PALETTES = [
    # fond, structure, liseré, objet
    {"bg": (0.55, 0.42, 0.50), "struct": "concrete", "trim": "gold", "obj": "gold"},
    {"bg": (0.36, 0.55, 0.52), "struct": "marble", "trim": "copper", "obj": "candy_red"},
    {"bg": (0.62, 0.50, 0.38), "struct": "concrete", "trim": "chrome", "obj": "candy_blue"},
    {"bg": (0.40, 0.45, 0.62), "struct": "marble", "trim": "gold", "obj": "chrome"},
    {"bg": (0.58, 0.40, 0.40), "struct": "dark", "trim": "gold", "obj": "jelly_green"},
    {"bg": (0.45, 0.40, 0.60), "struct": "concrete", "trim": "copper", "obj": "candy_pink"},
    {"bg": (0.30, 0.42, 0.40), "struct": "marble", "trim": "chrome", "obj": "gold"},
    {"bg": (0.60, 0.55, 0.42), "struct": "dark", "trim": "copper", "obj": "candy_blue"},
]

STIFF = {0: 300, 25: 75, 50: 52, 75: 20, 100: 3}

OBJECTS = ["sphere", "capsule"]  # 03/12 : le cylindre mou s'écrasait en crêpe sur les trous
STAGES = ["ring", "plate"]  # 03/12 : entonnoirs et tubes retenaient les objets mous au hasard, retirés


# ---------------------------------------------------------------- matériaux

def _principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"], m.node_tree


def material(kind: str, bg=(0.5, 0.5, 0.5)):
    m, b, nt = _principled(kind)
    I = b.inputs
    if kind in ("gold", "copper", "chrome"):
        col = {"gold": (1.0, 0.68, 0.22), "copper": (0.95, 0.45, 0.28), "chrome": (0.92, 0.93, 0.95)}[kind]
        I["Base Color"].default_value = (*col, 1)
        I["Metallic"].default_value = 1.0
        I["Roughness"].default_value = 0.18 if kind != "chrome" else 0.08
    elif kind.startswith("candy") or kind.startswith("jelly"):
        col = {"candy_red": (0.85, 0.05, 0.08), "candy_blue": (0.05, 0.35, 0.95), "candy_pink": (0.95, 0.30, 0.55),
               "jelly_green": (0.20, 0.85, 0.25)}[kind]
        I["Base Color"].default_value = (*col, 1)
        I["Roughness"].default_value = 0.15
        I["Coat Weight"].default_value = 1.0
        I["Coat Roughness"].default_value = 0.05
        if kind.startswith("jelly"):
            I["Subsurface Weight"].default_value = 0.6
            I["Subsurface Radius"].default_value = (0.3, 0.6, 0.3)
    elif kind in ("concrete", "marble", "dark"):
        base = {"concrete": (0.42, 0.42, 0.42), "marble": (0.88, 0.87, 0.85), "dark": (0.06, 0.06, 0.07)}[kind]
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0 if kind == "concrete" else 3.0
        noise.inputs["Detail"].default_value = 12.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        a, c = ramp.color_ramp.elements
        k = 0.75 if kind != "marble" else 0.9
        a.color = (base[0] * k, base[1] * k, base[2] * k, 1)
        c.color = (*[min(1, x * 1.15) for x in base], 1)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], I["Base Color"])
        I["Roughness"].default_value = 0.85 if kind == "concrete" else (0.25 if kind == "marble" else 0.35)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.15 if kind == "concrete" else 0.02
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], I["Normal"])
    elif kind == "glass":
        I["Base Color"].default_value = (0.95, 0.97, 1.0, 1)
        I["Roughness"].default_value = 0.02
        I["Transmission Weight"].default_value = 1.0
        I["IOR"].default_value = 1.45
    elif kind == "backdrop":
        I["Base Color"].default_value = (*bg, 1)
        I["Roughness"].default_value = 0.6
    return m


# ---------------------------------------------------------------- objets du décor

def _collider(o, friction=0.5):
    if not any(md.type == "COLLISION" for md in o.modifiers):
        o.modifiers.new("col", "COLLISION")
    o.collision.thickness_outer = 0.02
    o.collision.cloth_friction = friction
    return o


def _active():
    return bpy.context.view_layer.objects.active


def torus(z, major, minor, mat, trim=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64, minor_segments=24,
                                     location=(0, 0, z))
    o = _active()
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    _collider(o)
    if trim:  # fin liseré brillant au milieu de l'anneau
        bpy.ops.mesh.primitive_torus_add(major_radius=major + minor * 0.98, minor_radius=minor * 0.12,
                                         major_segments=64, minor_segments=12, location=(0, 0, z))
        t = _active()
        bpy.ops.object.shade_smooth()
        t.data.materials.append(trim)
    return o


def box(loc, size, mat, rot=(0, 0, 0), bevel=0.03, collide=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = _active()
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 3
    o.data.materials.append(mat)
    if collide:
        _collider(o)
    return o


def plate_with_hole(z, half, hole_r, thick, mat, trim):
    """Dalle carrée percée d'un trou rond (booléen) + liseré doré autour du trou."""
    o = box((0, 0, z), (half * 2, half * 2, thick), mat, bevel=0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=hole_r, depth=thick * 4, location=(0, 0, z))
    cut = _active()
    md = o.modifiers.new("hole", "BOOLEAN")
    md.object = cut
    md.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="hole")
    bpy.data.objects.remove(cut)
    bv = o.modifiers.new("bev", "BEVEL")
    bv.width = 0.02
    bv.segments = 2
    _collider(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=hole_r + 0.02, minor_radius=0.025, major_segments=64,
                                     minor_segments=10, location=(0, 0, z + thick / 2))
    t = _active()
    t.data.materials.append(trim)
    # liseré sur les bords de la dalle
    for sx, sy, w, d in ((0, half, half * 2, 0.04), (0, -half, half * 2, 0.04), (half, 0, 0.04, half * 2),
                         (-half, 0, 0.04, half * 2)):
        box((sx, sy, z), (w + 0.02, d, thick * 0.35), trim, bevel=0, collide=False)
    return o


def funnel(z, r_top, r_bot, depth, glass, trim):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r_bot, radius2=r_top, depth=depth, location=(0, 0, z),
                                    end_fill_type="NOTHING")
    o = _active()
    bpy.ops.object.shade_smooth()
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = 0.03
    o.data.materials.append(glass)
    _collider(o, friction=0.3)
    for zz, r in ((z + depth / 2, r_top), (z - depth / 2, r_bot)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.02, minor_radius=0.03, major_segments=64,
                                         minor_segments=10, location=(0, 0, zz))
        _active().data.materials.append(trim)
    return o


def pipe(z, r, depth, glass, trim):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=(0, 0, z), end_fill_type="NOTHING")
    o = _active()
    bpy.ops.object.shade_smooth()
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = 0.03
    o.data.materials.append(glass)
    _collider(o, friction=0.3)
    for zz in (z + depth / 2, z - depth / 2, z):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.03, minor_radius=0.035, major_segments=64,
                                         minor_segments=10, location=(0, 0, zz))
        _active().data.materials.append(trim)
    return o


def build_stage(kind, z, size, frac, mats):
    """Obstacle centré en z dont le passage fait frac × le rayon de l'objet ; renvoie sa hauteur."""
    st, trim, glass = mats["struct"], mats["trim"], mats["glass"]
    hole = size * frac
    if kind == "ring":
        # anneau large et aplati : il touche presque la colonne, l'objet ne peut pas passer à côté
        minor = max(0.17, (0.9 - hole) / 2)
        o = torus(z, hole + minor, minor, st, None)
        o.scale.z = 0.17 / minor
        bpy.ops.mesh.primitive_torus_add(major_radius=hole + 2 * minor - 0.02, minor_radius=0.025, major_segments=64,
                                         minor_segments=10, location=(0, 0, z))
        _active().data.materials.append(trim)
        return 0.34
    if kind == "plate":
        plate_with_hole(z, 0.85, hole, 0.22, st, trim)
        return 0.22
    if kind == "funnel":
        funnel(z - 0.25, 0.82, hole, 0.8, glass, trim)
        return 0.8
    if kind == "pipe":
        pipe(z - 0.35, hole, 0.9, glass, trim)
        # dalle autour de l'entrée du tube : on ne peut pas passer à côté
        plate_with_hole(z + 0.04, 0.85, hole + 0.04, 0.12, st, trim)
        return 0.9
    if kind == "wedges":
        for sgn in (-1, 1):
            box((sgn * (hole + 0.32), 0, z), (0.64, 0.9, 0.64), st, rot=(0, math.radians(45), 0), bevel=0.02)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=2.6, location=(0, 0.48, z),
                                            rotation=(0, math.radians(90), 0))
        _active().data.materials.append(trim)
        return 0.9
    if kind == "cage":
        n = 10
        r0, r1, h = size * 1.6, hole + 0.035, 0.9
        for i in range(n):
            ang = 2 * math.pi * i / n
            p0 = mathutils.Vector((r0 * math.cos(ang), r0 * math.sin(ang), z + h / 2))
            p1 = mathutils.Vector((r1 * math.cos(ang), r1 * math.sin(ang), z - h / 2))
            mid, d = (p0 + p1) / 2, p1 - p0
            bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=d.length, location=mid)
            o = _active()
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            o.data.materials.append(trim)
            _collider(o, friction=0.2)
        for zz, r in ((z + h / 2, r0), (z - h / 2, r1)):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.04, major_segments=48, minor_segments=8,
                                             location=(0, 0, zz))
            _active().data.materials.append(trim)
        return h
    raise ValueError(kind)


def soft_object(kind, z, size, mat, soft, frames):
    if kind == "sphere":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=size, location=(0, 0, z))
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=size * 0.8, depth=size * 2.2, location=(0, 0, z))
        o = _active()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.subdivide(number_cuts=6)
        bpy.ops.object.mode_set(mode="OBJECT")
        b = o.modifiers.new("bev", "BEVEL")
        b.width = 0.06
        b.segments = 3
        bpy.ops.object.modifier_apply(modifier="bev")
    else:  # capsule
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=size * 0.75, location=(0, 0, z))
        o = _active()
        o.scale = (1, 1, 1.6)
        bpy.ops.object.transform_apply(scale=True)
    o = _active()
    o.rotation_euler = (math.radians(8), math.radians(-6), 0)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    c = o.modifiers.new("cloth", "CLOTH")
    s = c.settings
    # raideur par niveau (réglée à la main : la transition « coincé / passe » doit s'étaler sur les 5 niveaux)
    stiff = json.loads(os.environ["SB_TABLE"]) if os.environ.get("SB_TABLE") else STIFF
    T = float(stiff[str(soft)] if str(soft) in stiff else stiff[soft])
    s.quality = 8
    s.mass = 1.0
    s.air_damping = 0.4
    s.tension_stiffness = s.compression_stiffness = s.shear_stiffness = T
    s.bending_stiffness = 0.2 + T / 6
    s.tension_damping = s.compression_damping = 4
    s.use_pressure = True
    s.uniform_pressure_force = 2.0 + T / 15  # les plus mous gardent du volume, sinon crêpe posée sur les trous
    s.pressure_factor = 1.0
    s.use_internal_springs = False
    cs = c.collision_settings
    cs.distance_min = 0.012
    cs.friction = 0.5
    cs.collision_quality = 4
    cs.use_self_collision = soft >= 75
    cs.self_distance_min = 0.01
    c.point_cache.frame_start = 1
    c.point_cache.frame_end = frames
    sub = o.modifiers.new("smooth", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return o


def backdrop(bg):
    """Cyclorama : sol qui remonte en courbe douce vers un mur, d'une seule couleur."""
    verts, faces = [], []
    prof = []
    for i in range(12):
        prof.append((-12 + i * 1.2, 0.0))
    R = 5.0
    for i in range(1, 17):
        a = (math.pi / 2) * i / 16
        prof.append((1.2 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((1.2 + R, 30.0))
    X = 25.0
    for (y, z) in prof:
        verts += [(-X, y, z), (X, y, z)]
    for i in range(len(prof) - 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("cyc")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("cyc", me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(material("backdrop", bg))
    _collider(o)
    return o


def label_text(txt, z, color=(1, 1, 1)):
    bpy.ops.object.text_add(location=(0, 0, z), rotation=(math.radians(90), 0, 0))
    t = _active()
    t.data.body = txt
    t.data.align_x = "CENTER"
    t.data.size = 0.62
    t.data.extrude = 0.04
    t.data.bevel_depth = 0.012
    m, b, _ = _principled("txt")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = 0.6
    t.data.materials.append(m)
    return t


# ---------------------------------------------------------------- scène complète

HOLES = [0.95, 0.80, 0.65, 0.50]  # du plus large au plus étroit


def plan(seed: int) -> dict:
    """Tire le parcours d'un épisode (identique pour tous les niveaux de mollesse)."""
    rng = random.Random(seed)
    kinds = [rng.choice(STAGES) for _ in HOLES]
    for i in range(1, len(kinds)):  # jamais deux fois le même obstacle d'affilée
        while kinds[i] == kinds[i - 1]:
            kinds[i] = rng.choice(STAGES)
    fr = [round(h * rng.uniform(0.95, 1.05), 3) for h in HOLES]
    return {"seed": seed, "object": OBJECTS[seed % len(OBJECTS)], "palette": seed % len(PALETTES),
            "stages": [[k, f] for k, f in zip(kinds, fr)], "size": 0.5}


GAP = 0.45  # vide entre deux obstacles


def layout(p: dict):
    """Altitude du haut de chaque obstacle + altitude du socle."""
    z, tops = 0.0, []
    for kind, frac in p["stages"]:
        tops.append(z)
        z -= {"ring": 0.34, "plate": 0.22, "funnel": 0.8, "pipe": 0.9, "wedges": 0.9, "cage": 0.9}[kind] + GAP
    return tops, z - 0.1


def build(p: dict, soft: int, frames: int):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.fps = 30
    pal = PALETTES[p["palette"]]
    mats = {"struct": material(pal["struct"]), "trim": material(pal["trim"]), "glass": material("glass")}
    size = p["size"]
    tops, base_z = layout(p)
    for (kind, frac), z in zip(p["stages"], tops):
        build_stage(kind, z, size, frac, mats)
    # socle final
    box((0, 0, base_z - 0.5), (2.0, 2.0, 1.0), mats["struct"], bevel=0.04)
    for sx, sy, w, d in ((0, 1.0, 2.0, 0.05), (0, -1.0, 2.0, 0.05), (1.0, 0, 0.05, 2.0), (-1.0, 0, 0.05, 2.0)):
        box((sx, sy, base_z - 0.02), (w + 0.05, d, 0.05), mats["trim"], bevel=0, collide=False)
    # colonne invisible : l'objet ne peut jamais sortir du parcours (seulement pour la physique)
    h = 2.0 - base_z
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.97, depth=h, location=(0, 0, base_z + h / 2),
                                        end_fill_type="NOTHING")
    col = _active()
    sol = col.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.25
    sol.offset = 1.0
    sol.use_flip_normals = False
    bpy.ops.object.modifier_apply(modifier="solid")
    _collider(col, friction=0.2)
    col.collision.thickness_outer = 0.05
    col.hide_render = True
    col.display_type = "WIRE"
    col.visible_camera = col.visible_shadow = False
    bd = backdrop(pal["bg"])
    bd.location.z = base_z - 1.0
    bd.location.y = -1.0
    start_z = 1.25
    obj = soft_object(p["object"], start_z, size, material(pal["obj"]), soft, frames)
    top_z, bot_z = start_z + 0.6, base_z - 1.0
    label = label_text(f"{soft}% Soft", top_z + 0.55)
    span = (top_z + 1.3) - bot_z
    mid = (top_z + 1.3 + bot_z) / 2
    # lumières : grande boîte douce + contre-jour
    for loc, energy, sz in (((-3, -6, top_z + 3), 900, 7), ((4, 2, top_z + 1), 400, 4), ((0, -4, bot_z + 1.0), 150, 5)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = _active()
        L.data.energy = energy
        L.data.size = sz
        L.rotation_euler = (mathutils.Vector((0, 0, mid)) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        L.visible_camera = False
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*pal["bg"], 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    # caméra : légère plongée, cadre tout le parcours en 9:16
    lens = 50
    vfov = 2 * math.atan(36 / 2 / lens)
    dist = span / 2 / math.tan(vfov / 2) * 1.0
    pitch = math.radians(20)
    bpy.ops.object.camera_add(location=(0, -dist * math.cos(pitch), mid + dist * math.sin(pitch)))
    cam = _active()
    cam.rotation_euler = (math.pi / 2 - pitch, 0, 0)
    cam.data.lens = lens
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    sc.camera = cam
    return sc, obj, label


def bake_and_track(sc, obj, frames):
    """Simule image par image et relève le centre de l'objet + les chocs (pour le son)."""
    track = []
    dg = bpy.context.evaluated_depsgraph_get()
    prev_v = None
    hits = []
    for f in range(1, frames + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        n = len(me.vertices)
        c = sum((v.co for v in me.vertices), mathutils.Vector()) / max(1, n)
        c = ev.matrix_world @ c
        # écrasement : rapport hauteur / largeur
        zs = [v.co.z for v in me.vertices]
        xs = [v.co.x for v in me.vertices]
        squash = (max(zs) - min(zs)) / max(1e-6, max(xs) - min(xs))
        ev.to_mesh_clear()
        track.append([round(c.x, 4), round(c.y, 4), round(c.z, 4), round(squash, 3)])
        if len(track) >= 3:
            v = track[-1][2] - track[-2][2]
            pv = track[-2][2] - track[-3][2]
            if pv < -0.03 and v - pv > 0.03:  # chute freinée net = choc
                hits.append([f, round(min(1.0, (v - pv) * 8), 3)])
    return track, hits


def render(sc, out: Path, res: int, samples: int, frames: int, step: int = 1):
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.transmission_bounces = 4
    r.use_persistent_data = True
    r.resolution_x = res
    r.resolution_y = res * 16 // 9
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    out.mkdir(parents=True, exist_ok=True)
    for f in range(1, frames + 1, step):
        sc.frame_set(f)
        r.filepath = str(out / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--soft", type=int, required=True)
    ap.add_argument("--frames", type=int, default=180)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--res", type=int, default=540)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--step", type=int, default=1, help="ne rend qu'une image sur N (aperçu)")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    p = plan(a.seed)
    sc, obj, _ = build(p, a.soft, a.frames)
    track, hits = bake_and_track(sc, obj, a.frames)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "track.json").write_text(json.dumps({"plan": p, "soft": a.soft, "track": track, "hits": hits}))
    if not a.no_render:
        render(sc, a.out, a.res, a.samples, a.frames, a.step)


if __name__ == "__main__":
    main()
