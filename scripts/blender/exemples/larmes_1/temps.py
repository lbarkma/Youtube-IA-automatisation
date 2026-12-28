# Minutage de « Et si tu gagnais 1 000 € pour chaque LARME que tu fais couler ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# S = le canapé de Léa, C = ta cuisine (l'oignon), M = le salon de coiffure de Maman, F = chez Mamie, par la fenêtre ; i_t = ton téléphone (insert)
PLANS, DEB, FIN = m.plans([(0, 'S', 'a0'), (w(0, 'MILLE') - .06, 'S', 'a1'), (w(0, 'chaque') - .06, 'S', 'a2'), (w(0, 'fais') - .10, 'S', 'a3'),
  (T[1] - .10, 'C', 'b1'), (w(1, 'ton') - .08, 'C', 'b2'), (T[2] - .10, 'C', 'c1'), (w(2, 'Dommage') - .08, 'C', 'c2'),
  (T[3] - .10, 'S', 'd1'), (w(3, 'le') - .10, 'S', 'd2'), (E[3] + .02, 'S', 'e1'), (w(4, "l'épisode") - .10, 'S', 'e2'),
  (T[5] - .12, 'S', 'f1'), (w(5, 'Dix', 1) - .08, 'S', 'f2'), (w(5, 'Tu') - .08, 'S', 'f3'),
  (T[6] - .12, 'M', 'g1'), (w(6, 'Son') - .10, 'M', 'g2'), (w(6, 'ferme') - .10, 'M', 'g3'), (T[7] - .14, 'M', 'h1'), (w(7, "C'est") - .10, 'M', 'h2'),
  (T[8] - .20, 'M', 'i1'), (w(8, 'Celle') + .06, 'M', 'i2'), (T[9] - .14, 'M', 'j1'), (w(9, 'Mamie') - .10, 'M', 'i_t'), (w(9, 'Il') - .10, 'M', 'j2'),
  (T[10] - .16, 'F', 'k1'), (w(10, "J'ai") - .10, 'F', 'k2'), (w(10, "T'arrives") - .16, 'F', 'k3'), (T[11] - .12, 'F', 'l1'), (w(11, 'Dans') - .10, 'F', 'l2'),
  (T[12] - .20, 'F', 'm1'), (w(12, 'rater') - .10, 'F', 'm2'), (T[13] - .16, 'F', 'n1'), (w(13, 'Mille') - .12, 'F', 'n2'),
  (T[14] - .16, 'F', 'o1'), (w(14, 'la') - .06, 'F', 'o2'), (w(14, 'que') - .10, 'F', 'o3'), (T[15] - .14, 'F', 'v1'), (w(15, 'B') - .10, 'F', 'v3'), (w(15, 'sauves') - .20, 'M', 'v4'), (E[15] + .02, 'F', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
