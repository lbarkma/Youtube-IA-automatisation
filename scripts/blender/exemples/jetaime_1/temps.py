# Minutage de « Et si dire « JE T'AIME » te coûtait UN AN de vie ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# E = l'entrée de la maison, P = la pizzeria, G = le portail du lycée, C = ta chambre de petit (l'orage), H = l'hôpital
PLANS, DEB, FIN = m.plans([(0, 'E', 'a0'), (w(0, "T'AIME") + .10, 'E', 'a1'), (w(0, 'te') + .10, 'E', 'a2'), (w(0, 'UN') + .02, 'E', 'a3'),
  (T[1] - .10, 'P', 'b1'), (w(1, 'je') - .10, 'P', 'b2'), (T[2] - .10, 'P', 'b3'), (w(2, 'Pour') - .08, 'P', 'b4'),
  (T[3] - .12, 'G', 'c1'), (w(3, 'je', 1) - .10, 'G', 'c2'), (T[4] - .10, 'G', 'c3'),
  (T[5] - .14, 'G', 'd1'), (w(5, 'il') - .06, 'G', 'd2'), (w(5, 'Quarante-cinq') - .08, 'G', 'd3'), (w(5, 'paraît') - .04, 'G', 'd4'),
  (T[6] - .10, 'G', 'e1'), (T[7] - .12, 'G', 'e2'), (w(7, "C'est") - .10, 'G', 'e3'), (T[8] - .14, 'G', 'f1'), (w(8, 't\'apporter') - .06, 'G', 'f2'), (E[8] + .10, 'G', 'f3'),
  (T[9] - .12, 'E', 'g1'), (w(9, 'son') - .04, 'E', 'g2'), (w(9, "L'orage") + .22, 'C', 'g3'), (w(9, "L'hôpital") + .02, 'H', 'g4'), (w(9, 'Le', 1) + .02, 'E', 'g5'),
  (T[10] - .14, 'E', 'h1'), (w(10, 'Trente', 1) + .10, 'E', 'h2'), (T[11] - .14, 'E', 'i1'), (w(11, "l'autre") - .10, 'E', 'i2'), (T[12] - .12, 'E', 'j1'), (w(12, 'Et') - .08, 'E', 'j2'),
  (T[13] - .12, 'E', 'k1'), (w(13, "J'ai") - .10, 'E', 'k2'), (T[14] - .14, 'E', 'l1'), (w(14, 'là') + .02, 'E', 'l2'), (T[15] - .14, 'E', 'm1'), (w(15, 'à') - .10, 'E', 'm2'), (w(15, 'pour') - .10, 'E', 'm3'),
  (T[16] - .12, 'E', 'v1'), (w(16, 'B') - .06, 'E', 'v2'), (E[16] + .02, 'E', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
