# Short du 29/12 « Et si tu voyais pour COMBIEN chacun te TRAHIRAIT ? » (9:16) : A = amphi, C = cuisine, F = salle des fêtes.
# L'idée se voit sans le son : un prix en euros au-dessus de chaque tête.
# Usage : FR=1,2,… python 3_scene.py A|C|F <sortie>   (essais : PLAN=a0,g3:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/trahison'); S, co = s.plan, s.co; JS = f'/tmp/trahison/p_{s.dec}.json'
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/trahison/ch_{s.dec}', couleur=lambda n: VERT if n == 1 or n >= 1000 else ORANGE if n > 100 else ROUGE, avance=.3); EUR = dict(haut=80, fois='euros')
CHUTE = R['f1'] + .15, R['f2'] + .7   # le prix de Léa s'effondre

if s.dec == 'A':
    import decor_fac as FAC
    pl = FAC.amphi(s.sc, 'AMITIÉ', ('Les vrais', 'Les faux'), camembert='1 ami sur 3'); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0 = pl['rangs'][0]; y0, z0 = r0[0][1:]; HX, TX, LX, PR = -.42, .52, -1.36, (.55, 4.35, .16); F0 = 1.36; M = (HX + TX) / 2; ML = (HX + LX) / 2
    s.cartes(JS, {'hero': (HX, y0, z0), 'theo': (TX, y0, z0), 'lea': (LX, y0, z0), 'prof': PR})
    S('a0', (TX + .24, y0 + 1.95, 1.55), (TX + .21, y0 + 1.8, 1.55), (TX, y0, z0 + F0 + .20), lens=29, focus=co('theo'))
    S('h1', (HX - .22, y0 + 1.9, 1.55), (HX - .20, y0 + 1.75, 1.55), (HX, y0, z0 + F0 + .12), lens=29, focus=co('hero'))
    S('h2', (ML + .4, y0 + 3.4, 1.85), (ML + .4, y0 + 3.15, 1.83), (HX, y0, z0 + F0 + .10), lens=22, fstop=8)
    S('h3', (HX + .18, y0 + 1.6, 1.52), (HX + .16, y0 + 1.48, 1.52), (HX, y0, z0 + F0 + .06), lens=30, focus=co('hero'))
    S('a1', (M + .05, y0 + 2.5, 1.6), (M + .05, y0 + 2.3, 1.6), (M, y0, z0 + F0 + .18), lens=26, fstop=5.6)
    S('a2', (TX - .22, y0 + 1.75, 1.53), (TX - .19, y0 + 1.6, 1.53), (TX, y0, z0 + F0 + .20), lens=29, focus=co('theo'))
    S('b1', (TX - .25, y0 + 1.95, 1.55), (TX - .22, y0 + 1.8, 1.55), (TX, y0, z0 + F0 + .20), lens=29, focus=co('theo'))
    S('b2', (M + .05, y0 + 2.5, 1.6), (M + .05, y0 + 2.35, 1.6), (M, y0, z0 + F0 + .18), lens=26, fstop=5.6)
    S('b3', (TX + .20, y0 + 1.75, 1.53), (TX + .18, y0 + 1.62, 1.53), (TX, y0, z0 + F0 + .20), lens=29, focus=co('theo'))
    S('b4', (M - .1, y0 + 2.35, 1.6), (M - .08, y0 + 2.2, 1.6), (M, y0, z0 + F0 + .18), lens=26, fstop=5.6)
    S('d1', (PR[0] + .1, PR[1] - 2.3, 1.55), (PR[0] + .08, PR[1] - 2.15, 1.55), (PR[0] - .10, PR[1], 1.85), lens=25, focus=co('prof'))
    S('d2', (PR[0] + .2, PR[1] - 1.9, 1.6), (PR[0] + .18, PR[1] - 1.8, 1.6), (PR[0], PR[1], 1.80), lens=27, focus=co('prof'))
    S('d3', (HX + .05, y0 + 2.6, 1.65), (HX + .05, y0 + 2.4, 1.65), (HX, y0, z0 + F0 + .10), lens=24, fstop=5.6)
    S('d4', (PR[0] - .2, PR[1] - 1.8, 1.6), (PR[0] - .18, PR[1] - 1.65, 1.6), (PR[0], PR[1], 1.80), lens=27, focus=co('prof'))
    S('e1', (LX + .24, y0 + 1.95, 1.55), (LX + .21, y0 + 1.8, 1.55), (LX, y0, z0 + F0 + .20), lens=29, focus=co('lea'))
    S('e2', (ML, y0 + 2.5, 1.6), (ML, y0 + 2.3, 1.6), (ML, y0, z0 + F0 + .18), lens=26, fstop=5.6)
    S('e3', (HX - .2, y0 + 1.8, 1.52), (HX - .16, y0 + 1.55, 1.52), (HX, y0, z0 + F0 + .10), lens=29, focus=co('hero'))
    S('f1', (LX - .2, y0 + 1.9, 1.55), (LX - .18, y0 + 1.8, 1.55), (LX, y0, z0 + F0 + .20), lens=29, focus=co('lea'))
    S('f2', (ML, y0 + 2.6, 1.6), (ML, y0 + 2.3, 1.6), (ML, y0, z0 + F0 + .18), lens=26, fstop=5.6)
    S('g1', (LX + .2, y0 + 1.75, 1.53), (LX + .18, y0 + 1.6, 1.53), (LX, y0, z0 + F0 + .18), lens=29, focus=co('lea'))
    S('g2', (ML, y0 + 2.45, 1.6), (ML, y0 + 2.3, 1.6), (ML, y0, z0 + F0 + .16), lens=26, fstop=5.6)
    S('g3', (HX - .2, y0 + 1.75, 1.52), (HX - .18, y0 + 1.65, 1.52), (HX, y0, z0 + F0 + .10), lens=29, focus=co('hero'))
    S('g4', (M - .4, y0 + 3.3, 1.8), (M - .4, y0 + 3.05, 1.78), (HX, y0, z0 + F0 + .12), lens=23, fstop=8)
    s.C.installer(); X = CH(); X.poser('theo', [(0, '20'), (w(3, 'Quinze') + .15, '15')], **EUR); X.poser('lea', [(R['h1'], '1000000'), *roule(*CHUTE, 1000000, 0, pas=.07)], **EUR); X.poser('prof', [(T[6], '0')], **EUR)
    av = lambda x, d: (x + d, y0 + 1.3, 1.3)
    VISE = {'hero': [[0, 'theo'], [R['h2'], 'lea'], [R['h3'], av(HX, .7)], [T[1], 'theo'], [T[7], av(HX, -.6)], [T[8], 'lea'], [R['e3'], av(HX, .7)], [T[10], 'lea'], [T[12], 'lea']], 'theo': 'hero', 'lea': 'hero', 'prof': [[0, (.6, 2.6, 1.5)]]}

if s.dec == 'C':
    import decor_fac as FAC
    pl = FAC.coloc(s.sc); FAC.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 10.0; HO, SO = (.62, 1.05, 0), (-.40, .95, 0); F0 = 1.42; FS = 1.42 * .72; M = (HO[0] + SO[0]) / 2
    s.cartes(JS, {'hero': HO, 'soeur': SO}); co('soeur').scale = (.72, .72, .72)
    S('c1', (M - .1, -1.55, 1.35), (M - .08, -1.4, 1.35), (M, 1.0, 1.28), lens=24, fstop=5.6)
    S('c2', (SO[0] + .24, SO[1] - 1.65, 1.12), (SO[0] + .21, SO[1] - 1.5, 1.12), (SO[0], SO[1], FS + .16), lens=30, focus=co('soeur'))
    S('c3', (SO[0] - .18, SO[1] - 1.55, 1.10), (SO[0] - .17, SO[1] - 1.45, 1.10), (SO[0], SO[1], FS + .14), lens=29, focus=co('soeur'))
    S('c4', (M, -1.45, 1.35), (M, -1.3, 1.35), (M, 1.0, 1.26), lens=24, fstop=5.6)
    S('c5', (HO[0] - .24, HO[1] - 1.75, 1.42), (HO[0] - .21, HO[1] - 1.6, 1.42), (HO[0], HO[1], F0 + .04), lens=29, focus=co('hero'))
    s.C.installer(); X = CH(); X.poser('soeur', [(0, '1')], haut=80, fois='bonbon')
    VISE = {'hero': 'soeur', 'soeur': [[0, 'hero'], [R['c3'], (SO[0] - .8, -.8, 1.2)], [R['c4'], 'hero']]}

if s.dec == 'F':
    import decor_fete as FE
    pl = FE.salle(s.sc, 'SURPRISE !', 'anniversaire', FPS, D, haut_titre=.34); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; TH, LE, HE = (.10, 2.0, 0), (-.66, 1.05, 0), (.06, 1.25, 0); TH2 = (.86, 1.55, 0); F0 = 1.42; M = .06
    s.cartes(JS, {'theo': TH, 'lea': LE, 'hero': HE}); s.visible('hero', [(T[15], D + 1)]); s.visible('lea', [(T[16], D + 1)]); FE.confettis(s.sc, FPS, R['m2'] - .5, 2.2, 130); FE.confettis(s.sc, FPS, R['v3'] - .6, 3.0, 150, graine=2)
    ob = co('theo')
    for t, p in ((0, TH), (T[15] - 1 / FPS, TH), (T[15], TH2), (D, TH2)): ob.location = p; ob.keyframe_insert('location', frame=F(t))
    S('k1', (.1, -1.9, 1.5), (.1, -1.75, 1.5), (.05, 2.4, 1.72), lens=22, fstop=8)
    S('k2', (TH[0] + .30, TH[1] - 2.0, 1.36), (TH[0] + .27, TH[1] - 1.85, 1.36), (TH[0] + .12, TH[1], F0 - .08), lens=28, focus=co('theo'))
    S('k3', (0, -1.3, 1.4), (0, -1.05, 1.4), (.03, 2.4, 1.8), lens=22, fstop=8)
    S('k4', (TH[0] - .25, TH[1] - 1.85, 1.52), (TH[0] - .22, TH[1] - 1.7, 1.52), (TH[0], TH[1], F0 + .14), lens=28, focus=co('theo'))
    S('k5', (TH[0] + .15, TH[1] - 1.6, 1.62), (TH[0] + .13, TH[1] - 1.45, 1.62), (TH[0], TH[1], F0 + .16), lens=28, focus=co('theo'))
    S('m1', (TH[0] - .1, TH[1] - 2.2, 1.45), (TH[0] - .08, TH[1] - 1.95, 1.45), (TH[0], TH[1], F0 + .16), lens=26, fstop=5.6)
    S('m2', (.1, -.9, 1.45), (.1, -.5, 1.45), (.06, 2.2, 1.72), lens=24, fstop=8)
    S('q1', (HE[0] - .22, HE[1] - 1.8, 1.62), (HE[0] - .2, HE[1] - 1.65, 1.62), (HE[0], HE[1], F0 + .14), lens=29, focus=co('hero'))
    S('q2', (.40, -.95, 1.45), (.40, -.75, 1.45), (.40, 1.4, 1.50), lens=24, fstop=8)
    S('n1', (LE[0] + .24, LE[1] - 1.8, 1.42), (LE[0] + .22, LE[1] - 1.7, 1.42), (LE[0], LE[1], F0 + .04), lens=29, focus=co('lea'))
    S('n2', (-.3, -1.35, 1.42), (-.3, -1.2, 1.42), (-.30, 1.15, 1.40), lens=25, fstop=5.6)
    S('n3', (LE[0] - .2, LE[1] - 1.65, 1.62), (LE[0] - .18, LE[1] - 1.5, 1.62), (LE[0], LE[1], F0 + .04), lens=29, focus=co('lea'))
    S('v1', (M, -1.95, 1.45), (M, -1.8, 1.45), (M, 1.3, 1.34), lens=23, fstop=8)
    S('v2', (LE[0] + .2, LE[1] - 1.8, 1.42), (LE[0] + .19, LE[1] - 1.72, 1.42), (LE[0], LE[1], F0 - .04), lens=28, focus=co('lea'))
    S('v3', (TH2[0] - .24, TH2[1] - 1.9, 1.42), (TH2[0] - .21, TH2[1] - 1.75, 1.42), (TH2[0], TH2[1], F0 - .02), lens=28, focus=co('theo'))
    S('v4', (M, -1.85, 1.45), (M, -1.65, 1.45), (M, 1.3, 1.34), lens=23, fstop=8)
    s.C.installer(); X = CH(); X.poser('theo', [(R['k4'], '15'), (w(14, 'jamais') - .1, 'JAMAIS')], haut=112, fois='euros', plages=[(R['k4'], w(14, 'jamais') - .1)]); X.poser('theo', [(w(14, 'jamais') - .1, 'JAMAIS')], haut=80, fois=False, plages=[(0, T[15]), (T[16], D + 1)]); X.poser('lea', [(T[16], '0')], **dict(EUR, haut=112)); X.poser('hero', [(T[15], '?')], haut=110, fois='euros', plages=[(T[15], T[16])])
    VISE = {'theo': [[0, (.9, .3, 1.3)], [R['k4'], (-.7, .3, 1.2)], [T[14], (.9, .3, 1.3)], [T[15], (.2, .0, 1.3)], [R['v4'], 'hero']], 'lea': [[0, 'hero']], 'hero': [[0, (HE[0] + .9, -1, 1.3)], [T[16], 'lea'], [R['v3'], 'theo']]}

s.rendre(VISE, X)
