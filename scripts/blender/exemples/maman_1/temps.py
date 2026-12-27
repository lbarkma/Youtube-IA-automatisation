# Minutage de « Et si tu voyais combien de RÊVES ta MÈRE a abandonnés pour toi ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# K = la cuisine ce soir, J = la même des années avant (le jour), D = la finale de danse, C = le concours de chant
PLANS, DEB, FIN = m.plans([(0, 'K', 'a0'), (.58, 'K', 'a1'), (w(0, 'RÊVES') - .1, 'K', 'a2'), (w(0, 'abandonnés') - .06, 'K', 'a3'), (w(0, 'pour') - .1, 'K', 'a4'),
  (T[1] - .04, 'J', 'b1'), (w(1, 'un') - .08, 'J', 'b2'), (w(1, 'Sa') - .02, 'J', 'b3'), (w(1, 'placard') + .02, 'J', 'b4'),
  (T[2] - .06, 'J', 'c1'), (w(2, 'deux') - .08, 'J', 'c2'), (w(2, 'Ses') - .06, 'J', 'c3'), (T[3] - .06, 'K', 'd1'), (w(3, 'six') - .08, 'K', 'd2'),
  (T[4] - .06, 'K', 'e1'), (w(4, 'Oh') - .1, 'K', 'e2'), (w(4, 'loin') - .1, 'K', 'e3'), (w(4, 'tout') - .02, 'K', 'e4'),
  (T[5] - .06, 'K', 'f1'), (w(5, 'danse') - .1, 'D', 'f2'), (w(5, 'avec') - .1, 'D', 'f3'), (w(5, 'Il') - .08, 'K', 'f4'), (w(5, 'Deux') - .08, 'K', 'f5'),
  (T[6] - .06, 'K', 'g1'), (w(6, 'mon') - .1, 'K', 'g2'), (T[7] - .08, 'K', 'h1'), (T[7] + .46, 'K', 'h2'),
  (T[8] - .06, 'K', 'i1'), (w(8, 'Attends') - .06, 'K', 'i2'), (w(8, 'renoncé') - .1, 'K', 'i3'),
  (T[9] - .1, 'K', 'j1'), (w(9, 'papier') - .1, 'K', 'j2'), (w(9, 'Concours') - .06, 'K', 'j3'), (w(9, 'Ce') - .06, 'K', 'j4'), (w(9, 'heures') - .1, 'K', 'j5'),
  (T[10] - .1, 'K', 'k1'), (w(10, 'Elle') - .1, 'K', 'k2'), (w(10, 'ses') - .1, 'K', 'k3'), (w(10, 'Elle', 1) - .1, 'K', 'k4'), (w(10, 'donnés') - .06, 'K', 'k5'),
  (T[11] - .1, 'K', 'l1'), (w(11, 'guitare') - .1, 'K', 'l2'), (T[12] - .08, 'K', 'm1'), (w(12, "C'est") - .08, 'K', 'm2'),
  (T[13] - .07, 'D', 'n1'), (w(13, 'Sans') - .08, 'D', 'n2'), (w(13, 'pas') - .1, 'K', 'n3'),
  (T[14] - .1, 'K', 'o1'), (w(14, 'Moi') - .1, 'K', 'o2'), (T[15] - .1, 'K', 'q1'), (w(15, "c'était") - .1, 'K', 'q2'),
  (T[16] - .1, 'C', 'v1'), (w(16, 'B') - .08, 'D', 'v2'), (E[16] + .18, 'K', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
