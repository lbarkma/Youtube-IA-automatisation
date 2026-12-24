# Minutage de « Et si tu voyais de QUI chacun est AMOUREUX ? » (Short de janvier, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = amphi, C = cuisine (petite sœur), B = le bal avec Léa, N = Sofia s'en va sous la neige
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (.7, 'A', 'a1'), (w(0, 'chacun') - .05, 'C', 'a2'), (w(0, 'AMOUREUX') - .1, 'A', 'a3'),
  (T[1], 'A', 'b1'), (w(1, 'dame') - .1, 'A', 'b2'), (T[2], 'A', 'b3'), (w(2, 'Ses') - .1, 'A', 'b4'), (w(2, 'exceptionnelles') - .1, 'A', 'b5'), (w(2, "c'est") - .1, 'A', 'b6'),
  (T[3], 'C', 'c1'), (w(3, 'Kevin') - .1, 'C', 'c2'), (T[4], 'C', 'c3'),
  (T[5], 'A', 'd1'), (w(5, 'Théo', 1) - .1, 'A', 'd2'), (T[6], 'A', 'd3'), (w(6, "s'en") - .1, 'A', 'd4'),
  (T[7], 'A', 'e1'), (w(7, 'cache') - .1, 'A', 'e2'), (T[8] - .1, 'A', 'f1'), (E[8] + .05, 'A', 'f2'), (T[9], 'A', 'f3'), (E[9] - .35, 'A', 'f4'),
  (T[10], 'A', 'g1'), (w(10, 'Sofia') - .1, 'A', 'g2'), (w(10, 'cache') - .1, 'A', 'g3'), (T[11], 'A', 'g4'), (w(11, "S'il") - .1, 'A', 'g5'), (E[11] + .05, 'A', 'g6'),
  (T[12], 'A', 'n1'), (w(12, 'avec') - .1, 'A', 'n2'), (w(12, 'ce') - .1, 'A', 'n3'),
  (T[13], 'B', 'v1'), (w(13, 'Léa') - .15, 'B', 'v2'), (w(13, 'B') - .05, 'N', 'v3'), (w(13, 'Sofia') - .2, 'N', 'v4'), (T[14], 'A', 'q1'), (w(14, 'il') - .1, 'A', 'q2')])
images = m.images
if __name__ == '__main__': m.liste()
