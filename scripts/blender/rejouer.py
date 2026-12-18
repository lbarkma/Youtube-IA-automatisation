"""Rejoue dans Blender (Cycles) une longue mise en scène par le moteur 3D, sans rien faire à la main.

Le moteur (etsi/anim3d, toutes ses règles de mise en scène et de caméra) écrit par export_blender.js :
  scene.json (une entrée par image : caméra, persos, objets, éléments du décor cachés), sets/<décor>.glb, props/p<plan>.glb.
Ici on refait la même image en « vrai » 3D, style TOI : décor du moteur éclairé par Cycles, persos toi_lib (tête blanche,
contour encre, visages dessinés), bras tirés des mains du moteur, tête tournée vers la caméra, expressions et bouche
du moteur (bouche calée sur la voix).

Usage :
  python scripts/blender/rejouer.py --scene <dossier export> --ph <Poly Haven> --out <dossier>
         [--frames 1-N] [--res 1280x720] [--samples 4] [--still t1,t2] [--blend f.blend]
"""
import argparse, math, os, sys, json, random
import bpy
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toi_lib as L  # noqa: E402
from toi_lib import char, hexc, mat_flat, POSE, _fcurves  # noqa: E402,F401

ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True)
ap.add_argument('--ph', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--frames', default='')
ap.add_argument('--res', default='1280x720')
ap.add_argument('--samples', type=int, default=4)
ap.add_argument('--still', default='')
ap.add_argument('--blend', default='')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
import time as _time
_T0 = _time.time()
def tick(msg):
    print(f'[rejouer] {_time.time() - _T0:7.1f}s {msg}', flush=True)

S = json.load(open(os.path.join(A.scene, 'scene.json')))
FPS = S['fps']
FR = S['frames']
# longue entière (des milliers d'images) : chaque machine ne charge que SES images (+ 1 s avant pour la marche, les
# yeux…), et seulement les décors / objets des plans qu'elles montrent. Les numéros d'image restent ceux de la longue.
OFF = 0
if A.frames and not A.still:
    _a, _b = [int(x) for x in A.frames.split('-')]
    OFF = max(0, _a - 1 - FPS)
    FR = FR[OFF:_b]
    _used = {fr.get('shot') for fr in FR}
    S['shots'] = [sh for sh in S['shots'] if sh.get('i') in _used]
NF = len(FR)
L.init(A.ph, A.out, FPS)
ROLES = S.get('roles', {})

# ---------------------------------------------------------------- repères : moteur (y en haut) → Blender (z en haut)
def P(v):
    return Vector((v[0], -v[2], v[1]))
Q_UP = Quaternion((1, 0, 0), math.pi / 2)
def Qcam(q):          # three (x, y, z, w) → Blender, même convention de caméra (regarde -Z local, haut +Y local)
    return Q_UP @ Quaternion((q[3], q[0], q[1], q[2]))

# ---------------------------------------------------------------- clés posées d'un coup (une valeur par image)
def keys(o, path, index, vals, interp='CONSTANT'):
    """vals = [(image, valeur)] ; courbe créée directement (rapide : des milliers de clés)."""
    if not vals:
        return
    if not o.animation_data:
        o.animation_data_create()
    if not o.animation_data.action:
        o.animation_data.action = bpy.data.actions.new(o.name + '_a')
    fc = o.animation_data.action.fcurve_ensure_for_datablock(o, path, index=index) if index >= 0 else o.animation_data.action.fcurve_ensure_for_datablock(o, path)
    n0 = len(fc.keyframe_points)
    fc.keyframe_points.add(len(vals))
    co = []
    for f, v in vals:
        co += [f, float(v)]
    kp = fc.keyframe_points
    flat = [0.0] * (2 * len(kp)); kp.foreach_get('co', flat)
    flat[2 * n0:] = co
    kp.foreach_set('co', flat)
    it = {'CONSTANT': 0, 'LINEAR': 1, 'BEZIER': 2}[interp]
    kp.foreach_set('interpolation', [it] * len(kp))
    fc.update()

def changes(seq):
    """[(f, v)…] → seulement les images où la valeur change (moins de clés)."""
    out, prev = [], object()
    for f, v in seq:
        if v != prev:
            out.append((f, v)); prev = v
    return out

# ---------------------------------------------------------------- rendu
sc = bpy.context.scene
for _o in list(bpy.data.objects):      # scène de départ de Blender (cube, lampe, caméra)
    bpy.data.objects.remove(_o, do_unlink=True)
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = A.samples
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
w, h = [int(x) for x in A.res.split('x')]
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.fps = FPS
sc.frame_start, sc.frame_end = OFF + 1, OFF + NF
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print('colormgmt', e)
sc.view_settings.exposure = float(os.environ.get("REJOUER_EXPO", "0.55"))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93

# --- lumière : ciel HDRI + soleil chaud (même réglage que la gare, validé par Bryan)
world = bpy.data.worlds.new('w'); sc.world = world
wn = world.node_tree
env = wn.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(f'{A.ph}/hdri/kloofendal_43d_clear_puresky.hdr')
bg = wn.nodes['Background']; bg.inputs['Strength'].default_value = 0.9
wn.links.new(env.outputs['Color'], bg.inputs['Color'])
sun_d = bpy.data.lights.new('soleil', 'SUN'); sun_d.energy = 5.5; sun_d.angle = math.radians(1.5); sun_d.color = (1.0, 0.86, 0.68)
sun = bpy.data.objects.new('soleil', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
bpy.context.view_layer.update()
L.set_sun(sun.matrix_world.to_3x3() @ Vector((0, 0, 1)))

# ---------------------------------------------------------------- décors et objets du moteur (.glb)
def import_glb(path):
    before = set(bpy.data.objects); mats0 = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=path)
    # matières du moteur sans réglage métal (toon, lambert) : le .glb les marque « métal 1 », qui sort noir dans Cycles
    for m in set(bpy.data.materials) - mats0:
        bs = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if bs and bs.inputs['Metallic'].default_value > 0.99 and not bs.inputs['Metallic'].is_linked:
            bs.inputs['Metallic'].default_value = 0.0
    return [o for o in bpy.data.objects if o not in before]

BID = {}        # identifiant moteur (userData.bid) → objet Blender
FAR = (0.0, 0.0, -500.0)
sets = {}
for sh in S['shots']:
    st = sh.get('set')
    if st and st not in sets and os.path.exists(os.path.join(A.scene, 'sets', st + '.glb')):
        objs = import_glb(os.path.join(A.scene, 'sets', st + '.glb'))
        root = bpy.data.objects.new('decor_' + st, None); sc.collection.objects.link(root)
        for o in objs:
            if o.parent is None:
                o.parent = root
            b = o.get('bid')
            if b:
                BID[b] = o
        sets[st] = root
        # lumière d'intérieur, comme le moteur (lumière d'ambiance) : les grands éléments hauts (plafond, toit, murs) restent
        # visibles mais ne bloquent ni le soleil ni le ciel ; meubles et persos gardent leurs ombres au sol.
        bpy.context.view_layer.update()
        n_open = 0
        for o in objs:
            if o.type != 'MESH':
                continue
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            zmax = max(v.z for v in bb); size = max((max(v[k] for v in bb) - min(v[k] for v in bb)) for k in range(3))
            if zmax > 2.6 and size > 2.0:
                o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; n_open += 1
        tick(f'décor {st} : {n_open} grands éléments sans ombre (plafond, murs)')
        tick(f'décor {st} : {len(objs)} objets')
props = {}
for sh in S['shots']:
    if sh.get('props'):
        objs = import_glb(os.path.join(A.scene, 'props', sh['props']))
        for o in objs:      # chaque morceau est placé en coordonnées monde image par image (export) : plus de parent
            b = o.get('bid')
            if b:
                BID[b] = o
                props.setdefault(sh['i'], {})[b] = o
        for o in objs:
            if o.parent is not None:
                mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        # objets du plan en style dessin TOI (2 tons + contour) quand ils sont d'une couleur unie (bras d'un insert, tasse…)
        for o in objs:
            if o.type != 'MESH' or not o.data.materials:
                continue
            new = []
            for m in o.data.materials:
                bs = m.node_tree.nodes.get('Principled BSDF') if m and m.node_tree else None
                if bs and not bs.inputs['Base Color'].is_linked and bs.inputs['Alpha'].default_value > 0.99:
                    new.append(mat_flat('obj_' + m.name, tuple(bs.inputs['Base Color'].default_value), emit=0.4))
                else:
                    new.append(m)
            for k, m in enumerate(new):
                o.data.materials[k] = m
tick(f'objets des plans : {sum(len(v) for v in props.values())}')

def F(i):
    return OFF + i + 1

# décor : un seul décor visible à la fois (celui du plan) ; éléments cachés par le moteur (meuble devant l'objectif…)
for st, root in sets.items():
    keys(root, 'location', 2, changes([(F(i), 0.0 if fr.get('set') == st else -500.0) for i, fr in enumerate(FR)]))
hid_by = {}
for i, fr in enumerate(FR):
    for b in fr.get('hide', []):
        hid_by.setdefault(b, set()).add(i)
for b, idx in hid_by.items():
    o = BID.get(b)
    if o is None:
        continue
    keys(o, 'hide_render', 0, changes([(F(i), 1.0 if i in idx else 0.0) for i in range(NF)]))

# objets du plan : place image par image (moteur), loin le reste du temps
for si, objs in props.items():
    for b, o in objs.items():
        o.rotation_mode = 'QUATERNION'
        loc = {0: [], 1: [], 2: []}; rot = {0: [], 1: [], 2: [], 3: []}; scl = {0: [], 1: [], 2: []}
        for i, fr in enumerate(FR):
            pr = next((p for p in fr.get('props', []) if p['id'] == b), None) if fr['shot'] == si else None
            if pr and pr['vis']:
                p = P(pr['p']); q = Q_UP @ Quaternion((pr['q'][3], pr['q'][0], pr['q'][1], pr['q'][2])) @ Q_UP.inverted()
                s_ = (pr['s'][0], pr['s'][2], pr['s'][1])
            else:
                p = Vector(FAR); q = Quaternion(); s_ = (1, 1, 1)
            for k in range(3):
                loc[k].append((F(i), p[k])); scl[k].append((F(i), s_[k]))
            for k in range(4):
                rot[k].append((F(i), q[k]))
        for k in range(3):
            keys(o, 'location', k, changes(loc[k])); keys(o, 'scale', k, changes(scl[k]))
        for k in range(4):
            keys(o, 'rotation_quaternion', k, changes(rot[k]))
# éléments du moteur qui ne sont pas des objets (ombre seule, lueur, transparent) : enlevés ; coques de contour : encre TOI
for g in S.get('ghosts', []):
    o = BID.get(g[0])
    if o is None or o.type != 'MESH':
        continue
    if g[1] == 'ink':      # coque de contour du moteur : on la retire et on met le contour toi_lib à l'objet qu'elle entoure
        o.hide_render = True
        bpy.context.view_layer.update()
        best = min((x for x in BID.values() if x.type == 'MESH' and x is not o and x.get('bid', '')[:1] == o.get('bid', '')[:1]),
                   key=lambda x: (x.matrix_world.translation - o.matrix_world.translation).length + abs(x.dimensions.length - o.dimensions.length), default=None)
        if best is not None and (best.matrix_world.translation - o.matrix_world.translation).length < 0.02 and not best.modifiers.get('ol'):
            L.outline(best, max(0.004, min(0.012, (o.dimensions.length - best.dimensions.length) / 2 or 0.008)))
    else:
        o.hide_render = True
tick('décors et objets animés')

# ---------------------------------------------------------------- persos
TOP = {'hoodie': 'hoodie', 'jacket': 'jacket', 'coat': 'coat'}
def outfit(c):
    """Tenue Blender d'un perso du moteur : rôle nommé (SPEC.roles) ou figurant (tenue tirée par le moteur)."""
    if not c['extra'] and c['role'] in ROLES:
        r = ROLES[c['role']]
        acc = r.get('acc') or []
        hair = r.get('hair')
        return dict(top_color=r.get('color', '#3a7ad0'), pants=r.get('pants', '#2a2f45'),
                    cap=(r.get('accColor') or '#1a1a22') if 'cap' in acc else None,
                    hair={'long': 'long', 'bun': 'bun', 'short': 'short', 'curly': 'short', 'bob': 'long', 'spiky': 'short'}.get(hair) if c['role'] != 'hero' and 'cap' not in acc else None, hair_color=r.get('hairColor', '#2a1a12'),
                    girl=bool(r.get('girl')), wrinkles=bool(r.get('wrinkles')), blush=c['role'] == 'hero' or bool(r.get('girl')),
                    strings=r.get('strings', '#f4f4f4') if r.get('top') == 'hoodie' else None,
                    jacket=r.get('top') == 'jacket', coat=r.get('top') == 'coat')
    o = c['o'] or {}; x = c.get('x') or {}
    rnd = random.Random(c['key'])
    girl = bool(x.get('lashes') or x.get('longHair') or x.get('pigtails') or x.get('bun') or x.get('ponytail'))
    hair = None if o.get('hat') == 'cap' else ('bun' if x.get('bun') else 'long' if girl else 'short' if o.get('hat') == 'hair' else None)
    return dict(top_color=o.get('jacket', '#3a7ad0'), pants=o.get('pants', '#2a2f45'),
                cap=o.get('cap') if o.get('hat') == 'cap' else None, hair=hair, hair_color=o.get('hair', '#2a1a12'),
                girl=girl, wrinkles=bool(x.get('wrinkles')), blush=girl, strings='#f4f4f4' if rnd.random() < 0.3 else None,
                jacket=rnd.random() < 0.25, coat=False)

EYES = {None: 'neutral', 'neutral': 'neutral', 'calm': 'neutral', 'smile': 'happy', 'grin': 'happy', 'laugh': 'happy', 'smile_closed': 'happy',
        'relief': 'happy', 'content': 'proud', 'smug': 'smug', 'sly': 'smug', 'shock': 'shock', 'scared': 'shock', 'nervous': 'worried',
        'sad': 'worried', 'cry': 'worried', 'cry_open': 'worried', 'pained': 'wince', 'dazed': 'wince', 'tired': 'annoyed', 'stern': 'annoyed',
        'suspicious': 'annoyed', 'think': 'focus', 'angry': 'angry'}
REST = {'happy': 'smile', 'proud': 'smile', 'smug': 'smirk', 'shock': 'o', 'worried': 'frown', 'wince': 'frown', 'annoyed': 'flat',
        'angry': 'frown', 'focus': 'flat', 'neutral': 'smile'}
FXS = {'nervous': 'sweat', 'scared': 'sweat', 'angry': 'vein', 'shock': 'lines', 'content': 'sparkle'}

# un perso Blender par rôle nommé, un par tenue de figurant. Proportions = celles du dessin du moteur (le cadrage du moteur
# en dépend : haut du crâne, épaules) : épaules à la même hauteur, tête au même endroit, un peu plus grosse (TOI), buste affiné.
HEAD_K = 1.15      # tête 15 % plus grosse que le dessin du moteur (style TOI), centre au même endroit
SLIM = 0.8         # buste et jambes affinés (les persos toi_lib sont plus trapus que ceux du moteur)
cast = {}
for fr in FR:
    for c in fr['chars']:
        k = c['key']
        if k not in cast:
            cast[k] = dict(first=c, heads=[], sh=[], hr=[])
        if c['vis'] and not c['seated'] and c.get('hr'):
            cast[k]['heads'].append(c['head'][1] - c['p'][1])
            cast[k]['hr'].append(c['hr'])
            hl = [x for x in (c.get('handsL') or []) if x and len(x) >= 5]
            if hl:
                cast[k]['sh'].append(hl[0][4] * c.get('rs', 1))
med = lambda xs, d: sorted(xs)[len(xs) // 2] if xs else d
CH = {}
for n, (k, info) in enumerate(cast.items()):
    f0 = info['first']; rs = f0.get('rs', 1)
    hc = med(info['heads'], 1.57 * rs); hr_e = med(info['hr'], 0.25 * rs); shy = med(info['sh'], 1.25 * rs)
    s = shy / 0.84
    hr_b = hr_e * HEAD_K
    name = f0['role'] if not f0['extra'] else f'fig{n}'
    b = char(name, tall=s, extra=f0['extra'], scale_head=hr_b / (0.3 * s), **outfit(f0))
    b['body'].scale = (SLIM, SLIM, 1.0)
    b['neck'].scale = (1 / SLIM, 1 / SLIM, 1.0)
    b['neck'].location.z = hc - b['hr'] * 0.92
    b['head_rel'] = hc
    for o in (b['root'], b['body'], b['neck']):
        o.rotation_mode = 'XYZ'
    CH[k] = b
# objets tenus que le moteur DESSINE dans la main (téléphone) : petit objet 3D dans la main droite, montré quand le moteur le montre
PHONE_ACTS = {'phone', 'fid_phone', 'film'}
for k, info in cast.items():
    if any(c['key'] == k and ((c.get('act') in PHONE_ACTS) or 'phone' in str(c.get('holding') or '')) for fr in FR for c in fr['chars']):
        b = CH[k]; hs = b['s']
        ph_ = L.box(f'{k}_tel', (0.09 * hs * 0.6, 0.015 * hs, 0.17 * hs * 0.6), (0, -0.06 * hs * 0.6, -0.02), L.mat_basic('tel', hexc('#15151a'), rough=0.2), bevel=0.01)
        ph_.parent = b['hands'][1]; L.outline(ph_, 0.006)
        b['phone'] = ph_
tick(f'persos : {len(CH)} ({sum(1 for k in cast if not cast[k]["first"]["extra"])} rôles)')

def arms_from(hands, s):
    """Angles des 2 bras (pivot à l'épaule) qui amènent la main là où le moteur l'a dessinée.
    hands[j] = [x, y, visible, épaule x, épaule y, miroir] dans le repère du dessin (x = gauche du perso, y = haut).
    Le dessin est plat : la profondeur vient de la longueur du bras (main proche de l'épaule = bras vers l'avant)."""
    out = {}
    for sd in (-1, 1):
        hl = None
        for c in hands or []:
            if c and len(c) >= 5 and c[2] and (1 if c[3] > 0 else -1) == sd:
                hl = c
        if hl is None:
            out[sd] = POSE['stand']['arm'][sd]
            continue
        la = 0.4 * s
        dx = (hl[0] - hl[3]) / 0.45 * la; dz = (hl[1] - hl[4]) / 0.45 * la
        n = math.hypot(dx, dz)
        if n > la:
            dx, dz = dx * la / n, dz * la / n
        fwd = math.sqrt(max(0.0, la * la - dx * dx - dz * dz))
        a = math.asin(min(1.0, fwd / la))
        b = math.atan2(-dx, -dz) if n > 1e-4 else 0.0
        out[sd] = (-a, b, 0.0)
    return out

cam_d = bpy.data.cameras.new('cam'); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24
SHOTS = {sh['i']: sh for sh in S['shots']}
cam_d.dof.use_dof = True
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_mode = 'QUATERNION'
# lumière d'appoint de face (comme la lumière d'ambiance du moteur) : un soleil sans ombre qui suit la caméra, pour que rien de
# ce que la caméra regarde ne tombe dans le noir (manches dans l'ombre d'un piano, visages à contre-jour)
fill_d = bpy.data.lights.new('appoint', 'SUN'); fill_d.energy = 1.6; fill_d.color = (1.0, 0.95, 0.9)
try:
    fill_d.use_shadow = False
except Exception:
    pass
fill = bpy.data.objects.new('appoint', fill_d); sc.collection.objects.link(fill); fill.parent = cam
fill.rotation_euler = (math.radians(-12), math.radians(8), 0)

chan = {}
def add(o, path, k, f, v):
    chan.setdefault((o.name, path, k), (o, []))[1].append((f, v))

rng = random.Random(3)
for i, fr in enumerate(FR):
    f = F(i)
    c_ = fr['cam']; cp = P(c_['p']); cq = Qcam(c_['q'])
    framing = SHOTS.get(fr['shot'], {}).get('framing', 'medium')
    # sujet = perso nommé le plus près du centre de l'image (netteté, hauteur de caméra)
    fwd = cq @ Vector((0, 0, -1)); best = None
    for c in fr['chars']:
        if not c['vis']:
            continue
        hv = P(c['head']) - cp; z = hv.dot(fwd)
        if z < 0.3:
            continue
        off = (hv - fwd * z).length / z + (0.25 if c['extra'] else 0.0)
        if best is None or off < best[0]:
            best = (off, z, P(c['head']))
    # pas de contre-plongée sur un plan de dialogue : un vrai visage 3D vu d'en dessous montre le menton (le dessin plat du
    # moteur, lui, ne change pas). La caméra monte à hauteur des yeux et s'incline pour garder le sujet au même endroit.
    if best and framing in ('closeup', 'medium', 'over_shoulder') and cp.z < best[2].z - 0.12:
        hz = best[2]; d = math.hypot(hz.x - cp.x, hz.y - cp.y) or 1.0
        nz = hz.z - 0.12
        da = math.atan2(hz.z - nz, d) - math.atan2(hz.z - cp.z, d)      # le sujet monte moins : on baisse l'objectif d'autant
        right = cq @ Vector((1, 0, 0)); right.z = 0
        if right.length > 1e-3:
            cq = Quaternion(right.normalized(), da) @ cq
        cp = Vector((cp.x, cp.y, nz))
    for k in range(3):
        add(cam, 'location', k, f, cp[k])
    for k in range(4):
        add(cam, 'rotation_quaternion', k, f, cq[k])
    add(cam_d, 'lens', -1, f, 12.0 / math.tan(math.radians(c_['fov']) / 2))   # capteur 24 mm en hauteur : même champ vertical que le moteur
    add(cam_d, 'dof.focus_distance', -1, f, ((best[2] - cp).length if best else 5.0))
    add(cam_d, 'dof.aperture_fstop', -1, f, {'closeup': 2.0, 'medium': 2.8, 'over_shoulder': 2.4, 'insert': 2.8}.get(framing, 8.0))
    seen = set()
    for c in fr['chars']:
        b = CH[c['key']]; seen.add(c['key'])
        p = P(c['p']) if c['vis'] else Vector(FAR)
        for k in range(3):
            add(b['root'], 'location', k, f, p[k])
        add(b['root'], 'rotation_euler', 2, f, c['yaw'])
        dz = (c['head'][1] - c['p'][1]) - b['head_rel'] if c['vis'] else 0.0
        add(b['body'], 'location', 2, f, dz if (c['seated'] or abs(dz) > 0.12) else 0.0)   # assis / penché : le buste descend avec la tête du moteur
        # bras : depuis les mains du moteur ; assis : jambes pliées
        act = c.get('act') or 'idle'
        ar = arms_from(c.get('handsL'), b['s'])
        for sd, j in ((-1, 0), (1, 1)):
            r = ar[sd]
            for k in range(3):
                add(b['arms'][sd], 'rotation_euler', k, f, r[k])
            lg = POSE['sit']['leg'][sd] if c['seated'] else (0, 0, 0)
            if act in ('walk', 'run') and not c['seated']:
                lg = ((0.45 if (i // 5 + j) % 2 else -0.45), 0, 0)
            add(b['legs'][sd], 'rotation_euler', 0, f, lg[0])
        if b.get('phone'):
            add(b['phone'], 'hide_render', 0, f, 0.0 if (act in PHONE_ACTS or 'phone' in str(c.get('holding') or '')) else 1.0)
        # tête tournée vers la caméra (on voit le visage, comme TOI) : jusqu'à 0,6 rad
        hx, hy = P(c['head'])[0], P(c['head'])[1]
        a_cam = math.atan2(cp.x - hx, -(cp.y - hy))       # angle « regarde vers la caméra » (0 = vers -y)
        d = (a_cam - c['yaw'] + math.pi) % (2 * math.pi) - math.pi
        add(b['neck'], 'rotation_euler', 2, f, max(-1.0, min(1.0, d * 0.85)))   # visage lisible comme les dessins du moteur (toujours vers nous)
        # visage
        e = EYES.get(c.get('expr'), 'neutral')
        talk = c.get('talk', 0)
        mo = ('talk' if talk > 0.55 else 'open' if talk > 0.25 else REST.get(e, 'smile')) if talk >= 0 else ('talk' if (i // 4) % 2 else REST.get(e, 'smile'))
        add(b['root'], '["eyes"]', -1, f, e); add(b['root'], '["mouth"]', -1, f, mo); add(b['root'], '["fx"]', -1, f, FXS.get(c.get('expr'), 'none'))
    for k, b in CH.items():
        if k not in seen:
            add(b['root'], 'location', 2, f, FAR[2]); add(b['root'], 'location', 0, f, 0.0); add(b['root'], 'location', 1, f, 0.0)

# courbes : caméra, places, bras, têtes
for (nm, path, k), (o, vals) in chan.items():
    if path.startswith('["'):
        continue
    keys(o, path, k, changes(vals))
# calques du visage : un objet par état, montré quand l'état est celui de l'image
for kk, b in CH.items():
    for path, layer in (('["eyes"]', 'eyes'), ('["mouth"]', 'mouths'), ('["fx"]', 'fx')):
        vals = chan.get((b['root'].name, path, -1), (None, []))[1]
        for state, o in b[layer].items():
            seq = changes([(f, 0.0 if v == state else 1.0) for f, v in vals]) or [(1, 0.0 if state in ('neutral', 'smile', 'none') else 1.0)]
            keys(o, 'hide_render', 0, seq)
# respiration (personne n'est figé)
for kk, b in CH.items():
    ph = rng.uniform(0, 6.28); per = rng.uniform(2.6, 3.6)
    vals = [(F(i), math.sin(ph + 2 * math.pi * (i / FPS) / per)) for i in range(0, NF, 4)]
    keys(b['body'], 'scale', 2, [(f, 1 + 0.018 * v) for f, v in vals], 'BEZIER')
tick('animation posée')

if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=A.blend)

def render_frame(f, path):
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    tick(f'image {f}')

if A.still:
    t0 = S['t0']
    for t in [float(x) for x in A.still.split(',')]:
        render_frame(F(max(0, min(NF - 1, int((t - t0) * FPS)))), os.path.join(A.out, f'still_{t:06.2f}.jpg'))
else:
    a, b_ = [int(x) for x in (A.frames or f'1-{NF}').split('-')]
    os.makedirs(os.path.join(A.out, 'frames'), exist_ok=True)
    for f in range(a, b_ + 1):
        p = os.path.join(A.out, 'frames', f'{f:05d}.jpg')
        if not os.path.exists(p):
            render_frame(f, p)
