# Minutage de « Et si on t'offrait UN MILLION pour ne plus JAMAIS parler à ton meilleur ami ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# B = le square (votre banc, ta maison en face), K = la cuisine de Maman
PLANS, DEB, FIN = m.plans([(0, 'B', 'a0'), (w(0, 'UN') - .06, 'B', 'a1'), (w(0, 'plus') - .10, 'B', 'a2'), (w(0, 'meilleur') - .30, 'B', 'a3'),
  (T[1] - .12, 'B', 'b1'), (w(1, 'Jamais') - .08, 'B', 'b2'), (w(1, 'Et') - .10, 'B', 'b3'), (T[2] - .10, 'B', 'c1'), (w(2, 'Il') - .08, 'B', 'c2'), (w(2, 'Gardez') - .10, 'B', 'c3'), (E[2] + .10, 'B', 'c4'),
  (T[3] - .10, 'K', 'd1'), (w(3, 'Maman') - .10, 'K', 'd2'), (T[4] - .10, 'K', 'e1'), (E[4] + .02, 'K', 'e2'),
  (T[5] - .12, 'B', 'f1'), (w(5, 'Il') - .08, 'B', 'f2'), (E[5] - .10, 'B', 'f3'), (T[6] - .10, 'B', 'g1'), (T[6] + .62, 'B', 'g2'), (E[6] - .20, 'B', 'g3'),
  (T[7] - .10, 'B', 'h1'), (w(7, 'Sérieux') - .08, 'B', 'h2'), (T[8] - .10, 'B', 'i1'), (w(8, 'Et') - .10, 'B', 'i2'), (T[9] - .12, 'B', 'j1'),
  (T[10] - .12, 'K', 'k1'), (w(10, 'Toute') - .10, 'K', 'k2'), (T[11] - .10, 'K', 'l1'), (w(11, 'Juste') - .08, 'K', 'l2'), (E[11] + .05, 'K', 'l3'),
  (T[12] - .12, 'B', 'm1'), (w(12, 'un') - .10, 'B', 'm2'), (w(12, 'je') - .08, 'B', 'm3'), (T[13] - .12, 'B', 'n1'), (w(13, 'Et') - .10, 'B', 'n2'), (T[14] - .12, 'B', 'o1'), (w(14, 'meilleur') - .30, 'B', 'o2'),
  (T[15] - .10, 'B', 'v1'), (w(15, 'B') - .10, 'B', 'v3'), (w(15, 'détestes') - .10, 'B', 'v4'), (E[15] + .08, 'B', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
