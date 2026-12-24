# Short du 25/12 « le plus gros SECRET de chaque personne » (9:16) : A = amphi, C = coloc, M = salon de Mamie, N = campus sous la neige.
# Usage : FR=1,2,… python 3_scene.py A|C|M|N <sortie>   (essais : PLAN=a1,b2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/secrets'); S, co = s.plan, s.co; VISE = {}; ROSE = ('#ff4f8a', '#8e0f4c')
COUL = lambda t: ROSE if 'AIME' in t or 'SAIT' in t else VERT if 'LOTO' in t else ORANGE if any(m in t for m in ('CHAT', 'DORT', 'MOYENNE')) else ROUGE
JS = f'/tmp/secrets/p_{s.dec}.json'
def poser(X, nom, txt, plages, haut=70, taille=1.0, **k): X.poser(nom, [(0, txt)], haut=haut, fois='secret', plages=plages, taille=taille, **k)

if s.dec == 'A':
    import decor_fac as FAC
    pl = FAC.amphi(s.sc); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0, r1 = pl['rangs'][0], pl['rangs'][1]; xy = lambda p, dx=0: (p[0] + dx, p[1], p[2])
    HE = xy(r0[3], .0); PR = (.8, 4.4, .16)
    s.cartes(JS, {'prof': PR, 'hero': HE, 'e1': xy(r0[2], -.1), 'e2': xy(r0[4], .1), 'e3': xy(r1[2], .32), 'e4': xy(r1[4], -.42), 'e5': xy(r1[5], -.4), 'e6': xy(r1[2], -.65)})
    px, py = PR[0], PR[1]; hx, hy, hz = HE; F = 1.36   # hauteur du visage au-dessus des pieds
    S('a0', (px - .02, py - 1.62, 1.50), (px - .02, py - 1.48, 1.52), (px, py, 1.78), lens=30, focus=co('prof'))
    S('a0b', (px - .9, py - 3.5, 1.7), (px - .85, py - 3.3, 1.7), (px - .72, py, 1.85), lens=23, fstop=8)
    S('a1', (.1, hy + 3.2, 1.95), (.1, hy + 3.0, 1.92), (.1, hy, hz + F + .1), lens=20, fstop=8)
    S('a2', (hx - .8, hy + 1.65, 1.35), (hx - .85, hy + 1.5, 1.36), (hx - .95, hy, hz + F + .28), lens=31, focus=co('e1'))
    S('a3', (hx + .9, hy + 1.65, 1.35), (hx + .95, hy + 1.5, 1.36), (hx + 1.05, hy, hz + F + .28), lens=31, focus=co('e2'))
    S('a4', (hx + .05, hy + 1.6, 1.25), (hx + .03, hy + 1.42, 1.23), (hx, hy, hz + F + .06), lens=34, focus=co('hero'))
    S('b1', (hx - .2, hy + 1.6, 1.3), (hx - .16, hy + 1.5, 1.3), (hx - .05, hy, hz + F + .08), lens=32, focus=co('hero'))
    S('b2', (hx + .45, hy + 1.85, 1.3), (hx + .4, hy + 1.7, 1.3), (hx + .1, hy, hz + F + .05), lens=31, focus=co('hero'))
    S('b3', (px + .25, py - 1.6, 1.52), (px + .2, py - 1.35, 1.54), (px, py, 1.76), lens=31, focus=co('prof'))
    S('b4', (px - .3, py - 2.6, 1.6), (px - .28, py - 2.5, 1.6), (px - .2, py, 1.75), lens=28, fstop=5.6)
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/secrets/ch', couleur=COUL)
    poser(X, 'prof', 'A TRICHÉ|AU BAC', [(0, T[1]), (T[3], T[4])], pulse=[(T[3], T[4])])
    poser(X, 'e1', 'A COPIÉ|SUR LÉO', [(R['a1'], R['a3'])], taille=.95); poser(X, 'e2', 'PARLE À|SON CHAT', [(R['a1'], R['a2']), (R['a3'], R['a4'])], taille=.95)
    poser(X, 'e3', 'DORT|EN COURS', [(R['a1'], R['a2'])], taille=.85, haut=60); poser(X, 'e4', '2 DE|MOYENNE', [(R['a1'], R['a2'])], taille=.85, haut=60)
    VISE = {'prof': [[0, (px + .6, 1.0, 1.2)], [T[1], 'hero'], [T[3], (px - .8, 1.0, 1.2)]], 'hero': [[0, 'prof'], [T[1], 'e1'], [R['a4'], (hx + .5, 3, 1.2)], [T[2], 'prof']],
            'e1': [[0, 'prof'], [R['a2'], (hx, 3, 1.2)], [T[2], 'hero']], 'e2': [[0, 'prof'], [R['a3'], (hx, 3, 1.2)], [T[2], 'hero']], 'e3': 'prof', 'e4': [[0, 'prof'], [T[2], 'hero']], 'e5': 'prof', 'e6': 'prof'}

if s.dec == 'C':
    import decor_fac as FAC
    cartes_toi.INCLINE_MAX = 7.0   # le frigo est juste derrière Théo : une carte penchée en arrière entrerait dedans
    pl = FAC.coloc(s.sc); FAC.lumiere(s.sc); (tx, ty, _), (hx, hy, _) = pl['frigo'], pl['gauche']; s.cartes(JS, {'hero': pl['gauche'], 'theo': pl['frigo']}); F = 1.42
    S('c1', (-.1, -1.55, 1.5), (0, -1.25, 1.5), (.08, ty, 1.42), lens=25, fstop=5.6)
    S('c2', (hx + .32, hy - 1.45, 1.42), (hx + .28, hy - 1.3, 1.42), (hx + .04, hy, F + .06), lens=33, focus=co('hero'))
    S('c3', (-.55, -.75, 1.35), (-.45, -.6, 1.33), (-.02, .9, 1.08), (.05, .95, 1.1), lens=26, fstop=5.6)
    S('c4', (tx - .22, ty - 1.5, 1.42), (tx - .16, ty - 1.3, 1.43), (tx, ty, F + .2), lens=32, focus=co('theo'))
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/secrets/ch', couleur=COUL)
    X.poser('theo', [(0, 'MANGE TES|YAOURTS'), (T[6], '63 YAOURTS|VOLÉS')], haut=70, fois='secret', plages=[(0, R['c2']), (R['c3'], T[7])], pulse=[(T[6], T[7])])
    VISE = {'hero': 'theo', 'theo': [[0, (tx + .5, -1, 1.2)], [w(5, 'Théo') + .2, 'hero']]}

if s.dec == 'M':
    import decor_salon_noel as SN
    cartes_toi.INCLINE_MAX = 12.0; pl = SN.salon(s.sc, FPS, D)['places']; SN.lumiere(s.sc); s.cartes(JS, {'mamie': pl['g']}); MA = pl['g'][0]; Y = 1.6
    S('m1', (MA + .62, -.75, 1.5), (MA + .55, -.6, 1.47), (MA + .12, Y, 1.3), lens=28, focus=co('mamie'))
    S('m2', (MA - .02, -.1, 1.2), (MA + .04, .04, 1.2), (MA + .15, Y, 1.3), lens=31, focus=co('mamie'))
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/secrets/ch', couleur=COUL); X.poser('mamie', [(0, 'A GAGNÉ|AU LOTO')], haut=45, fois='secret', plages=[(w(7, 'grand-mère') + .1, T[8])], pulse=[(R['m2'], T[8])])
    VISE = {'mamie': (MA + .4, -.6, 1.2)}

if s.dec == 'N':
    import decor_fac as FAC
    pl = FAC.campus(s.sc, FPS, D); FAC.lumiere(s.sc, 'soir'); s.cartes(JS, {'hero': pl['g'], 'sofia': pl['d']}); (hx, hy, _), (sx, sy, _) = pl['g'], pl['d']; F = 1.42
    s.visible('hero', [(R['n4'], R['n8']), (R['n9'], D)]); s.visible('sofia', [(0, R['n7']), (R['n8'], D)])
    S('n1', (-.55, -1.7, 1.35), (-.3, -1.3, 1.35), (sx - .12, sy, 1.72), lens=25, fstop=5.6)
    S('n2', (sx - .35, sy - 1.6, 1.4), (sx - .28, sy - 1.45, 1.4), (sx, sy, F + .25), lens=32, focus=co('sofia'))
    S('n3', (sx + .12, sy - 1.35, 1.42), (sx + .11, sy - 1.25, 1.43), (sx, sy, F + .28), lens=32, focus=co('sofia'))
    S('n4', (hx + .3, hy - 1.45, 1.4), (hx + .26, hy - 1.3, 1.4), (hx + .04, hy, F + .08), lens=33, focus=co('hero'))
    S('n5', (-.02, -1.15, 1.42), (0, -1.0, 1.42), (.0, hy, 1.6), lens=25, fstop=5.6)
    S('n6', (sx - .3, sy - 1.5, 1.4), (sx - .26, sy - 1.35, 1.4), (sx, sy, F + .08), lens=33, focus=co('sofia'))
    S('n7', (hx - .12, hy - 1.35, 1.35), (hx - .09, hy - 1.18, 1.36), (hx, hy, F + .05), lens=33, focus=co('hero'))
    S('n8', (sx + .3, sy - 1.35, 1.42), (sx + .24, sy - 1.15, 1.43), (sx, sy, F + .06), lens=34, focus=co('sofia'))
    S('n9', (.12, -.95, 1.42), (.1, -.85, 1.42), (.03, hy, 1.42), lens=29, fstop=5.6)
    S('p1', (hx + .16, hy - 1.75, 1.35), (hx + .13, hy - 1.58, 1.36), (hx, hy, F + .28), lens=31, focus=co('hero'))
    S('p2', (-.1, -1.2, 1.4), (-.08, -1.05, 1.42), (-.08, hy, 1.6), lens=23, fstop=5.6)
    S('q1', (0, -1.6, 1.5), (0, -1.45, 1.5), (0, hy, 1.4), lens=26, fstop=5.6)
    S('q2', (-.25, -.85, 1.4), (-.2, -.7, 1.4), (.03, hy, 1.30), lens=29, fstop=5.6)
    S('q3', (hx - .3, hy - 1.65, 1.38), (hx - .34, hy - 1.75, 1.38), (hx + .12, hy, 1.28), lens=30, focus=co('hero'))
    S('r1', (-.04, -1.2, 1.4), (-.06, -.9, 1.42), (-.08, hy, 1.58), (-.1, hy, 1.56), lens=24, fstop=5.6)
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/secrets/ch', couleur=COUL)
    X.poser('sofia', [(0, 'ELLE SAIT|DÉJÀ TOUT')], haut=70, fois='secret', plages=[(R['n1'], R['n4']), (R['n5'], R['n6'])], clignote=[(R['n1'], w(8, 'clignote') + .35)], pulse=[(R['n5'], R['n6'])])
    X.poser('hero', [(0, 'AIME SOFIA|DEPUIS 3 ANS'), (T[13], '?')], haut=70, fois='secret', plages=[(w(11, 'tête') - .1, R['q1']), (T[13], D)], pulse=[(R['p2'], R['q1'])])
    VISE = {'hero': [[0, 'sofia'], [R['n7'], (hx + 1.0, -1, 1.3)], [R['n9'], 'sofia'], [R['p1'], (hx + 1.0, -1, 1.3)], [R['p2'], 'sofia'], [R['q3'], (hx - 1.5, 0, 1.1)], [R['r1'], (hx + .9, -1, 1.35)]],
            'sofia': [[0, (sx - 1.1, -1, 1.3)], [T[9], 'hero'], [T[10] + .8, (sx - 1.1, -1, 1.3)], [R['n8'], 'hero'], [R['r1'], 'hero']]}

s.rendre(VISE, X)
