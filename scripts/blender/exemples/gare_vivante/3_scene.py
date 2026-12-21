# Test « gare vivante » : hall façon TOI + 25 persos 2D qui vivent, 3 plans (large, moyen, contrechamp large)
import bpy, sys, os, math
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4])   # racine du dépôt (marche aussi sur GitHub)
from mathutils import Vector
sys.path.insert(0, REPO + '/scripts/blender')
bpy.ops.wm.open_mainfile(filepath='/tmp/hall/hall.blend')
from plans_toi import Plans
from cartes_toi import Cartes
sc = bpy.context.scene
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
sc.render.fps = 24
# pancarte « JOUEZ-MOI » lisible des deux côtés
pc = bpy.data.objects['pancarte']; pc2 = pc.copy(); sc.collection.objects.link(pc2); pc2.rotation_euler.z += math.pi; pc2.location.y += 0.01
C = Cartes(sc); K = '/tmp/hall/cards'
FPS = 24; F = lambda t: int(round(t * FPS)) + 1
pos = {'hero': (1.05, -0.95), 'filmeuse': (-1.6, 1.3), 'clappeur': (2.8, 1.7), 'glace': (-2.5, -0.1), 'cafe': (3.6, -1.6),
       'enfant': (-1.3, -1.9), 'couple_a': (-3.7, 2.6), 'couple_b': (-3.0, 2.8), 'bouquet': (3.8, 2.9),
       'lecteur': (-3.8, -6.5), 'terrasse_a': (-5.82, -10.6), 'terrasse_b': (-4.6, -11.1), 'borne': (7.0, -8.9), 'agent': (5.4, -3.6),
       'kiosque': (-7.0, -4.6), 'voyageur_a': (-5.6, 11.8), 'voyageur_b': (5.9, 12.2), 'banc_tel': (2.6, 9.4)}
cartes = {}
for n, (x, y) in pos.items():
    cartes[n] = C.carte(n, f'{K}/{n}', (x, y, 0), ombre=0.75 if n != 'enfant' else 0.6)
gd = C.carte('gus_dos', f'{K}/gus_dos', (0.0, -0.6, 0), face_camera=False, yaw_deg=0, ombre=0.9)
gf = C.carte('gus_face', f'{K}/gus_face', (0.0, -0.6, 0), ombre=0.9); gf['miroir'] = 0   # de profil, tourné vers le clavier
# marcheurs : (départ, arrivée) à vitesse constante sur toute la durée
MARCHE = {'marcheur1': ((-6.5, 4.6), (-1.3, 4.6)), 'marcheur2': ((6.5, 6.8), (1.4, 6.8)), 'marcheur3': ((-4.2, 10.5), (-4.2, 5.6)),
          'marcheur4': ((4.5, -7.5), (-0.7, -7.5)), 'marcheur5': ((-3.0, -12.5), (4.2, -12.5))}
D = 4.0
for n, (a, b) in MARCHE.items():
    ob = C.carte(n, f'{K}/{n}', (a[0], a[1], 0))
    for t, p in ((0, a), (D, b)):
        ob.location = (p[0], p[1], 0); ob.keyframe_insert('location', frame=F(t))
    for fc in (ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, 'fcurves') else
               [fc for l in ob.animation_data.action.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
P = Plans(sc, fps=FPS)
hero = cartes['hero']
P.shot(0.0, 1.3, (0.7, -5.6, 1.45), (0.6, -5.3, 1.45), (0.3, 3.0, 1.35), lens=28, fstop=5.6)
P.shot(1.3, 2.9, (0.35, -3.15, 1.25), (0.42, -3.05, 1.25), (0.95, -0.9, 1.30), lens=40, fstop=2.8, focus=hero)
P.shot(2.9, D, (3.7, 1.3, 1.55), (3.45, 1.0, 1.55), (-0.6, -3.0, 1.2), lens=26, fstop=5.6)
# Gus : vu de dos dans les plans 1-2, de face dans le contrechamp (deux dessins, un seul visible à la fois)
def visible(ob, frames):
    for o in [ob] + list(ob.children):
        for f, v in frames:
            o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
visible(gd, [(1, True), (F(2.9) - 1, True), (F(2.9), False)])
visible(gf, [(1, False), (F(2.9) - 1, False), (F(2.9), True)])
C.installer()
# RÈGLE regards : chacun regarde ce qui l'intéresse dans CHAQUE plan (orient calculé par image), puis on redessine les cartes
PIANO = (0.0, -0.3, 1.1)
CIBLES = {n: PIANO for n in ['hero', 'filmeuse', 'clappeur', 'glace', 'cafe', 'enfant', 'bouquet', 'agent']}
CIBLES.update({'couple_a': 'couple_b', 'couple_b': 'couple_a', 'terrasse_a': 'terrasse_b', 'terrasse_b': 'terrasse_a'})
CIBLES.update({n: 'marche' for n in MARCHE})
import subprocess
N = F(D) - 1
for js in ('/tmp/hall/p/pres.json', '/tmp/hall/p/loin.json'):
    C.orienter(CIBLES, js, N)
    if os.environ.get('REDESSINE', '1') == '1':
        subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js, K], check=True)
C.recharger()
sc.frame_start, sc.frame_end = 1, F(D) - 1
r = sc.render; r.resolution_x, r.resolution_y = 960, 540; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
sc.cycles.samples = 6
bpy.ops.wm.save_as_mainfile(filepath='/tmp/hall/test3.blend')
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
for f in [int(x) for x in os.environ.get('FR', '10,50,85').split(',')]:
    sc.frame_set(f); r.filepath = f'{out}/f{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
