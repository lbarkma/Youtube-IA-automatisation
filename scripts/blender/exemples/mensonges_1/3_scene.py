# Short du réveillon « combien de MENSONGES chacun t'a dits ? » (9:16) : S = salon de Noël + vitrine, K = cuisine des souvenirs.
# Usage : FR=1,2,… python 3_scene.py S|K <sortie>   (essais : PLAN=a1,d2:.9 PCT=50)
import json, math, os, subprocess, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent; REPO = str(ICI.parents[3]); sys.path[:0] = [REPO + '/scripts/blender', str(ICI)]
import cartes_toi
from cartes_toi import Cartes
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres
from plans_toi import Plans
from temps import D, DEB, E, F, FIN, FPS, N, PLANS, T, w
DEC, OUT = sys.argv[-2], sys.argv[-1]; PH = REPO + '/etsi/anim3d/ph'; TMP = '/tmp/mens/tex'; os.makedirs(TMP, exist_ok=True)
if os.environ.get('PLAN'): os.environ['FR'] = ','.join(str(F(DEB[n] + float(k or .55) * (FIN[n] - DEB[n]))) for n, _, k in (p.partition(':') for p in os.environ['PLAN'].split(',')))
FR = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else [F(t + .55 * (FIN[n] - t)) for t, s, n in PLANS if s == DEC and n[:2] != 'i_']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
r = sc.render; r.resolution_x, r.resolution_y = 720, 1280
C = Cartes(sc); P = Plans(sc, fps=FPS, flou_toi=2.8); R = DEB
MENSONGES = lambda n: VERT if n == 0 else ORANGE if n < 100 else ROUGE   # ici, beaucoup = mauvais

def visible(nom, plages):
    ob = C._ob(nom)
    for o in [ob] + list(ob.children):
        cles = {1: False}
        for a, b in plages: cles[F(b)] = False
        for a, b in plages: cles[F(a)] = True
        for f, v in sorted(cles.items()): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
def cartes(js, pos):
    cfg = json.load(open(js)); K = f'/tmp/mens/cartes_{DEC}'
    if not all(os.path.isdir(f"{K}/{p['nom']}") for p in cfg['persos']):
        json.dump(dict(cfg, duree=1 / FPS), open(js + '.1', 'w')); subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js + '.1', K], check=True)
    for p in cfg['persos']: C.carte(p['nom'], f"{K}/{p['nom']}", pos[p['nom']])
S = lambda n, *a, **k: P.shot(DEB[n], FIN[n], *a, **k)
co = C._ob

# ================================================================================================== réveillon
if DEC == 'S':
    import decor_salon_noel as SN
    cartes_toi.INCLINE_MAX = 12.0   # la table est juste devant eux : une carte trop basculée la traverserait
    pl = SN.salon(sc, FPS, D)['places']; BAG = SN.vitrine(sc); SN.lumiere(sc)
    JS = ['/tmp/mens/p_S.json']; cartes(JS[0], {'mamie': pl['g'], 'mere': pl['mg'], 'hero': pl['md'], 'lea': pl['d']})
    MA, ME, HE, LE = (pl[k][0] for k in ('g', 'mg', 'md', 'd')); Y = 1.55
    sel = [(ME + .06, .10, 1.24), (ME + .06, .16, 1.25), (ME, Y, 1.36)]
    S('a0', *sel, lens=35, focus=co('mere')); S('a0b', (ME - .22, .28, 1.12), (ME - .2, .36, 1.13), (ME, Y, 1.33), lens=36, focus=co('mere'))
    S('a1', (1.78, -1.4, 1.72), (1.6, -1.25, 1.66), (.2, Y, 1.25), lens=23, fstop=8)
    S('a2', (MA + .3, .02, 1.2), (MA + .26, .1, 1.2), (MA, Y, 1.33), lens=35, focus=co('mamie'))
    S('a3', (LE - .3, .02, 1.2), (LE - .26, .1, 1.2), (LE, Y, 1.33), lens=35, focus=co('lea'))
    S('a4', (HE - .02, .0, 1.15), (HE - .03, .22, 1.15), (HE - .02, Y, 1.16), lens=34, focus=co('hero'))
    S('b1', (MA + .5, -.25, 1.4), (MA + .42, -.1, 1.36), (MA + .02, Y, 1.28), lens=34, focus=co('mamie'))
    S('b2', (MA - .25, .0, 1.15), (MA - .2, .1, 1.15), (MA + .05, Y, 1.24), lens=34, focus=co('mamie'))
    S('i_etiquette', (HE, .2, 1.1), (HE, .3, 1.1), (HE, Y, 1.0), lens=36)
    S('b4', (MA + .1, .22, 1.2), (MA + .08, .36, 1.22), (MA, Y, 1.36), lens=36, focus=co('mamie'))
    S('c1', (LE - .15, -.55, 1.15), (LE - .12, -.4, 1.18), (LE + .08, Y, 1.32), lens=30, fstop=4, focus=co('lea'))
    S('c2', (.75, -.75, 1.45), (.78, -.6, 1.42), (.97, Y, 1.2), lens=30, fstop=4, focus=co('lea'))
    S('c4', (LE + .22, .0, 1.18), (LE + .18, .14, 1.2), (LE + .05, Y, 1.35), lens=34, focus=co('lea'))
    S('d1', (HE + .25, -.75, 1.28), (HE + .05, -.75, 1.3), (0, Y, 1.3), lens=30, fstop=4, focus=co('hero'))
    S('d2', (ME + .04, -.25, 1.02), (ME + .02, .22, 1.08), (ME, Y, 1.36), lens=34, focus=co('mere'))
    S('e1', (HE - .3, -.12, 1.18), (HE - .26, .06, 1.18), (HE - .16, Y, 1.17), lens=33, focus=co('hero'))
    S('e2', (.0, -1.05, 1.75), (.0, -.85, 1.7), (.02, Y, 1.2), lens=30, fstop=5.6)
    S('f1', (ME + .3, .06, 1.2), (ME + .26, .16, 1.2), (ME, Y, 1.3), lens=35, focus=co('mere'))
    S('f2', (.1, -.62, 1.36), (.08, -.45, 1.36), (.0, Y, 1.2), lens=31, fstop=4, focus=co('mere'))
    S('g1', (HE + .16, -.42, 1.2), (HE + .18, -.2, 1.2), (HE + .17, Y, 1.22), lens=32, fstop=4, focus=co('hero'))
    S('g2', (HE + .2, -.16, 1.2), (HE + .21, -.02, 1.2), (HE + .25, Y, 1.17), lens=33, focus=co('hero'))
    S('h1', (ME - .24, .06, 1.16), (ME - .2, .2, 1.18), (ME, Y, 1.34), lens=35, focus=co('mere'))
    S('h2', (ME + .1, -.1, 1.25), (ME + .06, .2, 1.2), (ME, Y, 1.33), (ME, Y, 1.28), lens=35, focus=co('mere'))
    S('i_bague', (ME, .1, 1.05), (ME, .2, 1.05), (ME, Y, 1.0), lens=34)
    S('j1', (HE - .26, -.05, 1.18), (HE - .24, .1, 1.18), (HE - .12, Y, 1.16), lens=34, focus=co('hero'))
    S('j2', (ME + .24, .1, 1.18), (ME + .22, .2, 1.19), (ME, Y, 1.3), lens=36, focus=co('mere'))
    S('j3', (ME + .04, .26, 1.2), (ME + .02, .44, 1.23), (ME, Y, 1.38), lens=37, focus=co('mere'))
    S('k1', (HE + .1, -.12, 1.36), (HE + .08, .05, 1.32), (HE, Y, 1.10), lens=34, focus=co('hero'))
    S('i_recu', (HE, .1, 1.2), (HE, .2, 1.2), (HE, Y, 1.05), lens=34)
    S('m1', (HE + .05, .1, 1.16), (HE + .02, .55, 1.17), (HE, Y, 1.17), lens=36, focus=co('hero'))
    vx = SN.VITRINE[0]; S('v1', (vx + .02, -2.3, 1.5), (vx + .03, -1.25, 1.32), (vx + .02, .3, 1.6), (vx + .04, .3, 1.32), lens=30, fstop=8)
    S('m2', (HE + .16, -.1, 1.2), (HE + .12, .05, 1.2), (HE + .04, Y, 1.13), lens=33, fstop=4, focus=co('hero'))
    S('p1', (.42, -1.75, 1.5), (.42, -1.55, 1.48), (.42, Y, 1.22), lens=27, fstop=5.6)
    S('p2', (ME + .16, .02, 1.2), (ME + .12, .12, 1.2), (ME, Y, 1.24), lens=34, focus=co('mere'))
    S('p3', (LE - .18, -.35, 1.18), (LE - .14, -.22, 1.2), (LE + .06, Y, 1.24), lens=31, fstop=4, focus=co('lea'))
    S('q1', (ME + .06, -.06, 1.22), *sel[1:], lens=35, focus=co('mere'))
    visible('lea', [(0, R['g1']), (T[11], D)])   # sinon sa carte passe devant la console
    C.installer(); X = Chiffres(sc, C, REPO, dossier='/tmp/mens/ch', couleur=MENSONGES); m = 'mensonges'
    X.poser('mere', [(0, '4812'), (w(0, 'Jamais') + .12, '4813'), (w(11, 'promo') - .05, '4814'), (w(14, 'perdue') + .1, '4815'), (w(20, 'quoi'), '?')], haut=75, fois=m,
            plages=[(0, T[1]), (R['a1'], R['a2']), (R['d1'], T[8]), (R['e2'], T[9]), (R['h1'], R['i_bague']), (R['j2'], R['k1']), (R['p1'], R['p3']), (T[20], D)], pulse=[(w(0, 'Jamais') + .3, T[1]), (R['d2'], T[8]), (R['j3'] + .4, R['k1'])])
    X.poser('mamie', [(0, '37'), (T[4] + .05, '38')], haut=45, fois=m, plages=[(R['a2'], R['a3']), (R['b1'], R['i_etiquette']), (R['b4'], T[5])])
    X.poser('mamie', [(0, '37')], haut=-330, fois=m, plages=[(R['a1'], R['a2'])])   # table vue de biais : son chiffre passe au-dessus de celui de Maman
    X.poser('lea', [(0, '0')], haut=75, fois=m, plages=[(R['a1'], R['a2']), (R['a3'], R['a4']), (R['c1'], R['c2']), (R['c4'], T[7]), (R['p1'], R['p2']), (R['p3'], T[20])])
    CAM = lambda x, y=-.4, z=1.25: (x, y, z)
    VISE = {'mere': [[0, CAM(ME + .1)], [T[2], 'mamie'], [R['d1'], 'hero'], [R['d2'], CAM(ME + .1)], [T[8], 'hero'], [T[12] + .5, CAM(ME + .6, 0, .9)], [T[13], 'hero'], [R['j3'], CAM(ME - .5, 0, .8)], [R['p1'], 'hero'], [R['p2'], CAM(ME + .3)], [T[20] - .04, CAM(ME + .1)]],
            'hero': [[0, CAM(HE + .3)], [R['a4'], CAM(HE - .3)], [T[2], 'mamie'], [T[5], 'lea'], [T[7], 'lea'], [T[7] + .35, 'mere'], [T[10], CAM(HE + .5, 0, 1.2)], [T[11], 'mere'], [R['k1'], CAM(HE + .3, .2, .7)], [T[16], CAM(HE - .2)], [R['m2'], CAM(HE + .3, .2, .9)], [R['p1'], 'lea'], [w(19, 'quoi') - .1, 'mere']],
            'mamie': [[0, CAM(MA + .3)], [T[3], 'hero'], [T[4], CAM(MA + .2)], [T[5], 'lea'], [T[7], 'mere']],
            'lea': [[0, CAM(LE - .3)], [T[2], 'mamie'], [T[5], 'hero'], [T[6], CAM(LE + .1)], [T[7], 'mere'], [R['p1'], 'hero'], [R['p3'], CAM(LE - .2)]]}

# ================================================================================================== souvenirs : trois petits mensonges, trois soirs
if DEC == 'K':
    import decor_hall_gare as DG, decor_rue_minuit as DR
    DR.cuisine(sc, PH, TMP); DG.lumiere_toi(sc, PH, soleil=.8); sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .4
    bpy.data.lights['appoint'].energy = 300
    for o in [o for o in bpy.data.objects if any(m in o.name for m in ('cui_cap_', 'sangle', 'poignee', 'cui_vis', 'calendrier', 'cui_etagere', 'cui_casserole', 'cui_dos0', 'cui_poig'))]: bpy.data.objects.remove(o, do_unlink=True)
    for n, (e0, e1, e2) in (('cui_appoint', (190, 45, 260)), ('cui_lampe', (90, 95, 40))):
        L = bpy.data.lights[n]
        for t, e in ((0, e0), (R['n2'], e1), (R['n3'], e2)): L.energy = e; L.keyframe_insert('energy', frame=F(t))
        for layer in L.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    ox, oy = DR.CUISINE; Q = lambda x, y, z: (ox + x, oy + y, z); JS = ['/tmp/mens/p_K.json']
    cartes(JS[0], {'mere': Q(.45, .75, 0), 'petit': Q(-.3, .72, 0)}); visible('petit', [(0, R['n3'])])
    S('n1', Q(.1, -.95, 1.5), Q(.09, -.82, 1.5), Q(.09, .75, 1.42), lens=25, fstop=4, focus=co('mere'))
    S('n2', Q(.15, -.62, 1.42), Q(.18, -.48, 1.44), Q(.45, .75, 1.62), lens=33, focus=co('mere'))
    S('n3', Q(.75, -1.0, 1.42), Q(.72, -.85, 1.44), Q(.5, .75, 1.45), lens=30, focus=co('mere'))
    C.installer(); X = Chiffres(sc, C, REPO, dossier='/tmp/mens/ch', couleur=MENSONGES)
    X.poser('mere', [(0, '611'), (w(17, 'faim') - .05, '612'), (R['n2'], '2304'), (w(17, 'fatiguée') - .05, '2305'), (R['n3'], '4100'), (w(17, 'bien') - .05, '4101')], haut=75, fois='mensonges')
    VISE = {'mere': [[0, 'petit'], [R['n2'], Q(0, -.6, 1.4)], [R['n3'], 'petit']], 'petit': [[0, 'mere']]}

# ================================================================================================== regards, dessin, rendu
SEUL = sorted(FR); X.installer()
for js in JS: C.orienter(VISE, js, N, pas=2, seules=SEUL)
for js in JS:   # jamais un profil pur : de 3/4 on voit les deux yeux, donc l'émotion
    cfg = json.load(open(js))
    for p in cfg['persos']:
        if 'orient' in p: p['orient'] = [[min(k, .55), d_] for k, d_ in p['orient']]
    json.dump(cfg, open(js, 'w'))
if os.environ.get('REDESSINE', '1') == '1':
    ps = [subprocess.Popen(['node', REPO + '/scripts/blender/cartes_toi.js', js, f'/tmp/mens/cartes_{DEC}'], env=dict(os.environ, IMAGES=','.join(map(str, SEUL)))) for js in JS]
    assert all(p.wait() == 0 for p in ps)
C.recharger()
r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('ECH', 8)); c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 16; r.use_persistent_data = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.resolution_percentage = int(os.environ.get('PCT', 100))
if os.environ.get('SAUVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'])
os.makedirs(OUT, exist_ok=True)
for f in FR:
    sc.frame_set(f); r.filepath = f'{OUT}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
