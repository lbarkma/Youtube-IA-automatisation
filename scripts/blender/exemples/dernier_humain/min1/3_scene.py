# 1re minute de la longue « dernier humain dans un monde de robots » (16:9).
# Usage : FR=1,2,… python 3_scene.py A|B|C <sortie>   (essais : PLAN=a0,g2:.9 PCT=50)
import math, os, subprocess, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_ville_robots as V
import effets_toi as FX
from scene_main import Scene
s = Scene(temps, '/tmp/min1', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0; JS = f'/tmp/min1/p_{s.dec}.json'; HT = 1.45
if s.dec != 'B' and not os.path.isdir('/tmp/min1/foule/f19'): subprocess.run(['node', s.repo + '/scripts/blender/cartes_toi.js', '/tmp/min1/p_foule.json', '/tmp/min1/foule'], check=True)

def pres(n, p, d=1.6, dx=.0, vise=HT + .10, lens=35, av=.12, z=1.48, **k):
    x, y = p[:2]; z0 = p[2] if len(p) > 2 else 0; S(n, (x + dx, y - d, z + z0), (x + dx * .85, y - d + av, z + z0), (x, y, vise + z0), lens=lens, **k)
def duo(n, a, b, d=2.2, lens=32, vise=HT, av=.14, dx=0, z=1.45, **k):
    m, y = (a[0] + b[0]) / 2, min(a[1], b[1]); S(n, (m + dx, y - d, z), (m + dx * .8, y - d + av, z), (m, y, vise), lens=lens, fstop=5.6, **k)
def aller(nom, cles):
    ob = co(nom)
    for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=F(t))
    FX._lineaire(ob)

if s.dec == 'A':
    V.ville(s.sc, FPS, D); V.lumiere(s.sc); RG = w(8, 'devient')
    G = V.portique(s.sc, FPS, [(0, 'attente'), (R['d1'] + .55, 'vert'), (R['d2'], 'attente'), (R['e1'] + .75, 'vert'), (RG, 'rouge')]); V.bulle(G['bulle']); BU = G['bulle']
    H0, H1 = (0, 3.25, 0), (0, 2.1, .045); IN, IP = (1.72, 1.55, 0), (.62, 1.62, 0); TU, BO = (-.72, 3.75, 0), (.74, 3.80, 0); P3, P5 = (-1.55, 4.15, 0), (1.62, 4.2, 0)
    s.cartes(JS, {'hero': H0, 'inspecteur': IN, 'turbine': TU, 'boulon': BO, 'passant1': (0, 2.5, .045), 'passant3': P3, 'passant5': P5}); s.visible('passant1', [(R['d1'], R['d2'])]); s.placer('inspecteur', [(0, IN), (R['g1'], IP), (R['h1'], IP), (R['i1'], (1.45, 1.35, 0))])
    aller('hero', [(0, H0), (R['e1'], H0), (R['e3'] - .05, H1), (D, H1)]); aller('passant1', [(0, (0, 2.75, .045)), (R['d1'], (0, 2.75, .045)), (R['d1'] + .8, (0, 2.1, .045)), (D, (0, 2.1, .045))])
    V.foule(s.C, '/tmp/min1/foule', [p for p in V.file_attente() if not (abs(p[0]) < 2.1 and p[1] < 4.75)], FPS, FIN['i1'])
    S('a0', (-.75, -2.65, 1.62), (-.65, -2.30, 1.62), (-.72, 2.2, 1.86), lens=26, fstop=8)
    pres('a1', H0, 1.42, .08, vise=HT + .07, focus=co('hero'))
    S('a2', (.35, .55, 2.35), (.25, .75, 2.32), (.05, 4.4, 1.12), lens=24, fstop=8)
    S('b1', (.15, 1.45, 1.55), (.1, 1.6, 1.55), (0, 3.4, 1.36), lens=26, fstop=5.6)
    pres('b2', H0, 1.45, -.08, vise=HT + .09, focus=co('hero'))
    S('b3', (-.1, 1.45, 1.5), (-.08, 1.6, 1.5), (0, 3.4, 1.36), lens=29, fstop=5.6, focus=co('hero'))
    pres('c1', IN, 1.45, -.12, vise=HT + .12, focus=co('inspecteur'))
    S('d1', (.9, -2.2, 1.5), (.8, -1.95, 1.5), (.25, 2.2, 1.82), lens=26, fstop=8)
    pres('d2', H0, 1.50, .1, vise=HT + .06, focus=co('hero'))
    S('d3', (BU[0] + .75, -2.35, 1.45), (BU[0] + .6, -2.05, 1.45), (BU[0] + .05, 2.5, 1.16), lens=29, fstop=8)
    S('e1', (.55, -.30, .42), (.5, -.35, .42), (0, 2.4, .74), lens=26, fstop=8)
    S('e3', (-.5, -1.95, 1.15), (-.42, -1.75, 1.15), (0, 2.2, 2.0), lens=26, fstop=8)
    pres('f1', H1, 1.95, .1, vise=1.20, z=1.3, focus=co('hero'))
    pres('f2', H1, 1.55, -.05, vise=HT + .03, av=.25, focus=co('hero'))
    S('f3', (.1, 2.15, 1.5), (.1, 2.25, 1.5), (0, 4.0, 1.42), lens=25, fstop=8)
    duo('g1', H1, IP, 1.65, vise=HT + .06, dx=-.1, focus=co('inspecteur'))
    pres('h1', H1, 1.45, .05, vise=HT + .04, focus=co('hero'))
    duo('h2', H1, IP, 1.75, vise=HT + .02, dx=.12, focus=co('hero'))
    S('i1', (-.85, -2.6, 1.35), (-.75, -2.15, 1.35), (-.55, 2.2, 1.92), lens=26, fstop=8)
    s.C.installer(); ZI = (0, 2.1, 1.45)
    VISE = {'hero': [[0, 'inspecteur'], [R['a2'], (-1, 1, 1.5)], [R['b1'], (.4, 1, 1.4)], [R['b2'], (.3, 0, 1.9)], [R['b3'], (-.3, 0, 1.4)], [R['c1'], 'inspecteur'], [R['d2'], (-3, 1.2, 1.4)], [R['e1'], (0, -2, 1.4)], [R['f1'], (.5, 0, .3)], [R['f2'], (.1, 0, 1.4)], [R['g1'], 'inspecteur'], [R['h1'], 'inspecteur'], [R['i1'], (-.8, -1.5, 1.8)]],
            'inspecteur': [[0, 'hero'], [R['c1'], (.9, .2, 1.4)], [R['d1'], 'passant1'], [R['d2'], 'hero']], 'turbine': 'hero', 'boulon': 'hero', 'passant3': 'hero', 'passant5': 'hero', 'passant1': (.2, -2, 1.4)}

if s.dec == 'B':
    P = V.appart_robots(s.sc, vue=str(ICI / 'vue_ville.jpg')); MM, HE, PU = (-.98, 1.98, 0), (-.18, 2.05, 0), (.52, 2.02, 0)
    s.cartes(JS, {'hero1': HE, 'hero2': HE, 'hero3': HE, 'hero': HE, 'maman': MM, 'puce': PU}); s.visible('hero1', [(R['k1'], R['l2'])]); s.visible('hero2', [(R['l2'], R['l4'])]); s.visible('hero3', [(R['l4'], R['l6'])]); s.visible('hero', [(R['l6'], D + 1)]); s.placer('maman', [(0, MM), (R['m3'], (-.70, 2.14, 0)), (R['m4'], MM)])
    FX.fumee(s.sc, FPS, [(R['m1'], R['n1'])], P['soupe'], n=8, h=.40, r=.034); FX.poussiere(s.sc, FPS, R['l2'], (HE[0], HE[1] - .15, 1.62), n=9, r=.07, dur=.4); FX.poussiere(s.sc, FPS, R['l4'], (HE[0], HE[1] - .2, 1.35), n=10, r=.08, dur=.4, coul='#c3cbda')
    S('k1', (.15, -1.55, 1.62), (.05, -1.30, 1.60), (-.15, 2.1, 1.28), lens=25, fstop=8)
    pres('k2', HE, 1.35, .1, focus=co('hero1'))
    for i, q in enumerate(('hero2', 'hero3', 'hero', None)):   # Passoire ? Passoire. Peinture ? Peinture. Bip ? Bip. : toujours les deux mêmes angles
        pres(f'l{2 * i + 1}', MM, 1.50, .08, vise=HT + .14, focus=co('maman'), av=.05)
        if q: pres(f'l{2 * i + 2}', HE, 1.40, -.06, vise=HT + .11, focus=co(q), av=.05)
    S('l8', (-.05, -.65, 1.35), (-.08, -.95, 1.35), (-.18, 2.1, 1.62), lens=26, fstop=8)
    S('m1', (-.5, -1.1, 1.55), (-.38, -.85, 1.52), (-.22, 2.1, 1.28), lens=26, fstop=8)
    pres('m1b', MM, 1.55, .08, vise=HT + .10, focus=co('maman'))
    S('m2', (.95, -.05, 1.45), (.90, .05, 1.42), (.62, 1.75, 1.0), lens=28, fstop=5.6)
    duo('m3', (-.70, 2.14), HE, 1.75, vise=HT + .06, focus=co('hero'))
    pres('m4', MM, 1.45, -.1, vise=HT + .14, focus=co('maman'))
    duo('n1', HE, PU, 1.75, vise=1.22, dx=.1, focus=co('puce'))
    pres('n2', HE, 1.20, .06, vise=HT + .13, focus=co('hero'))
    duo('n3', MM, HE, 1.85, vise=HT + .06, focus=co('maman'))
    pres('o1', PU, 1.60, .1, vise=1.18, z=1.25, focus=co('puce'))
    pres('o2', PU, 1.15, -.05, vise=1.13, z=1.2, focus=co('puce'))
    S('o3', (-.2, -.45, 1.45), (-.2, -.28, 1.45), (-.2, 2.1, 1.28), lens=28, fstop=8)
    s.C.installer()
    VISE = {'hero1': [[0, (-.3, 0, .9)], [R['k2'], (.1, 0, 1.2)], [R['l1'], 'maman']], 'hero2': 'maman', 'hero3': 'maman', 'hero': [[0, 'maman'], [R['l8'], (-.1, -1, 1.5)], [R['m1'], 'maman'], [R['m2'], 'puce'], [R['m3'], 'maman'], [R['n1'], 'puce'], [R['n2'], (.2, 0, 1.6)], [R['n3'], 'puce'], [R['o3'], 'puce']],
            'maman': [[0, 'hero'], [R['m1'], (-.3, 0, 1.3)], [R['m2'], 'puce'], [R['m3'], 'hero'], [R['m4'], (-.7, 0, 1.4)], [R['n1'], 'puce']], 'puce': [[0, 'hero'], [R['m1'], 'maman'], [R['n1'], 'hero'], [R['o1'], (.6, 0, 1.2)], [R['o3'], (.3, 0, 1.2)]]}

if s.dec == 'C':
    P = V.ville(s.sc, FPS, D, heures=((0, '7:00'), (R['p1'], '8:11'), (w(33, '12') - .02, '8:12'))); V.lumiere(s.sc); MO = V.frigo_mot((60, 0, 0)); V.fusee(s.sc, FPS, R['p1'], FIN['p1']); BR = P['bornes']
    H, TU = (-.50, 6.35, 0), (.42, 6.42, 0); KL = (.60, 6.02, 0); JA = (.42, 8.62, .13)
    pos = {f'dodo{i}': BR[i] for i in range(5)}; pos.update(hero=H, turbine=TU, klaxon=KL, inspecteur=(.62, 7.55, 0), att5=(-1.55, 7.2, 0), att6=(-.55, 7.5, 0), att7=(.50, 7.2, 0), att8=(1.45, 7.45, 0), cafe=(8.2, 7.0, 0), laisse=(1.6, 6.5, 0), arrose=JA, chien=(-1.0, 7.6, 0)); s.cartes(JS, pos)
    z = lambda n, *pl: s.visible(n, [(R[a], FIN[b]) for a, b in pl]); [z(f'dodo{i}', ('j1', 'j2')) for i in range(5)]; z('hero', ('s1', 'y1')); z('turbine', ('s1', 's3')); z('klaxon', ('t1', 'x1')); z('inspecteur', ('y1', 'y1')); [z(n, ('q1', 'q1')) for n in ('att5', 'att6', 'att7', 'att8')]; z('cafe', ('q2', 'q3')); z('laisse', ('r1', 'r1')); z('chien', ('r1', 'r1')); z('arrose', ('r2', 'r2'))
    aller('laisse', [(R['r1'], (.9, 6.5, 0)), (FIN['r1'], (2.1, 6.5, 0))]); aller('hero', [(0, H), (R['x2'], H), (FIN['x2'], (-.50, 5.2, 0)), (R['y1'] + .55, (-.50, 4.9, 0)), (D, (-.50, 4.9, 0))])
    V.foule(s.C, '/tmp/min1/foule', [(-5.6, 8.9, .13), (-3.9, 8.7, .13), (-2.5, 8.9, .13), (3.0, 8.75, .13), (4.7, 8.9, .13), (5.6, 8.6, .13), (7.4, 8.8, .13)], FPS, D, graine=5, plage=(R['p1'], D + 1))
    S('j1', (-4.3, .9, 1.7), (-4.45, 1.2, 1.7), (-4.6, 10, 3.95), lens=22, fstop=11)
    S('j2', (-7.1, 5.55, 1.5), (-7.1, 5.80, 1.5), (-7.0, 9.4, 1.30), lens=24, fstop=8)
    S('p1', (.2, 13.6, 8.6), (.3, 13.8, 8.6), (2.4, 27, 13.5), (4.6, 32, 23.0), lens=24, fstop=11)
    S('p2', (60.35, -2.45, 1.5), (60.25, -2.15, 1.48), (60.0, 0, 1.18), lens=28, fstop=8)
    S('p3', (59.95, -1.25, 1.12), (59.94, -1.12, 1.10), (59.90, 0, 1.03), lens=34, fstop=8)
    S('q1', (.1, 2.3, 1.15), (.05, 2.6, 1.15), (0, 8.2, 2.55), lens=23, fstop=8)
    pres('q2', (8.2, 7.0), 2.1, .15, vise=1.30, lens=32, focus=co('cafe'))
    pres('q3', (8.2, 7.0), 1.45, -.1, vise=HT + .12, focus=co('cafe'))
    S('r1', (1.35, 3.35, 1.25), (1.95, 3.35, 1.25), (1.35, 6.5, .92), (2.20, 6.5, .92), lens=28, fstop=5.6, lineaire=True)
    S('r2', (1.05, 6.05, 1.45), (1.0, 6.2, 1.42), (.95, 8.8, 1.08), lens=28, fstop=5.6)
    pres('s1', TU, 1.50, .1, vise=HT + .13, focus=co('turbine'))
    duo('s2', H, TU, 1.95, vise=HT + .04, focus=co('hero'))
    pres('s3', TU, 1.50, .1, vise=HT + .13, focus=co('turbine'))
    S('t1', (.2, 4.05, 1.3), (.25, 4.25, 1.32), (.1, 6.3, 1.42), lens=27, fstop=5.6, focus=co('klaxon'))
    duo('u1', H, KL, 2.0, vise=HT - .03, dx=-.15, focus=co('klaxon'))
    pres('u2', H, 1.45, .08, vise=HT + .06, focus=co('hero'))
    pres('v1', KL, 1.90, -.1, vise=HT - .10, focus=co('klaxon'))
    duo('v2', H, KL, 1.95, vise=HT + .02, focus=co('klaxon'))
    pres('x1', KL, 1.40, .1, vise=HT + .12, focus=co('klaxon'))
    S('x2', (-.35, 2.75, 1.45), (-.40, 1.85, 1.45), (-.50, 6.35, 1.35), (-.50, 5.2, 1.35), lens=28, fstop=5.6, focus=co('hero'), lineaire=True)
    S('y1', (.05, 2.55, 1.45), (.05, 2.70, 1.45), (.05, 6.0, 1.42), lens=29, fstop=11)
    S('y2', (-2.7, 7.3, 8.9), (-2.75, 7.7, 8.95), (-2.9, 13.2, 9.25), lens=62, fstop=8)
    s.C.installer(); CIEL = (3, 2, 6)
    VISE = dict({f'dodo{i}': (BR[i][0] + .2, 5, 1.4) for i in range(5)}, hero=[[0, 'turbine'], [R['t1'], 'klaxon'], [R['x2'], (-.3, -3, 1.4)]], turbine='hero', klaxon=[[0, 'hero'], [R['v1'], (.2, 5, .9)], [R['v2'], 'hero'], [R['x1'], (.4, 3, 1.4)]], inspecteur='hero', att5=CIEL, att6=CIEL, att7=(3, 4, 6), att8=(-3, 4, 6), cafe=[[0, (7.6, 5, 1)], [R['q3'], (8.3, 4, 1.4)]], laisse=(9, 6.5, 1), arrose=(1.8, 8.6, .8), chien='laisse')
s.rendre(VISE, None)
