# Short « Et si tu connaissais la DERNIÈRE phrase que chacun te dira ? » (9:16) : M = l'entrée de Mamie, R = la rue en pente, P = ton placard.
# L'idée se voit sans le son : une étiquette rouge « DERNIÈRE PHRASE » flotte au-dessus de Mamie, et Mamie est en train de la dire.
# Usage : FR=1,2,… python 3_scene.py M|R|P <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_mamie as DM
import decor_porte as PO
from chiffres_toi import ROUGE, VERT, Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/der'); S, co = s.plan, s.co; JS = f'/tmp/der/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
def duo(n, d0, d1, x=0., z=1.52, vz=1.50, lens=26, dx=0.): S(n, (x + dx, -d0, z), (x + dx, -d1, z), (x, 1.5, vz), lens=lens, fstop=8)
ETIQ = lambda av=.3: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/der/ch_{s.dec}', couleur=lambda n: ROUGE, avance=av, bandeau='DERNIÈRE PHRASE', encre='#e0142c')
X = None

if s.dec == 'M':
    P = DM.entree(s.sc, FPS, [(0, 'hiver'), (R['e2'], 'automne'), (R['e3'], 'hiver'), (R['i1'], 'hiver'), (R['i2'], 'ete'), (R['i3'], 'automne'), (R['j1'], 'hiver')]); DM.lumiere(s.sc)
    DM.nuit(P, FPS, [(0, False), (R['m2'], True), (R['n1'], False)]); DM.heures(P, FPS, [(0, 18, 10), (R['i2'], 17, 30), (R['i3'], 18, 40), (R['j1'], 19, 15), (R['m2'], 3, 20), (R['n1'], 19, 20), (R['v3'], 19, 25)])
    ferme = lambda a, b: [(R[a] - 1 / FPS, 0), (R[a], 86), (R[b] - .17, 84), (R[b] - .03, 0)]
    PO.ouvrir(P, FPS, [(0, 0), *ferme('h2', 'h3'), (R['h3'], 0), *ferme('i2', 'i3'), *ferme('i3', 'j1'), (R['j1'], 0), *ferme('v3', 'v4'), (R['v4'], 0)])
    MA, HE = (.34, 1.30, 0), (-.34, 1.42, 0); MF = (.60, 1.55, 0)   # face à face ; Mamie devant, toi qui files par la porte
    s.cartes(JS, {'mamie': MA, 'hero': HE, 'jaune': HE, 'bleu': HE})
    def file(a, b): n = F(R[b]) - F(R[a]); return [(R[a] + i / FPS, (-.16 + .10 * i / n, 2.45 + 1.6 * i / n, 0)) for i in range(n)]
    s.placer('mamie', [(0, MA), (R['h2'], MF), (R['h3'], (.0, 1.75, 0)), (R['i1'], MF), (R['j1'], (.36, 1.02, 0)), (R['j3'], MA), (R['v3'], MF), (R['z'], MA)])
    s.placer('hero', [(0, HE), *file('h2', 'h3'), (R['h3'], HE), *file('i2', 'i3'), (R['i3'], HE)]); s.placer('jaune', [(0, HE), *file('v3', 'v4'), (R['v4'], HE)]); s.placer('bleu', [(0, HE), *file('i3', 'j1')])
    hors('mamie', ('a0', 'a2'), ('a3', 'a4'), ('d1', 'f1'), ('f2', 'f3'), ('g1', 'k2'), ('l1', 'l2'), ('n1', None)); hors('hero', ('a0', 'a1'), ('a2', 'a3'), ('d1', 'e2'), ('f1', 'f2'), ('f3', 'h3'), ('i2', 'i3'), ('j1', 'j3'))
    hors('jaune', ('e2', 'e3'), ('k2', 'l1'), ('m1', 'm2'), ('n1', 'n2'), ('n3', 'o1'), ('o2', 'v4'), ('z', None)); hors('bleu', ('e3', 'f1'), ('i3', 'j1'))
    duo('a0', 1.25, 1.10, .10, vz=1.62); pres('a1', 'mamie', MA, .06, 1.95, 1.80, .26); pres('a2', 'hero', HE, .10, 1.50, 1.36, .02); pres('a3', 'mamie', MA, -.06, 1.80, 1.62, .24)
    duo('d1', 1.20, 1.05, .10, vz=1.62); duo('d2', .72, .60, .04, vz=1.52); duo('d3', .44, .30, .03, vz=1.56)
    for n in ('e1', 'e2', 'e3'): duo(n, .55, .50, .02, vz=1.40, dx=.10)
    pres('f1', 'hero', HE, .10, 1.52, 1.36, .0); pres('f2', 'mamie', MA, .05, 1.90, 1.66, .28); pres('f3', 'hero', HE, -.08, 1.48, 1.26, .0)
    duo('g1', .72, .50, .04, vz=1.52); duo('h1', .62, .55, -.04, vz=1.46); S('h2', (.12, -.72, 1.52), (.12, -.60, 1.52), (.14, 3.0, 1.38), lens=26, fstop=9); pres('h3', 'mamie', (.0, 1.75, 0), .0, 2.05, 1.95, .14)
    pres('i1', 'mamie', MF, .08, 1.85, 1.70, .22)
    sortie = lambda n: S(n, (.12, -.72, 1.52), (.12, -.64, 1.52), (.14, 3.0, 1.38), lens=26, fstop=9); sortie('i2'); sortie('i3')
    duo('j1', .95, .80, .04, vz=1.46); duo('j2', .62, .50, .02, vz=1.36); pres('j3', 'mamie', MA, .06, 1.72, 1.56, .10)
    pres('k1', 'mamie', MA, -.08, 1.52, 1.36, .02); pres('k2', 'jaune', HE, .10, 1.52, 1.34, .0); S('l1', (.50, -.42, 1.50), (.62, -.30, 1.48), (.66, 2.0, 1.36), lens=26, fstop=9)
    S('l2', (1.28, .62, 1.32), (1.52, 1.00, 1.16), (1.50, 2.5, 1.04), (1.62, 2.45, .92), lens=26, fstop=9); pres('m1', 'jaune', HE, .06, 1.52, 1.28, .0)
    S('m2', (1.06, .20, 1.46), (1.10, .34, 1.44), (1.42, 2.7, 1.20), lens=24, fstop=11); S('m3', (1.66, 1.38, 1.14), (1.70, 1.52, 1.10), (1.80, 2.35, .88), lens=28, fstop=9)
    duo('n1', .72, .62, .04, vz=1.46); pres('n2', 'mamie', MA, .06, 1.62, 1.50, .06); duo('n3', .62, .42, .02, vz=1.56)
    pres('o1', 'mamie', MA, -.10, 1.62, 1.50, .06); duo('o2', .82, .62, .0, vz=1.54); duo('v1', .62, .50, .02, vz=1.54); sortie('v3'); pres('v4', 'mamie', MF, .06, 1.70, 1.60, .22); duo('z', .62, .58, .02, vz=1.54)
    A = ["Rappelle-moi|quand t'es arrivé !", "§Rappelle-moi|quand t'es arrivé !", "Rappelle-moi|§quand t'es arrivé !", "Rappelle-moi|quand §t'es arrivé !", "Rappelle-moi|quand t'es §arrivé !"]; p = [a.replace('§', '¤') for a in A]
    X = ETIQ(); d1, r4 = R['d1'] + .30, w(4, 'quand')
    X.poser('mamie', [(0, A[0]), (R['d1'], A[1]), (d1, A[2]), (d1 + .22, A[3]), (d1 + .42, A[4]), (d1 + .58, A[0]), (R['g1'], p[1]), (T[7] + .10, p[2]), (w(7, 'quand'), p[3]), (R['h2'], p[1]), (R['i1'], p[1]), (R['n3'], p[1]), (w(15, 'Rappelle') + .10, p[2]), (R['v1'], p[2]), (w(17, 'laisses'), p[3]), (w(17, 'laisses') + .16, A[0]), (R['v4'], p[1]), (R['z'], p[2])], haut=70, fois='secret', taille=1.75,
            plages=[(0, R['a2']), (R['a3'], R['a4']), (R['d1'], R['e1']), (R['f2'], R['f3']), (R['g1'], R['h2']), (R['h3'], R['i2']), (R['n3'], R['o1']), (R['o2'], R['v3']), (R['v4'], D)], pulse=[(0, R['a1']), (R['f2'], R['f3']), (R['h1'], R['h2'])])
    Y = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/der/ch_ans', couleur=lambda n: VERT, avance=.3); Y.poser('mamie', [(0, '1'), (R['i3'], '2')], haut=70, fois='ans', taille=1.5, plages=[(R['i2'], R['j1'])]); Y.installer()
    VISE = {'mamie': [[0, 'hero'], [R['h2'], (.1, -1.2, 1.3)], [R['h3'], (-.3, .0, 1.3)], [R['i1'], (.1, -1.0, 1.4)], [R['j1'], 'hero'], [R['l1'], (1.7, 1.0, 1.0)], [R['n1'], 'hero'], [R['v3'], (.0, -1.0, 1.3)], [R['z'], 'hero']],
            'hero': [[0, 'mamie'], [R['h2'], (.6, 5.5, 1.3)], [R['h3'], 'mamie'], [R['i2'], (.6, 5.5, 1.3)], [R['i3'], 'mamie']], 'jaune': [[0, 'mamie'], [R['m1'], (.8, .0, 1.1)], [R['n1'], 'mamie'], [R['o2'], (.05, -1.4, 1.5)], [R['v1'], 'mamie'], [R['v3'], (.6, 5.5, 1.3)], [R['v4'], 'mamie']], 'bleu': [[0, 'mamie'], [R['i3'], (.6, 5.5, 1.3)]]}

if s.dec == 'R':
    P = DM.pente(s.sc); DM.lumiere(s.sc, 'pente'); V = DM.velo((.42, 1.10, 0), 0, 1.35); TH, HG = (.40, 1.42, 0), (-.62, 1.20, 0)
    s.cartes(JS, {'theo': TH, 'hero': HG}); hors('hero', ('b3', 'c1b')); hors('theo', ('a4', 'b3'), ('c1', 'c1b'))
    pres('a4', 'theo', TH, .10, 2.35, 2.20, .16); pres('b1', 'theo', TH, -.06, 2.15, 2.0, .20); pres('b2', 'theo', TH, .04, 1.95, 1.75, .22); pres('b3', 'hero', HG, .10, 1.55, 1.38, .02)
    S('c1', (-.06, -1.10, 1.62), (-.06, -.90, 1.62), (-.05, 1.6, 1.52), lens=26, fstop=8); S('c1b', (-.55, 1.2, 1.75), (-.45, 2.1, 1.30), (0, 9, -1.4), (0, 9, -1.9), lens=24, fstop=11)
    A = ["§Regarde,|sans les mains !", "Regarde,|§sans les mains !", "Regarde,|sans §les mains !", "Regarde,|sans les §mains !", "Regarde,|sans les mains !"]; q = w(1, 'sans'); X = ETIQ(.42)
    X.poser('theo', [(0, A[0]), (T[1] + .06, A[1]), (q, A[2]), (w(1, 'les'), A[3]), (w(1, 'mains'), A[4])], haut=70, fois='secret', taille=1.6)
    VISE = {'theo': [[0, (-.5, -.6, 1.4)], [R['c1'], 'hero']], 'hero': [[0, 'theo'], [R['b3'], (.5, .2, 2.0)], [R['c1'], (.5, .4, 1.9)]]}

if s.dec == 'P':
    P = DM.placard(s.sc); DM.lumiere(s.sc, 'placard'); HP = (-.46, 1.20, 0)
    s.cartes(JS, {'hero': HP}); hors('hero', ('c2', 'c3'), ('c4', 'd1'))
    S('c2', (.05, -1.10, 1.52), (.05, -.92, 1.50), (.05, 2.0, 1.22), lens=26, fstop=9); S('c3', (-.10, .55, 1.06), (.0, .80, .96), (.10, 2.3, .66), lens=26, fstop=9); pres('c4', 'hero', HP, .12, 1.55, 1.42, .0, vx=.12)
    VISE = {'hero': [[0, (.6, .2, 1.3)], [R['c4'], (.2, -1.0, 1.4)]]}

s.rendre(VISE, X)
