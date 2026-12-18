"""Scène « piano de la gare » (longue talent, 2:57-3:24) refaite dans Blender (Cycles, headless).

Usage :
  python scripts/blender/gare_piano.py --ph <dossier ph Poly Haven> --out <dossier> [--frames 1-819]
         [--res 1280x720] [--samples 32] [--still t1,t2,...]

Décor de gare détaillé (verrière en fer, quais, train, boutiques, assets CC0 Poly Haven), vraie lumière
(soleil + ciel HDRI, Cycles), persos Ifstorm (tête blanche, contour encre, visages dessinés) animés sur la voix.
Temps t = 0 à 177,0 s de la longue (voix du run 49757712398, déjà mixée dans assets/blender/gare_audio.m4a).
"""
import argparse, math, os, random, sys, json
import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import visages  # noqa: E402

FPS = 30
DUR = 27.3
NF = int(round(DUR * FPS))
INK = (0.026, 0.012, 0.15, 1)
ap = argparse.ArgumentParser()
ap.add_argument('--ph', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--frames', default=f'1-{NF}')
ap.add_argument('--res', default='1280x720')
ap.add_argument('--samples', type=int, default=4)
ap.add_argument('--still', default='')
ap.add_argument('--blend', default='')
ap.add_argument('--envelope', default='')
A = ap.parse_args([a for a in sys.argv[1:]])
random.seed(7)
import time as _time
_T0 = _time.time()
def tick(msg):
    print(f'[gare] {_time.time() - _T0:7.1f}s {msg}', flush=True)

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
    d = f'{A.ph}/textures/{tex_id}'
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
    p = f'{A.ph}/models/{mid}/{mid}.gltf'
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

# ---------------------------------------------------------------- textes / panneaux (images PIL)
from PIL import Image, ImageDraw, ImageFont
TMP = os.path.join(A.out, '_tex'); os.makedirs(TMP, exist_ok=True)
def font(sz, bold=True):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default(sz)

def sign_img(name, text, w, h, bg, fg, sz=None, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    f = font(sz or int(h * 0.55))
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - (sz or int(h * 0.55))) / 2 - (h * 0.1 if sub else 0)), text, font=f, fill=fg)
    if sub:
        f2 = font(int(h * 0.18), False); tw = d.textlength(sub, font=f2)
        d.text(((w - tw) / 2, h * 0.68), sub, font=f2, fill=fg)
    p = f'{TMP}/{name}.png'; im.save(p); return p

def board_img(rows, name='board'):
    w, h = 1600, 640
    im = Image.new('RGB', (w, h), (12, 14, 22)); d = ImageDraw.Draw(im)
    fh = font(44); fr = font(46, False)
    d.rectangle([0, 0, w, 86], fill=(20, 40, 110)); d.text((30, 18), 'DÉPARTS', font=fh, fill=(255, 255, 255))
    d.text((w - 330, 18), '17:00', font=fh, fill=(255, 210, 60))
    for i, (hh, dest, voie, st) in enumerate(rows):
        y = 110 + i * 88
        d.rectangle([0, y - 6, w, y + 76], fill=(18, 20, 30) if i % 2 else (12, 14, 22))
        d.text((30, y), hh, font=fr, fill=(255, 210, 60))
        d.text((240, y), dest, font=fr, fill=(255, 255, 255))
        d.text((1080, y), voie, font=fr, fill=(255, 210, 60))
        if st:
            d.text((1260, y), st, font=fh, fill=(255, 80, 60) if 'RETARD' in st else (90, 230, 120))
    p = f'{TMP}/{name}.png'; im.save(p); return p

def plane_img(name, path, w, h, loc, rot, emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    o.data.materials.append(mat_image(name, path, emit))
    return o

# ================================================================ SCÈNE
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = A.samples
sc.cycles.use_denoising = True
sc.cycles.adaptive_threshold = 0.05   # 4 échantillons + débruitage = même image que 24 (6× plus rapide)
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 12; sc.cycles.transmission_bounces = 2
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.render.use_persistent_data = True
rw, rh = [int(x) for x in A.res.split('x')]
sc.render.resolution_x, sc.render.resolution_y = rw, rh
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, NF
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print('colormgmt', e)
sc.view_settings.exposure = 0.55
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
# réglages d'essai : GARE_OPTS='{"cycles.adaptive_threshold": 0.05, ...}' (chemin d'attribut depuis la scène)
for _k, _v in json.loads(os.environ.get('GARE_OPTS', '{}')).items():
    _o = sc
    *_path, _last = _k.split('.')
    for _p in _path:
        _o = getattr(_o, _p)
    setattr(_o, _last, _v)
    print('[gare] opt', _k, '=', _v)

# --- monde (ciel HDRI)
world = bpy.data.worlds.new('w'); sc.world = world
wn = world.node_tree
env = wn.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(f'{A.ph}/hdri/kloofendal_43d_clear_puresky.hdr')
bg = wn.nodes['Background']; bg.inputs['Strength'].default_value = 0.9
wn.links.new(env.outputs['Color'], bg.inputs['Color'])

# --- soleil de fin d'après-midi (chaud, rasant) qui passe par la verrière
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(52), 0, math.radians(-38)))
sun = bpy.context.active_object; sun.data.energy = 5.5; sun.data.angle = math.radians(1.5)
sun.data.color = (1.0, 0.86, 0.68)
SUN_DIR = (sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()

# ---------------------------------------------------------------- hall de gare
X0, X1 = -10.5, 10.5      # largeur du hall
Y0, Y1 = -22.0, 8.0       # hall des pas perdus (les quais commencent à y = 8)
WALL_H = 8.5
floor_m = mat_pbr('marble_tiles', scale=0.5, name='sol')
wall_m = mat_pbr('beige_wall_001', scale=0.35, tint=hexc('#f3e2c4'), name='mur')
stone_m = mat_pbr('painted_plaster_wall', scale=0.4, tint=hexc('#efe0c8'), name='pierre')
iron_m = mat_basic('fer', hexc('#2f5d50'), rough=0.45, metal=0.6)
glass_m = mat_basic('verre', (0.85, 0.93, 1.0, 1), rough=0.05, alpha=0.18)
dark_m = mat_basic('noir', hexc('#1c1c22'), rough=0.4)
plat_m = mat_pbr('concrete_tiles', scale=0.5, name='quai')
rail_m = mat_basic('rail', hexc('#77777f'), rough=0.3, metal=1.0)
ballast_m = mat_pbr('asphalt_02', scale=0.5, tint=hexc('#9a8f80'), name='ballast')

box('sol', (X1 - X0, Y1 - Y0 + 0.01, 0.2), ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.1), floor_m)
# murs latéraux avec arcades (piliers + arcs simplifiés) et fond (entrée)
for side in (-1, 1):
    x = X1 if side > 0 else X0
    box(f'mur_{side}', (0.6, Y1 - Y0, WALL_H), (x, (Y0 + Y1) / 2, WALL_H / 2), wall_m)
    for k, y in enumerate(range(int(Y0) + 3, int(Y1), 5)):
        box(f'pil_{side}_{k}', (0.9, 0.9, WALL_H), (x - side * 0.6, y, WALL_H / 2), stone_m, bevel=0.04)
        box(f'cor_{side}_{k}', (1.0, 1.0, 0.35), (x - side * 0.6, y, WALL_H - 0.2), stone_m, bevel=0.04)
        box(f'socle_{side}_{k}', (1.05, 1.05, 0.5), (x - side * 0.6, y, 0.25), stone_m, bevel=0.03)
    box(f'frise_{side}', (0.4, Y1 - Y0, 0.5), (x - side * 0.45, (Y0 + Y1) / 2, 5.2), stone_m)
box('mur_fond', (X1 - X0, 0.6, WALL_H), ((X0 + X1) / 2, Y0, WALL_H / 2), wall_m)

# --- verrière en berceau : arcs de fer + pannes + vitrage
R = (X1 - X0) / 2; CZ = WALL_H
import bmesh
def arch_mesh(name, y, thick=0.25, depth=0.22, seg=40):
    def fn(bm):
        prev = None
        for i in range(seg + 1):
            a = math.pi * i / seg
            ca, sa = math.cos(a), math.sin(a)
            ro, ri = R, R - thick
            vs = [bm.verts.new((ro * ca, y - depth / 2, CZ + ro * sa * 0.62)), bm.verts.new((ri * ca, y - depth / 2, CZ + ri * sa * 0.62)),
                  bm.verts.new((ri * ca, y + depth / 2, CZ + ri * sa * 0.62)), bm.verts.new((ro * ca, y + depth / 2, CZ + ro * sa * 0.62))]
            if prev:
                for j in range(4):
                    bm.faces.new([prev[j], prev[(j + 1) % 4], vs[(j + 1) % 4], vs[j]])
            prev = vs
    o = mesh_obj(name, fn); o.data.materials.append(iron_m)
    return o

YROOF1 = 40.0
for k, y in enumerate([Y0 + 0.5 + 3.0 * i for i in range(int((YROOF1 - Y0) / 3.0) + 1)]):
    arch_mesh(f'arc_{k}', y)
    # croisillons décoratifs sous l'arc (treillis)
    for i in range(1, 12):
        a = math.pi * i / 12
        box(f'rayon_{k}_{i}', (0.06, 0.08, 1.2), (R * 0.93 * math.cos(a), y, CZ + R * 0.93 * math.sin(a) * 0.62 - 0.5), iron_m,
            rot=(0, -(a - math.pi / 2) * 0.7, 0))
# pannes longitudinales + vitrage
def vault_mesh(name, r, seg=48, mat=None):
    def fn(bm):
        rows = []
        for i in range(seg + 1):
            a = math.pi * i / seg
            rows.append((bm.verts.new((r * math.cos(a), Y0, CZ + r * math.sin(a) * 0.62)),
                         bm.verts.new((r * math.cos(a), YROOF1, CZ + r * math.sin(a) * 0.62))))
        for i in range(seg):
            bm.faces.new([rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]])
    o = mesh_obj(name, fn); o.data.materials.append(mat); return o
vault_mesh('vitrage', R - 0.05, mat=glass_m)
for i in range(1, 16):
    a = math.pi * i / 16
    box(f'panne_{i}', (0.08, YROOF1 - Y0, 0.08), (R * math.cos(a) * 0.99, (Y0 + YROOF1) / 2, CZ + R * math.sin(a) * 0.62 * 0.99), iron_m)
# pignon vitré au-dessus de l'entrée (fond) : rosace = cercle de fer
box('pignon', (X1 - X0, 0.3, 8.8), (0, Y0 - 0.1, CZ + 4.3), wall_m)

# --- boutiques sous les arcades (côté gauche : café, presse ; côté droit : guichets)
def shop(name, x_side, y, label, color, awning):
    s = 1 if x_side > 0 else -1
    x = (X1 if s > 0 else X0) - s * 1.6
    box(f'{name}_vit', (0.15, 4.0, 3.0), (x + s * 0.4, y, 1.5), mat_basic(name + '_v', (0.6, 0.75, 0.8, 1), rough=0.05, metal=0.2))
    box(f'{name}_cadre', (0.2, 4.2, 0.25), (x + s * 0.35, y, 3.1), mat_basic(name + '_c', hexc(color), rough=0.5))
    p = sign_img(name, label, 1200, 220, color, (255, 255, 255))
    plane_img(f'{name}_enseigne', p, 4.0, 0.75, (x + s * 0.2, y, 3.65), (math.pi / 2, 0, -s * math.pi / 2), emit=0.6)
    # store (auvent) incliné
    box(f'{name}_store', (1.2, 4.0, 0.05), (x - s * 0.25, y, 3.15), mat_basic(name + '_s', hexc(awning), rough=0.7), rot=(0, s * 0.35, 0))
    # lumière chaude de la boutique
    bpy.ops.object.light_add(type='AREA', location=(x - s * 0.3, y, 2.8), rotation=(0, s * math.pi / 2, 0))
    l = bpy.context.active_object; l.data.energy = 250; l.data.size = 3.0; l.data.color = (1.0, 0.8, 0.55)

shop('cafe', -1, -14, 'CAFÉ DE LA GARE', '#7a2d1e', '#c8452e')
shop('presse', -1, -8, 'PRESSE · LIVRES', '#1e3d7a', '#2f6fd0')
shop('boulange', -1, -2, 'BOULANGERIE', '#7a5a1e', '#e0a030')
shop('guichets', 1, -12, 'BILLETS · GUICHETS', '#173a8a', '#2a5bd0')
shop('fleurs', 1, -5, 'FLEURISTE', '#1e6a3a', '#3aa060')

# --- grande horloge suspendue + tableau des départs au-dessus des quais
bpy.ops.mesh.primitive_cylinder_add(radius=0.9, depth=0.25, location=(0, Y1 - 1.0, 6.9), rotation=(math.pi / 2, 0, 0), vertices=48)
clk = bpy.context.active_object
p = f'{TMP}/horloge.png'
im = Image.new('RGB', (512, 512), (250, 246, 236)); d = ImageDraw.Draw(im)
d.ellipse([8, 8, 504, 504], outline=(20, 20, 30), width=18)
for i in range(12):
    a = i * math.pi / 6
    d.line([256 + 200 * math.sin(a), 256 - 200 * math.cos(a), 256 + 228 * math.sin(a), 256 - 228 * math.cos(a)], fill=(20, 20, 30), width=14)
d.line([256, 256, 256, 90], fill=(20, 20, 30), width=16)           # 17 h : grande aiguille sur 12
d.line([256, 256, 256 + 120 * math.sin(5 * math.pi / 6), 256 - 120 * math.cos(5 * math.pi / 6)], fill=(20, 20, 30), width=20)
im.save(p)
clk.data.materials.append(mat_basic('cadran_bord', hexc('#2f5d50'), metal=0.7, rough=0.3))
plane_img('cadran', p, 1.6, 1.6, (0, Y1 - 1.14, 6.9), (math.pi / 2, 0, 0), emit=0.4)
cyl('tige_horloge', 0.04, 2.5, (0, Y1 - 1.0, 8.6), iron_m)

ROWS0 = [('17:04', 'MARSEILLE ST-CHARLES', 'VOIE 2', 'À L\'HEURE'), ('17:12', 'LYON PART-DIEU', 'VOIE 4', 'À L\'HEURE'),
         ('17:20', 'BORDEAUX ST-JEAN', 'VOIE 6', ''), ('17:31', 'LILLE EUROPE', 'VOIE 1', 'RETARD 10 MIN'),
         ('17:45', 'NANTES', 'VOIE 3', ''), ('17:58', 'STRASBOURG', 'VOIE 5', '')]
ROWS1 = list(ROWS0); ROWS1[1] = ('17:12', 'LYON PART-DIEU', 'VOIE 4', 'PARTI · 0 PASSAGER')
b0 = board_img(ROWS0, 'board0'); b1 = board_img(ROWS1, 'board1')
box('tableau_cadre', (6.6, 0.3, 2.9), (5.5, Y1 - 0.6, 5.6), dark_m, bevel=0.05)
board = plane_img('tableau', b0, 6.2, 2.5, (5.5, Y1 - 0.77, 5.6), (math.pi / 2, 0, 0), emit=1.2)
board_b = plane_img('tableau_parti', b1, 6.2, 2.5, (5.5, Y1 - 0.775, 5.6), (math.pi / 2, 0, 0), emit=1.2)
cyl('tige_tab1', 0.03, 3.0, (3.0, Y1 - 0.6, 8.5), iron_m); cyl('tige_tab2', 0.03, 3.0, (8.0, Y1 - 0.6, 8.5), iron_m)
# panneau « GARE CENTRALE » au-dessus de l'entrée des quais
p = sign_img('gare', 'GARE CENTRALE', 2000, 260, '#1f4a3c', (240, 220, 150))
plane_img('enseigne_gare', p, 9.0, 1.15, (-5.0, Y1 - 0.62, 6.2), (math.pi / 2, 0, 0), emit=0.5)
box('enseigne_cadre', (9.4, 0.15, 1.4), (-5.0, Y1 - 0.5, 6.2), iron_m)

# --- quais (y > 8) : 3 quais, voies, butoirs, train à quai voie 4
for k, x in enumerate([-9.0, -1.5, 6.0]):
    box(f'quai_{k}', (3.2, YROOF1 - Y1, 0.9), (x, (Y1 + YROOF1) / 2, 0.45), plat_m)
    box(f'quai_bord_{k}', (3.3, YROOF1 - Y1, 0.06), (x, (Y1 + YROOF1) / 2, 0.92), mat_basic(f'bande_{k}', hexc('#f2d040'), rough=0.6))
    for j in range(4):
        gltf_inst('painted_wooden_bench', (x, Y1 + 5 + j * 7, 0.9), rot_z=math.pi / 2)
        cyl(f'pot_{k}_{j}', 0.12, 3.2, (x, Y1 + 8 + j * 7, 2.5), iron_m)
box('voies_fond', (X1 - X0, YROOF1 - Y1, 0.2), (0, (Y1 + YROOF1) / 2, -0.1), ballast_m)
TRACKS = [-5.25, 2.25, 9.75]
for k, x in enumerate(TRACKS):
    for dx in (-0.72, 0.72):
        box(f'rail_{k}_{dx}', (0.08, YROOF1 - Y1, 0.14), (x + dx, (Y1 + YROOF1) / 2, 0.07), rail_m)
    for j in range(int((YROOF1 - Y1) / 0.7)):
        box(f'trav_{k}_{j}', (2.3, 0.22, 0.08), (x, Y1 + 0.4 + j * 0.7, 0.02), mat_basic('trav', hexc('#5a4a3e'), rough=0.9))
    box(f'butoir_{k}', (2.0, 0.5, 1.0), (x, Y1 + 0.6, 0.5), mat_basic('butoir', hexc('#c0302a'), rough=0.5))
# panneaux de voie
for k, (x, n) in enumerate(zip(TRACKS, ['2', '4', '6'])):
    p = sign_img(f'voie{n}', n, 300, 300, '#173a8a', (255, 255, 255), sz=220)
    plane_img(f'num_voie_{n}', p, 0.8, 0.8, (x, Y1 + 0.2, 4.2), (math.pi / 2, 0, 0), emit=0.5)

# --- le train pour Lyon (voie 4) : rame blanche et bleue, vitres, qui part vide
TRAIN_X = TRACKS[1]
train = bpy.data.objects.new('train', None); link(train)
tm = mat_basic('caisse', hexc('#f4f4f6'), rough=0.25, metal=0.1)
tb = mat_basic('bande_train', hexc('#1d3f9a'), rough=0.3)
tw = mat_basic('vitre_train', hexc('#203040'), rough=0.05, metal=0.3)
for c in range(4):
    y = Y1 + 3.0 + c * 14.6
    parts = [box(f'car_{c}', (2.9, 14.2, 3.3), (TRAIN_X, y + 7.1, 2.0), tm, bevel=0.25),
             box(f'carb_{c}', (2.95, 14.2, 0.35), (TRAIN_X, y + 7.1, 1.25), tb),
             box(f'carw_{c}', (2.96, 13.0, 0.75), (TRAIN_X, y + 7.1, 2.55), tw),
             box(f'cart_{c}', (2.6, 14.0, 0.3), (TRAIN_X, y + 7.1, 3.75), mat_basic('toit', hexc('#b8bcc4'), rough=0.4, metal=0.5))]
    if c == 0:
        parts.append(box('nez', (2.9, 3.2, 2.9), (TRAIN_X, y - 1.0, 1.85), tm, bevel=0.85))
        parts.append(box('nez_vitre', (2.3, 0.06, 0.8), (TRAIN_X, y - 2.45, 2.55), tw, rot=(-0.75, 0, 0)))
        parts.append(box('nez_bande', (2.95, 3.0, 0.3), (TRAIN_X, y - 0.9, 1.25), tb))
        for dx in (-0.9, 0.9):
            parts.append(sphere(f'phare{dx}', 0.12, (TRAIN_X + dx, y - 2.55, 1.55), mat_basic('phare', (1, 1, 1, 1), emit=(1, 0.95, 0.8, 1), emit_str=8)))
    for p_ in parts:
        p_.parent = train
# feuilles de route sur la porte (« LYON »)
p = sign_img('lyon', 'LYON PART-DIEU', 1000, 200, '#101420', (255, 200, 60))
pl = plane_img('girouette', p, 1.6, 0.32, (TRAIN_X - 1.49, Y1 + 6.0, 3.25), (math.pi / 2, 0, -math.pi / 2), emit=1.5)
pl.parent = train

# --- mobilier Poly Haven dans le hall
for k, (x, y, r) in enumerate([(-6.8, -10, -math.pi / 2), (-6.8, -16, -math.pi / 2), (6.8, -8.5, math.pi / 2), (6.8, -15.5, math.pi / 2), (-6.0, 4.0, math.pi / 2), (7.5, 3.5, -math.pi / 2)]):
    gltf_inst('painted_wooden_bench', (x, y, 0), rot_z=r)
for k, (x, y) in enumerate([(-8.6, -17), (-8.6, -11), (8.6, -14.5), (8.6, -8.5), (-3.2, 1.8), (3.6, 2.2), (-8.6, 3.0), (8.6, 1.0)]):
    gltf_inst(['potted_plant_01', 'potted_plant_02', 'potted_plant_04'][k % 3], (x, y, 0), scale=1.6)
for k, (x, y) in enumerate([(-8.6, -10.8), (8.6, -2.6), (-4.6, 3.2)]):
    gltf_inst('metal_trash_can', (x, y, 0))
for k, (x, y, r) in enumerate([(4.6, -1.8, 0.4), (-8.8, -3.4, 1.2), (8.8, -9.2, 2.0), (2.6, 5.2, -0.5)]):
    gltf_inst('vintage_suitcase', (x, y, 0), rot_z=r, scale=1.2)
gltf_inst('WetFloorSign_01', (7.8, -18.0, 0), rot_z=0.6)
gltf_inst('security_camera_01', (X0 + 0.4, 0, 5.5), rot_z=-math.pi / 2)
# globes suspendus (lumière chaude du hall)
globe_m = mat_basic('globe', (1, 0.95, 0.85, 1), emit=(1.0, 0.85, 0.65, 1), emit_str=2.5)
for k, (x, y) in enumerate([(-6, -12), (6, -12), (-6, -4), (6, -4), (-6, 3), (6, 3)]):
    cyl(f'susp_{k}', 0.012, 3.0, (x, y, 8.0), iron_m)
    sphere(f'globe_{k}', 0.22, (x, y, 6.4), globe_m)
    bpy.ops.object.light_add(type='POINT', location=(x, y, 6.1)); l = bpy.context.active_object
    l.data.energy = 500; l.data.color = (1.0, 0.8, 0.58); l.data.shadow_soft_size = 0.4
# affiches publicitaires sur les piliers
for k, (txt, col) in enumerate([('MER · 2 H', '#1aa0c8'), ('NOËL EN TRAIN', '#c8302a'), ('ÉTÉ À LYON', '#f0a020'), ('LA MONTAGNE', '#2a8a4a')]):
    p = sign_img(f'aff{k}', txt, 600, 900, col, (255, 255, 255), sz=90, sub='Gare Centrale')
    side = -1 if k % 2 == 0 else 1
    x = (X0 + 1.08) if side < 0 else (X1 - 1.08)
    y = Y0 + 3 + 5 * (1 + k)
    plane_img(f'affiche_{k}', p, 0.75, 1.15, (x, y - 0.0, 2.2), (math.pi / 2, 0, (math.pi / 2) if side < 0 else (-math.pi / 2)), emit=0.25)

# ---------------------------------------------------------------- piano droit + tabouret + pancarte
PIANO = Vector((0.0, 0.0, 0.0))
pm = mat_basic('piano_laque', hexc('#120d10'), rough=0.12)
wood = mat_basic('piano_bois', hexc('#5a2f1c'), rough=0.35)
box('piano_corps', (1.55, 0.62, 1.06), (0, 0.31, 0.53), pm, bevel=0.03)
box('piano_dessus', (1.62, 0.68, 0.05), (0, 0.31, 1.08), pm, bevel=0.015)
box('piano_cles', (1.5, 0.3, 0.06), (0, -0.13, 0.74), pm, bevel=0.01)
box('piano_flanc_g', (0.06, 0.36, 0.62), (-0.76, -0.15, 0.48), pm, bevel=0.01)
box('piano_flanc_d', (0.06, 0.36, 0.62), (0.76, -0.15, 0.48), pm, bevel=0.01)
box('piano_pupitre', (1.1, 0.04, 0.22), (0, -0.02, 0.93), wood, rot=(math.radians(-12), 0, 0))
p = sign_img('partition', '♪ ♫ ♪', 600, 200, '#f6f1e4', (40, 40, 50), sz=120)
plane_img('partition', p, 0.38, 0.2, (0.0, -0.035, 0.94), (math.radians(90 - 12), 0, 0))
white_k = mat_basic('touche_b', (0.95, 0.94, 0.9, 1), rough=0.25); black_k = mat_basic('touche_n', hexc('#0a0a0c'), rough=0.2)
KEYZ = 0.78
NWK = 36
for i in range(NWK):
    x = -0.7 + 1.4 * (i + 0.5) / NWK
    box(f'tb_{i}', (1.4 / NWK * 0.92, 0.17, 0.025), (x, -0.2, KEYZ), white_k)
    if i % 7 not in (2, 6) and i < NWK - 1:
        box(f'tn_{i}', (1.4 / NWK * 0.55, 0.1, 0.03), (x + 0.7 / NWK, -0.165, KEYZ + 0.02), black_k)
box('tabouret', (0.8, 0.36, 0.06), (0, -0.66, 0.47), mat_basic('cuir', hexc('#1a1416'), rough=0.6), bevel=0.02)
for dx in (-0.35, 0.35):
    for dy in (-0.14, 0.14):
        box(f'pied_{dx}_{dy}', (0.05, 0.05, 0.45), (dx, -0.66 + dy, 0.225), pm)
p = sign_img('jouez', 'JOUEZ-MOI !', 800, 260, '#d23a3a', (255, 255, 255), sub='Piano en libre service')
plane_img('pancarte_piano', p, 0.62, 0.2, (0.45, 0.63, 0.85), (math.pi / 2, 0, math.pi), emit=0.2)

# tapis rond sous le piano
cyl('tapis', 2.0, 0.01, (0, -0.4, 0.005), mat_basic('tapis', hexc('#7a2430'), rough=0.9), verts=64)

tick('décor')
# ================================================================ PERSONNAGES
VDIR = os.path.join(A.out, '_visages'); visages.build(VDIR)
CHARS = {}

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

# --- enveloppe de la voix (pour les mouvements de bouche)
ENV = []
if A.envelope and os.path.exists(A.envelope):
    ENV = json.load(open(A.envelope))
def talking(t0, t1, open_k='talk', rest='smile'):
    """Bouche qui s'ouvre sur les syllabes (enveloppe du son, 30 i/s), sinon battement régulier."""
    tl = []
    t = t0
    st = None
    while t < t1:
        i = int(t * FPS)
        if ENV and i < len(ENV):
            loud = ENV[i] > 0.5
        else:
            loud = int(t * 7) % 2 == 0
        s_ = open_k if loud else ('flat' if rest == 'smile' else rest)
        if s_ != st:
            tl.append((t, s_)); st = s_
        t += 1 / FPS
    tl.append((t1, rest))
    return tl

# ================================================================ DISTRIBUTION
hero = char('hero', '#2f9a4a', '#2a2f45', tall=1.06, strings='#e8f4e8', blush=True)
gus = char('gus', '#6a4a2a', '#3a3a4a', tall=1.0, cap='#3a2a1a', wrinkles=True, jacket=True, scarf='#b8322a')
bastien = char('bastien', '#f2a72e', '#3a5a9a', tall=1.08, cap='#1a1a22', strings='#fff4d8')
# téléphone de Bastien (dans la main droite)
ph_ = box('tel', (0.09, 0.015, 0.17), (0, -0.06, -0.02), mat_basic('tel', hexc('#15151a'), rough=0.2), bevel=0.01)
ph_.parent = bastien['hands'][1]
scr = box('tel_ecran', (0.078, 0.004, 0.15), (0, -0.07, -0.02), mat_basic('ecran', (0.1, 0.12, 0.2, 1), emit=(0.4, 0.6, 1.0, 1), emit_str=2.0))
scr.parent = bastien['hands'][1]
rec = sphere('rec', 0.012, (0.025, 0.074, 0.05), mat_basic('rec', (1, 0, 0, 1), emit=(1, 0.1, 0.1, 1), emit_str=8)); rec.parent = bastien['hands'][1]

tick('héros')
# figurants
EXTRA_TOPS = ['#e05a3a', '#3a7ad0', '#8a4ad0', '#f0c030', '#2aa0a0', '#d04a8a', '#5a8a3a', '#a0522d', '#4a5ad0', '#e07a2a', '#7a7a8a', '#c03a3a', '#2a6a9a', '#9acd32']
EXTRA_PANTS = ['#2a2f45', '#3a5a9a', '#4a4a52', '#2a2a2a', '#6a5a4a']
EXTRA_HAIR = [None, None, ('cap', '#1a3a8a'), ('cap', '#8a1a1a'), ('long', '#3a2416'), ('long', '#e0b050'), ('bun', '#5a3a22'), ('long', '#1a1410'), ('tufts', '#2a1a12')]
extras = []
for i in range(44):
    hc = EXTRA_HAIR[i % len(EXTRA_HAIR)]
    kw = {}
    if hc and hc[0] == 'cap':
        kw['cap'] = hc[1]
    elif hc:
        kw['hair'] = hc[0]; kw['hair_color'] = hc[1]; kw['girl'] = hc[0] in ('long', 'bun')
    e = char(f'fig{i}', EXTRA_TOPS[i % len(EXTRA_TOPS)], EXTRA_PANTS[(i * 3) % len(EXTRA_PANTS)], tall=random.uniform(0.95, 1.1),
             coat=(i % 4 == 1), blush=(i % 3 == 0), jacket=(i % 4 == 3), strings=('#f4f4f4' if i % 4 == 2 else None),
             scarf=(['#e8d8b0', '#c03a5a', '#3a6ac0', '#f0c030'][i % 4] if i % 5 == 1 else None), **kw)
    extras.append(e)

tick('figurants')
# ================================================================ MISE EN SCÈNE (t = secondes depuis 177,0)
SEAT = (0.0, -0.64)       # place au tabouret (assis face au piano, regarde +y)
FACE_PIANO = math.pi
def sit_at_piano(c, f):
    place(c, f, SEAT[0], SEAT[1] + 0.06, FACE_PIANO, z=0.0)
    pose(c, f, 'sit')

# --- Gus : assis et joue jusqu'à 8,2 s, se lève, serre la main, puis debout bras croisés à gauche du piano
sit_at_piano(gus, 1)
play_piano(gus, 0.0, 6.8, fast=1.0)
pose(gus, F(7.1), 'sit')
for t in (0.0, 1.2, 2.4, 3.6, 4.8, 6.0):
    head(gus, F(t), 0.1, -0.95); head(gus, F(t + 0.6), -0.1, -0.8)
head(gus, F(6.8), 0.0, -0.8); head(gus, F(7.1), 0.0, 0.0)
GUS_STAND = (-0.05, -1.15)
HERO_STAND = (0.72, -1.38)
G2H = face_to(*GUS_STAND, *HERO_STAND)
place(gus, F(6.85), SEAT[0], SEAT[1] + 0.06, FACE_PIANO)
place(gus, F(7.2), SEAT[0], SEAT[1] + 0.06, 0.65)
H2G = face_to(*HERO_STAND, *GUS_STAND)
place(gus, F(8.3), SEAT[0], SEAT[1] + 0.06, 0.65)
pose(gus, F(8.3), 'sit')
place(gus, F(8.45), *GUS_STAND, G2H)
pose(gus, F(8.45), 'stand')
head(gus, F(8.4), 0.0, 0.0)
pose(gus, F(10.3), 'stand')
pose(gus, F(10.55), 'shake_l')
pose(gus, F(11.6), 'shake_l')
place(gus, F(11.6), *GUS_STAND, G2H)
GUS_SIDE = (-1.05, -0.85)
G2P = face_to(*GUS_SIDE, -0.2, -2.6)
walk(gus, 11.75, 12.5, GUS_STAND, GUS_SIDE)
place(gus, F(12.55), *GUS_SIDE, G2P); pose(gus, F(12.55), 'stand')
pose(gus, F(23.6), 'stand'); pose(gus, F(24.3), 'cross')
place(gus, F(24.3), *GUS_SIDE, G2P)
head(gus, F(24.3), 0.05, 0.0); head(gus, F(26.0), 0.12, 0.15)
expr(gus, [(0, 'sing'), (6.0, 'wince'), (6.8, 'neutral'), (7.0, 'proud')] + brows_tl(8.48, 10.29, 'smug', 'talkup')[1:] +
     [(10.4, 'worried'), (11.7, 'neutral'), (17.0, 'shock'), (20.0, 'worried'), (24.2, 'angry')] + brows_tl(25.6, 27.15, 'angry', 'annoyed')[1:])
fx_tl(gus, [(0, 'none'), (6.0, 'sweat'), (6.8, 'none'), (7.0, 'sparkle'), (8.4, 'none'), (17.0, 'sweat'), (21.6, 'none'), (24.2, 'vein')])
mouth_tl(gus, [(0, 'o'), (4.4, 'oo'), (5.0, 'o'), (5.4, 'oo'), (6.4, 'o'), (6.8, 'flat'), (7.0, 'smirk')] +
         talking(8.48, 10.29, 'talk', 'smirk') + [(11.7, 'smile'), (17.0, 'o'), (20.0, 'flat')] +
         talking(24.21, 27.15, 'talk', 'frown'))

# --- héros : entre par la droite, demande, serre la main, s'assoit et joue
place(hero, 1, 4.5, -5.0, 0)
head(hero, 1, 0.0, 0.0); head(hero, F(12.2), 0.0, 0.0)
walk(hero, 5.0, 6.7, (3.0, -3.4), HERO_STAND)
place(hero, F(6.75), *HERO_STAND, H2G); pose(hero, F(6.75), 'stand')
pose(hero, F(7.3), 'shake'); pose(hero, F(11.6), 'shake')
place(hero, F(11.6), *HERO_STAND, H2G)
place(hero, F(12.2), SEAT[0], SEAT[1] + 0.06, FACE_PIANO); pose(hero, F(12.2), 'sit')
play_piano(hero, 12.25, DUR, fast=1.5)
for t in [12.3 + 0.6 * k for k in range(25)]:
    head(hero, F(t), 0.1, -0.85 + 0.12 * math.sin(t * 3)); head(hero, F(t + 0.3), -0.08, -0.85 - 0.12 * math.sin(t * 3))
expr(hero, [(0, 'neutral'), (6.7, 'happy')] + brows_tl(6.85, 8.32, 'neutral', 'talkup')[1:] + [(8.4, 'neutral'), (10.4, 'wide'), (12.6, 'focus'), (14.3, 'sing'), (16.2, 'happy'), (17.4, 'sing'), (22.0, 'happy'), (24.2, 'sing')])
mouth_tl(hero, [(0, 'smile')] + talking(6.8, 8.32, 'talk', 'smile') + [(10.4, 'o'), (12.6, 'flat'), (14.4, 'o'), (15.0, 'oo'), (15.4, 'o'), (15.8, 'oo'),
                                                                 (16.2, 'grin'), (17.4, 'o'), (18.6, 'oo'), (19.6, 'o'), (21.0, 'oo'), (22.0, 'grin'), (24.2, 'o')])
fx_tl(hero, [(0, 'none'), (16.2, 'sparkle'), (17.4, 'none'), (22.0, 'sparkle'), (24.2, 'none')])

# --- Bastien : à droite, sort son téléphone
BAS = (1.85, -2.5)
place(bastien, 1, 6.0, -12.0, 0)
place(bastien, F(9.0), 6.0, -12.0, 0)
walk(bastien, 10.0, 13.5, (4.5, -6.0), BAS)
place(bastien, F(13.6), *BAS, face_to(BAS[0], BAS[1], 0.0, -0.4)); pose(bastien, F(13.6), 'stand')
pose(bastien, F(16.0), 'stand'); pose(bastien, F(16.7), 'phone')
expr(bastien, [(0, 'neutral'), (16.0, 'wide')] + brows_tl(16.15, 17.32, 'wide', 'talkup')[1:] + [(17.4, 'happy')])
mouth_tl(bastien, [(0, 'smile')] + talking(16.1, 17.32, 'talk', 'grin'))

# --- gestes en parlant (bras libre qui accompagne la phrase, comme TOI)
def gesture(c, side, t0, t1, rest):
    a = _arms(0.75, 0.35, 0.25, 0.75, 0.35, 0.25)[side]
    b = _arms(0.45, 0.7, -0.1, 0.45, 0.7, -0.1)[side]
    k = 0
    t = t0
    key_rot(c['arms'][side], F(t0) - 3, rest[side])
    while t < t1:
        key_rot(c['arms'][side], F(t), a if k % 2 == 0 else b); k += 1
        t += 0.45 + 0.15 * (k % 3)
    key_rot(c['arms'][side], F(t1) + 6, rest[side])
gesture(hero, -1, 6.9, 8.3, POSE['shake']['arm'])
gesture(gus, 1, 8.55, 10.2, POSE['stand']['arm'])
gesture(gus, -1, 8.8, 10.0, POSE['stand']['arm'])
gesture(bastien, -1, 16.2, 17.3, POSE['phone']['arm'])
# Gus bras croisés qui parle : la tête dit « non » sur « je déteste ça »
for k, t in enumerate([25.9 + 0.22 * i for i in range(6)]):
    head(gus, F(t), 0.08, 0.15 + (0.18 if k % 2 == 0 else -0.18))
head(gus, F(27.3), 0.1, 0.15)

# --- figurants : passants dans le hall au début, puis 3, puis 40 autour du piano
CENTER = (0.0, -1.3)
_TAKEN = [(-2.3, -2.4), (-0.6, -3.5), (0.0, -0.58), (-1.05, -0.85), (-1.05, -1.4), (-0.9, -2.6), (-0.8, -2.05), (-1.3, -2.2), (-0.5, -2.6), (-1.4, -2.9), (-0.4, -3.1), (-1.0, -3.3), HERO_STAND, (1.85, -2.5), (-1.6, -2.6), (-0.6, -3.2), (0.9, -3.4)]
_rng = random.Random(11)
def ring_pos(i, n, r0, r1, a0=-1.75, a1=1.75):
    """Place libre dans un demi-cercle irrégulier devant le piano (au moins 0,62 m entre deux personnes)."""
    for _ in range(400):
        a = _rng.uniform(a0, a1); r = _rng.uniform(r0, r1)
        p = (CENTER[0] + r * math.sin(a), CENTER[1] - r * math.cos(a) + 0.3)
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.62 ** 2 for q in _TAKEN):
            _TAKEN.append(p); return p
    p = (CENTER[0] + r1 * math.sin(a), CENTER[1] - r1 * math.cos(a)); _TAKEN.append(p); return p

for i, e in enumerate(extras):
    # passants qui traversent le hall (0 - 17 s), certains à vive allure
    y = -3.5 - (i % 11) * 1.5
    x0 = -8.5 if i % 2 else 8.5
    x1 = -x0
    sp = random.uniform(0.9, 1.4)
    if i < 3:
        # les 3 premiers voyageurs s'arrêtent à 17,6 s
        start = 13.4 + i * 0.4
        tgt = [(-2.3, -2.4), (-0.6, -3.5), (0.9, -3.4)][i]
        place(e, 1, -8 + i, -9 - i, 0)
        walk(e, start, 18.6 + i * 0.2, (-6.5 + i * 1.5, -8.5 - i), tgt)
        place(e, F(18.7 + i * 0.2), *tgt, face_to(*tgt, 0, -0.4)); pose(e, F(18.7 + i * 0.2), 'stand')
        expr(e, [(0, 'neutral'), (18.8, 'shock'), (21.0, 'happy')])
        mouth_tl(e, [(0, 'flat'), (18.8, 'o'), (21.0, 'grin')])
    else:
        t_cross = random.uniform(0.0, 4.0)
        place(e, 1, x0, y, 0)
        if i == 5:
            continue
        end = (x0 + (x1 - x0) * 0.85, y + random.uniform(-2, 2))
        walk(e, t_cross, t_cross + 22.0 / (2.3 * sp), (x0, y), end)
        place(e, F(19.4), *end, face_to(x0, y, *end)); pose(e, F(19.4), 'stand')
        # puis rejoignent la foule (40) : ils sont posés autour du piano dès 19,4 s
        tgt = ring_pos(i, len(extras), 1.9, 4.6)
        place(e, F(19.5), *tgt, face_to(*tgt, 0, -0.4) + _rng.uniform(-0.3, 0.3)); pose(e, F(19.5), 'stand')
        expr(e, [(0, 'neutral'), (19.5, random.choice(['wide', 'shock', 'happy', 'happy', 'sing', 'proud']))])
        mouth_tl(e, [(0, 'flat'), (19.5, random.choice(['o', 'grin', 'smile', 'open']))])
        if i % 5 == 0:
            pose(e, F(20.0), 'wave'); pose(e, F(20.6), 'stand'); pose(e, F(21.2), 'wave')
        if i % 7 == 3:
            pose(e, F(20.0), 'phone')
# passante qui se bouche les oreilles au « Faux » (6,0 s) : figurant 5 posé près du piano
gag = extras[5]
place(gag, F(5.2), -1.9, -2.2, face_to(-1.9, -2.2, 0, -0.4)); pose(gag, F(5.2), 'stand')
pose(gag, F(5.9), 'ears'); pose(gag, F(7.0), 'ears')
expr(gag, [(0, 'neutral'), (5.9, 'wince'), (7.0, 'neutral'), (19.5, 'happy')])
place(gag, 1, -1.9, -2.2, face_to(-1.9, -2.2, 0, -0.4)); pose(gag, 1, 'stand')
place(gag, F(7.1), -1.9, -2.2, face_to(-1.9, -2.2, 0, -0.4)); place(gag, F(7.2), 12, -14, 0)
place(gag, F(19.4), 12, -14, 0)
tg = ring_pos(5, 44, 1.9, 4.6); place(gag, F(19.5), *tg, face_to(*tg, 0, -0.4))
mouth_tl(gag, [(0, 'flat'), (5.9, 'frown'), (7.0, 'flat'), (19.5, 'grin')])

# --- le train part vide à 22,0 s (après « Troisième : le train pour Lyon part vide »)
key_loc(train, F(21.6), (0, 0, 0)); key_loc(train, F(21.9), (0, 0, 0)); key_loc(train, F(26.0), (0, 45, 0))
for fc in _fcurves(train):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN'
show_timeline({'a': board, 'b': board_b}, [(0, 'a'), (22.4, 'b')])

# (les notes de musique sont ajoutées au montage, en 2D, toujours face à la caméra : scripts/blender/montage_gare.py)

# --- éclat doré de la copie du talent (poignée de main, 10,4 - 11,6 s)
glow_m = mat_basic('copie', (1, 0.85, 0.3, 1), emit=(1.0, 0.8, 0.25, 1), emit_str=5.0, alpha=0.9)
ring = torus('eclat', 0.12, 0.012, (-0.1, -1.08, 0.72), glow_m); ring.rotation_euler = (math.pi / 2, 0, 0.8)
for t, s_ in [(10.35, 0.01), (10.5, 0.6), (11.0, 1.1), (11.55, 1.6), (11.62, 0.01)]:
    ring.scale = (s_,) * 3; ring.keyframe_insert('scale', frame=F(t))
bpy.ops.object.light_add(type='POINT', location=(-0.1, -1.25, 0.85)); gl = bpy.context.active_object
gl.data.color = (1.0, 0.8, 0.3)
for t, e_ in [(10.3, 0), (10.6, 120), (11.4, 60), (11.62, 0)]:
    gl.data.energy = e_; gl.data.keyframe_insert('energy', frame=F(t))

# ================================================================ CAMÉRAS (un plan = une caméra, coupes sur la voix)
SHOTS = []
def shot(t0, t1, p0, p1, look0, look1=None, lens=35, focus=None, fstop=2.8):
    cam_d = bpy.data.cameras.new(f'cam{len(SHOTS)}'); cam_d.lens = lens
    cam_d.sensor_width = 36
    cam = bpy.data.objects.new(f'cam{len(SHOTS)}', cam_d); link(cam)
    tgt = bpy.data.objects.new(f'vise{len(SHOTS)}', None); link(tgt)
    for t, p, lk in ((t0, p0, look0), (t1, p1, look1 or look0)):
        key_loc(cam, F(t), p); key_loc(tgt, F(t), lk)
    for o in (cam, tgt):
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = focus or tgt; cam_d.dof.aperture_fstop = fstop
    m = sc.timeline_markers.new(f'p{len(SHOTS)}', frame=F(t0)); m.camera = cam
    SHOTS.append((t0, t1, cam))
    return cam

def ff(head, theta, yaw_deg, dist, dz=0.05, look_dz=-0.05):
    """Caméra face à un visage : theta = direction du regard du perso, yaw = décalage (°), dist = recul (m)."""
    a = theta + math.radians(yaw_deg)
    return (head[0] + dist * math.sin(a), head[1] - dist * math.cos(a), head[2] + dz), (head[0], head[1], head[2] + look_dz)

def hz(c):
    return 0.92 * c['s'] + c['hr'] * 0.92

GUS_SEAT_H = (SEAT[0], SEAT[1] + 0.06, hz(gus))
HERO_SEAT_H = (SEAT[0], SEAT[1] + 0.06, hz(hero))
GUS_ST_H = (GUS_STAND[0], GUS_STAND[1], hz(gus))
HERO_ST_H = (HERO_STAND[0], HERO_STAND[1], hz(hero))
BAS_H = (BAS[0], BAS[1], hz(bastien))
B_TH = face_to(BAS[0], BAS[1], 0.0, -0.4)
# mains qui se serrent (position réelle des gants à 11 s)
sc.frame_set(F(11.0))
hl = gus['hands'][-1].matrix_world.translation.copy(); hr_ = hero['hands'][1].matrix_world.translation.copy()
SHAKE = (hl + hr_) / 2
print('[gare] mains', tuple(round(x, 2) for x in hl), tuple(round(x, 2) for x in hr_), 'écart', round((hl - hr_).length, 2))
ring.location = SHAKE; gl.location = SHAKE + Vector((0, -0.15, 0.1))

# 1  « 17 h, gare centrale. » : grand plan du hall, la caméra descend vers le piano
shot(0.0, 2.3, (5.5, -16.0, 6.0), (3.6, -10.0, 3.2), (0.0, 2.0, 3.0), (0.0, -0.5, 1.2), lens=22, fstop=8)
# 2  « Monsieur Gus joue du piano ici depuis vingt ans. » 3/4 côté clavier, Gus + mains
c0, l0 = ff(GUS_SEAT_H, math.pi, -74, 2.6, dz=0.4); c1, l1 = ff(GUS_SEAT_H, math.pi, -70, 2.3, dz=0.35)
shot(2.3, 4.3, c0, c1, (l0[0], l0[1], 1.0), (l1[0], l1[1], 1.02), lens=32)
# 3  « Et il fredonne. » gros plan
c0, l0 = ff(GUS_SEAT_H, math.pi, -70, 1.75, dz=0.25); c1, _ = ff(GUS_SEAT_H, math.pi, -68, 1.6, dz=0.25)
shot(4.3, 5.4, c0, c1, l0, lens=32)
# 4  « Fort. » très gros plan (coup de zoom)
c0, l0 = ff(GUS_SEAT_H, math.pi, -66, 1.35, dz=0.18, look_dz=0.0); c1, _ = ff(GUS_SEAT_H, math.pi, -64, 1.2, dz=0.15)
shot(5.4, 6.0, c0, c1, l0, lens=34)
# 5  « Faux. » la passante se bouche les oreilles
GAG_H = (-1.9, -2.2, hz(gag)); GAG_TH = face_to(-1.9, -2.2, 0, -0.4)
c0, l0 = ff(GAG_H, GAG_TH, 15, 2.0, dz=0.05, look_dz=-0.15); c1, _ = ff(GAG_H, GAG_TH, 12, 1.8)
shot(6.0, 6.8, c0, c1, l0, lens=32)
# 6  héros : « Monsieur, je peux vous serrer la main ? » plan à deux, Gus tourné sur le tabouret
mid = ((SEAT[0] + HERO_STAND[0]) / 2, (SEAT[1] + HERO_STAND[1]) / 2)
d_ = Vector((HERO_STAND[0] - SEAT[0], HERO_STAND[1] - SEAT[1], 0)).normalized(); perp = Vector((-d_.y, d_.x, 0))
if perp.y > 0:
    perp = -perp
def cheat(c, pos, t0, t1, cam, amount=0.6):
    """Tourne la tête du perso vers la caméra le temps du plan (côté qui montre le visage)."""
    sc.frame_set(F(t0)); th = c['root'].rotation_euler.z
    v = Vector((cam[0] - pos[0], cam[1] - pos[1]))
    best = max((-amount, amount), key=lambda r: (Vector((math.sin(th + r), -math.cos(th + r))) @ v))
    n = c['neck']
    for f, r in ((F(t0) - 1, None), (F(t0), best), (F(t1) - 1, best), (F(t1), None)):
        sc.frame_set(f); e = n.rotation_euler.copy()
        if r is not None:
            e.z = r
        n.rotation_euler = e; n.keyframe_insert('rotation_euler', frame=f)

def two_shot(t0, t1, a_pos, a_h, b_pos, b_h, favor=0.0, dist=2.3, lens=30):
    """Plan serré à 2 visages : caméra sur le côté ouvert du couple, légèrement vers celui qu'on favorise (favor -1..1)."""
    m = Vector(((a_pos[0] + b_pos[0]) / 2, (a_pos[1] + b_pos[1]) / 2, 0))
    ax = Vector((b_pos[0] - a_pos[0], b_pos[1] - a_pos[1], 0)).normalized()
    pp = Vector((-ax.y, ax.x, 0))
    if pp.y > 0:
        pp = -pp
    d = (pp + ax * (0.35 * favor)).normalized()
    hz_ = (a_h + b_h) / 2
    c0 = tuple(m + d * dist + Vector((0, 0, hz_ + 0.05))); c1 = tuple(m + d * (dist - 0.2) + Vector((0, 0, hz_ + 0.03)))
    look = tuple(m + Vector((0, 0, hz_ - 0.12)))
    shot(t0, t1, c0, c1, look, lens=lens)
    return c0

cam6 = two_shot(6.8, 8.4, SEAT, GUS_SEAT_H[2] - 0.35, HERO_STAND, HERO_ST_H[2], favor=0.5, dist=2.4)
cheat(hero, HERO_STAND, 6.8, 8.4, cam6, 0.55)
# 7  Gus debout : « Tant que tu ne me demandes pas d'argent, petit. » (amorce du héros)
cam7 = two_shot(8.4, 10.4, GUS_STAND, GUS_ST_H[2], HERO_STAND, HERO_ST_H[2], favor=-0.5, dist=2.2)
cheat(gus, GUS_STAND, 8.4, 10.4, cam7, 0.5); cheat(hero, HERO_STAND, 8.4, 10.4, cam7, 0.35)
# 8  « Trois secondes. » insert des mains + éclat doré
dirh = Vector((perp.x, perp.y, 0))
shot(10.4, 11.6, tuple(SHAKE + dirh * 1.15 + Vector((0, 0, 0.45))), tuple(SHAKE + dirh * 0.95 + Vector((0, 0, 0.38))), tuple(SHAKE), lens=40, fstop=2.8)
ring.rotation_euler = (math.radians(70), 0, math.atan2(dirh.x, -dirh.y))
# 9  « Tu t'assois. »
c0, l0 = ff((0.0, -0.58, 0.95), math.pi, -72, 3.3, dz=0.55); c1, _ = ff((0.0, -0.58, 0.95), math.pi, -68, 3.0, dz=0.5)
shot(11.6, 12.7, c0, c1, (0.0, -0.75, 0.95), lens=30)
# 10 « Tes doigts partent tout seuls. » le clavier vu d'au-dessus de l'épaule droite
shot(12.7, 14.4, (0.95, -0.55, 1.35), (0.85, -0.7, 1.4), (0.2, -0.2, 0.8), (-0.15, -0.2, 0.8), lens=30, fstop=2.5)
# 11 « Et tu fredonnes. Faux. Comme lui. » gros plan du héros
c0, l0 = ff(HERO_SEAT_H, math.pi, -70, 1.8, dz=0.25); c1, _ = ff(HERO_SEAT_H, math.pi, -66, 1.55, dz=0.22)
shot(14.4, 16.1, c0, c1, l0, lens=32)
# 12 Bastien : « Attends, je lance la vidéo. »
c0, l0 = ff(BAS_H, B_TH, 22, 2.3, look_dz=-0.12); c1, _ = ff(BAS_H, B_TH, 18, 2.1)
shot(16.1, 17.4, c0, c1, l0, lens=32)
# 13 « Premier morceau : trois voyageurs s'arrêtent. » (vu depuis le piano)
shot(17.4, 19.6, (-3.0, 0.3, 2.3), (-2.7, 0.1, 2.2), (0.0, -2.8, 0.9), lens=28)
# 14 « Deuxième : quarante. » grand angle en plongée
shot(19.6, 21.6, (4.6, -7.8, 5.2), (3.8, -7.0, 4.7), (0.0, -1.6, 0.6), lens=24, fstop=8)
# 15 « Troisième : le train pour Lyon part vide. » derrière la foule, vers les quais
shot(21.6, 24.2, (3.4, -7.5, 2.1), (3.0, -6.9, 2.3), (3.0, 10.0, 2.6), (3.2, 12.0, 3.0), lens=26, fstop=8)
# 16 Gus : « Il joue comme moi. En plus jeune. Je déteste ça. » bras croisés
GUS_SD_H = (GUS_SIDE[0], GUS_SIDE[1], hz(gus))
c0, l0 = ff(GUS_SD_H, G2P, -22, 2.3, look_dz=-0.15); c1, _ = ff(GUS_SD_H, G2P, -18, 1.9)
shot(24.2, DUR + 0.1, c0, c1, l0, lens=32)
sc.camera = SHOTS[0][2]

# personne n'est figé : respiration (le buste gonfle) pour tous, regard qui vagabonde pour les figurants
_rl = random.Random(5)
for c in CHARS.values():
    ph = _rl.uniform(0, 6.28); per = _rl.uniform(2.6, 3.6)
    t = 0.0
    while t < DUR + 0.5:
        v = math.sin(ph + 2 * math.pi * t / per)
        c['body'].scale = (1 + 0.008 * v, 1 + 0.008 * v, 1 + 0.018 * v); c['body'].keyframe_insert('scale', frame=F(t))
        t += per / 4
    if c in extras:
        n = c['neck']; t = _rl.uniform(0, 1.5)
        while t < DUR:
            n.rotation_euler = (_rl.uniform(-0.06, 0.08), 0, _rl.uniform(-0.25, 0.25)); n.keyframe_insert('rotation_euler', frame=F(t))
            t += _rl.uniform(1.2, 2.4)

# règle générale : aucun figurant à moins de 2 m de la caméra (il boucherait le plan) ; on l'écarte le temps du plan
for t0, t1, cam in SHOTS:
    if t0 < 19.5:
        continue        # avant 19,5 s les figurants marchent : on ne touche pas à leurs clés
    sc.frame_set(F((t0 + t1) / 2))
    cp = cam.matrix_world.translation.copy()
    for e in extras:
        p_ = e['root'].matrix_world.translation.copy()
        if math.hypot(p_.x - cp.x, p_.y - cp.y) < 2.0:
            print('[gare] figurant écarté', e['root'].name, 'plan', t0)
            key_loc(e['root'], F(t0) - 1, tuple(p_)); key_loc(e['root'], F(t1), tuple(p_))
            key_loc(e['root'], F(t0), (9.2, -21.0, 0)); key_loc(e['root'], F(t1) - 1, (9.2, -21.0, 0))

with open(os.path.join(A.out, 'plans.json'), 'w') as fh:
    json.dump([[a, b] for a, b, _ in SHOTS], fh)

if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=A.blend)

tick('animation + caméras')
# ================================================================ RENDU
def render_frame(f, path):
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    tick(f'image {f}')

if A.still:
    for t in [float(x) for x in A.still.split(',')]:
        render_frame(F(t), os.path.join(A.out, f'still_{t:05.2f}.jpg'))
else:
    a, b = [int(x) for x in A.frames.split('-')]
    os.makedirs(os.path.join(A.out, 'frames'), exist_ok=True)
    for f in range(a, b + 1):
        p = os.path.join(A.out, 'frames', f'{f:04d}.jpg')
        if os.path.exists(p):
            continue
        render_frame(f, p)
