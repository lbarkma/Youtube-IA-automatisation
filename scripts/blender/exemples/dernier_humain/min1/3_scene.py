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

def fixe(n, p, vise, lens=30, fstop=5.6, **k): S(n, p, p, vise, lens=lens, fstop=fstop, **k)   # caméra posée : seuls les persos bougent (TOI : un plan sur cinq)

def epaule(n, dos, sujet, cote=1, recul=.70, ecart=.75, z=1.62, vise=1.40, lens=28, **k):
    """Par-dessus l'épaule : « dos » en amorce au bord du cadre (cote = 1 à droite, -1 à gauche), « sujet » de face au milieu, jamais caché."""
    ux, uy = sujet[0] - dos[0], sujet[1] - dos[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; fixe(n, (dos[0] - ux * recul - uy * ecart * cote, dos[1] - uy * recul + ux * ecart * cote, z), (sujet[0], sujet[1], vise), lens=lens, **k)


if s.dec == 'A':
    V.ville(s.sc, FPS, D); V.lumiere(s.sc); RG = w(8, 'devient')
    G = V.portique(s.sc, FPS, [(0, 'attente'), (R['d1'] + .55, 'vert'), (R['d3'], 'attente'), (R['e1'] + .75, 'vert'), (RG, 'rouge')]); V.bulle(G['bulle'])
    H0, H1 = (0, 3.25, 0), (0, 2.1, .045); IN, IP, IS, IB = (1.72, 1.55, 0), (.66, 1.30, 0), (.72, .85, 0), (-1.62, 1.10, 0); TU, BO = (-.80, 3.80, 0), (.98, 3.95, 0); P3, P5 = (-1.55, 4.15, 0), (1.62, 4.2, 0)
    s.cartes(JS, {'hero': H0, 'inspecteur': IN, 'turbine': TU, 'boulon': BO, 'passant1': (0, 2.5, .045), 'passant3': P3, 'passant5': P5}); s.visible('passant1', [(R['d1'], R['d3'])])
    s.visible('hero', [(0, R['d1']), (R['d3'], D + 1)])   # d1 : un autre passe avant lui
    for n in ('turbine', 'boulon', 'passant3', 'passant5'): s.visible(n, [(0, R['c1']), (R['d1'], R['e1']), (R['e3'], D + 1)])   # caméra dans la file : ils sont derrière elle
    s.placer('inspecteur', [(0, IN), (R['b3'], IS), (R['d1'], IN), (R['d3'], IB), (R['e1'], IN), (R['g1'], IP), (R['h1'], IS), (R['i1'], (1.45, 1.35, 0))])
    aller('hero', [(0, H0), (R['e1'], H0), (R['e3'] - .05, H1), (D, H1)]); aller('passant1', [(0, (0, 2.75, .045)), (R['d1'], (0, 2.75, .045)), (R['d1'] + .8, (0, 2.1, .045)), (D, (0, 2.1, .045))])
    V.foule(s.C, '/tmp/min1/foule', [p for p in V.file_attente() if not (abs(p[0]) < 2.1 and p[1] < 4.75)], FPS, FIN['i1'])
    S('a0', (-.62, 2.02, 1.46), (-.55, 2.10, 1.47), (.06, 3.25, 1.53), lens=32, focus=co('hero'))
    S('a1', (3.7, -2.7, 5.0), (1.5, -1.3, 2.7), (-.5, 4.6, .9), (-.1, 4.0, 1.1), lens=25, fstop=11)
    S('b2', (.46, 2.30, 2.02), (.38, 2.40, 1.99), (.02, 3.25, 1.70), lens=33, focus=co('hero'))   # la main qui tapote la passoire
    epaule('b3', IS, H0, vise=1.42, focus=co('hero'))
    fixe('b4', (.10, 2.35, 1.46), (-.40, 3.45, 1.50), lens=29, focus=co('turbine'))
    epaule('c1', H0, IS, vise=1.46, focus=co('inspecteur'))
    S('d1', (-1.75, -1.35, .75), (-1.6, -1.15, .85), (.05, 2.2, 1.92), lens=25, fstop=8)
    S('d3', (-4.55, -1.55, 1.30), (-4.35, -1.25, 1.30), (-2.55, 2.4, 1.14), lens=27, fstop=8)
    S('e1', (.30, 5.05, .62), (.22, 4.55, .66), (0, 2.2, 1.30), lens=25, fstop=8)
    S('e2', (.62, 1.05, .20), (.56, 1.00, .20), (.0, 2.7, .20), lens=33, focus=co('hero'))   # les pieds qui franchissent la marche
    S('e3', (-1.05, -1.0, .72), (-.95, -.85, .72), (-.02, 2.15, 1.92), lens=25, fstop=8)
    S('f1', (.46, .74, 1.10), (.36, .84, 1.08), (0, 2.1, 1.16), lens=29, focus=co('hero'))
    S('f2', (.10, 1.02, .98), (.08, 1.16, .98), (0, 2.1, .99), lens=36, focus=co('hero'))   # gros plan : le ventre et les deux mains
    epaule('f3', H1, (.35, 4.1), cote=-1, z=1.75, vise=1.30, lens=24, fstop=8)
    S('g1', (.10, .24, 1.22), (.16, .30, 1.24), (.58, 1.35, 1.53), lens=29, focus=co('inspecteur'))
    epaule('h1', IS, H1, vise=1.42, focus=co('hero'))
    S('i1', (-1.25, -2.0, .62), (-1.05, -1.6, .66), (-.05, 2.2, 1.95), lens=24, fstop=8)
    s.C.installer()
    VISE = {'hero': [[0, (.3, 0, 1.4)], [R['b2'], (.6, 1, 1.9)], [R['b3'], 'inspecteur'], [R['d3'], (-3, 1.2, 1.4)], [R['e1'], (0, -4, 1.4)], [R['f1'], (.5, 0, .3)], [R['f2'], (-.6, 0, 1.4)], [R['f3'], (0, 8, 1.4)], [R['g1'], 'inspecteur'], [R['i1'], (-.8, -1.5, 1.8)]],
            'inspecteur': [[0, 'hero'], [R['d1'], 'passant1'], [R['d3'], (-6, 0, 1.4)], [R['e1'], 'hero']], 'turbine': 'hero', 'boulon': 'hero', 'passant3': 'hero', 'passant5': 'hero', 'passant1': (.2, -2, 1.4)}

if s.dec == 'B':
    P = V.appart_robots(s.sc, vue=str(ICI / 'vue_ville.jpg')); MM, HE, PU = (-.98, 1.98, 0), (-.18, 2.05, 0), (.52, 2.02, 0); ML = (-1.62, 1.95, 0)
    s.cartes(JS, {'hero1': HE, 'hero2': HE, 'hero3': HE, 'hero': HE, 'maman': MM, 'puce': PU}); s.visible('hero1', [(R['k1'], T[14])]); s.visible('hero2', [(T[14], T[16])]); s.visible('hero3', [(T[16], R['l5'])]); s.visible('hero', [(R['l5'], D + 1)])
    s.visible('puce', [(R['k1'], R['k2']), (R['l8'], R['m1']), (R['m2'], R['m4']), (R['n1'], D + 1)]); s.placer('maman', [(0, MM), (R['l0'], ML), (R['l3'], MM), (R['l5'], ML), (R['l7'], MM), (R['m3'], (-.70, 2.14, 0)), (R['m4'], MM)]); s.placer('puce', [(0, PU), (R['m2'], (.98, 2.12, 0)), (R['m3'], PU), (R['o3'], (.80, 1.98, 0))])
    FX.vapeur(FPS, P['soupe'], [(R['m1'], R['m3'])]); [FX.poussiere(s.sc, FPS, t, (HE[0], HE[1] + .16, 1.60), n=10, r=.085, dur=.3, ecart=.62) for t in (T[14], T[16])]
    S('k1', (2.6, -1.1, 2.40), (2.25, -.85, 2.32), (-.32, 2.0, 1.08), lens=29, fstop=8)
    S('k2', (.62, .95, 1.36), (.52, 1.02, 1.38), (-.16, 2.05, 1.50), lens=31, focus=co('hero1'))
    fixe('l0', (-1.05, 1.02, 1.30), (-1.36, 1.95, 1.18), lens=34, focus=co('maman'))   # la passoire, en grand
    epaule('l1', ML, HE, cote=-1, vise=1.46, focus=co('hero1'))
    fixe('l3', (.30, .80, 1.62), (-.22, 2.05, 1.52), lens=34, focus=co('hero2'))
    epaule('l5', HE, ML, vise=1.48, focus=co('maman'))
    S('l7', (-.32, .74, 1.28), (-.40, .84, 1.30), (-.96, 1.98, 1.58), lens=30, focus=co('maman'))
    fixe('l8', (.95, -.70, 1.12), (-.15, 2.05, 1.52), lens=28, fstop=8)
    S('m1', (-2.55, .70, 1.32), (-2.35, .82, 1.34), (-.80, 2.0, 1.32), lens=30, focus=co('maman'))
    S('m2', (1.10, .46, 1.46), (1.04, .56, 1.42), (.86, 1.62, 1.08), lens=30, fstop=5.6)
    fixe('m3', (-.62, .42, 1.42), (-.45, 2.1, 1.48), lens=31, focus=co('maman'))
    fixe('m4', (-1.38, .72, 1.46), (-.96, 1.98, 1.58), lens=33, focus=co('maman'))
    S('n1', (1.42, 1.02, .98), (1.34, 1.08, 1.0), (.02, 2.05, 1.40), lens=29, focus=co('hero'))
    fixe('n3', (-.30, .40, 1.44), (-.56, 2.0, 1.50), lens=31, focus=co('maman'))
    S('o1', (.12, .66, 1.06), (.20, .84, 1.08), (.52, 2.02, 1.16), lens=30, focus=co('puce'))
    fixe('o3', (1.62, .62, 1.22), (.10, 2.05, 1.24), lens=30, fstop=8)
    s.C.installer()
    VISE = {'hero1': [[0, (-.3, 0, .9)], [R['k2'], (.3, 0, 1.2)], [R['l1'], 'maman']], 'hero2': 'maman', 'hero3': 'maman', 'hero': [[0, 'maman'], [R['l8'], (.3, -1, 1.5)], [R['m1'], 'maman'], [R['n1'], 'puce'], [R['n3'], 'puce']],
            'maman': [[0, 'hero'], [R['m1'], (-1.6, 0, 1.4)], [R['m3'], 'hero'], [R['m4'], (-1.2, 0, 1.4)], [R['n1'], 'puce']], 'puce': [[0, 'hero'], [R['m2'], (.82, 1.36, .9)], [R['m3'], 'hero'], [R['o1'], (.7, 0, 1.2)], [R['o3'], (1.3, 0, 1.2)]]}

if s.dec == 'C':
    P = V.ville(s.sc, FPS, D, heures=((0, '7:00'), (R['q1'], '8:11'), (w(32, '12') - .02, '8:12'))); V.lumiere(s.sc); BR = P['bornes']
    H, TU = (-.50, 6.90, 0), (.30, 5.60, 0); KL = (.34, 5.55, 0); JA = (.42, 8.62, .13); CA = (5.6, 5.4, 0)
    pos = {f'dodo{i}': BR[i] for i in range(5)}; pos.update(hero=H, turbine=TU, klaxon=KL, inspecteur=(.42, 2.75, 0), cafe=CA, laisse=(1.6, 6.5, 0), arrose=JA, chien=(6.7, 6.6, 0)); s.cartes(JS, pos)
    z = lambda n, *pl: s.visible(n, [(R[a], FIN[b]) for a, b in pl]); [z(f'dodo{i}', ('j1', 'j2')) for i in range(5)]; z('hero', ('s1', 's2'), ('s3', 's3'), ('u1', 'u2'), ('x1', 'y1')); z('turbine', ('s1', 's3')); z('klaxon', ('t1', 'x1')); z('inspecteur', ('y1', 'y1')); z('cafe', ('q1', 'q1')); z('laisse', ('r1', 'r3')); z('chien', ('q1', 'q1')); z('arrose', ('r2', 'r2'))
    aller('laisse', [(R['r1'], (.7, 6.5, 0)), (FIN['r3'], (2.1, 6.5, 0))]); aller('hero', [(0, H), (R['x2'], H), (FIN['x2'], (-.50, 5.2, 0)), (R['y1'] + .55, (-.50, 4.9, 0)), (D, (-.50, 4.9, 0))])
    V.foule(s.C, '/tmp/min1/foule', [(-5.6, 8.9, .13), (-3.9, 8.7, .13), (-2.5, 8.9, .13), (3.0, 8.75, .13), (4.7, 8.9, .13), (7.4, 8.8, .13), (9.6, 7.9, 0)], FPS, D, graine=5, plage=(R['q1'], D + 1))
    V.foule(s.C, '/tmp/min1/foule', [(-6.0, -6.4, 0), (-3.4, -7.4, 0), (2.4, -6.8, 0), (4.4, -7.6, 0), (6.8, -5.6, 0)], FPS, D, graine=9, plage=(R['q1'], D + 1))
    S('j1', (4.6, -2.6, 7.6), (3.4, -1.2, 6.6), (-1.9, 12, 7.3), (-2.3, 12, 6.6), lens=25, fstop=11)
    S('j2', (-10.9, 6.75, 1.25), (-10.7, 7.0, 1.28), (-7.3, 9.6, 1.36), lens=25, fstop=8)
    fixe('q1', (4.15, 3.55, 1.30), (5.75, 5.5, 1.30), lens=28, focus=co('cafe'))
    S('r1', (.15, 4.75, .34), (1.55, 4.75, .34), (.95, 6.5, .72), (2.35, 6.5, .72), lens=25, fstop=8, lineaire=True)
    S('r3', (.95, 4.95, .30), (1.55, 4.95, .30), (1.42, 6.5, .42), (2.02, 6.5, .42), lens=40, fstop=5.6, lineaire=True)   # le collier vide qui rebondit
    S('r2', (1.95, 7.25, 1.75), (1.86, 7.36, 1.66), (1.10, 8.75, .92), lens=33, fstop=8)
    epaule('s1', H, TU, cote=-1, vise=1.46, focus=co('turbine'))
    epaule('s2', TU, H, vise=1.42, focus=co('hero'))
    epaule('s3', H, TU, cote=-1, vise=1.46, focus=co('turbine'))
    S('t1', (-.20, 6.62, .62), (-.12, 6.50, .66), (.32, 5.55, 1.62), lens=25, fstop=5.6, focus=co('klaxon'))
    fixe('u1', (-2.15, 4.75, 1.42), (-.10, 6.16, 1.40), lens=29, fstop=8)
    fixe('u3', (-1.75, 4.95, 1.30), (-.08, 5.95, 1.02), lens=52, fstop=5.6)   # le détecteur, en grand
    S('u2', (.12, 5.72, 1.30), (.04, 5.82, 1.34), (-.48, 6.90, 1.52), lens=31, focus=co('hero'))
    fixe('v1', (-.46, 7.12, 1.34), (.24, 5.55, 1.36), lens=30, focus=co('klaxon'))
    fixe('x1', (-.62, 4.10, 1.42), (.10, 5.9, 1.48), lens=28, fstop=8)
    S('x2', (1.55, 1.95, 3.30), (1.25, .95, 2.7), (-.50, 6.9, .95), (-.50, 5.2, 1.0), lens=36, fstop=8, lineaire=True)
    epaule('y1', (.42, 2.75), (-.50, 4.9), vise=1.40, lens=29, fstop=8)
    S('y2', (-2.2, 6.6, 6.6), (-2.3, 7.1, 6.8), (-2.9, 13.2, 9.20), lens=52, fstop=8)
    s.C.installer()
    VISE = dict({f'dodo{i}': (BR[i][0] - .6, 5, 1.4) for i in range(5)}, hero=[[0, 'turbine'], [R['u1'], 'klaxon'], [R['x1'], (-.9, 3, 1.4)], [R['x2'], (-.3, -3, 1.4)]], turbine='hero', klaxon=[[0, 'hero'], [R['v1'], (.1, 9, 1)], [R['x1'], (.9, 3, 1.4)]], inspecteur='hero', cafe=(4.9, 3, 1.3), laisse=(9, 6.5, 1), arrose=(1.8, 8.6, .8), chien='cafe')
s.rendre(VISE, None)
