# 1re minute de « Dans cette VILLE, la GRAVITÉ s'inverse chaque nuit à MINUIT… », montée comme TOI (21/12).
# Usage : FR=1,2,... python 3_scene.py A <sortie>   (une caméra par plan, coupes par marqueurs)
# Avant : python 0_minutage.py ; python 1_decor.py (/tmp/grav/decor.blend) ; python 2_persos.py (cartes + objets).
# Tous les temps viennent de minutage.json (T[i] = début de la réplique i, E[i] = fin) : la voix réelle recalera tout.
import bpy, sys, os, math, subprocess, json, random
from pathlib import Path
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = str(Path(HERE).parents[3])
sys.path.insert(0, REPO + '/scripts/blender')
bpy.ops.wm.open_mainfile(filepath='/tmp/grav/decor.blend')
from plans_toi import Plans
from cartes_toi import Cartes, PX
import decor_rue_minuit as R
import decor_hall_gare as DG
M = json.load(open(os.path.join(HERE, 'minutage.json')))
T = [l['t0'] for l in M['lignes']]; E = [l['t1'] for l in M['lignes']]; D = M['duree']
MINUIT, AUBE = E[5], T[12]
FIN0 = T[11]   # fin de la scène 0 = début du plan suivant (jamais E[i] + marge : trou entre deux plans → image vide)
OUV = 1.9     # plan 1 = la règle montée en image (la rue après minuit), avant le compte à rebours
sc = bpy.context.scene
# 22/12 vitesse : le décor fixe (7 000 objets) dans une collection à part, EXCLUE pendant la mise en scène. Chaque frame_set
# (regards, contacts) ne recalcule plus que les persos et les objets animés ; elle est rebranchée juste avant le rendu.
FIXE = bpy.data.collections.new('decor_fixe'); sc.collection.children.link(FIXE)
for ob_ in list(sc.collection.objects):
    if ob_.type == 'MESH' and not ob_.name.startswith(('aig_', 'cui_porte')):
        FIXE.objects.link(ob_); sc.collection.objects.unlink(ob_)
bpy.context.view_layer.layer_collection.children['decor_fixe'].exclude = True
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
FPS = 24; N = int(round(D * FPS)); F = lambda t: int(round(t * FPS)) + 1
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
K = '/tmp/grav/cards'; JS = ['/tmp/grav/p/pres.json', '/tmp/grav/p/loin.json']; SPR = '/tmp/grav/spr'
FLASH = (T[18] + 1.9, E[18] + 0.2)     # pensée : Papa marche la nuit sur le Filet
R.ciel(sc, '/tmp/grav/decor', [(0, 'nuit'), (AUBE, 'aube'), (FLASH[0], 'nuit'), (FLASH[1], 'aube')], FPS)


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    a = ad.action
    return list(a.fcurves) if hasattr(a, 'fcurves') else [fc for l in a.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]


def interp(ob, mode='CONSTANT', chemin=None):
    for fc in _fcurves(ob):
        if chemin is None or fc.data_path == chemin:
            for kp in fc.keyframe_points:
                kp.interpolation = mode


def poser(ob, cles, mode='CONSTANT'):
    """cles = [(t, (x, y, z)), …] : la carte saute à sa place au début de chaque plan (CONSTANT) ou glisse (LINEAR)."""
    fr = set()
    vus = [F(t) for t, _ in cles]   # RÈGLE : deux clés sur la même image = la 2e écrase la 1re (objet qui file ailleurs)
    assert len(vus) == len(set(vus)), f"{ob.name} : deux clés sur la même image {sorted(f for f in vus if vus.count(f) > 1)}"
    for t, p in cles:
        ob.location = p; ob.keyframe_insert('location', frame=F(t)); fr.add(F(t))
    for fc in _fcurves(ob):
        if fc.data_path == 'location':
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in fr:
                    kp.interpolation = mode


def visible(ob, plages):
    cles = [(1, False)]
    for a, b in plages:
        cles += [(F(a), True), (F(b) - 1, True), (F(b), False)]
    for o in [ob] + list(ob.children):
        for f, v in sorted(cles):
            o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)


def point_dessin(dx, dy, yaw_deg, tete_en_bas=False, miroir=False):
    """Décalage monde d'un point du dessin (px 600 × 1000, centre 300, semelles 975) par rapport aux pieds de la carte.
    miroir = carte retournée (scale.x = -1)"""
    Mx = Euler((0, math.pi if tete_en_bas else 0, math.radians(yaw_deg))).to_matrix()
    return Mx @ Vector(((dx - 300) * PX * (-1 if miroir else 1), 0, (975 - dy) * PX))


def accroche(dx, dy, cible, yaw_deg, tete_en_bas=False, miroir=False):
    """Où poser les pieds pour que le point (dx, dy) du dessin tombe sur `cible` (main sur la poignée, etc.)."""
    return tuple(Vector(cible) - point_dessin(dx, dy, yaw_deg, tete_en_bas, miroir))


MAIN_HAUTE = (106, 137)    # main du bras levé (« victoire », bras gauche de l'image)
MAIN_TENDUE = (587, 444)   # main du bras tendu (« tend », bras droit de l'image)
P47 = (-4.40, 0.0, 1.15)   # poignée 47 (façade gauche)
DESSIN = not os.path.isdir(f'{K}/hero_pend')
if DESSIN:   # 1er passage : une image par perso suffit pour poser les cartes
    for js in JS:
        cfg = json.load(open(js)); cfg['duree'] = 1 / FPS; json.dump(cfg, open(js + '.1.json', 'w'))
        subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js + '.1.json', K], check=True)
C = Cartes(sc)
CAR = {}
def carte(n, pos=(0, -200, 0), fixe=None, bas=False, ombre=0.75):
    ob = C.carte(n, f'{K}/{n}', pos, face_camera=fixe is None, yaw_deg=fixe or 0, ombre=0 if bas else ombre)
    if bas:
        ob.rotation_euler = (0, math.pi, math.radians(fixe or 0))
    CAR[n] = ob
    return ob

# ===================================================================================== scène 0 : la rue, 23 h 59 → minuit
G, Dr = 90.0, -90.0          # cartes fixes face à la rue : façade gauche (regarde +x) / façade droite (regarde -x)
hc = carte('hero_court', (-1.4, -8.5, 0))
def tient_47(cam):
    """Pieds du héros debout pour que sa main tendue soit SUR la poignée 47, vue par une caméra en `cam` (la carte la regarde)."""
    p = Vector((-3.9, -0.5, 0))
    for _ in range(30):
        yaw = math.degrees(math.atan2(cam[0] - p.x, p.y - cam[1])); p = Vector(accroche(*MAIN_TENDUE, (P47[0] + 0.14, P47[1] + 0.1, P47[2]), yaw))
    return tuple(p)
poser(hc, [(0, (-1.4, -8.5, 0)), (T[1], (-1.4, -8.5, 0)), (E[4], (-3.75, -0.85, 0))], 'LINEAR')
poser(hc, [(T[5], tient_47((-2.3, 0.8, 1.45))), (MINUIT, (-3.75, -0.95, 0)), (T[7], tient_47((-1.2, 0.9, 0.5)))])   # caméras du côté +y de la poignée : de l'autre côté, le corps serait dans le mur
print('hero 47', tient_47((-2.3, 0.8, 1.45)), tient_47((-1.2, 0.9, 0.5)))
lc = carte('lila_court', (-0.6, -4.0, 0))
poser(lc, [(0, (-0.6, -4.0, 0)), (T[1], (-0.6, -4.0, 0)), (E[2] + 0.3, (-1.2, 1.2, 0)), (T[3] + 1.6, (-1.2, 1.2, 0)), (MINUIT, (-2.4, -0.2, 0))], 'LINEAR')
DECOLLE = T[7] + 1.25          # « Tu attrapes sa cheville » : le héros se retourne, accroché
DECOL = Vector((0.15, 0, 0))   # cartes à ≥ 0,15 m de la façade : à 0,05 m, vitres et encadrements les coupaient (volets ouverts : 30 cm, donc jamais de volet à côté d'une poignée TENUE)
HP0 = tuple(Vector(accroche(*MAIN_HAUTE, P47, G, True)) + DECOL + Vector((0, 0.15, 0.05)))   # la carte est devant la barre : décalée pour que la main tombe dessus vue des caméras
hp = carte('hero_pend', HP0, fixe=G, bas=True)
poser(hp, [(0, HP0)])
CHEVILLE = Vector(HP0) + point_dessin(*MAIN_TENDUE, G, True)
lv = carte('lila_vole', (-3.0, -0.5, 0), fixe=G, ombre=0)
LV_FIN = (CHEVILLE.x - 0.06, CHEVILLE.y - 0.06, CHEVILLE.z - 0.12)   # Lila DERRIÈRE la main (sinon ses jambes cachent la main qui la tient)
poser(lv, [(T[7], (-3.3, -1.5, 0.0))], 'LINEAR'); poser(lv, [(DECOLLE, LV_FIN)])
gar = carte('garnier', (R.GARNIER[0] + 0.35, R.GARNIER[1], -0.05), fixe=Dr, ombre=0)
visible(hc, [(OUV, DECOLLE)]); visible(lc, [(OUV, T[7])]); visible(hp, [(DECOLLE, FIN0)]); visible(lv, [(T[7], FIN0)])
visible(gar, [(0, FIN0)])
# voisins accrochés (debout avant minuit, tête en bas après)
VOIS = [('v_boulanger', 1, 8.4), ('v_dame', 1, 3.6), ('v_mere', 1, -6.0), ('v_papi', -1, 4.8), ('v_ado', -1, -8.4), ('v_chien', -1, 10.8)]
# 21/12 cartes à 40° du bout de la rue (pas à plat contre la façade : vues de profil, elles disparaissaient) ; la main
# côté mur, le corps côté rue : façade gauche = carte retournée en miroir, façade droite = carte normale.
# (une carte en miroir par scale.x = -1 montre son DOS, transparent : façade gauche = dessin avec l'autre bras, cf. 2_persos.py)
for n, cote, y in VOIS:
    yaw, mir = (40.0, True) if cote < 0 else (-40.0, False)
    poig = (cote * (R.XF - 0.06), y, 1.15)
    d = carte(n + '_d', accroche(*MAIN_TENDUE, poig, yaw, miroir=mir), fixe=yaw)
    p = carte(n + '_p', accroche(*MAIN_HAUTE, poig, yaw, True, miroir=mir), fixe=yaw, bas=True)
    visible(d, [(OUV, MINUIT)]); visible(p, [(0, OUV), (MINUIT, FIN0)])   # plan 1 : la règle en image (tête en bas)

# ballon rouge de Lila (s'échappe vers le haut, puis file vers le Filet à minuit)
ballon = DG.sphere('ballon', 0.22, (0, 0, 0), DG.mat('ballon', '#e8303a', 0.25)); ballon.scale = (1, 1, 1.18)
fil = DG.cyl('ballon_fil', 0.006, 0.9, (0, 0, -0.66), DG.mat('fil', '#2b2470', 0.5)); fil.parent = ballon
poser(ballon, [(0, (-0.5, -3.4, 2.0)), (T[1], (-0.5, -3.4, 2.0)), (E[2] + 0.3, (-1.0, 2.0, 2.7)), (T[3] + 1.6, (-1.1, 2.4, 3.1)),
               (MINUIT, (-1.6, 1.0, 3.6)), (MINUIT + 4.0, (-2.0, 1.4, 48.0))], 'LINEAR')
# glace : tenue par Lila (dessinée dans sa main) jusqu'au décollage, puis objet 3D qui file au Filet ; à 6 h elle retombe
cornet = DG.mat('cornet', '#e0a860', 0.7, emit='#e0a860', emit_str=0.25); boule = DG.mat('boule', '#f4a6c0', 0.5, emit='#f4a6c0', emit_str=0.3)   # objet vedette : lisible la nuit
glace = bpy.data.objects.new('glace', None); sc.collection.objects.link(glace)
gc = DG.cyl('glace_cornet', 0.05, 0.16, (0, 0, -0.08), cornet, n=12); gc.parent = glace
for v in gc.data.vertices:   # un CORNET est un cône (pointe en bas), pas un cylindre : sinon on voit une boîte sur la casquette
    k = 0.18 if v.co.z < 0 else 1.1; v.co.x *= k; v.co.y *= k
gb = DG.sphere('glace_boule', 0.07, (0, 0, 0.02), boule); gb.parent = glace
glace.scale = (1.8, 1.8, 1.8)   # objet vedette : lisible en plan large
FILET_GLACE = (-3.3, 0.4, R.Z_FILET + R._onde(-3.3, 0.4) - 0.25)
GERARD = (-2.2, 2.2, 0)
CASQUETTE = (GERARD[0], GERARD[1], 1.66)   # haut de la casquette dessinée (~y 125 px)
CHUTE = T[14] + 1.25
# vitesse constante pendant les plans où on la suit (8 m/s : la caméra la garde au centre), plus vite hors champ
G0 = Vector(LV_FIN[:2] + (LV_FIN[2] + 1.2,)); GF = Vector(FILET_GLACE); GC = Vector(CASQUETTE)
GHAUT = G0 + Vector((0, 0, 12.0)); GBAS = GC + Vector((0, 0, 8.0 * (CHUTE - T[14])))
T_HAUT = T[9] - 0.05 + 1.55; T_FIL = T_HAUT + (GF - GHAUT).length / 40.0   # hors champ entre les plans 18 et 19 : vite, pour qu'elle arrive au Filet au début du plan 19
T_DEP = T[14] - (GF - GBAS).length / 20.0
assert T_FIL < T_DEP
poser(glace, [(0, (0, -300, 0)), (T[9] - 0.05, tuple(G0)), (T_HAUT, tuple(GHAUT)), (T_FIL, tuple(GF)), (T_DEP, tuple(GF)),
              (T[14], tuple(GBAS)), (CHUTE, tuple(GC))], 'LINEAR')
interp(glace, 'LINEAR')
for fc in _fcurves(glace):
    for kp in fc.keyframe_points:
        if (kp.co.x - 1) / FPS < T[9] - 0.06: kp.interpolation = 'CONSTANT'
glace.rotation_euler = (0, 0, 0); glace.keyframe_insert('rotation_euler', frame=F(0))
glace.rotation_euler = (0, math.pi, 0); glace.keyframe_insert('rotation_euler', frame=F(CHUTE - 4.6))   # retombe la boule en bas
interp(glace, 'CONSTANT', 'rotation_euler')
# RÈGLE objets mous (physique_toi) : à l'impact la boule s'écrase sur la casquette, le cornet s'enfonce, des gouttes
# roses jaillissent et coulent (boule retournée : son +Z local pointe vers la casquette)
from physique_toi import ecraser, suivre, eclaboussures
suivre(gc, ecraser(gb, F(CHUTE), 0.07, axe=2, signe=+1))
eclaboussures('glace_goutte', GC + Vector((0, 0, 0.02)), 0.17, boule, F(CHUTE), n=7, taille=0.03, coulure=0.18)
# horloge : 23 h 59 min 50 s → minuit, puis 6 h 00 → 6 h 05
def heure(t, h, m, s):
    # angles CONTINUS (secondes depuis 0 h) : avec h % 12, 23 h 59 → 0 h faisait faire un tour complet à l'envers aux aiguilles
    T_ = h * 3600 + m * 60 + s
    a = {'aig_h': (T_ / 3600) * math.pi / 6, 'aig_m': (T_ / 60) * math.pi / 30, 'aig_s': T_ * math.pi / 30}   # angle + = sens des aiguilles vu de face (-y)
    for n, v in a.items():
        o = bpy.data.objects[n]; o.rotation_euler = (0, v, 0); o.keyframe_insert('rotation_euler', frame=F(t))
heure(0, 23, 59, 47); heure(MINUIT, 24, 0, 0); heure(AUBE - 0.01, 6, 0, 0); heure(D, 6, 0, 40)
for n in ('aig_h', 'aig_m', 'aig_s'):
    for fc in _fcurves(bpy.data.objects[n]):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR' if kp.co.x < F(MINUIT) + 1 else 'CONSTANT'
# eau de l'arrosoir qui MONTE dans la figure de Madame Garnier (minuit + 0,4 s → T[6] + 2)
eau_m = DG.mat('eau', '#5ec8ff', 0.05, emit='#8ad8ff', emit_str=0.6)
bec = Vector(R.GARNIER + (0,)) + Vector((0.2, -0.62, 1.22)); visage = Vector(R.GARNIER + (0,)) + Vector((0.2, 0.0, 1.68))
rnd = random.Random(3)
for k in range(18):
    g = DG.sphere(f'goutte_{k}', rnd.uniform(0.04, 0.07), (0, 0, 0), eau_m)
    t0 = T[6] + 0.2 + k * 0.2; t1 = t0 + 0.55   # tout le long de la réplique (plan 13 compris)
    j = Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.03, 0.03)))
    poser(g, [(0, (0, -300, 0)), (t0 - 1 / FPS, (0, -300, 0)), (t0, tuple(bec + j)), (t1, tuple(visage + j * 2)), (t1 + 1 / FPS, (0, -300, 0))])   # ±1 image : à ±0,01 s, deux clés tombaient sur la même image et la goutte filait à y = -300
    for fc in _fcurves(g):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR' if abs((kp.co.x - 1) / FPS - t0) < 0.5 / FPS else 'CONSTANT'

# ===================================================================================== scène 1 : la nuit chez Garnier, puis 6 h
# 1a dehors : Garnier tire le héros par le poignet, Lila tient sa main (chaîne tête en bas devant la fenêtre)
gt = carte('garnier_tire', (R.GARNIER[0] + 0.12, R.GARNIER[1] + 0.25, 0.2), fixe=Dr, ombre=0)   # sur un tabouret, au milieu de la fenêtre
visible(gt, [(T[11], T[11] + 2.3)])
# hero_pend / lila_vole déplacés devant la fenêtre pour ce plan
# 22/12 : la main du héros est posée SUR celle de Madame Garnier, et les cartes sont à 65 cm devant la façade : trop près,
# elles traversaient le mur (Lila coupée en deux)
MAIN_G = Vector((R.GARNIER[0] + 0.12, R.GARNIER[1] + 0.25, 0.2)) + point_dessin(*MAIN_TENDUE, Dr)
FEN = (R.GARNIER[0] - 0.65, MAIN_G.y - 0.02, MAIN_G.z + 0.02)
poser(hp, [(T[11], accroche(*MAIN_HAUTE, FEN, G, True))])
poser(lv, [(T[11], tuple(Vector(accroche(*MAIN_HAUTE, FEN, G, True)) + point_dessin(*MAIN_TENDUE, G, True) + Vector((0.08, 0, -0.1))))])   # 8 cm derrière sa main : deux cartes dans le MÊME plan = l'une devient transparente
visible(hp, [(DECOLLE, FIN0), (T[11], T[11] + 2.3)]); visible(lv, [(T[7], FIN0), (T[11], T[11] + 2.3)])
# 1b dedans : tout le monde dort sur le plafond matelassé (cartes à plat, face vers le sol)
gx, gy = R.GARNIER
for n, p in (('hero_dort', (gx + 0.9, gy + 0.95, 2.62)), ('lila_dort', (gx + 1.6, gy + 0.86, 2.63)), ('garnier_dort', (gx + 2.35, gy + 0.95, 2.61))):   # pieds avant les pots suspendus (y + 1,2)
    o = carte(n, p, fixe=0, ombre=0); o.rotation_euler = (math.radians(90), 0, 0)   # à plat, visage vers le sol, tête vers -y (dans la pièce)
    visible(o, [(T[11] + 2.3, E[11] + 0.35)])
# la lampe de la pièce est à 70 cm du visage de Lila couchée au plafond : elle la brûlait (toute blanche) → reculée le temps de ces plans
la = bpy.data.objects['garnier_lampe']
for t_, dy_ in ((0, 0.0), (T[11] + 2.3, -0.45), (E[11] + 0.35, 0.0)):
    la.location = (gx + 1.6, gy + dy_, 2.3 if dy_ == 0 else 1.9); la.keyframe_insert('location', frame=F(t_))
interp(la)
# 6 h : la pluie (chaussettes, ballons, chats, trampoline) + objets déjà tombés
rnd = random.Random(6)
def tombe(o, x, y, t0, vitesse=11.0, z0=50.0, sol=0.15, tour=0.0):
    t1 = t0 + (z0 - sol) / vitesse
    poser(o, [(0, (0, -300, 0)), (AUBE - 1 / FPS, (0, -300, 0)), (AUBE, (x, y, z0 + (t0 - AUBE) * vitesse)), (t1, (x, y, sol))], 'LINEAR')
    for fc in _fcurves(o):
        for kp in fc.keyframe_points:
            if (kp.co.x - 1) / FPS < AUBE - 0.005: kp.interpolation = 'CONSTANT'
    if tour:
        o.rotation_euler.y = 0; o.keyframe_insert('rotation_euler', frame=F(AUBE)); o.rotation_euler.y = tour; o.keyframe_insert('rotation_euler', frame=F(t1))
        interp(o, 'LINEAR', 'rotation_euler')
def sprite(nom, png, h):
    o = C.carte(nom, png, (0, -300, 0), face_camera=True, ombre=0); s = h / (1000 * PX); o.scale = (s, 1, s); return o
PLUIE = []
for k in range(26):
    kind = rnd.choice(['chaussette0', 'chaussette1', 'chaussette2', 'ballon', 'ballon', 'chat0'])
    x, y = rnd.uniform(-2.8, 2.8), rnd.uniform(-10, 16); t0 = AUBE + rnd.uniform(0.2, 4.5)
    if kind == 'ballon':
        o = DG.sphere(f'pluie_b{k}', 0.2, (0, 0, 0), DG.mat(f'bal{k%4}', ['#e8303a', '#3f8fd0', '#f2c12e', '#4ab07a'][k % 4], 0.25)); o.scale = (1, 1, 1.15)
    else:
        o = sprite(f'pluie_{k}', f'{SPR}/{kind}.png', 0.5 if 'chat' in kind else 0.35)
    tombe(o, x, y, t0, vitesse=rnd.uniform(8, 13)); PLUIE.append(o)
# objets « vedettes » de la réplique 13 : un par plan, qui traversent le cadre
CH = sprite('vedette_chaussette', f'{SPR}/chaussette0.png', 0.45); tombe(CH, 0.6, -6.3, T[13] - 4.0, vitesse=11, tour=2.5)
BA = [DG.sphere(f'vedette_ballon{k}', 0.24, (0, 0, 0), DG.mat(f'balv{k}', c, 0.25)) for k, c in enumerate(['#e8303a', '#3f8fd0', '#f2c12e'])]
for k, b in enumerate(BA):
    b.scale = (1, 1, 1.15); tombe(b, 0.3 + k * 0.6, -1.6 + k * 0.4, T[13] + 0.62 - 4.1 + k * 0.12, vitesse=11)
CHATS = [sprite('vedette_chat0', f'{SPR}/chat0.png', 0.6), sprite('vedette_chat1', f'{SPR}/chat1.png', 0.6)]
for k, c in enumerate(CHATS):
    tombe(c, 1.0 + k * 0.9, 3.0, T[13] + 1.24 - 4.1 + k * 0.1, vitesse=11)
tramp = bpy.data.objects.new('trampoline', None); sc.collection.objects.link(tramp)
DG.cyl('tramp_toile', 1.1, 0.05, (0, 0, 0.45), DG.mat('toile', '#2b2b3a', 0.8), n=32).parent = tramp
DG.cyl('tramp_bord', 1.2, 0.12, (0, 0, 0.43), DG.mat('tramp_bleu', '#3f8fd0', 0.5), n=32).parent = tramp
for k in range(6):
    a = k * math.pi / 3
    DG.cyl(f'tramp_pied{k}', 0.04, 0.45, (1.05 * math.cos(a), 1.05 * math.sin(a), 0.22), DG.mat('fer_noir', '#2a2a36', 0.5, 0.4), n=8).parent = tramp
tombe(tramp, -1.0, 6.0, T[13] + 1.86 - 4.0, vitesse=12, sol=0.0)
# Gérard (glace sur la casquette), Lila et toi au petit matin
ge = carte('gerard', GERARD); lm = carte('lila_matin', (GERARD[0] + 1.6, GERARD[1] - 1.0, 0)); hm = carte('hero_matin', (GERARD[0] + 2.4, GERARD[1] - 0.6, 0))
for o in (ge, lm, hm):
    visible(o, [(AUBE, T[17])])   # jusqu'à la coupe (E[16] + 0,4 : rue vide juste avant)

# ===================================================================================== scène 2 : la cuisine, 6 h 05
ox, oy = R.CUISINE
papa = carte('papa', (ox - 0.2, oy + 4.3, 0))
poser(papa, [(0, (ox - 0.2, oy + 4.3, 0)), (T[17] + 0.5, (ox - 0.2, oy + 4.3, 0)), (T[17] + 2.4, (ox - 0.15, oy + 1.55, 0))], 'LINEAR')
lcu = carte('lila_cuisine', (ox + 0.55, oy + 1.0, 0))
poser(lcu, [(0, (ox + 0.55, oy + 1.0, 0)), (T[19] - 0.6, (ox + 0.55, oy + 1.0, 0)), (T[19], (ox + 0.52, oy + 1.35, 0))], 'LINEAR')
hcu = carte('hero_cuisine', (ox - 1.0, oy - 0.3, 0.02))
porte = bpy.data.objects['cui_porte']; porte.data.transform(__import__('mathutils').Matrix.Translation((0.5, 0, 0))); porte.location.x -= 0.5
for t, a in ((0, 0), (T[17] + 0.2, 0), (T[17] + 0.8, 1.9), (D, 1.9)):
    porte.rotation_euler.z = a; porte.keyframe_insert('rotation_euler', frame=F(t))
for o in (papa, lcu, hcu):
    visible(o, [(T[17], D + 0.1)])
visible(lcu, [(T[17], T[20]), (T[21], D + 0.1)])   # gros plan de Papa : seul le haut de ses cheveux dépassait en bas de l'image
# pensée : Papa la nuit, tête en bas, marche sous le Filet avec sa lampe frontale
pf = carte('papa', (0, -300, 0), fixe=0, bas=True, ombre=0) if False else None
pfl = C.carte('papa_filet', f'{K}/papa', (0, -300, 0), face_camera=False, yaw_deg=0, ombre=0); pfl.rotation_euler = (0, math.pi, math.radians(10))
CAR['papa_filet'] = pfl
ZF = R.Z_FILET + R._onde(0.5, -3.0)
poser(pfl, [(FLASH[0], (0.5, -3.0, ZF - 0.1)), (FLASH[1], (0.5, -1.6, ZF - 0.1))], 'LINEAR')
visible(pfl, [FLASH])
lampe = bpy.data.lights.new('frontale', 'POINT'); lampe.energy = 60; lampe.color = (1, 0.9, 0.6)
lo = bpy.data.objects.new('frontale', lampe); sc.collection.objects.link(lo)
fr_ = DG.sphere('frontale_verre', 0.05, (0, 0, 0), DG.mat('frontale', '#fff6c0', 0.2, emit='#fff2b0', emit_str=30))
for ob_ in (lo, fr_):   # la lampe frontale suit sa tête (1,55 m sous ses pieds, il est tête en bas)
    poser(ob_, [(0, (0, -300, 0)), (FLASH[0], (0.5, -3.1, ZF - 1.62)), (FLASH[1], (0.5, -1.7, ZF - 1.62)), (FLASH[1] + 1 / FPS, (0, -300, 0))], "LINEAR")
    interp(ob_, 'CONSTANT'); [setattr(kp, 'interpolation', 'LINEAR') for fc in _fcurves(ob_) for kp in fc.keyframe_points if abs(kp.co.x - F(FLASH[0])) < 1]

# ===================================================================================== plans (TOI : ~36 coupes/min)
P = Plans(sc, fps=FPS)
S = P.shot
o = lambda n: CAR[n]
# -- réplique 0 : « Dans cette ville, la gravité s'inverse chaque nuit à minuit. »
# 21/12 v2 : la 1re image MONTRE la règle (voisins tête en bas accrochés aux murs, le Filet au-dessus) ; l'aérien sans perso ne disait rien
S(0.0, OUV, (2.1, 1.3, 1.0), (2.2, 1.55, 1.05), (3.6, 3.9, 2.0), (3.5, 4.1, 2.45), lens=24, fstop=4, focus=CAR['v_dame_p'])            # 1 la règle : la rue après minuit
S(OUV, T[1], (0.3, 22, 9), (0.2, 24, 10.5), (0, 42, 30), (0, 42, 31), lens=40, fstop=8)                        # 2 la tour, contre-plongée sur l'horloge
# -- réplique 1 : « 23 h 59 et 50 secondes. Ta petite sœur n'est pas attachée. »
S(T[1], T[1] + 1.4, (0, 31.2, 30), (0, 31.6, 30), (0, 38.3, 30), lens=45, fstop=8)                             # 3 cadran plein cadre
S(T[1] + 1.4, E[1] + 0.35, (1.6, -9.2, 0.55), (1.2, -5.5, 0.7), (-0.7, -2.6, 1.6), (-1.0, 0.5, 2.0), lens=24, fstop=4, focus=lc)   # 4 Lila court après son ballon
# -- réplique 2 : « Mon ballon ! »
S(T[2], E[2] + 0.3, (1.0, 4.6, 0.9), (0.9, 4.4, 0.92), (-1.1, 1.5, 1.75), lens=26, fstop=4, focus=lc)          # 5 contrechamp : elle tend le bras
# -- réplique 3 : « Toute la rue est accrochée aux poignées des murs. Sauf vous deux. »
S(T[3], T[3] + 1.9, (0.3, -7.0, 1.6), (0.3, -4.0, 1.6), (2.2, 6.0, 1.5), (-2.2, 6.0, 1.5), lens=26, fstop=5.6)   # le long de la façade droite : voisins accrochés        # 6 les voisins accrochés, travelling
S(T[3] + 1.9, E[3] + 0.35, (0.2, -5.6, 1.0), (0.2, -5.2, 1.0), (-2.0, 0.3, 1.2), lens=26, fstop=4, focus=hc)      # 7 « sauf vous deux » (miniature)
# -- réplique 4 : Garnier « Les petits ! Les poignées ! »
S(T[4], E[4] + 0.3, (2.4, -3.0, 1.45), (2.55, -2.8, 1.5), (4.6, -1.5, 1.6), lens=34, fstop=2.8, focus=gar)        # 8 Garnier à sa fenêtre
# -- réplique 5 : « Trois. Deux. Un. » (3 coupes au rythme du décompte)
S(T[5], T[5] + 0.75, (0, 33.4, 30.4), (0, 33.6, 30.4), (0, 38.3, 30.9), lens=50, fstop=8)                          # 9 aiguille
S(T[5] + 0.75, T[5] + 1.5, (-2.3, 0.8, 1.45), (-2.35, 0.75, 1.45), (-4.0, -0.4, 1.35), lens=36, fstop=2.0, focus=hc)  # 10 toi, la main sur la 47
S(T[5] + 1.5, MINUIT, (-0.6, 1.5, 0.6), (-0.65, 1.4, 0.6), (-2.4, -0.2, 1.1), lens=35, fstop=2.0, focus=lc)       # 11 Lila, contre-plongée
# -- réplique 6 : l'arrosoir se vide vers le haut, dans sa figure
S(MINUIT, T[6] + 1.6, (0.0, -4.8, 1.5), (0.0, -4.2, 1.7), (0.0, 6.0, 2.3), (0.0, 6.0, 3.0), lens=22, fstop=5.6)   # du côté où les cartes regardent   # 12 minuit : toute la rue bascule
S(T[6] + 1.6, E[6] + 0.35, (2.2, -2.5, 1.6), (2.3, -2.4, 1.6), (4.7, -1.4, 1.62), lens=32, fstop=2.8, focus=gar)  # 13 l'eau dans la figure
# -- réplique 7 : « Lila décolle. Tu attrapes sa cheville d'une main, la poignée 47 de l'autre. »
S(T[7], DECOLLE, (-1.2, 0.9, 0.5), (-1.25, 0.8, 0.55), (-4.0, -0.7, 1.0), (-4.0, -0.75, 1.9), lens=24, fstop=4, focus=lv)   # 14 elle décolle
S(DECOLLE, DECOLLE + 1.3, (-2.3, -1.0, 1.9), (-2.35, -0.9, 1.95), tuple(CHEVILLE), lens=38, fstop=2.0, focus=lv)   # 15 la cheville
S(DECOLLE + 1.3, E[7] + 0.35, (-3.7, -0.9, 1.25), (-3.75, -0.82, 1.22), P47, lens=45, fstop=2.0, focus=hp)          # 16 la main sur la 47
# -- réplique 8 : « Encore ! Encore ! »
S(T[8], E[8] + 0.3, (-1.0, -1.5, 2.3), (-0.8, -1.4, 2.4), (-4.2, -0.7, 2.3), lens=28, fstop=4, focus=lv)            # 17 tous les deux
def pos(o, t):
    """Position animée d'un objet à l'instant t (lue sur ses courbes) : la caméra suit ce qui vole ou tombe."""
    fcs = sorted([fc for fc in _fcurves(o) if fc.data_path == 'location'], key=lambda f: f.array_index)
    return tuple(fc.evaluate(F(t)) for fc in fcs)
# -- réplique 9 : la glace file au Filet
DC = Vector((2.4, -3.2, -0.6))   # grue qui monte AVEC la glace (même vitesse) : elle reste au centre, la façade défile
S(T[9], T[9] + 1.5, tuple(Vector(pos(glace, T[9])) + DC), tuple(Vector(pos(glace, T[9] + 1.5)) + DC), pos(glace, T[9]), pos(glace, T[9] + 1.5), lens=35, fstop=8, lineaire=True)    # 18 on la suit vers le ciel
S(T[9] + 1.5, E[9] + 0.35, tuple(GF + Vector((0.75, -1.35, 0.95))), tuple(GF + Vector((0.68, -1.22, 0.86))), tuple(GF + Vector((0.4, 0, -0.55))), lens=22, fstop=11)   # 19 la glace collée au Filet, la rue tout en bas                           # 19 vue du Filet : la ville en bas
# -- réplique 10 : « Ma glace ! »
S(T[10], E[10] + 0.3, (-2.9, -0.7, 2.8), (-2.95, -0.7, 2.75), (-4.2, -0.94, 2.65), lens=40, fstop=2.0, focus=lv)     # 20 gros plan Lila
# -- réplique 11 : chez Garnier, la nuit
S(T[11], T[11] + 2.3, (0.5, -1.9, 1.95), (0.75, -1.95, 1.97), (4.3, -2.0, 2.1), lens=23, fstop=4, focus=gt)             # 21 elle vous tire par la fenêtre
S(T[11] + 2.3, T[11] + 4.2, (gx + 1.65, gy - 1.7, 0.9), (gx + 1.65, gy - 1.6, 1.0), (gx + 1.65, gy + 0.5, 2.8), lens=20, fstop=5.6)
S(T[11] + 4.2, E[11] + 0.35, (gx + 1.6, gy - 0.75, 1.0), (gx + 1.62, gy - 0.7, 1.08), (gx + 1.62, gy - 0.05, 2.8), lens=24, fstop=2.8, focus=CAR['lila_dort'])   # 22b Lila endormie, gros plan   # 22 au plafond, entre les géraniums
# -- réplique 12 : « À six heures pile, la gravité revient. Et il pleut. »
S(T[12], T[12] + 1.4, (0, 31.2, 30), (0, 31.6, 30), (0, 38.3, 30), lens=45, fstop=8)                         # 23 6 h 00
S(T[12] + 1.4, E[12] + 0.35, (0.8, -9.0, 1.4), (0.8, -9.2, 1.3), (0.2, 4.0, 12.0), lens=20, fstop=8)              # 24 la pluie d'objets
# -- réplique 13 : chaussettes / ballons / chats / trampoline (un plan chacun)
for k, (pc, look) in enumerate([((1.4, -8.2, 1.3), (0.6, -6.3, 1.7)), ((0.6, -4.4, 0.9), (0.0, -1.2, 2.0)),
                                ((2.4, 0.4, 1.2), (1.4, 3.0, 2.0)), ((-3.0, 2.6, 0.9), (-1.0, 6.0, 1.3))]):
    a = T[13] + k * 0.62; b = T[13] + (k + 1) * 0.62 if k < 3 else E[13] + 0.35
    ved = [CH, BA[1], CHATS[0], None][k]   # la caméra suit l'objet vedette qui tombe (sinon il passe hors cadre)
    l0, l1 = (pos(ved, a + 0.05), pos(ved, b - 0.05)) if ved else (look, (look[0], look[1], look[2] - 0.3))
    l0 = (l0[0], l0[1], min(l0[2], 4.5)); l1 = (l1[0], l1[1], max(l1[2], 0.5))
    S(a, b, pc, pc, l0, l1, lens=30, fstop=4)                                                                          # 25-28
# -- réplique 14 : la glace retombe pile sur la casquette de Gérard
DC2 = Vector((1.5, -2.6, -0.25))
S(T[14], CHUTE, tuple(Vector(pos(glace, T[14])) + DC2), tuple(GC + DC2), pos(glace, T[14]), CASQUETTE, lens=35, fstop=8, lineaire=True)   # coupe pile à l'impact (caméra et glace arrivent ensemble)   # 29 elle tombe…
S(CHUTE, E[14] + 0.35, (-0.6, 0.6, 1.75), (-0.65, 0.65, 1.75), (GERARD[0], GERARD[1], 1.75), lens=30, fstop=4, focus=ge)          # 30 … sur la casquette
# -- réplique 15 : « Objet non attaché. Quinze euros. »
S(T[15], E[15] + 0.3, (-1.0, 0.2, 1.45), (-1.05, 0.3, 1.45), (GERARD[0], GERARD[1], 1.45), lens=32, fstop=2.8, focus=ge)  # 31
# -- réplique 16 : Lila « Elle était attachée à MOI ! »
S(T[16], E[16] + 0.6, (-2.6, -1.4, 0.9), (-2.5, -1.3, 0.95), (GERARD[0] + 1.6, GERARD[1] - 1.0, 1.1), lens=26, fstop=4, focus=lm)   # 32 contre-plongée
# -- réplique 17 : 6 h 05, Papa rentre
S(T[17], T[17] + 2.4, (ox + 2.4, oy - 2.5, 1.6), (ox + 2.2, oy - 2.3, 1.55), (ox - 0.3, oy + 2.6, 1.2), (ox - 0.2, oy + 1.6, 1.2), lens=22, fstop=5.6)   # 33 la porte s'ouvre
S(T[17] + 2.4, E[17] + 0.35, (ox + 0.2, oy + 0.0, 1.45), (ox + 0.18, oy + 0.05, 1.45), (ox - 0.15, oy + 1.55, 1.2), lens=38, fstop=2.8, focus=papa)   # 34 le harnais rouge
# -- réplique 18 : « Papa est Gardien du Filet. Le seul métier qui a le droit de sortir après minuit. »
S(T[18], FLASH[0], (ox - 0.6, oy + 0.55, 0.5), (ox - 0.58, oy + 0.6, 0.52), (ox - 0.15, oy + 1.55, 1.3), (ox - 0.15, oy + 1.55, 1.4), lens=22, fstop=4, focus=papa)   # 35 contre-plongée héroïque
S(FLASH[0], FLASH[1], (1.9, -5.4, ZF - 2.5), (1.8, -4.2, ZF - 2.4), (0.5, -3.0, ZF - 1.0), (0.5, -1.6, ZF - 1.0), lens=30, fstop=4, focus=pfl)   # 36 pensée : sous le Filet
# -- réplique 19 : Lila « Papa, samedi j'ai huit ans. Tu m'emmènes sur le Filet ? »
S(FLASH[1], E[19] + 0.3, (ox + 0.25, oy - 0.7, 1.1), (ox + 0.2, oy - 0.55, 1.1), (ox + 0.15, oy + 1.45, 1.1), lens=30, fstop=2.8, focus=lcu)   # 37 elle tire sa manche
# -- réplique 20 : Papa « Samedi, à minuit. Promis. »
S(T[20], E[20] + 0.3, (ox + 0.42, oy + 0.2, 1.58), (ox + 0.4, oy + 0.25, 1.58), (ox - 0.12, oy + 1.55, 1.5), lens=44, fstop=2.0, focus=papa)   # 38
# -- réplique 21 : les deux petits coups (insert au montage), puis vous trois
S(T[21], T[21] + 2.1, (ox + 0.2, oy - 0.9, 1.3), (ox + 0.2, oy - 0.85, 1.25), (ox + 0.1, oy - 0.2, 0.8), lens=35, fstop=2.0)   # 39 (insert)
S(T[21] + 2.1, E[21] + 0.35, (ox + 1.9, oy - 1.9, 1.5), (ox + 1.8, oy - 1.8, 1.5), (ox - 0.3, oy + 0.6, 1.1), lens=24, fstop=4)   # 40 tous les trois
# -- réplique 22 : la radio annonce la tempête du siècle
S(T[22], T[22] + 1.4, (ox + 1.55, oy - 1.75, 1.32), (ox + 1.65, oy - 1.78, 1.28), (ox + 2.6, oy - 1.9, 1.17), lens=40, fstop=2.0)   # 41 la radio
S(T[22] + 1.4, T[22] + 2.5, (ox + 0.6, oy + 0.5, 1.4), (ox + 0.6, oy + 0.5, 1.4), (ox - 0.15, oy + 1.55, 1.5), lens=55, fstop=2.0, focus=papa)   # 42 Papa
S(T[22] + 2.5, D, (ox - 0.2, oy - 1.0, 1.0), (ox - 0.3, oy - 0.9, 1.0), (ox - 1.0, oy - 0.3, 1.1), lens=32, fstop=2.0, focus=hcu)   # 43 toi (tête entière + épaules, pas un œil plein cadre)
# RÈGLE cartes de face (cartes_toi.BIAIS_MAX) : les cartes fixes accrochées tournent autour de leur MAIN (pivot), pas du milieu
for n, cote, y in VOIS:
    mir = cote < 0
    for suf, (mx, my) in (('_d', MAIN_TENDUE), ('_p', MAIN_HAUTE)):
        C.pivot(n + suf, 600 - mx if mir else mx, my)
C.pivot('hero_pend', *MAIN_HAUTE, biais_max=180); C.pivot('lila_vole', 300, 900, biais_max=180)   # la main de l'un tient la cheville de l'autre
C.pivot('papa_filet', 300, 240)   # la lampe frontale suit sa tête
C.installer()
json.dump(sorted(m.frame for m in sc.timeline_markers), open(os.path.join(HERE, 'debuts.json'), 'w'))   # lu par 4_montage.py
# regards (méthode §17) : les cartes qui tournent avec la caméra regardent ce qui les intéresse
CIBLES = {'hero_court': [[0, 'marche'], [E[4], (P47[0], P47[1], 1.4)]], 'lila_court': [[0, (-1.0, 2.0, 3.0)], [MINUIT, (-1.6, 1.0, 3.6)]],
          'gerard': [[0, (GERARD[0] + 1.6, GERARD[1] - 1.0, 1.0)]], 'lila_matin': 'gerard', 'hero_matin': [[0, 'gerard'], [T[16], 'lila_matin']],
          'papa': [[0, 'marche'], [T[17] + 2.4, 'lila_cuisine'], [T[21] + 2.1, 'hero_cuisine'], [T[22] + 0.5, (ox + 2.6, oy - 1.9, 1.0)]],
          'lila_cuisine': [[0, 'papa'], [T[22] + 0.5, (ox + 2.6, oy - 1.9, 1.0)]],
          'hero_cuisine': [[0, 'papa'], [T[22] + 0.5, (ox + 2.6, oy - 1.9, 1.0)]]}
C.orienter(CIBLES, JS[0], N, pas=4)
# contact (méthode §18) : Lila tire la manche de Papa
C.atteindre(JS[0], [{'qui': 'lila_cuisine', 'cible': ('papa', 385, 660), 't0': T[19] + 0.1, 't1': E[19] + 0.4, 'montee': 0.25}], N)
if os.environ.get('REDESSINE', '1') == '1':
    for js in JS:
        subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js, K], check=True,
                       env=dict(os.environ, IMAGES=os.environ.get('FR', '')) if os.environ.get('FR') else None)
C.recharger()
bpy.context.view_layer.layer_collection.children['decor_fixe'].exclude = False
r = sc.render; r.resolution_x, r.resolution_y = 960, 540; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
sc.cycles.samples = 6
if os.environ.get('SAUVE'):
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/grav/scene.blend')
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
for f in [int(x) for x in os.environ.get('FR', '24').split(',')]:
    sc.frame_set(f); r.filepath = f'{out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
