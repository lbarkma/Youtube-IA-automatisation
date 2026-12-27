# Short « Combien de RÊVES ta MÈRE a abandonnés pour toi ? » (9:16) : K = cuisine ce soir, J = la même autrefois, D = finale de danse, C = concours de chant.
# L'idée se voit sans le son : « 6 rêves abandonnés » en rouge au-dessus de Maman, et derrière elle une vitrine de rêves éteints.
# Usage : FR=1,2,… python 3_scene.py K|J|D|C <sortie>   (essais : PLAN=a0,e3:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_fete as DF
import decor_maman as DM
from chiffres_toi import ORANGE, ROUGE, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/mam'); S, co = s.plan, s.co; JS = f'/tmp/mam/p_{s.dec}.json'; F0 = 1.42; MOT = 'rêves abandonnés'; cartes_toi.INCLINE_MAX = 12.0
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/mam/ch_{s.dec}', couleur=lambda n: ORANGE if 0 < n < 6 else ROUGE, avance=.3)
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def niche(n, i, d0=1.30, d1=1.12, lens=28, dx=.10, dz=0.):
    """Gros plan d'une niche de la vitrine."""
    x, z, _, h = DM.NICHES[i]; c = z + h * .46; S(n, (x + dx, 2.46 - d0, c + .06), (x + dx * .6, 2.46 - d1, c + .04), (x, 2.46, c + dz), lens=lens, fstop=8)

if s.dec == 'K':
    P = DM.cuisine(s.sc); DM.lumiere(s.sc); et = lambda i, t: DM.eteint(P, FPS, i, t); al = lambda i, t: DM.allume(P, FPS, i, t)
    ME, MG, HD, BO = (0, 1.20, 0), (-.46, 1.10, 0), (.56, 1.02, 0), (-.72, 1.42, 0); po = P['poubelle']
    s.cartes(JS, {'mere': ME, 'hero': HD})
    s.placer('mere', [(0, ME), (R['e2'], MG), (R['e3'], ME), (R['f4'], MG), (R['g1'], ME), (R['g2'], MG), (R['h2'], ME), (R['i2'], MG), (R['i3'], ME), (R['k4'], MG), (R['l2'], ME), (R['m2'], MG), (R['o1'], ME), (R['q1'], MG), (R['q2'], ME)])
    s.placer('hero', [(0, HD), (R['j1'], BO), (R['k1'], HD)])
    s.visible('mere', [(R['a0'], R['a1']), (R['a2'], R['a3']), (R['d1'], R['e4']), (R['f4'], R['f5']), (R['g1'], R['h1']), (R['h2'], R['i1']), (R['i2'], R['j1']), (R['k3'], R['l1']), (R['l2'], R['n3']), (R['o1'], D)])
    s.visible('hero', [(R['a4'], R['d1']), (R['e2'], R['e3']), (R['e4'], R['g1']), (R['g2'], R['h1']), (R['i1'], R['i3']), (R['j1'], R['j2']), (R['k1'], R['k2']), (R['k4'], R['l2']), (R['m2'], R['o1']), (R['q1'], R['q2'])])
    al(6, 0)
    for i in range(6): et(i, 0)
    for k, i in enumerate((1, 2, 3)): al(i, R['a1'] - .03); et(i, R['a1'] + .10 + .13 * k)      # les rêves s'éteignent
    for i in (2, 3, 4, 5): al(i, R['d1'] - .03)
    for k, i in enumerate((2, 3, 4, 5)): et(i, R['d1'] + .14 + .15 * k)
    et(6, T[7] + .06)
    for k, i in enumerate((1, 4, 2, 5, 3, 6, 0)): al(i, R['k4'] + .05 + .21 * k)                  # elle te les a donnés, un par un
    for i in range(1, 7): et(i, R['l1'] - .03)
    DM.prend(P, FPS, 0, R['l1'] - .03); et(0, R['z'] - .03)
    BOUCLE = dict(lens=26, fstop=8)   # 1re et dernière image : même cadre
    S('a0', (.05, 1.20 - 1.95, 1.50), (.04, 1.20 - 1.75, 1.50), (.02, 1.20, F0 + .30), **BOUCLE)
    S('a1', (.26, .55, 1.80), (.30, .75, 1.78), (.24, 2.5, 1.70), lens=25, fstop=8)
    pres('a2', 'mere', ME, -.12, 1.85, 1.62, .32)
    niche('a3', 0, 1.25, 1.05)
    pres('a4', 'hero', HD, .16, 1.62, 1.42, .02)
    S('d1', (.05, -1.10, 1.56), (.05, -.80, 1.58), (.03, 2.0, 1.60), lens=25, fstop=8)
    pres('d2', 'mere', ME, .12, 1.95, 1.72, .32)
    pres('e1', 'mere', ME, .10, 1.85, 1.70, .02, vx=.05)
    S('e2', (.05, -1.55, 1.50), (.05, -1.35, 1.50), (.04, 1.1, 1.36), lens=25, fstop=8)
    pres('e3', 'mere', ME, -.14, 1.50, 1.36, .02)
    pres('e4', 'hero', HD, -.16, 1.62, 1.44, .02)
    pres('f1', 'hero', HD, .14, 1.60, 1.40, .02)
    S('f4', (.05, -1.50, 1.48), (.05, -1.22, 1.46), (.04, 1.1, 1.32), lens=25, fstop=8)
    pres('f5', 'hero', HD, -.16, 1.55, 1.38, .02)
    pres('g1', 'mere', ME, .20, 1.85, 1.70, -.02, vx=.14)
    S('g2', (.05, -1.45, 1.46), (.05, -1.22, 1.44), (.04, 1.1, 1.30), lens=25, fstop=8)
    niche('h1', 6, 1.25, 1.02)
    pres('h2', 'mere', ME, -.10, 1.95, 1.78, .32)
    pres('i1', 'hero', HD, .14, 1.50, 1.36, .02)
    S('i2', (.10, -1.35, 1.60), (.10, -1.05, 1.62), (.06, 1.6, 1.56), lens=24, fstop=8)
    pres('i3', 'mere', ME, .16, 1.58, 1.34, .02)
    S('j1', (-1.02, -.75, 1.46), (-1.05, -.45, 1.44), (-1.06, 1.7, .98), lens=25, fstop=8)
    S('j2', (po[0] + .02, po[1] - .74, 1.22), (po[0] + .02, po[1] - .62, 1.16), (po[0] + .02, po[1], .66), lens=30, fstop=8)
    S('j3', (po[0] + .02, po[1] - .52, 1.10), (po[0] + .02, po[1] - .47, 1.08), (po[0] + .02, po[1] + .02, .73), lens=32, fstop=8)
    S('j4', (po[0] + .02, po[1] - .50, 1.02), (po[0] + .02, po[1] - .44, .99), (po[0] + .02, po[1] - .02, .63), lens=32, fstop=8)
    S('j5', (1.52, 1.35, 2.18), (1.55, 1.60, 2.20), (1.62, 2.7, 2.26), lens=30, fstop=8)
    pres('k1', 'hero', HD, -.06, 1.80, 1.50, -.04, vx=-.10)
    S('k2', (.55, .70, 1.76), (-.45, .70, 1.72), (.55, 2.6, 1.72), (-.45, 2.6, 1.68), lens=25, fstop=8)
    pres('k3', 'mere', ME, -.12, 1.55, 1.42, .02)
    S('k4', (.05, -1.10, 1.62), (.05, -.98, 1.62), (.03, 2.0, 1.64), lens=25, fstop=8)
    S('k5', (.05, -1.45, 1.54), (.05, -1.05, 1.52), (.04, 1.3, 1.42), lens=25, fstop=8)
    pres('l1', 'hero', HD, -.16, 2.15, 1.95, -.10, vx=-.16)
    pres('l2', 'mere', ME, .12, 1.80, 1.55, -.06)
    pres('m1', 'mere', ME, -.14, 1.62, 1.40, .0)
    S('m2', (.09, -1.55, 1.48), (.09, -1.27, 1.46), (.08, 1.1, 1.32), lens=25, fstop=8)
    pres('n3', 'hero', HD, .16, 1.55, 1.34, .02)
    pres('o1', 'mere', ME, .12, 1.72, 1.56, -.04)
    pres('o2', 'mere', ME, -.12, 1.95, 1.62, .28)
    S('q1', (.05, -1.60, 1.52), (.05, -1.30, 1.50), (.04, 1.1, 1.38), lens=25, fstop=8)
    pres('q2', 'mere', ME, .06, 1.95, 1.60, .28)
    S('z', (.08, 1.20 - 2.15, 1.52), (.05, 1.20 - 1.95, 1.50), (.02, 1.20, F0 + .30), **BOUCLE)
    X = CH(); s.C.installer()
    X.poser('mere', [(0, '6'), (R['d1'] - .03, '2'), *[(R['d1'] + .14 + .15 * k, str(3 + k)) for k in range(4)], (T[7] + .06, '7'), (R['l1'], '6'), (R['o1'], '7')], haut=70, fois=MOT,
            plages=[(R['a0'], R['a1']), (R['a2'], R['a3']), (R['d1'], R['e1']), (R['e2'], R['e3']), (R['h2'], R['i1']), (R['i2'], R['i3']), (R['m2'], R['n1']), (R['o2'], D)], pulse=[(0, FIN['a0']), (R['d2'], R['e1']), (R['h2'], R['i1']), (R['z'], D)])
    VISE = {'mere': [[0, (-.6, -.5, .9)], [R['e1'], 'hero'], [R['h2'], (-.7, -.3, .9)], [R['i2'], (-1.4, .4, .8)], [R['k3'], 'hero'], [R['q1'], (-.6, .2, .8)], [R['q2'], (.1, -1.5, 1.45)], [R['z'], (-.6, -.5, .9)]],
            'hero': [[0, (-.1, -.6, 1.3)], [R['e2'], 'mere'], [R['i1'], (-.4, .2, 1.5)], [R['i2'], (-.2, 2.4, 1.7)], [R['j1'], (po[0], po[1], .6)], [R['k1'], (.1, -.2, 1.0)], [R['k4'], 'mere'], [R['n3'], (0, -.3, 1.1)], [R['o1'], 'mere']]}

if s.dec == 'J':
    import decor_papi as DP
    P = DM.cuisine(s.sc, (9, 10), jour=True); DM.lumiere(s.sc); JE, V = (.18, 1.20, 0), (.40, .70, .10); k = .66
    s.cartes(JS, {'jeune': JE, 'petit': V}); co('petit').scale = (k, k, k); v = DP.velo((.42, .60, 0), .0, .92)
    for o in [v, *v.children]: o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.hide_render = False; o.keyframe_insert('hide_render', frame=F(R['c1']))
    s.placer('jeune', [(0, JE), (R['c1'], (-.42, 1.10, 0)), (R['c2'], JE)]); s.visible('jeune', [(0, R['b3']), (R['b4'], R['c3'])]); s.visible('petit', [(R['c1'], R['c2'])])
    for i in range(7): DM.allume(P, FPS, i, 0)
    DM.eteint(P, FPS, 0, w(1, 'guitare') + .42); DM.eteint(P, FPS, 1, w(2, 'mer') - .02)
    S('b1', (-.12, -.95, 1.50), (-.06, -.62, 1.48), (-.02, 1.4, 1.36), lens=25, fstop=8)
    pres('b2', 'jeune', JE, .10, 1.95, 1.82, .30)
    niche('b3', 0, 1.35, 1.05)
    pres('b4', 'jeune', JE, -.12, 1.85, 1.70, .24)
    S('c1', (.12, -1.65, 1.30), (.15, -1.38, 1.26), (.14, .9, 1.10), lens=25, fstop=8)
    pres('c2', 'jeune', JE, .12, 1.90, 1.78, .30)
    niche('c3', 1, 1.25, .98)
    X = CH(); s.C.installer()
    X.poser('jeune', [(0, '0'), (w(1, 'un') - .02, '1'), (w(2, 'deux') - .02, '2')], haut=70, fois=MOT, plages=[(R['b2'], R['b3']), (R['b4'], R['c3'])], pulse=[(R['b2'], R['b3']), (R['c2'], R['c3'])])
    VISE = {'jeune': [[0, (-.3, -.3, .9)], [R['b4'], (-1.2, 1.6, 1.4)], [R['b4'] + .30, (-.3, -.3, .9)], [R['c1'], 'petit'], [R['c2'], (-.8, 1.8, 1.6)]], 'petit': [[0, (2.0, -.2, .9)]]}

if s.dec == 'D':
    P = DF.salle(s.sc, 'FINALE DE DANSE', 'bal', FPS, D, haut_titre=.12); DF.lumiere(s.sc); LG, LC, HG = (-.42, 1.10, 0), (0, 1.20, 0), (.46, 1.05, 0)
    s.cartes(JS, {'lea': LG, 'hero': HG}); s.placer('lea', [(0, LG), (R['f3'], LC), (R['v2'], LG)]); s.visible('hero', [(R['f2'], R['f3']), (R['v2'], D)])
    S('f2', (.02, -2.35, 1.60), (.02, -1.95, 1.62), (.02, 1.6, 1.70), lens=24, fstop=8)
    pres('f3', 'lea', LC, .06, 1.95, 1.75, .10, lens=26)
    pres('n1', 'lea', LC, -.04, 1.90, 1.74, .10, lens=26)
    S('n2', (.02, -1.70, 1.62), (.02, -2.30, 1.66), (.02, 1.6, 1.76), lens=24, fstop=8)
    S('v2', (.02, -1.85, 1.50), (.02, -1.50, 1.50), (.02, 1.3, 1.44), lens=24, fstop=8)
    X = None; s.C.installer(); VISE = {'lea': [[0, 'hero'], [R['f3'], (.5, -.7, 1.35)], [R['n1'], (.8, -.5, 1.3)], [R['v2'], 'hero']], 'hero': [[0, 'lea']]}

if s.dec == 'C':
    P = DF.salle(s.sc, 'CONCOURS DE CHANT', 'nouvel_an', FPS, D, haut_titre=.12); DF.lumiere(s.sc); M, H = (-.20, 1.75, 0), (.66, .98, 0)
    DM.micro_pied((-.30, 1.50, 0), 1.00); DF.confettis(s.sc, FPS, R['v1'] + .1, 2.2, 130)
    s.cartes(JS, {'mere': M, 'hero': H})
    S('v1', (.12, -1.55, 1.44), (.10, -1.10, 1.46), (.12, 1.8, 1.50), lens=24, fstop=8)
    X = None; s.C.installer(); VISE = {'mere': [[0, (.35, -.6, 1.35)]], 'hero': [[0, 'mere']]}

s.rendre(VISE, X)
