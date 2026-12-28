# Short « Et si tu n'avais que CENT mots par jour ? » (9:16) : C = campus, F = fast-food, G = place de la gare (l'hôpital et la gare dans la même image), Q = quai, H = chambre de Papa.
# L'idée se voit sans le son : « 100 mots » en rouge au-dessus de ta tête, tes deux mains sur la bouche ; il baisse d'un à chaque mot que tu dis.
# Usage : FR=1,2,… python 3_scene.py C|F|G|Q|H <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, decompte, w
import cartes_toi
from chiffres_toi import ROUGE, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/mot'); S, co = s.plan, s.co; JS = f'/tmp/mot/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
def compteur(cles, **k):
    X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/mot/ch', couleur=lambda n: ROUGE, avance=.3); X.poser('hero', cles, haut=70, fois='mots', taille=k.pop('taille', 1.5), **k); return X
X = None

if s.dec == 'C':
    import decor_fac as FAC
    FAC.campus(s.sc, FPS, D, devant=.35); FAC.lumiere(s.sc, 'soir'); s.cacher([o for o in s.sc.objects if o.name.startswith('fac_nom')], [(0, D)]); HE, TH = (-.46, 1.35, 0), (.50, 1.42, 0); s.cartes(JS, {'hero': HE, 'theo': TH}); hors('hero', ('a0', 'b3'), ('c1', None)); hors('theo', ('a2', 'b2'), ('b3', 'c1'))
    pres('a0', 'hero', HE, .06, 2.05, 1.70, .29); S('a2', (.02, -1.55, 1.60), (.02, -1.38, 1.60), (.02, 2, 1.66), lens=26, fstop=8)
    S('b1', (.10, -1.30, 1.60), (.10, -1.15, 1.60), (.04, 2, 1.62), lens=26, fstop=8); pres('b2', 'hero', HE, .10, 1.95, 1.82, .26); pres('b3', 'theo', TH, -.08, 1.60, 1.45, .06)
    pres('c1', 'hero', HE, .04, 1.90, 1.75, .28); pres('c2', 'hero', HE, -.10, 1.80, 1.62, .28); pres('i_m', 'hero', HE, .0, 1.9, 1.8, .2)
    X = compteur([(0, '100'), *decompte(1, 100)], pulse=[(0, .6), (R['c1'], R['c1'] + .6)]); VISE = {'hero': [[0, (.0, -1.2, 1.4)], [R['a2'], 'theo'], [R['c1'], (.1, .2, 2.4)], [R['c2'], (.1, -1.2, 1.3)]], 'theo': [[0, 'hero']]}

if s.dec == 'F':
    import decor_fastfood as FF
    P = FF.resto(s.sc); FF.lumiere(s.sc); FF.tirer(P, FPS, R['e1'], R['f1']); HE, TH = (-.50, 1.24, -.26), (.56, 1.24, -.26); s.cartes(JS, {'hero': HE, 'theo': TH}); hors('hero', ('d1', None)); hors('theo', ('d1', None))
    S('d1', (.04, -1.05, 1.42), (.0, -.92, 1.42), (.0, 1.6, 1.42), lens=26, fstop=8); S('d2', (.20, -.72, 1.40), (.16, -.60, 1.40), (.06, 1.6, 1.38), lens=26, fstop=8); S('e1', (.03, -.92, 1.40), (.03, -.80, 1.38), (.03, 1.4, 1.30), lens=26, fstop=9)
    S('e3', (-.04, -.95, 1.42), (-.04, -.82, 1.42), (-.02, 1.6, 1.44), lens=26, fstop=8)
    q, u = w(3, 'trente'), w(4, 'quarante'); X = compteur([(0, '91'), *roule(q - .1, q + .42, 91, 61, pas=.05), *roule(u - .1, u + .50, 61, 21, pas=.05)], taille=1.25, pulse=[(u + .5, R['f1'])], plages=[(0, D)]); VISE = {'hero': [[0, 'theo']], 'theo': [[0, (-.1, -1.0, 1.0)], [R['e1'], 'hero']]}

if s.dec == 'G':
    import decor_quai as QU
    import decor_rue_gare as RG
    P = RG.place(s.sc, FPS, D, heure='19:30', panneau=False); RG.lumiere(s.sc); s.cacher(P['enseigne'], [(R['f1'], R['h1']), (R['i1'], R['i2'])]); s.cacher(P['gare_nom'], [(R['f1'], D)]); HE, LE, DA = (-.42, 1.35, 0), (.44, 1.38, 0), (.52, 1.35, 0); HI = (.34, 1.35, 0); DI = (-.62, 1.42, 0)
    V = QU.valise((.86, 1.22, 0), '#8a5ad0', .3); [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=F(t))) for t, h in ((0, False), (R['h1'], True)) for o in V.children]
    s.cartes(JS, {'hero': HE, 'lea': LE, 'dame': DA}); s.placer('hero', [(0, HE), (R['h1'], HI)]); s.placer('dame', [(0, DI)]); hors('hero', ('f1', 'f2'), ('g1', 'h1'), ('h2', None)); hors('lea', ('f1', 'g1')); hors('dame', ('h1', 'i1'), ('i2', 'i3'), ('i4', None))
    S('f1', (.16, -1.45, 1.55), (.16, -1.28, 1.55), (.28, 2, 1.58), lens=25, fstop=9); pres('f2', 'lea', LE, -.10, 1.60, 1.42, .06); pres('g1', 'hero', HE, .06, 1.95, 1.80, .28)
    pres('h1', 'dame', DI, .20, 2.05, 1.88, .0, vx=.17); S('h2', (-.10, -1.35, 1.58), (-.10, -1.20, 1.58), (-.12, 2, 1.62), lens=26, fstop=9)
    pres('i1', 'hero', HI, -.08, 1.95, 1.82, .28); S('i2', (.05, -1.30, 1.64), (.0, -1.12, 1.64), (-.20, 2, 1.72), lens=25, fstop=11); S('i3', (.36, -.72, 1.62), (.30, -.60, 1.62), (-.10, 2.2, 1.78), lens=24, fstop=11); S('i4', (-.10, -1.20, 1.58), (-.10, -1.05, 1.58), (-.12, 2, 1.62), lens=26, fstop=9)
    X = compteur([(0, '21'), *decompte(6, 21), *decompte(8, 18)], pulse=[(R['i4'], D)]); VISE = {'hero': [[0, 'lea'], [R['h1'], 'dame'], [R['i1'], (.1, -.6, 1.9)], [w(8, 'droit'), (-3.0, 5, 1.6)], [R['i4'], (.3, -.2, 2.3)]], 'lea': [[0, 'hero']], 'dame': [[0, (.2, -.6, 1.0)], [R['h2'], 'hero']]}

if s.dec == 'Q':
    import decor_quai as QU
    P = QU.quai(s.sc, 'soir', dest='LYON', heure='20:00', panneau_x=.30); QU.lumiere(s.sc, 'soir'); QU.portes(P, FPS, [(0, 1), (R['n1'] + .1, .55), (R['o1'], .55)])
    V = QU.valise((1.30, 2.02, 0), '#8a5ad0', .3); LE, HE = P['porte'], (.02, 1.05, 0); s.cartes(JS, {'hero': HE, 'lea': LE}); hors('hero', ('j1', 'k1'), ('k2', 'm1'), ('n1', 'n2'), ('o1', 'o2'), ('z', None)); hors('lea', ('j1', None))
    pres('j1', 'hero', HE, .05, 1.90, 1.70, .30, vx=.10); pres('k1', 'lea', LE, -.10, 2.10, 1.90, .10, z=1.62); S('k2', (.38, -1.45, 1.60), (.40, -1.28, 1.60), (.48, 2, 1.66), lens=26, fstop=11); pres('k3', 'hero', HE, .24, 1.85, 1.75, .28, vx=.22)
    pres('l1', 'hero', HE, .22, 1.85, 1.72, .28, vx=.20); pres('i_p', 'hero', HE, .0, 1.9, 1.8, .2); S('n1', (.38, -1.60, 1.60), (.38, -1.50, 1.60), (.48, 2, 1.70), lens=26, fstop=11)
    pres('o1', 'hero', HE, .22, 1.85, 1.70, .28, vx=.20); pres('o2', 'lea', LE, .06, 1.80, 1.62, .04, z=1.62); pres('v3', 'lea', LE, -.06, 1.95, 1.80, -.06, z=1.60); S('z', (.40, -1.42, 1.60), (.40, -1.38, 1.60), (.48, 2, 1.54), lens=26, fstop=11)
    X = compteur([(0, '3')], pulse=[(R['j1'], R['k1']), (R['k3'], R['l1']), (R['z'], D)]); VISE = {'hero': [[0, (.1, -.4, 1.9)], [R['k2'], 'lea'], [R['k3'], (.3, -.8, 1.5)], [R['l1'], (.1, -.8, 1.0)], [R['n1'], 'lea'], [R['o1'], (.1, -1.2, 1.45)], [R['z'], 'lea']], 'lea': [[0, 'hero']]}

if s.dec == 'H':
    import decor_hopital as HO
    P = HO.chambre(s.sc, 'soir', horloge='19:55', mot=('OPÉRATION', '20 H 00')); HO.lumiere(s.sc, 'soir'); PA, SO = (.0, 2.27, .02), (.80, 1.05, 0); s.cartes(JS, {'papa': PA, 'soin': SO}); hors('papa', ('m1', None)); hors('soin', ('n2', 'n3'), ('v1', 'v3'))
    S('m1', (.0, -.62, 1.62), (.0, -.42, 1.62), (.0, 2.5, 1.56), lens=26, fstop=9); pres('m2', 'papa', PA, .08, 1.60, 1.42, .0, z=1.46); S('m3', (-1.0, .55, 1.62), (-.90, .70, 1.62), (.10, 2.5, 1.44), lens=26, focus=co('papa'), fstop=9)
    S('n2', (.40, -.75, 1.55), (.38, -.60, 1.55), (.36, 2.2, 1.46), lens=26, fstop=9); pres('n3', 'papa', PA, .06, 1.50, 1.36, .0, z=1.46); pres('o3', 'papa', PA, -.08, 1.45, 1.30, .0, z=1.46); S('v1', (.36, -.75, 1.58), (.34, -.60, 1.58), (.34, 2.2, 1.42), lens=26, fstop=9)
    VISE = {'papa': [[0, (.3, .2, 1.5)], [R['n2'], 'soin'], [R['o3'], (.1, .2, 1.6)], [R['v1'], 'soin']], 'soin': [[0, 'papa']]}

s.rendre(VISE, X)
