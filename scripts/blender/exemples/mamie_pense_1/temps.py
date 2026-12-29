# Minutage de « Et si tu entendais ta MAMIE penser ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# J = le jardin de Mamie (ouverture, puis le souvenir de l'été), A = le marché, K = sa cuisine, H = son entrée
PLANS, DEB, FIN = m.plans([(0, 'J', 'a0'), (w(0, 'ta') - .02, 'J', 'a1'),
  (T[1] - .10, 'A', 'b1'), (w(1, 'tu') - .04, 'A', 'b2'), (w(1, 'Au', 1) - .08, 'A', 'b3'),
  (T[2] - .08, 'A', 'c1'), (w(2, 'Elle') - .06, 'A', 'c2'), (T[3] - .10, 'A', 'c3'), (E[3] + .04, 'A', 'c4'),
  (T[4] - .10, 'K', 'd1'), (T[5] - .08, 'K', 'd2'), (T[6] - .10, 'K', 'd3'), (T[7] - .10, 'K', 'd4'), (w(7, 'Je') - .06, 'K', 'd5'), (E[7] + .02, 'K', 'd6'),
  (T[8] - .06, 'K', 'e1'), (w(8, 'Et') + .10, 'K', 'e2'), (T[9] - .08, 'K', 'e3'), (w(9, 'Je') - .06, 'K', 'e4'),
  (T[10] - .08, 'K', 'f1'), (T[11] - .12, 'K', 'f2'), (w(11, 'La') - .06, 'K', 'f3'),
  (T[12] - .16, 'H', 'g1'), (w(12, 'tu') - .06, 'H', 'g2'), (T[13] - .14, 'H', 'g3'), (w(13, "C'est") - .06, 'H', 'g4'), (E[13] + .12, 'H', 'g5'),
  (T[14] - .10, 'H', 'h1'), (w(14, 'Depuis') - .04, 'H', 'h2'), (w(14, "t'appelle") - .02, 'K', 'h3'), (w(14, 'mon') - .12, 'H', 'h4'),
  (T[15] - .12, 'H', 'i1'), (T[16] - .10, 'H', 'i2'), (T[17] - .12, 'H', 'i3'), (w(17, 'Il') - .06, 'H', 'i4'),
  (T[18] - .14, 'J', 'j1'), (w(18, 'Elle') - .06, 'J', 'j2'), (T[19] - .08, 'J', 'j3'), (w(19, "J'ai") - .06, 'J', 'j4'), (T[20] - .10, 'J', 'j5'), (T[21] - .14, 'J', 'j6'), (w(21, 'tu') - .10, 'J', 'j7'),
  (T[22] - .20, 'H', 'k1'), (w(22, 'bouton') - .06, 'H', 'k2'), (w(22, 'Et') - .06, 'H', 'k3'), (T[23] - .14, 'H', 'k4'), (w(23, 'non') - .06, 'H', 'k5'), (w(23, 'Cherche') - .08, 'H', 'k6'),
  (T[24] - .16, 'H', 'l1'), (E[24] + .10, 'H', 'l2'), (T[25] - .14, 'H', 'm1'), (w(25, 'elle') - .08, 'H', 'm2'),
  (T[26] - .10, 'H', 'v1'), (w(26, 'B') - .06, 'H', 'v2'), (E[26] + .02, 'H', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
