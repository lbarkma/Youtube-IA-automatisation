# Chapitre 2 de la longue « dernier humain » (16:9). FR=1,2,… python 3_scene.py A|B|C sortie   (essais : PLAN=a1,d2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI), str(ICI.parent)]
import bpy
import temps
from temps import D, DEB as R, E, FIN, FPS, T, w
import cartes_toi
import decor_lieux_robots as LR
import decor_ville_robots as V
import effets_toi as FX
from cadres import Cadres
from roles import figurants
from scene_main import Scene
s = Scene(temps, '/tmp/dh2', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0; JS = f'/tmp/dh2/p_{s.dec}.json'; k = Cadres(s); fixe, epaule, pres, duo = k.fixe, k.epaule, k.pres, k.duo

if s.dec == 'A':
    P = LR.boulangerie(s.sc); LR.lumiere(s.sc); px, py, pz = P['poubelle']; import decor_boulangerie as BO
    TU, HE, P2, P4, P7 = (-.62, 1.62, 0), (-.02, .98, 0), (.62, .30, 0), (1.12, -.45, 0), (1.55, -1.20, 0); BA, BP = (-.62, 3.28, .02), (1.18, 3.22, .02); HP, HG = (1.42, 1.72, 0), (.35, .55, 0)
    s.cartes(JS, {'hero': HE, 'turbine': TU, 'boulon': BA, 'passant2': P2, 'passant4': P4, 'passant7': P7})
    s.placer('boulon', [(0, BA), (R['d1'], BP), (R['f1'], BA), (R['f2'], (.55, 3.25, .02))]); s.placer('hero', [(0, HE), (R['d3'], HP), (R['g1'], HG)]); s.placer('turbine', [(0, TU), (R['g1'], (-1.0, 1.75, 0))])
    k.seulement('passant2 passant4 passant7', ('a1', 'd1'))
    [BO.croissant('cr_or', (-.18, 2.55, 1.075 + .001), 2.3)]; ass = [LR.cylindre('cr_as', (-.18, 2.55, 1.04), .24, .20, .025, LR.uni('#d8cdb8', .4), 36, .006)]; [o.data.materials.__setitem__(0, LR.uni('#c87a26' if i % 2 else '#d88f38', .5)) for i, o in enumerate(o for o in bpy.data.objects if o.name.startswith('cr_or'))]; k.voir([o for o in bpy.data.objects if o.name.startswith(('cr_or', 'cr_as'))], (0, R['d1']))
    # le croissant tombe dans la poubelle, puis la serviette se pose dessus
    c, t = k.groupe('chute_cr', 'pp_c'), R['d2'] + .55; k.bouger(c, [(0, (0, 0, 1.1)), (t - .34, (0, 0, 1.1)), (t, (0, 0, 0)), (t + .10, (0, 0, .07)), (t + .20, (0, 0, 0))]); k.voir([o for o in bpy.data.objects if o.name.startswith('pp_c')], (R['d2'], R['f1'] + .5))
    q, t = k.groupe('chute_se', 'pp_s'), T[5] + .75; k.bouger(q, [(0, (0, 0, .9)), (T[5] + .05, (0, 0, .9)), (T[5] + .30, (.10, 0, .55)), (T[5] + .55, (-.08, 0, .22)), (t, (0, 0, 0))]); k.voir([o for o in bpy.data.objects if o.name.startswith('pp_s')], (R['e1'], D))
    S('a1', (-2.35, -2.35, 2.45), (-2.10, -2.0, 2.30), (.15, 2.2, 1.05), lens=25, fstop=8)
    S('a2', (.52, 3.62, 1.74), (.42, 3.50, 1.70), (-.05, .95, 1.30), lens=25, fstop=5.6)
    S('a3', (.02, 1.92, 1.40), (.10, 2.02, 1.34), (.30, 2.66, 1.10), lens=34, fstop=4)
    pres('b1', TU, d=1.25, dx=.35, vers=1, focus=co('turbine'))
    pres('b2', BA, d=1.72, dx=-.30, vise=1.36, z=1.50, lens=32, focus=co('boulon'))
    S('c1', (1.45, 2.30, 1.90), (1.62, 2.55, 1.98), (2.29, 4.1, 2.20), lens=31, fstop=8)
    S('c2', (-.52, 1.84, 1.30), (-.40, 1.92, 1.26), (-.18, 2.56, 1.10), lens=42, fstop=4)
    pres('d1', BP, d=1.75, dx=.62, vise=1.42, z=1.56, lens=31, focus=co('boulon'))
    S('d2', (1.12, 1.18, 1.62), (1.22, 1.28, 1.56), (px, py, .84), lens=34, fstop=5.6)
    fixe('d3', (3.0, .55, 1.62), (1.22, 2.50, 1.30), lens=25, fstop=8)
    S('e1', (2.62, 1.42, 1.62), (2.56, 1.52, 1.56), (px, py, .90), lens=36, fstop=5.6)
    fixe('f1', (2.62, 3.52, 1.55), (1.52, 1.90, 1.20), lens=27, focus=co('hero'))
    fixe('f2', (2.35, .62, 1.50), (.95, 2.55, 1.36), lens=27, fstop=5.6)
    S('g1', (.55, -.72, 1.44), (.50, -.62, 1.45), (.36, .55, 1.48), lens=30, focus=co('hero'))
    fixe('g2', (.05, -.42, 1.30), (.34, .55, 1.50), lens=30, focus=co('hero'))
    s.C.installer()
    VISE = {'hero': [[0, (-.6, 4, 1.4)], [R['c1'], 'boulon'], [R['d3'], 'boulon'], [R['f1'], (2.4, 3.0, 1.0)], [R['f2'], (3.4, 1.6, 1.4)], [R['g1'], (.52, -3, 1.45)]], 'turbine': [[0, 'boulon'], [R['b1'], 'boulon'], [R['d1'], 'boulon'], [R['g1'], (0, 4, 1.4)]],
            'boulon': [[0, 'turbine'], [R['c1'], 'hero'], [R['d1'], (2.0, 1.6, 1.0)], [R['d3'], 'hero'], [R['f2'], 'hero']], 'passant2': 'boulon', 'passant4': 'boulon', 'passant7': 'boulon'}

if s.dec == 'B':
    TA = w(8, 'capitale') + .15; P = LR.gare(s.sc, FPS, D, arrive=(R['h1'] - 1.6, TA)); LR.lumiere(s.sc, 'jour')
    I0, I1, IP = (.50, 3.05, 0), (.95, 2.15, 0), (.95, 1.45, 0); HE, PU, TU, KL = (.95, -.72, 0), (1.52, -.78, 0), (.22, -.62, 0), (2.25, -.60, 0); pos = {'hero': HE, 'puce': PU, 'turbine': TU, 'klaxon': KL, 'inspecteur': I0, 'p3': (-.62, -.66, 0), 'p6': (3.0, -.70, 0), 'p8': (-1.45, -.95, 0), 'p11': (3.75, -1.05, 0), 'p13': (-.15, -1.45, 0)}
    s.cartes(JS, pos); s.visible('inspecteur', [(R['i1'], D + 1)]); k.aller('inspecteur', [(0, I0), (R['i1'], I0), (FIN['i1'], I1), (R['o3'] - .06, I1), (R['o3'], IP), (D, IP)])
    s.placer('turbine', [(0, TU), (R['p1'], (.62, .02, 0)), (R['p3'], (.32, -.25, 0))]); s.placer('klaxon', [(0, KL), (R['p2'], (1.32, .08, 0)), (R['p3'], (1.62, -.10, 0))]); s.placer('puce', [(0, PU), (R['o1'], (1.42, -.30, 0)), (R['p3'], (2.12, -.28, 0))])
    V.foule(s.C, figurants(), [(-3.1, -1.5, 0), (-2.4, -2.0, 0), (-1.0, -2.1, 0), (.6, -2.2, 0), (1.9, -1.9, 0), (2.8, -1.8, 0), (4.6, -1.7, 0), (5.4, -1.2, 0)], FPS, D, graine=7)
    [FX.fumee(s.sc, FPS, [(TA - .8, TA + 3.5)], (x, 3.35, .15), n=14, h=.8, r=.15, lum=.18, coul='#f4f1f6') for x in (-7.6, -1.6, 1.6)]
    ci = [LR.boite('ciel_bleu', (-30, -30, 26), (30, 30, 26.1), LR.uni('#4fb4ff', .9, 0, .9), 0)]; so = (2.4, 4.5, 23); ci += [LR.boule('soleil', so, 1.7, LR.uni('#ffd93a', .5, 0, 1.6), seg=32)] + [LR.boite('rayon', (-.22, 2.2, -.1), (.22, 3.3, .1), LR.uni('#ffc62e', .5, 0, 1.3), .1) for _ in range(12)]
    for i, o in enumerate(ci[2:]): o.location = so; o.rotation_euler.z = i * math.pi / 6; o.rotation_euler.z = i * math.pi / 6; o.keyframe_insert('rotation_euler', frame=1); o.rotation_euler.z += D * .6; o.keyframe_insert('rotation_euler', frame=temps.N); FX._lineaire(o)
    k.voir(ci, (R['q1'], D))
    for o in ci: o.visible_shadow = False
    S('h1', (-5.6, -1.25, 1.75), (-5.35, -1.15, 1.75), (.6, 2.1, 1.95), lens=24, fstop=11)
    S('h2', (-10.6, .9, .75), (-10.2, .9, .85), (-7.2, 4.4, 1.35), lens=24, fstop=8)
    S('h3', (1.55, 2.55, 1.62), (1.35, 2.25, 1.58), (.85, -.7, 1.32), lens=25, fstop=8)
    S('i1', (1.95, .95, .35), (1.85, 1.0, .42), (.55, 3.0, .55), (.92, 2.2, 1.42), lens=27, fstop=5.6)
    pres('i2', I1, d=1.05, dx=-.25, vise=1.54, z=1.46, lens=35, focus=co('inspecteur'))
    pres('i3', I1, d=.92, dx=.20, vise=1.06, z=1.20, lens=38, focus=co('inspecteur'))
    S('i4', (2.15, -.25, .42), (2.0, -.15, .46), (.98, 2.15, 1.10), lens=27, fstop=5.6)
    pres('j1', I1, d=1.35, dx=.25, vise=1.50, focus=co('inspecteur'))
    epaule('j2', HE, I1, cote=-1, recul=.85, z=1.70, vise=1.36, lens=27, focus=co('inspecteur'))
    S('j3', (1.05, .78, 1.40), (1.0, .55, 1.42), (.95, -.72, 1.46), lens=31, focus=co('hero'))
    S('k1', (1.0, 2.15, 2.15), (1.0, 1.75, 1.95), (.95, -.9, 1.25), lens=24, fstop=8)
    fixe('k2', (.70, .42, 1.46), (.95, -.72, 1.48), lens=34, focus=co('hero'))
    pres('l1', I1, d=1.75, dx=-.35, vise=1.22, z=1.30, lens=32, focus=co('inspecteur'))
    epaule('l2', I1, (.75, -.72), cote=1, recul=.62, ecart=.72, z=1.70, vise=1.22, lens=25, fstop=8)
    S('l3', (1.32, 1.18, 1.14), (1.32, 1.26, 1.12), (1.33, 2.1, 1.04), lens=38, fstop=5.6)
    pres('m1', I1, d=1.50, dx=.38, vise=1.27, z=1.38, lens=32, focus=co('inspecteur'))
    fixe('m2', (.60, .78, 1.36), (1.06, 2.15, 1.26), lens=32, focus=co('inspecteur'))
    pres('n1', I1, d=.92, dx=.10, vise=1.47, z=1.46, av=.10, lens=38, focus=co('inspecteur'))
    S('n2', (-.45, .72, 1.50), (.65, .72, 1.50), (-.80, -.8, 1.42), (.85, -.8, 1.42), lens=26, fstop=5.6, lineaire=True)
    S('n3', (.95, .50, 1.46), (.95, .24, 1.47), (.95, -.72, 1.50), lens=32, focus=co('hero'))
    S('o1', (1.62, 1.02, .82), (1.56, .90, .86), (1.38, -.30, 1.05), lens=28, focus=co('puce'))
    fixe('o2', (1.25, 1.12, 1.18), (1.22, -.5, 1.20), lens=27, fstop=5.6)
    fixe('o3', (1.15, .10, 1.10), (.95, 1.45, 1.38), lens=27, focus=co('inspecteur'))
    S('p1', (.80, 1.28, 1.28), (.78, 1.18, 1.30), (.62, 0, 1.34), lens=24, fstop=5.6)
    S('p2', (1.45, 1.28, 1.14), (1.40, 1.16, 1.18), (1.16, 0, 1.38), lens=24, focus=co('klaxon'))
    fixe('p3', (1.12, 1.32, 1.46), (1.16, -.3, 1.34), lens=22, fstop=8)
    S('q1', (1.1, -2.2, 9), (1.1, -2.2, 9), (1.6, 6, 22), so, lens=24, fstop=8)
    s.C.installer()
    VISE = {'hero': [[0, 'inspecteur'], [R['h3'], (.8, 4, 1.6)], [R['i1'], 'inspecteur'], [R['k2'], (.6, 3, 1.4)], [R['n3'], 'inspecteur'], [R['o1'], 'puce'], [R['o3'], 'inspecteur']], 'puce': [[0, (-4, 4, 1.4)], [R['i1'], 'inspecteur']], 'turbine': [[0, (-2, 4, 1.4)], [R['i1'], 'inspecteur']], 'klaxon': [[0, (0, 4, 1.4)], [R['i1'], 'inspecteur']],
            'inspecteur': [[0, (.9, -2, 1.4)], [R['l1'], (1.5, 0, 1.0)], [R['l2'], 'hero'], [R['l3'], (1.5, 0, 1.0)], [R['m1'], (1.6, 1, 1.0)], [R['n1'], (.4, -2, 1.4)], [R['n1'] + .5, (1.8, -2, 1.4)], [R['n2'], 'hero'], [R['p1'], 'turbine'], [R['p2'], 'klaxon'], [R['q1'], (1.4, -4, 1.4)]], **{f'p{i}': [[0, (-2, 4, 1.5)], [R['i1'], 'inspecteur']] for i in (3, 6, 8, 11, 13)}}

if s.dec == 'C':
    P = V.ville(s.sc, FPS, D, heures=((0, '8:40'),)); V.lumiere(s.sc); BU, IN = (-1.75, 5.35, 0), (.42, 5.05, 0); PO = (4.9, 1.5, 0); G = V.portique(s.sc, FPS, [(0, 'attente')], pos=PO); BD = V.bulle(BU)['dedans']; V.frigo_mot((60, 0, 0)); V.fusee(s.sc, FPS, R['v1'] - .2, FIN['v1'] + .1)
    HE, PU, MA, BO_, TU, KL = (-.30, 2.55, 0), (.28, 2.50, 0), (-.98, 2.42, 0), (.98, 2.60, 0), (1.66, 2.40, 0), (2.35, 2.62, 0); EC = (-4.55, 8.62, 2.62)
    s.cartes(JS, {'hero': HE, 'reve': BD, 'puce': PU, 'maman': MA, 'maman0': (.42, 2.6, 0), 'klaxon': KL, 'turbine': TU, 'boulon': BO_, 'inspecteur': IN})
    k.seulement('reve', ('t1', 't3')); k.seulement('maman0', 'y2'); k.seulement('puce maman turbine boulon', ('r1', 's2'), ('u1', 'u3'), ('x1', 'y1')); k.seulement('hero', ('r1', 's2'), ('u1', 'u3'), ('x1', 'z3')); k.seulement('klaxon', ('r1', 's2'), ('w1', 'w2')); k.seulement('inspecteur', ('r1', 's2'), ('u1', 'u3'), ('x1', 'x4'))
    s.placer('klaxon', [(0, KL), (R['w1'], EC), (R['x1'], KL)]); s.placer('puce', [(0, PU), (R['r2'], (-1.20, 3.95, 0)), (R['s1'], PU)]); s.placer('inspecteur', [(0, IN), (R['x2'], (3.05, 2.6, 0)), (R['x3'], IN)])
    # échelle de Klaxon, sous le coin gauche de la banderole
    bo = LR.uni('#e0853a', .5); [LR.boite('ech', (EC[0] + a * .28 - .03, EC[1] + .10, 0), (EC[0] + a * .28 + .03, EC[1] + .17, EC[2] + 1.0), bo, .008) for a in (-1, 1)]; [LR.boite('ech_b', (EC[0] - .28, EC[1] + .08, z), (EC[0] + .28, EC[1] + .17, z + .05), bo, .006) for z in [.3 * i for i in range(1, 12)]]; LR.boite('ech_p', (EC[0] - .36, EC[1] - .16, EC[2] - .05), (EC[0] + .36, EC[1] + .20, EC[2]), bo, .01)
    F_ = figurants(); V.foule(s.C, F_, [(-3.6, 1.5, 0), (-2.6, 1.7, 0), (-1.9, 1.1, 0), (-.7, 1.3, 0), (.3, 1.2, 0), (1.3, 1.4, 0), (2.4, 1.6, 0), (3.1, 1.0, 0), (-3.0, .4, 0), (-.2, .3, 0), (1.9, .2, 0)], FPS, D, graine=5, plage=(R['r1'], R['v1'])); V.foule(s.C, F_, [(-3.6, 1.5, 0), (-2.6, 1.7, 0), (-1.9, 1.1, 0), (-.7, 1.3, 0), (.3, 1.2, 0), (1.3, 1.4, 0), (2.4, 1.6, 0)], FPS, D, graine=8, plage=(R['x3'], R['y2']))
    S('r1', (-4.5, 2.7, 2.35), (-4.1, 2.85, 2.15), (-.75, 4.25, 1.05), lens=25, fstop=8)
    S('r2', (-.15, 3.35, .55), (-.30, 3.45, .60), (-1.65, 5.2, 1.35), lens=25, fstop=8)
    pres('s1', IN, d=1.45, dx=.35, focus=co('inspecteur'))
    S('s2', (.85, 3.95, 1.45), (.70, 3.80, 1.45), (-.30, 2.55, 1.42), lens=29, focus=co('hero'))
    S('t1', (-1.05, 3.05, 1.20), (-1.18, 3.20, 1.25), (-1.75, 5.2, 1.42), lens=29, fstop=8)
    fixe('t2', (-1.22, 3.42, 1.85), (-1.78, 5.15, 1.62), lens=32, fstop=8)
    S('t3', (-1.55, 3.55, 1.60), (-1.60, 3.72, 1.62), (-1.75, 5.15, 1.60), lens=34, fstop=8)
    S('u1', (.62, 4.00, .95), (.55, 3.88, .98), (.26, 2.50, 1.12), lens=31, focus=co('puce'))
    S('u2', (.24, 3.25, .98), (.28, 3.40, 1.0), (.42, 5.05, 1.40), lens=30, focus=co('inspecteur'))
    fixe('u3', (-.02, 4.15, 1.30), (-.02, 2.52, 1.25), lens=29, fstop=5.6)
    S('v1', (-1.2, 1.0, 1.4), (-1.1, 1.2, 1.5), (3.2, 28, 11.5), (4.2, 30, 16), lens=30, fstop=11)
    S('v2', (61.35, -2.05, 1.72), (60.95, -1.75, 1.58), (59.95, 0, 1.15), lens=30, fstop=8)
    S('v3', (60.05, -1.00, 1.18), (59.98, -.86, 1.12), (59.88, 0, 1.05), lens=38, fstop=8)
    S('w1', (-3.25, 4.5, 1.7), (-3.35, 4.9, 2.1), (-3.8, 9.0, 4.25), lens=27, fstop=8)
    pres('w2', EC, d=1.55, dx=.55, z=1.15, vise=1.55, lens=30, focus=co('klaxon'))
    pres('x1', IN, d=1.15, dx=-.30, z=1.30, vise=1.54, focus=co('inspecteur'))
    S('x2', (2.35, -2.2, 1.0), (2.5, -1.9, 1.05), (4.3, 1.7, 1.75), lens=26, fstop=8)
    S('x3', (.30, 4.15, 1.62), (.05, 3.95, 1.58), (-.60, 2.48, 1.36), lens=30, fstop=5.6)
    pres('x4', IN, d=1.0, dx=.22, z=1.42, vise=1.45, lens=35, focus=co('inspecteur'))
    S('y1', (-1.10, 3.80, 1.46), (-1.08, 3.66, 1.46), (-.96, 2.42, 1.40), lens=33, focus=co('maman'))
    fixe('y2', (.05, 4.35, 1.46), (.05, 2.55, 1.32), lens=30, fstop=5.6)
    S('z1', (-.05, 4.00, 1.40), (-.12, 3.86, 1.42), (-.30, 2.55, 1.46), lens=32, focus=co('hero'))
    fixe('z2', (-.55, 3.52, 1.88), (-.30, 2.55, 1.56), lens=36, focus=co('hero'))
    fixe('z3', (.35, 3.85, 1.12), (-.28, 2.55, 1.36), lens=30, focus=co('hero'))
    s.C.installer()
    VISE = {'hero': [[0, 'inspecteur'], [R['u1'], 'inspecteur'], [R['x3'], 'maman'], [R['y2'], 'maman0'], [R['z1'], (-.1, 6, 1.45)]], 'reve': [[0, (-1.2, 1, 1.4)], [R['t2'], (-3.4, 4.6, 1.4)], [R['t3'], (-1.4, 1, 1.2)]], 'puce': [[0, 'inspecteur'], [R['r2'], (-1.75, 5.3, 1.2)], [R['s1'], 'inspecteur']], 'maman': [[0, 'inspecteur'], [R['x3'], 'hero'], [R['x4'], 'hero']], 'maman0': (.6, 6, 1.4),
            'klaxon': [[0, 'inspecteur'], [R['w1'], (-3.6, 9.2, 4.6)], [R['w2'], (-1, 4, 5.5)]], 'turbine': 'inspecteur', 'boulon': 'inspecteur', 'inspecteur': [[0, (-1.2, 3, 1.4)], [R['s1'], 'hero'], [R['u2'], 'puce'], [R['x1'], (-.1, 1, 1.4)], [R['x2'], (5, 1.5, 2)], [R['x3'], 'hero'], [R['x4'], (.2, 1, 1.4)]]}
s.rendre(VISE, None)
