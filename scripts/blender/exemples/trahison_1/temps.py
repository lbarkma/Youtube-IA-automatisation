# Minutage de « Et si tu voyais pour COMBIEN chacun te TRAHIRAIT ? » (Short du 29/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = amphi, C = cuisine (petite sœur), F = salle des fêtes (la surprise de Théo)
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (w(0, 'voyais') + .2, 'A', 'h1'), (w(0, 'COMBIEN') - .05, 'A', 'h2'), (w(0, 'TRAHIRAIT') - .1, 'A', 'h3'), (T[1], 'A', 'a1'), (w(1, 'Jamais') - .1, 'A', 'a2'), (T[2], 'A', 'b1'), (w(2, 'vingt') - .1, 'A', 'b2'), (T[3], 'A', 'b3'), (w(3, 'en') - .1, 'A', 'b4'),
  (T[4], 'C', 'c1'), (w(4, 'un') - .1, 'C', 'c2'), (T[5], 'C', 'c3'), (w(5, "C'est") - .1, 'C', 'c4'), (w(5, 'cassé') - .1, 'C', 'c5'),
  (T[6], 'A', 'd1'), (T[7], 'A', 'd2'), (w(7, 'fond') - .1, 'A', 'd3'), (w(7, "C'est") - .1, 'A', 'd4'), (T[8], 'A', 'e1'), (w(8, 'un') - .1, 'A', 'e2'), (T[9], 'A', 'e3'), (T[10], 'A', 'f1'), (w(10, 'chiffre') - .1, 'A', 'f2'),
  (T[11], 'A', 'g1'), (w(11, 'dans') - .1, 'A', 'g2'), (T[12], 'A', 'g3'), (w(12, 'pour') - .1, 'A', 'g4'), (T[13], 'F', 'k1'), (w(13, 'console') - .1, 'F', 'k2'), (w(13, 'fête') - .15, 'F', 'k3'), (w(13, 'Il', 1) - .1, 'F', 'k4'), (w(13, 'quinze') - .1, 'F', 'k5'),
  (T[14], 'F', 'm1'), (w(14, 'devient') - .1, 'F', 'm2'), (T[15], 'F', 'q1'), (w(15, "c'est") - .1, 'F', 'q2'), (T[16], 'F', 'n1'), (w(16, "c'est") - .1, 'F', 'n2'), (w(16, 'toi') - .1, 'F', 'n3'), (T[17], 'F', 'v1'), (w(17, 'avec') - .1, 'F', 'v2'), (w(17, 'B') - .05, 'F', 'v3'), (w(17, 'fête') - .1, 'F', 'v4')])
images = m.images
if __name__ == '__main__': m.liste()
