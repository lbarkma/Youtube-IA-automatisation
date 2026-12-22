# Short du 28/12 « Et si tu choisissais ta VITESSE chaque matin ? » (9:16) : B = boulangerie, A = partiel en amphi, G = gymnase.
# L'idée se voit sans le son : ta vitesse en km/h au-dessus de ta tête, des traits de lumière derrière toi, les autres décoiffés.
# Usage : FR=1,2,… python 3_scene.py B|A|G <sortie>   (essais : PLAN=a0,g3:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, F, FIN, FPS, T, w
import cartes_toi, effets_toi as FX
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/vitesse'); S, co = s.plan, s.co; JS = f'/tmp/vitesse/p_{s.dec}.json'
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/vitesse/ch_{s.dec}', couleur=lambda n: ROUGE if n >= 100 else ORANGE if n >= 4 else ('#4fb4ff', '#1a4a9a'), avance=.3)
def aller(nom, cles, lineaire=True):
    """Déplace un perso : [(t, (x, y, z)), …] ; entre deux clés identiques il ne bouge pas."""
    ob = co(nom)
    for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=F(t))
    if lineaire: FX._lineaire(ob)

if s.dec == 'B':
    import decor_boulangerie as BO
    pl = BO.boulangerie(s.sc); BO.lumiere(s.sc); cartes_toi.INCLINE_MAX = 12.0; G, DR = pl['g'], pl['d']; TX = DR[0] + .16; F0 = 1.42; hx, hy = G[0], G[1]; CPT = (-.82, 1.95, 0); BX, BY = pl['comptoir'][0] + .72, pl['comptoir'][1]
    s.cartes(JS, {'hero': G, 'theo': (TX, 1.42, 0), 'boul': (BX, BY, .02)})
    aller('hero', [(0, G), (R['b1'] - .01, G), (R['b1'] + .1, CPT), (R['b3'] - .05, CPT), (R['b3'] + .12, (3.0, .8, 0)), (R['b3'] + .2, (6, .8, 0)), (D, (6, .8, 0))])
    FX.trainee(s.sc, FPS, 0, (2.4, 1.6, 0), (hx + .1, hy + .10, 0), dur=.85, graine=1); FX.poussiere(s.sc, FPS, 0, (hx + .1, hy - .1, 0)); FX.trainee(s.sc, FPS, R['t2'], (2.4, 1.6, 0), (hx + .1, hy + .1, 0), dur=.4, graine=2); FX.trainee(s.sc, FPS, R['b1'], (hx, hy, 0), (CPT[0], CPT[1] + .05, 0), dur=.35, graine=3)
    FX.trainee(s.sc, FPS, R['b3'] + .04, (CPT[0], CPT[1], 0), (3.1, .9, 0), dur=.95, graine=4, n=15); FX.poussiere(s.sc, FPS, R['b3'], (CPT[0], CPT[1] - .1, 0), n=12)
    M = (hx + TX) / 2
    S('a0', (M + .05, -1.25, 1.42), (M + .02, -1.05, 1.42), (M, 1.3, 1.52), lens=24, fstop=5.6)
    S('a1', (TX - .28, -.35, 1.45), (TX - .24, -.2, 1.45), (TX - .02, 1.42, F0 + .1), lens=31, focus=co('theo'))
    S('h1', (hx + .3, hy - 1.75, 1.42), (hx + .26, hy - 1.6, 1.42), (hx, hy, F0 + .22), lens=29, focus=co('hero'))
    S('h2', (hx + .12, hy - 1.45, 1.42), (hx + .11, hy - 1.38, 1.42), (hx, hy, F0 + .20), lens=29, focus=co('hero'))
    S('h3', (M - .1, -1.55, 1.35), (M - .08, -1.35, 1.35), (M, 1.3, 1.38), lens=24, fstop=5.6)
    S('t1', (hx - .3, hy - 1.75, 1.35), (hx - .27, hy - 1.6, 1.35), (hx, hy, F0 + .16), lens=28, focus=co('hero'))
    S('t2', (M + .05, -1.35, 1.42), (M + .02, -1.15, 1.42), (M, 1.3, 1.5), lens=24, fstop=5.6)
    S('b1', (-.25, -.55, 1.5), (-.28, -.4, 1.5), (-.36, 2.6, 1.42), lens=25, fstop=5.6)
    S('b2', (-.42, .0, 1.52), (-.44, .12, 1.52), (-.50, 2.6, 1.5), lens=29, fstop=5.6)
    S('b3', (.25, -1.0, 1.45), (.25, -.9, 1.45), (.15, 2.4, 1.32), lens=22, fstop=8)
    S('b4', (BX + .22, 1.25, 1.55), (BX + .18, 1.4, 1.55), (BX, BY, 1.46), lens=30, focus=co('boul'))
    s.C.installer(); X = CH(); X.poser('hero', [(0, '900')], haut=80, fois='km/h', plages=[(0, T[1])], taille=1.5); X.poser('hero', [(T[1], '5'), *roule(R['h2'] - .05, R['h3'] + .35, 5, 900)], haut=80, fois='km/h', plages=[(T[1], R['b3'] + .06)])
    VISE = {'hero': [[0, 'theo'], [T[1], (hx + .9, -1, 1.3)], [R['h3'], 'theo'], [T[2], (hx + .9, -1, 1.3)], [T[3], (CPT[0] + 1.2, -.2, 1.35)]], 'theo': [[0, 'hero'], [R['b3'], (3, .8, 1.3)], [R['b4'], 'boul']], 'boul': [[0, 'hero'], [R['b3'], (3, .8, 1.3)], [w(3, 'où') - .05, 'theo']]}

if s.dec == 'A':
    import decor_fac as FAC
    from decor_maison_campagne import boite, uni
    pl = FAC.amphi(s.sc, 'PARTIEL', ('Durée : 2 heures', 'Début : 9 h 00')); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0, r1 = pl['rangs'][0], pl['rangs'][1]; y0, z0 = r0[0][1:]; y1, z1 = r1[0][1:]
    HX, LX, PR = -.42, .56, (-.55, 4.35, .16); F0 = 1.36; M = (HX + LX) / 2; CO = (HX + .40, 1.22, z0 + .32 + .84)   # copie sur le pupitre
    s.cartes(JS, {'hero': (HX, y0, z0), 'sofia': (LX, y0, z0), 'prof': PR, 'e1': (-1.5, y0, z0), 'e2': (-1.02, y1, z1), 'e3': (.07, y1, z1)})
    for i in range(7): f = boite('copie', (-.13, -.09, 0), (.13, .09, .006), uni('#ffffff', .7), .002); f.location = (CO[0], CO[1], CO[2] + .007 * i); f.rotation_euler.z = .12 * math.sin(i * 2.1)
    FX.fumee(s.sc, FPS, [(R['c2'], T[5]), (T[6], T[8])], (CO[0], CO[1], CO[2] + .05), n=11, h=.40, r=.036)
    S('c1', (M, y0 + 2.9, 1.8), (M, y0 + 2.7, 1.78), (M - .03, y0, z0 + F0 + .16), lens=22, fstop=8)
    S('c2', (HX + .28, y0 + 1.95, 1.62), (HX + .24, y0 + 1.75, 1.62), (HX + .03, y0, z0 + F0 + .10), lens=28, focus=co('hero'))
    S('c3', (M + .05, y0 + 2.6, 1.6), (M + .05, y0 + 2.45, 1.6), (M, y0, z0 + F0 + .2), lens=26, fstop=5.6)
    S('d1', (PR[0] + .1, PR[1] - 2.3, 1.55), (PR[0] + .08, PR[1] - 2.1, 1.55), (PR[0] - .22, PR[1], 1.80), lens=25, focus=co('prof'))
    S('d2', (PR[0] + .2, PR[1] - 1.9, 1.6), (PR[0] + .18, PR[1] - 1.75, 1.6), (PR[0] - .14, PR[1], 1.66), lens=28, focus=co('prof'))
    S('e1', (HX + .22, y0 + 1.85, 1.5), (HX + .2, y0 + 1.7, 1.5), (HX, y0, z0 + F0 + .18), lens=29, focus=co('hero'))
    S('e2', (M, y0 + 2.8, 1.75), (M, y0 + 2.6, 1.74), (M - .03, y0, z0 + F0 + .16), lens=23, fstop=8)
    S('f1', (M + .05, y0 + 2.45, 1.6), (M + .05, y0 + 2.3, 1.6), (M, y0, z0 + F0 + .14), lens=26, fstop=5.6)
    S('f2', (CO[0] + .25, y0 + 1.75, 1.75), (CO[0] + .2, y0 + 1.5, 1.7), (CO[0] - .02, y0 + .35, CO[2] + .24), lens=27, fstop=5.6)
    S('f3', (LX - .22, y0 + 1.75, 1.45), (LX - .2, y0 + 1.6, 1.45), (LX, y0, z0 + F0 + .06), lens=30, focus=co('sofia'))
    s.C.installer(); X = CH(); X.poser('hero', [(0, '5'), *roule(R['c2'], R['c2'] + .5, 5, 900)], haut=80, fois='km/h')
    VISE = {'hero': [[0, (HX + .3, y0 + .9, .9)], [R['c3'] + .3, 'prof'], [T[7], 'sofia']], 'sofia': [[0, (LX - .3, y0 + .9, .9)], [R['c3'], 'hero'], [T[5], 'prof'], [T[6], 'hero']], 'prof': 'hero', 'e1': [[0, (-1.4, 3, .9)], [R['c3'], 'hero']], 'e2': [[0, (-1, 3, .9)], [R['c3'], 'hero']], 'e3': [[0, (0, 3, .9)], [R['c3'], 'hero']]}

if s.dec == 'G':
    import decor_gymnase as GY
    pl = GY.gymnase(s.sc); GY.lumiere(s.sc); cartes_toi.INCLINE_MAX = 16.0; cx, cy, cz = pl['panier']; DEP, TH, SO, SO0, TH1 = (-.30, .55, 0), (1.0, 3.45, 0), (.50, 1.35, 0), (-1.25, 3.45, 0), (-.05, 3.0, 0); F0 = 1.42
    SAUT = (cx - .20, cy - .32, 1.18); ATT = (-.62, 1.30, 0); LENT0, LENT1 = (-.72, 1.55, .42), (-.52, 1.50, .52); g3 = R['g3']
    s.cartes(JS, {'hero': DEP, 'theo': TH, 'sofia': SO0})
    aller('sofia', [(0, SO0), (T[10] - .04, SO0), (T[10], SO), (D, SO)])
    aller('hero', [(0, DEP), (R['g2'] + .08, DEP), (R['g2'] + .30, (-.2, 2.9, 0)), (g3, (-.25, 3.3, .1)), (g3 + .22, SAUT), (R['i2'] - .04, SAUT), (R['i2'], ATT), (T[11] - .01, ATT), (T[11], LENT0), (R['v1'] - .04, LENT1), (R['v1'], ATT), (D, ATT)])
    aller('theo', [(0, TH), (R['i2'] - .04, TH), (R['i2'], (.72, 1.5, 0)), (T[10] - .04, (.72, 1.5, 0)), (T[10], TH1), (R['v3'] - .04, TH1), (R['v3'], (-1.25, 1.75, 0)), (R['v4'], (-1.25, 1.75, .30)), (D, (-1.25, 1.75, .38))])
    FX.trainee(s.sc, FPS, R['g2'] + .10, (DEP[0], DEP[1], 0), (-.2, 3.0, 0), dur=.8, n=18, graine=1, ep=1.5, plat=True); FX.poussiere(s.sc, FPS, R['g2'] + .06, (DEP[0], DEP[1], 0), n=12, r=.16); FX.trainee(s.sc, FPS, g3 + .04, (-.5, 2.6, .0), (SAUT[0], SAUT[1] + .05, 1.0), dur=.6, graine=2); FX.trainee(s.sc, FPS, R['v1'], (2.6, 1.9, 0), (ATT[0] + .1, ATT[1] + .1, 0), dur=.7, graine=3); FX.poussiere(s.sc, FPS, R['v1'], (ATT[0], ATT[1] - .1, 0))
    b = GY.ballon((cx, cy, cz + .5)); i1 = R['i1']
    for t, z in ((0, -5), (i1 + .12, -5), (i1 + .16, .16), (i1 + .30, -.18), (i1 + .46, -.75), (i1 + .5, -5)): b.location = (cx, cy, cz + z); b.keyframe_insert('location', frame=F(t))
    FX._lineaire(b); M = (ATT[0] + SO[0]) / 2
    S('g1', (DEP[0] + .3, DEP[1] - 2.0, 1.35), (DEP[0] + .26, DEP[1] - 1.85, 1.35), (DEP[0] + .06, DEP[1], F0 + .16), lens=26, fstop=5.6)
    S('g2', (.1, -1.7, 1.5), (.1, -1.45, 1.5), (0, 2.8, 1.5), lens=24, fstop=11)
    S('g3', (.55, .9, 1.5), (.5, 1.1, 1.55), (cx - .05, cy, 2.28), lens=22, fstop=8)
    S('i1', (.75, 2.0, 2.2), (.68, 2.15, 2.2), (cx - .06, cy, 2.52), lens=24, fstop=5.6)
    S('i2', (.07, -1.35, 1.45), (.07, -1.15, 1.45), (.05, 1.4, 1.42), lens=26, fstop=5.6)
    S('j1', (SO[0] - .28, SO[1] - 1.75, 1.42), (SO[0] - .24, SO[1] - 1.6, 1.42), (SO[0], SO[1], F0 + .08), lens=30, focus=co('sofia'))
    S('j2', (SO[0] - .1, SO[1] - 1.45, 1.42), (SO[0] - .08, SO[1] - 1.32, 1.42), (SO[0], SO[1], F0 + .04), lens=31, focus=co('sofia'))
    S('j3', (M, -1.2, 1.42), (M, -1.0, 1.42), (M, 1.35, 1.46), lens=25, fstop=5.6)
    S('k1', (M, -1.35, 1.40), (M, -1.2, 1.40), (M, 1.4, 1.52), lens=24, fstop=8)
    S('k2', (LENT0[0] + .62, -.45, 1.7), (LENT0[0] + .58, -.3, 1.7), (LENT0[0] + .08, 1.5, LENT0[2] + F0 + .1), lens=27, focus=co('hero'))
    S('k3', (.05, -1.9, 1.5), (.05, -1.75, 1.5), (M, 1.5, 1.45), lens=23, fstop=8)
    S('l1', (LENT0[0] + .62, -.2, 1.75), (LENT0[0] + .58, -.1, 1.75), (LENT0[0] + .10, 1.5, LENT0[2] + F0 + .16), lens=29, focus=co('hero'))
    S('l2', (M, -1.35, 1.42), (M, -1.2, 1.42), (M, 1.4, 1.52), lens=24, fstop=8)
    S('l3', (LENT1[0] + .6, -.25, 1.75), (LENT1[0] + .56, -.12, 1.75), (LENT1[0] + .05, 1.5, LENT1[2] + F0 + .1), lens=29, focus=co('hero'))
    S('v1', (M - .1, -1.35, 1.42), (M - .08, -1.2, 1.42), (M - .1, 1.35, 1.36), lens=24, fstop=8)
    S('v2', (ATT[0] + .28, ATT[1] - 1.8, 1.42), (ATT[0] + .24, ATT[1] - 1.65, 1.42), (ATT[0], ATT[1], F0 + .06), lens=28, focus=co('hero'))
    S('v3', (SO[0] - .25, SO[1] - 1.8, 1.42), (SO[0] - .22, SO[1] - 1.65, 1.42), (SO[0], SO[1], F0 - .06), lens=29, focus=co('sofia'))
    S('v4', (-.35, -1.7, 1.45), (-.35, -1.55, 1.45), (-.38, 1.5, 1.32), lens=23, fstop=8)
    S('v5', (M - .25, -1.75, 1.45), (M - .25, -1.45, 1.45), (M - .28, 1.4, 1.32), lens=23, fstop=8)
    s.C.installer(); X = CH(); X.poser('hero', [(0, '900'), *roule(R['j3'] + .1, T[11] + .1, 900, 1), (R['v1'], '900')], haut=80, fois='km/h'); X.poser('theo', [(0, '1')], haut=80, fois='km/h', plages=[(R['v4'], D)])
    VISE = {'hero': [[0, (DEP[0] + 1.1, -.9, 1.4)], [R['g2'], (1.2, 2.0, 1.4)], [R['i2'], 'theo'], [T[10], 'sofia'], [T[11], (LENT0[0] + 1.2, -.4, 1.5)], [T[12], 'sofia'], [R['v1'], (ATT[0] + .9, -1, 1.3)], [R['v3'], 'sofia']], 'theo': [[0, (0, 2.2, 1.5)], [R['i2'], 'hero'], [R['v4'], 'sofia']], 'sofia': [[0, (0, 2.2, 1.5)], [T[10], 'hero'], [R['j2'], (SO[0] - .9, -1, 1.3)], [R['j3'], 'hero'], [R['v3'], (SO[0] - .9, -1, 1.3)], [R['v4'], 'theo']]}

s.rendre(VISE, X)
