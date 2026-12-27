# Short « Combien de PROMENADES il te reste avec ton CHIEN ? » (9:16) : E = entrée de l'appartement, P = parc, V = vétérinaire.
# L'idée se voit sans le son : Biscuit attend devant la porte, sa laisse dans la gueule, « 1 promenade » en rouge.
# Usage : FR=1,2,… python 3_scene.py E|P|V <sortie>   (essais : PLAN=a0,e3:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, F, FIN, FPS, T, w
import cartes_toi
import decor_chien as DC
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/chi'); S, co = s.plan, s.co; JS = f'/tmp/chi/p_{s.dec}.json'; F0 = 1.42; X = None
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/chi/ch_{s.dec}', couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 1500 else VERT, avance=.3)
def compte(X, nom, cles, plages=None, haut=455, taille=1.0, pulse=()):
    """« 3 000 promenades », mais « 1 promenade »."""
    cles = sorted(cles); un = [(a, cles[i + 1][0] if i + 1 < len(cles) else D) for i, (a, v) in enumerate(cles) if v == '1']; hors = lambda t: any(a <= t < b for a, b in un)
    if un: X.poser(nom, [(0, '1')], haut=haut, fois='promenade', taille=taille, plages=[(max(a, c), min(b, d)) for a, b in un for c, d in (plages or [(0, D)]) if max(a, c) < min(b, d)], pulse=pulse)
    autres = [(a, v if v != '1' else '') for a, v in cles]
    if any(v for _, v in autres): X.poser(nom, autres, haut=haut, fois='promenades', taille=taille, plages=plages)
def poser(nom, cles):
    """Changements de place entre deux plans : [(t, (x, y, z))]."""
    ob = co(nom)
    for i, (t, p) in enumerate(cles):
        if i: ob.location = cles[i - 1][1]; ob.keyframe_insert('location', frame=F(t) - 1)
        ob.location = p; ob.keyframe_insert('location', frame=F(t))
def chiens(*noms):
    for n in noms: co(n)['tete'] = [560, 760]

if s.dec == 'E':
    from decor_maison_campagne import tuyau, uni
    pl = DC.entree(s.sc); DC.lumiere(s.sc, 'entree'); cartes_toi.INCLINE_MAX = 14.0
    BI, HE, LE = (.10, 1.35, .02), (-.52, 1.10, .02), (.50, 1.30, .02); DE = (.95, 1.95, 0)   # DE : Biscuit derrière eux, oublié
    s.cartes(JS, {'hero': HE, 'lea': LE, 'biscuit': BI}); chiens('biscuit')
    poser('biscuit', [(0, BI), (R['b2'], (.42, 1.45, .02)), (T[3], (.98, 2.05, 0)), (R['e1'], (.62, 1.90, 0)), (R['h1'], (.55, 1.55, .02)), (R['j2'], (.22, 1.30, .02)), (T[11] - .1, (.0, 2.15, 0)), (T[13], BI)])
    s.visible('hero', [(R['a4'], R['b1']), (R['b2'], R['j2']), (R['j3'], T[11] - .1), (R['k2'], R['i_heure']), (R['v3'], R['v4'])]); s.visible('lea', [(T[3], R['e1']), (T[11] - .1, R['i_heure']), (R['v3'], T[13])]); s.visible('biscuit', [(0, R['a4']), (R['b1'], R['c1']), (R['c2'], R['d4']), (R['d6'], D)])
    # la laisse tombée par terre
    l = tuyau('laisse_sol', [(.62 + .16 * (1 - .3 * u) * __import__('math').cos(9 * u), 1.10 + .10 * __import__('math').sin(9 * u) + .10 * u, .035) for u in [i / 40 for i in range(41)]], .013, uni('#e8203a', .6), 8)
    for f, v in ((1, True), (F(R['c2'] + .25), False), (F(R['j2']), True)): l.hide_render = v; l.keyframe_insert('hide_render', frame=f)
    BOUCLE = dict(lens=26, focus=co('biscuit'))   # 1re et dernière image : même cadre
    S('a0', (BI[0] + .06, BI[1] - 1.72, .86), (BI[0] + .05, BI[1] - 1.58, .86), (BI[0], BI[1], .84), **BOUCLE)
    S('a4', (HE[0] + .2, HE[1] - 1.7, 1.42), (HE[0] + .17, HE[1] - 1.5, 1.42), (HE[0], HE[1], F0 + .02), lens=28, focus=co('hero'))
    S('b1', (BI[0] - .12, BI[1] - 2.0, .90), (BI[0] - .10, BI[1] - 1.85, .90), (BI[0], BI[1], .88), lens=25, focus=co('biscuit'))
    S('b2', (-.02, -1.35, 1.25), (-.02, -1.15, 1.25), (-.04, 1.3, 1.05), lens=25, fstop=8)
    S('c1', (HE[0] - .2, HE[1] - 1.65, 1.42), (HE[0] - .17, HE[1] - 1.5, 1.42), (HE[0], HE[1], F0 - .02), lens=28, focus=co('hero'))
    S('c2', (.46, -.15, .82), (.45, -.02, .80), (.44, 1.45, .74), lens=27, focus=co('biscuit'))
    S('d1', (.05, -1.5, 1.38), (.05, -1.3, 1.38), (.06, 1.5, 1.14), lens=25, fstop=8)
    S('d2', (LE[0] - .2, LE[1] - 1.75, 1.40), (LE[0] - .17, LE[1] - 1.6, 1.40), (LE[0], LE[1], F0 - .02), lens=28, focus=co('lea'))
    S('d3', (LE[0] - .30, LE[1] - 1.25, 1.18), (LE[0] - .29, LE[1] - 1.05, 1.18), (LE[0] - .22, LE[1], 1.16), lens=30, focus=co('lea'))
    S('d4', (LE[0] + .16, LE[1] - 1.65, 1.42), (LE[0] + .14, LE[1] - 1.5, 1.42), (LE[0], LE[1], F0 - .02), lens=28, focus=co('lea'))
    S('d5', (0, -1.05, 1.42), (0, -.9, 1.42), (-.01, 1.2, 1.26), lens=25, fstop=5.6)
    S('d6', (LE[0] - .14, LE[1] - 1.7, 1.42), (LE[0] - .12, LE[1] - 1.55, 1.42), (LE[0], LE[1], F0 - .02), lens=28, focus=co('lea'))
    S('d7', (HE[0] + .18, HE[1] - 1.8, 1.42), (HE[0] + .16, HE[1] - 1.7, 1.42), (HE[0], HE[1], F0 - .02), lens=27, focus=co('hero'))
    S('e1', (.10, -1.25, 1.22), (.12, -1.05, 1.18), (.08, 1.6, 1.02), lens=25, fstop=8)
    S('e2', (.50, .10, .92), (.52, .24, .90), (.62, 1.9, .84), lens=27, focus=co('biscuit'))
    S('e3', (.66, .30, .86), (.64, .55, .84), (.62, 1.9, .80), lens=28, focus=co('biscuit'))
    S('e4', (HE[0] - .16, HE[1] - 1.6, 1.42), (HE[0] - .13, HE[1] - 1.35, 1.42), (HE[0], HE[1], F0 + .02), lens=29, focus=co('hero'))
    S('h1', (-.02, -1.25, 1.22), (-.02, -1.05, 1.22), (-.02, 1.3, 1.02), lens=25, fstop=8)
    S('i_contrat', (HE[0] + .1, HE[1] - 1.7, 1.42), (HE[0] + .1, HE[1] - 1.65, 1.42), (HE[0] + .3, HE[1] + 2, 1.5), lens=28, fstop=2)
    S('j1', (HE[0] + .2, HE[1] - 1.7, 1.42), (HE[0] + .17, HE[1] - 1.55, 1.42), (HE[0], HE[1], F0 - .02), lens=28, focus=co('hero'))
    S('j2', (.26, -.30, .84), (.25, -.18, .84), (.22, 1.3, .82), lens=27, focus=co('biscuit'))
    S('j3', (HE[0] - .15, HE[1] - 1.55, 1.42), (HE[0] - .12, HE[1] - 1.35, 1.42), (HE[0], HE[1], F0 + .02), lens=29, focus=co('hero'))
    S('j4', (-.14, -1.15, 1.18), (-.14, -.95, 1.16), (-.15, 1.2, 1.02), lens=25, fstop=8)
    S('k1', (LE[0] + .18, LE[1] - 1.7, 1.42), (LE[0] + .16, LE[1] - 1.55, 1.42), (LE[0], LE[1], F0 - .02), lens=28, focus=co('lea'))
    S('k2', (.02, -1.25, 1.36), (.02, -1.05, 1.36), (.04, 1.3, 1.16), lens=25, fstop=8)
    S('k3', (LE[0] - .18, LE[1] - 1.6, 1.42), (LE[0] - .15, LE[1] - 1.45, 1.42), (LE[0], LE[1], F0 - .02), lens=29, focus=co('lea'))
    S('i_heure', (LE[0], LE[1] - 1.7, 1.42), (LE[0], LE[1] - 1.65, 1.42), (LE[0] + .1, LE[1] + 2, 1.5), lens=28, fstop=2)
    S('v3', (.06, -1.35, 1.32), (.06, -1.15, 1.32), (.10, 1.5, 1.06), lens=25, fstop=8)
    S('v4', (LE[0] - .14, LE[1] - 1.8, 1.42), (LE[0] - .12, LE[1] - 1.7, 1.42), (LE[0], LE[1], F0 - .10), lens=27, focus=co('lea'))
    S('q1', (BI[0] - .30, BI[1] - 2.7, 1.15), (BI[0] - .26, BI[1] - 2.45, 1.10), (BI[0], BI[1], .98), lens=24, fstop=8)
    S('q2', (BI[0] + .10, BI[1] - 1.95, .88), (BI[0] + .06, BI[1] - 1.72, .86), (BI[0], BI[1], .84), **BOUCLE)
    X = CH(); m, c, u = w(6, 'Mille') - .05, w(6, 'Cent') - .05, w(6, 'UN') - .05; s.C.installer()
    compte(X, 'biscuit', [(0, '1'), (R['b1'], '3000'), (R['c2'] + .3, '2999'), (R['e2'], '2999'), *roule(R['e2'] + .1, m, 2999, 1000, pas=.05), *roule(m + .15, c, 1000, 100, pas=.05), *roule(c + .15, u - .05, 100, 2, pas=.05), (u, '1')], plages=[(0, R['a4']), (R['b1'], T[3]), (R['e1'], T[9]), (R['j1'], T[11] - .1), (R['k2'], R['k3']), (R['v3'], R['v4']), (T[13], D)], pulse=[(0, FIN['a0']), (R['q2'], D)])
    VISE = {'biscuit': [[0, (.3, -.8, .9)], [R['b2'], 'hero'], [T[3], (.2, .4, 1.2)], [R['e2'], (.3, -.2, 1.0)], [R['h1'], 'hero'], [R['j2'], (-.3, -.4, 1.2)], [R['j4'], 'hero'], [T[11] - .1, (.2, 0, 1.1)], [T[13], (-.6, .4, 1.0)], [R['q2'], (.3, -.8, .9)]],
            'hero': [[0, (.3, -.6, 1.3)], [R['b2'], (-1.2, -.2, 1.1)], [R['c1'], (-1.1, -.2, 1.1)], [T[3], 'lea'], [R['e2'], 'biscuit'], [T[9], (-1.2, -.2, 1.1)], [R['j1'], 'biscuit'], [T[11] - .1, 'lea']], 'lea': [[0, 'hero'], [R['d3'], (-.2, -.6, 1.3)], [R['d5'], 'hero'], [R['v4'], (-.2, -.5, 1.35)]]}

if s.dec == 'P':
    pl = DC.parc(s.sc, D); DC.lumiere(s.sc, 'parc'); cartes_toi.INCLINE_MAX = 14.0
    s.cartes(JS, {'papi': (-.52, 1.5, 0), 'vieux': (.28, 1.35, 0), 'fille': (-.36, 3.0, 0), 'chiot': (.42, 2.85, 0), 'hero': (-.42, 1.5, 0), 'biscuit': (.45, 1.4, 0)}); chiens('biscuit', 'vieux', 'chiot')
    s.visible('hero', [(R['v1'], D)]); s.visible('biscuit', [(R['v1'], D)]); s.visible('papi', [(0, R['a2'])]); s.visible('vieux', [(0, R['a2'])]); s.visible('fille', [(R['a2'], R['v1'])]); s.visible('chiot', [(R['a2'], R['v1'])])
    S('a1', (.0, -.75, 1.25), (.0, -.55, 1.25), (-.10, 1.5, 1.08), lens=25, fstop=5.6)
    S('a2', (.12, .35, 1.25), (.10, .60, 1.22), (.04, 3.0, 1.05), lens=25, fstop=5.6)
    S('a3', (.50, .95, .78), (.48, 1.12, .78), (.42, 2.85, .72), lens=27, focus=co('chiot'))
    S('v1', (.05, -1.1, 1.22), (.05, -.8, 1.22), (.0, 1.5, 1.04), lens=25, fstop=8)
    S('v2', (.30, -.55, .98), (.28, -.42, .98), (.24, 1.45, .98), lens=26, focus=co('biscuit'))
    X = CH(); s.C.installer(); compte(X, 'vieux', [(0, '12')], [(0, R['a2'])]); compte(X, 'chiot', [(0, '5200')], [(R['a2'], R['v1'])], haut=590); compte(X, 'biscuit', [(R['v1'], '1'), *roule(R['v1'] + .15, R['v2'] - .1, 2, 3000, pas=.05)], [(R['v1'], D)])
    VISE = {'papi': [[0, 'vieux']], 'vieux': [[0, 'papi'], [R['a2'], (.8, -.4, .9)]], 'fille': [[0, 'chiot']], 'chiot': [[0, (.2, 0, 1)]], 'hero': [[0, 'biscuit']], 'biscuit': [[0, 'hero'], [R['v2'], (.1, -.8, 1.1)]]}

if s.dec == 'V':
    pl = DC.veto(s.sc); DC.lumiere(s.sc, 'veto'); cartes_toi.INCLINE_MAX = 14.0; HE, VE, BI = (-.78, 1.45, 0), (.72, 2.40, 0), (-.02, 1.92, .82)
    s.cartes(JS, {'hero': HE, 'veto': VE, 'biscuit': BI}); chiens('biscuit')
    S('f1', (-.05, -1.6, 1.42), (-.05, -1.3, 1.42), (-.02, 1.9, 1.34), lens=24, fstop=8)
    S('f2', (HE[0] + .2, HE[1] - 1.6, 1.42), (HE[0] + .17, HE[1] - 1.4, 1.42), (HE[0], HE[1], F0), lens=29, focus=co('hero'))
    S('g1', (VE[0] - .22, VE[1] - 1.75, 1.44), (VE[0] - .2, VE[1] - 1.6, 1.44), (VE[0] - .02, VE[1], F0), lens=28, focus=co('veto'))
    S('g2', (.10, -.30, 1.50), (.10, -.15, 1.50), (.06, 1.95, 1.62), lens=25, fstop=5.6)
    S('g3', (-.32, -.35, 1.46), (-.30, -.10, 1.46), (-.32, 1.8, 1.54), lens=25, fstop=5.6)
    X = CH(); s.C.installer(); compte(X, 'biscuit', [(0, '1')], pulse=[(R['g3'], T[9])])
    VISE = {'hero': [[0, 'veto'], [R['f2'], (.2, -.4, 1.4)], [R['g3'], 'biscuit']], 'veto': [[0, 'biscuit'], [R['g1'], 'hero']], 'biscuit': [[0, 'veto'], [R['g2'], (.4, -.4, 1.5)], [R['g3'], 'hero']]}

s.rendre(VISE, X)
