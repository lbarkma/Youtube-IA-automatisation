# Short « Et si ton PÈRE t'appelait pour te dire de ne PAS lui ouvrir ? » (9:16) : un seul décor, l'entrée ; la porte vitrée à gauche, l'escalier noir à droite, toi au milieu.
# L'idée se voit sans le son : ton téléphone sonne « PAPA », et Papa te fait coucou derrière la vitre.
# Usage : FR=1,2,… python 3_scene.py M <sortie>   (essais : PLAN=a1,e1:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import CLIC, D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_entree_vitree as EV
from scene_main import Scene
s = Scene(temps, '/tmp/ouv'); S, co = s.plan, s.co; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0
P = EV.entree(s.sc); EV.lumiere(s.sc); EV.pluie(P, FPS, D); EV.lumieres(P, FPS, [(0, True), (CLIC, False)])
EV.haut(P, FPS, [(0, 6), (R['o1'] + .06, 6), (R['o1'] + .75, 42)]); EV.poignee(P, FPS, [(R['a3'], R['i_b']), (R['p1'] + .1, R['p3'])])
PP, PN, HG, HM = (0, 4.24, 0), (0, 4.86, 0), (.80, 1.50, 0), (.78, 2.30, 0)   # Papa contre la vitre / plus loin sous l'auvent ; toi devant l'objectif / toi entre la porte et l'escalier
s.cartes('/tmp/ouv/p_M.json', {'papa': PP, 'hero': HG})
PH = (-.42, 4.24, 0)   # hors champ quand la poignée bouge
s.placer('papa', [(0, PP), (R['a3'], PH), (R['i_b'], PP), (R['n1'], PN), (R['o1'], PP), (R['p2'], PH), (R['p3'], PP)]); s.placer('hero', [(0, HG), (R['f3'], HM), (R['g2'], HG), (R['j1'], HM), (R['j2'], HG), (R['p3'], HM), (R['q1'], HG), (R['z'], HM)])
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
hors('hero', ('a2', 'a3'), ('e1', 'f1'), ('f3', 'g1'), ('g2', 'i1'), ('j1', 'k2'), ('m2', 'n1'), ('p3', 'q2'), ('z', None))
def vitre(n, d0, d1, x=0., dz=0., z=F0, lens=28, p=PP): S(n, (x, p[1] - d0, z + .04), (x * .8, p[1] - d1, z + .04), (p[0], p[1], z + dz), lens=lens, focus=co('papa'), fstop=8)   # Papa vu à travers la vitre
def toi(n, d0, d1, x=.44, vx=.62, z=1.46, vz=1.42, lens=28): S(n, (x, 1.5 - d0, z), (x, 1.5 - d1, z), (vx, 1.5, vz), lens=lens, focus=co('hero'), fstop=11)   # toi devant, la porte et Papa derrière ton épaule
def large(n, d0, d1, x=.60, z=1.50, vz=1.44, lens=24): S(n, (x, 3.6 - d0, z), (x, 3.6 - d1, z), (x + .04, 3.6, vz), lens=lens, fstop=11)
def escalier(n, y0, y1, z0=1.25, z1=1.45, vz0=2.5, vz1=2.9, lens=24): S(n, (1.42, y0, z0), (1.45, y1, z1), (1.46, 6.2, vz0), (1.46, 6.6, vz1), lens=lens, fstop=11)
large('i_a', 3.05, 2.95, x=.0, vz=1.02); vitre('a1', 2.10, 1.75); toi('a2', 1.62, 1.50); S('a3', (.10, 2.72, 1.12), (.16, 2.84, 1.10), (.34, 3.6, 1.02), lens=30, fstop=9)
large('i_b', 3.6, 3.5); escalier('b2', 1.2, 1.7); escalier('b3', 3.1, 3.7, 1.7, 2.0, 3.3, 3.5); vitre('c1', 2.5, 2.35, x=.10); vitre('c2', 1.95, 1.80, x=-.08)
vitre('d1', 1.90, 1.72, x=.06); large('i_d', 3.0, 2.9); S('d3', (.70, 1.55, 1.62), (.52, 1.75, 1.64), (-1.1, 2.40, 1.48), (-1.1, 2.42, 1.62), lens=24, fstop=11); toi('e1', 1.55, 1.36)
escalier('f1', 2.2, 2.6, 1.5, 1.6, 2.9, 3.0); S('f2', (.80, 2.62, 1.24), (.80, 2.80, 1.22), (.80, 3.6, 1.20), lens=26, fstop=9); large('f3', 4.35, 4.15)
vitre('g1', 1.70, 1.50); toi('g2', 1.60, 1.50); toi('h1', 1.36, 1.20, x=.58, vx=.76); vitre('i1', 1.75, 1.60, x=.06); vitre('i2', 1.45, 1.22, x=-.06); large('i_c', 3.0, 2.9)
large('j1', 4.35, 4.05); toi('j2', 1.45, 1.30); escalier('j3', 1.5, 2.0); toi('k1', 1.72, 1.60, x=.48, vx=.68); S('k2', (1.16, 2.62, .80), (1.18, 2.72, .74), (1.27, 3.57, .56), lens=30, fstop=8)
vitre('l1', 1.75, 1.50, x=.06); large('i_m', 3.0, 2.9); toi('m2', 1.40, 1.26, x=.58, vx=.76)
S('n1', (.0, 3.72, 1.46), (.0, 3.76, 1.44), (.0, 4.86, 1.36), lens=22, focus=co('papa'), fstop=8); S('n2', (.05, 3.78, 1.22), (.02, 3.92, 1.12), (.0, 4.86, 1.04), lens=24, focus=co('papa'), fstop=8); S('n3', (.24, 3.72, .74), (.20, 3.82, .73), (.20, 4.86, .68), lens=44, focus=co('papa'), fstop=8)
escalier('o1', 2.6, 3.4, 1.7, 2.0, 3.1, 3.5); vitre('p1', 1.60, 1.40); S('p2', (.10, 2.72, 1.14), (.16, 2.88, 1.10), (.32, 3.6, 1.04), lens=30, fstop=9); large('p3', 4.35, 4.10)
toi('q1', 1.36, 1.22, x=.58, vx=.76); vitre('q2', 1.70, 1.52); escalier('q3', 2.0, 2.5, 1.5, 1.6, 2.8, 3.0); vitre('v1', 1.90, 1.75, x=.06, dz=-.10); escalier('v3', 1.4, 1.9, 1.3, 1.5, 2.2, 2.5); large('z', 4.30, 4.24, vz=1.34)
CAM = (.35, -.6, 1.45); VISE = {'papa': [[0, (.35, .4, 1.45)], [R['n1'], (0, 2.0, 1.45)], [R['o1'], (.35, .4, 1.45)]],
        'hero': [[0, (.1, -.4, 1.4)], [R['h1'], (-.6, .3, 1.5)], [R['j1'], (.0, 3.6, 1.5)], [R['j2'], (.1, -.4, 1.5)], [R['k1'], (-.7, .3, 1.5)], [R['m2'], (.2, -.6, 1.1)], [R['p3'], (-.4, 1.0, 1.5)], [(R['p3'] + FIN['p3']) / 2, (2.2, 1.0, 1.6)], [R['q1'], (.4, -1, 1.45)], [R['z'], (-.4, 1.0, 1.5)], [R['z'] + .4, (2.2, 1.0, 1.6)]]}
s.rendre(VISE)
