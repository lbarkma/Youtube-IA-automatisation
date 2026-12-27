# Minutage de « Et si tu voyais combien de FOIS ton GRAND FRÈRE a été puni à ta place ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = le salon ce soir, J = le même des années avant (le jour), H = sa chambre, G = le garage de Papa, L = l'anniversaire de Léa
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (.62, 'A', 'a1'), (w(0, 'FOIS') - .06, 'A', 'a2'), (w(0, 'FRÈRE') - .06, 'A', 'a3'), (w(0, 'puni') - .08, 'A', 'a4'), (w(0, 'ta') - .04, 'A', 'a5'),
  (T[1] - .06, 'J', 'b1'), (w(1, 'Mamie') - .06, 'J', 'b2'), (T[2] - .06, 'J', 'c1'), (T[3] - .06, 'J', 'c2'),
  (T[4] - .08, 'J', 'd1'), (w(4, "l'aquarium") - .04, 'J', 'd2'), (w(4, 'vingt') - .08, 'J', 'd3'), (T[5] - .08, 'J', 'e1'), (w(5, 'moi') - .06, 'J', 'e2'),
  (T[6] - .06, 'H', 'f1'), (w(6, 'quarante') - .08, 'H', 'f2'), (T[7] - .06, 'H', 'g1'), (w(7, "T'es", 1) - .1, 'H', 'g2'), (w(7, 'nul') - .1, 'H', 'g3'), (T[8] - .06, 'H', 'h1'), (w(8, 'je') - .1, 'H', 'h2'),
  (T[9] - .1, 'G', 'i1'), (w(9, 'Ton') - .1, 'G', 'i2'), (w(9, "c'est") - .1, 'G', 'i3'), (T[10] - .24, 'G', 'j1'),
  (T[11] - .06, 'G', 'k1'), (w(11, 'une') - .1, 'G', 'k2'), (w(11, 'Rouge', 1) - .1, 'G', 'k3'), (w(11, 'comme') - .1, 'G', 'k4'),
  (T[12] - .14, 'G', 'l1'), (w(12, 'Pourquoi') - .1, 'G', 'l2'), (T[13] - .1, 'G', 'm1'), (w(13, 'mon') - .1, 'G', 'm2'),
  (T[14] - .1, 'G', 'n1'), (w(14, 'Il', 1) - .1, 'J', 'n2'), (w(14, 'depuis') - .06, 'J', 'n3'),
  (T[15] - .1, 'L', 'o1'), (w(15, "T'as") - .1, 'G', 'o2'), (T[16] - .1, 'G', 'p1'), (w(16, 'dans') - .06, 'G', 'p2'), (w(16, 'Si') - .08, 'G', 'p3'), (w(16, "c'est") - .08, 'G', 'p4'),
  (T[17] - .08, 'G', 'q1'), (w(17, 'qui') - .08, 'G', 'q2'), (T[18] - .1, 'G', 'v1'), (w(18, 'avoues') + .02, 'G', 'v2'), (w(18, 'B') - .08, 'L', 'v3'), (w(18, 'files') - .06, 'L', 'v4'), (E[18] + .18, 'A', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
