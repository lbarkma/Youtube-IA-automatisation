# Minutage de la 1re minute « dernier humain dans un monde de robots » (16:9). minutage.json vient de 1_assembler.py.
# Décors : A = le portique (vendredi, 18 h), B = l'appartement (quatre jours plus tôt, 7 h), C = la ville des robots.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__, ajouts=(2,)); CH = m.AJ[0]; T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A, B, C = (lambda d: lambda t, n: (t, d, n))('A'), (lambda d: lambda t, n: (t, d, n))('B'), (lambda d: lambda t, n: (t, d, n))('C')
PLANS, DEB, FIN = m.plans([   # v2 (24/12) : 46 plans, environ 38 par minute comme TOI, et un temps après chaque blague
  A(0, 'a0'), A(w(0, 'dans') - .02, 'a1'), A(w(1, 'Sur') - .05, 'b2'), A(w(1, 'Pour') - .05, 'b3'), A(CH['start'] - .12, 'b4'), A(T[2] - .12, 'c1'),
  A(T[3] - .05, 'd1'), A(w(3, "S'il") - .05, 'd3'), A(T[4] - .1, 'e1'), A(w(4, 'Deux') - .06, 'e2'), A(w(4, 'Il') - .05, 'e3'), A(T[5] - .1, 'f1'), A(w(5, 'gargouille') - .1, 'f2'), A(E[5] + .28, 'f3'),
  A(T[6] - .1, 'g1'), A(T[7] - .12, 'h1'), A(T[8] - .05, 'i1'),
  C(T[9] - .1, 'j1'), C(w(9, 'Toute') - .05, 'j2'), C(T[10] - .06, 'q1'), C(T[11] - .06, 'r1'), C(w(11, 'laisses') - .12, 'r3'), C(w(11, 'Ils', 1) - .05, 'r2'),
  B(T[12] - .25, 'k1'), B(w(12, 'tu') - .1, 'k2'), B(T[13] - .25, 'l0'), B(E[13] - .10, 'l1'), B(T[15] - .04, 'l3'), B(T[17] - .04, 'l5'), B(T[19] - .08, 'l7'), B(T[20] - .06, 'l8'),
  B(T[21] - .25, 'm1'), B(w(21, 'la') - .1, 'm2'), B(w(21, 'câlins') - .15, 'm3'), B(w(21, 'mentir') - .15, 'm4'), B(T[22] - .25, 'n1'), B(T[23] - .08, 'n3'), B(T[24] - .3, 'o1'), B(w(24, 'Et') - .05, 'o3'),
  C(T[25] - .25, 's1'), C(T[26] - .08, 's2'), C(T[27] - .08, 's3'), C(T[28] - .3, 't1'), C(T[29] - .08, 'u1'), C(w(29, 'détecteur') - .10, 'u3'), C(w(29, 'Comme') - .05, 'u2'), C(T[30] - .3, 'v1'), C(T[31] - .25, 'x1'), C(w(31, 'Tu') - .05, 'x2'), C(T[32] - .3, 'y1'), C(w(32, '8') - .2, 'y2')])
images = m.images
if __name__ == '__main__': m.liste()
