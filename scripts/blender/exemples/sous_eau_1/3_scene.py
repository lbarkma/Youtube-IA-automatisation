# Short du 27/12 « Et si tu pouvais respirer SOUS L'EAU ? » (9:16) : P = piscine, A = amphi, Q = piscine avec Léa puis le choix.
# L'idée se voit sans le son : la piscine est coupée en deux, le héros bronze au fond de l'eau, le chrono tourne au-dessus de sa tête, le bord panique.
# Usage : FR=1,2,… python 3_scene.py P|A|Q <sortie>   (essais : PLAN=p1,h2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/souseau'); S, co = s.plan, s.co; JS = f'/tmp/souseau/p_{s.dec}.json'
CH = lambda f=ROUGE: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/souseau/ch_{s.dec}', couleur=lambda n: f, avance=.62)

if s.dec in 'PQ':
    import decor_piscine as PI
    L, Z = PI.LARGE, -PI.FOND

if s.dec == 'P':
    pl = PI.piscine(s.sc, FPS, D); PI.lumiere(s.sc); hx, hy, hz = pl['fond']; NX, LX, BY = -.42, .56, L + .55; F = 1.42 + .15; V = hz + 1.16   # V = visage du héros assis
    s.cartes(JS, {'hero': pl['fond'], 'nageur': (NX, BY, .15), 'lea': (LX, BY + .16, .15)}); PI.bulles(s.sc, FPS, D, (hx + .16, hy - .06, V - .02), n=16)
    S('p1', (.05, -2.75, .10), (.05, -2.42, .06), (.03, 1.6, -.10), lens=22, fstop=11)
    S('p2', (NX + .2, .0, 1.66), (NX + .16, .3, 1.66), (NX + .02, BY, F + .02), lens=40, focus=co('nageur'))
    S('p3', (hx + .3, hy - 1.75, V + .05), (hx + .26, hy - 1.6, V + .05), (hx, hy, V + .20), lens=26, focus=co('hero'))
    S('h1', (hx - .4, hy - 2.1, V + .1), (hx - .34, hy - 1.9, V + .1), (hx, hy, V + .06), lens=26, focus=co('hero'))
    S('h2', (-.35, -2.45, -.35), (-.2, -2.7, -.1), (.02, 1.5, -.18), lens=22, fstop=11)
    S('q1', (hx + .5, hy - 2.0, V - .15), (hx + .42, hy - 1.85, V - .12), (hx, hy, V - .04), lens=24, focus=co('hero'))
    S('q2', (hx - .1, hy - 1.7, V + .05), (hx - .08, hy - 1.55, V + .05), (hx, hy, V + .20), lens=27, focus=co('hero'))
    S('q3', (.1, -2.65, .05), (.08, -2.45, .05), (.03, 1.6, -.12), lens=22, fstop=11)
    S('r1', (hx + .32, hy - 1.7, V + .03), (hx + .28, hy - 1.55, V + .03), (hx + .02, hy, V + .18), lens=26, focus=co('hero'))
    S('r2', (hx - .45, hy - 2.15, V), (hx - .38, hy - 2.0, V), (hx, hy, V), lens=26, focus=co('hero'))
    S('r3', (.3, -2.5, -.15), (.25, -2.35, -.1), (.03, 1.6, -.16), lens=22, fstop=11)
    S('s0', (LX - .25, .1, 1.6), (LX - .22, .3, 1.6), (LX, BY, F - .02), lens=40, focus=co('lea'))
    S('s1', (LX - .1, .05, 1.55), (LX - .08, .3, 1.55), (LX - .02, BY, F - .06), lens=36, focus=co('lea'))
    S('s2', (.05, -2.7, .10), (.05, -2.45, .06), (.03, 1.6, -.10), lens=22, fstop=11)
    S('t1', (NX + .55, .1, 1.55), (NX + .48, .3, 1.55), (NX + .10, BY, F - .1), lens=32, fstop=5.6)
    S('t2', (NX + .22, .1, 1.62), (NX + .2, .3, 1.62), (NX + .04, BY, F - .02), lens=42, focus=co('nageur'))
    S('u1', (NX - .1, .05, 1.6), (NX - .06, .25, 1.6), (NX - .06, BY, F - .02), lens=36, focus=co('nageur'))
    S('u2', (.05, -2.45, .02), (.05, -2.7, .06), (.03, 1.6, -.12), lens=22, fstop=11)
    s.C.installer(); X = CH(); MIN = [(0, '20'), *roule(R['q3'], R['q3'] + .5, 20, 35), *roule(R['s0'], w(4, 'Quarante'), 35, 40)]; X.poser('hero', MIN, haut=30, fois='minutes', taille=1.4)
    VISE = {'hero': [[0, (hx + 1, -1.2, V)], [R['p3'], (hx + .8, -2, V)], [R['h1'], (hx - .8, -2, V)], [R['q1'], (hx + .8, -2, V)], [T[3], (hx + .8, -1.5, V + .1)], [R['r3'], (hx - 1.1, -1.2, V + .5)], [T[4], (hx + .8, -2, V + .1)]], 'nageur': [[0, 'hero'], [T[5], (NX + 1.4, 0, 1.4)], [w(6, "J'ai") - .05, 'hero']], 'lea': [[0, 'hero'], [T[4], (LX - 1.2, 0, 1.2)], [R['s2'], 'hero'], [T[5], 'nageur']]}

if s.dec == 'A':
    import decor_fac as FAC
    from decor_hall_gare import image
    from decor_maison_campagne import boite, uni
    pl = FAC.amphi(s.sc, 'RECORD !', ('40 minutes', "sous l'eau")); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0, r1 = pl['rangs'][0], pl['rangs'][1]; y0, z0 = r0[0][1:]; y1, z1 = r1[0][1:]
    HX, LX, PR = -.42, .56, (-.55, 4.35, .16); F = 1.36; M = (HX + LX) / 2
    boite('ph_c', (.24, 4.86, 1.36), (1.52, 4.885, 3.30), uni('#ffffff', .5), .012); image('photo', str(ICI / 'photo.jpg'), 1.16, 1.80, (.88, 4.852, 2.34), (1.5708, 0, 0), emit=.35)
    s.cartes(JS, {'hero': (HX, y0, z0), 'lea': (LX, y0, z0), 'prof': PR, 'e1': (-1.5, y0, z0), 'e2': (-1.02, y1, z1), 'e3': (.07, y1, z1), 'e4': (1.15, y1, z1)})
    S('a1', (.45, 1.5, 1.72), (.35, 1.75, 1.74), (.10, 4.6, 1.86), lens=22, fstop=8)
    S('a2', (.75, 2.6, 2.1), (.8, 3.0, 2.2), (.88, 4.86, 2.34), lens=24, fstop=8)
    S('a3', (M, y0 + 3.5, 1.95), (M, y0 + 3.35, 1.93), (M - .03, y0, z0 + F + .12), lens=21, fstop=8)
    S('b1', (PR[0] + .5, PR[1] - 2.4, 1.6), (PR[0] + .44, PR[1] - 2.2, 1.6), (PR[0] + .1, PR[1], 1.66), lens=28, focus=co('prof'))
    S('b2', (M + .05, y0 + 2.45, 1.5), (M + .05, y0 + 2.3, 1.5), (M, y0, z0 + F + .14), lens=26, fstop=5.6)
    S('b3', (PR[0] + .3, PR[1] - 2.1, 1.6), (PR[0] + .27, PR[1] - 1.95, 1.6), (PR[0] + .06, PR[1], 1.62), lens=28, focus=co('prof'))
    S('c1', (HX + .2, y0 + 1.75, 1.4), (HX + .18, y0 + 1.6, 1.4), (HX, y0, z0 + F + .08), lens=30, focus=co('hero'))
    S('c2', (M + .05, y0 + 2.45, 1.5), (M + .05, y0 + 2.3, 1.5), (M, y0, z0 + F + .14), lens=27, fstop=5.6)
    S('d1', (LX - .22, y0 + 1.65, 1.4), (LX - .2, y0 + 1.5, 1.4), (LX, y0, z0 + F + .06), lens=30, focus=co('lea'))
    s.C.installer(); X = None
    VISE = {'prof': [[0, (3, 3.2, 1.6)], [T[8], 'hero']], 'hero': [[0, 'prof'], [T[10], 'lea']], 'lea': [[0, 'prof'], [T[9], 'hero']], 'e1': [[0, 'prof'], [R['a3'], 'hero']], 'e2': [[0, 'prof'], [R['a3'], 'hero']], 'e3': [[0, 'prof'], [R['a3'], 'hero']], 'e4': [[0, 'prof'], [R['a3'], 'hero']]}

if s.dec == 'Q':
    HX, LX = -.44, .46; pl = PI.piscine(s.sc, FPS, D, transats=((HX, .84), (LX, .92))); PI.lumiere(s.sc); V = Z + 1.16; F = 1.57; CX, NX, BY = -.08, .86, L + .60; M = (HX + LX) / 2
    s.cartes(JS, {'hero': (HX, .80, Z), 'lea': (LX, .88, Z), 'champ': (CX, BY, .15), 'nageur': (NX, BY + .25, .15)})
    for k, x in enumerate((HX, LX)): PI.bulles(s.sc, FPS, D, (x + (.16, -.16)[k], .76, V - .02), nom=f'bul{k}_', n=13, graine=k + 2)
    s.visible('champ', [(R['v1'], R['v3'])]); s.visible('hero', [(0, R['v1']), (R['v3'], D)])
    S('d2', (LX - .32, -.85, V + .05), (LX - .28, -.7, V + .05), (LX, .88, V + .12), lens=26, focus=co('lea'))
    S('d3', (LX - .1, -1.0, V + .1), (LX - .08, -.85, V + .1), (LX, .88, V + .22), lens=26, focus=co('lea'))
    S('d4', (M, -1.75, V + .05), (M, -1.55, V + .05), (M, .86, V + .04), lens=24, fstop=8)
    S('v0', (M, -2.55, -.15), (M, -2.42, -.12), (M, 1.5, -.18), lens=22, fstop=11)
    S('v1', (.12, -1.3, 1.35), (.12, -1.1, 1.35), (.2, BY, 1.42), lens=25, fstop=8)
    S('v2', (CX - .3, .1, 1.6), (CX - .26, .28, 1.6), (CX + .04, BY, F + .06), lens=34, focus=co('champ'))
    S('v3', (M + .1, -2.6, -.2), (M + .08, -2.42, -.2), (M, 1.5, -.2), lens=22, fstop=11)
    S('v4', (M, -1.6, V + .05), (M, -1.45, V + .05), (M, .86, V + .0), lens=24, fstop=8)
    S('v5', (M, -2.75, .0), (M, -2.42, -.05), (M, 1.5, -.12), lens=22, fstop=11)
    s.C.installer(); X = CH(VERT); X.poser('lea', [(0, '10')], haut=30, fois='ans', taille=1.4, plages=[(R['d3'], T[11])])
    VISE = {'hero': [[0, 'lea'], [R['v5'], (HX + .8, -2, V)]], 'lea': [[0, (LX - .9, -1.4, V)], [R['d4'], 'hero'], [T[11], 'hero'], [R['v5'], (LX - .8, -2, V)]], 'champ': (CX - .9, -.6, 1.6), 'nageur': [[0, 'champ'], [R['v3'], 'lea']]}

s.rendre(VISE, X)
