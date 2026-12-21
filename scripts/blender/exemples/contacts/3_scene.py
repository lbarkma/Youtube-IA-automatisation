# Usage : FR=1,2,...,96 python 3_scene.py A <sortie>   (A = la seule caméra : 2 plans enchaînés)
# Test contacts : main posée sur l'épaule (plan 1) et gobelet passé de main à main (plan 2)
import bpy, sys, os, math, subprocess, json
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4])   # racine du dépôt (marche aussi sur GitHub)
from mathutils import Vector
sys.path.insert(0, REPO + '/scripts/blender')
bpy.ops.wm.open_mainfile(filepath='/tmp/hall/hall.blend')
from plans_toi import Plans
from cartes_toi import Cartes
sc = bpy.context.scene
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
FPS = 24; D = 4.0; N = int(D * FPS); K = '/tmp/ct/cards'; JS = '/tmp/ct/pres.json'
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
if not os.path.isdir(f'{K}/lui') or os.environ.get('REDESSINE') == '1':
    subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', JS, K], check=True)
C = Cartes(sc)
pos = {'lui': (-3.5, 2.6), 'elle': (-2.85, 2.35), 'vendeur': (2.9, -2.2), 'client': (3.75, -2.0)}
for n, (x, y) in pos.items():
    C.carte(n, f'{K}/{n}', (x, y, 0))
P = Plans(sc, fps=FPS)
P.shot(0.0, 2.0, (-3.0, 0.2, 1.35), (-3.05, 0.35, 1.35), (-3.2, 2.5, 1.15), lens=35, fstop=2.8, focus=C._ob('elle'))
P.shot(2.0, D, (3.2, -4.6, 1.3), (3.25, -4.4, 1.3), (3.3, -2.1, 1.1), lens=35, fstop=2.8, focus=C._ob('vendeur'))
C.installer()
C.orienter({'lui': 'elle', 'elle': 'lui', 'vendeur': 'client', 'client': 'vendeur'}, JS, N)
C.avancer('elle', [(0.0, 2.0)], metres=0.4)
mi = lambda f: (C.point_carte('vendeur', 300, 600) + C.point_carte('client', 300, 600)) / 2   # les deux mains se rejoignent
C.atteindre(JS, [
    {'qui': 'elle', 'cible': ('lui', 385, 418), 't0': 0.45, 't1': 1.7, 'montee': 0.25, 'pose': True},
    {'qui': 'vendeur', 'cible': mi, 't0': 2.45, 't1': 3.1, 'montee': 0.3},
    {'qui': 'client', 'cible': mi, 't0': 2.6, 't1': 3.1, 'montee': 0.3},
], N)
subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', JS, K], check=True)
C.recharger()
r = sc.render; r.resolution_x, r.resolution_y = 960, 540; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
sc.cycles.samples = 6
bpy.ops.wm.save_as_mainfile(filepath='/tmp/ct/ct.blend')
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
for f in [int(x) for x in os.environ.get('FR', '6,24,40,60,70,78,90').split(',')]:
    sc.frame_set(f); r.filepath = f'{out}/f{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
