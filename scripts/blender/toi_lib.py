"""Bibliothèque Blender du style TOI (Ifstorm) : matières dessin (2 tons), contours encre, persos (tête blanche,
visages calques), outils d'animation. Utilisée par gare_piano.py (scène faite à la main) et rejouer.py (longues
automatiques, rejouées depuis le moteur 3D).

init(ph=..., out=..., fps=30) avant tout ; set_sun(direction vers le soleil) dès que le soleil est posé.
"""
import math, os, json
import bpy
import bmesh
from mathutils import Vector, Euler
import random, sys

import visages  # noqa: E402

FPS = 30
INK = (0.026, 0.012, 0.15, 1)
PH = ''
VDIR = ''
ENV = []          # enveloppe de la voix (0-1, FPS valeurs/s) pour bouches et sourcils
CHARS = {}

def init(ph, out, fps=30, envelope=None):
    global PH, VDIR, FPS
    PH = ph; FPS = fps
    VDIR = os.path.join(out, '_visages'); visages.build(VDIR)
    if envelope and os.path.exists(envelope):
        ENV[:] = json.load(open(envelope))

def set_sun(d):
    global SUN_DIR
    SUN_DIR = Vector(d).normalized()

def F(t):
    return int(round(t * FPS)) + 1

# ---------------------------------------------------------------- matériaux
def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)

_mats = {}
SUN_DIR = Vector((0, 0, 1))      # direction VERS le soleil (posée quand le soleil est créé)
def _cel(nt, col_socket_or_value):
    """2 tons TOI : face éclairée = couleur, face à l'ombre = couleur foncée tirée vers le violet (frontière nette)."""
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    nt.links.new(geo.outputs['Normal'], dot.inputs[0]); dot.inputs[1].default_value = tuple(SUN_DIR)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.08; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(dot.outputs['Value'], ramp.inputs[0])
    shade = nt.nodes.new('ShaderNodeMix'); shade.data_type = 'RGBA'; shade.blend_type = 'MULTIPLY'
    # ShaderNodeMix (RGBA) : entrées 0 = facteur, 6 = A couleur, 7 = B couleur ; sortie 2 = couleur
    shade.inputs[0].default_value = 1.0
    if isinstance(col_socket_or_value, tuple):
        shade.inputs[6].default_value = col_socket_or_value
    else:
        nt.links.new(col_socket_or_value, shade.inputs[6])
    shade.inputs[7].default_value = (0.7, 0.66, 0.84, 1)
    out = nt.nodes.new('ShaderNodeMix'); out.data_type = 'RGBA'
    nt.links.new(ramp.outputs['Color'], out.inputs[0])
    nt.links.new(shade.outputs[2], out.inputs[6])
    if isinstance(col_socket_or_value, tuple):
        out.inputs[7].default_value = col_socket_or_value
    else:
        nt.links.new(col_socket_or_value, out.inputs[7])
    return out.outputs[2]

def mat_flat(name, color, emit=0.45, rough=0.6):
    """Matière « dessin » des persos : couleur franche, ombre douce mais jamais sombre."""
    key = (name, color, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    cc = _cel(nt, tuple(color))
    nt.links.new(cc, dif.inputs['Color']); nt.links.new(cc, em.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = emit
    nt.links.new(dif.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats[key] = m
    return m

def mat_head():
    """Tête TOI : blanc franc au centre, léger lavande sur le pourtour (volume sans ombre sale)."""
    if 'tete' in _mats:
        return _mats['tete']
    m = bpy.data.materials.new('tete')
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.42
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = hexc('#d9d2f0')
    nt.links.new(lw.outputs['Facing'], ramp.inputs[0])
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(ramp.outputs[0], dif.inputs['Color']); nt.links.new(ramp.outputs[0], em.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = 0.62
    nt.links.new(dif.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats['tete'] = m
    return m

def mat_lines(name, color, mode='hair', n=16.0, emit=0.35):
    """Couleur franche + traits d'encre : mèches verticales (cheveux) ou coutures horizontales (doudoune)."""
    key = (name, color, mode)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if mode == 'hair':          # angle autour de la tête → mèches
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
        nt.links.new(sep.outputs['X'], at.inputs[0]); nt.links.new(sep.outputs['Y'], at.inputs[1])
        sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = n / (2 * math.pi)
        nt.links.new(at.outputs[0], sc_.inputs[0]); src = sc_
    else:                       # hauteur → bandes horizontales
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = n
        nt.links.new(sep.outputs['Z'], sc_.inputs[0]); src = sc_
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(src.outputs[0], fr.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    dark = tuple(c * 0.45 for c in color[:3]) + (1,)
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = dark
    ramp.color_ramp.elements[1].position = 0.06; ramp.color_ramp.elements[1].color = color
    nt.links.new(fr.outputs[0], ramp.inputs[0])
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); em = nt.nodes.new('ShaderNodeEmission')
    cc = _cel(nt, ramp.outputs[0])
    nt.links.new(cc, dif.inputs['Color']); nt.links.new(cc, em.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = emit
    nt.links.new(dif.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats[key] = m
    return m

def mat_cloth(name, color, emit=0.35):
    """Vêtement : 2 tons + quelques plis dessinés à l'encre (vagues fines et irrégulières, comme TOI)."""
    key = ('cloth', name, color)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 5.0
    wv.inputs['Detail'].default_value = 1.0; wv.inputs['Detail Scale'].default_value = 1.5
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    # trait = creux de la vague (fin) ET zone choisie par un bruit (peu de plis, pas des rayures partout)
    line = nt.nodes.new('ShaderNodeMath'); line.operation = 'LESS_THAN'; line.inputs[1].default_value = 0.025
    nt.links.new(wv.outputs['Fac'], line.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    msk = nt.nodes.new('ShaderNodeMath'); msk.operation = 'GREATER_THAN'; msk.inputs[1].default_value = 0.56
    nt.links.new(nz.outputs['Fac'], msk.inputs[0])
    both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'
    nt.links.new(line.outputs[0], both.inputs[0]); nt.links.new(msk.outputs[0], both.inputs[1])
    mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    nt.links.new(both.outputs[0], mixc.inputs[0])
    mixc.inputs[6].default_value = color; mixc.inputs[7].default_value = tuple(c * 0.5 for c in color[:3]) + (1,)
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); em = nt.nodes.new('ShaderNodeEmission')
    cc = _cel(nt, mixc.outputs[2])
    nt.links.new(cc, dif.inputs['Color']); nt.links.new(cc, em.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = emit
    nt.links.new(dif.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats[key] = m
    return m

def mat_outline():
    if 'outline' in _mats:
        return _mats['outline']
    m = bpy.data.materials.new('outline')
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = INK; em.inputs['Strength'].default_value = 1.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats['outline'] = m
    return m

def mat_decal(path):
    if path in _mats:
        return _mats[path]
    m = bpy.data.materials.new(os.path.basename(path))
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path); tex.extension = 'CLIP'
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    mixc = nt.nodes.new('ShaderNodeMixShader'); mixc.inputs[0].default_value = 0.6
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Color'], dif.inputs['Color'])
    nt.links.new(dif.outputs[0], mixc.inputs[1]); nt.links.new(em.outputs[0], mixc.inputs[2])
    nt.links.new(tex.outputs['Alpha'], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(mixc.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _mats[path] = m
    return m

def mat_pbr(tex_id, scale=1.0, tint=None, rough_mul=1.0, name=None):
    key = ('pbr', tex_id, scale, tint, name)
    if key in _mats:
        return _mats[key]
    d = f'{PH}/textures/{tex_id}'
    m = bpy.data.materials.new(name or tex_id)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    def img(fn, col=True):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{d}/{fn}')
        if not col:
            t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs[0], t.inputs['Vector'])
        return t
    di = img('diff.jpg')
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = tint
        nt.links.new(di.outputs['Color'], mx.inputs[6]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
    else:
        nt.links.new(di.outputs['Color'], bs.inputs['Base Color'])
    if os.path.exists(f'{d}/rough.jpg'):
        r = img('rough.jpg', False)
        if rough_mul != 1.0:
            mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = rough_mul
            nt.links.new(r.outputs['Color'], mt.inputs[0]); nt.links.new(mt.outputs[0], bs.inputs['Roughness'])
        else:
            nt.links.new(r.outputs['Color'], bs.inputs['Roughness'])
    if os.path.exists(f'{d}/nor.jpg'):
        n = img('nor.jpg', False); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.8
        nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    nt.links.new(bs.outputs[0], out.inputs[0])
    _mats[key] = m
    return m

def mat_basic(name, color, rough=0.5, metal=0.0, emit=None, emit_str=1.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = color
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if emit:
        bs.inputs['Emission Color'].default_value = emit; bs.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1:
        bs.inputs['Alpha'].default_value = alpha
    if transmission:
        bs.inputs['Transmission Weight'].default_value = transmission
    return m

def mat_image(name, path, emit=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.5
    if emit:
        nt.links.new(t.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    return m

# ---------------------------------------------------------------- géométrie
def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o)
    return o

def mesh_obj(name, bm_fn):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bm_fn(bm); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))

import bmesh
_mesh_cache = {}

def _new_obj(name, me, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, me); link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    return o

def _cached_mesh(key, build, mat):
    k = key + ((mat.name if mat else None),)
    if k in _mesh_cache:
        return _mesh_cache[k]
    me = bpy.data.meshes.new('m_' + str(key[0]))
    bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free()
    if key[0] in ('sphere', 'torus'):
        for poly in me.polygons:
            poly.use_smooth = True
    if mat:
        me.materials.append(mat)
    _mesh_cache[k] = me
    return me

def box(name, size, loc, mat=None, bevel=0.0, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    o = _new_obj(name, me, loc, rot)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3
    if mat:
        me.materials.append(mat)
    uv_box(o)
    return o

def uv_box(o):
    """UV « cube » en mètres pour les textures PBR."""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    mw = Euler(o.rotation_euler).to_matrix()
    loc = Vector(o.location)
    for poly in me.polygons:
        n = mw @ poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co + loc
            if ax == 0:
                uv[li].uv = (v.y, v.z)
            elif ax == 1:
                uv[li].uv = (v.x, v.z)
            else:
                uv[li].uv = (v.x, v.y)

def cyl(name, r, h, loc, mat=None, rot=(0, 0, 0), verts=24):
    me = _cached_mesh(('cyl', round(r, 4), round(h, 4), verts),
                      lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h), mat)
    return _new_obj(name, me, loc, rot)

def sphere(name, r, loc, mat=None, scale=(1, 1, 1), seg=32):
    me = _cached_mesh(('sphere', round(r, 4), seg),
                      lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r), mat)
    return _new_obj(name, me, loc, (0, 0, 0), scale)

def torus(name, R_, r_, loc, mat=None, seg=32, ring=12):
    def build(bm):
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                rr = R_ + r_ * math.cos(b)
                row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), r_ * math.sin(b))))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                bm.faces.new([rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]])
    me = _cached_mesh(('torus', round(R_, 4), round(r_, 4)), build, mat)
    return _new_obj(name, me, loc)

def outline(o, w=0.012):
    om = mat_outline()
    if om.name not in [m.name for m in o.data.materials if m]:
        o.data.materials.append(om)
    s = o.modifiers.new('ol', 'SOLIDIFY')
    s.thickness = w; s.offset = 1; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(o.data.materials) - 1
    return o

def gltf(mid, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    p = f'{PH}/models/{mid}/{mid}.gltf'
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    emp = bpy.data.objects.new(mid, None); link(emp)
    for r in roots:
        r.parent = emp
    emp.location = loc; emp.rotation_euler = (0, 0, rot_z); emp.scale = (scale,) * 3
    return emp

_gltf_cache = {}
def gltf_inst(mid, loc, rot_z=0.0, scale=1.0):
    """Instance d'un modèle Poly Haven (importé une fois, puis copies liées)."""
    if mid not in _gltf_cache:
        emp = gltf(mid)
        col = bpy.data.collections.new('ph_' + mid)
        bpy.context.scene.collection.children.link(col)
        def move(o):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            for ch in o.children:
                move(ch)
        move(emp)
        bpy.context.view_layer.layer_collection.children[col.name].exclude = True
        _gltf_cache[mid] = col
    inst = bpy.data.objects.new(mid + '_i', None)
    inst.instance_type = 'COLLECTION'; inst.instance_collection = _gltf_cache[mid]
    inst.location = loc; inst.rotation_euler = (0, 0, rot_z); inst.scale = (scale,) * 3
    return link(inst)


# ================================================================ PERSONNAGES

def face_cap(name, head_r, path, z_off, parent, layer=1.0):
    """Calotte avant de la tête qui porte un calque du visage (UV = projection orthogonale de face)."""
    def fn(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=head_r * (1.004 + 0.002 * layer))
        for f in list(bm.faces):
            c = f.calc_center_median()
            if c.y > -head_r * 0.25:
                bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
    o = mesh_obj(name, fn)
    me = o.data
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (0.5 + 0.5 * v.x / head_r, 0.5 + 0.5 * v.z / head_r)
    me.materials.append(mat_decal(path))
    o.parent = parent
    o.location = (0, 0, 0)
    return o

def char(key, top_color, pants='#2a2f45', tall=1.0, cap=None, hair=None, blush=False, wrinkles=False,
         coat=False, girl=False, hair_color='#2a1a12', strings=None, scale_head=1.0, extra=False,
         jacket=False, scarf=None):
    s = tall
    root = bpy.data.objects.new(key, None); link(root)
    root.rotation_mode = 'XYZ'
    body = bpy.data.objects.new(key + '_corps', None); link(body); body.parent = root
    top = mat_lines(key + '_haut', hexc(top_color), 'coat', n=9.0 / s) if coat else mat_cloth(key + '_haut', hexc(top_color))
    pm_ = mat_flat(key + '_bas', hexc(pants), emit=0.3)
    white = mat_flat('blanc', (1, 1, 1, 1), emit=0.62)
    shoe = mat_flat('chaussure', hexc('#f4f4f4'), emit=0.45)
    parts = []
    # jambes (pivot à la hanche)
    legs = {}
    for side in (-1, 1):
        piv = bpy.data.objects.new(f'{key}_jambe{side}', None); link(piv); piv.parent = body
        piv.location = (0.11 * side * s, 0, 0.46 * s)
        lg = cyl(f'{key}_j{side}', 0.085 * s, 0.42 * s, (0, 0, -0.21 * s), pm_); lg.parent = piv
        sh = sphere(f'{key}_ch{side}', 0.1 * s, (0, -0.05 * s, -0.43 * s), shoe, scale=(0.9, 1.35, 0.55)); sh.parent = piv
        parts += [lg, sh]; legs[side] = piv
    # torse (sweat arrondi)
    tor = cyl(key + '_torse', 0.2 * s, 0.44 * s, (0, 0, 0.67 * s), top, verts=32)
    tor.scale = (1.0, 0.78, 1.0)
    bv = tor.modifiers.new('bev', 'BEVEL'); bv.width = 0.08 * s; bv.segments = 5
    tor.parent = body
    bot = sphere(key + '_ventre', 0.2 * s, (0, 0, 0.46 * s), top, scale=(1.0, 0.78, 0.35)); bot.parent = body
    parts += [tor, bot]
    if coat:
        jupe = cyl(key + '_pan', 0.215 * s, 0.22 * s, (0, 0, 0.42 * s), top, verts=32); jupe.scale = (1, 0.8, 1); jupe.parent = body; parts.append(jupe)
    # capuche / col
    hood = torus(key + '_capuche', 0.13 * s, 0.05 * s, (0, 0.02 * s, 0.9 * s), top); hood.parent = body; parts.append(hood)
    if strings:
        for dx in (-0.05, 0.05):
            st = cyl(f'{key}_cordon{dx}', 0.009 * s, 0.16 * s, (dx * s, -0.165 * s, 0.8 * s), mat_flat('cordon', hexc(strings), 0.5)); st.parent = body
        pk = box(key + '_poche', (0.24 * s, 0.02 * s, 0.1 * s), (0, -0.158 * s, 0.6 * s), mat_flat(key + '_poche', tuple(c * 0.8 for c in hexc(top_color)[:3]) + (1,), 0.35), bevel=0.02 * s)
        pk.parent = body
    # bras (pivot à l'épaule) + gants blancs à 4 doigts
    arms = {}
    for side in (-1, 1):
        piv = bpy.data.objects.new(f'{key}_bras{side}', None); link(piv); piv.parent = body
        piv.location = (0.21 * side * s, 0, 0.84 * s)
        ar = cyl(f'{key}_b{side}', 0.06 * s, 0.36 * s, (0, 0, -0.18 * s), top); ar.parent = piv
        sh_ = sphere(f'{key}_ep{side}', 0.065 * s, (0, 0, 0), top); sh_.parent = piv
        hand = bpy.data.objects.new(f'{key}_main{side}', None); link(hand); hand.parent = piv; hand.location = (0, 0, -0.4 * s)
        palm = sphere(f'{key}_paume{side}', 0.075 * s, (0, 0, 0), white, scale=(1.0, 0.75, 1.0)); palm.parent = hand
        for fi in range(3):
            fg = sphere(f'{key}_doigt{side}{fi}', 0.03 * s, ((-0.035 + fi * 0.035) * s, -0.01 * s, -0.075 * s), white, scale=(1, 1, 1.5), seg=12)
            fg.parent = hand; parts.append(fg)
        th = sphere(f'{key}_pouce{side}', 0.03 * s, (-side * 0.07 * s, -0.03 * s, -0.01 * s), white, scale=(1.4, 1, 1), seg=12); th.parent = hand
        cuff = cyl(f'{key}_poignet{side}', 0.068 * s, 0.05 * s, (0, 0, 0.06 * s), white); cuff.parent = hand
        parts += [ar, sh_, palm, th, cuff]; arms[side] = piv
    # tête (pivot au cou)
    neck = bpy.data.objects.new(key + '_cou', None); link(neck); neck.parent = body; neck.location = (0, 0, 0.92 * s)
    neck.rotation_mode = 'XYZ'
    hr = 0.3 * s * scale_head
    head = sphere(key + '_tete', hr, (0, 0, hr * 0.92), mat_head(), seg=48); head.parent = neck
    parts.append(head)
    hctr = bpy.data.objects.new(key + '_centre_tete', None); link(hctr); hctr.parent = neck; hctr.location = (0, 0, hr * 0.92)
    if cap:
        cp = sphere(key + '_casquette', hr * 1.04, (0, hr * 0.03, hr * 0.92 + hr * 0.06), mat_flat(key + '_cap', hexc(cap), 0.3), scale=(1, 1, 1))
        # on coupe la moitié basse de la casquette avec un booléen simple : on aplatit plutôt une demi-sphère
        cp.parent = neck
        cp.data = cp.data.copy()
        me = cp.data
        import bmesh as _b
        bm = _b.new(); bm.from_mesh(me)
        for f in list(bm.faces):
            if f.calc_center_median().z < hr * 0.5:   # bord au-dessus des sourcils
                bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bm.to_mesh(me); bm.free()
        visor = cyl(key + '_visiere', hr * 0.62, 0.05 * s, (0, -hr * 0.76, hr * 0.92 + hr * 0.56), mat_flat(key + '_cap', hexc(cap), 0.3), verts=32)
        visor.scale = (1.0, 0.75, 1.0); visor.rotation_euler = (math.radians(-14), 0, 0); visor.parent = neck
        parts += [cp, visor]
    if hair == 'long':          # carré TOI : frange droite, côtés qui encadrent le visage jusqu'à la mâchoire
        hm = mat_lines(key + '_cheveux', hexc(hair_color), 'hair', n=22.0)
        hh = sphere(key + '_cheveux', hr * 1.07, (0, hr * 0.03, hr * 0.92), hm, seg=48)
        hh.parent = neck; parts.append(hh)
        hh.data = hh.data.copy()
        me = hh.data; bm = bmesh.new(); bm.from_mesh(me)
        for f in list(bm.faces):
            c = f.calc_center_median()
            front = c.y < -hr * 0.3 and abs(c.x) < hr * 0.78 and c.z < hr * 0.42
            if front or c.z < -hr * (0.45 if c.y > -hr * 0.3 else 0.3):
                bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=-hr * 0.06)
        bm.to_mesh(me); bm.free()
    elif hair == 'bun':
        hm = mat_flat(key + '_cheveux', hexc(hair_color), 0.35)
        b_ = sphere(key + '_chignon', hr * 0.42, (0, hr * 0.3, hr * 2.0), hm); b_.parent = neck; parts.append(b_)
    elif hair == 'short':       # cheveux courts : calotte de mèches au-dessus du front (garçons, figurants)
        hm = mat_lines(key + '_cheveux', hexc(hair_color), 'hair', n=22.0)
        hh = sphere(key + '_cheveux', hr * 1.05, (0, hr * 0.04, hr * 0.92), hm, seg=48)
        hh.parent = neck; parts.append(hh)
        hh.data = hh.data.copy()
        me = hh.data; bm = bmesh.new(); bm.from_mesh(me)
        for f in list(bm.faces):
            c = f.calc_center_median()
            if c.z < hr * (0.42 if c.y < -hr * 0.2 else 0.05):
                bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bm.to_mesh(me); bm.free()
    elif hair == 'tufts':
        hm = mat_flat(key + '_cheveux', hexc(hair_color), 0.5)
        for sd in (-1, 1):
            tf = sphere(f'{key}_meche{sd}', hr * 0.28, (sd * hr * 0.9, hr * 0.15, hr * 0.95), hm, scale=(0.6, 1, 0.9)); tf.parent = neck; parts.append(tf)
    # --- détails de vêtements (style TOI : coutures, capuche, cordons, cols, écharpes)
    tc = hexc(top_color)
    dk = mat_flat(key + '_fonce', tuple(c * 0.62 for c in tc[:3]) + (1,), emit=0.35)
    def _add(o, par=body):
        o.parent = par; parts.append(o); return o
    if strings:                       # sweat à capuche : capuche dans le dos, bords côtes, embouts des cordons
        _add(sphere(key + '_capuche_dos', 0.17 * s, (0, 0.11 * s, 0.9 * s), top, scale=(1.1, 0.62, 0.62)))
        for dx in (-0.05, 0.05):
            _add(cyl(f'{key}_embout{dx}', 0.013 * s, 0.03 * s, (dx * s, -0.168 * s, 0.71 * s), mat_flat('embout', hexc('#f4f4f4'), 0.5)))
        _add(cyl(key + '_bord', 0.207 * s, 0.05 * s, (0, 0, 0.475 * s), dk, verts=32)).scale = (1.0, 0.8, 1.0)
    if jacket or coat:                # veste / doudoune : fermeture éclair + col
        _add(box(key + '_zip', (0.014 * s, 0.01 * s, 0.4 * s), (0, -0.16 * s, 0.66 * s), dk))
        col = _add(cyl(key + '_col', 0.115 * s, 0.07 * s, (0, 0.0, 0.9 * s), top if coat else dk, verts=32))
        if jacket:
            for sd in (-1, 1):        # revers du col en V + poches à rabat
                lp = _add(box(f'{key}_revers{sd}', (0.07 * s, 0.015 * s, 0.13 * s), (sd * 0.055 * s, -0.15 * s, 0.84 * s), dk, rot=(0.25, 0, sd * 0.35)))
                _add(box(f'{key}_rabat{sd}', (0.09 * s, 0.012 * s, 0.03 * s), (sd * 0.1 * s, -0.158 * s, 0.6 * s), dk))
    if scarf:                         # écharpe : tour de cou + pan qui tombe devant
        sm = mat_lines(key + '_echarpe', hexc(scarf), 'coat', n=40.0)
        _add(torus(key + '_echarpe', 0.12 * s, 0.05 * s, (0, -0.005 * s, 0.9 * s), sm))
        _add(box(key + '_echarpe_pan', (0.07 * s, 0.03 * s, 0.22 * s), (0.07 * s, -0.17 * s, 0.76 * s), sm, bevel=0.01 * s, rot=(0.12, 0, 0.1)))
    for sd in (-1, 1):                # poignets côtes au bout des manches
        _add(cyl(f'{key}_manchette{sd}', 0.063 * s, 0.04 * s, (0, 0, -0.335 * s), dk), arms[sd])
    for o in parts:
        outline(o, 0.011 * s if o is not head else 0.016 * s)
    # visage : calques yeux et bouche (un objet par expression, montré / caché dans le temps)
    eyes = {}
    for k in visages.EYES:
        fn = visages.eyes_file(VDIR, k, blush=blush, wrinkles=wrinkles, girl=girl)
        o = face_cap(f'{key}_yeux_{k}', hr, fn, 0, hctr, 1.0); o.hide_render = (k != 'neutral'); eyes[k] = o
    mouths = {}
    for k in visages.MOUTHS:
        o = face_cap(f'{key}_bouche_{k}', hr, f'{VDIR}/mouth_{k}.png', 0, hctr, 2.0); o.hide_render = (k != 'smile'); mouths[k] = o
    fxs = {}
    for k in visages.FX:
        o = face_cap(f'{key}_fx_{k}', hr, f'{VDIR}/fx_{k}.png', 0, hctr, 3.0); o.hide_render = (k != 'none'); fxs[k] = o
    c = dict(root=root, body=body, legs=legs, arms=arms, neck=neck, eyes=eyes, mouths=mouths, fx=fxs, s=s, hr=hr,
             hands={sd: arms[sd].children[-1] if False else [ch for ch in arms[sd].children if ch.name.startswith(f'{key}_main')][0] for sd in (-1, 1)})
    CHARS[key] = c
    return c

# ---------------------------------------------------------------- animation : outils
def key_loc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)

def key_rot(o, f, rot):
    o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)

def set_constant(o):
    if o.animation_data and o.animation_data.action:
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'

def _fcurves(o):
    act = o.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:   # Blender 5 : actions en couches
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out

def show_timeline(objs_by_state, timeline):
    """timeline = [(t, state)] -> un seul calque visible à la fois (keyframes constantes sur hide_render)."""
    for st, o in objs_by_state.items():
        prev = None
        for t, s_ in timeline:
            hid = (s_ != st)
            if hid != prev:
                o.hide_render = hid; o.keyframe_insert('hide_render', frame=max(1, F(t)))
                prev = hid
        set_constant(o)

def _arms(fwd_l, out_l, in_l, fwd_r, out_r, in_r):
    """Rotation des bras : fwd = vers l'avant (rad), out = écarté sur le côté, in = rentré vers le milieu."""
    return {-1: (-fwd_l, out_l, in_l), 1: (-fwd_r, -out_r, -in_r)}

LEG0 = {-1: (0, 0, 0), 1: (0, 0, 0)}
POSE = {
    'stand': dict(arm=_arms(0, 0.18, 0, 0, 0.18, 0), leg=LEG0),
    'sit': dict(arm=_arms(1.15, 0.1, 0.25, 1.15, 0.1, 0.25), leg={-1: (-1.45, 0, 0), 1: (-1.45, 0, 0)}),
    'shake': dict(arm=_arms(0, 0.18, 0, 1.25, 0.0, 0.25), leg=LEG0),
    'shake_l': dict(arm=_arms(1.25, 0.0, 0.25, 0, 0.18, 0), leg=LEG0),
    'cross': dict(arm=_arms(1.3, 0.0, 1.05, 1.35, 0.0, 1.05), leg=LEG0),
    'phone': dict(arm=_arms(0, 0.18, 0, 2.0, 0.0, -0.6), leg=LEG0),
    'ears': dict(arm=_arms(0.2, 2.6, 0, 0.2, 2.6, 0), leg=LEG0),
    'wave': dict(arm=_arms(0, 0.18, 0, 0, 2.5, 0), leg=LEG0),
    'hips': dict(arm=_arms(-0.1, 0.6, 0.4, -0.1, 0.6, 0.4), leg=LEG0),
}

def pose(c, f, name):
    p = POSE[name]
    for sd in (-1, 1):
        key_rot(c['arms'][sd], f, p['arm'][sd]); key_rot(c['legs'][sd], f, p['leg'][sd])

def place(c, f, x, y, facing, z=0.0):
    """facing = angle (rad) vers lequel regarde le perso (0 = vers -y)."""
    key_loc(c['root'], f, (x, y, z)); key_rot(c['root'], f, (0, 0, facing))

def face_to(x, y, tx, ty):
    return math.atan2(tx - x, -(ty - y))

def head(c, f, rx=0.0, rz=0.0, ry=0.0):
    key_rot(c['neck'], f, (rx, ry, rz))

def play_piano(c, t0, t1, fast=1.0):
    """Mains qui courent sur le clavier + petits hochements (le perso est assis)."""
    t = t0
    i = 0
    while t < t1:
        f = F(t)
        for sd in (-1, 1):
            ph = (i + (0 if sd < 0 else 1)) % 2
            base = POSE['sit']['arm'][sd]
            key_rot(c['arms'][sd], f, (base[0] + (0.12 if ph else -0.02), base[1], base[2] + sd * 0.12 * math.sin(i * 1.7 + sd)))
        key_rot(c['body'], f, (0, 0, 0.05 * math.sin(i * 0.9)))
        t += 0.11 / fast; i += 1

def walk(c, t0, t1, p0, p1, steps_per_s=2.2):
    n = max(2, int((t1 - t0) * steps_per_s * 2))
    ang = face_to(p0[0], p0[1], p1[0], p1[1])
    for i in range(n + 1):
        u = i / n; t = t0 + (t1 - t0) * u
        f = F(t)
        key_loc(c['root'], f, (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0.03 * abs(math.sin(i * math.pi / 2)) * c['s']))
        key_rot(c['root'], f, (0, 0, ang))
        sw = 0.45 * math.sin(i * math.pi / 2)
        key_rot(c['legs'][-1], f, (sw, 0, 0)); key_rot(c['legs'][1], f, (-sw, 0, 0))
        key_rot(c['arms'][-1], f, (-sw * 0.8, 0.15, 0)); key_rot(c['arms'][1], f, (sw * 0.8, -0.15, 0))

BIG = {'shock': 'up', 'wide': 'up', 'angry': 'down', 'wince': 'down', 'happy': 'up', 'proud': 'up', 'worried': 'down'}
def expr(c, timeline):
    """Expression + réaction de la tête à chaque changement fort (étirement vers le haut, ou écrasement)."""
    show_timeline(c['eyes'], timeline)
    n = c['neck']
    for t, k in timeline:
        if t <= 0 or k not in BIG:
            continue
        f = F(t)
        st = (0.94, 0.94, 1.1) if BIG[k] == 'up' else (1.07, 1.07, 0.92)
        for ff_, sc_ in ((f - 1, (1, 1, 1)), (f + 2, st), (f + 5, tuple(1 + (v - 1) * -0.3 for v in st)), (f + 8, (1, 1, 1))):
            n.scale = sc_; n.keyframe_insert('scale', frame=max(1, ff_))

def fx_tl(c, timeline):
    show_timeline(c['fx'], timeline)

def brows_tl(t0, t1, base='neutral', up='talkup'):
    """Sourcils qui montent sur les syllabes accentuées d'une réplique (comme TOI), sinon expression de base."""
    tl = [(t0, base)]; st = base; last = t0
    t = t0
    while t < t1:
        i = int(t * FPS)
        loud = ENV[i] > 0.8 if ENV and i < len(ENV) else int(t * 2) % 3 == 0
        want = up if loud else base
        if want != st and t - last >= 0.35:
            tl.append((t, want)); st = want; last = t
        t += 1 / FPS
    return tl + [(t1, base)]

def mouth_tl(c, timeline):
    show_timeline(c['mouths'], timeline)

