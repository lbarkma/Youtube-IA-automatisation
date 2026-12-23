# Minutage de la 1re minute « dernier humain dans un monde de robots » (16:9). minutage.json vient de 1_assembler.py.
# Décors : A = le portique (vendredi, 18 h), B = l'appartement (quatre jours plus tôt, 7 h), C = la ville des robots.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A, B, C = (lambda d: lambda t, n: (t, d, n))('A'), (lambda d: lambda t, n: (t, d, n))('B'), (lambda d: lambda t, n: (t, d, n))('C')
PLANS, DEB, FIN = m.plans([
  A(0, 'a0'), A(w(0, 'HUMAIN') - .30, 'a1'), A(w(0, 'ROBOTS') - .15, 'a2'), A(w(1, '412') - .1, 'b1'), A(w(1, 'Sur') - .05, 'b2'), A(w(1, 'Pour') - .05, 'b3'), A(T[2] - .04, 'c1'),
  A(T[3] - .05, 'd1'), A(w(3, "S'il") - .05, 'd2'), A(w(3, 'finis') - .15, 'd3'), A(T[4] - .05, 'e1'), A(w(4, 'Il') - .05, 'e3'), A(T[5] - .1, 'f1'), A(w(5, 'gargouille') - .1, 'f2'), A(E[5] + .35, 'f3'),
  A(T[6] - .04, 'g1'), A(T[7] - .04, 'h1'), A(w(7, 'mise') - .05, 'h2'), A(T[8] - .03, 'i1'),
  C(T[9] - .04, 'j1'), C(w(9, 'Toute') - .05, 'j2'),
  B(T[10] - .04, 'k1'), B(w(10, 'tu') - .1, 'k2'), B(T[11] - .04, 'l1'), B(T[12] - .04, 'l2'), B(T[13] - .04, 'l3'), B(T[14] - .04, 'l4'), B(T[15] - .04, 'l5'), B(T[16] - .04, 'l6'), B(T[17] - .04, 'l7'), B(T[18] - .04, 'l8'),
  B(T[19] - .04, 'm1'), B(w(19, 'Elle') - .06, 'm1b'), B(w(19, 'la') - .1, 'm2'), B(w(19, 'câlins') - .12, 'm3'), B(w(19, 'mentir') - .12, 'm4'), B(T[20] - .04, 'n1'), B(w(20, 'coule') - .08, 'n2'), B(T[21] - .04, 'n3'), B(T[22] - .04, 'o1'), B(w(22, 'Elle', 1) - .05, 'o2'), B(w(22, 'Et') - .05, 'o3'),
  C(T[23] - .04, 'p1'), C(w(23, 'Ils') - .1, 'p2'), C(w(23, 'On') - .15, 'p3'), C(T[24] - .04, 'q1'), C(w(24, 'Et') - .05, 'q2'), C(w(24, 'Sans') - .05, 'q3'), C(T[25] - .04, 'r1'), C(w(25, 'Ils', 1) - .05, 'r2'),
  C(T[26] - .04, 's1'), C(T[27] - .04, 's2'), C(T[28] - .04, 's3'), C(T[29] - .04, 't1'), C(T[30] - .04, 'u1'), C(w(30, 'sur') - .05, 'u2'), C(T[31] - .3, 'v1'), C(w(31, 'Circulez') - .06, 'v2'), C(T[32] - .04, 'x1'), C(w(32, 'Tu') - .05, 'x2'), C(T[33] - .25, 'y1'), C(T[33] + (w(33, '8') - T[33]) - .1, 'y2')])
images = m.images
if __name__ == '__main__': m.liste()
