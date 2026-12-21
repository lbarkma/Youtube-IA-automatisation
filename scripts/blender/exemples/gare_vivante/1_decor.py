# Scène test : hall de gare façon TOI + piano + (option) cartes ; rend des vues fixes
import bpy, sys, os, math
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4])   # racine du dépôt (marche aussi sur GitHub)
sys.path.insert(0, REPO + '/scripts/blender')
import decor_hall_gare as D
PH = REPO + '/etsi/anim3d/ph'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_denoising = True
sc.cycles.adaptive_threshold = 0.05
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16
os.makedirs('/tmp/hall/tex', exist_ok=True)
D.hall(sc, PH, '/tmp/hall/tex')
D.lumiere_toi(sc, PH)
# piano droit (clavier vers -Y) + tabouret
laque = D.mat('laque', '#14101a', 0.12)
D.box('piano', (1.5, 0.6, 1.25), (0, 0.25, 0.65), laque, bevel=0.03)
D.box('piano_table', (1.56, 0.4, 0.06), (0, -0.15, 0.74), laque)
D.box('touches', (1.32, 0.16, 0.03), (0, -0.2, 0.78), D.mat('ivoire', '#f8f4ea', 0.3))
for i in range(22):
    if i % 7 not in (2, 6):
        D.box(f'noire_{i}', (0.025, 0.09, 0.03), (-0.63 + i * 0.06 + 0.03, -0.17, 0.805), laque)
D.box('pupitre', (0.8, 0.03, 0.25), (0, -0.04, 0.98), laque, rot=(0.25, 0, 0))
D.box('tabouret', (0.6, 0.35, 0.06), (0, -0.62, 0.48), laque, bevel=0.02)
for dx in (-0.25, 0.25):
    for dy in (-0.13, 0.13):
        D.box(f'pied_{dx}_{dy}', (0.04, 0.04, 0.46), (dx, -0.62 + dy, 0.23), laque)
p = D.panneau_img('/tmp/hall/tex', 'jouez', 'JOUEZ-MOI !', 800, 260, (216, 64, 47))
D.image('pancarte', p, 0.55, 0.18, (0.5, 0.56, 1.45), (math.pi / 2 - 0.1, 0, 0), emit=0.4)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/hall/hall.blend')
if os.environ.get('VUES'):
    from mathutils import Vector
    cam = bpy.data.objects.new('vcam', bpy.data.cameras.new('vcam')); sc.collection.objects.link(cam); sc.camera = cam
    r = sc.render; r.resolution_x, r.resolution_y = 640, 360; r.image_settings.file_format = 'JPEG'
    V = [('A', (0.7, -5.6, 1.45), (0.3, 3.0, 1.6), 28), ('B', (0.35, -3.1, 1.25), (0.95, -0.9, 1.16), 40), ('C', (-1.0, 6.0, 1.6), (0.0, -6.0, 1.8), 24), ('D', (5.0, -6, 1.7), (-3, 2, 2.5), 22)]
    for n, p_, t, l in V:
        cam.location = p_; cam.rotation_euler = (Vector(t) - Vector(p_)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l
        r.filepath = f'/tmp/hall/v_{n}.jpg'; bpy.ops.render.render(write_still=True); print('VUE', n, flush=True)
