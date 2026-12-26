# Short « Combien de FOIS ta petite sœur te demandera encore de JOUER ? » (9:16) : H = chambre du héros, C = chambre de la petite sœur (cabane), E = entrée, porte ouverte.
# L'idée se voit sans le son : une petite fille tend son dinosaure pour jouer, « 1 fois » en rouge au-dessus de sa tête.
# Usage : FR=1,2,… python 3_scene.py H|C|E <sortie>   (essais : PLAN=a0,e3:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_chambre as DCH
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/soe'); S, co = s.plan, s.co; JS = f'/tmp/soe/p_{s.dec}.json'; F0 = 1.42; FS = 1.02   # hauteur des visages : debout, petite sœur
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/soe/ch_{s.dec}', couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 100 else VERT, avance=.3)
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))

if s.dec == 'H':
    DCH.chambre(s.sc, 'jour', cabane_=False, affiches=()); DCH.lumiere(s.sc, 'jour'); cartes_toi.INCLINE_MAX = 12.0
    HE, SO, LIT = (1.80, .62, .0), (.98, .98, 0), (2.36, 1.62, .54); TA = 1.16
    s.cartes(JS, {'hero': HE, 'soeur': SO}); co('soeur').scale = (.72, .72, .72)
    s.placer('soeur', [(0, SO), (R['d2'], LIT), (R['e1'], SO)])
    ob = co('soeur')   # elle repart vers la porte
    from cartes_toi import Cartes
    for t, p in ((R['e2'], (-.70, 1.75, 0)), (R['e3'], (-1.75, 2.55, 0))): ob.location = p; ob.keyframe_insert('location', frame=F(t))
    for fc in Cartes._fcs(ob):
        if fc.data_path == 'location':
            for k in fc.keyframe_points: k.interpolation = 'LINEAR' if F(R['e2']) <= k.co.x < F(R['e3']) else 'CONSTANT'
    s.visible('soeur', [(0, R['c2']), (R['c3'], R['e3'])])
    S('b1', (1.42, -1.65, 1.26), (1.42, -1.40, 1.24), (1.42, 1.0, 1.08), lens=25, fstop=8)
    pres('b2', 'soeur', SO, -.16, 1.65, 1.45, .16, FS)
    pres('c1', 'soeur', SO, .18, 1.55, 1.40, .10, FS, vx=.06)
    pres('c2', 'hero', HE, .16, 1.62, 1.48, .02, TA)
    S('c3', (1.40, -1.35, 1.20), (1.40, -1.20, 1.18), (1.40, 1.0, 1.06), lens=25, fstop=8)
    pres('d1', 'soeur', SO, -.18, 1.60, 1.42, .14, FS)
    S('d2', (2.02, -1.15, 1.36), (2.04, -.95, 1.38), (2.06, 1.2, 1.36), lens=25, fstop=8)
    pres('d3', 'hero', HE, -.34, 1.75, 1.60, .12, TA, vx=.12)
    pres('e1', 'soeur', SO, .16, 1.60, 1.48, .14, FS)
    S('e2', (-.55, -.75, 1.18), (-.80, -.35, 1.16), (-.80, 1.9, 1.02), (-1.55, 2.5, 1.04), lens=25, fstop=8)
    pres('e3', 'hero', HE, .18, 1.70, 1.42, .02, TA)
    X = CH(); s.C.installer()
    X.poser('soeur', [(0, '300'), *roule(R['d1'] + .12, R['d1'] + .55, 300, 200, pas=.05), *roule(R['e1'] + .10, R['e1'] + .48, 200, 50, pas=.05)], haut=80, plages=[(R['b1'], R['e3'])])
    VISE = {'hero': [[0, (1.2, -.6, .8)], [R['c2'], (1.1, -.8, 1.0)], [R['d3'], (2.6, -.4, 1.2)], [R['e1'], (1.2, -.6, .8)], [R['e3'], (-.2, .3, 1.2)]],
            'soeur': [[0, 'hero'], [R['b2'], (1.6, -.4, 1.2)], [R['c1'], (1.8, .1, 1.1)], [R['d1'], (1.6, -.3, .7)], [R['d2'], 'hero'], [R['e1'], (.4, -.4, .7)], [R['e2'], 'marche']]}

if s.dec == 'C':
    DCH.chambre(s.sc, 'soir', mur='#f2a0bc', raie='#f8b8cc', affiches=((('DINO', 'CLUB'), '#4fc06a', '#ffffff'),), pancarte=('ON JOUE', 'ICI !')); DCH.lumiere(s.sc, 'soir'); cartes_toi.INCLINE_MAX = 12.0
    A0, A2, G = (0, 1.28, 0), (.36, 1.08, 0), (.38, .96, 0); HG, HD = (-.60, .95, 0), (1.04, .70, 0); FX = (-.36, .98, 0)
    s.cartes(JS, {'hero': HG, 'soeur': A0}); co('soeur').scale = (.72, .72, .72)
    s.C.carte('faux', str(ICI / 'faux_frere.png'), FX); co('faux').scale = (.66, .66, .66)
    s.placer('soeur', [(0, A0), (R['a2'], A2), (R['f1'], G), (R['v1'], (.38, .90, 0)), (R['z'], A0)]); s.placer('hero', [(0, HG), (R['f1'], HD), (R['v1'], (-.40, .82, 0))])
    s.visible('hero', [(R['a1'], R['a3']), (R['f1'], R['f2']), (R['h3'], R['v2'])]); s.visible('soeur', [(0, R['a1']), (R['a2'], R['f1']), (R['f2'], D)]); s.visible('faux', [(R['f2'], R['v1'])])
    BOUCLE = dict(lens=26, focus=co('soeur'))   # 1re et dernière image : même cadre
    S('a0', (.05, 1.28 - 1.66, 1.08), (.04, 1.28 - 1.52, 1.08), (0, 1.28, FS + .16), **BOUCLE)
    pres('a1', 'hero', HG, .16, 1.62, 1.42, .02)
    S('a2', (-.12, -1.55, 1.34), (-.12, -1.32, 1.34), (-.15, 1.1, 1.20), lens=25, fstop=8)
    pres('a3', 'soeur', A2, -.14, 1.50, 1.28, .14, FS, vx=-.02)
    pres('f1', 'hero', HD, -.16, 1.65, 1.48, .0)
    S('f2', (.02, -1.60, 1.22), (.02, -1.30, 1.18), (.0, 1.0, 1.04), lens=25, fstop=8)
    S('f3', (FX[0] + .12, FX[1] - 1.55, .98), (FX[0] + .10, FX[1] - 1.32, .98), (FX[0], FX[1], .86), lens=28, focus=co('faux'))
    pres('g1', 'soeur', G, .16, 1.55, 1.42, .10, FS)
    S('g2', (.0, -1.0, 1.08), (.0, -.80, 1.08), (-.0, 1.0, 1.04), lens=25, fstop=8)
    S('h1', (.02, -1.15, 1.14), (.03, -.90, 1.14), (.02, 1.0, 1.12), lens=25, fstop=8)
    pres('h2', 'soeur', G, -.14, 1.55, 1.36, .16, FS)
    pres('h3', 'hero', HD, .16, 1.60, 1.45, .02)
    S('h4', (.42, -1.35, 1.30), (.42, -1.10, 1.30), (.42, 1.2, 1.12), lens=24, fstop=8)
    pres('k1', 'hero', HD, -.18, 1.75, 1.60, .02, vx=-.06)
    S('v1', (.02, -1.60, 1.28), (.02, -1.35, 1.28), (-.02, .9, 1.14), lens=25, fstop=8)
    pres('v2', 'soeur', (.38, .90, 0), .14, 1.60, 1.48, .16, FS)
    S('z', (.10, 1.28 - 1.90, 1.12), (.05, 1.28 - 1.68, 1.08), (0, 1.28, FS + .16), **BOUCLE)
    X = CH(); s.C.installer(); u = w(10, 'UN') - .06
    X.poser('soeur', [(0, '1'), (R['f2'], '50'), *roule(R['h1'] + .25, u - .08, 50, 2, pas=.06), (u, '1'), *roule(R['v1'] + .15, R['v2'] + .05, 1, 300, pas=.05), (R['z'], '1')], haut=80, plages=[(0, R['g1']), (R['h1'], D)], pulse=[(0, FIN['a0']), (R['h2'], FIN['h2']), (R['z'], D)])
    VISE = {'soeur': [[0, (.35, -.7, 1.15)], [R['a2'], 'hero'], [R['a3'], (-.2, -.5, 1.3)], [R['f2'], (-.4, .6, .9)], [R['g1'], (.9, -.1, 1.1)], [R['g2'], (-.4, .5, .9)], [R['h2'], (.0, -.4, .9)], [R['h4'], 'hero'], [R['k1'], (1.4, -.4, 1.2)], [R['v1'], 'hero'], [R['v2'], (-.2, -.4, 1.2)], [R['z'], (.35, -.7, 1.15)]],
            'hero': [[0, (-.1, -.5, 1.2)], [R['a2'], 'soeur'], [R['f1'], (.3, -.3, 1.2)], [R['h4'], 'soeur'], [R['k1'], (1.8, -.2, 1.5)], [R['v1'], 'soeur']]}

if s.dec == 'E':
    import decor_chien as DC
    DC.entree(s.sc, None, ouverte=True); DC.lumiere(s.sc, 'entree'); cartes_toi.INCLINE_MAX = 12.0
    TH, HE, SO = (.10, 2.12, 0), (-.66, 1.02, 0), (.66, 1.02, 0)
    s.cartes(JS, {'hero': HE, 'theo': TH, 'soeur': SO}); co('soeur').scale = (.72, .72, .72)
    s.visible('theo', [(0, R['m2']), (R['v3'], D)]); s.visible('soeur', [(R['l1'], R['v3'])]); s.visible('hero', [(R['k5'], R['k6']), (R['l1'], R['v3'])])
    S('k2', (.16, -.75, 1.46), (.14, -.45, 1.46), (.06, 2.1, 1.34), lens=25, fstop=8)
    S('k3', (-.02, .35, 1.02), (-.02, .55, 1.0), (.02, 2.1, .92), lens=26, fstop=8)
    pres('k4', 'theo', TH, .16, 1.68, 1.48, .0)
    S('k5', (-.24, -1.10, 1.46), (-.24, -.90, 1.46), (-.26, 1.5, 1.34), lens=25, fstop=8)
    pres('k6', 'theo', TH, -.14, 1.80, 1.60, .0)
    pres('l1', 'soeur', SO, -.32, 1.60, 1.46, .14, FS)
    pres('l2', 'soeur', SO, -.24, 1.40, 1.24, .14, FS)
    pres('l3', 'hero', HE, .16, 1.62, 1.44, .02)
    S('m1', (.0, -1.75, 1.40), (.0, -1.45, 1.40), (-.01, 1.3, 1.22), lens=24, fstop=8)
    pres('m2', 'hero', HE, .26, 1.60, 1.36, .02)
    S('v3', (.18, -.35, 1.44), (.16, -.10, 1.44), (.08, 2.1, 1.34), lens=25, fstop=8)
    X = CH(); s.C.installer(); X.poser('soeur', [(0, '1')], haut=80, plages=[(R['l1'], R['m2'])], pulse=[(R['l1'], FIN['l2'])])
    VISE = {'theo': [[0, (-.5, .4, 1.4)], [R['k5'], 'hero'], [R['k6'], (.8, .3, 1.4)], [R['l1'], 'hero'], [R['v3'], (-.5, .4, 1.4)]], 'hero': [[0, 'theo'], [R['l3'], (.6, .0, 1.1)], [R['m1'], 'soeur'], [R['m2'], (.3, -.5, 1.4)]], 'soeur': [[0, 'hero'], [R['l1'], (-.2, -.3, 1.3)], [R['l2'], (1.4, -.2, 1.2)], [R['m1'], 'hero']]}

s.rendre(VISE, X)
