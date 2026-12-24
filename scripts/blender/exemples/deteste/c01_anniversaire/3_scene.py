# Longue « combien chacun te DÉTESTE », chapitre 1 : l'anniversaire (16:9). La 1re image = la miniature : Mamie sourit, son gâteau à la main, 100 %.
# Usage : FR=1,2,… python 3_scene.py A <sortie>   (essais : PLAN=a0,g2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parents[0]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, EAU, FEU, F, FPS, T, w
import cartes_toi, effets_toi as FX, roles
import decor_appart as AP, decor_fete as FE
from chiffres_toi import Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/deteste1', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0
AP.appart(s.sc, '19 ANS'); AP.lumiere(s.sc)
MA, HE, ZO, MM, TH = (-.45, 2.02, 0), (.36, 2.14, 0), (-1.18, 2.20, 0), (1.12, 2.02, 0), (1.92, 1.98, 0)   # Mamie, héros, Zoé, Maman, Théo : tous derrière la table
s.cartes('/tmp/deteste1/p_A.json', {'mamie': MA, 'hero': HE, 'zoe': ZO, 'maman': MM, 'theo': TH})

# le gâteau : dans les mains de Mamie, puis posé au milieu de la table ; ses bougies s'éteignent sous l'eau
avant = set(bpy.data.objects); FE.gateau((0, 0, 0), 19); piece = set(bpy.data.objects) - avant; g = bpy.data.objects.new('gateau_19', None); s.sc.collection.objects.link(g)
for o in piece: o.parent = g
MAINS, TABLE = (MA[0] + .02, MA[1] - .34, .80), (0, 1.32, .775)
for t, p in ((0, MAINS), (R['d1'] - 1 / FPS, MAINS), (R['d1'], TABLE)): g.location = p; g.keyframe_insert('location', frame=F(t))
FX._lineaire(g, 'CONSTANT')
for o in piece:
    if o.name.startswith('bou_f'):
        for t, v in ((0, False), (EAU + .4, True)): o.hide_render = v; o.keyframe_insert('hide_render', frame=F(t))
FX.eau(s.sc, FPS, EAU, (MM[0] - .50, MM[1] - .35, 1.72), (HE[0] + .02, HE[1] - .16, 1.62))
FX.fumee(s.sc, FPS, [(EAU + .6, D)], (HE[0] - .45, HE[1] - .20, 1.18), h=.40, r=.022)

HT = 1.45   # hauteur des têtes
def pres(n, p, d=1.75, dx=.0, dz=0, vise=HT + .17, lens=35, av=.12, **k):
    """Plan rapproché : tête, épaules et chiffre entiers. d = distance, dx = décalage de la caméra, av = avancée."""
    x, y = p[:2]; S(n, (x + dx, y - d, 1.48 + dz), (x + dx * .85, y - d + av, 1.48 + dz), (x, y, vise), lens=lens, **k)
def large(n, x=.35, y=-1.9, z=1.55, vise=1.32, av=.18, lens=26, dx=0): S(n, (x + dx, y, z), (x + dx * .7, y + av, z), (x, 2.0, vise), lens=lens, fstop=8)
duo = lambda n, a, b, d=2.25, lens=32, vise=HT + .14, av=.15, dx=0, focus=None: S(n, ((a[0] + b[0]) / 2 + dx, min(a[1], b[1]) - d, 1.5), ((a[0] + b[0]) / 2 + dx * .8, min(a[1], b[1]) - d + av, 1.5), ((a[0] + b[0]) / 2, 2.05, vise), lens=lens, fstop=5.6, focus=focus)

duo('a0', MA, HE, 2.15, 32, HT - .02)
pres('a1', MA, 1.65, .12, focus=co('mamie'))
pres('a2', HE, 1.35, -.15, focus=co('hero'), vise=HT + .02)
large('b1')
S('b2', (MA[0] + .25, .25, 1.42), (MA[0] + .2, .42, 1.40), (MA[0] + .02, 1.7, 1.16), lens=35, fstop=4)
S('b3', (MA[0] - .1, .35, 1.42), (MA[0] - .1, .30, 1.52), (MA[0], 2.0, 1.40), (MA[0], 2.0, HT + .25), lens=35, focus=co('mamie'))
S('c1', (MA[0] + .35, -.05, 1.5), (MA[0] + .28, .08, 1.5), (MA[0] + .1, 2.0, 1.42), lens=32, focus=co('mamie'))
pres('d1', MA, 1.55, -.15, focus=co('mamie'))
S('d2', (.10, .62, 1.62), (.02, .74, 1.55), (0, 1.32, 1.0), lens=38, fstop=4)
duo('d3', MA, HE, 1.95, 34, HT + .12, dx=.35, focus=co('hero'))
pres('e1', HE, 1.05, .10, vise=HT + .0, focus=co('hero'))
duo('e2', MA, HE, 2.0, 32, HT - .10)
large('e3', y=-1.35, x=.36, vise=1.45)
pres('f1', MA, 1.55, .2, focus=co('mamie'))
S('f2', (1.70, 1.9, 1.70), (1.71, 2.1, 1.71), (1.72, 3.3, 1.72), lens=45, fstop=5.6)
pres('f3', MA, 1.35, -.12, focus=co('mamie'))
duo('f4', MA, HE, 2.1, 32, HT + .1)
S('g1', (.25, -.10, 1.45), (.22, .05, 1.42), (.18, 1.9, 1.32), lens=30, fstop=5.6)
S('g2', (.95, .55, 1.50), (.90, .66, 1.50), (.10, 2.05, 1.28), lens=32, fstop=5.6)
S('g3', (HE[0] - .38, HE[1] - 1.75, 1.48), (HE[0] - .36, HE[1] - 1.65, 1.48), (HE[0] - .33, HE[1], HT - .06), lens=32, focus=co('hero'))
pres('h1', MM, 1.5, -.1, focus=co('maman'))
large('h2', y=-1.2, vise=1.42)
pres('i1', MM, 1.6, .1, focus=co('maman'))
S('j1', (.72, -.35, 1.5), (.70, -.15, 1.5), (.70, 2.05, 1.50), lens=30, fstop=8)
pres('j2', TH, 1.7, -.15, focus=co('theo'))
pres('j3', HE, 1.45, .1, vise=HT + .02, focus=co('hero'))
pres('k1', TH, 1.4, .1, focus=co('theo'))
S('k2', (1.05, -.65, 1.5), (1.0, -.5, 1.5), (1.02, 2.05, 1.42), lens=30, fstop=8)
pres('l1', TH, 1.6, -.1, focus=co('theo'))
large('l2', y=-1.4, vise=1.42)
pres('m1', MM, 1.45, -.12, focus=co('maman'))
S('m2', (1.5, .05, 1.5), (1.52, .15, 1.5), (1.52, 2.1, HT + .15), lens=32, fstop=5.6)
pres('m3', TH, 1.75, .1, focus=co('theo'))
pres('n1', HE, 1.5, .1, focus=co('hero'), vise=HT + .05)
duo('n2', MA, HE, 2.0, 34, HT + .13, dx=-.3, focus=co('mamie'))
pres('n3', HE, 1.25, 0, vise=HT + .02, focus=co('hero'), av=.2)

s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/deteste1/ch', couleur=roles.couleur, taille=.33)
# Qui a son chiffre à l'image dans chaque plan : seulement ceux dont on parle, tous dans les plans larges (e2 = souvenir du cadeau, pas encore de lunettes)
TOUS = 'mamie zoe maman theo'
CH = dict(a0='mamie', a1='mamie', a2='', b1=TOUS, b2='', b3='mamie', c1='mamie', d1='mamie', d2='', d3='mamie', e1='', e2='', e3=TOUS, f1='mamie', f2='', f3='mamie', f4='mamie', g1='mamie maman', g2='', g3='',
          h1='maman', h2=TOUS, i1='maman', j1='maman theo', j2='theo', j3='', k1='theo', k2='maman theo', l1='theo', l2=TOUS, m1='maman', m2='maman theo', m3='theo', n1='', n2='mamie maman', n3='')
P = lambda nom, cles, **k: X.poser(nom, cles, fois=False, plages=[(R[n], temps.FIN[n]) for n, v in CH.items() if nom in v.split()], **k)
P('mamie', [(0, '100 %')], haut=70, taille=1.15, pulse=[(R['b3'], T[2]), (R['n2'], R['n3'])]); P('zoe', [(0, '35 %')], haut=190); P('theo', [(0, '2 %')], haut=90, pulse=[(T[11], R['l2'])])
P('maman', [(0, '40 %'), *roule(w(8, '98') - .12, w(8, '98') + .30, 40, 98, suffixe=' %')], haut=90, pulse=[(R['m1'], R['m2'])])
VISE = {'mamie': [[0, 'hero'], [R['b1'], (.6, .3, 1.4)], [T[2], 'hero'], [R['f3'], (.8, .2, 1.2)], [R['f4'], 'hero']],
        'hero': [[0, 'mamie'], [R['a2'], (-.7, .3, 1.8)], [R['b1'], 'mamie'], [R['e1'], (-.5, .5, 1.6)], [R['e2'], 'mamie'], [R['e3'], (1.3, .4, 1.5)], [R['f1'], 'mamie'], [R['g1'], (-.55, 1.0, 1.0)], [T[7], (-.6, .8, 1.5)], [R['j2'], 'theo'], [R['j3'], (1.2, .6, 1.4)], [R['k2'], 'theo'], [R['m1'], 'maman'], [R['n1'], (-.5, .5, 1.7)], [R['n2'], 'mamie'], [R['n3'], (-.4, .4, 1.6)]],
        'zoe': [[0, 'mamie'], [R['b1'], 'hero']], 'maman': [[0, 'hero']], 'theo': [[0, 'hero']]}
s.rendre(VISE, X)
