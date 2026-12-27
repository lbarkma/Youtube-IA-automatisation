# Short « Combien de MERCIS ton PROF a reçus dans sa vie ? » (9:16) : A = la classe le soir du pot de départ, B = pendant le cours, C = la chambre de Léa.
# L'idée se voit sans le son : « BONNE RETRAITE », trente gobelets, personne… et « 1 merci » en rouge au-dessus du vieux prof.
# Usage : FR=1,2,… python 3_scene.py A|B|C <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_classe as CL
from chiffres_toi import ROUGE, Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/prof'); S, co = s.plan, s.co; JS = f'/tmp/prof/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/prof/ch_{s.dec}', couleur=lambda n: ROUGE, avance=.3)
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0., sens=1):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage ; sens=-1 : filmé vers le fond de la classe."""
    h = z or F0; S(n, (p[0] + dx, p[1] - sens * d0, h + .02), (p[0] + dx * .85, p[1] - sens * d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])

if s.dec == 'A':
    P = CL.classe(s.sc, True); CL.lumiere(s.sc, 'soir'); PB, PF, PD, HD, HG, HC = P['prof'], (0, 1.45, 0), (.44, 1.45, 0), P['porte'], (-.46, 1.38, 0), (-.06, 1.35, 0)
    DO, RE = (.95, .10, .768), (-.95, .10, .768); CL.papier('bourse', 'BOURSE', ['Date limite :', 'CE SOIR'], DO, -.05, .27, entoure=1); CL.papiers([('NADIR', 'STAGE'), ('CHLOÉ', 'CANTINE'), ('TOI', 'BOURSE')], RE, .215, .245)
    s.cartes(JS, {'prof': PB, 'hero': HD})
    s.placer('prof', [(0, PB), (R['g2'], PD), (R['i3'], PB), (R['j1'], PD), (R['k1'], PF), (R['l1'], PD), (R['m1'], PB), (R['n2'], PD), (R['n3'], PB), (R['v1'], PD), (R['z'], PB)])
    s.placer('hero', [(0, HD), (R['g2'], HG), (R['h3'], HC), (R['j1'], HG), (R['j2'], HC), (R['l1'], HG), (R['o3'], HC), (R['v1'], HG)])
    hors('prof', ('a0', 'a2'), ('a3', 'a4'), ('a4', 'c1'), ('f3', 'h1'), ('i3', 'j2'), ('k1', 'l2'), ('m1', 'o1'), ('p1', None)); hors('hero', ('a2', 'a3'), ('f1', 'f2'), ('g2', 'h1'), ('h3', 'i2'), ('j1', 'k1'), ('l1', 'm1'), ('n2', 'n3'), ('o3', 'p1'), ('v1', 'v3'))
    S('a0', (.0, .15, 1.62), (.0, .32, 1.62), (.0, 2.95, 1.50), lens=26, fstop=8)
    pres('a1', 'prof', PB, .12, 1.95, 1.80, .24)
    pres('a2', 'hero', HD, .12, 1.55, 1.38, .02, sens=-1)
    pres('a3', 'prof', PB, -.06, 1.80, 1.66, .24)
    S('a4', (-.62, 1.25, 1.36), (-.38, 1.32, 1.34), (-.20, 2.6, 1.10), lens=24, fstop=8)
    pres('b3', 'prof', PB, .10, 1.95, 1.72, .26)
    S('f1', (.0, -1.75, 1.46), (.0, -2.05, 1.46), (.0, -4.05, 1.36), lens=26, fstop=8)
    S('f2', (-.75, 1.30, 1.16), (.05, 1.30, 1.16), (-.62, 2.35, .86), (.02, 2.35, .86), lens=26, fstop=8)
    S('f3', (.0, -.35, 1.60), (.0, .05, 1.60), (.0, 2.95, 1.50), lens=26, fstop=8)
    pres('g1', 'prof', PB, .10, 1.62, 1.48, .02)
    S('g2', (.0, -1.05, 1.52), (.0, -.88, 1.52), (.0, 1.45, 1.42), lens=26, fstop=8)
    pres('g3', 'prof', PD, -.10, 1.62, 1.45, -.12)
    S('h1', (DO[0], DO[1] - .58, 1.50), (DO[0], DO[1] - .50, 1.38), (DO[0], DO[1] + .01, .77), lens=28, fstop=11)
    S('h2', (DO[0], DO[1] - .42, 1.22), (DO[0], DO[1] - .36, 1.13), (DO[0], DO[1] + .0, .77), lens=28, fstop=11)
    pres('h3', 'hero', HC, .12, 1.62, 1.40, .04)
    pres('i1', 'hero', HC, -.12, 1.50, 1.32, .02)
    S('i2', (RE[0] - .08, RE[1] - .44, 1.58), (RE[0] + .06, RE[1] - .40, 1.51), (RE[0] - .06, RE[1] + .02, .77), (RE[0] + .06, RE[1] + .02, .77), lens=26, fstop=11)
    pres('i3', 'prof', PB, .10, 1.95, 1.72, .26)
    S('j1', (.0, -.95, 1.52), (.0, -.75, 1.52), (.0, 1.42, 1.42), lens=26, fstop=8)
    pres('j2', 'hero', HC, .10, 1.62, 1.46, .02)
    pres('k1', 'prof', PF, -.06, 1.95, 1.80, -.02)
    S('l1', (.0, -.75, 1.50), (.0, -.60, 1.50), (.0, 1.42, 1.42), lens=26, fstop=8)
    pres('l2', 'hero', HG, .10, 1.42, 1.28, .02)
    pres('m1', 'prof', PB, .08, 1.95, 1.62, .26)
    pres('n1', 'prof', PB, -.12, 1.62, 1.46, .02)
    S('n2', (.0, -.80, 1.50), (.0, -.64, 1.50), (.0, 1.42, 1.38), lens=26, fstop=8)
    S('n3', (.0, .10, 1.58), (.0, .28, 1.56), (.0, 2.95, 1.42), lens=26, fstop=8)
    pres('o3', 'hero', HC, .14, 1.58, 1.36, .0)
    S('p1', (.0, .10, 1.62), (.0, .30, 1.62), (.0, 2.95, 1.50), lens=26, fstop=8)
    pres('p2', 'prof', PB, .06, 1.95, 1.70, .26)
    S('v1', (.0, -1.05, 1.52), (.0, -.90, 1.52), (.0, 1.42, 1.32), lens=26, fstop=8)
    S('v2', (.0, -.95, 1.50), (.0, -.78, 1.48), (.0, 1.42, 1.30), lens=26, fstop=8)
    S('z', (.0, .10, 1.62), (.0, .16, 1.62), (.0, 2.95, 1.50), lens=26, fstop=8)
    X = CH(); s.C.installer(); d = w(12, 'Deux') - .10
    X.poser('prof', [(0, '1'), (d, '2')], haut=70, fois='mercis', plages=[(R['a0'], R['a2']), (R['a3'], R['a4']), (R['b3'], R['c1']), (R['f3'], R['g1']), (R['i3'], R['j1']), (R['m1'], R['n1']), (R['p1'], R['v1']), (R['z'], D)], pulse=[(0, FIN['a1']), (R['b3'], R['c1']), (d, R['n1']), (R['z'], D)])
    VISE = {'prof': [[0, (-.4, 1.4, 1.0)], [R['b3'], (.3, 1.4, 1.1)], [R['g1'], (-.5, 1.0, 1.35)], [R['g2'], 'hero'], [R['i3'], (-.6, .2, 1.3)], [R['j1'], 'hero'], [R['k1'], (-.6, .2, 1.35)], [R['l1'], 'hero'], [R['m1'], (-.6, .2, 1.4)], [R['n2'], 'hero'], [R['n3'], (-.5, 1.4, 1.2)], [R['v1'], 'hero'], [R['z'], (-.4, 1.4, 1.0)]],
            'hero': [[0, (.5, -2.6, 1.40)], [R['g2'], 'prof'], [R['h3'], (.6, .2, 1.1)], [R['j1'], 'prof'], [R['j2'], (.6, .2, 1.42)], [R['l1'], 'prof'], [R['l2'], (.5, .4, 1.42)], [R['n2'], 'prof'], [R['o3'], (.4, .4, 1.1)], [R['v1'], 'prof']]}

if s.dec == 'B':
    P = CL.classe(s.sc, sans=(1,)); CL.lumiere(s.sc); PB = P['prof']; g = P['rangs'][2]; HE, V1, V2, (px, py, pz) = g[1], g[0], g[2], P['photos']; hz = F0 + HE[2]
    s.cartes(JS, {'prof': PB, 'hero': HE, 'voisin': V1, 'voisine': V2}); hors('prof', ('c1', 'd1'), ('e1', None)); hors('hero', ('d1', 'e1')); hors('voisin', ('d1', 'e1')); hors('voisine', ('d1', 'e1'))
    S('b1', (px - .30, 1.55, pz + .35), (px - .05, 1.75, pz - .10), (px - .12, py, pz + .20), (px + .02, py, pz - .06), lens=28, fstop=11)
    S('b2', (px - .22, 2.62, pz + .10), (px + .24, 2.62, pz - .10), (px - .22, py, pz + .08), (px + .24, py, pz - .12), lens=28, fstop=11)
    pres('c1', 'prof', PB, .10, 1.70, 1.48, .04)
    pres('c2', 'prof', PB, -.10, 1.95, 1.80, .24)
    pres('c3', 'prof', PB, .12, 1.45, 1.28, .02)
    pres('d1', 'hero', HE, .10, 1.42, 1.28, .02, z=hz, sens=-1)
    S('d2', (-1.48, -.90, hz + .20), (-1.48, -1.10, hz + .18), (-1.48, HE[1], hz - .02), lens=24, fstop=8)
    pres('e1', 'prof', PB, .08, 1.95, 1.85, .26)
    pres('e2', 'prof', PB, -.10, 1.90, 1.72, .22)
    X = CH(); s.C.installer(); X.poser('prof', [(0, '1')], haut=70, fois='mercis', plages=[(R['c2'], R['c3']), (R['e1'], D)], pulse=[(R['e1'], R['e2'])])
    VISE = {'prof': [[0, (-.6, 1.0, 1.35)]], 'hero': [[0, (.0, -1.2, 1.15)]], 'voisin': [[0, 'hero']], 'voisine': [[0, 'hero']]}

if s.dec == 'C':
    import decor_chambre as DC
    DC.chambre(s.sc, 'soir', cabane_=False, mur='#ff9ec0', raie='#ffb4d0', affiches=((('ORAL', 'DEMAIN !'), '#ffc62e', '#2b2470'), (('ROCK', 'BAND'), '#8a5ad0', '#ffffff')), places=((-.62, 1.66, -.05), (.80, 1.66, .05))); DC.lumiere(s.sc, 'soir')
    LC, LD, HG = (.04, 1.10, 0), (.46, 1.08, 0), (-.48, 1.02, 0)
    for i, (x, y, r, c) in enumerate(((-.75, .75, .4, '#ffe9a0'), (-.40, .45, -.3, '#ece6d6'), (.55, .40, .5, '#c8f0e0'), (.85, .80, -.5, '#ece6d6'), (.10, .25, .1, '#ffe9a0'), (-.95, .30, -.6, '#c8f0e0'), (.95, .25, .2, '#ffe9a0'))): CL.papier(f'fi{i}', 'ORAL', ['fiche ' + str(i + 1)], (x, y, .040 + .002 * i), r, .26, coul=c)
    s.cartes(JS, {'lea': LC, 'hero': HG}); s.placer('lea', [(0, LC), (R['v3'], LD)]); hors('hero', ('v3', None))
    pres('o1', 'lea', LC, .10, 1.62, 1.45, .0)
    S('o2', (.04, -1.05, 1.70), (.04, -.85, 1.66), (.04, 1.0, 1.12), lens=25, fstop=8)
    S('v3', (.0, -1.25, 1.52), (.0, -1.10, 1.52), (.0, 1.05, 1.34), lens=25, fstop=8)
    S('v4', (.0, -1.10, 1.50), (.0, -.88, 1.48), (.0, 1.05, 1.34), lens=25, fstop=8)
    X = None; s.C.installer(); VISE = {'lea': [[0, (-.5, .0, 1.35)], [R['v3'], 'hero']], 'hero': [[0, 'lea']]}

s.rendre(VISE, X)
