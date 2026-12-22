# « Et si tout ce que tu plantes poussait en une nuit ? » : 13 s sans un mot, 11 plans, montés comme TOI (21/12).
# Usage : FR=1,2,… python 3_scene.py A|V <sortie>     A = 16:9 (longues), V = 9:16 (Shorts) : MÊME scène, cadrages propres à chacun.
#  1 il arrive avec l'arrosoir    2 insert graine (montage)      3 il arrose            4 même cadre : la nuit passe, ça pousse
#  5 au réveil, café, choc        6 contre-plongée sur la fleur   7 la voisine           8 l'idée (un billet)
#  9 insert billet (montage)     10 même cadre qu'en 4 : l'arbre à billets      11 il exulte sous la pluie de billets
import json, math, os, subprocess, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
ICI = Path(__file__).resolve().parent; REPO = str(ICI.parents[3]); sys.path[:0] = [REPO + '/scripts/blender', str(ICI)]
import decor_maison_campagne as DM, matieres_peintes as MP, nature_toi as NT
from cartes_toi import Cartes
from plans_toi import Plans
from temps import D, F, FPS, N, T
CAM, OUT = sys.argv[-2], sys.argv[-1]; V = CAM == 'V'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
r = sc.render; r.resolution_x, r.resolution_y = (720, 1280) if V else (1280, 720)
P0 = DM.maison(sc); trou, trou2 = Vector(P0['trou']), Vector(P0['trou2'])

# ------------------------------------------------------------------ le temps qui passe (soleil + ciel)
n0, n1 = F(T[3] + .25), F(T[4] - .55); m = (n0 + n1) // 2
NT.ciel(sc, cles=[(1, 'jour'), (n0, 'jour'), (n0 + 8, 'soir'), (n0 + 15, 'nuit'), (n1 - 10, 'nuit'), (n1, 'matin'), (n1 + 9, 'jour'), (F(T[7]) - 1, 'jour'), (F(T[7]), 'soir'), (F(T[9]) - 1, 'soir'), (F(T[9]), 'jour')])
S = NT.soleil(sc); JOUR = (-35, 42, 4.6, '#ffe3b0')
def soleil(f):
    if n0 <= f < n0 + 13:      # il se couche à droite, les ombres filent
        k = (f - n0) / 12; return (-35 + 105 * k, 42 - 38 * k, 4.6 * (1 - k) + .5 * k, '#ffe3b0' if k < .3 else '#ff9a50')
    if n0 + 13 <= f < n1 - 7:  # lune bleue
        k = (f - n0 - 13) / max(1, n1 - n0 - 20); return (-50 + 80 * k, 44, 2.4, '#8fb0ff')
    if n1 - 7 <= f < n1 + 9:   # il se lève à gauche
        k = (f - n1 + 7) / 16; return (-85 + 50 * k, 5 + 37 * k, 4.6 * min(1, .25 + k), '#ffb878' if k < .5 else '#ffe3b0')
    if F(T[7]) <= f < F(T[9]): return (-62, 16, 4.4, '#ffb066')   # fin de journée dorée
    return JOUR
for f in range(1, N + 1):
    a, h, e, c = soleil(f)
    if f in (1, N) or soleil(f) != soleil(f - 1) or soleil(f) != soleil(f + 1):
        NT.orienter_soleil(S, a, h); S.keyframe_insert('rotation_euler', frame=f); S.data.energy = e; S.data.keyframe_insert('energy', frame=f); S.data.color = tuple(NT.lin(c)); S.data.keyframe_insert('color', frame=f)
        for x in (S, S.data):
            for fc in Cartes._fcs(x):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ------------------------------------------------------------------ ce qui pousse
def pousse(o, cles):
    """cles = [(image, échelle largeur, échelle hauteur)] : la tige file d'abord, la fleur s'ouvre ensuite."""
    for f, l, h in cles: o.scale = (l, l, h); o.keyframe_insert('scale', frame=f)
fleur = NT.tournesol('tournesol', trou, regarde=(0.05, -1, -.18))
pousse(fleur, [(1, .001, .001), (n0 + 5, .001, .001), (n0 + 12, .10, .10), (m, .38, .62), (n1 - 4, .8, 1.08), (n1 + 3, 1.08, .97), (n1 + 8, 1, 1)])
def texture_billet(p='/tmp/jardin/billet.png'):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs('/tmp/jardin', exist_ok=True); im = Image.new('RGB', (512, 256), '#7fd08a'); d = ImageDraw.Draw(im); ft = lambda n: ImageFont.truetype(REPO + '/assets/fonts/Fredoka-Bold.ttf', n)
    d.rectangle([6, 6, 505, 249], outline='#2b2470', width=9); d.rectangle([30, 30, 481, 225], outline='#2f8a4c', width=8); d.ellipse([186, 58, 326, 198], fill='#f7f3d6', outline='#2f8a4c', width=8)
    d.text((256, 128), '100', font=ft(74), fill='#1f6a3a', anchor='mm'); d.text((108, 180), '100', font=ft(48), fill='#1f6a3a', anchor='mm'); d.text((404, 76), '100', font=ft(48), fill='#1f6a3a', anchor='mm'); im.save(p); return p
mb = bpy.data.materials.new('billet'); mb.use_nodes = True; nt = mb.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(texture_billet())
# dos d'un billet : U retourné, sinon « 100 » se lit à l'envers
uvn, geo, sep, com, inv = (nt.nodes.new('ShaderNode' + n) for n in ('UVMap', 'NewGeometry', 'SeparateXYZ', 'CombineXYZ', 'Mix'))
u1 = nt.nodes.new('ShaderNodeMath'); u1.operation = 'SUBTRACT'; u1.inputs[0].default_value = 1; lk = nt.links.new
lk(uvn.outputs[0], sep.inputs[0]); lk(sep.outputs[0], u1.inputs[1]); lk(geo.outputs['Backfacing'], inv.inputs[0]); lk(sep.outputs[0], inv.inputs[2]); lk(u1.outputs[0], inv.inputs[3])
lk(inv.outputs[0], com.inputs[0]); lk(sep.outputs[1], com.inputs[1]); lk(com.outputs[0], tx.inputs[0])
b_ = nt.nodes['Principled BSDF']; nt.links.new(tx.outputs[0], b_.inputs['Base Color']); nt.links.new(tx.outputs[0], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = .18; b_.inputs['Roughness'].default_value = .9
def billets(nom, P, Nn, taille, rng):
    """Vrais billets (rectangle 2:1 courbé, texture), un par point."""
    n = len(P); up = NT._unit(np.array([0, 0, 1.]) + .35 * rng.standard_normal((n, 3))); b = NT._unit(np.cross(up, Nn)); h = np.cross(Nn, b); Vv, uv = [], []
    for u in np.linspace(0, 1, 5):
        for v in (0, 1): Vv.append(P + b * ((u - .5) * taille * 2) + h * ((v - .5) * taille) + Nn * (.10 * taille * math.sin(u * 6.3))); uv.append((u, v))
    Vv = np.stack(Vv, 1).reshape(-1, 3); q = np.array([[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(4)]); Fc = (q[None] + 10 * np.arange(n)[:, None, None]).reshape(-1, 4)
    me = bpy.data.meshes.new(nom); me.from_pydata(Vv.tolist(), [], Fc.tolist()); l = me.uv_layers.new(); uvs = np.tile(np.array(uv), (n, 1)); l.data.foreach_set('uv', uvs[Fc.ravel()].ravel()); me.materials.append(mb); me.normals_split_custom_set_from_vertices([tuple(v) for v in np.repeat(NT._unit(Nn + [0, 0, .5]), 10, 0)])
    return NT.lier(bpy.data.objects.new(nom, me))
rng = np.random.default_rng(4); boules = [(0, 0, 3.0, .95)] + [(math.cos(a) * .85, math.sin(a) * .8, 2.7 + .35 * math.sin(3 * a), .62) for a in np.arange(7) * .8976] + [(.2, 0, 3.75, .6), (-.35, .1, 3.6, .5)]
B = np.array(boules); q = rng.integers(0, len(B), 900); nr = NT._sphere(900, rng); pb = B[q, :3] + nr * B[q, 3:4] * rng.uniform(.95, 1.1, (900, 1)); ok = np.all([(q == i) | (np.linalg.norm(pb - b[:3], axis=1) > b[3] * .97) for i, b in enumerate(B)], 0)
arb = NT.lier(bpy.data.objects.new('arbre_billets', None)); arb.location = trou2
houppe = billets('arb_b', pb[ok], NT._unit(nr[ok] + .3 * rng.standard_normal((int(ok.sum()), 3))), .23, rng); houppe.parent = arb
for o in [NT.poser(NT.touffe('arb_f', boules, 1500, .10, NT.SAISONS['ete'][0], None, 0, 3), 'arb_f', (0, 0, 0))]: o.parent = arb; bpy.data.objects['arb_f_1'].parent = arb
vt, ft_, nt_ = NT._tube([(0, 0, -.1), (.04, 0, .3), (.10, 0, 1.1), (.02, 0, 2.0), (0, 0, 2.9)], [.40, .25, .18, .15, .1], 14, .1); tr = NT.lier(bpy.data.objects.new('arb_t', NT.maille('arb_t', vt, ft_, np.where((np.arange(len(vt)) % 2 == 0)[:, None], NT.lin('#5d3b22'), NT.lin('#8a5c36')), nt_))); tr.parent = arb
g0 = F(T[9]); pousse(arb, [(1, .001, .001), (g0 - 1, .001, .001), (g0, .45, .3), (g0 + 5, .92, 1.12), (g0 + 9, 1.06, .95), (g0 + 13, 1, 1)])
for i in range(46):   # billets qui tombent en se balançant
    o = billets(f'pluie{i}', np.zeros((1, 3)), np.array([[0, -1., 0]]), .21, rng); x, y, z = trou2.x + rng.uniform(-3.2, 1.6), rng.uniform(-1.9, 1.2), rng.uniform(1.6, 5.4); ph = rng.uniform(0, 6.3)
    o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=g0 + 3); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=g0 + 5)
    for f in range(g0, N + 1, 3):
        t = (f - g0) / FPS; o.location = (x + .28 * math.sin(t * 3.4 + ph), y, max(.08, z - 1.15 * t)); o.rotation_euler = (.5 * math.sin(t * 3 + ph), .8 * math.sin(t * 3.4 + ph), ph + t * 1.2); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
aile = bpy.data.objects['ailes']
for f, k in ((1, 0), (F(T[3]), .5), (F(T[4]), 9), (N, 11)): aile.rotation_euler.y = k; aile.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ persos
K = f'/tmp/jardin/cartes_{CAM}'; JS = f'/tmp/jardin/p_{CAM}.json'; cfg = json.load(open('/tmp/jardin/p.json')); json.dump(cfg, open(JS, 'w'))
if not os.path.isdir(K + '/gagne'):
    json.dump(dict(cfg, duree=1 / FPS), open(JS + '.1', 'w')); subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', JS + '.1', K], check=True)
C = Cartes(sc)
QUI = {'marche': ((.6, -.8, .02), [0]), 'arrose': ((2.45, -.55, .10), [2]), 'matin': ((-2.2, .95, .15), [4]), 'dos': ((2.35, -1.55, .02), [5]), 'garnier': ((4.75, 5.05, 0), [6, 9, 10]), 'idee': ((-.4, -.6, .012), [7]), 'gagne': ((4.35, -1.1, .02), [9, 10])}
for n, (p, plans) in QUI.items():
    ob = C.carte(n, f'{K}/{n}', p)
    for o in [ob] + list(ob.children):
        for f, v in sorted({1: False, **{F(T[i + 1]): False for i in plans}, **{F(T[i]): True for i in plans}}.items()): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
ob = C._ob('marche')
for t, x in ((0, .6), (T[1], 2.2)): ob.location.x = x; ob.keyframe_insert('location', frame=F(t))
for fc in C._fcs(ob):
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
gv = C._ob('garnier')   # au dernier plan elle est à droite de l'arbre, jamais cachée derrière lui
for f, x in ((1, 4.75), (F(T[9]), 9.3)): gv.location.x = x; gv.keyframe_insert('location', frame=f)
for fc in C._fcs(gv):
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
C.installer()
P = Plans(sc, fps=FPS, flou_toi=2.8); co = C._ob; tete = fleur['tete']; TF = (trou.x, trou.y, 4.3)
#        (16:9 : p0, p1, vise0, vise1, focale)                                                                   (9:16)
CADRES = [
    (((1.9, -4.05, 1.25), (2.3, -3.95, 1.25), (1.9, .5, 1.15), (2.5, .5, 1.12), 26), ((1.7, -4.1, 1.35), (2.5, -4.0, 1.3), (1.5, .2, 1.15), (2.6, .2, 1.1), 28), 5.6, 'marche'),
    (((3.4, -1.0, .8), (3.4, -.98, .78), trou, trou, 35),) * 2 + (2.0, None),
    (((4.75, -2.75, 1.15), (4.6, -2.6, 1.1), (2.75, -.35, .92), (2.8, -.35, .9), 35), ((4.35, -3.3, 1.2), (4.2, -3.1, 1.15), (2.85, -.4, .9), (2.9, -.4, .88), 40), 2.8, 'arrose'),
    (((3.0, -8.6, 1.75), (3.0, -8.2, 1.75), (2.7, 1, 2.55), (2.7, 1, 2.7), 24), ((4.0, -8.6, 1.7), (4.0, -8.3, 1.7), (4.0, 1, 2.3), (4.0, 1, 2.4), 30), 11, None),
    (((-.55, -1.35, 1.35), (-.95, -.85, 1.45), (-2.1, .95, 1.25), (-2.15, .95, 1.4), 34), ((-.7, -1.7, 1.4), (-1.1, -1.1, 1.45), (-2.2, .95, 1.2), (-2.2, .95, 1.3), 38), 2.8, 'matin'),
    (((1.75, -3.7, .35), (1.7, -3.9, .5), (2.95, .1, 2.35), (3.2, .1, 3.1), 20), ((2.1, -4.0, .35), (2.1, -4.1, .45), (2.9, .1, 1.6), (3.0, .1, 2.6), 24), 8, None),
    (((4.0, 1.5, 1.5), (4.25, 2.0, 1.5), (4.75, 5.0, 1.3), (4.75, 5.0, 1.38), 38), ((4.3, 1.2, 1.5), (4.45, 1.9, 1.5), (4.75, 5.0, 1.15), (4.75, 5.0, 1.3), 42), 2.8, 'garnier'),
    (((.35, -2.75, 1.4), (.2, -2.35, 1.42), (-.35, -.6, 1.28), (-.35, -.6, 1.35), 38), ((.2, -2.9, 1.4), (.1, -2.5, 1.4), (-.4, -.6, 1.2), (-.38, -.6, 1.28), 40), 2.8, 'idee'),
    (((5.7, -1.0, .8), (5.7, -.98, .78), trou2, trou2, 35),) * 2 + (2.0, None),
    (((3.0, -8.6, 1.75), (4.0, -6.9, 1.6), (2.7, 1, 2.55), (4.4, 1, 2.3), 24), ((4.0, -8.6, 1.7), (4.5, -7.2, 1.6), (4.0, 1, 2.3), (4.6, 1, 2.2), 30), 11, None),
    (((3.75, -4.3, .75), (3.9, -3.75, .8), (4.75, -.6, 1.75), (4.7, -.6, 1.7), 27), ((4.0, -4.7, .75), (4.1, -4.1, .8), (4.55, -.6, 1.75), (4.5, -.6, 1.65), 30), 5.6, None)]
for i, (h, v, fs, qui) in enumerate(CADRES):
    p0, p1, l0, l1, foc = v if V else h
    P.shot(T[i], T[i + 1], p0, p1, tuple(l0), tuple(l1), lens=foc, fstop=fs, focus=co(qui) if qui else None, tremble=.03 if i >= 9 else 0)
for o in [o for o in bpy.data.objects if o.name.startswith('muret')]:   # le muret ne sert qu'aux plans larges
    for i in range(11): o.hide_render = i not in (3, 9); o.keyframe_insert('hide_render', frame=F(T[i]))
VISE = {'marche': 'marche', 'arrose': tuple(trou), 'matin': TF, 'dos': TF, 'garnier': [[0, 'arrose'], [T[4], TF], [T[9], tuple(trou2 + Vector((0, 0, 3)))]], 'gagne': tuple(trou2 + Vector((-1.2, -3.0, 2.6)))}
if os.environ.get('REDESSINE', '1') == '1':
    C.orienter(VISE, JS, N, pas=4); subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', JS, K], check=True, env=dict(os.environ, IMAGES=os.environ['FR']) if os.environ.get('FR') else None)
else:
    C.orienter(VISE, JS, N, pas=24)
C.recharger()
# l'eau : gouttes qui partent de la pomme de l'arrosoir et tombent au pied (plan 3)
eau = DM.uni('#8fd8ff', .1, 0, .5); f0 = F(T[2] + .28); sc.frame_set(f0 + 4); C.tourner(sc); bec = C.point_carte('arrose', *json.loads(os.environ.get('BEC', '[803,540]')))
for i in range(70):
    fd = f0 + i * (F(T[3]) - f0) / 70; bm_ = bpy.data.meshes.get('goutte') or DM.cylindre('goutte', (0, 0, 0), .010, .004, .07, eau, 9).data; bm_.name = 'goutte'; o = NT.lier(bpy.data.objects.new(f'g{i}', bm_)); d = Vector((rng.uniform(-.05, .05), rng.uniform(-.05, .05), 0)); vise = trou - bec
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.hide_render = False; o.keyframe_insert('hide_render', frame=math.ceil(fd)); o.hide_render = True; o.keyframe_insert('hide_render', frame=min(F(T[3]), math.ceil(fd + 10)))
    for k in range(0, 11): t = k / 10; o.location = bec + d * (.4 + t) + Vector((vise.x * t, vise.y * t, vise.z * t * t)); o.keyframe_insert('location', frame=fd + k)

if 'goutte' in bpy.data.objects: bpy.data.objects['goutte'].hide_render = True   # le modèle des gouttes restait posé à l'origine
r.engine = 'CYCLES'; c = sc.cycles; c.samples = int(os.environ.get('ECH', 8)); c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 12; r.use_persistent_data = False   # True gardait parfois l'ancien dessin d'une carte qui vient d'apparaître
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.resolution_percentage = int(os.environ.get('PCT', 100))
if os.environ.get('SAUVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'])
os.makedirs(OUT, exist_ok=True)
for f in [int(x) for x in os.environ.get('FR', ','.join(str(F((T[i] + T[i + 1]) / 2)) for i in range(11))).split(',')]:
    sc.frame_set(f); r.filepath = f'{OUT}/f{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
