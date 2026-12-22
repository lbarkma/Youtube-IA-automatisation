# Scène de 15 s « le piano de la gare », montée comme TOI (21/12).
# Usage : FR=1,2,...,360 python 3_scene.py A <sortie>   (A = la seule caméra : 11 plans enchaînés, coupés par marqueurs)
# Avant : python ../gare_vivante/1_decor.py (hall + piano → /tmp/hall/hall.blend) et python 2_persos.py.
# Plans (relevé TOI : ~36 coupes/min, plans de 0,7 à 2,4 s, sortes de plans variées) :
#  1 0,0-1,7 large, les passants pressés    2 1,7-2,4 insert clavier (mains géantes, montage)   3 2,4-3,5 contre-plongée sur toi
#  4 3,5-4,5 le gamin, mains sur la bouche   5 4,5-5,7 vue à travers un téléphone (montage)      6 5,7-7,3 elle lui tape l'épaule
#  7 7,3-8,1 insert pièce dans le chapeau    8 8,1-9,9 café passé sans regarder               9 9,9-10,9 gros plan, accord final
# 10 10,9-13,3 toi de dos, bras levés, la gare applaudit                                    11 13,3-15,0 plongée qui recule
import bpy, sys, os, math, subprocess, json
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4])   # racine du dépôt (marche aussi sur GitHub)
from mathutils import Vector
sys.path.insert(0, REPO + '/scripts/blender')
bpy.ops.wm.open_mainfile(filepath='/tmp/hall/hall.blend')
from plans_toi import Plans
from cartes_toi import Cartes
import decor_hall_gare as DG
sc = bpy.context.scene
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
FPS = 24; D = 15.0; N = int(D * FPS); F = lambda t: int(round(t * FPS)) + 1
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
K = '/tmp/s15/cards'; JS = ['/tmp/s15/p/pres.json', '/tmp/s15/p/loin.json']
pc = bpy.data.objects['pancarte']; pc2 = pc.copy(); sc.collection.objects.link(pc2); pc2.rotation_euler.z += math.pi; pc2.location.y += 0.01
# chapeau posé par terre à côté du piano (on y lance des pièces) : même objet dans tous les plans
feutre = DG.mat('feutre', '#5a3a2a', 0.8)
bpy.ops.mesh.primitive_cylinder_add(radius=0.26, depth=0.02, location=(0.95, -0.8, 0.01)); bpy.context.object.data.materials.append(feutre)
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.12, location=(0.95, -0.8, 0.07)); bpy.context.object.data.materials.append(feutre)
if not os.path.isdir(f'{K}/hero_face'):   # 1er passage : UNE image par perso suffit pour poser les cartes (gagne ~5 min)
    for js in JS:
        cfg = json.load(open(js)); cfg['duree'] = 1 / FPS; json.dump(cfg, open(js + '.1.json', 'w'))
        subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js + '.1.json', K], check=True)
C = Cartes(sc)
pos = {'enfant': (-1.3, -1.9), 'filmeuse': (-2.0, -0.55), 'couple_a': (-3.7, 2.6), 'couple_b': (-3.0, 2.8), 'vendeur': (3.2, -1.7),
       'client': (3.95, -1.5), 'clappeur': (2.8, 1.7), 'glace': (-2.7, 0.7), 'bouquet': (2.2, 0.4), 'agent': (5.4, -3.6),
       'lecteur': (-3.8, -6.5), 'terrasse_a': (-5.82, -10.6), 'terrasse_b': (-4.6, -11.1), 'borne': (7.0, -8.9),
       'kiosque': (-7.0, -4.6), 'voyageur_a': (-5.6, 11.8), 'voyageur_b': (5.9, 12.2), 'banc_tel': (2.6, 9.4)}
for n, (x, y) in pos.items():
    C.carte(n, f'{K}/{n}', (x, y, 0), ombre=0.75 if n != 'enfant' else 0.6)
hd = C.carte('hero_dos', f'{K}/hero_dos', (0.0, -0.6, 0), face_camera=False, yaw_deg=0, ombre=0.9)
hf = C.carte('hero_face', f'{K}/hero_face', (0.0, -0.6, 0), ombre=0.9)
# passants : marchent (départ → arrivée), puis s'arrêtent net pour écouter (sauf 4 et 5, pressés)
MARCHE = {'marcheur1': ((-6.5, 4.6), (-2.4, 4.6), 3.2), 'marcheur2': ((6.5, 6.8), (1.3, 6.8), 4.0), 'marcheur3': ((-4.2, 9.5), (-4.2, 6.2), 2.6),
          'marcheur4': ((6.0, -7.5), (-8.0, -7.5), D), 'marcheur5': ((-5.0, -12.5), (9.0, -12.5), D)}
for n, (a, b, t1) in MARCHE.items():
    ob = C.carte(n, f'{K}/{n}', (a[0], a[1], 0))
    for t, p in ((0, a), (t1, b)):
        ob.location = (p[0], p[1], 0); ob.keyframe_insert('location', frame=F(t))
    act = ob.animation_data.action
    for fc in (act.fcurves if hasattr(act, 'fcurves') else [fc for l in act.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
P = Plans(sc, fps=FPS)
P.shot(0.0, 1.7, (0.7, -5.6, 1.45), (0.6, -5.2, 1.45), (0.2, 1.5, 1.2), lens=26, fstop=5.6)                                   # 1 large
P.shot(1.7, 2.4, (0.6, -0.95, 1.4), (0.55, -0.9, 1.38), (-0.05, -0.1, 0.8), lens=35, fstop=2.0)                                # 2 (insert)
P.shot(2.4, 3.5, (1.05, -0.95, 0.5), (0.98, -0.9, 0.58), (0.0, -0.55, 1.2), lens=26, fstop=2.8, focus=hf)                       # 3 contre-plongée
P.shot(3.5, 4.5, (-0.75, -3.3, 1.0), (-0.8, -3.12, 1.0), (-1.3, -1.9, 0.95), lens=40, fstop=2.8, focus=C._ob('enfant'))       # 4 gamin
P.shot(4.5, 5.7, (-1.62, -0.5, 1.45), (-1.5, -0.52, 1.42), (0.0, -0.55, 1.1), lens=30, fstop=4.0, focus=hf)                   # 5 (téléphone)
P.shot(5.7, 7.3, (-2.75, 1.15, 1.4), (-2.8, 1.27, 1.4), (-3.35, 2.7, 1.2), lens=32, fstop=2.8, focus=C._ob('couple_b'))       # 6 épaule
P.shot(7.3, 8.1, (1.05, -1.45, 1.3), (1.02, -1.4, 1.25), (0.9, -0.85, 0.3), lens=35, fstop=2.0)                               # 7 (insert pièce)
P.shot(8.1, 9.9, (3.45, -4.1, 1.3), (3.5, -3.9, 1.3), (3.55, -1.6, 1.1), lens=35, fstop=2.8, focus=C._ob('vendeur'))          # 8 café
P.shot(9.9, 10.9, (0.9, -0.05, 1.35), (0.86, -0.1, 1.33), (0.0, -0.6, 1.15), lens=42, fstop=2.0, focus=hf)                    # 9 gros plan
P.shot(10.9, 13.3, (1.9, -3.4, 1.2), (1.7, -3.1, 1.25), (0.2, -0.5, 1.3), lens=28, fstop=4.0, focus=hd)                       # 10 toi, bras levés, la gare applaudit
P.shot(13.3, D, (-2.3, -5.0, 3.6), (-2.9, -6.2, 4.4), (0.0, -0.5, 0.7), lens=24, fstop=8.0)                                   # 11 plongée
# toi au piano : de dos quand la caméra est derrière, de profil vers le clavier quand elle est devant
FACE = [(2.4, 3.5), (4.5, 5.7), (9.9, 10.9)]
def visible(ob, plages):
    cles = [(1, False)]
    for a, b in plages:
        cles += [(F(a), True), (F(b) - 1, True), (F(b), False)]
    for o in [ob] + list(ob.children):
        for f, v in sorted(cles):
            o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
visible(hf, FACE)
visible(hd, [(0.0, 2.4), (3.5, 4.5), (5.7, 9.9), (10.9, D + 0.1)])
C.installer()
# RÈGLE regards (méthode §17) : chacun regarde ce qui l'intéresse, cibles qui changent dans le temps
PIANO, CLAVIER = (0.0, -0.3, 1.1), (0.0, -0.2, 0.85)
CIBLES = {n: PIANO for n in ['enfant', 'filmeuse', 'client', 'clappeur', 'glace', 'bouquet', 'agent', 'kiosque', 'banc_tel', 'lecteur']}
CIBLES.update({'hero_face': CLAVIER, 'couple_a': [[0, 'couple_b'], [2.2, PIANO]], 'couple_b': [[0, PIANO], [5.8, 'couple_a'], [6.9, PIANO]],
               'vendeur': [[0, 'client'], [9.4, PIANO]], 'terrasse_a': [[0, 'terrasse_b'], [4.0, PIANO]], 'terrasse_b': [[0, 'terrasse_a'], [4.0, PIANO]],
               'marcheur4': 'marche', 'marcheur5': 'marche'})
CIBLES.update({n: [[0, 'marche'], [t1, PIANO]] for n, (a, b, t1) in MARCHE.items() if t1 < D})
for js in JS:
    C.orienter(CIBLES, js, N)
# contacts (méthode §18) : elle lui pose la main sur l'épaule ; le café passe de main à main
C.avancer('couple_b', [(5.7, 7.3)], metres=0.3)
mi = lambda f: (C.point_carte('vendeur', 300, 600) + C.point_carte('client', 300, 600)) / 2
C.atteindre(JS[0], [
    {'qui': 'couple_b', 'cible': ('couple_a', 385, 418), 't0': 5.95, 't1': 7.0, 'montee': 0.25, 'pose': True},
    {'qui': 'vendeur', 'cible': mi, 't0': 8.45, 't1': 9.3, 'montee': 0.3},
    {'qui': 'client', 'cible': mi, 't0': 8.65, 't1': 9.3, 'montee': 0.3},
], N)
if os.environ.get('REDESSINE', '1') == '1':
    for js in JS:
        subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js, K], check=True,
                       env=dict(os.environ, IMAGES=os.environ.get('FR', '')) if os.environ.get('FR') else None)   # seulement les images à rendre
C.recharger()
r = sc.render; r.resolution_x, r.resolution_y = 960, 540; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
sc.cycles.samples = 6
if os.environ.get('SAUVE'):
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/s15/s15.blend')
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
for f in [int(x) for x in os.environ.get('FR', '20,50,70,95,120,150,185,215,250,290,340').split(',')]:
    sc.frame_set(f); r.filepath = f'{out}/f{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
