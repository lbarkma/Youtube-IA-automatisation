# Longue « combien chacun te DÉTESTE », chapitre 2 : la cuisine le soir (le yaourt de Zoé, la robe de Maman) puis Biscuit devant la porte.
# Usage : FR=1,2,… python 3_scene.py A <sortie>   (essais : PLAN=a0,g2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parents[0]), str(ICI)]
import temps
from temps import D, DEB as R, FPS, T, w
import cartes_toi, roles
import decor_appart as AP, decor_fete as FE
from chiffres_toi import Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/deteste2', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0
AP.appart(s.sc, '19 ANS'); AP.lumiere(s.sc)
FR, ZO, MM0 = (-2.62, 2.22, 0), (-1.92, 2.12, 0), (.35, 2.15, 0)      # devant le frigo : héros, Zoé ; Maman débarrasse la table
MM, HE = (-1.72, 2.30, 0), (-.92, 2.22, 0)                          # plan de travail : Maman et le héros
HP, BI, HR, BL = (1.62, 2.10, 0), (2.72, 2.20, 0), (2.86, 2.25, 0), (2.05, 2.12, 0)   # devant la porte : le héros part / Biscuit l'attend ; le héros revient / Biscuit saute
s.cartes('/tmp/deteste2/p_A.json', {'hero': FR, 'zoe': ZO, 'maman': MM0}); s.animaux('/tmp/deteste2/a_A.json', {'biscuit': BI})
s.placer('hero', [(0, FR), (R['e1'], HE), (R['i1'], HP), (R['l1'], HR)]); s.placer('maman', [(0, MM0), (R['e1'], MM)]); s.placer('biscuit', [(0, BI), (R['l1'], BL), (R['l4'], (2.26, 2.18, 0)), (R['m2'], BL)])
s.visible('zoe', [(0, R['e1'])]); s.visible('biscuit', [(R['i1'], D + 1)])

HT, ZT, BT = 1.45, 1.05, .70   # hauteur des têtes : adulte, Zoé, Biscuit assis
def pres(n, p, d=1.6, dx=.0, vise=HT + .15, lens=35, av=.12, z=1.48, **k):
    x, y = p[:2]; S(n, (x + dx, y - d, z), (x + dx * .85, y - d + av, z), (x, y, vise), lens=lens, **k)
def duo(n, a, b, d=2.2, lens=32, vise=HT, av=.14, dx=0, z=1.45, **k):
    m, y = (a[0] + b[0]) / 2, min(a[1], b[1]); S(n, (m + dx, y - d, z), (m + dx * .8, y - d + av, z), (m, y, vise), lens=lens, fstop=5.6, **k)
S('a0', (-1.3, -1.25, 1.55), (-1.45, -1.05, 1.52), (-1.75, 2.2, 1.18), lens=26, fstop=8)
pres('a1', ZO, 1.45, .15, vise=ZT + .12, z=1.15, focus=co('zoe'))
pres('a2', FR, 1.40, -.1, vise=HT + .02, focus=co('hero'))
pres('b1', ZO, 1.60, -.1, vise=ZT + .20, z=1.2, focus=co('zoe'))
duo('b2', FR, ZO, 1.95, vise=1.25, focus=co('hero'))
pres('b3', FR, 1.25, .1, vise=HT, focus=co('hero'))
duo('b4', FR, ZO, 1.85, vise=1.28, dx=.1, focus=co('zoe'))
pres('c1', ZO, 1.25, 0, vise=ZT + .02, z=1.12, focus=co('zoe'))
duo('d1', FR, ZO, 2.05, vise=1.30, focus=co('zoe'))
pres('d2', FR, 1.35, -.1, vise=HT + .02, focus=co('hero'))
S('e1', (-.6, -.75, 1.55), (-.75, -.55, 1.52), (-1.25, 2.3, 1.22), lens=27, fstop=8)
pres('e2', HE, 1.35, .12, vise=HT + .02, focus=co('hero'))
duo('f1', MM, HE, 1.95, vise=HT + .06, focus=co('hero'))
pres('g1', MM, 1.45, -.12, focus=co('maman'))
duo('g2', MM, HE, 2.15, vise=HT + .10, dx=-.25, focus=co('maman'))
pres('g3', MM, 1.65, -.1, focus=co('maman'))
duo('h1', MM, HE, 2.05, vise=HT + .08, focus=co('maman'))
pres('h2', HE, 1.3, -.1, vise=HT + .02, focus=co('hero'))
S('i1', (1.55, -.9, 1.5), (1.70, -.7, 1.5), (2.05, 2.2, 1.12), lens=27, fstop=8)
pres('i2', HP, 1.5, .1, vise=HT - .05, focus=co('hero'))
pres('j1', HP, 1.25, -.1, vise=HT, focus=co('hero'))
pres('j2', BI, 1.50, .05, vise=BT + .02, z=.95, focus=co('biscuit'))
duo('k1', HP, BI, 2.05, vise=1.12, z=1.25, dx=.35, focus=co('biscuit'))
S('l1', (2.35, -.8, 1.5), (2.42, -.6, 1.48), (2.5, 2.2, 1.12), lens=27, fstop=8)
pres('l2', HR, 1.45, .1, vise=HT, focus=co('hero'))
pres('l3', BL, 1.40, .30, vise=BT + .18, z=.95, focus=co('biscuit'))
duo('l4', (2.26, 2.18), HR, 1.70, vise=1.36, focus=co('hero'))
pres('m1', (2.62, 2.2), 1.25, 0, vise=HT, focus=co('hero'))
pres('m2', BL, 1.40, .32, vise=BT + .20, z=.90, focus=co('biscuit'))

s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/deteste1/ch', couleur=roles.couleur, taille=.33)
CH = dict(a0='zoe maman', b1='zoe', b4='zoe', c1='zoe', d1='zoe', e1='maman', f1='maman', g1='maman', g2='maman', g3='maman', h1='maman', k1='biscuit', l1='biscuit', l3='biscuit', m2='biscuit')   # j2 : le 100 % tombe au plan suivant
P = lambda nom, cles, **k: X.poser(nom, cles, fois=False, plages=[(R[n], temps.FIN[n]) for n, v in CH.items() if nom in v.split()], **k)
P('zoe', [(0, '35 %')], haut=190, pulse=[(R['b1'], R['b2']), (R['d1'], R['d2'])]); P('maman', [(0, '40 %')], haut=90, pulse=[(R['h1'], R['h2'])])
P('biscuit', [(0, '100 %'), (R['l1'], '0 %')], haut=465, taille=1.1, pulse=[(R['k1'], R['l1'])])
s.rendre({'hero': [[0, 'zoe'], [R['b3'], (-2.3, .6, 1.3)], [R['b4'], 'zoe'], [R['d2'], (-2.9, .6, 1.7)], [R['e1'], 'maman'], [R['e2'], (-.5, .5, 1.8)], [R['f1'], 'maman'], [R['h2'], (-.5, .6, 1.5)], [R['i1'], 'biscuit'], [R['i2'], (1.9, .6, 1.4)], [R['j1'], 'biscuit'], [R['l1'], 'biscuit'], [R['m1'], (2.8, .5, 1.4)]],
          'zoe': 'hero', 'maman': [[0, (.2, 1.3, .8)], [R['e1'], (-2.2, 1.6, 1.0)], [T[6], 'hero']]}, X)
