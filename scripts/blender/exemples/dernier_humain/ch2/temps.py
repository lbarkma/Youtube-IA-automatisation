# Minutage du chapitre 2 (1:13 à 3:00) : A = la boulangerie, B = le quai de la gare, C = la place. minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A, B, C = (lambda d: lambda t, n: (t, d, n))('A'), (lambda d: lambda t, n: (t, d, n))('B'), (lambda d: lambda t, n: (t, d, n))('C')
PLANS, DEB, FIN = m.plans([
  # boulangerie
  A(0, 'a1'), A(w(0, 'on') - .05, 'a2'), A(w(0, 'boulons') - .1, 'a3'), A(T[1] - .05, 'b1'), A(T[2] - .05, 'b2'), A(T[3] - .1, 'c1'), A(w(3, 'vrai') - .1, 'c2'), A(T[4] - .05, 'd1'), A(w(4, 'Dans') - .1, 'd2'), A(w(4, 'À') - .1, 'd3'),
  A(T[5] - .12, 'e1'), A(T[6] - .05, 'f1'), A(w(6, 'Quel') - .1, 'f2'), A(T[7] - .15, 'g1'), A(w(7, 'Dis') - .08, 'g2'),
  # gare
  B(T[8] - .05, 'h1'), B(w(8, 'capitale') - .1, 'h2'), B(w(8, "Il") - .08, 'h3'), B(T[9] - .05, 'i1'), B(w(9, 'Chapeau') - .06, 'i2'), B(w(9, 'Gants') - .06, 'i3'), B(w(9, 'Grand') - .06, 'i4'), B(T[10] - .15, 'j1'), B(w(10, "D'après") - .06, 'j2'), B(w(10, 'Et') - .06, 'j3'),
  B(T[11] - .2, 'k1'), B(T[12] - .35, 'k2'), B(T[13] - .15, 'l1'), B(w(13, 'Elle') - .06, 'l2'), B(w(13, 'affiche') - .1, 'l3'), B(T[14] - .12, 'm1'), B(w(14, 'Voilà') - .3, 'm2'), B(T[15] - .15, 'n1'), B(w(15, 'Lentement') - .1, 'n2'), B(w(15, "s'arrête") - .1, 'n3'),
  B(T[16] - .1, 'o1'), B(w(16, 'il') - .1, 'o2'), B(E[16] + .1, 'o3'), B(T[17] - .06, 'p1'), B(T[18] - .06, 'p2'), B(w(18, "C'est") - .08, 'p3'), B(T[19] - .1, 'q1'),
  # la place
  C(T[20] - .05, 'r1'), C(w(20, 'énorme') - .1, 'r2'), C(T[21] - .05, 's1'), C(w(21, 'On') - .08, 's2'), C(T[22] - .1, 't1'), C(w(22, 'Des') - .06, 't2'), C(w(22, 'De') - .06, 't3'), C(T[23] - .05, 'u1'), C(T[24] - .05, 'u2'), C(w(24, 'Dehors') - .06, 'u3'),
  C(T[25] - .1, 'v1'), C(w(25, 'Ils') - .06, 'v2'), C(w(25, 'On') - .15, 'v3'), C(T[26] - .05, 'w1'), C(T[27] - .1, 'w2'), C(T[28] - .15, 'x1'), C(w(28, 'Tout') - .06, 'x2'), C(w(28, 'Et') - .06, 'x3'), C(w(28, 'sera') - .1, 'x4'),
  C(T[29] - .05, 'y1'), C(w(29, 'Ta') - .06, 'y2'), C(T[30] - .3, 'z1'), C(w(30, 'Regarde') - .06, 'z2'), C(w(30, 'Il') - .08, 'z3')])
images = m.images
if __name__ == '__main__': m.liste()
