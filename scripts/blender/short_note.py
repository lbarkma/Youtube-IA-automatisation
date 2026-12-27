"""Short Ifstorm fait main dans Blender : « Et si tu voyais la NOTE que chaque personne te donne ? »

Usage :
  python scripts/blender/short_note.py --ph <dossier ph> --out <dossier> --minutage <NAME.minutage.json>
         [--frames a-b] [--res 720x1280] [--samples 4] [--still t1,t2] [--envelope env.json]

Couloir de lycée fait main (casiers, portes de classe, néons, affiches, fenêtres au fond), persos TOI (toi_lib),
note au-dessus de chaque tête (panneau dessiné, toujours face à la caméra du plan), plans calés sur les répliques
du minutage de la voix (script data/shorts-blender/note_1.json).
"""
import argparse, math, os, random, sys, json
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FPS = 30
ap = argparse.ArgumentParser()
ap.add_argument('--ph', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--minutage', required=True)
ap.add_argument('--frames', default='')
ap.add_argument('--res', default='720x1280')
ap.add_argument('--samples', type=int, default=4)
ap.add_argument('--still', default='')
ap.add_argument('--blend', default='')
ap.add_argument('--envelope', default='')
A = ap.parse_args(sys.argv[1:])
random.seed(3)
import time as _time
_T0 = _time.time()
def tick(msg):
    print(f'[note] {_time.time() - _T0:7.1f}s {msg}', flush=True)

import toi_lib as L  # noqa: E402
L.init(A.ph, A.out, FPS, A.envelope)
from toi_lib import *  # noqa: E402,F401,F403
from toi_lib import _fcurves, _arms  # noqa: E402,F401
ENV = L.ENV

# ---------------------------------------------------------------- minutage des répliques (voix du CI)
MIN = json.load(open(A.minutage))
LINES = MIN['lines'] if isinstance(MIN, dict) and 'lines' in MIN else MIN
T = [(float(l['start']), float(l['end'])) for l in LINES]
DUR = (MIN.get('duration') if isinstance(MIN, dict) else None) or (T[-1][1] + 1.2)
NF = int(round(DUR * FPS))

def words(i):
    """Mots minutés de la réplique i : [(mot, début, fin)]."""
    w = LINES[i].get('words') or []
    return [(x.get('word') or x.get('text'), float(x['start']), float(x['end'])) for x in w]

def wt(i, needle, default=None):
    """Début du 1er mot de la réplique i qui contient needle (minuscules, sans ponctuation)."""
    for w, a, b in words(i):
        if needle in ''.join(ch for ch in w.lower() if ch.isalnum() or ch in "-'"):
            return a
    return T[i][0] if default is None else default

# ---------------------------------------------------------------- textes (PIL)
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
    f = font(sz or int(h * 0.5))
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - (sz or int(h * 0.5))) / 2 - (h * 0.12 if sub else 0)), text, font=f, fill=fg)
    if sub:
        f2 = font(int(h * 0.12), False); tw = d.textlength(sub, font=f2)
        d.text(((w - tw) / 2, h * 0.72), sub, font=f2, fill=fg)
    p = f'{TMP}/{name}.png'; im.save(p); return p

def plane_img(name, path, w, h, loc, rot, emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    o.data.materials.append(mat_image(name, path, emit))
    return o

# note au-dessus d'une tête : pastille blanche bordée d'encre, chiffre énorme coloré selon la note
NOTE_COL = {'-3': (200, 30, 40), '2': (225, 60, 50), '4': (235, 140, 40), '5': (230, 180, 30), '6': (120, 190, 50),
            '7': (60, 175, 70), '10': (40, 160, 70), '?': (90, 90, 110), '3': (225, 90, 50), '8': (50, 165, 70), '9': (45, 160, 70),
            '1': (210, 40, 45), '0': (200, 30, 40)}
def note_img(val, gold=False):
    w, h = 640, 400
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 14, w - 14, h - 14], radius=90, fill=(255, 255, 255, 255), outline=(22, 12, 50, 255), width=22)
    if gold:
        d.rounded_rectangle([40, 40, w - 40, h - 40], radius=70, outline=(255, 200, 40, 255), width=12)
    col = NOTE_COL.get(val, (40, 40, 60))
    big = font(250); small = font(120)
    t1 = val; t2 = '/10'
    w1 = d.textlength(t1, font=big); w2 = d.textlength(t2, font=small)
    x = (w - w1 - w2) / 2
    d.text((x, 52), t1, font=big, fill=col + (255,), stroke_width=6, stroke_fill=(22, 12, 50, 255))
    d.text((x + w1 + 6, 170), t2, font=small, fill=(40, 30, 70, 255))
    p = f'{TMP}/note_{val}{"_or" if gold else ""}.png'; im.save(p); return p

# ================================================================ SCÈNE
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = A.samples
sc.cycles.use_denoising = True
sc.cycles.adaptive_threshold = 0.05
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
sc.view_settings.exposure = float(os.environ.get('NOTE_EXPO', '0.6'))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93

# --- monde : cour du lycée derrière les fenêtres
world = bpy.data.worlds.new('w'); sc.world = world
wn = world.node_tree
env = wn.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(f'{A.ph}/hdri/school_quad.hdr')
bg = wn.nodes['Background']; bg.inputs['Strength'].default_value = 1.0
wn.links.new(env.outputs['Color'], bg.inputs['Color'])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(150)))
sun = bpy.context.active_object; sun.data.energy = 4.0; sun.data.angle = math.radians(2)
sun.data.color = (1.0, 0.9, 0.75)
L.set_sun((sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized())

# ---------------------------------------------------------------- couloir du lycée
XW = 2.3                 # demi-largeur
Y0, Y1 = -16.0, 12.0     # y > 0 = vers le fond (fenêtres)
H = 3.1
floor_m = mat_pbr('floor_tiles_08', scale=0.7, name='sol')
wall_m = mat_pbr('plastered_wall', scale=0.5, tint=hexc('#f4e6cc'), name='mur')
low_m = mat_basic('soubassement', hexc('#2e6f8e'), rough=0.6)
ceil_m = mat_basic('plafond', hexc('#f2efe8'), rough=0.9)
locker_m = mat_lines('casier', hexc('#2f6fd0'), 'coat', n=22.0, emit=0.3)
locker2_m = mat_lines('casier2', hexc('#e0a030'), 'coat', n=22.0, emit=0.3)
metal_m = mat_basic('poignee', hexc('#c8ccd4'), rough=0.3, metal=0.8)
door_m = mat_basic('porte', hexc('#a8643a'), rough=0.5)
frame_m = mat_basic('cadre', hexc('#f2f2f2'), rough=0.5)
glass_m = mat_basic('vitre', (0.8, 0.9, 1.0, 1), rough=0.05, alpha=0.25)
dark_m = mat_basic('noir', hexc('#1c1c22'), rough=0.5)

box('sol', (2 * XW + 0.4, Y1 - Y0, 0.2), (0, (Y0 + Y1) / 2, -0.1), floor_m)
box('plafond', (2 * XW + 0.4, Y1 - Y0, 0.15), (0, (Y0 + Y1) / 2, H + 0.07), ceil_m)
for side in (-1, 1):
    x = side * (XW + 0.15)
    box(f'mur_{side}', (0.3, Y1 - Y0, H), (x, (Y0 + Y1) / 2, H / 2), wall_m)
    box(f'soub_{side}', (0.05, Y1 - Y0, 1.0), (x - side * 0.15, (Y0 + Y1) / 2, 0.5), low_m)
    box(f'plinthe_{side}', (0.06, Y1 - Y0, 0.1), (x - side * 0.17, (Y0 + Y1) / 2, 0.05), dark_m)
box('mur_entree', (2 * XW + 0.4, 0.3, H), (0, Y0, H / 2), wall_m)

# fond : grande baie vitrée sur la cour (lumière du jour)
box('fond_bas', (2 * XW + 0.4, 0.3, 0.9), (0, Y1, 0.45), wall_m)
box('fond_haut', (2 * XW + 0.4, 0.3, 0.35), (0, Y1, H - 0.17), wall_m)
for k in range(5):
    x = -XW + k * (2 * XW / 4)
    box(f'meneau_{k}', (0.1, 0.32, H), (x, Y1, H / 2), frame_m)
box('traverse', (2 * XW + 0.4, 0.32, 0.08), (0, Y1, 1.9), frame_m)

# casiers en rangées (bleus, une rangée jaune), portes de classe entre les rangées
def lockers(side, y0, n, mat):
    x = side * (XW - 0.22)
    for i in range(n):
        y = y0 + i * 0.42
        box(f'cas_{side}_{y0}_{i}', (0.42, 0.4, 1.85), (x, y, 0.95), mat, bevel=0.01)
        box(f'casp_{side}_{y0}_{i}', (0.02, 0.06, 0.16), (x - side * 0.22, y + 0.12, 1.0), metal_m)
        for j in range(3):
            box(f'fente_{side}_{y0}_{i}_{j}', (0.015, 0.22, 0.02), (x - side * 0.215, y, 1.6 + j * 0.05), dark_m)
    box(f'cas_top_{side}_{y0}', (0.44, n * 0.42, 0.05), (x, y0 + (n - 1) * 0.21, 1.9), dark_m)

def door(side, y, num):
    x = side * (XW - 0.02)
    box(f'porte_{num}', (0.08, 1.0, 2.15), (x, y, 1.075), door_m, bevel=0.01)
    box(f'chambr_{num}', (0.1, 1.15, 2.25), (x + side * 0.02, y, 1.12), frame_m)
    box(f'hublot_{num}', (0.1, 0.32, 0.5), (x - side * 0.01, y + 0.2, 1.45), glass_m)
    box(f'poignee_{num}', (0.08, 0.14, 0.03), (x - side * 0.07, y - 0.36, 1.0), metal_m)
    p = sign_img(f'salle{num}', f'SALLE {num}', 400, 140, '#173a8a', (255, 255, 255))
    plane_img(f'plaque_{num}', p, 0.42, 0.15, (x - side * 0.05, y, 2.42), (math.pi / 2, 0, -side * math.pi / 2), emit=0.3)

for side in (-1, 1):
    lockers(side, -12.5, 12, locker_m)
    door(side, -6.6, 12 if side < 0 else 14)
    lockers(side, -5.6, 10, locker2_m if side > 0 else locker_m)
    door(side, -0.9, 16 if side < 0 else 18)
    lockers(side, 0.2, 14, locker_m)
    door(side, 6.6, 20 if side < 0 else 22)
    lockers(side, 7.6, 8, locker_m)

# affiches et panneau de liège
POST = [('BAL DE NOËL', '#c8302a', 'vendredi 19h · gymnase'), ('CLUB THÉÂTRE', '#7a3ac8', 'audition mercredi'),
        ('BAC BLANC', '#1e3d7a', 'lundi 8h · salle 12'), ('TOURNOI DE FOOT', '#1e7a3a', 'inscris-toi !'),
        ('SILENCE', '#e08a20', 'examens en cours')]
for k, (t_, col, sub) in enumerate(POST):
    side = -1 if k % 2 == 0 else 1
    y = -9.6 + k * 4.1
    p = sign_img(f'aff{k}', t_, 600, 820, col, (255, 255, 255), sz=80, sub=sub)
    x = side * (XW - 0.44)
    plane_img(f'affiche_{k}', p, 0.5, 0.68, (x - side * 0.005, y, 2.35), (math.pi / 2, 0, -side * math.pi / 2), emit=0.15)
box('liege', (0.04, 1.6, 0.9), (XW - 0.03, -3.3, 2.35), mat_basic('liege', hexc('#b98a5a'), rough=0.9))
for k in range(6):
    p = sign_img(f'papier{k}', ['NOTES', 'CANTINE', 'CDI', 'BUS', 'DÉLÉGUÉS', 'VOYAGE'][k], 300, 400,
                 ['#ffffff', '#fff4b0', '#d8f0ff', '#ffd8e0', '#e0ffd8', '#ffffff'][k], (40, 40, 60), sz=44)
    plane_img(f'papier_{k}', p, 0.32, 0.36, (XW - 0.055, -3.9 + (k % 3) * 0.55, 2.15 + (k // 3) * 0.42), (math.pi / 2, 0, math.pi / 2 + random.uniform(-0.06, 0.06)))

# néons au plafond (lumière froide douce) + horloge + poubelle + plantes + panneau sol mouillé
for k, y in enumerate(range(-14, 12, 3)):
    gltf_inst('mounted_fluorescent_lights', (0, y, H - 0.02), rot_z=math.pi / 2)
    bpy.ops.object.light_add(type='AREA', location=(0, y, H - 0.12), rotation=(0, 0, 0))
    l = bpy.context.active_object; l.data.energy = 110; l.data.size = 1.4; l.data.color = (1.0, 0.93, 0.84)
# soleil de fin de matinée par la grande baie du fond : lumière chaude qui découpe les persos (comme la verrière de la gare)
bpy.ops.object.light_add(type='AREA', location=(0, Y1 - 0.4, 1.7), rotation=(math.radians(90), 0, 0))
l = bpy.context.active_object; l.data.energy = 900; l.data.size = 4.4; l.data.size_y = 2.6; l.data.shape = 'RECTANGLE'; l.data.color = (1.0, 0.82, 0.6)
gltf_inst('wall_clock', (-XW + 0.04, -3.6, 2.55), rot_z=-math.pi / 2)
gltf_inst('metal_trash_can', (XW - 0.5, 3.2, 0))
gltf_inst('potted_plant_02', (-XW + 0.45, 10.8, 0), scale=1.4)
gltf_inst('potted_plant_04', (XW - 0.45, 10.8, 0), scale=1.4)
gltf_inst('WetFloorSign_01', (-1.2, 8.8, 0), rot_z=0.5)
gltf_inst('painted_wooden_bench', (XW - 0.42, 4.6, 0), rot_z=math.pi / 2)
tick('couloir')

# ================================================================ PERSONNAGES
hero = char('hero', '#2f9a4a', '#2a2f45', tall=1.06, strings='#e8f4e8')
lea = char('lea', '#e8503a', '#3a3a4a', tall=1.0, hair='long', hair_color='#2a1812', girl=True, jacket=True, blush=True)
theo = char('theo', '#2f5fe0', '#2a2f45', tall=1.05, hair='short', hair_color='#f0782a', strings='#fff4d8')
prof = char('prof', '#f4f4f4', '#3a3a4a', tall=1.28, hair='short', hair_color='#1a1410', wrinkles=True, jacket=True, scarf=None)
tick('héros')
EX_TOPS = ['#e05a3a', '#3a7ad0', '#8a4ad0', '#f0c030', '#2aa0a0', '#d04a8a', '#5a8a3a', '#a0522d', '#4a5ad0', '#e07a2a', '#7a7a8a', '#c03a3a']
EX_HAIR = [None, ('cap', '#1a3a8a'), ('long', '#3a2416'), ('long', '#e0b050'), ('bun', '#5a3a22'), ('short', '#1a1410'), ('cap', '#8a1a1a'), ('long', '#1a1410')]
extras = []
for i in range(12):
    hc = EX_HAIR[i % len(EX_HAIR)]
    kw = {}
    if hc and hc[0] == 'cap':
        kw['cap'] = hc[1]
    elif hc:
        kw['hair'] = hc[0]; kw['hair_color'] = hc[1]; kw['girl'] = hc[0] in ('long', 'bun')
    extras.append(char(f'el{i}', EX_TOPS[i % len(EX_TOPS)], ['#2a2f45', '#3a5a9a', '#4a4a52'][i % 3], tall=random.uniform(0.97, 1.08),
                       blush=(i % 3 == 0), jacket=(i % 4 == 3), strings=('#f4f4f4' if i % 4 == 1 else None), **kw))
tick('élèves')

# ================================================================ NOTES AU-DESSUS DES TÊTES
def hz(c):
    return 0.92 * c['s'] + c['hr'] * 0.92

LABELS = []      # (support, perso)
def note_label(c, timeline, gold_vals=(), size=0.36):
    """Panneau de note au-dessus de la tête de c : timeline = [(t, valeur)] ; « pop » à chaque changement."""
    hold = bpy.data.objects.new(c['root'].name + '_note', None); link(hold)
    hold.location = (0, 0, hz(c) + c['hr'] + 0.32)
    cn = hold.constraints.new('COPY_LOCATION'); cn.target = c['root']; cn.use_offset = True
    vals = []
    for _, v in timeline:
        if v not in vals:
            vals.append(v)
    objs = {}
    for v in vals:
        o = plane_img(f'{c["root"].name}_n{v}', note_img(v, v in gold_vals), size * 1.6, size, (0, 0, 0), (math.pi / 2, 0, 0), emit=0.9)
        o.parent = hold; o.location = (0, 0, 0)
        objs[v] = o
    show_timeline(objs, timeline)
    for t, v in timeline:
        if t <= 0.05:
            continue
        f = F(t)
        for ff_, s_ in ((f - 1, 1.0), (f, 0.55), (f + 3, 1.3), (f + 6, 0.92), (f + 9, 1.0)):
            hold.scale = (s_,) * 3; hold.keyframe_insert('scale', frame=max(1, ff_))
    LABELS.append((hold, c))
    return hold

# ================================================================ MISE EN SCÈNE (t en secondes, calé sur les répliques)
HERO = (0.35, -2.4)
LEA = (-0.45, -1.1)
THEO_A = (1.15, -3.1)
THEO_B = (-0.4, -4.4)
H2L = face_to(*HERO, *LEA); L2H = face_to(*LEA, *HERO)
s0, e0 = T[0]
END = DUR

# --- héros : face à Léa ; regard qui se retourne vers Théo à la fin
place(hero, 1, *HERO, H2L); pose(hero, 1, 'stand')
# --- Léa : cahiers dans les bras, lui fait un petit signe sur « Léa, ta crush »
place(lea, 1, *LEA, L2H); pose(lea, 1, 'cross')
pose(lea, F(T[1][0]), 'cross'); pose(lea, F(T[1][0] + 0.25), 'wave'); pose(lea, F(T[1][0] + 1.3), 'cross')
# --- Théo : arrive par derrière sur sa réplique de présentation, check avec le héros
place(theo, 1, 1.25, -8.5, 0); pose(theo, 1, 'stand')
walk(theo, max(0.1, T[2][0] - 1.6), T[2][0] + 0.2, (1.25, -8.5), THEO_A)
T2H = face_to(*THEO_A, *HERO)
place(theo, F(T[2][0] + 0.25), *THEO_A, T2H); pose(theo, F(T[2][0] + 0.25), 'stand')
tb = wt(2, 'dix', T[2][0] + 0.8)
pose(theo, F(tb - 0.2), 'stand'); pose(theo, F(tb + 0.1), 'shake_l'); pose(theo, F(tb + 0.9), 'shake_l'); pose(theo, F(tb + 1.2), 'stand')
pose(hero, F(tb - 0.2), 'stand'); pose(hero, F(tb + 0.1), 'shake'); pose(hero, F(tb + 0.9), 'shake'); pose(hero, F(tb + 1.2), 'stand')
tf = wt(2, 'fou', T[2][1] - 1.2)
T2L = face_to(*THEO_A, *LEA)
place(theo, F(tf - 0.1), *THEO_A, T2H); place(theo, F(tf + 0.15), *THEO_A, T2L)       # Théo regarde Léa, gêné
# Théo recule d'un pas pendant que tu aides Léa (il reste derrière toi)
place(theo, F(T[4][0]), *THEO_A, T2L)
walk(theo, T[4][0] + 0.1, T[4][0] + 1.0, THEO_A, THEO_B)
T2B = face_to(*THEO_B, *LEA)
place(theo, F(T[4][0] + 1.05), *THEO_B, T2B); pose(theo, F(T[4][0] + 1.05), 'stand')
# il croise les bras, puis s'en va au bout du couloir
pose(theo, F(T[9][0] + 0.3), 'stand'); pose(theo, F(T[9][0] + 0.7), 'cross')
place(theo, F(T[11][0]), *THEO_B, T2B)
THEO_GO = (-0.15, -8.3)
place(theo, F(T[11][0] + 0.35), *THEO_B, face_to(*THEO_B, *THEO_GO))
walk(theo, T[11][0] + 0.4, END, THEO_B, THEO_GO, steps_per_s=1.3)

# --- le prof de maths passe derrière Léa et te fusille du regard
PROF_A = (-0.95, 7.0); PROF_B = (-1.05, 0.2)
place(prof, 1, *PROF_A, face_to(*PROF_A, *PROF_B)); pose(prof, 1, 'stand')
walk(prof, max(0.1, T[3][0] - 1.4), T[3][0] + 0.6, PROF_A, PROF_B, steps_per_s=1.6)
P2H = face_to(*PROF_B, *HERO)
place(prof, F(T[3][0] + 0.65), *PROF_B, P2H); pose(prof, F(T[3][0] + 0.65), 'hips')
PROF_C = (-1.25, 9.5)
place(prof, F(T[4][0] + 0.3), *PROF_B, P2H)
walk(prof, T[4][0] + 0.4, T[4][0] + 4.5, PROF_B, PROF_C, steps_per_s=1.6)
place(prof, F(T[4][0] + 4.6), 30, 30, 0)        # sorti du couloir

# --- cahiers : UNE pile tenue contre la poitrine (bras croisés dessus), placée dans le monde image par image ;
#     elle tombe aux pieds du héros, il la ramasse, puis la rend à Léa de la main à la main (jamais de téléportation)
book_cols = ['#e04a4a', '#2f8ad0', '#f0c030']
def chest(c, pos, theta, dz=0.0):
    """Point devant la poitrine du perso (là où ses bras croisés tiennent la pile)."""
    s_ = c['s']
    return Vector((pos[0] + math.sin(theta) * 0.2 * s_, pos[1] - math.cos(theta) * 0.2 * s_, 0.6 * s_ + dz))
pile = bpy.data.objects.new('pile_cahiers', None); link(pile)
for k, col in enumerate(book_cols):
    bk = box(f'cahier_pile{k}', (0.25 - 0.015 * k, 0.035, 0.33 - 0.02 * k), (0, -0.04 * k, 0), mat_flat(f'cahier{k}', hexc(col), emit=0.45), bevel=0.006)
    bk.parent = pile
    outline(bk, 0.008)
def pile_at(f, c, pos, theta, dz=0.0):
    key_loc(pile, f, tuple(chest(c, pos, theta, dz))); key_rot(pile, f, (0.12, 0, theta))
t_drop = wt(4, 'tomber', T[4][0] + 1.8)
t_pick = wt(4, 'ramasser', T[4][1] - 0.8)
pile_at(1, lea, LEA, L2H); pile_at(F(t_drop) - 1, lea, LEA, L2H)
pose(lea, F(t_drop) - 1, 'cross'); pose(lea, F(t_drop + 0.12), 'hips'); pose(lea, F(t_drop + 0.6), 'stand')
lp = Vector(LEA); hp_ = Vector(HERO); dirlh = (hp_ - lp).normalized(); side_ = Vector((dirlh.y, -dirlh.x))
crouch = 0.33 * hero['s']
fl = []
for k, col in enumerate(book_cols):
    tgt = lp + dirlh * (0.95 + 0.1 * k) + side_ * (0.16 * (k - 1))
    bk = box(f'cahier_sol{k}', (0.25, 0.33, 0.03), (0, 0, 0), mat_flat(f'cahier{k}', hexc(col), emit=0.45), bevel=0.006)
    outline(bk, 0.008)
    c0 = chest(lea, LEA, L2H)
    key_loc(bk, F(t_drop), (c0.x, c0.y, c0.z)); key_rot(bk, F(t_drop), (1.2, 0.0, L2H))
    key_loc(bk, F(t_drop + 0.18 + 0.04 * k), ((c0.x + tgt.x) / 2, (c0.y + tgt.y) / 2, 0.3)); key_rot(bk, F(t_drop + 0.18 + 0.04 * k), (0.6, 0.3 * k, L2H + 0.4))
    key_loc(bk, F(t_drop + 0.36 + 0.05 * k), (tgt.x, tgt.y, 0.016 + 0.031 * k)); key_rot(bk, F(t_drop + 0.36 + 0.05 * k), (0, 0, L2H + 0.5 * k - 0.4))
    # ramassé : le cahier monte dans les mains du héros accroupi, un par un
    tp = t_pick + 0.35 + 0.25 * k
    hc = chest(hero, HERO, H2L, -crouch)
    key_loc(bk, F(tp), (tgt.x, tgt.y, 0.016 + 0.031 * k)); key_rot(bk, F(tp), (0, 0, L2H + 0.5 * k - 0.4))
    key_loc(bk, F(tp + 0.25), (hc.x, hc.y, hc.z)); key_rot(bk, F(tp + 0.25), (1.45, 0, H2L))
    show_timeline({'x': bk}, [(0, 'y'), (t_drop, 'x'), (tp + 0.25, 'y')])
    fl.append(bk)
t_full = t_pick + 0.35 + 0.25 * 2 + 0.25
show_timeline({'x': pile}, [(0, 'x'), (t_drop, 'y'), (t_full, 'x')])
for ch_ in pile.children:
    show_timeline({'x': ch_}, [(0, 'x'), (t_drop, 'y'), (t_full, 'x')])
# le héros s'accroupit, tend les mains vers les cahiers, se relève avec la pile contre lui
place(hero, F(t_pick - 0.1), *HERO, H2L)
key_loc(hero['root'], F(t_pick + 0.25), (HERO[0], HERO[1], -crouch))
for sd in (-1, 1):
    key_rot(hero['legs'][sd], F(t_pick - 0.1), (0, 0, 0)); key_rot(hero['legs'][sd], F(t_pick + 0.25), (-1.2, 0, 0))
    key_rot(hero['arms'][sd], F(t_pick - 0.1), POSE['stand']['arm'][sd])
    key_rot(hero['arms'][sd], F(t_pick + 0.3), _arms(1.35, 0.05, 0.25, 1.35, 0.05, 0.25)[sd])
    key_rot(hero['arms'][sd], F(t_full - 0.05), _arms(1.35, 0.05, 0.25, 1.35, 0.05, 0.25)[sd])
pose(hero, F(t_full), 'cross')
pile_at(F(t_full), hero, HERO, H2L, -crouch)
t_up0, t_up1 = T[5][0] + 0.3, T[5][0] + 0.7
key_loc(hero['root'], F(t_up0), (HERO[0], HERO[1], -crouch)); key_loc(hero['root'], F(t_up1), (HERO[0], HERO[1], 0))
for sd in (-1, 1):
    key_rot(hero['legs'][sd], F(t_up0), (-1.2, 0, 0)); key_rot(hero['legs'][sd], F(t_up1), (0, 0, 0))
pile_at(F(t_up0), hero, HERO, H2L, -crouch); pile_at(F(t_up1), hero, HERO, H2L)
# il s'approche et rend la pile en proposant le café (plan à deux) : main à la main, puis il recule
GIVE = tuple(hp_ - dirlh * 0.5)
tg0 = T[7][0] + 0.05; tg1 = tg0 + 0.6; th0 = tg1 + 0.15; th1 = th0 + 0.4
pile_at(F(tg0), hero, HERO, H2L)
walk(hero, tg0, tg1, HERO, GIVE, steps_per_s=1.8)
place(hero, F(tg1 + 0.03), *GIVE, H2L)
pose(hero, F(tg1 + 0.03), 'cross')
pile_at(F(tg1), hero, GIVE, H2L)
for sd in (-1, 1):
    key_rot(hero['arms'][sd], F(th0), _arms(1.3, 0.05, 0.1, 1.3, 0.05, 0.1)[sd])
    key_rot(lea['arms'][sd], F(th0), POSE['stand']['arm'][sd])
    key_rot(lea['arms'][sd], F(th1), _arms(1.3, 0.05, 0.1, 1.3, 0.05, 0.1)[sd])
mid_give = (chest(hero, GIVE, H2L) + chest(lea, LEA, L2H)) / 2
key_loc(pile, F(th0), tuple(chest(hero, GIVE, H2L))); key_loc(pile, F(th1), tuple(mid_give))
key_loc(pile, F(th1 + 0.3), tuple(chest(lea, LEA, L2H))); key_rot(pile, F(th1 + 0.3), (0.12, 0, L2H))
pose(lea, F(th1 + 0.3), 'cross'); pose(lea, F(T[12][0] + 0.5), 'cross')
pose(hero, F(th1 + 0.3), 'stand')
walk(hero, th1 + 0.4, th1 + 0.9, GIVE, HERO, steps_per_s=1.8)
place(hero, F(th1 + 0.95), *HERO, H2L); pose(hero, F(th1 + 0.95), 'stand')
for o in [pile] + fl:
    if o.animation_data:
        for fc in _fcurves(o):
            if fc.data_path in ('location', 'rotation_euler'):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
# fin : tu te retournes vers Théo
place(hero, F(T[9][0] + 0.2), *HERO, H2L)
place(hero, F(T[9][0] + 0.6), *HERO, face_to(*HERO, *THEO_B))
place(hero, F(T[11][0] + 0.2), *HERO, face_to(*HERO, *THEO_B))
place(hero, F(T[12][0]), *HERO, face_to(*HERO, -0.15, -8.0))
pose(hero, F(T[11][0] + 0.5), 'stand'); pose(hero, F(T[11][0] + 0.9), 'wave'); pose(hero, F(T[12][0]), 'stand')
# Léa salue de la main sur le choix final (« A : le café »)
pose(lea, F(T[12][0] + 0.5), 'cross'); pose(lea, F(T[12][0] + 0.9), 'wave'); pose(lea, F(T[12][1]), 'wave')

# --- visages (expressions + bouches) calés sur les répliques
def talking(t0, t1, open_k='talk', rest='smile'):
    tl = []; t = t0; st = None
    while t < t1:
        i = int(t * FPS)
        loud = ENV[i] > 0.5 if ENV and i < len(ENV) else int(t * 7) % 2 == 0
        s_ = open_k if loud else ('flat' if rest == 'smile' else rest)
        if s_ != st:
            tl.append((t, s_)); st = s_
        t += 1 / FPS
    tl.append((t1, rest))
    return tl

expr(hero, [(0, 'wide'), (T[0][0] + 1.0, 'shock'), (T[1][0] + 0.9, 'worried'), (T[2][0], 'happy'), (T[3][0] + 0.6, 'wince'),
            (T[4][0], 'focus'), (T[5][0], 'happy'), (T[5][0] + 1.0, 'proud'), (T[7][0], 'talkup'), (T[8][1], 'happy'),
            (T[9][0] + 0.6, 'shock'), (T[10][0], 'worried'), (T[11][0], 'worried'), (T[12][0], 'neutral')])
mouth_tl(hero, [(0, 'o'), (T[1][0] + 0.9, 'frown'), (T[2][0], 'grin'), (T[3][0] + 0.6, 'flat'), (T[4][0], 'smile'),
                (T[5][0], 'grin')] + talking(T[7][0] + 0.1, T[7][1] - 0.6, 'talk', 'smile') +
         [(T[8][1], 'grin'), (T[9][0] + 0.6, 'o'), (T[10][0], 'frown'), (T[12][0], 'flat')])
fx_tl(hero, [(0, 'none'), (T[3][0] + 0.6, 'sweat'), (T[4][0], 'none'), (T[9][0] + 0.6, 'sweat'), (T[12][0], 'none')])

expr(lea, [(0, 'neutral'), (T[1][0] + 0.3, 'happy'), (T[1][0] + 1.6, 'neutral'), (t_drop, 'wide'), (T[5][0], 'happy')] +
     brows_tl(T[6][0], T[6][1], 'happy', 'talkup')[1:] + [(T[7][0], 'wide'), (T[7][1] - 0.4, 'happy')] +
     brows_tl(T[8][0], T[8][1], 'happy', 'talkup')[1:] + [(T[9][0], 'happy'), (T[11][0], 'worried'), (T[12][0], 'happy')])
mouth_tl(lea, [(0, 'smile'), (t_drop, 'o'), (T[5][0], 'smile')] + talking(T[6][0], T[6][1], 'talk', 'smile') +
         [(T[7][0], 'o'), (T[7][1] - 0.4, 'grin')] + talking(T[8][0], T[8][1], 'talk', 'grin') + [(T[11][0], 'flat'), (T[12][0], 'smile')])

expr(theo, [(0, 'neutral'), (T[2][0], 'happy'), (tf, 'wide'), (tf + 0.8, 'happy'), (T[4][0], 'neutral'), (T[7][0], 'worried'),
            (T[9][0] + 0.4, 'angry'), (T[9][1] - 0.8, 'worried')] + brows_tl(T[10][0], T[10][1], 'worried', 'angry')[1:] +
     [(T[11][0], 'worried')])
mouth_tl(theo, [(0, 'smile'), (T[2][0], 'grin'), (tf, 'o'), (tf + 0.8, 'smile'), (T[4][0], 'flat'), (T[9][0] + 0.4, 'frown')] +
         talking(T[10][0], T[10][1], 'talk', 'frown') + [(T[11][0], 'frown')])
fx_tl(theo, [(0, 'none'), (tf, 'sweat'), (tf + 1.0, 'none'), (T[9][0] + 0.4, 'vein'), (T[10][0], 'none')])

expr(prof, [(0, 'annoyed'), (T[3][0] + 0.6, 'angry'), (T[4][0] + 0.4, 'annoyed')])
mouth_tl(prof, [(0, 'frown')])
fx_tl(prof, [(0, 'none'), (T[3][0] + 0.6, 'vein'), (T[4][0] + 0.4, 'none')])

# --- notes
tq = [wt(5, 'quatre', T[5][0] + 0.1), wt(5, 'cinq', T[5][0] + 0.6), wt(5, 'six', T[5][0] + 1.1)]
note_label(lea, [(0, '2'), (tq[0], '4'), (tq[1], '5'), (tq[2], '6'), (wt(7, 'sept', T[7][1] - 0.6), '7')])
td = [wt(9, 'dix', T[9][1] - 1.8), wt(9, 'cinq', T[9][1] - 1.1), wt(9, 'deux', T[9][1] - 0.5)]
note_label(theo, [(0, '10'), (td[1], '5'), (td[2], '2'), (wt(11, 'zéro', T[11][1] - 0.6), '0')], gold_vals=('10',))
note_label(prof, [(0, '-3')])

# --- élèves dans le couloir (devant leurs casiers, par deux, qui passent), chacun avec sa note
SPOTS = [(-1.45, 2.2, 1.3), (-1.4, 3.0, 2.2), (1.45, 1.4, -1.6), (1.4, 4.1, -1.2), (-1.35, 5.6, 1.5), (1.3, 6.4, -1.9),
         (-0.6, 9.2, 3.1), (0.5, 9.6, 2.9), (-1.45, -6.0, 1.5), (1.45, -5.2, -1.5), (-1.4, -10.0, 1.2), (1.4, -11.2, -1.4)]
EXN = ['6', '4', '8', '5', '3', '7', '9', '5', '4', '6', '8', '7']
for i, e in enumerate(extras):
    x, y, r = SPOTS[i]
    place(e, 1, x, y, r); pose(e, 1, ['stand', 'phone', 'cross', 'hips', 'stand', 'phone'][i % 6])
    expr(e, [(0, ['neutral', 'happy', 'smug', 'neutral', 'happy', 'focus'][i % 6])])
    note_label(e, [(0, EXN[i])], size=0.3)
    if i in (0, 2):   # deux élèves qui traversent le fond du couloir au début
        walk(e, 0.0, T[2][1], (x, y), (-x * 0.5, y + 4.0), steps_per_s=1.7)
# passants : le couloir vit tout le temps (élèves qui traversent au fond, dans les deux sens), comme le hall de la gare
PASS = []
for i in range(10):
    hc = EX_HAIR[(i + 3) % len(EX_HAIR)]
    kw = {}
    if hc and hc[0] == 'cap':
        kw['cap'] = hc[1]
    elif hc:
        kw['hair'] = hc[0]; kw['hair_color'] = hc[1]; kw['girl'] = hc[0] in ('long', 'bun')
    e = char(f'pa{i}', EX_TOPS[(i * 5) % len(EX_TOPS)], ['#2a2f45', '#3a5a9a', '#4a4a52'][i % 3], tall=random.uniform(0.97, 1.08),
             jacket=(i % 3 == 1), strings=('#f4f4f4' if i % 4 == 2 else None), **kw)
    note_label(e, [(0, ['5', '7', '3', '8', '6', '4', '9', '5', '6', '7'][i])], size=0.3)
    far = i < 6
    x = [-0.9, 0.8, -0.3, 1.0, 0.2, -1.0, 0.6, -0.6, 1.1, -0.2][i]
    ya, yb = ((10.5, 2.5) if i % 2 else (2.5, 10.5)) if far else ((-6.5, -13.0) if i % 2 else (-13.0, -6.5))
    t0 = (i * 1.7) % 6.0
    dur = abs(yb - ya) / 1.1
    t = -t0
    k = 0
    place(e, 1, x, ya, face_to(x, ya, x, yb)); pose(e, 1, 'stand')
    # les passants du premier plan quittent le couloir avant la fin (le dernier plan est filmé depuis leur côté)
    tend = END if far else T[9][0] - 0.3
    while t < tend and (far or t + dur <= tend):
        p0, p1 = ((x, ya), (x, yb)) if k % 2 == 0 else ((x, yb), (x, ya))
        walk(e, max(0.0, t), t + dur, p0, p1, steps_per_s=1.8)
        t += dur + 0.4; k += 1
    if not far:
        place(e, F(max(t, 0.1)), 40 + i, 40, 0)
    expr(e, [(0, ['happy', 'neutral', 'smug', 'happy', 'focus'][i % 5])])
    mouth_tl(e, [(0, ['grin', 'smile', 'smirk', 'talk', 'smile'][i % 5])])
    PASS.append(e)
_rl = random.Random(5)
for c in CHARS.values():
    ph = _rl.uniform(0, 6.28); per = _rl.uniform(2.6, 3.6); t = 0.0
    while t < END + 0.5:
        v = math.sin(ph + 2 * math.pi * t / per)
        c['body'].scale = (1 + 0.008 * v, 1 + 0.008 * v, 1 + 0.018 * v); c['body'].keyframe_insert('scale', frame=F(t))
        t += per / 4

# ================================================================ JEU D'ACTEUR (têtes, regards, poids, gestes sur les syllabes)
def pos_of(c, t):
    f = F(t)
    return (L._val(c['root'], 'location', 0, f), L._val(c['root'], 'location', 1, f))
def look_seq(seq):
    """seq = [(t, perso ou (x, y) ou None)] -> fonction t -> point regardé."""
    def f(t):
        cur = None
        for t_, w in seq:
            if t >= t_:
                cur = w
        if cur is None:
            return None
        return pos_of(cur, t) if isinstance(cur, dict) else cur
    return f
act(hero, 0.0, END, talk=[], free=[(0.0, tb - 0.25), (tb + 1.25, t_pick - 0.15), (th1 + 1.0, T[11][0] + 0.45)],
    look=look_seq([(0, lea), (T[2][0] - 0.3, theo), (tf, lea), (T[3][0] + 0.3, prof), (T[4][0] + 0.2, lea),
                   (T[9][0] + 0.5, theo), (T[12][0] + 1.5, lea), (T[12][0] + 3.0, theo)]), seed=1)
act(lea, 0.0, END, talk=[T[6], T[8]], free=[(t_drop + 0.65, th0 - 0.25)],
    look=look_seq([(0, hero), (T[3][0] + 0.3, prof), (T[4][0], hero), (T[11][0], theo), (T[12][0] + 0.5, hero)]), seed=2, energy=1.1)
act(theo, T[2][0] + 0.3, T[11][0] + 0.35, talk=[T[10]], free=[(T[4][0] + 1.1, T[9][0] + 0.25), (T[10][0] + 0.05, T[11][0] + 0.3)],
    look=look_seq([(0, hero), (tf, lea), (T[4][0] + 1.0, hero), (T[7][0], lea), (T[9][0], hero)]), seed=3, energy=1.35)
act(prof, T[3][0] + 0.7, T[4][0] + 0.3, look=look_seq([(0, hero)]), seed=4)
# élèves du couloir : ils discutent deux par deux (bouche, gestes, regards), puis regardent la scène quand Théo craque
for i, e in enumerate(extras):
    mate = extras[i ^ 1]
    rnd_ = random.Random(40 + i)
    wins = []; t = rnd_.uniform(0.0, 1.5) + (1.6 if i % 2 else 0.0)
    while t < END:
        d = rnd_.uniform(1.4, 2.6); wins.append((t, min(END, t + d))); t += d + rnd_.uniform(1.6, 3.0)
    walking = i in (0, 2)
    t_start = T[2][1] + 0.2 if walking else 0.0
    wins = [(a, b) for a, b in wins if a > t_start]
    free_ = [(t_start, END)] if i % 6 in (0, 4) else []
    lk = look_seq([(0, mate), (T[9][0] + 0.6 + 0.15 * i, theo), (T[11][0] + 1.0, mate)])
    act(e, t_start, END, talk=wins, free=free_, look=lk, seed=10 + i, energy=0.9)
    chatter(e, wins, 70 + i)
tick('animation')

# ================================================================ CAMÉRAS (9:16, coupes sur la voix)
SHOTS = []
def shot(t0, t1, p0, p1, look0, look1=None, lens=35, focus=None, fstop=2.8):
    cam_d = bpy.data.cameras.new(f'cam{len(SHOTS)}'); cam_d.lens = lens; cam_d.sensor_width = 36
    cam = bpy.data.objects.new(f'cam{len(SHOTS)}', cam_d); link(cam)
    tgt = bpy.data.objects.new(f'vise{len(SHOTS)}', None); link(tgt)
    for t, p, lk in ((t0, p0, look0), (t1, p1 or p0, look1 or look0)):
        key_loc(cam, F(t), p); key_loc(tgt, F(t), lk)
    for o in (cam, tgt):
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = focus or tgt; cam_d.dof.aperture_fstop = fstop
    m = sc.timeline_markers.new(f'p{len(SHOTS)}', frame=F(t0)); m.camera = cam
    SHOTS.append((t0, t1, cam, p0))
    return cam

def H_(c, pos):
    return (pos[0], pos[1], hz(c))

def ff(head, theta, yaw_deg, dist, dz=0.05, look_dz=-0.05):
    a = theta + math.radians(yaw_deg)
    return (head[0] + dist * math.sin(a), head[1] - dist * math.cos(a), head[2] + dz), (head[0], head[1], head[2] + look_dz)

def close(c, pos, theta, t0, t1, yaw=12, dist=1.25, push=0.12, up=0.2, lens=32, fstop=2.4):
    """Gros plan visage + note au-dessus (le haut du cadre garde la note) ; léger travelling avant."""
    hd = H_(c, pos)
    if c is not hero:      # la note au-dessus de la tête reste entière dans le cadre
        up = max(up, 0.28); dist = max(dist, 1.32)
    c0, l0 = ff(hd, theta, yaw, dist, dz=0.08)
    c1, _ = ff(hd, theta, yaw * 0.8, dist - push, dz=0.07)
    lk = (hd[0], hd[1], hd[2] + up)
    return shot(t0, t1, c0, c1, lk, lens=lens, fstop=fstop, focus=None)

LEA_H = H_(lea, LEA); HERO_H = H_(hero, HERO)
# L0 « Et si tu voyais la NOTE… »
a = s0; b = min(e0, s0 + 0.9)
close(lea, LEA, L2H, 0.0, b, yaw=-35, dist=1.15, up=0.28)
close(hero, HERO, H2L, b, b + 0.7, yaw=35, dist=0.95, up=0.12)
shot(b + 0.7, b + 1.7, (1.15, -3.9, 1.75), (1.05, -3.5, 1.72), (-0.3, 3.0, 1.45), lens=24, fstop=6)
_ax = Vector((HERO[0] - LEA[0], HERO[1] - LEA[1])).normalized(); _pp = Vector((-_ax.y, _ax.x))
if _pp.x < 0:
    _pp = -_pp
MID = Vector(((HERO[0] + LEA[0]) / 2, (HERO[1] + LEA[1]) / 2))
def two(t0, t1, z_look=1.2, dist=2.1):
    """Plan à deux (héros + Léa) en 9:16 : caméra sur le côté ouvert, objectif large pour garder les deux visages."""
    c0 = MID + _pp * dist; c1 = MID + _pp * (dist - 0.2)
    return shot(t0, t1, (c0.x, c0.y, 1.5), (c1.x, c1.y, 1.48), (MID.x, MID.y, z_look), lens=19, fstop=5)
two(b + 1.7, e0)
# L1 « Léa, ta crush : deux sur dix. »
t2 = wt(1, 'deux', T[1][1] - 0.7)
close(lea, LEA, L2H, e0, t2 + 0.45, yaw=-32, dist=1.3, up=0.25, lens=30)
close(hero, HERO, H2L, t2 + 0.45, T[2][0], yaw=35, dist=1.0, up=0.1)
# L2 Théo arrive, check ; « fou de Léa »
shot(T[2][0], tf, (0.95, -0.95, 1.5), (0.9, -1.1, 1.48), (0.75, -2.8, 1.25), lens=27, fstop=4)
close(theo, THEO_A, T2L, tf, T[3][0], yaw=-30, dist=1.2, up=0.22)
# L3 le prof
tm = wt(3, 'moins', T[3][1] - 0.8)
shot(T[3][0], tm, (0.25, -1.45, 1.55), (0.2, -1.2, 1.6), (-1.0, 2.5, 1.75), (-1.05, 0.6, 1.8), lens=30, fstop=3.5)
close(prof, PROF_B, P2H, tm, T[3][1] - 0.45, yaw=10, dist=1.45, up=0.25)
close(hero, HERO, H2L, T[3][1] - 0.45, T[4][0] + 0.45, yaw=35, dist=1.0, up=0.1)
# L4 les cahiers tombent, tu ramasses
two(T[4][0] + 0.45, t_pick, z_look=0.85, dist=2.5)
mid = ((HERO[0] + LEA[0]) / 2, (HERO[1] + LEA[1]) / 2)
shot(t_pick, T[5][0], (HERO[0] + 1.75, HERO[1] + 1.05, 1.1), (HERO[0] + 1.6, HERO[1] + 0.95, 1.05), (HERO[0] - 0.3, HERO[1] + 0.35, 0.45), lens=24, fstop=3)
# L5 « Quatre ! Cinq ! SIX ! »
close(lea, LEA, L2H, T[5][0], tq[1], yaw=-30, dist=1.3, up=0.32)
close(hero, HERO, H2L, tq[1], tq[2], yaw=35, dist=1.0, up=0.12)
close(lea, LEA, L2H, tq[2], T[6][0], yaw=-36, dist=1.2, up=0.3, push=0.2)
# L6 Léa « Merci… »
close(lea, LEA, L2H, T[6][0], T[7][0], yaw=-32, dist=1.75, up=-0.05, push=0.25)      # plan moyen : on voit ses gestes
# L7 le café ; « Sept ! »
ts = wt(7, 'sept', T[7][1] - 0.6)
two(T[7][0], ts)
close(lea, LEA, L2H, ts, T[8][0], yaw=-30, dist=1.3, up=0.3)
# L8 Léa « D'accord… à seize heures ? »
close(lea, LEA, L2H, T[8][0], T[9][0], yaw=-34, dist=1.0, up=0.1)
# L9 « derrière toi… Théo a tout vu » : par-dessus l'épaule de Léa, Théo au fond ; puis sa note s'effondre
shot(T[9][0], td[1], (-1.0, -0.85, 1.5), (-0.95, -1.15, 1.48), (-0.4, -4.4, 1.35), lens=34, fstop=2.2,
     focus=None)
close(theo, THEO_B, T2B, td[1], td[2], yaw=-25, dist=1.35, up=0.3)
close(theo, THEO_B, T2B, td[2], T[10][0], yaw=-15, dist=1.15, up=0.32, push=0.2)
# L10 Théo « Tu savais que je l'aimais… »
TH2H = face_to(*THEO_B, *HERO)
tmid = wt(10, 'fais', (T[10][0] + T[10][1]) / 2)
close(theo, THEO_B, TH2H, T[10][0], tmid - 0.1, yaw=-30, dist=1.8, up=-0.05, push=0.25)   # plan moyen : il décroise les bras et gesticule
close(theo, THEO_B, TH2H, tmid - 0.1, T[11][0], yaw=-8, dist=1.15, up=0.1)
# L11 il s'en va (de dos), sa note tombe à zéro
shot(T[11][0], T[12][0], (0.95, -2.7, 1.6), (0.75, -3.3, 1.55), (-0.38, -4.8, 1.2), (-0.3, -6.3, 1.2), lens=30, fstop=4)
# L12 le choix : Léa à gauche qui attend, Théo qui part à droite
shot(T[12][0], END + 0.1, (0.7, -10.6, 1.55), (0.65, -10.2, 1.55), (-0.1, -3.0, 1.15), (-0.1, -3.5, 1.15), lens=26, fstop=8)
sc.camera = SHOTS[0][2]
for _k in range(1, len(SHOTS)):
    assert SHOTS[_k][0] > SHOTS[_k - 1][0], f'plans dans le désordre : {SHOTS[_k - 1][0]:.2f} puis {SHOTS[_k][0]:.2f}'

# règle générale : un perso dont la tête est à moins de 0,4 m (+ rayon) de la caméra (il boucherait le plan) est écarté le temps du plan
FAR = (40.0, 40.0, 0.0)
for t0, t1, cam, p0 in SHOTS:
    for fr in (F(t0) + 1, F((t0 + t1) / 2), F(t1) - 1):
        sc.frame_set(fr)
        cp = cam.matrix_world.translation.copy()
        for c in list(CHARS.values()):
            hp = c['root'].matrix_world.translation + Vector((0, 0, hz(c)))
            if (hp - cp).length < 0.4 + c['hr']:
                r = c['root']
                print('[note] écarté', r.name, 'plan', round(t0, 2))
                sc.frame_set(F(t0) - 1); keep0 = r.location.copy()
                sc.frame_set(F(t1)); keep1 = r.location.copy()
                key_loc(r, F(t0) - 1, tuple(keep0)); key_loc(r, F(t0), FAR); key_loc(r, F(t1) - 1, FAR); key_loc(r, F(t1), tuple(keep1))
                for fc in _fcurves(r):
                    if fc.data_path == 'location':
                        for kp in fc.keyframe_points:
                            if F(t0) - 1 <= kp.co[0] <= F(t1):
                                kp.interpolation = 'CONSTANT'
# les notes regardent toujours la caméra du plan
for t0, t1, cam, p0 in SHOTS:
    sc.frame_set(F(t0) + 1)
    for hold, c in LABELS:
        lp = c['root'].matrix_world.translation
        key_rot(hold, F(t0), (0, 0, face_to(lp.x, lp.y, p0[0], p0[1])))
for hold, _ in LABELS:
    if hold.animation_data:
        for fc in _fcurves(hold):
            if fc.data_path == 'rotation_euler':
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'

with open(os.path.join(A.out, 'plans.json'), 'w') as fh:
    json.dump([[a_, b_] for a_, b_, _, _ in SHOTS], fh)
if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=A.blend)
tick('caméras')

def render_frame(f, path):
    sc.frame_set(f); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    tick(f'image {f}')

if os.environ.get('DBG'):
    exec(os.environ['DBG'])
    sys.exit(0)
if A.still:
    for t in [float(x) for x in A.still.split(',')]:
        render_frame(F(t), os.path.join(A.out, f'still_{t:05.2f}.jpg'))
else:
    a_, b_ = [int(x) for x in (A.frames or f'1-{NF}').split('-')]
    os.makedirs(os.path.join(A.out, 'frames'), exist_ok=True)
    for f in range(a_, b_ + 1):
        p = os.path.join(A.out, 'frames', f'{f:05d}.jpg')
        if not os.path.exists(p):
            render_frame(f, p)
