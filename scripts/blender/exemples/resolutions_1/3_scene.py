# Short du 31/12 « Et si chaque RÉSOLUTION du Nouvel An devenait OBLIGATOIRE ? » (9:16) : F = réveillon, A = amphi, S = salon de Maman.
# L'idée se voit sans le son : une étiquette « RÉSOLUTION » au-dessus de chaque tête, et la personne qui la subit.
# Usage : FR=1,2,… python 3_scene.py F|A|S <sortie>   (essais : PLAN=a0,d3:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/reso'); S, co = s.plan, s.co; JS = f'/tmp/reso/p_{s.dec}.json'; F0 = 1.42; VIOLET, ROSE = ('#8a5af0', '#3a1a8e'), ('#ff4f8a', '#8e0f4c')
COUL = lambda t: ROSE if 'VÉRITÉ' in t else VIOLET if 'NON' in t and 'DIRE' in t or t == '?' else ORANGE if 'SPORT' in t else ROUGE
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/reso/ch_{s.dec}', couleur=COUL, bandeau='RÉSOLUTION')
def lineaire(ob):
    for l in ob.animation_data.action.layers:
        for fc in l.strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def poser(X, nom, txt, plages=None, **k): X.poser(nom, [(0, txt)], haut=105, taille=.88, fois='secret', plages=plages, **k)

if s.dec == 'F':
    import decor_fete as FE
    pl = FE.salle(s.sc, 'BONNE ANNÉE !', 'nouvel_an', FPS, D, haut_titre=.34); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; TH, HE, LE = (.10, 1.75, 0), (-.68, 1.15, 0), (.76, 1.25, 0); M = .04
    s.cartes(JS, {'theo': TH, 'hero': HE, 'lea': LE, 'i1': (-1.45, 3.0, 0), 'i2': (1.40, 2.95, 0)})
    # le gâteau s'envole des mains de Théo, puis tourne autour de la boule à facettes
    av = set(bpy.data.objects); FE.gateau((0, 0, 0)); g = bpy.data.objects.new('gateau_vol', None); s.sc.collection.objects.link(g)
    for o in set(bpy.data.objects) - av - {g}: o.parent = g
    g.scale = (.95,) * 3
    for i in range(int(D * 6) + 1):
        t = i / 6; k = min(1, (t + 1.2) / 2.1); k = k * k * (3 - 2 * k); a = max(0, t - 1.5) * .9; rr = min(1, max(0, t - T[4]) / 2) * .9
        g.location = (TH[0] + rr * math.sin(a) + .05 * math.sin(3 * t), TH[1] - .28 + rr * .5 * math.cos(a), 1.72 + .70 * k + min(.45, max(0, t - T[4]) * .2) + .05 * math.sin(4 * t)); g.rotation_euler = (.16 * math.sin(3.1 * t), .16 * math.cos(2.7 * t), 1.5 * t); [g.keyframe_insert(c, frame=F(t)) for c in ('location', 'rotation_euler')]
    FE.compte(s.sc, FPS, [(T[14], '10')] + [(T[14] + (R['v1'] - T[14]) * i / 8, str(10 - i)) for i in range(1, 8)] + [(R['v2'], '3'), (R['v2'] + .5, '2'), (T[16], '1')])
    S('a0', (TH[0] - .05, TH[1] - 2.35, 1.45), (TH[0] - .04, TH[1] - 2.2, 1.50), (TH[0], TH[1], F0 + .28), (TH[0], TH[1], F0 + .42), lens=26, focus=co('theo'))
    S('h1', (M, -1.75, 1.5), (M, -1.55, 1.5), (M, 1.3, 1.62), lens=23, fstop=8)
    S('h2', (LE[0] + .15, LE[1] - 1.85, 1.42), (LE[0] + .13, LE[1] - 1.7, 1.42), (LE[0], LE[1], F0 + .18), lens=28, focus=co('lea'))
    S('h3', (HE[0] - .2, HE[1] - 1.7, 1.42), (HE[0] - .17, HE[1] - 1.55, 1.42), (HE[0], HE[1], F0 + .06), lens=29, focus=co('hero'))
    S('a1', (.05, -1.75, 1.5), (.05, -1.95, 1.55), (.04, 1.8, 1.62), (.04, 1.8, 1.78), lens=23, fstop=8)
    S('a2', (TH[0] + .18, TH[1] - 2.0, 1.72), (TH[0] + .15, TH[1] - 1.85, 1.72), (TH[0], TH[1], F0 + .32), lens=26, focus=co('theo'))
    S('b1', (TH[0] + .1, TH[1] - 2.5, 1.72), (TH[0] + .08, TH[1] - 2.3, 1.72), (TH[0], TH[1], F0 + .38), lens=25, focus=co('theo'))
    S('b2', (TH[0] - .2, TH[1] - 1.95, 1.72), (TH[0] - .17, TH[1] - 1.75, 1.72), (TH[0], TH[1], F0 + .26), lens=28, focus=co('theo'))
    S('b3', (TH[0] + .2, TH[1] - 1.85, 1.72), (TH[0] + .18, TH[1] - 1.72, 1.72), (TH[0], TH[1], F0 + .24), lens=28, focus=co('theo'))
    S('b4', (TH[0], TH[1] - 2.3, 1.72), (TH[0], TH[1] - 2.1, 1.72), (TH[0], TH[1], F0 + .36), lens=26, focus=co('theo'))
    S('e1', (.05, -1.55, 1.42), (.05, -1.4, 1.42), (.05, 1.2, 1.54), lens=24, fstop=5.6)
    S('e2', (LE[0] - .2, LE[1] - 1.85, 1.72), (LE[0] - .16, LE[1] - 1.62, 1.72), (LE[0], LE[1], F0 + .22), lens=28, focus=co('lea'))
    S('e3', (LE[0] + .2, LE[1] - 1.65, 1.72), (LE[0] + .18, LE[1] - 1.5, 1.72), (LE[0], LE[1], F0 + .22), lens=28, focus=co('lea'))
    S('e4', (HE[0] + .2, HE[1] - 1.6, 1.42), (HE[0] + .18, HE[1] - 1.48, 1.42), (HE[0], HE[1], F0 + .08), lens=30, focus=co('hero'))
    S('e5', (LE[0] - .15, LE[1] - 1.6, 1.72), (LE[0] - .13, LE[1] - 1.45, 1.72), (LE[0], LE[1], F0 + .22), lens=28, focus=co('lea'))
    S('f1', (HE[0] - .2, HE[1] - 1.9, 1.72), (HE[0] - .18, HE[1] - 1.75, 1.72), (HE[0], HE[1], F0 + .22), lens=28, focus=co('hero'))
    S('f2', (HE[0] + .15, HE[1] - 1.75, 1.72), (HE[0] + .13, HE[1] - 1.55, 1.72), (HE[0], HE[1], F0 + .24), lens=28, focus=co('hero'))
    S('f3', (TH[0] - .22, TH[1] - 1.9, 1.42), (TH[0] - .2, TH[1] - 1.78, 1.42), (TH[0], TH[1], F0 + .22), lens=28, focus=co('theo'))
    S('f4', (-.28, -1.45, 1.42), (-.28, -1.3, 1.42), (-.28, 1.4, 1.50), lens=24, fstop=5.6)
    S('f5', (HE[0] - .18, HE[1] - 1.75, 1.72), (HE[0] - .16, HE[1] - 1.65, 1.72), (HE[0], HE[1], F0 + .24), lens=28, focus=co('hero'))
    S('f6', (M, -1.75, 1.48), (M, -1.55, 1.48), (M, 1.3, 1.58), lens=23, fstop=8)
    S('i1', (0, -1.9, 1.5), (0, -1.7, 1.5), (0, 1.6, 1.68), lens=22, fstop=8)
    S('i2', (HE[0] + .22, HE[1] - 1.8, 1.72), (HE[0] + .2, HE[1] - 1.68, 1.72), (HE[0] + .05, HE[1], F0 + .24), lens=28, focus=co('hero'))
    S('i3', (.05, -1.3, 1.5), (.05, -1.15, 1.5), (.05, 1.6, 1.68), lens=22, fstop=8)
    S('v2', (HE[0] - .15, HE[1] - 1.85, 1.72), (HE[0] - .13, HE[1] - 1.75, 1.72), (HE[0], HE[1], F0 + .10), lens=27, focus=co('hero'))
    S('q1', (HE[0] + .2, HE[1] - 1.8, 1.72), (HE[0] + .18, HE[1] - 1.65, 1.72), (HE[0], HE[1], F0 + .22), lens=28, focus=co('hero'))
    S('q2', (M, -1.8, 1.48), (M, -1.45, 1.48), (M, 1.3, 1.56), lens=23, fstop=8)
    s.C.installer(); X = CH(); poser(X, 'theo', 'PLUS DE|SUCRE', [(0, R['h2']), (T[1], T[4]), (R['i1'], R['i2']), (R['i3'], R['v1']), (R['q2'], D)]); poser(X, 'lea', 'TOUJOURS|LA VÉRITÉ', [(T[8], T[10]), (T[16], D)]); poser(X, 'hero', 'NE JAMAIS|DIRE NON', [(T[10], T[16])], pulse=[(R['v2'], T[16])]); poser(X, 'hero', '?', [(T[16], D)])
    haut = (TH[0], TH[1] - .9, 2.6)
    VISE = {'theo': [[0, (TH[0] + .5, .6, 2.2)], [T[3], (TH[0] + .8, .2, 1.3)], [T[8], 'lea'], [T[11], 'hero'], [T[14], (.9, 0, 1.4)]], 'hero': [[0, 'theo'], [R['h3'], (HE[0] + .8, -.6, 1.3)], [T[8], 'lea'], [R['e4'], (HE[0] + .9, -.5, 1.3)], [T[10], (HE[0] + .8, -.7, 1.3)], [T[11], 'theo'], [R['f5'], (HE[0] + .9, -.6, 1.3)], [T[14], (HE[0] + .8, -.6, 1.4)]],
            'lea': [[0, 'theo'], [R['h2'], (LE[0] - .8, -.5, 1.3)], [T[8], 'hero'], [R['e2'], (LE[0] - .8, -.5, 1.3)], [T[10], 'hero'], [T[14], (LE[0] - .8, -.5, 1.4)]], 'i1': [[0, (-.6, 0, 1.4)]], 'i2': [[0, (.5, 0, 1.4)]]}

if s.dec == 'A':
    import decor_fac as FAC
    pl = FAC.amphi(s.sc, 'SILENCE', ('Ne plus crier', 'Respirer'), camembert='0 % calme'); FAC.lumiere(s.sc); cartes_toi.INCLINE_MAX = 14.0; PR = (.55, 4.35, .16); px, py = PR[:2]
    s.cartes(JS, {'prof': PR})
    S('c1', (px - .1, py - 2.5, 1.58), (px - .08, py - 2.2, 1.58), (px, py, 1.88), lens=25, focus=co('prof'))
    S('c2', (px + .2, py - 1.85, 1.6), (px + .18, py - 1.75, 1.6), (px, py, 1.86), lens=27, focus=co('prof'))
    S('c3', (px - .2, py - 1.7, 1.6), (px - .18, py - 1.55, 1.6), (px, py, 1.84), lens=28, focus=co('prof'))
    S('c4', (px + .1, py - 2.0, 1.58), (px + .08, py - 1.8, 1.58), (px, py, 1.86), lens=26, focus=co('prof'))
    s.C.installer(); X = CH(); poser(X, 'prof', 'NE PLUS|CRIER'); VISE = {'prof': [[0, (-.5, 1.8, 1.4)], [R['c2'], (1.2, 1.9, 1.3)], [T[5], (.1, 1.8, 1.5)]]}

if s.dec == 'S':
    import decor_salon_noel as SN
    pl = SN.salon(s.sc, FPS, D); SN.lumiere(s.sc); cartes_toi.INCLINE_MAX = 12.0; s.cartes(JS, {'mere': (0, -.1, 0)}); ob = co('mere')
    # elle court sans s'arrêter : chaque plan a sa ligne droite (devant la table, puis derrière), les coupes cachent les virages
    COURSE = {'d1': (-1.7, 1.2, -.10), 'd2': (1.5, -1.5, -.10), 'd3': (-1.9, 1.7, -.10), 'd4': (1.6, -.4, 1.95), 'g1': (-.8, .6, 1.95), 'g2': (1.1, -.9, -.10), 'v1': (-1.5, 1.4, -.10)}; VISE = {'mere': []}
    for n, (x0, x1, y) in COURSE.items():
        for t, x in ((R[n], x0), (FIN[n] - 1 / FPS, x1)): ob.location = (x, y, 0); ob.keyframe_insert('location', frame=F(t))
        VISE['mere'].append([R[n], (5 if x1 > x0 else -5, y - 3.2, 1.4)])
    lineaire(ob); VISE['mere'][0][0] = 0
    def suit(n, d=2.3, h=1.42, vise=F0 + .22, lens=25, av=.12):   # la caméra court avec elle, un peu en avance
        x0, x1, y = COURSE[n]; e = av if x1 > x0 else -av; S(n, (x0 + e, y - d, h), (x1 + e, y - d, h), (x0 + e, y, vise), (x1 + e, y, vise), lens=lens, fstop=5.6, lineaire=True)
    S('d1', (0, -2.9, 1.5), (0, -2.75, 1.5), (0, 1.0, 1.42), lens=20, fstop=8); suit('d2'); suit('d3', 2.0); S('d4', (.3, -1.6, 1.6), (.2, -1.5, 1.6), (.2, 1.9, 1.40), lens=22, fstop=8); suit('g1', 2.6, 1.6); suit('g2', 1.9); S('v1', (0, -2.8, 1.5), (0, -2.65, 1.5), (0, 1.0, 1.42), lens=20, fstop=8)
    s.C.installer(); X = CH(); poser(X, 'mere', 'DU SPORT|NON-STOP', pulse=[(T[15], R['v2'])])

s.rendre(VISE, X)
