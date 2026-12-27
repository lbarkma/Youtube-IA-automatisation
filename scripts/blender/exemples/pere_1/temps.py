# Minutage de « Et si tu voyais combien de FOIS ton PÈRE a pleuré en cachette ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = l'appartement le soir du départ, B = la rue et le camion, T = le tableau de bord, N = ta naissance, K = ta première rentrée, E = le spectacle de Théo
PLANS, DEB, FIN = m.plans([(0, 'B', 'a0'), (.54, 'B', 'a1'), (w(0, 'FOIS') - .06, 'B', 'a2'), (w(0, 'PÈRE') - .06, 'B', 'a3'), (w(0, 'en') - .06, 'B', 'a4'),
  (T[1] - .06, 'N', 'b1'), (T[2] - .10, 'N', 'b2'), (w(2, "l'oignon") - .16, 'N', 'b3'), (T[3] - .06, 'K', 'c1'), (w(3, 'deux') - .16, 'K', 'c2'), (T[4] - .06, 'A', 'd1'),
  (T[5] - .08, 'A', 'e1'), (w(5, 'Trois') - .08, 'A', 'e2'), (T[6] - .08, 'A', 'f1'), (w(6, "T'es") - .06, 'A', 'f2'), (T[7] - .08, 'A', 'g1'), (w(7, 'Mange') - .08, 'A', 'g2'),
  (T[8] - .16, 'A', 'h1'), (w(8, 'Quarante') - .14, 'B', 'h2'), (T[9] - .06, 'A', 'i1'), (w(9, 'Alors') - .26, 'A', 'i2'), (w(9, 'cours') - .08, 'B', 'i3'),
  (T[10] - .08, 'B', 'j1'), (w(10, 'Sur') - .06, 'T', 'j2'), (w(10, 'tous') - .06, 'T', 'j3'), (w(10, 'tous', 1) - .10, 'T', 'j4'), (w(10, 'entourés') - .06, 'T', 'j5'), (w(10, 'Ceux') - .10, 'B', 'j6'),
  (T[11] - .10, 'B', 'k1'), (w(11, 'rien') - .10, 'B', 'k2'), (T[12] - .10, 'B', 'l1'), (w(12, 'pleure') - .04, 'B', 'l2'), (w(12, 'Tu') - .50, 'B', 'l3'), (w(12, 'Comme') - .06, 'B', 'l4'), (w(12, 'Juste') - .08, 'B', 'l5'),
  (T[13] - .08, 'E', 'm1'), (w(13, 'Le') - .06, 'E', 'm2'), (w(13, 'Sans') - .16, 'B', 'm3'), (w(13, 'je') - .0, 'E', 'm4'),
  (T[14] - .08, 'B', 'n1'), (w(14, 'Et') - .06, 'B', 'n2'), (T[15] - .08, 'B', 'p1'), (w(15, 'ton') - .10, 'B', 'p2'),
  (T[16] - .10, 'B', 'v1'), (w(16, 'avec') - .02, 'B', 'v2'), (w(16, 'B') - .08, 'E', 'v3'), (w(16, 'aider') - .04, 'E', 'v4'), (E[16] + .16, 'B', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
