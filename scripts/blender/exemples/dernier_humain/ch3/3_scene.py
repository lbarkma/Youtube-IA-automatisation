# Chapitre 3 de la longue « dernier humain » (16:9). FR=1,2,… python 3_scene.py A|B|C sortie   (essais : PLAN=a1,d2:.9 PCT=50)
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
s = Scene(temps, '/tmp/dh3', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0; JS = f'/tmp/dh3/p_{s.dec}.json'; k = Cadres(s); fixe, epaule, pres, duo = k.fixe, k.epaule, k.pres, k.duo

if s.dec == 'A':
    P = LR.cantine(s.sc); LR.lumiere(s.sc); HE, LE, GG, DD = P['g'], P['d'], P['gg'], P['dd']; F1, F2, F3 = P['fond']; hx, lx = HE[0], LE[0]; M = (hx + lx) / 2; DB = (.62, 1.42, 0); IA, IB = (2.9, 2.05, 0), (.30, 2.05, 0); px, py, pz = P['pile']
    s.cartes(JS, {'hero': HE, 'lea': LE, 'inspecteur': IA, 'passant4': GG, 'passant2': F1, 'passant6': F2, 'passant7': F3, 'passant9': DD})
    s.placer('lea', [(0, DB), (R['c1'], LE)]); s.visible('lea', [(R['b1'], D + 1)]); s.visible('inspecteur', [(R['g1'], D + 1)]); k.aller('inspecteur', [(0, IA), (R['g1'], IA), (FIN['g1'], IB), (D, IB)]); k.seulement('passant9', ('a1', 'b2'), ('g1', 'i4'))
    V.foule(s.C, figurants(), [(-2.3, 3.62, -.26), (-.75, 3.62, -.26), (.45, 3.62, -.26)], FPS, D, graine=4)
    c = (.62, 1.80, 1.42); [FX.poussiere(s.sc, FPS, t, c, n=9, r=.07, dur=.4, coul='#ffd23a', graine=i + 3) for i, t in enumerate((w(11, 'claque') + .02, w(11, 'claque') + .52))]
    S('a1', (2.5, -2.3, 2.25), (2.2, -2.0, 2.05), (.0, 1.7, 1.05), lens=24, fstop=8)
    S('a2', (-1.02, -.62, 1.52), (-1.10, -.45, 1.50), (-1.32, 1.3, 1.20), lens=28, fstop=5.6)
    S('a3', (hx + .30, HE[1] - 1.65, 1.38), (hx + .27, HE[1] - 1.52, 1.38), (hx + .03, HE[1], 1.28), lens=30, focus=co('hero'))
    fixe('a4', (hx - .28, HE[1] - 1.30, 1.42), (hx, HE[1], 1.36), lens=33, focus=co('hero'))
    S('b1', (-.95, -.55, 1.50), (-.85, -.45, 1.50), (.20, 1.32, 1.36), lens=27, fstop=5.6)
    fixe('b2', (.50, -.05, 1.50), (.62, 1.42, 1.50), lens=31, focus=co('lea'))
    S('c1', (lx - .32, LE[1] - 1.65, 1.38), (lx - .27, LE[1] - 1.45, 1.38), (lx, LE[1], 1.32), lens=31, focus=co('lea'))
    S('c2', (lx + .10, LE[1] - 1.12, 1.34), (lx + .08, LE[1] - .98, 1.34), (lx, LE[1], 1.30), lens=36, focus=co('lea'))
    fixe('c3', (lx + .42, LE[1] - 1.55, 1.30), (lx, LE[1], 1.32), lens=29, focus=co('lea'))
    S('d1', (M + .55, -.75, 1.46), (M + .48, -.65, 1.46), (M - .22, 1.18, 1.26), lens=29, fstop=5.6)
    fixe('d2', (lx - .20, LE[1] - 1.25, 1.36), (lx, LE[1], 1.32), lens=34, focus=co('lea'))
    fixe('d3', (M, -1.05, 1.45), (M, 1.18, 1.26), lens=29, fstop=5.6)
    S('e1', (hx + .25, HE[1] - 1.45, 1.36), (hx + .22, HE[1] - 1.35, 1.36), (hx, HE[1], 1.32), lens=33, focus=co('hero'))
    S('e2', (lx - .25, LE[1] - 1.45, 1.36), (lx - .22, LE[1] - 1.35, 1.36), (lx, LE[1], 1.32), lens=33, focus=co('lea'))
    S('e3', (M - .60, -.70, 1.46), (M - .52, -.60, 1.46), (M + .16, 1.18, 1.26), lens=29, fstop=5.6)
    S('e4', (px + .10, py - .52, 1.06), (px + .04, py - .40, 1.02), (px - .02, py, .84), lens=36, fstop=5.6)
    S('f1', (hx - .22, HE[1] - 1.55, 1.36), (hx - .20, HE[1] - 1.42, 1.36), (hx + .02, HE[1], 1.28), lens=31, focus=co('hero'))
    S('g1', (M, -1.35, 1.62), (M - .02, -1.15, 1.60), (M + .02, 1.5, 1.40), lens=26, fstop=8)
    S('g2', (.62, .95, 1.30), (.60, 1.05, 1.28), (.58, 2.0, 1.10), lens=36, fstop=5.6)
    fixe('h1', (.05, .72, 1.40), (.36, 2.05, 1.34), lens=29, focus=co('inspecteur'))
    fixe('i1', (.62, .40, 1.36), (.40, 2.05, 1.32), lens=27, fstop=5.6)
    fixe('i2', (M, -.95, 1.50), (M, 1.5, 1.36), lens=27, fstop=8)
    S('i3', (hx + .20, HE[1] - 1.45, 1.36), (hx + .18, HE[1] - 1.32, 1.36), (hx, HE[1], 1.32), lens=33, focus=co('hero'))
    fixe('i4', (hx + .06, HE[1] - 1.08, 1.34), (hx, HE[1], 1.36), lens=36, focus=co('hero'))
    s.C.installer()
    VISE = {'hero': [[0, (hx + .4, -1.5, 1.2)], [R['a3'], (hx + 1.4, -1, 1.3)], [R['a4'], (hx - 1.2, -1, 1.7)], [R['b1'], 'lea'], [R['f1'], (hx + .2, -1.6, 1.2)], [R['f1'] + .7, 'lea'], [R['g1'], (hx + 1.5, -.6, 1.3)], [R['i3'], (hx - .8, -1.2, 1.1)]], 'lea': [[0, 'hero'], [R['c1'], (lx - .3, -1.6, 1.35)], [R['c3'] + .7, (lx + 1.4, -1, 1.3)], [R['d1'], 'hero'], [R['e2'], (lx + 1.3, -1, 1.2)], [R['e3'], 'hero'], [R['g1'], (lx - 1.4, -.6, 1.3)], [R['i3'], 'hero']],
            'inspecteur': [[0, (-2, .6, 1.2)], [R['g2'], (1.6, .4, .9)], [R['h1'], (1.4, .8, .9)]], 'passant4': [[0, (-1.4, -1.5, 1.2)], [R['b1'], 'lea']], 'passant9': 'passant4', 'passant2': 'passant6', 'passant6': 'passant2', 'passant7': 'passant6'}

if s.dec == 'B':
    P = LR.amphi(s.sc); LR.lumiere(s.sc); r = P['rangs']; HE, LE = r[0][3], r[0][4]; PR = (.15, 4.35, .10); PF = (-2.95, 3.35, .16); hx, lx, y0 = HE[0], LE[0], HE[1]; M = (hx + lx) / 2; Z = 1.10 + .24   # yeux d'un élève assis
    s.cartes(JS, {'hero': HE, 'lea': LE, 'ampoule': PR, 'ampoule_gel': (.62, 4.30, .12), 'n4': r[0][2], 'n7': r[0][5], 'n9': r[1][3], 'n12': r[1][4], 'n15': r[1][2]})
    k.seulement('ampoule', ('j1', 's2')); k.seulement('ampoule_gel', ('s3', 't2')); s.placer('ampoule', [(0, PR), (R['m1'], (-1.62, 4.42, .16)), (R['n1'], PR), (R['n2'], (-.1, 4.35, .10)), (R['n3'], PR), (R['s1'], PF), (R['s2'], (2.95, 4.0, .16))])
    V.foule(s.C, figurants(), [r[0][1], r[0][6], r[1][1], r[1][5], r[1][0], r[1][6]] + [q for i in (2, 3, 4) for q in r[i]], FPS, D, graine=9)
    # la climatisation : un boîtier au mur et son souffle glacé
    bl, gl = LR.uni('#fff6e4', .4), LR.uni('#d8f4ff', .3, 0, 1.6); LR.boite('clim', (2.35, 4.72, 3.22), (3.75, 4.99, 3.62), bl, .05); LR.boite('clim_f', (2.45, 4.70, 3.26), (3.65, 4.73, 3.34), LR.uni('#2b3a6a', .5), .01); LR.boule('clim_v', (3.6, 4.71, 3.52), .035, LR.uni('#4ae07a', .3, 0, 2.5), seg=12)
    k.voir([LR.boite('gel_t', (2.55 + .27 * i, 4.60, 2.70 - .12 * (i % 2)), (2.60 + .27 * i, 4.62, 3.22), gl, .02) for i in range(5)], (R['s2'] + .35, D)); FX.fumee(s.sc, FPS, [(R['s3'] - .4, D)], (.62, 4.2, 1.95), n=7, h=.5, r=.035)
    S('j1', (-2.7, 1.55, 1.75), (-2.4, 1.75, 1.75), (.35, 4.75, 1.80), lens=22, fstop=8)
    S('j2', (.55, 2.05, 1.62), (.48, 2.22, 1.62), (.16, 4.35, 1.66), lens=30, focus=co('ampoule'))
    S('j3', (-.35, 2.72, 1.55), (-.30, 2.86, 1.55), (.02, 4.35, 1.52), lens=36, focus=co('ampoule'))
    S('k1', (.35, 2.55, 1.66), (.32, 2.68, 1.66), (.15, 4.35, 1.74), lens=33, focus=co('ampoule'))
    S('k2', (hx - .55, y0 + 2.15, 1.55), (hx - .45, y0 + 1.95, 1.52), (hx + .15, y0, Z), lens=28, fstop=5.6)
    fixe('l1', (M, y0 + 1.95, 1.45), (M, y0, Z), lens=29, fstop=5.6)
    fixe('l2', (hx + .12, y0 + 1.30, 1.40), (hx, y0, Z + .03), lens=34, focus=co('hero'))
    S('m1', (-.55, 2.45, 1.70), (-.62, 2.60, 1.72), (-1.12, 4.7, 1.95), lens=28, fstop=8)
    S('m2', (-1.35, 2.75, 1.66), (-1.38, 2.88, 1.66), (-1.62, 4.42, 1.78), lens=32, focus=co('ampoule'))
    S('n1', (.45, 2.75, 1.62), (.40, 2.88, 1.62), (.15, 4.35, 1.74), lens=34, focus=co('ampoule'))
    S('n2', (.95, 3.15, 2.05), (1.02, 3.35, 2.08), (1.25, 4.9, 2.18), lens=30, fstop=8)
    S('n3', (.15, 2.95, 1.35), (.15, 3.25, 1.40), (.15, 4.35, 1.74), lens=31, focus=co('ampoule'))
    S('o1', (-.10, 3.05, 1.72), (-.06, 3.18, 1.72), (.15, 4.35, 1.80), lens=37, focus=co('ampoule'))
    fixe('o2', (M + .1, y0 + 2.55, 1.62), (M, y0 - .2, 1.36), lens=25, fstop=8)
    S('p1', (.4, 4.35, 2.75), (.4, 4.10, 2.65), (.3, -1.6, 1.35), lens=22, fstop=11)
    S('p2', (-.75, y0 + 1.55, 1.44), (.95, y0 + 1.55, 1.44), (-.60, y0, Z), (lx, y0, Z), lens=30, fstop=5.6, lineaire=True)
    S('q1', (hx - .30, y0 + 1.60, 1.44), (hx - .26, y0 + 1.45, 1.43), (hx, y0, Z), lens=31, focus=co('hero'))
    S('q2', (hx + .10, y0 + 1.25, 1.42), (hx + .08, y0 + 1.12, 1.38), (hx + .02, y0, 1.14), lens=33, fstop=5.6)
    fixe('q3', (M - .1, y0 + 1.62, 1.40), (M - .1, y0, Z - .04), lens=30, fstop=5.6)
    S('r1', (.05, 2.62, 1.62), (.08, 2.75, 1.62), (.15, 4.35, 1.74), lens=32, focus=co('ampoule'))
    S('s1', (-.55, 1.75, 1.85), (-.75, 1.80, 1.90), (-3.4, 3.1, 2.15), lens=24, fstop=8)
    S('s2', (1.55, 2.05, 1.70), (1.70, 2.20, 1.72), (3.0, 4.5, 2.30), lens=26, fstop=8)
    S('s3', (.55, 2.25, 1.62), (.58, 2.50, 1.62), (.62, 4.30, 1.72), lens=29, fstop=5.6)
    S('t1', (.40, 2.85, 1.66), (.42, 2.98, 1.66), (.62, 4.30, 1.76), lens=35, focus=co('ampoule_gel'))
    fixe('t2', (.95, 2.80, 1.56), (.60, 4.30, 1.68), lens=31, focus=co('ampoule_gel'))
    s.C.installer(); L_ = (hx, y0, 1.3)
    VISE = {'hero': [[0, 'ampoule'], [R['l1'], (hx - 1.2, y0 + 2, 1.6)], [R['l2'], (hx + .1, y0 + 3, 1.36)], [R['p1'], 'ampoule'], [R['p2'], (hx - 1.4, y0 + 1.4, 1.8)], [R['q1'], (hx + .3, y0 + 2.2, 1.2)], [R['q2'], (hx + .3, y0 + 1.4, .8)], [R['r1'], 'ampoule']], 'lea': [[0, 'ampoule'], [R['l1'], (lx + 1.2, y0 + 2, 1.6)], [R['p2'], (lx + 1.4, y0 + 1.4, 1.8)], [R['q1'], 'hero'], [R['s1'], 'ampoule']],
            'ampoule': [[0, L_], [R['m1'], (-.6, 2, 1.7)], [R['m2'], L_], [R['s1'], (-4, 3, 3)], [R['s2'], (3.2, 3.5, 3.4)]], 'ampoule_gel': L_, **{n: 'ampoule' for n in ('n4', 'n7', 'n9', 'n12', 'n15')}}

if s.dec == 'C':
    P = LR.garage(s.sc, FPS, D); LR.lumiere(s.sc); HE, HB, CR, CO, CC = (0, 1.55, .145), (.42, .55, 0), (-.98, 1.00, 0), (-.40, 1.22, .0), (-.62, .98, 0); KL = (2.05, .55, 0)
    s.cartes(JS, {'hero': HE, 'cric': CR, 'klaxon': KL}); s.placer('hero', [(0, HE), (R['ee1'], HB)]); s.placer('cric', [(0, CR), (R['w1'], CC), (R['aa1'], CO), (R['bb1'], CC), (R['dd2'], (2.05, 1.10, 0)), (R['ee1'], (-.52, 1.25, 0))]); s.placer('klaxon', [(0, KL), (R['dd1'], (1.45, 1.10, 0))]); k.seulement('klaxon', ('u1', 'cc1'), 'ee1')
    # le tampon s'abat sur la fiche ; l'encre « BON » apparaît dessous
    q, t = k.groupe('tampon', 'tam', 'tam_m'), w(33, 'tamponne') + .05; k.bouger(q, [(0, (0, 0, 0)), (R['dd1'], (-.40, 0, .34)), (t, (-.40, 0, .34)), (t + .12, (-.40, 0, .022)), (t + .34, (-.40, 0, .022)), (t + .55, (-.52, .12, .30))])
    k.voir([o for o in bpy.data.objects if o.name.split('.')[0] in ('tam', 'tam_m')], (0, FIN['dd1']))
    bon = [LR.image('bon', V._affiche('bon_service', [('BON', 150, 105), ('POUR LE SERVICE', 60, 215)], 520, 300, '#fff3c0', '#e8203a', '#e8203a'), .30, .175, (2.77, 1.49, .9475), (0, 0, .03), emit=.15)]; k.voir(bon, (t + .12, D))
    S('u1', (-2.15, -3.1, 1.85), (-1.90, -2.8, 1.80), (.25, 2.4, 1.45), lens=23, fstop=8)
    S('u2', (.35, -.55, .75), (.25, -.40, .85), (0, 1.75, 1.95), lens=24, fstop=8)
    S('u3', (-1.35, -.95, 1.42), (-1.28, -.80, 1.42), (-.90, 1.00, 1.42), lens=30, focus=co('cric'))
    pres('v1', CR, d=1.40, dx=.35, focus=co('cric'))
    pres('v2', HE, d=1.55, dx=-.25, vise=1.44, z=1.40, focus=co('hero'))
    fixe('w1', (.62, .18, 1.56), (-.22, 1.40, 1.52), lens=29, fstop=5.6)
    fixe('w2', (-.30, -.35, 1.50), (-.62, .98, 1.50), lens=34, focus=co('cric'))
    pres('x1', HE, d=1.30, dx=.22, vise=1.46, z=1.42, lens=34, focus=co('hero'))
    duo('y1', CC, HE, d=1.85, lens=29, vise=1.46)
    S('y2', (.06, .62, 1.55), (.04, .74, 1.55), (0, 1.55, 1.54), lens=38, focus=co('hero'))
    fixe('z1', (.18, .05, 1.50), (.04, 1.55, 1.58), lens=34, focus=co('hero'))
    S('aa1', (.05, -.55, 1.48), (.0, -.42, 1.48), (-.22, 1.40, 1.40), lens=30, fstop=5.6)
    S('aa2', (.16, .42, 1.20), (.10, .62, 1.16), (.0, 1.55, 1.12), lens=33, fstop=5.6)
    fixe('aa3', (-.25, .05, 1.52), (-.25, 1.38, 1.54), lens=33, fstop=5.6)
    fixe('bb1', (-.45, -.30, 1.46), (-.62, .98, 1.52), lens=34, focus=co('cric'))
    S('bb2', (-.15, .28, 1.50), (-.12, .40, 1.50), (0, 1.55, 1.58), lens=33, focus=co('hero'))
    fixe('bb3', (.02, .78, 1.58), (0, 1.55, 1.53), lens=40, focus=co('hero'))
    duo('cc1', CC, HE, d=1.90, lens=29, vise=1.46, dx=.2)
    S('dd1', (2.55, .72, 1.42), (2.58, .80, 1.36), (2.76, 1.49, .97), lens=30, fstop=5.6)
    S('dd2', (2.25, -.35, 1.42), (2.22, -.22, 1.42), (2.10, 1.10, 1.34), lens=31, focus=co('cric'))
    fixe('dd3', (1.55, -.45, 1.30), (2.05, 1.10, 1.36), lens=28, focus=co('cric'))
    S('dd4', (2.85, -.10, 1.55), (2.78, .02, 1.55), (2.05, 1.10, 1.40), lens=31, focus=co('cric'))
    S('ee1', (.35, -1.15, 1.42), (.33, -.98, 1.42), (.25, .75, 1.40), lens=28, focus=co('hero'))
    s.C.installer(); FA = (.1, -2, 1.5)
    VISE = {'hero': [[0, 'cric'], [R['u2'], (.5, -1, 3)], [R['u3'], 'cric'], [R['y2'], (0, .9, 1.35)], [R['z1'], FA], [R['aa1'], 'cric'], [R['aa2'], (.6, -1, 1.5)], [R['aa3'], 'cric'], [R['bb2'], 'cric'], [R['bb3'], (-1.4, -.4, 1.5)], [R['cc1'], 'cric'], [R['ee1'], (.3, -3, 1.45)]], 'cric': [[0, 'hero'], [R['aa1'], (.4, -.8, 1.4)], [R['aa3'], 'hero'], [R['bb1'], (.4, -1, 1.9)], [R['cc1'], 'hero'], [R['dd2'], (2.6, -1, 1.5)], [R['dd3'], (1.2, -1.2, 2.2)], [R['ee1'], 'hero']], 'klaxon': 'hero'}
s.rendre(VISE, None)
