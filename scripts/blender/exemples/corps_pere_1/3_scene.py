# Short « Et si tu te réveillais dans le corps de ton PÈRE ? » (9:16) : M = la salle de bains au miroir et la chambre à 4 h 30, E = l'entrepôt et la salle de pause, S = le salon.
# L'idée se voit sans le son : TOI de dos devant le miroir, et dans le miroir c'est ton père qui fait le même geste, avec « RATÉ » en rouge au-dessus de lui.
# Usage : FR=1,2,… python 3_scene.py M|E|S <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/cpere'); S, co = s.plan, s.co; JS = f'/tmp/cpere/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 12.0; R90 = math.pi / 2
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0 + p[2]; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def vu(nom, *pl): s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
def montre(objs, *pl):
    """Objets du décor visibles seulement pendant ces plans."""
    b = [0] + [x for a, z in pl for x in (R[a], R[z] if z else D)] + [D]; s.cacher([q for o in objs for q in (o, *o.children_recursive)], [(x, y) for x, y in zip(b[::2], b[1::2]) if y > x])
def nommes(*n): return [o for o in s.sc.objects if o.name.split('.')[0] in n]
X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/cpere/ch', avance=.3)

if s.dec == 'M':
    import decor_bains as BA, decor_salon_papa as SP
    P = BA.bains(s.sc); C = BA.chevet(s.sc); BA.lumiere(s.sc); BA.sonne(C, FPS, R['b1'] + .1, R['b2'] + .30); RE, DV, LI = P['reflet'], P['devant'], C['lit']; x, y, z = P['tablette']
    PA = BA.liste((.17, 1.33, z + .002), .05); EN = SP.enveloppe((.47, 1.30, z + .012), (0, 0, -.16), .06, .25); montre(PA + [EN], ('d2', 'd4'), ('i2', 'j1')); s.cacher(nommes('sa', 've', 'br', 'br_p'), [(R['d2'], R['d4']), (R['i2'], R['j1'])])
    s.cartes(JS, {'toi': (-.27, .74, 0), 'refl': (.17, 1.86, -.30), 'pere': RE}); co('refl').scale = (1.32,) * 3; vu('refl', ('a0', 'a1')); s.placer('pere', [(0, RE), (R['b1'], LI), (R['c1'], (.02, 1.98, 0))]); vu('toi', ('a0', 'a1')); vu('pere', ('a1', 'a2'), ('b2', 'd2'), ('d4', 'e1'))
    S('a0', (.02, -.46, 1.60), (.03, -.32, 1.60), (.03, 2.0, 1.50), lens=27, focus=co('refl'), fstop=9); S('a1', (.06, .72, 1.52), (.05, .90, 1.50), (.02, 2.0, 1.44), lens=27, focus=co('pere'), fstop=8)
    xr, yr, zr = C['reveil']; S('b1', (xr - .10, 1.32, .92), (xr - .06, 1.44, .88), (xr, 2.2, .72), lens=27, fstop=8); S('b2', (LI[0] + .22, .02, 1.28), (LI[0] + .20, .14, 1.26), (LI[0] + .16, 1.8, 1.02), lens=26, focus=co('pere'), fstop=8)
    S('c1', (.08, .38, 1.50), (.06, .52, 1.48), (.02, 2.0, 1.38), lens=26, focus=co('pere'), fstop=8); S('c2', (-.04, .74, 1.50), (-.03, .92, 1.48), (.02, 2.0, 1.42), lens=27, focus=co('pere'), fstop=8)
    S('d1', (.10, .40, 1.44), (.08, .52, 1.42), (.02, 2.0, 1.32), lens=27, focus=co('pere'), fstop=8); S('d2', (.18, .98, 1.30), (.18, 1.04, 1.26), (.17, 1.34, z), lens=30, fstop=11); s.cacher(nommes('mi_r'), [(R['a1'], R['a2'])]); S('d3', (.325, .74, 1.48), (.335, .80, 1.43), (.335, 1.30, z), lens=28, fstop=11)
    S('d4', (-.02, .80, 1.50), (-.01, .92, 1.49), (.02, 2.0, 1.44), lens=27, focus=co('pere'), fstop=8); S('i2', (.18, 1.02, 1.24), (.18, 1.08, 1.16), (.175, 1.28, z), lens=30, fstop=11)
    X.poser('refl', [(-1, 'RATÉ')], haut=20, fois=False, plages=[(R['a0'], R['a1'])], taille=.62); X.poser('pere', [(-1, 'RATÉ')], haut=40, fois=False, plages=[(R['a1'], R['a2'])], taille=.62)
    VISE = {'toi': [[0, (-.2, 12, 1.4)]], 'refl': [[0, (.05, -.6, 1.5)]], 'pere': [[0, (-.05, -.6, 1.5)], [R['b2'], (22, 1.0, 1.0)], [R['c1'], (-.8, .6, 1.4)], [R['c2'], (.0, -.6, 1.5)], [R['d1'], (.55, 1.0, .9)], [R['d4'], (.05, -.6, 1.45)]]}

if s.dec == 'E':
    import decor_entrepot as EN, decor_salon_papa as SP
    P = EN.entrepot(s.sc); Q = EN.pause(s.sc); EN.lumiere(s.sc); CH, PE = (-.46, 1.62, 0), (.46, 1.72, 0); TA = Q['table']; X0 = TA[0]; tx, ty, tz = Q['plateau']
    PO = EN.pomme((tx + .10, ty + .02, tz), .045); EV = SP.enveloppe((tx - .12, ty + .04, tz + .012), (0, 0, .14), .06, .25); montre(PO + [EV], ('k4', 'l1'))
    s.cartes(JS, {'pere': PE, 'chef': CH, 'c1': Q['sortie_g'], 'c2': Q['sortie_d']}); s.placer('pere', [(0, (.10, 1.9, 0)), (R['f1'], PE), (R['k1'], (X0 + .72, 1.95, 0)), (R['k2'], TA)])
    vu('pere', ('e1', 'f1'), ('f2', 'h1'), ('h2', 'i2'), ('j1', 'k4')); vu('chef', ('f1', 'f3'), ('h1', 'i1'), ('j1', 'k1')); vu('c1', ('k1', 'k2')); vu('c2', ('k1', 'k2'))
    S('e1', (.0, -1.25, 1.60), (.0, -.85, 1.60), (.0, 4, 1.82), lens=24, fstop=11); pres('f1', 'chef', CH, .08, 1.62, 1.40, .02); S('f2', (.0, -.62, 1.52), (.0, -.48, 1.52), (.0, 1.7, 1.44), lens=26, fstop=8); pres('f3', 'pere', PE, -.06, 1.46, 1.34, .02)
    S('g1', (.46, .84, .82), (.46, .94, .82), (.46, 1.72, .76), lens=28, fstop=8); pres('g2', 'pere', PE, .05, 1.50, 1.20, .02); pres('h1', 'chef', CH, -.05, 1.50, 1.34, .02); S('h2', (.02, -.70, 1.54), (.02, -.60, 1.54), (.0, 1.8, 1.46), lens=26, fstop=11)
    pres('i1', 'pere', PE, -.05, 1.50, 1.38, .0); S('j1', (.0, -.62, 1.46), (.0, -.50, 1.46), (.0, 1.7, 1.34), lens=26, fstop=8)
    S('k1', (X0 + .16, -.80, 1.50), (X0 + .16, -.66, 1.50), (X0 + .14, 2.4, 1.26), lens=26, fstop=11); pres('k2', 'pere', TA, .06, 1.55, 1.42, .0); S('k3', (X0 + .02, .20, 1.40), (X0 + .02, .28, 1.38), (X0, 1.95, 1.18), lens=26, focus=co('pere'), fstop=8); S('k4', (tx - .04, .56, 1.38), (tx - .04, .62, 1.32), (tx - .04, ty + .03, tz), lens=28, fstop=11)
    VISE = {'pere': [[0, (.1, 12, 1.5)], [R['f1'], 'chef'], [R['i1'], (.1, .6, .9)], [R['j1'], (-.2, .4, 1.0)], [R['k1'], 'c1'], [R['k2'], (X0 - .5, .6, 1.4)], [R['k3'], (X0 - .5, .9, .7)]], 'chef': [[0, 'pere']], 'c1': [[0, (X0 + .5, .6, 1.4)]], 'c2': [[0, (X0 - .4, .6, 1.4)]]}

if s.dec == 'S':
    import decor_salon_papa as SP
    P = SP.salon(s.sc); SP.lumiere(s.sc); SP.ouvrir(P['porte'], FPS, [(0, 0), (R['l1'] - .06, 0), (R['l1'], 84), (R['l3'] - .06, 84), (R['l3'], 0)]); tc = w(17, 'claqué'); SP.ouvrir(P['porte_ch'], FPS, [(0, 0), (R['r1'] - .06, 0), (R['r1'], 78), (tc, 78), (tc + .17, 0)])
    PA, TO, AS = P['papa'], P['toi'], P['canape']; cx, cy, cz = P['commode']; EV = SP.enveloppe((cx - .02, cy - .02, cz + .086), (R90 - .16, 0, 0), .05); montre([EV], ('r2', 's1')); ED = SP.enveloppe((-.09, .62, .80), (R90, .10, 0), .04, .25, emit=.4); montre([ED], ('q2', 'r1')); ENT = (-1.42, 2.15, 0); PAQ, TOQ = (-.26, .72, 0), (.42, 1.52, 0); TB, PB = (.36, .62, 0), (-.16, 1.70, 0)
    s.cartes(JS, {'pere': PA, 'toi': TO, 'assis': AS}); s.placer('pere', [(0, PA), (R['l1'], (-1.52, 2.62, 0)), (R['l2'], ENT), (R['n1'], PA), (R['p1'], PB), (R['q2'], PAQ), (R['s1'], PA)]); s.placer('toi', [(0, TO), (R['p1'], TB), (R['q2'], TOQ), (R['r1'], (2.98, 4.08, 0)), (R['s1'], TO)])
    vu('pere', ('a2', 'b1'), ('l1', 'l4'), ('l5', 'l6'), ('n1', 'o1'), ('o2', 'r1'), ('s1', 't3'), ('v1', None)); vu('toi', ('a2', 'a3'), ('n2', 'o3'), ('p1', 'p2'), ('q2', 'r2'), ('t1', 't2'), ('t3', None)); vu('assis', ('l4', 'l5'), ('l6', 'n1'))
    S('a2', (.02, -.62, 1.52), (.02, -.46, 1.52), (.02, 1.7, 1.44), lens=26, fstop=8); pres('a3', 'pere', PA, .05, 1.62, 1.42, .10)
    S('l1', (-1.22, .10, 1.50), (-1.24, .24, 1.50), (-1.26, 2.9, 1.36), lens=25, fstop=9); pres('l2', 'pere', ENT, .06, 1.62, 1.46, -.02); pres('l3', 'pere', ENT, -.05, 1.44, 1.28, .02)
    S('l4', (1.10, -.10, 1.42), (1.12, .10, 1.38), (1.16, 2.3, 1.10), lens=26, fstop=9); pres('l5', 'pere', ENT, .05, 1.40, 1.18, .02); pres('l6', 'assis', AS, -.05, 1.24, 1.14, -.02, z=1.12)
    S('m1', (1.04, .42, 1.30), (1.06, .52, 1.28), (1.17, 2.2, 1.08), lens=27, focus=co('assis'), fstop=8); pres('m2', 'assis', AS, .06, 1.40, 1.24, .0, z=1.12)
    pres('n1', 'pere', PA, .05, 1.56, 1.32, .02); S('n2', (.02, -.70, 1.52), (.02, -.56, 1.52), (.02, 1.7, 1.42), lens=26, fstop=8); pres('o1', 'toi', TO, -.06, 1.52, 1.34, .02); S('o2', (.02, -.56, 1.52), (.02, -.44, 1.52), (.02, 1.7, 1.44), lens=26, fstop=8); pres('o3', 'pere', PA, .05, 1.66, 1.42, .10)
    S('p1', (.10, -.72, 1.60), (.08, -.56, 1.60), (-.02, 1.8, 1.42), lens=27, focus=co('pere'), fstop=8); pres('p2', 'pere', PB, .05, 1.60, 1.46, .0); pres('q1', 'pere', PB, -.04, 1.62, 1.52, .16); S('q2', (-.06, -.62, 1.40), (-.05, -.52, 1.38), (.06, 1.6, 1.22), lens=27, fstop=9)
    S('r1', (2.74, 1.10, 1.50), (2.76, 1.24, 1.50), (2.86, 3.6, 1.38), lens=27, fstop=9); S('r2', (cx + .05, 1.62, 1.22), (cx + .04, 1.72, 1.18), (cx - .02, cy, .99), lens=28, fstop=9)
    S('s1', (-.30, .06, 1.40), (-.30, .24, 1.30), (-.34, 1.55, 1.14), lens=27, focus=co('pere'), fstop=8); S('s2', (-.08, .92, .92), (-.08, .99, .92), (-.08, 1.55, .89), lens=28, focus=co('pere'), fstop=8); S('s3', (.14, -.12, 1.36), (.14, -.02, 1.36), (-.12, 1.55, 1.20), lens=27, focus=co('pere'), fstop=8)
    S('t1', (.02, -.72, 1.50), (.02, -.60, 1.50), (.02, 1.7, 1.38), lens=26, fstop=8); pres('t2', 'pere', PA, .06, 1.56, 1.26, .02); pres('t3', 'toi', TO, -.05, 1.44, 1.38, .02)
    S('v1', (.04, -.66, 1.50), (.03, -.56, 1.50), (.02, 1.7, 1.40), lens=26, fstop=8); S('v2', (.0, -.60, 1.50), (.01, -.50, 1.50), (.02, 1.7, 1.40), lens=26, fstop=8); S('z', (.02, -.50, 1.50), (.02, -.46, 1.50), (.02, 1.7, 1.41), lens=26, fstop=8)
    rate = lambda a, b: X.poser('pere', [(a, 'RATÉ')], haut=40, fois=False, plages=[b], taille=.62)
    rate(w(0, 'RATÉ') - .05, (R['a3'], R['b1'])); rate(w(14, 'raté') - .02, (R['o3'], R['p1'])); X.poser('pere', [(R['q1'] - 1, "T'as mangé ?")], haut=60, fois='dit', plages=[(R['q1'], R['q2'])], taille=1.0)
    VISE = {'pere': [[0, 'toi'], [R['l1'], (-1.2, .3, 1.3)], [R['l3'], (-.4, .9, 1.4)], [R['l5'], (-1.0, .4, 1.45)], [R['n1'], 'toi'], [R['p1'], 'toi'], [R['q2'], (.2, 12, 1.4)], [R['s1'], 'toi'], [R['s2'], (-.1, .7, 1.0)], [R['s3'], 'toi'], [R['t2'], (-.34, -.4, 1.44)], [R['t3'], 'toi']],
            'toi': [[0, 'pere'], [R['p1'], (-.3, 12, 1.4)], [R['q2'], 'pere'], [R['r1'], (2.7, .5, 1.4)], [R['s1'], 'pere']], 'assis': [[0, (1.6, .9, .9)], [R['l6'], (1.05, .2, 1.25)], [R['m1'], (1.6, .9, .9)], [R['m2'], (.2, .8, 1.35)]]}

s.rendre(VISE, X)
