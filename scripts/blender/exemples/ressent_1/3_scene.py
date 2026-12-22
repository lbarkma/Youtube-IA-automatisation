# Short du 26/12 « Et si ta CRUSH ressentait TOUT ce que tu ressens ? » (9:16) : A = amphi, K = cantine, X = marché de Noël.
# L'idée se voit sans le son : au-dessus des deux têtes, TOUJOURS le même nombre de battements, et il bouge en même temps.
# Usage : FR=1,2,… python 3_scene.py A|K|X <sortie>   (essais : PLAN=a1,k2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/ressent'); S, co = s.plan, s.co; JS = f'/tmp/ressent/p_{s.dec}.json'
COUL = lambda n: ROUGE if n >= 120 else ORANGE if n >= 90 else VERT
# le cœur du héros, minute par minute : Léa a exactement le même
COEUR = [(0, '128'), *roule(T[2] - .3, T[2] + .5, 128, 104), *roule(w(3, 'faim') - .1, w(3, 'faim') + .5, 104, 96)]
if s.dec == 'K': COEUR = [(0, '74'), *roule(w(4, 'piment') - .1, T[5] + .5, 74, 156), *roule(R['k4'], R['k4'] + .6, 156, 163)]
if s.dec == 'X': COEUR = [(0, '92'), *roule(w(7, "s'emballe") - .1, R['x3'] + .3, 92, 171), *roule(R['x6'], R['x7'] + .3, 171, 182), *roule(w(10, 'dans') - .1, w(10, 'dans') + .6, 182, 199)]
def battements(X, plages, haut=80, **k):
    for n in ('hero', 'lea'): X.poser(n, COEUR, haut=haut, fois='battements', plages=plages[n], **k)

if s.dec == 'A':
    import decor_fac as FAC
    pl = FAC.amphi(s.sc, 'LE CŒUR', ('72 battements / min', 'Et quand on a peur ?')); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; r0, r1 = pl['rangs'][0], pl['rangs'][1]; y0, z0 = r0[0][1:]; y1, z1 = r1[0][1:]
    LX, HX, PR = -.42, .56, (.55, 4.4, .16); F = 1.36; M = (LX + HX) / 2
    s.cartes(JS, {'lea': (LX, y0, z0), 'hero': (HX, y0, z0), 'prof': PR, 'e1': (-1.5, y0, z0), 'e2': (-1.02, y1, z1), 'e3': (.07, y1, z1), 'e4': (1.15, y1, z1)})
    S('a0', (LX + .25, y0 + 1.75, 1.42), (LX + .22, y0 + 1.6, 1.42), (LX + .03, y0, z0 + F + .26), lens=31, focus=co('lea'))
    S('a0b', (M + .05, y0 + 2.5, 1.5), (M + .05, y0 + 2.35, 1.5), (M, y0, z0 + F + .22), lens=27, fstop=5.6)
    S('a1', (M, y0 + 3.6, 1.95), (M, y0 + 3.45, 1.93), (M - .03, y0, z0 + F + .1), lens=21, fstop=8)
    S('a2', (HX - .2, y0 + 1.7, 1.4), (HX - .18, y0 + 1.55, 1.4), (HX, y0, z0 + F + .22), lens=31, focus=co('hero'))
    S('a3', (LX + .2, y0 + 1.7, 1.4), (LX + .18, y0 + 1.55, 1.4), (LX, y0, z0 + F + .22), lens=31, focus=co('lea'))
    S('a4', (M + .05, y0 + 2.4, 1.5), (M + .05, y0 + 2.2, 1.5), (M, y0, z0 + F + .22), lens=27, fstop=5.6)
    S('b1', (PR[0] - .55, PR[1] - 2.5, 1.55), (PR[0] - .48, PR[1] - 2.3, 1.55), (PR[0] - .12, PR[1], 1.72), lens=28, focus=co('prof'))
    S('b2', (LX + .25, y0 + 1.75, 1.42), (LX + .22, y0 + 1.6, 1.42), (LX + .03, y0, z0 + F + .24), lens=31, focus=co('lea'))
    S('b3', (M + .05, y0 + 2.45, 1.5), (M + .05, y0 + 2.3, 1.5), (M, y0, z0 + F + .2), lens=27, fstop=5.6)
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/ressent/ch', couleur=COUL); battements(X, {'lea': [(0, D)], 'hero': [(0, D)]})
    VISE = {'lea': [[0, (LX - .9, 3, 1.3)], [R['a0b'], (LX - 1.0, 2, 1.3)], [T[1], 'hero'], [R['a3'], (LX + 1.3, 3, 1.3)], [T[2], 'prof']], 'hero': [[0, 'lea'], [R['a2'], (HX - 1.2, 3, 1.3)], [R['a3'], 'lea'], [T[2], 'prof'], [R['b3'], 'lea']],
            'prof': 'lea', 'e1': 'lea', 'e2': 'lea', 'e3': 'lea', 'e4': 'hero'}

if s.dec == 'K':
    import decor_fac as FAC
    pl = FAC.cantine(s.sc); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 12.0; (hx, hy, hz), (lx, ly, lz), (kx, ky, kz) = pl['g'], pl['d'], pl['gg']; F = 1.42 + hz; M = (hx + lx) / 2
    s.cartes(JS, {'hero': pl['g'], 'lea': pl['d'], 'karim': pl['gg'], 'e1': pl['fond'][0], 'e2': pl['fond'][1]})
    S('k1', (M, -1.95, 1.55), (M, -1.75, 1.53), (M, hy, F + .22), lens=24, fstop=5.6)
    S('k2', (hx + .3, hy - 1.6, 1.36), (hx + .26, hy - 1.45, 1.36), (hx + .04, hy, F + .2), lens=31, focus=co('hero'))
    S('k3', (lx - .3, ly - 1.6, 1.36), (lx - .26, ly - 1.45, 1.36), (lx - .02, ly, F + .22), lens=31, focus=co('lea'))
    S('k4', (M, -1.45, 1.46), (M, -1.3, 1.45), (M, hy, F + .2), lens=26, fstop=5.6)
    S('k5', (hx - .3, -.85, 1.42), (hx - .32, -.72, 1.42), (hx - .4, hy, F + .14), lens=26, fstop=5.6)
    S('k6', (lx - .28, ly - 1.65, 1.36), (lx - .25, ly - 1.5, 1.36), (lx - .02, ly, F + .2), lens=31, focus=co('lea'))
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/ressent/ch', couleur=COUL); battements(X, {'lea': [(0, D)], 'hero': [(0, D)]})
    VISE = {'hero': [[0, (hx + .4, -1.5, 1.1)], [R['k3'], 'lea'], [T[6], 'karim'], [R['k6'], 'lea']], 'lea': [[0, 'hero'], [T[5], (lx - 1.2, -1.2, 1.1)], [R['k4'] + .5, 'hero'], [R['k6'], (lx - 1.3, -1.2, 1.1)]], 'karim': [[0, 'hero'], [T[5], 'lea'], [T[6], 'hero'], [w(6, 'et') - .05, 'lea']], 'e1': 'lea', 'e2': 'lea'}

if s.dec == 'X':
    import decor_marche_noel as MN
    pl = MN.marche(s.sc, FPS, D); MN.lumiere(s.sc); (hx, hy, _), (lx, ly, _) = pl['g'], pl['d']; s.cartes(JS, {'hero': pl['g'], 'lea': pl['d']}); F = 1.42
    S('x1', (-.35, -1.75, 1.4), (-.2, -1.5, 1.4), (0, hy, 1.66), lens=27, fstop=5.6)
    S('x2', (hx + .28, hy - 1.7, 1.42), (hx + .24, hy - 1.55, 1.42), (hx + .02, hy, F + .24), lens=31, focus=co('hero'))
    S('x3', (lx - .28, ly - 1.7, 1.42), (lx - .24, ly - 1.5, 1.42), (lx - .02, ly, F + .26), lens=31, focus=co('lea'))
    S('x4', (.05, -1.3, 1.42), (.03, -1.15, 1.42), (0, hy, 1.62), lens=24, fstop=5.6)
    S('x5', (lx - .3, ly - 1.5, 1.42), (lx - .26, ly - 1.35, 1.42), (lx - .02, ly, F + .06), lens=32, focus=co('lea'))
    S('x6', (hx + .3, hy - 1.55, 1.42), (hx + .26, hy - 1.38, 1.42), (hx + .03, hy, F + .08), lens=32, focus=co('hero'))
    S('x7', (-.1, -1.3, 1.42), (-.06, -1.15, 1.42), (0, hy, 1.62), lens=24, fstop=5.6)
    S('x8', (lx - .2, ly - 1.45, 1.42), (lx - .18, ly - 1.35, 1.42), (lx, ly, F + .05), lens=33, focus=co('lea'))
    S('x9', (.08, -1.3, 1.42), (.05, -1.12, 1.42), (0, hy, 1.60), lens=26, fstop=5.6)
    S('x10', (hx + .25, hy - 1.75, 1.42), (hx + .22, hy - 1.6, 1.42), (hx + .02, hy, F + .26), lens=31, focus=co('hero'))
    S('y1', (0, -1.55, 1.45), (0, -1.38, 1.45), (0, hy, 1.36), lens=27, fstop=5.6)
    S('y2', (0, -1.75, 1.45), (0, -1.9, 1.45), (0, hy, 1.40), lens=24, fstop=5.6)
    S('y3', (.02, -1.4, 1.42), (.02, -1.1, 1.42), (0, hy, 1.62), lens=24, fstop=5.6)
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/ressent/ch', couleur=COUL); battements(X, {n: [(0, R['y2']), (R['y3'], D)] for n in ('hero', 'lea')})
    VISE = {'hero': [[0, 'lea'], [R['x5'], 'lea'], [R['x10'], (hx + .3, -1, 1.35)], [R['y1'], 'lea'], [R['y2'], (hx - 1.5, 0, 1.1)], [R['y3'], (hx + .25, -1, 1.35)]],
            'lea': [[0, (lx - .5, -1, 1.3)], [T[8], 'hero'], [R['x8'], 'hero'], [R['y2'], (lx + 1.5, 0, 1.1)], [R['y3'], 'hero']]}

s.rendre(VISE, X)
