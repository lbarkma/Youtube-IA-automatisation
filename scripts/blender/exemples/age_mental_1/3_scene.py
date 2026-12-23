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
    S('a0', (px + .12, py - 1.85, 1.60), (px + .10, py - 1.70, 1.60), (px, py, 1.80), lens=27, focus=co('prof'))
    S('h1', (HX + .4, y0 + 3.4, 1.85), (HX + .4, y0 + 3.15, 1.83), (HX, y0, z0 + FA + .12), lens=23, fstop=8)
    S('h2', (.75, y0 + 2.0, 1.55), (.72, y0 + 1.85, 1.55), (.55, y0, z0 + FA + .18), lens=28, focus=co('e1'))
    S('h3', (HX - .2, y0 + 1.7, 1.52), (HX - .18, y0 + 1.58, 1.52), (HX, y0, z0 + FA + .06), lens=29, focus=co('hero'))
    S('a1', (px - .25, py - 2.7, 1.6), (px - .22, py - 2.5, 1.6), (px - .1, py, 1.80), lens=25, fstop=5.6)
    S('a2', (px + .18, py - 1.75, 1.6), (px + .15, py - 1.6, 1.6), (px, py, 1.80), lens=27, focus=co('prof'))
    S('d1', (px - .1, py - 2.35, 1.55), (px - .08, py - 2.2, 1.55), (px, py, 1.84), lens=25, focus=co('prof'))
    S('d2', (px + .2, py - 1.8, 1.6), (px + .18, py - 1.68, 1.6), (px, py, 1.82), lens=27, focus=co('prof'))
    S('d3', (px - .22, py - 1.9, 1.58), (px - .20, py - 1.78, 1.58), (px, py, 1.74), lens=27, focus=co('prof'))
    S('d4', (px + .1, py - 1.6, 1.6), (px + .08, py - 1.48, 1.6), (px, py, 1.82), lens=27, focus=co('prof'))
    s.C.installer(); X = CH(); X.poser('prof', [(0, '6')], **ANS); X.poser('e1', [(R['h1'], '9')], **ANS); X.poser('e2', [(R['h1'], '61')], **ANS)
    VISE = {'prof': [[0, (.9, 1.5, 1.6)], [T[1], (-.4, 1.0, 1.4)], [T[2], (1.1, 2.0, 1.5)], [T[3], (.2, 2.2, 1.1)]], 'hero': [[0, 'e1'], [R['h3'], (HX + .7, y0 + 1.3, 1.3)]], 'e1': [[0, (.9, y0 + 1.5, 1.4)]], 'e2': [[0, 'hero']]}

if s.dec == 'K':
    import decor_chambre as DC
    pl = DC.chambre(s.sc, 'soir'); DC.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 12.0; TH, HE, SO, MA = (0, 1.24, 0), (-.92, .62, 0), (.72, .72, 0), (-1.62, 2.30, 0); FS = F0 * .72; M = (HE[0] + SO[0]) / 2
    s.cartes(JS, {'theo': TH, 'hero': HE, 'soeur': SO, 'mamie': MA}); co('soeur').scale = (.72, .72, .72); s.visible('hero', [(0, R['k2']), (R['k5'], R['m1']), (R['m4'], D)]); s.visible('soeur', [(R['s1'], R['m1']), (R['m4'], D)]); s.visible('mamie', [(R['m1'], D)])
    S('k1', (-.15, -2.0, 1.45), (-.13, -1.8, 1.45), (-.2, 1.2, 1.36), lens=23, fstop=8)
    S('k2', (TH[0] + .22, TH[1] - 1.85, 1.40), (TH[0] + .19, TH[1] - 1.7, 1.40), (0, TH[1], F0 + .20), lens=28, focus=co('theo'))
    S('k3', (TH[0] - .12, TH[1] - 2.3, 1.35), (TH[0] - .1, TH[1] - 2.1, 1.35), (0, TH[1], F0 + .05), lens=25, focus=co('theo'))
    S('k4', (.15, -1.9, 1.25), (.13, -1.65, 1.25), (0, 1.3, 1.34), lens=22, fstop=8)
    S('k5', (HE[0] + .25, HE[1] - 1.7, 1.42), (HE[0] + .22, HE[1] - 1.55, 1.42), (HE[0], HE[1], F0), lens=29, focus=co('hero'))
    S('s1', (M, -1.85, 1.35), (M, -1.7, 1.35), (M, .7, 1.26), lens=24, fstop=5.6)
    S('s2', (SO[0] - .22, SO[1] - 1.6, 1.10), (SO[0] - .19, SO[1] - 1.45, 1.10), (SO[0], SO[1], FS + .18), lens=29, focus=co('soeur'))
    S('s3', (SO[0] + .16, SO[1] - 1.55, 1.08), (SO[0] + .14, SO[1] - 1.42, 1.08), (SO[0], SO[1], FS + .10), lens=28, focus=co('soeur'))
    S('s4', (M - .05, -1.75, 1.35), (M - .05, -1.55, 1.35), (M, .7, 1.24), lens=24, fstop=5.6)
    S('m1', (MA[0] + .45, MA[1] - 2.7, 1.42), (MA[0] + .42, MA[1] - 2.5, 1.42), (MA[0], MA[1], F0 + .02), lens=25, focus=co('mamie'))
    S('m2', (MA[0] + .2, MA[1] - 1.8, 1.42), (MA[0] + .18, MA[1] - 1.65, 1.42), (MA[0], MA[1], F0 + .18), lens=29, focus=co('mamie'))
    S('m3', (MA[0] + .1, MA[1] - 2.35, 1.38), (MA[0] + .08, MA[1] - 2.15, 1.38), (MA[0], MA[1], F0 - .06), lens=25, focus=co('mamie'))
    S('m4', (-1.45, -2.1, 1.45), (-1.42, -1.9, 1.45), (-1.12, 1.4, 1.36), lens=23, fstop=8)
    s.C.installer(); X = CH(); X.poser('theo', [(0, '4')], **ANS); X.poser('soeur', [(0, '47')], **ANS); X.poser('mamie', [(0, '19')], **ANS)
    VISE = {'theo': [[0, 'hero'], [R['k2'], (.7, -.4, 1.3)], [R['s1'], (-.6, -.4, 1.3)]], 'hero': [[0, 'theo'], [R['k5'], (-.1, -.8, 1.2)], [R['s1'], 'soeur'], [R['m1'], (.4, -.4, 1.3)]], 'soeur': [[0, 'hero'], [R['s3'], (-.3, -.7, 1.4)], [R['s4'], 'hero'], [R['m1'], (-.2, -.6, 1.3)]], 'mamie': [[0, (-.9, 0, 1.3)]]}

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
    S('v1', (.04, -1.6, 1.42), (.04, -1.45, 1.42), (0, hy, 1.40), lens=25, fstop=5.6)
    S('v2', (lx - .2, ly - 1.75, 1.40), (lx - .19, ly - 1.68, 1.40), (lx, ly, F0 - .06), lens=28, focus=co('lea'))
    s.C.installer(); X = CH(); X.poser('hero', [(0, '20'), *roule(R['u2'] + .15, FIN['u2'] - .25, 20, 3, pas=.09)], **ANS)
    VISE = {'hero': [[0, 'lea'], [R['u2'], (hx + .9, -1, 1.3)], [R['u4'], 'lea'], [R['u5'], (hx + .9, -1, 1.3)], [R['u6'], 'lea']], 'lea': [[0, 'hero'], [R['u6'], (lx - 1.0, -1, 1.3)], [R['u8'], 'hero']]}

if s.dec == 'B':
    import decor_fete as FE
    pl = FE.salle(s.sc, 'SOIRÉE DANSANTE', 'bal', FPS, D); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; MA, HE = (.34, 1.55, 0), (-.44, 1.25, 0); M = -.05
    s.cartes(JS, {'mamie': MA, 'hero': HE}); s.visible('hero', [(T[16], D)])
    S('b0', (.25, -2.4, 1.5), (.25, -2.25, 1.5), (.25, 2.4, 1.72), lens=22, fstop=8)
    S('b1', (MA[0] - .1, MA[1] - 2.5, 1.42), (MA[0] - .08, MA[1] - 2.3, 1.42), (MA[0], MA[1], F0 + .06), lens=25, focus=co('mamie'))
    S('b2', (MA[0] + .22, MA[1] - 1.8, 1.42), (MA[0] + .2, MA[1] - 1.7, 1.42), (MA[0], MA[1], F0 + .18), lens=29, focus=co('mamie'))
    S('b3', (MA[0] - .2, MA[1] - 1.8, 1.42), (MA[0] - .16, MA[1] - 1.55, 1.42), (MA[0], MA[1], F0 + .18), lens=29, focus=co('mamie'))
    S('b4', (MA[0] + .15, MA[1] - 1.65, 1.42), (MA[0] + .13, MA[1] - 1.5, 1.42), (MA[0], MA[1], F0 + .16), lens=29, focus=co('mamie'))
    S('b5', (.3, -2.1, 1.5), (.3, -2.35, 1.52), (.28, 2.4, 1.72), lens=22, fstop=8)
    S('v3', (MA[0] - .3, MA[1] - 2.2, 1.40), (MA[0] - .27, MA[1] - 2.05, 1.40), (MA[0] - .05, MA[1], F0 - .02), lens=26, focus=co('mamie'))
    S('v4', (MA[0] + .15, MA[1] - 1.7, 1.42), (MA[0] + .14, MA[1] - 1.62, 1.42), (MA[0], MA[1], F0 - .04), lens=28, focus=co('mamie'))
    S('q1', (HE[0] + .22, HE[1] - 1.8, 1.42), (HE[0] + .2, HE[1] - 1.65, 1.42), (HE[0], HE[1], F0 + .16), lens=28, focus=co('hero'))
    S('q2', (M, -1.95, 1.45), (M, -1.6, 1.45), (M, 1.4, 1.44), lens=24, fstop=8)
    t82 = R['b3'] + .1; s.C.installer(); X = CH(); X.poser('mamie', [(0, '19'), *roule(t82, t82 + .75, 19, 82, pas=.07)], **ANS); X.poser('hero', [(T[16], '?')], **ANS)
    VISE = {'mamie': [[0, (-.6, -.4, 1.3)], [R['b4'], (1.0, -.4, 1.2)], [T[15], (-.7, -.2, 1.35)], [T[16], 'hero']], 'hero': [[0, (.4, -.6, 1.3)], [R['q2'], (.4, -.8, 1.35)]]}

s.rendre(VISE, X)
