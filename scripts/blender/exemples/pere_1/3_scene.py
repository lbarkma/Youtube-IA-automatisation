# Short « Combien de FOIS ton PÈRE a pleuré en cachette ? » (9:16) : A = l'appartement, B = la rue et le camion, T = le tableau de bord, N = ta naissance, K = ta première rentrée, E = le spectacle de Théo.
# L'idée se voit sans le son : un routier seul dans son camion, en larmes, « 40 fois en cachette » en rouge au-dessus de sa casquette, et toi qui le découvres.
# Usage : FR=1,2,… python 3_scene.py A|B|T|N|K|E <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_camion as CM
from chiffres_toi import ROUGE, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/pere'); S, co = s.plan, s.co; JS = f'/tmp/pere/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0; MOT = 'fois en cachette'
CH = lambda av=.3: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/pere/ch_{s.dec}', couleur=lambda n: ROUGE, avance=av)
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0., sens=1):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage ; sens=-1 : filmé vers -Y."""
    h = z or F0; S(n, (p[0] + dx, p[1] - sens * d0, h + .02), (p[0] + dx * .85, p[1] - sens * d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
X = None

if s.dec == 'A':
    import decor_appart as AP
    P = AP.appart(s.sc, None, True); AP.lumiere(s.sc); PK, HK, PP, HP, HT = (-1.95, 2.30, 0), (-1.20, .75, 0), (3.02, 1.60, 0), (2.36, 1.56, 0), P['table'][2]
    G = CM.gamelle((.40, 1.18, .765), .12, 1.15); [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=f)) for o in G for f, h in ((1, False), (F(R['i2']), True))]
    s.cartes(JS, {'pere': PK, 'hero': HK}); s.placer('pere', [(0, PK), (R['e1'], PP)]); s.placer('hero', [(0, HK), (R['e1'], HP), (R['h1'], (2.95, 1.95, 0)), (R['i2'], HT)])
    hors('pere', ('d1', 'f1'), ('g1', 'h1')); hors('hero', ('d1', 'e2'), ('f1', 'g1'), ('g2', 'h2'), ('i2', 'i3'))
    S('d1', (-1.62, -1.15, 1.56), (-1.66, -.85, 1.56), (-1.70, 1.6, 1.46), lens=26, fstop=8)
    S('e1', (2.74, -1.15, 1.52), (2.74, -.98, 1.52), (2.74, 1.60, 1.36), lens=26, fstop=8)
    pres('e2', 'pere', PP, -.12, 1.55, 1.38, .04)
    pres('f1', 'hero', HP, .12, 1.50, 1.34, .0); pres('f2', 'hero', HP, .0, 1.72, 1.55, .02, vx=.10)
    pres('g1', 'pere', PP, -.10, 1.50, 1.36, .04)
    S('g2', (2.74, -1.02, 1.50), (2.74, -.88, 1.50), (2.74, 1.60, 1.38), lens=26, fstop=8)
    S('h1', (2.95, -.45, 1.50), (2.95, -.05, 1.46), (2.95, 1.95, 1.34), lens=26, fstop=8)
    S('i1', (.30, .22, 1.18), (.36, .42, 1.08), (.40, 1.18, .86), lens=26, fstop=8)
    pres('i2', 'hero', HT, -.10, 1.62, 1.45, -.10)
    X = CH(); X.poser('pere', [(0, '2'), *roule(R['d1'] + .12, w(4, 'quarante') + .20, 2, 40)], haut=70, fois=MOT, plages=[(R['d1'], R['e1'])], pulse=[(w(4, 'quarante') + .2, R['e1'])])
    VISE = {'pere': [[0, (-3.2, 2.2, 1.0)], [R['e1'], 'hero']], 'hero': [[0, (-.6, -1.0, 1.0)], [R['e1'], 'pere'], [R['h1'], (2.0, .5, 1.1)], [R['i2'], (.9, .5, 1.3)]]}

if s.dec == 'B':
    P = CM.rue(s.sc); CM.lumiere(s.sc); PV, PA, HG, PD, HD, HC = P['volant'], P['passager'], (-.52, .55, 0), (.44, .62, 0), (-.44, .58, 0), (-.10, .45, 0); ZC = F0 + PV[2]
    s.cartes(JS, {'pere': PV, 'hero': HG, 'petit': (PA[0], PA[1], PA[2] + .42)}); co('petit').scale = (.66,) * 3; n = F(R['j1']) - F(R['i3']); course = [(R['i3'] + i / FPS, (-1.55 + 1.15 * i / n, .35, 0)) for i in range(n)]
    s.placer('pere', [(0, PV), (R['h2'], (.10, .70, 0)), (R['i3'], PV), (R['k2'], PD), (R['n1'], PV)]); s.placer('hero', [(0, HG), *course, (R['j1'], HC), (R['k2'], HD), (R['m3'], HC), (R['n1'], (-.40, .10, 0)), (R['v1'], PA)])
    hors('pere', ('a0', 'a2'), ('a3', 'b1'), ('h2', 'i1'), ('i3', 'j1'), ('k2', 'l4'), ('l5', 'm1'), ('n1', 'v3'), ('z', None)); hors('hero', ('a2', 'a3'), ('i3', 'j2'), ('j6', 'l1'), ('l3', 'l4'), ('m3', 'm4'), ('n1', 'n2'), ('v1', 'v3')); hors('petit', ('l4', 'l5'))
    S('a0', (.40, -.50, 2.04), (.42, -.25, 2.04), (.46, 2.4, 2.02), lens=26, fstop=8)
    pres('a1', 'pere', PV, -.08, 2.20, 2.00, .10, z=ZC, lens=34)
    pres('a2', 'hero', HG, .20, 1.62, 1.46, .0, vx=.13)
    pres('a3', 'pere', PV, .06, 1.95, 1.80, .02, z=ZC, lens=36)
    S('a4', (.30, -.70, 1.98), (.38, -.45, 1.98), (.44, 2.4, 2.02), lens=26, fstop=8)
    pres('h2', 'pere', (.10, .70, 0), .08, 1.95, 1.72, .24)
    S('i3', (-.10, -2.35, 1.60), (.0, -2.05, 1.60), (.0, 1.6, 1.52), lens=26, fstop=8)
    pres('j1', 'hero', HC, .24, 1.62, 1.45, .02, vx=.14)
    pres('j6', 'hero', HC, .10, 1.55, 1.42, .0, vx=.15)
    pres('k1', 'hero', HC, .22, 1.66, 1.52, -.02, vx=.15)
    S('k2', (.0, -1.75, 1.54), (.0, -1.60, 1.54), (.0, .60, 1.46), lens=26, fstop=8)
    pres('l1', 'pere', PD, -.10, 1.95, 1.80, .24)
    pres('l2', 'pere', PD, .08, 1.46, 1.30, .02)
    S('l3', (.0, -1.55, 1.54), (.0, -1.40, 1.56), (.0, .60, 1.52), lens=26, fstop=8)
    S('l4', (-.30, .55, 2.00), (-.42, .85, 2.00), (-.50, 2.9, 1.86), lens=28, fstop=8)
    pres('l5', 'pere', PD, -.08, 1.50, 1.36, .02)
    pres('m3', 'hero', HC, .10, 1.55, 1.38, -.02)
    S('n1', (-.05, -1.75, 1.72), (-.05, -1.55, 1.72), (.0, 1.4, 1.72), lens=26, fstop=8)
    pres('n2', 'pere', PV, -.10, 2.10, 1.92, .02, z=ZC, lens=32)
    S('p1', (.34, -.75, 2.00), (.40, -.45, 2.00), (.45, 2.4, 2.02), lens=26, fstop=8)
    pres('p2', 'pere', PV, .06, 2.05, 1.85, .10, z=ZC, lens=32)
    S('v1', (.0, -.75, 1.98), (.0, -.60, 1.98), (.0, 2.6, 1.86), lens=26, fstop=8)
    S('v2', (.0, -.30, 1.94), (.0, -.12, 1.92), (.0, 2.6, 1.82), lens=26, fstop=8)
    S('z', (.40, -.50, 2.04), (.40, -.42, 2.04), (.46, 2.4, 2.02), lens=26, fstop=8)
    X = CH(.42); u = w(8, 'et') - .04; X.poser('pere', [(0, '40'), (u, '41')], haut=70, fois=MOT, plages=[(0, R['a2']), (R['a4'], R['b1']), (R['h2'], R['i1']), (R['i3'], R['j1']), (R['l1'], R['l2']), (R['p1'], R['v1']), (R['z'], D)], pulse=[(0, FIN['a1']), (u, R['i1']), (R['p1'], R['v1']), (R['z'], D)])
    VISE = {'pere': [[0, (-.3, .4, 1.5)], [R['h2'], (-.8, -.6, 1.0)], [R['i3'], (.2, .8, 1.5)], [R['k2'], 'hero'], [R['n1'], (-.4, .2, 1.4)], [R['v1'], 'hero'], [R['z'], (-.3, .4, 1.5)]],
            'petit': [[0, (.6, .2, 1.9)]], 'hero': [[0, (.7, -.3, 1.9)], [R['i3'], 'marche'], [R['j1'], (.6, -.4, 2.0)], [R['k2'], 'pere'], [R['m3'], (.5, -.4, 1.1)], [R['n1'], (.6, -.6, 1.6)], [R['v1'], 'pere']]}

if s.dec == 'T':
    P = CM.tableau_de_bord(s.sc); CM.FAC.lumiere(s.sc)
    S('j2', (-.62, .72, 1.10), (-.40, .76, 1.04), (-.52, 1.54, 1.06), (-.36, 1.54, .98), lens=26, fstop=11)
    S('j3', (.36, .82, 1.12), (.66, .76, 1.02), (.44, 1.54, 1.08), (.66, 1.54, .98), lens=26, fstop=11)
    S('j4', (.02, .70, 1.14), (.0, .82, 1.13), P['anniv'], lens=26, fstop=11)
    S('j5', (-.10, 1.08, 1.20), (.04, 1.06, 1.04), (-.05, 1.535, 1.14), (.04, 1.535, .99), lens=26, fstop=11)
    VISE = {}

if s.dec == 'N':
    import decor_chambre as DC
    P = DC.chambre(s.sc, 'jour', cabane_=False, porte_ouverte=False, mur='#9ed8f0', raie='#b4e4f6', affiches=((('BIENVENUE', 'BÉBÉ'), '#ffc62e', '#2b2470'), (('DODO', 'LAPIN'), '#ff9ec0', '#ffffff')), places=((-.80, 1.66, -.05), (.86, 1.66, .05))); DC.lumiere(s.sc, 'jour'); PN = (.0, 1.0, 0)
    s.cartes(JS, {'pere': PN})
    pres('b1', 'pere', PN, .08, 2.05, 1.85, .20); pres('b2', 'pere', PN, -.10, 1.75, 1.60, -.04); pres('b3', 'pere', PN, .10, 1.60, 1.42, -.04)
    X = CH(); X.poser('pere', [(0, '1')], haut=70, fois=MOT, plages=[(R['b1'], R['b2'])]); VISE = {'pere': [[0, (.5, -.4, 1.0)], [R['b2'], (-.5, -.8, 1.4)]]}

if s.dec == 'K':
    import decor_classe as CL
    P = CL.classe(s.sc); CL.lumiere(s.sc); PQ, HQ = (.40, -1.55, 0), (-.34, -1.42, 0)
    s.cartes(JS, {'pere': PQ, 'hero': HQ}); co('hero').scale = (.66,) * 3; hors('hero', ('c1', 'c2'))
    S('c1', (.04, 1.35, 1.36), (.04, 1.15, 1.36), (.04, -1.3, 1.30), lens=26, fstop=8)
    pres('c2', 'pere', PQ, .08, 1.95, 1.76, .24, sens=-1)
    X = CH(); X.poser('pere', [(0, '1'), (w(3, 'deux') - .06, '2')], haut=70, fois=MOT, plages=[(R['c1'], R['d1'])]); VISE = {'pere': [[0, 'hero']], 'hero': [[0, (.2, 1.4, 1.2)]]}

if s.dec == 'E':
    import decor_fete as FE
    P = FE.salle(s.sc, 'SPECTACLE DE MAGIE', 'bal', FPS, D); FE.lumiere(s.sc); PB, TG = (-.42, 1.55, 0), (.46, 1.30, 0); CM.boite_magique(PB, .86, 1.0)
    s.cartes(JS, {'theo': TG, 'hero': PB}); hors('hero', ('v3', 'z'))
    pres('m1', 'theo', TG, .10, 1.75, 1.55, .10)
    S('m2', (.0, -1.55, 1.60), (.0, -1.38, 1.60), (.0, 1.5, 1.52), lens=26, fstop=8)
    pres('m4', 'theo', TG, .14, 1.80, 1.58, .10)
    S('v3', (.0, -1.25, 1.58), (.0, -1.10, 1.58), (.0, 1.5, 1.42), lens=26, fstop=8)
    S('v4', (.0, -1.05, 1.54), (.0, -.86, 1.52), (.0, 1.5, 1.38), lens=26, fstop=8)
    VISE = {'theo': [[0, (-.6, -.4, 1.4)], [R['v3'], 'hero']], 'hero': [[0, 'theo']]}

s.rendre(VISE, X)
