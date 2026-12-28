# Minutage du chapitre 3 (3:00 à 4:42) : A = la cantine, B = l'amphi, C = le garage de Monsieur Cric. minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A, B, C = (lambda d: lambda t, n: (t, d, n))('A'), (lambda d: lambda t, n: (t, d, n))('B'), (lambda d: lambda t, n: (t, d, n))('C')
PLANS, DEB, FIN = m.plans([
  # cantine
  A(0, 'a1'), A(w(0, 'Les') - .06, 'a2'), A(w(0, 'Toi') - .08, 'a3'), A(w(0, 'Dans') - .08, 'a4'), A(T[1] - .05, 'b1'), A(w(1, 'Hic') - .08, 'b2'), A(T[2] - .04, 'c1'), A(w(2, 'Des') - .08, 'c2'), A(w(2, 'Et') - .08, 'c3'),
  A(T[3] - .05, 'd1'), A(T[4] - .05, 'd2'), A(T[5] - .10, 'd3'), A(T[6] - .12, 'e1'), A(T[7] - .05, 'e2'), A(w(7, 'Et') - .10, 'e3'), A(w(7, 'elle') - .10, 'e4'), A(T[8] - .05, 'f1'),
  A(T[9] - .15, 'g1'), A(w(9, 'Sa') - .10, 'g2'), A(T[10] - .06, 'h1'), A(T[11] - .10, 'i1'), A(w(11, 'À') - .08, 'i2'), A(w(11, 'Toi') - .10, 'i3'), A(w(11, 'Tout') - .08, 'i4'),
  # amphi
  B(T[12] - .05, 'j1'), B(w(12, 'Le') - .08, 'j2'), B(w(12, 'une') - .10, 'j3'), B(T[13] - .05, 'k1'), B(w(13, "l'intérieur") - .06, 'k2'), B(T[14] - .12, 'l1'), B(w(14, "C'est") - .08, 'l2'), B(T[15] - .05, 'm1'), B(w(15, 'Puis') - .10, 'm2'),
  B(T[16] - .15, 'n1'), B(w(16, 'Il') - .08, 'n2'), B(w(16, 'Et') - .08, 'n3'), B(T[17] - .10, 'o1'), B(w(17, 'H') - .06, 'o2'), B(T[18] - .12, 'p1'), B(w(18, 'Personne') - .08, 'p2'), B(T[19] - .05, 'q1'), B(w(19, 'Ta') - .08, 'q2'), B(w(19, 'Une') - .08, 'q3'),
  B(T[20] - .10, 'r1'), B(T[21] - .05, 's1'), B(w(21, 'Il', 1) - .08, 's2'), B(w(21, 'Le') - .08, 's3'), B(T[22] - .12, 't1'), B(w(22, 'On') - .08, 't2'),
  # garage
  C(T[23] - .08, 'u1'), C(w(23, 'contrôle') - .08, 'u2'), C(w(23, 'Avec') - .08, 'u3'), C(T[24] - .05, 'v1'), C(T[25] - .15, 'v2'), C(T[26] - .05, 'w1'), C(w(26, 'Oh') - .10, 'w2'), C(T[27] - .05, 'x1'), C(T[28] - .12, 'y1'), C(w(28, 'sous') - .10, 'y2'), C(T[29] - .02, 'z1'),
  C(T[30] - .12, 'aa1'), C(w(30, 'Ton') - .08, 'aa2'), C(E[30] + .05, 'aa3'), C(T[31] - .30, 'bb1'), C(w(31, 'Je') - .06, 'bb2'), C(E[31] + .12, 'bb3'), C(T[32] - .08, 'cc1'), C(T[33] - .10, 'dd1'), C(w(33, 'Bon') - .10, 'dd2'), C(w(33, 'Il', 1) - .08, 'dd3'), C(w(33, 'ce') - .08, 'dd4'), C(T[34] - .05, 'ee1')])
images = m.images
if __name__ == '__main__': m.liste()
