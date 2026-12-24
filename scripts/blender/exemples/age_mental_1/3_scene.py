# Short du 30/12 « Et si tu voyais l'ÂGE MENTAL de chacun ? » (9:16) : A = amphi, K = chambre et cabane de draps, U = campus, B = bal de Mamie.
# L'idée se voit sans le son : un âge au-dessus de chaque tête, qui ne va pas avec la personne.
# Usage : FR=1,2,… python 3_scene.py A|K|U|B <sortie>   (essais : PLAN=a0,k3:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/age'); S, co = s.plan, s.co; JS = f'/tmp/age/p_{s.dec}.json'; F0 = 1.42
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/age/ch_{s.dec}', couleur=lambda n: ROUGE if n < 10 else VERT if n < 30 else ORANGE, avance=.3); ANS = dict(haut=80, fois='ans')

if s.dec == 'A':
    import decor_fac as FAC
    pl = FAC.amphi(s.sc, 'LE DROIT', ('Être sérieux', 'Être adulte'), camembert='100 % adulte'); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0 = pl['rangs'][0]; y0, z0 = r0[0][1:]; HX = -.42; PR = (.55, 4.35, .16); FA = 1.36; px, py = PR[:2]
    s.cartes(JS, {'prof': PR, 'hero': (HX, y0, z0), 'e1': (.55, y0, z0), 'e2': (-1.40, y0, z0)})
    S('h2', (px + .12, py - 1.95, 1.60), (px + .10, py - 1.75, 1.60), (px, py, 1.84), lens=27, focus=co('prof'))
    S('h3', (HX - .2, y0 + 1.7, 1.52), (HX - .18, y0 + 1.58, 1.52), (HX, y0, z0 + FA + .06), lens=29, focus=co('hero'))
    S('a1', (px - .25, py - 2.7, 1.6), (px - .22, py - 2.5, 1.6), (px - .1, py, 1.80), lens=25, fstop=5.6)
    S('a2', (px + .18, py - 1.75, 1.6), (px + .15, py - 1.6, 1.6), (px, py, 1.80), lens=27, focus=co('prof'))
    S('d1', (px - .1, py - 2.35, 1.55), (px - .08, py - 2.2, 1.55), (px, py, 1.84), lens=25, focus=co('prof'))
    S('d2', (px + .2, py - 1.8, 1.6), (px + .18, py - 1.68, 1.6), (px, py, 1.82), lens=27, focus=co('prof'))
    S('d3', (px - .22, py - 1.9, 1.58), (px - .20, py - 1.78, 1.58), (px, py, 1.74), lens=27, focus=co('prof'))
    S('d4', (px + .1, py - 1.6, 1.6), (px + .08, py - 1.48, 1.6), (px, py, 1.82), lens=27, focus=co('prof'))
    s.C.installer(); X = CH(); X.poser('prof', [(0, '6')], **ANS); X.poser('e1', [(0, '9')], **ANS); X.poser('e2', [(0, '61')], **ANS)
    VISE = {'prof': [[0, (.9, 1.5, 1.6)], [T[1], (-.4, 1.0, 1.4)], [T[2], (1.1, 2.0, 1.5)], [T[3], (.2, 2.2, 1.1)]], 'hero': [[0, (HX + .7, y0 + 1.3, 1.3)]], 'e1': [[0, (.9, y0 + 1.5, 1.4)]], 'e2': [[0, 'hero']]}

if s.dec == 'K':
    import decor_chambre as DC
    pl = DC.chambre(s.sc, 'soir'); DC.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 12.0; TH, HE, MA = (0, 1.24, 0), (-.92, .62, 0), (-1.62, 2.30, 0); M2, H2 = (-1.86, 2.20, 0), (-1.12, 2.10, 0)   # M2, H2 : côte à côte devant la porte, pour la promesse
    s.cartes(JS, {'theo': TH, 'hero': HE, 'mamie': MA}); s.visible('hero', [(0, R['k2']), (R['k5'], R['m1']), (R['m4'], D)]); s.visible('mamie', [(R['m1'], R['m5']), (R['m6'], D)]); s.visible('theo', [(0, R['m1'])])
    for n, a, b in (('hero', HE, H2), ('mamie', MA, M2)):
        for f, q in ((1, a), (F(R['m4']) - 1, a), (F(R['m4']), b)): co(n).location = q; co(n).keyframe_insert('location', frame=f)
    S('k1', (-.15, -2.0, 1.45), (-.13, -1.8, 1.45), (-.2, 1.2, 1.36), lens=23, fstop=8)
    S('k2', (TH[0] + .22, TH[1] - 1.85, 1.40), (TH[0] + .19, TH[1] - 1.7, 1.40), (0, TH[1], F0 + .20), lens=28, focus=co('theo'))
    S('k3', (TH[0] - .12, TH[1] - 2.3, 1.35), (TH[0] - .1, TH[1] - 2.1, 1.35), (0, TH[1], F0 + .05), lens=25, focus=co('theo'))
    S('k4', (.15, -1.9, 1.25), (.13, -1.65, 1.25), (0, 1.3, 1.34), lens=22, fstop=8)
    S('k5', (HE[0] + .25, HE[1] - 1.7, 1.42), (HE[0] + .22, HE[1] - 1.55, 1.42), (HE[0], HE[1], F0), lens=29, focus=co('hero'))
    S('m1', (MA[0] + .45, MA[1] - 2.7, 1.42), (MA[0] + .42, MA[1] - 2.5, 1.42), (MA[0], MA[1], F0 + .02), lens=25, focus=co('mamie'))
    S('m2', (MA[0] + .2, MA[1] - 1.8, 1.42), (MA[0] + .18, MA[1] - 1.65, 1.42), (MA[0], MA[1], F0 + .18), lens=29, focus=co('mamie'))
    S('m3', (MA[0] - .1, MA[1] - 1.9, 1.40), (MA[0] - .08, MA[1] - 1.75, 1.40), (MA[0], MA[1], F0 + .16), lens=29, focus=co('mamie'))
    S('m3b', (MA[0] + .1, MA[1] - 2.35, 1.38), (MA[0] + .08, MA[1] - 2.15, 1.38), (MA[0], MA[1], F0 - .06), lens=25, focus=co('mamie'))
    S('m4', (-1.38, -.35, 1.45), (-1.40, -.15, 1.45), (-1.48, 2.15, 1.50), lens=25, fstop=8)
    S('m5', (H2[0] - .2, H2[1] - 1.75, 1.42), (H2[0] - .17, H2[1] - 1.6, 1.42), (H2[0], H2[1], F0 - .02), lens=28, focus=co('hero'))
    S('m6', (-1.44, -.25, 1.45), (-1.45, -.02, 1.45), (-1.48, 2.15, 1.50), lens=25, fstop=8)
    s.C.installer(); X = CH(); X.poser('theo', [(0, '4')], **ANS); X.poser('mamie', [(0, '19')], **ANS)
    VISE = {'theo': [[0, 'hero'], [R['k2'], (.7, -.4, 1.3)]], 'hero': [[0, 'theo'], [R['k5'], (-.1, -.8, 1.2)], [R['m4'], 'mamie'], [R['m5'], (-1.9, .6, 1.35)], [R['m6'], 'mamie']], 'mamie': [[0, (-.9, 0, 1.3)], [R['m3'], (-2.2, 0, 1.3)], [R['m4'], 'hero']]}

if s.dec == 'U':
    import decor_fac as FAC
    pl = FAC.campus(s.sc, FPS, D); FAC.lumiere(s.sc, 'soir'); s.cartes(JS, {'hero': pl['g'], 'lea': pl['d']}); (hx, hy, _), (lx, ly, _) = pl['g'], pl['d']
    S('u1', (0, -1.65, 1.42), (0, -1.45, 1.42), (0, hy, 1.50), lens=25, fstop=5.6)
    S('u2', (hx - .18, hy - 1.85, 1.38), (hx - .15, hy - 1.6, 1.38), (hx, hy, F0 + .20), lens=29, focus=co('hero'))
    S('u3', (hx + .22, hy - 1.6, 1.40), (hx + .20, hy - 1.5, 1.40), (hx, hy, F0 + .16), lens=30, focus=co('hero'))
    S('u4', (.05, -1.35, 1.42), (.05, -1.28, 1.42), (0, hy, 1.50), lens=25, fstop=5.6)
    S('u5', (hx - .12, hy - 1.45, 1.40), (hx - .10, hy - 1.32, 1.40), (hx, hy, F0 + .16), lens=29, focus=co('hero'))
    S('u6', (lx - .25, ly - 1.65, 1.42), (lx - .22, ly - 1.5, 1.42), (lx, ly, F0 + .02), lens=30, focus=co('lea'))
    S('u7', (lx + .2, ly - 1.7, 1.40), (lx + .18, ly - 1.58, 1.40), (lx, ly, F0 - .02), lens=28, focus=co('lea'))
    S('u8', (0, -1.55, 1.42), (0, -1.35, 1.42), (0, hy, 1.46), lens=25, fstop=5.6)
    S('u9', (hx + .16, hy - 1.75, 1.40), (hx + .14, hy - 1.6, 1.40), (hx, hy, F0 + .20), lens=28, focus=co('hero'))
    S('w1', (hx - .2, hy - 1.75, 1.42), (hx - .17, hy - 1.6, 1.42), (hx, hy, F0 - .04), lens=28, focus=co('hero'))
    S('i_msg', (hx + .1, hy - 1.7, 1.42), (hx + .1, hy - 1.65, 1.42), (hx + .3, hy + 2, 1.5), lens=28, fstop=2)
    S('v1', (.04, -1.6, 1.42), (.04, -1.45, 1.42), (0, hy, 1.40), lens=25, fstop=5.6)
    S('v2', (lx - .2, ly - 1.75, 1.40), (lx - .19, ly - 1.68, 1.40), (lx, ly, F0 - .06), lens=28, focus=co('lea'))
    s.C.installer(); X = CH(); X.poser('hero', [(0, '20'), *roule(R['u2'] + .15, FIN['u2'] - .25, 20, 3, pas=.09)], plages=[(0, T[13]), (T[16], D)], **ANS)
    VISE = {'hero': [[0, 'lea'], [R['u2'], (hx + .9, -1, 1.3)], [R['u4'], 'lea'], [R['u5'], (hx + .9, -1, 1.3)], [R['u6'], 'lea'], [R['u9'], (hx + .8, -1, 1.35)], [R['w1'], (hx - .7, -1, 1.1)], [R['v1'], 'lea']], 'lea': [[0, 'hero'], [R['u6'], (lx - 1.0, -1, 1.3)], [R['u8'], 'hero']]}

if s.dec == 'B':
    import math
    import decor_fete as FE
    from decor_boulangerie import _panneau
    from decor_hall_gare import image
    pl = FE.salle(s.sc, 'BAL DE MAMIE', 'bal', FPS, D); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; MA, HE = (.30, 1.55, 0), (-.46, 1.50, 0); mx, my = MA[:2]
    # l'heure tourne : le panneau de la scène change pour la dernière danse
    o = image('derniere', _panneau(['DERNIÈRE DANSE', 'dans 10 minutes'], 'derniere', '#2b2470', ('#ffd23a', '#ffffff'), 1650, 640, 230), 3.3, 1.28, (0, 4.58, 3.36), (math.pi / 2, 0, 0), emit=.9)
    for f, v in ((1, True), (F(R['c1']), False)): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)
    s.cartes(JS, {'mamie': MA, 'hero': HE}); s.visible('hero', [(R['v3'], T[17])]); s.cartes('/tmp/age/p_B2.json', {'x_papi1': (-1.62, 3.0, 0), 'x_mamie1': (-1.02, 3.2, 0), 'x_papi2': (1.55, 3.25, 0), 'x_mamie2': (.98, 3.0, 0)})
    BOUCLE = dict(lens=28, focus=co('mamie'))   # 1re et dernière image : même cadre, Mamie danse / Mamie attend
    S('a0', (mx + .14, my - 2.0, 1.44), (mx + .12, my - 1.85, 1.44), (mx, my, F0 + .14), **BOUCLE)
    S('h1', (.1, -1.9, 1.5), (.1, -1.75, 1.5), (.15, 2.4, 1.72), lens=23, fstop=8)
    S('b1', (mx - .1, my - 2.4, 1.42), (mx - .08, my - 2.2, 1.42), (mx, my, F0 + .08), lens=25, focus=co('mamie'))
    S('b2', (mx + .22, my - 1.8, 1.42), (mx + .2, my - 1.7, 1.42), (mx, my, F0 + .18), lens=29, focus=co('mamie'))
    S('b3', (mx - .2, my - 1.85, 1.42), (mx - .16, my - 1.55, 1.42), (mx, my, F0 + .20), lens=28, focus=co('mamie'))
    S('b4', (mx + .15, my - 1.65, 1.42), (mx + .13, my - 1.5, 1.42), (mx, my, F0 + .16), lens=29, focus=co('mamie'))
    S('b5', (mx - .16, my - 1.75, 1.42), (mx - .13, my - 1.55, 1.42), (mx, my, F0 + .18), lens=28, focus=co('mamie'))
    S('b6', (.3, -1.6, 1.5), (.3, -2.3, 1.55), (.24, 2.4, 1.72), lens=23, fstop=8)
    S('c1', (.1, -.9, 1.75), (.1, -.7, 1.80), (.05, 4.6, 2.75), lens=24, fstop=11)
    S('c2', (mx - .35, my - 2.5, 1.45), (mx - .32, my - 2.25, 1.45), (mx - .05, my, F0 + .10), lens=25, focus=co('mamie'))
    S('v3', (-.08, -.95, 1.45), (-.08, -.75, 1.45), (-.08, 1.5, 1.42), lens=24, fstop=5.6)
    S('v4', (mx + .15, my - 1.9, 1.42), (mx + .14, my - 1.8, 1.42), (mx, my, F0 + .12), lens=27, focus=co('mamie'))
    S('q1', (mx - .25, my - 1.8, 1.42), (mx - .22, my - 1.68, 1.42), (mx, my, F0 + .16), lens=28, focus=co('mamie'))
    S('q2', (mx + .30, my - 2.5, 1.44), (mx + .14, my - 2.0, 1.44), (mx, my, F0 + .14), **BOUCLE)
    t82 = R['b3'] + .1; s.C.installer(); X = CH(); X.poser('mamie', [(0, '19'), *roule(t82, t82 + .75, 19, 82, pas=.07), *roule(R['v3'] + .1, R['v3'] + .8, 82, 19, pas=.07), (T[17], '82')], **ANS)
    VISE = {'mamie': [[0, (.9, -.4, 1.3)], [R['b1'], (-.6, -.4, 1.2)], [R['b4'], (1.0, -.4, 1.2)], [R['b6'], (-.7, -.2, 1.3)], [R['v3'], 'hero'], [R['v4'], (-.6, -.3, 1.3)], [T[17], (1.0, -.2, 1.1)], [R['q2'], (.7, -.6, 1.4)]], 'hero': [[0, 'mamie']],
            'x_papi1': [[0, 'x_mamie1']], 'x_mamie1': [[0, 'x_papi1']], 'x_papi2': [[0, 'x_mamie2']], 'x_mamie2': [[0, 'x_papi2']]}

s.rendre(VISE, X)
