# Short « Et si tu voyais de QUI chacun est AMOUREUX ? » (9:16) : A = amphi, C = cuisine, B = bal, N = Sofia sous la neige.
# L'idée se voit sans le son : une étiquette « AIME … » au-dessus de chaque tête ; le prof essaie de l'effacer.
# Usage : FR=1,2,… python 3_scene.py A|B|C|N <sortie>   (essais : PLAN=a0,g3:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_fac as FAC
from chiffres_toi import Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/amo'); S, co = s.plan, s.co; JS = f'/tmp/amo/p_{s.dec}.json'; X = None; F0 = 1.42
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/amo/ch_{s.dec}', couleur=lambda t: ('#ff4f8a', '#8e0f4c'), avance=.3, bandeau='AIME')
aime = lambda nom, cles, **k: X.poser(nom, cles, fois='secret', **{'haut': 70, **k})

if s.dec == 'A':
    pl = FAC.amphi(s.sc, "L'AMOUR", ('Pourquoi ça fait mal', 'Les preuves'), camembert='1 cœur sur 2'); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; y0, z0 = pl['rangs'][0][0][1:]; y1, z1 = pl['rangs'][1][0][1:]
    HX, TX, LX, SX, PR = -.42, .52, -1.36, .06, (.55, 4.35, .16); F0 = 1.36; M = (HX + TX) / 2; ML = (HX + LX) / 2
    s.cartes(JS, {'hero': (HX, y0, z0), 'theo': (TX, y0, z0), 'lea': (LX, y0, z0), 'sofia': (SX, y1, z1), 'prof': PR})
    s.visible('theo', [(0, T[7]), (T[8] - .1, T[10]), (T[14], D)]); s.visible('sofia', [(T[7], T[8] - .1), (T[10], T[13])])
    S('a0', (PR[0] + .12, PR[1] - 1.95, 1.62), (PR[0] + .10, PR[1] - 1.75, 1.62), (PR[0] - .02, PR[1], 2.02), lens=25, focus=co('prof'))
    S('a1', (HX + .18, y0 + 1.85, 1.52), (HX + .16, y0 + 1.7, 1.52), (HX, y0, z0 + F0 + .06), lens=29, focus=co('hero'))
    S('a3', (TX - .22, y0 + 2.0, 1.55), (TX - .19, y0 + 1.8, 1.55), (TX, y0, z0 + F0 + .24), lens=27, focus=co('theo'))
    S('b1', (PR[0] - .22, PR[1] - 2.2, 1.58), (PR[0] - .20, PR[1] - 2.05, 1.58), (PR[0], PR[1], 1.90), lens=25, focus=co('prof'))
    S('b2', (M + .05, y0 + 2.6, 1.62), (M + .05, y0 + 2.4, 1.62), (M, y0, z0 + F0 + .12), lens=25, fstop=5.6)
    S('b3', (PR[0] + .2, PR[1] - 2.0, 1.6), (PR[0] + .18, PR[1] - 1.85, 1.6), (PR[0], PR[1], 1.90), lens=26, focus=co('prof'))
    S('b4', (PR[0] - .2, PR[1] - 1.9, 1.52), (PR[0] - .18, PR[1] - 1.8, 1.52), (PR[0], PR[1], 1.72), lens=26, focus=co('prof'))
    S('b5', (PR[0] + .2, PR[1] - 1.75, 1.55), (PR[0] + .18, PR[1] - 1.6, 1.55), (PR[0], PR[1], 1.76), lens=27, focus=co('prof'))
    S('b6', (.30, 1.0, 1.75), (.30, 1.25, 1.75), (.35, 4.4, 1.78), lens=24, fstop=8)
    S('d1', (M + .05, y0 + 2.55, 1.6), (M + .05, y0 + 2.35, 1.6), (M, y0, z0 + F0 + .20), lens=25, fstop=5.6)
    S('d2', (TX + .22, y0 + 1.95, 1.55), (TX + .20, y0 + 1.85, 1.55), (TX, y0, z0 + F0 + .24), lens=27, focus=co('theo'))
    S('d3', (TX - .20, y0 + 1.85, 1.50), (TX - .18, y0 + 1.7, 1.50), (TX, y0, z0 + F0 + .06), lens=28, focus=co('theo'))
    S('d4', (M - .1, y0 + 2.4, 1.6), (M - .08, y0 + 2.25, 1.6), (M, y0, z0 + F0 + .18), lens=25, fstop=5.6)
    S('e1', (-.15, y0 + 2.7, 1.72), (-.10, y0 + 2.3, 1.72), (-.12, y1, z1 + F0 - .06), lens=25, fstop=2.2, focus=co('hero'))
    S('e2', (SX + .30, y0 + .95, 1.86), (SX + .26, y0 + .70, 1.86), (SX, y1, z1 + F0 + .04), lens=27, focus=co('sofia'))
    S('f1', (LX + .22, y0 + 2.0, 1.55), (LX + .18, y0 + 1.75, 1.55), (LX, y0, z0 + F0 + .24), lens=27, focus=co('lea'))
    S('f2', (ML, y0 + 2.5, 1.6), (ML, y0 + 2.35, 1.6), (ML, y0, z0 + F0 + .20), lens=25, fstop=5.6)
    S('f3', (HX - .2, y0 + 1.85, 1.52), (HX - .17, y0 + 1.7, 1.52), (HX, y0, z0 + F0 + .12), lens=27, focus=co('hero'))
    S('f4', (LX - .2, y0 + 1.95, 1.55), (LX - .18, y0 + 1.85, 1.55), (LX, y0, z0 + F0 + .24), lens=27, focus=co('lea'))
    S('g1', (-.22, y0 + 1.95, 1.66), (-.20, y0 + 1.80, 1.68), (-.16, y0 - .4, z0 + F0 + .10), lens=26, fstop=2.8, focus=co('hero'))
    S('g2', (.24, y0 + 1.35, 1.80), (.22, y0 + 1.05, 1.82), (SX - .06, y1, z1 + F0 + .02), lens=26, focus=co('sofia'))
    S('g3', (SX - .20, y0 + .75, 1.86), (SX - .18, y0 + .55, 1.86), (SX, y1, z1 + F0 + .10), lens=27, focus=co('sofia'))
    S('g4', (SX + .20, y0 + .70, 1.84), (SX + .18, y0 + .55, 1.84), (SX, y1, z1 + F0 + .20), lens=26, focus=co('sofia'))
    S('g5', (SX - .16, y0 + .80, 1.84), (SX - .14, y0 + .60, 1.84), (SX, y1, z1 + F0 + .26), lens=26, focus=co('sofia'))
    S('g6', (HX + .2, y0 + 1.75, 1.52), (HX + .18, y0 + 1.6, 1.52), (HX, y0, z0 + F0 + .06), lens=29, focus=co('hero'))
    S('n1', (LX + .24, y0 + 1.95, 1.53), (LX + .22, y0 + 1.85, 1.53), (LX + .06, y0, z0 + F0 + .10), lens=28, focus=co('lea'))
    S('n2', (ML, y0 + 2.45, 1.6), (ML, y0 + 2.3, 1.6), (ML, y0, z0 + F0 + .16), lens=25, fstop=5.6)
    S('n3', (SX - .1, y0 + .85, 1.84), (SX - .1, y0 + .65, 1.84), (SX, y1, z1 + F0 + .22), lens=26, focus=co('sofia'))
    S('q1', (HX - .2, y0 + 2.1, 1.55), (HX - .18, y0 + 1.95, 1.55), (HX, y0, z0 + F0 + .26), lens=26, focus=co('hero'))
    S('q2', (HX + .12, y0 + 1.95, 1.55), (HX + .10, y0 + 1.70, 1.55), (HX, y0, z0 + F0 + .30), lens=26, focus=co('hero'))
    s.C.installer(); X = CH(); suite = '. .. ...'.split()
    aime('prof', [(0, 'LA CANTINIÈRE')], haut=-70, plages=[(0, T[1])]); aime('prof', [(T[1], 'LA CANTINIÈRE')], haut=70, plages=[(T[1], T[3])])
    aime('theo', [(0, 'THÉO')], haut=60, plages=[(R['a3'], T[1]), (R['d2'], T[7])])
    aime('lea', [(T[8] - .1 + i * .28, suite[i % 3]) for i in range(int((R['f2'] - T[8] + .1) / .28))] + [(R['f2'], 'TOI')], plages=[(T[8] - .1, T[10]), (T[12], T[13])], pulse=[(R['f2'], T[9])])
    aime('sofia', [(T[11], 'TOI'), (R['g5'], 'TOI|DEPUIS 10 ANS')], haut=40, plages=[(R['g4'], R['g6']), (R['n3'], T[13])], pulse=[(R['g5'], R['g6'])])
    aime('hero', [(T[14], '?')], haut=70, plages=[(T[14], R['q2'])]); aime('hero', [(T[14], '?')], haut=-70, plages=[(R['q2'], D)])
    av = lambda x, d: (x + d, y0 + 1.3, 1.3)
    VISE = {'hero': [[0, av(HX, .7)], [T[1], (.55, 3.6, 1.6)], [T[5], 'theo'], [T[7], av(HX, .7)], [T[8] - .1, 'lea'], [R['g6'], (.9, y0 + .6, 1.4)], [T[12], 'lea'], [T[14], av(HX, -.7)], [R['q2'], av(HX, .7)]], 'theo': [[0, 'hero'], [T[1], (.55, 3.6, 1.6)], [T[5], 'hero'], [T[6], av(TX, .8)], [R['d4'], 'hero']], 'lea': 'hero', 'sofia': [[0, 'hero'], [T[11], av(SX, .8)], [R['n3'], 'hero']], 'prof': [[0, (1.4, 2.6, 1.5)], [T[2], (.6, 2.6, 1.5)]]}

if s.dec == 'C':
    pl = FAC.coloc(s.sc); FAC.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 10.0; HO, SO = (.62, 1.05, 0), (-.40, .95, 0); FS = 1.42 * .72; M = (HO[0] + SO[0]) / 2
    s.cartes(JS, {'hero': HO, 'soeur': SO}); co('soeur').scale = (.72, .72, .72)
    S('a2', (SO[0] - .18, SO[1] - 1.75, 1.12), (SO[0] - .16, SO[1] - 1.6, 1.12), (SO[0], SO[1], FS + .20), lens=27, focus=co('soeur'))
    S('c1', (SO[0] + .24, SO[1] - 1.75, 1.12), (SO[0] + .21, SO[1] - 1.6, 1.12), (SO[0], SO[1], FS + .20), lens=27, focus=co('soeur'))
    S('c2', (M - .1, -1.55, 1.35), (M - .08, -1.4, 1.35), (M, 1.0, 1.28), lens=24, fstop=5.6)
    S('c3', (SO[0] + .02, SO[1] - 1.75, 1.10), (SO[0] + .02, SO[1] - 1.55, 1.10), (SO[0] + .06, SO[1], FS + .12), lens=26, focus=co('soeur'))
    s.C.installer(); X = CH(); aime('soeur', [(0, 'KEVIN')], plages=[(0, T[1]), (R['c1'] + .45, R['c3'])])
    VISE = {'hero': 'soeur', 'soeur': [[0, (SO[0] + .8, -.6, 1.2)], [R['c2'], 'hero'], [R['c3'], (SO[0] + .8, -.6, 1.2)]]}

if s.dec == 'B':
    import decor_fete as FE
    pl = FE.salle(s.sc, 'SOIRÉE DE LA FAC', 'bal', FPS, D, haut_titre=.34); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; HE, LE = (.42, 1.25, 0), (-.40, 1.20, 0)
    s.cartes(JS, {'hero': HE, 'lea': LE, 'theo': (1.0, 2.9, 0)}); FE.confettis(s.sc, FPS, R['v1'] - 1.4, 2.5, 90, graine=4)
    S('v1', (.0, -1.7, 1.45), (.0, -1.45, 1.45), (.0, 1.3, 1.30), lens=24, fstop=8)
    S('v2', (LE[0] + .2, LE[1] - 1.75, 1.42), (LE[0] + .18, LE[1] - 1.6, 1.42), (LE[0], LE[1], F0 - .02), lens=28, focus=co('lea'))
    s.C.installer(); VISE = {'hero': 'lea', 'lea': 'hero', 'theo': [[0, (0, 1, 1.3)]]}

if s.dec == 'N':
    pl = FAC.campus(s.sc, FPS, D); FAC.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 14.0; HE, SO = (-.62, .75, 0), (.40, 2.1, 0)
    s.cartes(JS, {'hero': HE, 'sofia': SO})
    S('v3', (.0, -1.75, 1.40), (.02, -1.5, 1.40), (.0, 1.5, 1.22), lens=24, fstop=8)
    S('v4', (SO[0] + .16, SO[1] - 1.85, 1.42), (SO[0] + .14, SO[1] - 1.7, 1.42), (SO[0], SO[1], F0 + .14), lens=27, focus=co('sofia'))
    s.C.installer(); X = CH(); aime('sofia', [(0, 'TOI')], pulse=[(R['v4'], FIN['v4'])]); VISE = {'hero': 'sofia', 'sofia': [[0, (1.6, 1.2, 1.2)]]}

s.rendre(VISE, X)
